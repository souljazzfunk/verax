// 11 Logic Auditor — R4 precedence checker (D-017). Every visible option, prompt, line and board item must come after its prerequisite event.
// Run from snowden-game/:  node audit/regression_tests/precedence_check.mjs   (exit 1 if any S0/S1/S2 finding)
// Reads playthrough step scripts from narrative/tools/playthrough.mjs so it follows the scenario's own golden path.
import { readFileSync } from 'node:fs';
import { Engine, createState, boardView, check } from '../../src/js/engine.js';
const root = new URL('../../', import.meta.url);
const sc = JSON.parse(readFileSync(new URL('narrative/build/scenario.json', root)));
const pt = readFileSync(new URL('narrative/tools/playthrough.mjs', root), 'utf8');
const arr = n => JSON.parse(pt.match(new RegExp(`const ${n} = (\\[.*?\\]);`))[1]);
const [PRO, H1, CL, H2, C2, ESC, C3, C4] = ['PRO', 'H1', 'CL', 'H2', 'C2', 'ESC', 'C3', 'C4'].map(arr);
const GOLD = [...PRO, ...H1, ...CL, ...H2, ...C2, ...ESC, ...C3, ...C4];
// Canon (YAML) via a tiny JSON export made by the python side is avoided: we only need these tables.
const yaml = await import('node:child_process').then(cp => (p, q) => JSON.parse(cp.execFileSync('python3', ['-I', '-c',
  `import yaml,json,sys,datetime;print(json.dumps(yaml.safe_load(open(sys.argv[1])),default=str))`, p], { encoding: 'utf8', maxBuffer: 1 << 26 })));
const canonP = f => new URL('canon/' + f, root).pathname;
const GATES = yaml(canonP('deductions/hypothesis_matrix.yaml')).gates;
const INF = Object.fromEntries(yaml(canonP('deductions/inferences.yaml')).inferences.map(i => [i.id, i]));
const EV = Object.fromEntries(yaml(canonP('evidence/evidence_catalog.yaml')).evidence.map(e => [e.id, e]));
const findings = []; const F = (sev, id, msg) => findings.push({ sev, id, msg });
const TZ = { 'Pacific/Honolulu': -10, 'Asia/Hong_Kong': 8, 'Europe/Moscow': 4 };
const local = st => { const z = TZ[sc.scenes[st.scene].tz] ?? 0; return new Date(st.clock + z * 3600e3).toISOString().slice(0, 10); };

// ---------- helpers ----------
function fresh() { const e = new Engine(sc, createState(sc)); e.start(); return e; }
function clone(e) { const c = new Engine(sc, JSON.parse(JSON.stringify(e.state))); return c; }
function solve(e, t) {
  const has = (a, p) => JSON.stringify(a || []).includes(p);
  const c = e.state.pending.options.findIndex(o => has(o.actions, '"choice"')); if (c < 0) return false; e.choose(c);
  const g = e.state.pending?.options.findIndex(o => has(o.actions, `"inf_${t}":true`)); if (g == null || g < 0) return false; e.choose(g); return true;
}
function step(e, s, next) {
  if (typeof s === 'number') { if (!e.state.pending) return 'no-choice'; e.choose(s); return 'ok'; }
  if (e.state.pending) return 'pending';
  const [v, t] = s.split(':');
  if (!e.commands().some(c => c.verb === v && c.targets.some(x => x.id === t))) return v === 'think' && e.state.flags['inf_' + t] ? 'ok' : 'unavailable';   // already reasoned: skip
  e.act(v, t);
  if (v === 'think' && e.state.pending && typeof next !== 'number' && JSON.stringify(e.state.pending.options).includes(`"inf_${t}":true`)) solve(e, t);
  return 'ok';
}
function play(steps, e = fresh(), hook) {
  for (let i = 0; i < steps.length; i++) { if (e.state.ending) break; hook?.(e, steps[i], i); const r = step(e, steps[i], steps[i + 1]); if (r !== 'ok') return { e, stuck: `${steps[i]}: ${r} @${e.state.scene}` }; }
  return { e };
}

// =====================================================================================================
// Prerequisite sources, in order of authority:
//  1. explicit `after` on a target / choice option / line (D-017; 03 adds these). Shape: flag string or engine condition.
//  2. CONTENT rules below: inferred from what the text refers to. Each is an inference for 03 to encode as `after`.
//  3. NAME rule: a person may be named in an option or prompt only after a line has introduced them (learned per walk).
//  4. BOARD rule: in Hawaii, a 考える question must serve a board task that is open right now.
//  5. VERB rule (static): 考える holds questions only; waits, moves and decisions belong to other verbs.
// =====================================================================================================
const L = x => (x && typeof x === 'object') ? (x.en || '') : String(x ?? '');
const RULES = [
  { id: 'R-CLAPPER', re: /Clapper|Director (just )?(said|answered|told)|we don't collect|not wittingly|"No, sir/i, after: 'ev_clapper_testimony', minDate: '2013-03-12',
    why: "refers to Clapper's 12 Mar 2013 Senate answer; the player must have seen it on the break-room TV" },
  { id: 'R-ARTICLES', re: /Greenwald|Poitras|Binney/, after: { any: ['ev_poitras_binney_article', 'ev_cincinnatus_thread'] }, why: 'names a journalist Ed only knows from the saved articles', exemptVerbs: ['look'] },
  { id: 'R-GELLMAN', re: /Gellman|Washington Post|\bthe Post\b/, after: 'x7_got', why: 'Gellman and the Post enter through Poitras (R3G-001)' },
  { id: 'R-LEAKHUNT', re: /leak hunt|\bAP\b|Associated Press|Rosen/, after: 'ev_leak_hunt_speed', minDate: '2013-05-13', why: 'refers to the AP phone-records news (13 May 2013)' },
  { id: 'R-BOOZ', re: /Booz/, after: 'booz', why: 'the move to Booz Allen happens at the 30 Mar 2013 job change' },
  { id: 'R-HKCOURTS', re: /extradition|surrender agreement/i, after: { any: ['ev_hk_extradition_law', 'ev_drake_file', 'dest_cr'] }, why: 'Hong Kong extradition is learned on the research outing' },
  { id: 'R-TIBBO', re: /Tibbo/, after: 'esc_lawyer', why: 'Tibbo is named first in R2E-010' },
  { id: 'R-HARRISON', re: /Harrison/, after: 'met_harrison', why: 'Harrison is introduced in C3-05-050..052', exemptVerbs: [] },
  { id: 'R-STORY', re: /the (first )?(story|article) (ran|went live|is out|broke)|Verizon story/i, after: 'ev_headlines', why: 'refers to the first Guardian story (5 Jun 2013)' },
];
// board scope (D-017 ④): which board task each Hawaii question serves
const BOARD_OF = { i_poitras_safe: ['MB1'], i_crypto_required: ['MB2'], i_network_is_evidence: ['MB2'], check_keys: ['MB2', 'MB3'], i_verify_then_send: ['MB2', 'MB3'],
  i_let_journalists_judge: ['MB4'], i_carry_before_leave: ['MB5', 'MB7'], i_publish_after_exit: ['MB6'], i_where_first: ['MB6', 'MB8'], i_hk_buys_time: ['MB8'],
  i_true_cover: ['MB7'], i_ignorance_protects: ['MB9'], legal: [], i_internal_futile: [] };
const NAMES = ['Greenwald', 'Poitras', 'Gellman', 'MacAskill', 'Lindsay', 'Kay', 'Tibbo', 'Albert Ho', 'Harrison', 'Kucherena', 'Maricel', 'Ravin', 'Dilini', 'Saman', 'Wong', 'Drake', 'Binney', 'Clapper', 'Holder', 'Putin', 'Morales'];
// (a) pseudonyms, code names and program names: the first line that mentions one must DEFINE it ("Signed: X", "a program called X", "signing as X").
// A mention before that, in any line or menu, is a violation (R-CODENAME). "not yet / later / will" never defines.
const CODENAMES = ['Citizenfour', 'Cincinnatus', 'Verax', 'PRISM', 'LOVEINT', 'XKeyscore', 'Boundless Informant', 'Tempora', 'MUSCULAR', 'BULLRUN'];   // legal citations (Section 215) explain themselves
const defines = (text, n) => new RegExp(`(signed:?|signing as|sign(s|ed)? (it|off) as|called|name(d| for it)?:?|code ?name|known as|program,?)\\s*(the\\s+)?["'‘“]?${n}`, 'i').test(text) && !new RegExp(`(not yet|will|would|later|someday)[^.]{0,20}${n}`, 'i').test(text);   // a future name never defines
// (b) a pronoun or "another article / the same" before its referent in one action's lines
const ANAPHOR = /\b(she|her|he|him|his|another (article|piece|story|one)|the same (man|woman|reporter|journalist|filmmaker|article))\b/i;
const SPEAKER_NAME = Object.fromEntries(Object.entries(sc.characters).map(([k, v]) => [k, L(v.name ?? v)]));

// line text -> line id (for readable reports)
const LINE_ID = {}; const LINE_AFTER = {};   // a line may carry `after` in its yaml entry
for (const f of (await import('node:fs')).readdirSync(new URL('narrative/scenes/', root))) if (f.endsWith('.yaml')) {
  try { const y = yaml(new URL('narrative/scenes/' + f, root).pathname); (function walk(x) { if (Array.isArray(x)) x.forEach(walk); else if (x && typeof x === 'object') { if (x.id && typeof x.en === 'string') { LINE_ID[x.en] = x.id; if (x.after) LINE_AFTER[x.id] = x.after; } Object.values(x).forEach(walk); } })(y); } catch { /* skip */ }
}

// ---------- the walker ----------
const V = new Map();   // key -> violation
const add = (key, v) => { if (!V.has(key)) V.set(key, v); else V.get(key).hits++; };
const RAW = (sid, verb, id) => (sc.scenes[sid].commands || []).filter(c => c.verb === verb).flatMap(c => c.targets || []).find(t => t.id === id);
function visible(e) {   // what is on screen before the player acts
  const out = [];
  if (e.state.pending) { out.push({ kind: 'prompt', id: `${e.state.scene}/prompt`, text: L(e.state.pending.prompt), tgt: null });
    e.state.pending.options.forEach((o, j) => out.push({ kind: 'option', id: `${e.state.scene}/choice "${L(e.state.pending.prompt).slice(0, 40)}" #${j}`, text: L(o.label), tgt: o })); }
  else for (const c of e.commands()) for (const t of c.targets) out.push({ kind: c.verb, id: `${e.state.scene}/${c.verb}:${t.id}`, text: L(t.label), tgt: RAW(e.state.scene, c.verb, t.id) || t });   // the engine's view drops after/board: read the raw target
  if (e.state.scene === 'h_home' && !e.state.pending) for (const b of boardView(sc, e.state) || []) if (b.status === 'open') out.push({ kind: 'board', id: `board/${b.id}`, text: L(b.label) + (b.note ? ' / ' + L(b.note.text) : ''), tgt: null });
  return out;
}
function checkItem(e, it, walk, introduced) {
  const st = e.state; const ok = cond => check(cond, st);
  const own = it.tgt && (it.tgt.after ?? it.tgt.label?.after);
  if (own && !ok(own)) add(`EXPLICIT|${it.id}`, { rule: 'EXPLICIT', id: it.id, text: it.text, after: own, at: `${st.scene} ${local(st)}`, walk, hits: 1, why: 'explicit after' });
  if (!own) for (const r of RULES) if (r.re.test(it.text) && !(r.exemptVerbs || []).includes(it.kind)) {   // explicit `after` (D-017) wins over inference
    const need = r.after; const dateOk = !r.minDate || local(st) >= r.minDate;
    if (!ok(need) || !dateOk) add(`${r.id}|${it.id}`, { rule: r.id, id: it.id, text: it.text, after: need, at: `${st.scene} ${local(st)}${dateOk ? '' : ' (before ' + r.minDate + ')'}`, walk, hits: 1, why: r.why });
  }
  if (it.kind !== 'say' && it.kind !== 'look') for (const n of CODENAMES) if (it.text.includes(n) && !introduced.has(n))
    add(`R-CODENAME|${it.id}|${n}`, { rule: 'R-CODENAME', id: it.id, text: it.text, after: `a line that defines ${n}`, at: `${st.scene} ${local(st)}`, walk, hits: 1, why: `${n} appears in a menu before any line defines it` });
  if (it.kind !== 'say' && it.kind !== 'look') for (const n of NAMES) if (it.text.includes(n) && !introduced.has(n))
    add(`R-NAME|${it.id}|${n}`, { rule: 'R-NAME', id: it.id, text: it.text, after: `a line that introduces ${n}${FIRST_INTRO[n] ? ' (' + FIRST_INTRO[n] + ')' : ''}`, at: `${st.scene} ${local(st)}`, walk, hits: 1, why: `${n} is named before any line has introduced them` });
  const boardOf = it.tgt && (it.tgt.board !== undefined ? [].concat(it.tgt.board || []) : BOARD_OF[it.tgt.id]);   // data (`board` on the target) first, my map as fallback
  if (it.kind === 'think' && st.scene === 'h_home' && it.tgt && boardOf !== undefined) {
    const open = (boardView(sc, st) || []).filter(b => b.status === 'open').map(b => b.id); const serves = boardOf;
    if (!serves.some(b => open.includes(b))) add(`R-BOARD|${it.id}`, { rule: 'R-BOARD', id: it.id, text: it.text, after: serves.length ? `board task ${serves.join(' or ')} open` : 'a board task (none serves this question)', at: `${st.scene} ${local(st)} open: ${open.join(',')}`, walk, hits: 1, why: 'D-017 ④: questions only for board tasks open now' });
  }
}
const FIRST_INTRO = {};
function walkSteps(steps, e, walk, intro0 = [], onState = null) {
  const introduced = new Set(intro0); let out = [];
  const orig = e.act.bind(e), origC = e.choose.bind(e);
  let thinkFrom = null;   // R-THINKDATE: a 考える step (with its question's answers) must not change the date
  e.act = (...a) => { if (a[0] === 'think') thinkFrom = [local(e.state), e.state.scene, a[1]]; else thinkFrom = null; out = orig(...a) || []; dateGuard(); return out; };
  e.choose = (...a) => { out = origC(...a) || []; dateGuard(); return out; };
  const dateGuard = () => { if (thinkFrom && !e.state.ending && !/^fa_/.test(e.state.scene) && local(e.state) !== thinkFrom[0]) add(`R-THINKDATE|${thinkFrom[1]}/think:${thinkFrom[2]}`, { rule: 'R-THINKDATE', id: `${thinkFrom[1]}/think:${thinkFrom[2]}`, text: '', after: 'no date change inside 考える', at: `${thinkFrom[0]} -> ${local(e.state)}`, walk, hits: 1, why: 'D-017 ③: time passes only through 待つ' });
    if (!e.state.pending) thinkFrom = null; };
  const learn = () => {
    const says = out.filter(o => o.type === 'say').map(o => L(o.text));
    // (b) anaphora heuristic inside this batch
    for (let i = 0; i < says.length; i++) if (ANAPHOR.test(says[i]) && !NAMES.some(n => says[i].indexOf(n) >= 0 && says[i].indexOf(n) < says[i].search(ANAPHOR))) for (let j = i + 1; j < says.length; j++) for (const n of NAMES) {
      if (says[j].includes(n) && !introduced.has(n) && !says.slice(0, i + 1).some(x => x.includes(n))) { const a = LINE_ID[says[i]] || `"${says[i].slice(0, 40)}"`, b = LINE_ID[says[j]] || `"${says[j].slice(0, 40)}"`;
        add(`R-ANAPHOR|${a}|${b}`, { rule: 'R-ANAPHOR', id: `${a} before ${b}`, text: says[i], after: `put ${b} (introduces ${n}) before ${a}`, at: `${e.state.scene} ${local(e.state)} by ${lastStep}`, walk, hits: 1, why: `"${says[i].match(ANAPHOR)[0]}" comes before the line that introduces ${n} (suspect: check by reading)` }); } }
    // (a) code names in spoken lines
    for (const t of says) for (const n of CODENAMES) if (t.includes(n) && !introduced.has(n)) {
      if (defines(t, n)) introduced.add(n);
      else { const id = LINE_ID[t] || `${e.state.scene}/say "${t.slice(0, 50)}"`; add(`R-CODENAME|${id}|${n}`, { rule: 'R-CODENAME', id, text: t, after: `a line that defines ${n} (e.g. "Signed: ${n}")`, at: `${e.state.scene} ${local(e.state)} by ${lastStep}`, walk, hits: 1, why: `${n} is mentioned before it is defined` }); } }
    for (const o of out) if (o.type === 'say') { const t = L(o.text) + ' ' + (SPEAKER_NAME[o.speaker] || '');
    for (const n of NAMES) if (t.includes(n) && !introduced.has(n)) { introduced.add(n); if (walk === 'golden' && !FIRST_INTRO[n]) FIRST_INTRO[n] = LINE_ID[L(o.text)] || `"${L(o.text).slice(0, 40)}"`; }
    { const lid = LINE_ID[L(o.text)]; if (lid && LINE_AFTER[lid] && !check(LINE_AFTER[lid], e.state)) add(`EXPLICIT|${lid}`, { rule: 'EXPLICIT', id: lid, text: L(o.text), after: LINE_AFTER[lid], at: `${e.state.scene} ${local(e.state)}`, walk, hits: 1, why: 'explicit after on the line', by: lastStep }); }
    if (!(LINE_ID[L(o.text)] && LINE_AFTER[LINE_ID[L(o.text)]])) for (const r of RULES) if (r.re.test(L(o.text))) { const need = r.after; const dateOk = !r.minDate || local(e.state) >= r.minDate;
      if (!check(need, e.state) || !dateOk) { const id = LINE_ID[L(o.text)] || `${e.state.scene}/say "${L(o.text).slice(0, 50)}"`; add(`${r.id}|${id}`, { rule: r.id, id, text: L(o.text), after: need, at: `${e.state.scene} ${local(e.state)}${dateOk ? '' : ' (before ' + r.minDate + ')'}`, walk, hits: 1, why: r.why, by: lastStep }); } } } out = []; };
  let lastStep = '';
  const hook = (e2, s) => { learn(); onState?.(e2, introduced); for (const it of visible(e2)) checkItem(e2, it, walk, introduced); lastStep = `${e2.state.scene} ${s}`; };
  if (Array.isArray(steps)) { const r = play(steps, e, hook); learn(); return r; }
  // random walk
  for (let k = 0; k < steps && !e.state.ending; k++) { hook(e, '?');
    if (e.state.pending) { e.choose(rnd(e.state.pending.options.length)); continue; }
    const cm = e.commands().flatMap(c => c.targets.map(t => [c.verb, t.id])); if (!cm.length) break; const [v, t] = cm[rnd(cm.length)]; lastStep = `${e.state.scene} ${v}:${t}`; e.act(v, t); }
  learn();
}
let seed = 20261218; const rnd = n => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed % n; };

// Suspects read and accepted by 11 (rule|id): keep this list short and give the reason.
const ACCEPTED = { 'R-ANAPHOR|C2-08-090|R4N-002': '"he" is Ed in the newsreel voice (Ed has just left the Mira), not Wong' };
// ---------- self-test: the two bugs Laiken found on 12/18 must be caught ----------
if (!defines('To Greenwald. Signed: Cincinnatus.', 'Cincinnatus') || defines('To Greenwald. Not yet signed Citizenfour. For now: Cincinnatus.', 'Citizenfour')) { console.log('SELFTEST FAIL: code-name definer'); process.exitCode = 1; }
if (!ANAPHOR.test('Another article says she was stopped at airports again and again.')) { console.log('SELFTEST FAIL: anaphor'); process.exitCode = 1; }
// ---------- run: golden path, then random walks from every scene's first state on the golden path ----------
const snaps = []; const seenScene = new Set();
walkSteps(GOLD, fresh(), 'golden', [], (e2, intro) => { if (!seenScene.has(e2.state.scene) && !e2.state.pending) { seenScene.add(e2.state.scene); snaps.push([clone(e2), [...intro]]); } });
const WALKS = +(process.env.WALKS || 40), DEPTH = +(process.env.DEPTH || 80);
for (const [s0, intro] of snaps) for (let k = 0; k < WALKS; k++) walkSteps(DEPTH, clone(s0), 'random from ' + s0.state.scene, intro);

// ---------- VERB rule (static): 考える must hold questions only ----------
const hasKey = (x, keys) => x && typeof x === 'object' && (Array.isArray(x) ? x.some(v => hasKey(v, keys)) : keys.some(k => k in x) || Object.values(x).some(v => hasKey(v, keys)));
const REFLECT = /^(Remember|About|Something|Who|Is there|What|Why|How|Deduce)/; const CHECKLIKE = /^(Check|Look|Read)/;
for (const [sid, s] of Object.entries(sc.scenes)) for (const c of s.commands || []) if (c.verb === 'think') for (const t of c.targets || []) {
  if (/^(i|r)_/.test(t.id)) continue;
  const lbl = L(t.label); const time = hasKey(t.actions, ['time', 'clockTo']), go = hasKey(t.actions, ['goto']), dec = /^(Decide|Answer)/.test(lbl) || /^(decide|post)$/.test(t.id);
  if (dec) add(`R-VERB|${sid}/think:${t.id}`, { rule: 'R-VERB', id: `${sid}/think:${t.id}`, text: lbl, after: 'move to a decide verb (決める) — a decision, not a question', at: sid, walk: 'static', hits: 1, why: 'D-017 ③: 考える only produces a motive' });
  else if (time || go || !REFLECT.test(lbl)) add(`R-VERB|${sid}/think:${t.id}`, { rule: 'R-VERB', id: `${sid}/think:${t.id}`, text: lbl, after: CHECKLIKE.test(lbl) ? 'move to 調べる/使う (it is an action, not a question)' : `move to the 待つ (wait) verb${go ? ' — it also changes scene' : ''}`, at: sid, walk: 'static', hits: 1, why: 'D-017 ③: an action (waiting, time passing) inside 考える' });
}

// ---------- report ----------
for (const k of Object.keys(ACCEPTED)) V.delete(k);
const list = [...V.values()].sort((a, b) => a.rule.localeCompare(b.rule) || a.id.localeCompare(b.id));
const byRule = {}; for (const v of list) byRule[v.rule] = (byRule[v.rule] || 0) + 1;
const fmt = a => typeof a === 'string' ? a : JSON.stringify(a);
const md = ['# Precedence violations (generated by audit/regression_tests/precedence_check.mjs)', '', `Walks: golden path + ${WALKS} random walks x ${DEPTH} steps from ${snaps.length} scene entry states. Counts: ${JSON.stringify(byRule)}`, '',
  '| # | rule | item (scene/verb:id or line id) | text | proposed `after` | seen at | first walk | why |', '|---|---|---|---|---|---|---|---|',
  ...list.map((v, i) => `| ${i + 1} | ${v.rule} | \`${v.id}\` | ${v.text.replace(/\|/g, '/').slice(0, 90)} | \`${fmt(v.after).replace(/\|/g, '/')}\` | ${v.at} | ${v.walk} | ${v.why} |`)];
(await import('node:fs')).writeFileSync(new URL('audit/precedence_violations.md', root), md.join('\n') + '\n');
console.log(`precedence violations: ${list.length}`, JSON.stringify(byRule));
for (const v of list) console.log(`${v.rule}\t${v.id}\t${v.at}\t${v.walk}\t${fmt(v.after)}\t${v.text.slice(0, 80)}`);
process.exitCode = list.length || process.exitCode ? 1 : 0;
