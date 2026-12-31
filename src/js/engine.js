// Verax (formerly Snow Escape) engine: pure game logic, no DOM.
// The scenario JSON is the single source of truth for story content.
// The engine only changes state through scenario actions, so any
// future LLM layer can propose actions but never mutate state directly.

export const DEFAULT_VERBS = {
  move:  { ja: '移動', en: 'Move' },
  look:  { ja: '調べる', en: 'Examine' },
  talk:  { ja: '話す', en: 'Talk' },
  ask:   { ja: '聞く', en: 'Ask' },
  show:  { ja: '見せる', en: 'Show' },
  take:  { ja: '取る', en: 'Take' },
  use:   { ja: '使う', en: 'Use' },
  call:  { ja: '連絡', en: 'Contact' },
  think: { ja: '考える', en: 'Think' },
};

const MAX_STEPS = 500; // guards against goto loops in bad data

export function createState(scenario) {
  const meta = scenario.meta;
  const counters = Object.fromEntries(Object.entries(scenario.counters || {}).map(([k, d]) => [k, d.initial ?? 0]));
  return {
    v: 1,
    scenarioId: meta.id,
    scene: meta.start,
    flags: { ...counters, ...(scenario.flags || {}) },
    items: [...(meta.startItems || [])],
    notes: [],
    heat: meta.heat?.initial ?? 0,
    clock: Date.parse(meta.startTime),
    visited: {},
    used: {},          // once-only targets already consumed
    firedTriggers: {},
    causes: [],        // [{ scene, counter, delta, label }] why heat/trace moved
    ending: null,
    pending: null,     // { options:[...], rest:[...] } while a choice is open
    theories: '',      // player-written notes; survive retries
    timeline: [],      // [{ scene, clock }] auto-logged for the notebook
    log: [],           // recent output, for "resume after days" recap
  };
}

/** Throws unless a saved state fits this scenario. Call it before replacing the game in progress. */
export function assertLoadable(scenario, state) {
  const need = (ok, what) => { if (!ok) throw new Error('bad save: ' + what); };
  const isObj = (x) => !!x && typeof x === 'object' && !Array.isArray(x);
  const isScene = (id) => Object.hasOwn(scenario.scenes, id);
  need(isObj(state), 'state');
  need(isScene(state.scene), 'scene');
  for (const k of ['flags', 'visited', 'used', 'firedTriggers']) need(isObj(state[k]), k);
  for (const k of ['items', 'notes', 'timeline', 'log']) need(Array.isArray(state[k]), k);
  for (const k of ['clock', 'heat']) need(Number.isFinite(state[k]), k);
  need(state.items.every(id => Object.hasOwn(scenario.items || {}, id)), 'item');
  need(state.timeline.every(e => isScene(e?.scene)), 'timeline scene');
  need([...state.notes, ...state.log].every(e => e?.text), 'text');
  need(!state.ending || Object.hasOwn(scenario.endings, state.ending), 'ending');
  const p = state.pending;
  need(!p || (Array.isArray(p.options) && Array.isArray(p.rest) && isScene(p.scene)), 'pending choice');
  if (state.checkpoint) assertLoadable(scenario, state.checkpoint);
}

// ---------- conditions ----------

export function check(cond, state) {
  if (cond == null) return true;
  if (typeof cond === 'string') {
    return cond.startsWith('!') ? !state.flags[cond.slice(1)] : !!state.flags[cond];
  }
  if (Array.isArray(cond)) return cond.every(c => check(c, state));
  if ('all' in cond) return cond.all.every(c => check(c, state));
  if ('any' in cond) return cond.any.some(c => check(c, state));
  if ('not' in cond) return !check(cond.not, state);
  if ('has' in cond) return state.items.includes(cond.has);
  if ('visited' in cond) return !!state.visited[cond.visited];
  if ('scene' in cond) return state.scene === cond.scene;
  if ('flag' in cond) return compare(state.flags[cond.flag], cond);
  if ('heat' in cond) return compare(state.heat, cond.heat);
  if ('time' in cond) {
    const c = cond.time;
    const conv = {};
    for (const k of ['gte', 'gt', 'lte', 'lt']) if (c[k] != null) conv[k] = Date.parse(c[k]);
    return compare(state.clock, conv);
  }
  throw new Error('Unknown condition: ' + JSON.stringify(cond));
}

function compare(value, c) {
  if (typeof c !== 'object' || c === null) return value === c;
  const keys = ['eq', 'ne', 'gte', 'gt', 'lte', 'lt'].filter(k => k in c);
  if (keys.length === 0) return !!value; // { flag: "x" } means truthy
  const v = value ?? 0;
  return keys.every(k => ({
    eq: value === c.eq || (value == null && c.eq === false),
    ne: value !== c.ne,
    gte: v >= c.gte, gt: v > c.gt, lte: v <= c.lte, lt: v < c.lt,
  })[k]);
}

// ---------- engine ----------

export class Engine {
  constructor(scenario, state) {
    this.sc = scenario;
    this.state = state || createState(scenario);
    this._ctx = null;
    this.warnings = [];   // data problems seen while playing (not shown to players)
    this.verbs = { ...DEFAULT_VERBS, ...(scenario.verbs || {}) };
  }

  get scene() { return this.sc.scenes[this.state.scene]; }

  /** Start a new game: enters the start scene. Returns output events. */
  start() {
    const out = [];
    this._enter(this.state.scene, out);
    return this._finish(out);
  }

  // At home the board groups currently available actions. Other scenes use their own menus.
  homeTasks() {
    if (this.state.scene !== 'h_home') return null;
    const tasks = boardView(this.sc, this.state);
    if (!tasks) return null;
    const commands = this.commands();
    if (commands.some(c => c.targets.some(t => t.id === 'depart')))
      tasks.push({ id: 'departure', status: 'open', label: { ja: '出発の支度', en: 'Prepare to leave' } });
    for (const task of tasks) {
      if (task.status !== 'open') continue;
      task.commands = commands.map(c => ({ ...c, targets: c.targets.filter(t =>
        [].concat(t.board).includes(task.id) && !(task.id === 'MB1' && t.id.startsWith('spot_') &&
          !this.state.flags.inf_i_poitras_safe)) })).filter(c => c.targets.length);
      if (!task.commands.length) task.status = 'locked';
    }
    return tasks;
  }

  /** Commands available now: [{verb, label, targets:[{id,label}]}] */
  commands() {
    const st = this.state;
    if (st.ending || st.pending) return [];
    const scene = this.scene;
    const result = [];
    for (const cmd of scene.commands || []) {
      if (!check(cmd.if, st)) continue;
      const targets = (cmd.targets || []).filter(t =>
        check(t.if, st) && !(t.once && st.used[this._tkey(cmd, t)]));
      if (targets.length === 0) continue;
      const choices = targets.map(t => ({ id: t.id, label: t.label, aliases: t.aliases, board: t.board }));
      const group = result.find(r => r.verb === cmd.verb);
      if (group) group.targets.push(...choices);
      else result.push({
        verb: cmd.verb,
        label: cmd.label || this.verbs[cmd.verb] || { ja: cmd.verb, en: cmd.verb },
        targets: choices,
      });
    }
    // "show/use <item>" targets are generated from the inventory when the
    // scene asks for them with { verb:"show", fromItems:true }.
    for (const cmd of scene.commands || []) {
      if (!cmd.fromItems || !check(cmd.if, st)) continue;
      const entry = result.find(r => r.verb === cmd.verb) || (() => {
        const e = { verb: cmd.verb, label: cmd.label || this.verbs[cmd.verb], targets: [] };
        result.push(e); return e;
      })();
      for (const id of st.items) {
        if (!entry.targets.some(t => t.id === id)) {
          entry.targets.push({ id, label: this.sc.items[id].name, aliases: this.sc.items[id].aliases });
        }
      }
    }
    return result;
  }

  /** Run a command. Returns output events. */
  act(verb, targetId) {
    const st = this.state;
    if (st.ending || st.pending) return [];
    const out = [];
    // Nested prompts form one command. Esc must also restore once flags, notes and time.
    // Lists contain immutable entries. Share those entries and the last checkpoint.
    const before = { ...st, flags: { ...st.flags }, visited: { ...st.visited },
      used: { ...st.used }, firedTriggers: { ...st.firedTriggers } };
    for (const key of ['items', 'notes', 'causes', 'timeline', 'log']) {
      if (st[key]) before[key] = st[key].slice();
    }
    if (st.pendingHeat) before.pendingHeat = structuredClone(st.pendingHeat);
    const cmd = (this.scene.commands || []).find(c => c.verb === verb && check(c.if, st)
      && ((c.targets || []).some(t => t.id === targetId) || c.fromItems));
    const target = cmd && (cmd.targets || []).find(t => t.id === targetId && check(t.if, st));
    if (target && !(target.once && st.used[this._tkey(cmd, target)])) {
      if (target.once) st.used[this._tkey(cmd, target)] = true;
      const vl = cmd.label || this.verbs[cmd.verb] || { ja: cmd.verb, en: cmd.verb };
      this._ctx = { ja: `${vl.ja}：${target.label?.ja ?? target.id}`, en: `${vl.en}: ${target.label?.en ?? target.id}` };
      this._run(target.actions || [], out);
    } else if (cmd?.fromItems && st.items.includes(targetId)) {
      this._run(cmd.fallback || [{ say: this.sc.meta.defaultResponse }], out);
    } else {
      this._run([{ say: this.sc.meta.defaultResponse }], out);
    }
    if (st.pending) Object.assign(st.pending, { before, cancel: true });
    return this._finish(out);
  }

  // These marks belong to the notebook and survive backing out of the travel decision.
  toggleDestination(index) {
    const st = this.state;
    const cards = this.sc.destinationCards;
    if (!cards?.[index]) return;
    const marks = new Set(st.excludedPlaces);
    if (!marks.delete(index) && marks.size < cards.length - 1) marks.add(index);
    st.excludedPlaces = [...marks];
    if (st.pending?.before) st.pending.before.excludedPlaces = st.excludedPlaces;
  }

  /** Pick option i of an open choice. */
  choose(i) {
    const st = this.state;
    if (!st.pending) return [];
    const { options, rest, scene, before } = st.pending;
    if (st.pending.ui === 'destinations' && st.excludedPlaces?.includes(i)) return [];
    const opt = options[i];
    if (!opt) return [];
    st.pending = null;
    const out = [];
    const sceneBefore = st.scene;
    // Decisions go on the timeline next to places, so a returning player sees what they chose (playtest 12/16 #12).
    if (opt.label) (st.timeline ||= []).push({ scene: st.scene, clock: st.clock, choice: opt.label });
    this._ctx = opt.label || this._ctx;
    this._run(opt.actions || [], out);
    // Remaining actions continue only if the choice did not move the player.
    if (st.scene === sceneBefore && sceneBefore === scene && !st.ending && !st.pending) {
      this._run(rest, out);
    }
    if (before && st.pending) Object.assign(st.pending, { before, cancel: true });
    return this._finish(out);
  }

  /** Close an open choice without picking, when the scenario allows it. */
  cancel() {
    const st = this.state;
    if (!st.pending?.cancel) return null;
    if (st.pending.before) this.state = { ...st.pending.before, theories: st.theories };
    else st.pending = null;
    return this._finish([]);
  }

  /** Status lights for a terminal choice: [{ label, on }]. */
  choiceStatus() {
    const p = this.state.pending;
    return (p?.status || []).map(x => ({ label: x.label, on: check(x.if, this.state) }));
  }

  /** Options of the open choice, filtered by condition. */
  choiceOptions() {
    const p = this.state.pending;
    return p ? p.options.map(o => ({ label: o.label, detail: o.detail || null })) : [];
  }

  // ---- internals ----

  _tkey(cmd, t) { return `${this.state.scene}/${cmd.verb}/${t.id}`; }

  _enter(sceneId, out) {
    const st = this.state;
    if (!this.sc.scenes[sceneId]) throw new Error('Unknown scene: ' + sceneId);
    st.scene = sceneId;
    const scene = this.sc.scenes[sceneId];
    // Scenes can pin the clock to a real date; time never runs backwards.
    if (scene.clockAt && scene.clockMode === 'set') {
      st.clock = Date.parse(scene.clockAt); // flashbacks and chapter starts may move the clock back
    } else if (scene.clockAt) {
      const at = Date.parse(scene.clockAt);
      // Data check for tools: arriving a day or more after the scene's real date
      // means some `time` value upstream is too large (time is in MINUTES).
      if (st.clock - at >= 86400000) this.warnings.push(`clock overshoot: entered ${sceneId} at ${new Date(st.clock).toISOString()}, clockAt ${scene.clockAt}`);
      st.clock = Math.max(st.clock, at);
    }
    // Scene checkpoints are taken before the visit is counted, so a retry
    // replays the scene exactly as the player first saw it.
    if (scene.checkpoint) this._checkpoint(out);
    const first = !st.visited[sceneId];
    st.visited[sceneId] = (st.visited[sceneId] || 0) + 1;
    out.push({ type: 'scene', scene: sceneId, clock: st.clock });
    (st.timeline ||= []).push({ scene: sceneId, clock: st.clock });
    if (st.timeline.length > 200) st.timeline.shift();
    this._run(first ? (scene.onEnter || []) : (scene.onReturn || scene.onEnter || []), out);
  }

  _cause(counter, delta, a) {
    const st = this.state;
    const label = a.cause || a.reason || this._ctx || null;
    (st.causes ||= []).push({ scene: st.scene, counter, delta, label, clock: st.clock });
    if (st.causes.length > 200) st.causes.shift();
  }

  _heat(delta, a, out) {
    const st = this.state;
    const max = this.sc.meta.heat?.max ?? 100;
    st.heat = Math.max(0, Math.min(max, st.heat + delta));
    this._cause('heat', delta, a);
    out.push({ type: 'heat', delta, value: st.heat, reason: a.cause || a.reason || this._ctx || null });
  }

  _bump(k, n, a, out) {
    const st = this.state;
    const def = this.sc.counters?.[k];
    let v = (st.flags[k] || 0) + n;
    if (def) v = Math.max(def.min ?? -Infinity, Math.min(def.max ?? Infinity, v));
    st.flags[k] = v;
    if (def?.track) this._cause(k, n, a);
    if (def?.visible) out.push({ type: 'counter', counter: k, delta: n, value: v });
  }

  /** Top causes of capture for the game-over screen. */
  topCauses(counter = 'heat', n = 3) {
    // Biggest contributors, shown in the order they happened.
    return (this.state.causes || []).filter(c => c.counter === counter && c.delta > 0)
      .map((c, i) => ({ ...c, i })).sort((a, b) => b.delta - a.delta).slice(0, n)
      .sort((a, b) => a.i - b.i).map(({ i, ...c }) => c);
  }

  _checkpoint(out) {
    const snap = JSON.parse(JSON.stringify({ ...this.state, checkpoint: undefined, log: [] }));
    this.state.checkpoint = snap;
    out.push({ type: 'checkpoint' });
  }

  _run(actions, out, depth = 0) {
    const st = this.state;
    for (let i = 0; i < actions.length; i++) {
      if (st.ending || st.pending) return;
      if (out.length > MAX_STEPS || depth > 50) throw new Error('Runaway script in scene ' + st.scene);
      const a = actions[i];
      if (a.view) out.push({ type: 'view', id: a.view });
      if (a.say) out.push({ type: 'say', text: a.say, speaker: a.speaker || null });
      if (a.settleHeat && st.pendingHeat?.[a.settleHeat]) {
        const pending = st.pendingHeat[a.settleHeat];
        delete st.pendingHeat[a.settleHeat];
        this._heat(pending.delta, pending, out);
      }
      if (a.set) {
        // R3 fail arcs: the choice that set fail_end is where it went wrong; the arc's own choices come later.
        if (a.set.fail_end && !st.failedAt) st.failedAt = { choice: this._ctx || null, scene: st.scene, clock: st.clock, ending: a.set.fail_end };
        Object.assign(st.flags, a.set);
      }
      // R3 staging: fade to black (the next scene or line fades back in) and timed holds.
      if (a.fade) out.push({ type: 'fade', dir: a.fade, ms: a.ms || 1200 });
      if (typeof a.pause === 'number') out.push({ type: 'pause', ms: a.pause });
      if (a.inc) for (const [k, n] of Object.entries(a.inc)) this._bump(k, n, a, out);
      if (a.heatFrom) {
        const { counter, factor = 1, reset = false } = a.heatFrom;
        const add = Math.round((st.flags[counter] || 0) * factor);
        if (reset) st.flags[counter] = this.sc.counters?.[counter]?.initial ?? 0;
        if (add) this._heat(add, a, out);
      }
      if (a.give && !st.items.includes(a.give)) {
        st.items.push(a.give);
        out.push({ type: 'item', item: a.give });
      }
      if (a.take) st.items = st.items.filter(x => x !== a.take);
      if (a.note) {
        const old = st.notes.find(n => n.id === a.note.id);
        if (!old) { st.notes.push(a.note); out.push({ type: 'note', note: a.note }); }
        else if (JSON.stringify(old.text) !== JSON.stringify(a.note.text)) {
          // Same id, new text: the note is revised in place and keeps what it said before (GD-DEDUCE-001 MIS_ notes).
          const rev = { ...a.note, was: old.text };
          st.notes[st.notes.indexOf(old)] = rev;
          out.push({ type: 'note', note: rev });
        }
      }
      if (typeof a.heat === 'number') {
        if (a.deferHeat) {
          // Trace still records the action immediately. Heat follows Ed's later reflection.
          const pending = st.pendingHeat ||= {};
          const entry = pending[a.deferHeat] ||= { delta: 0, reason: a.reason || a.cause };
          entry.delta += a.heat;
        } else this._heat(a.heat, a, out);
      }
      if (a.clockTo) {
        // Jump to a wall-clock moment the text names; never backwards.
        const to = Date.parse(a.clockTo);
        if (to > st.clock) { out.push({ type: 'time', dayBreak: a.dayBreak, noFade: a.noFade, clock: to, minutes: Math.round((to - st.clock) / 60000) }); st.clock = to; }
      }
      if (typeof a.time === 'number') {
        st.clock += a.time * 60000;
        out.push({ type: 'time', clock: st.clock, minutes: a.time });
      }
      if (a.sfx) out.push({ type: 'sfx', id: a.sfx });
      if (a.sting) out.push({ type: 'sting', id: a.sting });
      if (a.bgm !== undefined) out.push({ type: 'bgm', id: a.bgm });
      if (a.checkpoint) this._checkpoint(out);
      if (a.if !== undefined) {
        this._run(check(a.if, st) ? (a.then || []) : (a.else || []), out, depth + 1);
        if (this._suspend(actions, i)) return;
      }
      if (a.choice) {
        const options = a.choice.filter(o => check(o.if, st));
        st.pending = { options, rest: actions.slice(i + 1), scene: st.scene, prompt: a.prompt || null, ui: a.ui || null,
          status: a.status || null, cancel: !!a.cancel };
        if (a.travelView) st.pending.travelView = a.travelView;
        out.push({ type: 'choice', prompt: a.prompt || null, ui: a.ui || null });
        return;
      }
      if (a.ending) { this._end(a.ending, out); return; }
      if (a.goto) {
        this._triggers(out);
        if (st.ending) return;
        this._enter(a.goto, out);
        return;
      }
      this._triggers(out);
      if (this._suspend(actions, i)) return;
    }
  }

  // A choice opened by a nested block or a trigger pauses this list too:
  // the rest of it runs after the player picks.
  _suspend(actions, i) {
    const st = this.state;
    if (!st.pending || st.ending) return !!st.ending;
    st.pending.rest.push(...actions.slice(i + 1));
    return true;
  }

  _triggers(out) {
    const st = this.state;
    if (st.ending) return;
    const max = this.sc.meta.heat?.max ?? 100;
    if (st.heat >= max && this.sc.meta.heat?.captureEnding) {
      this._end(this.sc.meta.heat.captureEnding, out);
      return;
    }
    for (const tr of this.sc.triggers || []) {
      if (tr.once !== false && st.firedTriggers[tr.id]) continue;
      if (tr.scenes && !tr.scenes.includes(st.scene)) continue;
      if (!check(tr.if, st)) continue;
      st.firedTriggers[tr.id] = true;
      this._run(tr.actions || [], out, 1);
      if (st.ending) return;
    }
  }

  _end(id, out) {
    if (!this.sc.endings[id]) throw new Error('Unknown ending: ' + id);
    this.state.ending = id;
    this.state.endedBy = this._ctx || null; // the choice that decided it (blind-02 N9)
    this.state.pending = null;
    out.push({ type: 'ending', ending: id });
  }

  _finish(out) {
    const st = this.state;
    this._ctx = null;
    for (const e of out) if (e.type === 'say') st.log.push({ text: e.text, speaker: e.speaker });
    if (st.log.length > 60) st.log.splice(0, st.log.length - 60);
    return out;
  }

  /** Restore the last checkpoint after a capture. Returns output events, or null if none. */
  retry() {
    const snap = this.state.checkpoint;
    if (!snap) return null;
    const restored = JSON.parse(JSON.stringify(snap));
    restored.checkpoint = snap;
    // The notebook survives a retry: what the player learned stays learned.
    for (const n of this.state.notes) if (!restored.notes.some(x => x.id === n.id)) restored.notes.push(n);
    restored.theories = this.state.theories;
    this.state = restored;
    const out = [{ type: 'retry' }];
    this._enter(restored.scene, out);
    return this._finish(out);
  }
}

// ---------- mission board (R2 §1) ----------
// What the board shows right now, or null when the scenario has none or it is hidden.
// status: 'done' | 'open' (can be started) | 'locked'. An order note appears only once its
// deduction flag is set, so the board never gives the order away.
export function boardView(scenario, state) {
  const board = scenario.meta?.missionBoard;
  if (!board || !check(board.if, state)) return null;
  return board.tasks.map(t => ({
    id: t.id,
    label: t.label,
    status: check(t.done, state) && t.done != null ? 'done' : check(t.available, state) ? 'open' : 'locked',
    note: t.note && state.flags[t.note.flag] ? { text: t.note.text, after: t.note.after || [], before: t.note.before || [] } : null,
    hasNote: !!t.note,
  }));
}
