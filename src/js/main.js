// Verax (formerly Snow Escape) UI controller. Renders engine output; never edits game state itself.
import { showTravelView } from './travel.js';
import { Engine, createState, assertLoadable, check, boardView } from './engine.js';
import { LANGS, UI, t, ui } from './i18n.js';
import { interpret } from './parser.js';
import * as save from './save.js';
import { Sound } from './sound.js';
import { PHOTO_CREDITS, CREDIT_NOTES, LICENSE_URL } from './credits.js';
import { mountBackdrop, unmountBackdrop, showScene, setHeat, setDimmed, setClock, cueFor, choiceCueFor, applyCue, enterScene, refreshStates, closeCutin, setPortrait } from './art.js';

const $ = (sel, root = document) => root.querySelector(sel);
const h = (tag, attrs = {}, ...kids) => {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v == null || v === false) continue;
    if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else if (k === 'class') el.className = v;
    else el.setAttribute(k, v === true ? '' : v);
  }
  for (const k of kids.flat()) if (k != null && k !== false) el.append(k.nodeType ? k : String(k));
  return el;
};

const SPEEDS = { slow: 45, normal: 18, instant: 0 };

const app = {
  sc: null, engine: null,
  lang: save.getPref('lang', (navigator.language || 'ja').startsWith('ja') ? 'ja' : 'en'),
  speed: save.getPref('speed', 'normal'),
  queue: [], waiting: false, typing: null, current: null,
  verb: null,          // selected verb while choosing a target
  overlay: null,       // function that re-renders the open overlay
};

const L = (pair) => t(pair, app.lang);
const U = (key) => ui(key, app.lang);

// ---------------- boot ----------------

async function boot() {
  const params = new URLSearchParams(location.search);
  app.sc = window.__SCENARIO__ || await (await fetch(params.get('scenario') || 'data/scenario.json')).json();
  document.title = L(app.sc.meta.title);
  app.build = buildStamp(app.sc);
  if (params.get('lang') && LANGS.includes(params.get('lang'))) app.lang = params.get('lang');
  document.documentElement.lang = app.lang;
  window.addEventListener('keydown', onKey);
  window.addEventListener('pointerdown', () => Sound.unlock(), { once: true });
  window.addEventListener('keydown', () => Sound.unlock(), { once: true });
  showTitle();
  app.play = play;
  window.__se = app; // debug/automation handle (Blind Playtester uses only the UI)
}

// ---------------- title ----------------

// A fingerprint of the scenario. Saves from another build are stale: their flags and places may
// not exist any more, and their place names can spoil a first play (Sonnet run 2 #1).
function buildStamp(sc) {
  const str = JSON.stringify(sc);
  let h1 = 0x811c9dc5;
  for (let i = 0; i < str.length; i++) { h1 ^= str.charCodeAt(i); h1 = Math.imul(h1, 0x01000193); }
  return (h1 >>> 0).toString(36);
}
const isCurrent = (rec) => rec?.meta?.build === app.build;
function latestCurrentSlot() {
  return save.SLOTS.map(s => ({ s, r: save.readSlot(s) })).filter(x => isCurrent(x.r))
    .sort((a, b) => b.r.savedAt - a.r.savedAt)[0]?.s ?? null;
}
function clearStaleSlots() { for (const s of save.SLOTS) { const r = save.readSlot(s); if (r && !isCurrent(r)) save.clearSlot(s); } }

function showTitle() {
  app.mode = 'title';
  app.overlay = null;
  unmountBackdrop();
  setDimmed(false);
  Sound.scene({ music: app.sc.meta.titleMusic || 'title', ambience: 'none' });
  const last = latestCurrentSlot();
  const root = $('#app');
  root.replaceChildren(h('main', { class: 'se-title' },
    langButton('se-title__lang'),
    app.sc.meta.titleImage && h('div', { class: 'se-title__bg', style: `background-image:url("${app.sc.meta.titleImage}")` }),
    h('div', { class: 'se-title__box se-glass' },
      h('div', { class: 'se-title__kicker' }, L(app.sc.meta.kicker) || 'A Web Adventure'),
      h('h1', { class: 'se-title__name' }, L(app.sc.meta.title)),
      h('p', { class: 'se-title__sub' }, L(app.sc.meta.subtitle)),
      last && h('button', { class: 'se-btn se-btn--primary', onclick: () => loadSlot(last) }, h('span', { class: 'se-key' }, '1'), U('title_continue')),
      h('button', { class: `se-btn ${last ? '' : 'se-btn--primary'}`, onclick: newGame }, h('span', { class: 'se-key' }, last ? '2' : '1'), U('title_new')),
      h('button', { class: 'se-btn', onclick: () => openMenu('load') }, h('span', { class: 'se-key' }, last ? '3' : '2'), U('title_load')),
      h('button', { class: 'se-btn se-btn--ghost', onclick: openCredits }, h('span', { class: 'se-key' }, last ? '4' : '3'), U('credits')),
      app.sc.meta.placeholder && h('div', { class: 'se-title__note' }, U('placeholder_note')),
    )));
}

function langButton(cls = '') {
  return h('button', { class: `se-btn se-btn--ghost ${cls}`, 'aria-label': U('lang_toggle_aria'), 'aria-keyshortcuts': 'L', title: U('lang_toggle_aria') + ' (L)', onclick: toggleLang }, U('lang_toggle'), h('kbd', { class: 'se-shortcut' }, 'L'));
}

function toggleLang() {
  app.lang = app.lang === 'ja' ? 'en' : 'ja';
  save.setPref('lang', app.lang);
  document.documentElement.lang = app.lang;
  document.title = L(app.sc.meta.title);
  if (app.mode === 'title') { showTitle(); return; }
  const sheet = $('#overlay') && app.overlay;
  renderGame();
  // Re-show a line only while it is still waiting; re-showing a finished line would mark it unread
  // and leave an open choice behind a Next button (Laiken 12/16: language switch mid-choice).
  if (app.current && app.waiting) showSay(app.current, true);
  else panelView()?.();
  if (sheet) sheet();
}

// What the player must answer behind any open sheet: the ending card or an open choice.
// Returns a function that draws it again, or null while lines still play or the normal menu is up.
function panelView() {
  const st = app.engine?.state;
  if (app.mode !== 'play' || !st || app.waiting || app.holding || app.queue.length) return null;
  if (st.ending) return () => showEnding(st.ending, true);
  if (st.pending) return () => renderChoice(st.pending);
  return null;
}

// ---------------- game ----------------

function newGame() {
  app.engine = new Engine(app.sc, createState(app.sc));
  startPlay(app.engine.start());
}

function startPlay(events) {
  app.office = false;
  showTravelView(null);
  app.shownClock = app.engine.state.clock;
  app.shownHeat = app.engine.state.heat;
  app.task = null; app.prevClock = null;
  app.mode = 'play';
  app.queue = []; app.waiting = false; app.current = null; app.verb = null;
  closeOverlay();
  renderGame();
  play(events);
}

function renderGame() {
  mountBackdrop();
  $('#app').replaceChildren(
    renderHud(),
    renderDock(),
    h('div', { class: 'se-game' },
      h('section', { class: 'se-stage' },
        h('div', { class: 'se-msg se-glass', id: 'msg', onclick: advance }),
        h('div', { class: 'se-sr', id: 'live', role: 'status', 'aria-live': 'polite', 'aria-atomic': 'true' })),
      h('nav', { class: 'se-cmds se-glass', id: 'cmds', 'aria-label': 'commands' })));
  renderScene();
  renderMsgIdle();
  renderCommands();
}

function scene() {
  const sc = app.sc.scenes[app.engine.state.scene];
  return app.office ? { ...sc, location: app.sc.scenes.p02_desk.location,
    sublocation: { ja: '作業フロア', en: 'Operations floor' }, music: 'facility', ambience: 'office_hum' } : sc;
}
function setOffice(active) {
  app.office = active;
  renderScene();
  refreshHud();
  const sc = scene();
  Sound.scene({ music: sc.music, ambience: sc.ambience, scene: active ? 'p02_desk' : app.engine.state.scene });
}

function renderScene() {
  const sc = scene();
  const id = app.office ? 'p02_desk' : app.engine.state.scene;
  enterScene(id);
  showScene(sc, { overlay: app.sc.meta.heat?.overlay, label: L(sc.location), sceneId: id })
    .then(() => refreshStates(id, app.engine.state, check));
  refreshHeatFx();
}

// Visual cues (assets/art/cues.json): close-ups and scene changes for a command or a choice.
function playCue(cue) {
  if (!cue) return;
  const id = app.engine.state.scene;
  applyCue(id, cue).then(changed => { if (changed) renderSceneArt(); else refreshStates(id, app.engine.state, check); });
}
function renderSceneArt() {
  const sc = scene(), id = app.engine.state.scene;
  showScene(sc, { overlay: app.sc.meta.heat?.overlay, label: L(sc.location), sceneId: id })
    .then(() => refreshStates(id, app.engine.state, check));
}

function formatClock(ms, tz, short = false) {
  const opts = short === 'phone'
    ? { timeZone: tz, month: 'numeric', day: 'numeric', hour: '2-digit', minute: '2-digit', hour12: false }
    : short
    ? { timeZone: tz, hour: '2-digit', minute: '2-digit', hour12: false, timeZoneName: 'short' }
    : { timeZone: tz || 'UTC', year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit', hour12: false, timeZoneName: 'short' };
  try { return new Intl.DateTimeFormat(app.lang === 'ja' ? 'ja-JP' : 'en-US', opts).format(ms); }
  catch { return new Date(ms).toISOString().slice(0, 16).replace('T', ' ') + ' UTC'; }
}

function renderHud() {
  const st = { ...app.engine.state, clock: app.shownClock, heat: app.shownHeat };
  const sc = scene();
  const max = app.sc.meta.heat?.max ?? 100;
  const level = heatLevel();
  return h('header', { class: 'se-hud se-glass', id: 'hud' },
    h('span', { class: 'se-hud__place' }, L(sc.location), sc.sublocation && h('small', {}, L(sc.sublocation))),
    h('span', { class: 'se-hud__clock se-hud__clock--long' }, formatClock(st.clock, sc.tz)),
    h('span', { class: 'se-hud__clock se-hud__clock--short' }, formatClock(st.clock, sc.tz, 'phone')),
    sc.tz !== 'Asia/Tokyo' && h('span', { class: 'se-hud__jst' }, formatClock(st.clock, 'Asia/Tokyo', true)),
    countdownChip(sc, st),
    h('span', { class: 'se-hud__spacer' }),
    h('span', { class: 'se-heat', 'data-level': level, title: U('heat_help'), 'aria-label': `${U('heat')} ${st.heat}/${max}` },
      h('span', { class: 'se-heat__lbl' }, U('heat')),
      h('span', { class: 'se-heat__bar' }, [0, 1, 2, 3, 4].map(i => h('span', { class: `se-heat__seg ${i < level ? 'on' : ''}` }))),
      h('span', { class: 'se-heat__num' }, st.heat)),
    h('span', { class: 'se-hud__actions' },
      boardView(app.sc, st) && h('button', { class: 'se-btn se-btn--board', onclick: () => openNotebook('board') }, U('board')),
      h('button', { class: 'se-btn', onclick: openLog, 'aria-keyshortcuts': 'H', title: U('log') + ' (H)' }, U('log')),
      h('button', { class: 'se-btn', onclick: () => openNotebook() }, U('notebook')),
      h('button', { class: 'se-btn', onclick: () => openMenu('main') }, U('menu'))),
    muteButton(),
    h('span', { class: 'se-hud__actions' }, langButton()));
}

// R2-23 mobile: on portrait phones the HUD keeps only status + mute, and the controls sit in a thumb-reach dock
// at the bottom (design/ux/mobile_spec.md). CSS shows either the HUD buttons or the dock, never both.
function renderDock() {
  const st = app.engine.state;
  const item = (icon, label, onclick, cls = '', extra = {}) => h('button', { class: `se-dock__btn ${cls}`, onclick, ...extra },
    h('span', { class: 'se-dock__ico', 'aria-hidden': 'true' }, icon), h('span', { class: 'se-dock__lbl' }, label));
  return h('nav', { class: 'se-dock se-glass', id: 'dock', 'aria-label': U('menu') },
    boardView(app.sc, st) && item('▦', U('board'), () => openNotebook('board'), 'se-dock__btn--board'),
    item('☷', U('log'), openLog),
    item('✎', U('notebook'), () => openNotebook()),
    item('☰', U('menu'), () => openMenu('main')),
    item('文A', U('lang_toggle'), toggleLang, '', { 'aria-label': U('lang_toggle_aria') }));
}

// R2-22: always-visible mute. Sound.mute() stores the choice in localStorage.
function muteButton() {
  const m = Sound.isMuted();
  return h('button', { class: `se-btn se-btn--ghost se-btn--mute${m ? ' is-muted' : ''}`, 'aria-pressed': m ? 'true' : 'false',
    'aria-label': U(m ? 'mute_off' : 'mute_on'), title: U(m ? 'mute_off' : 'mute_on') + ' (M)', onclick: toggleMute },
    speakerIcon(m), h('span', { class: 'se-mute__state' }, U(m ? 'sound_off' : 'sound_on')));
}
// R3-28: a drawn speaker (waves when on, a slash when off) instead of emoji, which render differently per OS.
function speakerIcon(muted) {
  const NS = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(NS, 'svg');
  for (const [k, v] of Object.entries({ viewBox: '0 0 24 24', width: '20', height: '20', 'aria-hidden': 'true', class: 'se-mute__ico',
    fill: 'none', stroke: 'currentColor', 'stroke-width': '2', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' })) svg.setAttribute(k, v);
  svg.innerHTML = '<path d="M4 9h4l5-4v14l-5-4H4z" fill="currentColor" stroke="none"/>' + (muted
    ? '<path d="M16 9l6 6M22 9l-6 6"/>'
    : '<path d="M16.5 8.5a5 5 0 0 1 0 7"/><path d="M19.5 5.5a9 9 0 0 1 0 13"/>');
  return svg;
}
function toggleMute() { Sound.mute(!Sound.isMuted()); $('.se-btn--mute')?.replaceWith(muteButton()); if ($('#overlay')) app.overlay?.(); }

// Scene countdown {until, label}: game time left, shown only; the scenario's own clock conditions decide.
function countdownChip(sc, st) {
  const cd = sc.countdown || (app.sc.meta.countdown?.scene === st.scene ? app.sc.meta.countdown : null);
  if (!cd?.until) return null;
  const left = Math.max(0, Math.round((Date.parse(cd.until) - st.clock) / 60000));
  const hh = Math.floor(left / 60), mm = String(left % 60).padStart(2, '0');
  return h('span', { class: 'se-hud__count', role: 'timer', title: L(cd.label), 'aria-label': `${L(cd.label)} ${hh}:${mm}` },
    h('span', { class: 'se-hud__count-lbl' }, L(cd.label) + ' '), h('span', { class: 'se-hud__count-ico', 'aria-hidden': 'true' }, '⏱'), `${hh}:${mm}`);
}

function heatLevel() {
  const max = app.sc.meta.heat?.max ?? 100;
  return Math.min(5, Math.ceil((app.shownHeat / max) * 5));
}

function refreshHeatFx() {
  setClock(app.shownClock, scene().tz);
  setHeat(app.shownHeat / (app.sc.meta.heat?.max ?? 100));
}

function refreshHud() {
  refreshHeatFx();
  const old = $('#hud');
  if (old) old.replaceWith(renderHud());
  $('#dock')?.replaceWith(renderDock());
}

// ---------------- message playback ----------------

function play(events, verb) {
  if (!app.queue.length && !app.waiting) app.batch = { said: false, scene: false, time: false };
  // Compare calendar days at the two locations, including late-night moves.
  const day = (clock, timeZone) => new Intl.DateTimeFormat('en-CA', { timeZone }).format(clock);
  const st = app.engine.state;
  let clock = app.shownClock, zone = app.prevZone || scene().tz;
  for (const e of events) {
    if (e.type === 'time' || e.type === 'scene') {
      const nextZone = e.scene ? app.sc.scenes[e.scene].tz : zone;
      const nextClock = e.clock ?? st.clock;
      const transition = e.type === 'scene' || verb === 'wait' || e.dayBreak;
      if (transition && !e.noFade && clock != null && day(clock, zone) !== day(nextClock, nextZone)) {
        const last = app.queue.at(-1);
        if (last?.type !== 'fade') app.queue.push({ type: 'fade', dir: 'out', ms: 650 });
        app.queue.push({ type: 'pause', ms: 1000 });
      }
      clock = nextClock;
      zone = nextZone;
    }
    app.queue.push(e);
  }
  pump();
}

// blind-02 N3: if a move or choice printed nothing, say where and when we are now.
// R3 staging. A hold stops the queue for a moment; S (skip) and reduced motion shorten it.
function hold(ms) {
  app.holding = true;
  $('#cmds')?.replaceChildren();
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  app.holdTimer = setTimeout(() => { app.holding = false; app.holdTimer = null; pump(); }, reduce ? Math.min(ms, 300) : ms);
}
function fadeOut(ms) {
  $('#fade')?.remove();
  const el = h('div', { class: 'se-fade', id: 'fade', 'aria-hidden': 'true', style: `transition-duration:${ms}ms` });
  document.body.append(el);
  requestAnimationFrame(() => requestAnimationFrame(() => el.classList.add('is-on')));
  Sound.fade('out', ms);
  hold(ms);
}
function fadeIn() {
  const el = $('#fade'); if (!el) return;
  el.id = ''; el.classList.remove('is-on');
  Sound.fade('in');
  setTimeout(() => el.remove(), 1300);
}

function narrateIfSilent() {
  const b = app.batch;
  if (!b || b.said || !(b.scene || b.time) || app.engine.state.pending || app.engine.state.ending) return;
  const sc = scene();
  const where = [L(sc.location), L(sc.sublocation)].filter(Boolean).join(' — ');
  const when = formatClock(app.engine.state.clock, sc.tz);
  $('#msg')?.replaceChildren(h('div', { class: 'se-msg__text se-msg__text--narr fade' }, b.scene ? `${where}\n${when}` : `— ${when} —`));
  app.batch = null;
}

function pump() {
  while (app.queue.length && !app.waiting && !app.holding) {
    const e = app.queue.shift();
    if ((e.type === 'say' || e.type === 'choice' || e.type === 'ending') && $('#fade')) fadeIn();
    switch (e.type) {
      case 'fade': if (e.dir === 'out') { fadeOut(e.ms); return; } fadeIn(); break;
      case 'pause': hold(e.ms); return;
      case 'view':
        closeCutin();
        if (e.id === 'office' || e.id === 'home') setOffice(e.id === 'office');
        else showTravelView(e.id);
        break;
      case 'scene': {
        showTravelView(null);
        app.shownClock = e.clock ?? app.engine.state.clock;
        // A new place starts with a clean message window (blind-01 F6).
        app.current = null;
        if (app.batch) app.batch.scene = true;
        // Going back in time reads as a flashback, said before the scene's first line (playtest 12/16 #4).
        if (app.prevClock && app.engine.state.clock < app.prevClock - 86400000) {
          const d = formatClock(app.engine.state.clock, scene().tz);
          app.queue.unshift({ type: 'say', text: { ja: `― 回想 ―　${d}`, en: `— Flashback — ${d}` } });
        }
        $('#msg')?.replaceChildren();
        refreshHud();
        renderScene();
        const sc = scene();
        Sound.clock(app.shownClock);
        Sound.scene({ music: sc.music, ambience: sc.ambience, scene: app.engine.state.scene });
        fadeIn();
        break;
      }
      case 'say': if (app.batch) app.batch.said = true; showSay(e); return;
      case 'item': toast(`${U('got_item')}: ${L(app.sc.items[e.item].name)}`, 'ok'); Sound.sfx('item_get'); break;
      case 'note':
        // A deduction that prints no line would only flash a toast; say it as Ed's thought first (Laiken 12/16).
        if (e.note.kind === 'guess' && app.batch && !app.batch.said) {
          app.queue.unshift({ type: 'say', speaker: 'ed_inner', text: { ja: `（${e.note.text.ja}）`, en: `(${e.note.text.en})` } }, e);
          break;
        }
        toast(`${U('new_note')}: ${L(e.note.text)}`); Sound.sfx('note_add'); break;
      case 'heat': showHeat(e); break;
      case 'time': app.shownClock = e.clock ?? app.engine.state.clock; if (app.batch) app.batch.time = true; refreshHud(); Sound.clock(app.shownClock); break;
      case 'checkpoint': if (autosave()) toast(U('checkpoint')); Sound.sfx('checkpoint'); break;
      case 'sfx': Sound.sfx(e.id); break;
      case 'sting': Sound.sting(e.id); break;
      case 'bgm': Sound.scene({ music: e.id ?? 'none' }); break;
      case 'choice': renderChoice(e); return;
      case 'ending': showEnding(e.ending); return;
    }
  }
  if (!app.waiting && !app.holding && app.mode === 'play') {
    if ($('#fade')) fadeIn();
    narrateIfSilent();
    closeCutin();
    setPortrait(null);
    refreshStates(app.engine.state.scene, app.engine.state, check);
    refreshHud();
    renderCommands();

  }
}

function showSay(e, instant = false) {
  app.current = e;
  app.waiting = true;
  const msg = $('#msg'); if (!msg) return;
  const speaker = e.speaker ? L(app.sc.characters?.[e.speaker]?.name) || e.speaker : null;
  setPortrait(e.speaker);
  const full = L(e.text);
  const live = $('#live'); if (live) live.textContent = speaker ? `${speaker}: ${full}` : full; // screen readers get the whole line at once
  const textEl = h('div', { class: `se-msg__text ${instant ? '' : 'fade'}` });
  msg.replaceChildren(speaker ? h('div', { class: 'se-msg__speaker' }, speaker) : '', textEl);
  renderCommands(); // dims commands while text is pending
  clearInterval(app.typing);
  const delay = SPEEDS[app.speed] ?? 18;
  if (instant || delay === 0) { textEl.textContent = full; doneTyping(); return; }
  let i = 0;
  app.typing = setInterval(() => {
    i += 1;
    textEl.textContent = full.slice(0, i);
    if (i % 3 === 0) Sound.sfx('text_blip');
    if (i >= full.length) doneTyping();
  }, delay);
  app.typingFull = () => { textEl.textContent = full; doneTyping(); };
}

function showHeat(e) {
  app.shownHeat = e.value;
  refreshHud();
  Sound.heat(app.shownHeat, app.sc.meta.heat?.max ?? 100);
  if (e.delta > 0) { heatBurst(e.delta, e.reason); toast(`${U('heat')} +${e.delta}${e.reason ? ' — ' + L(e.reason) : ''}`, 'danger', 4600); Sound.sfx('heat_up'); }
  // A precaution that lowers pursuit is shown too, in the 'fact' colour (Scenario 12/16 risk model).
  else if (e.delta < 0) { toast(`${U('heat')} −${-e.delta}${e.reason ? ' — ' + L(e.reason) : ''}`, 'ok'); Sound.sfx('crypto_ok'); }
}

function doneTyping() {
  // Let the player read the consequence before the meter moves.
  if (app.queue[0]?.type === 'heat' && app.queue[0].delta > 0) showHeat(app.queue.shift());
  clearInterval(app.typing); app.typing = null; app.typingFull = null;
  const msg = $('#msg');
  if (msg && !$('.se-msg__next', msg)) msg.append(h('span', { class: 'se-msg__next', 'aria-hidden': 'true' }, '▼'));
  msg?.scrollTo({ top: msg.scrollHeight });
}

function advance() {
  if (app.typingFull) { app.typingFull(); return; }
  if (!app.waiting || !app.current) return;
  app.waiting = false;
  $('.se-msg__next')?.remove();
  Sound.sfx('page');
  pump();
}

// Fast-forward to the next decision or menu (playtest 12/16 #11). Stops at any choice.
function skipLines() {
  // The final departure is continuous, with no menu between the knock and the credits.
  if (app.engine.state.scene === 'c4_07_outside') {
    if (app.holding) return;
    if (app.typingFull) app.typingFull();
    advance();
    if (app.typingFull) app.typingFull();
    return;
  }
  if (app.holdTimer) { clearTimeout(app.holdTimer); app.holdTimer = null; app.holding = false; pump(); }
  for (let i = 0; i < 300 && app.waiting && app.mode === 'play' && !$('#ending'); i++) {
    if (app.typingFull) app.typingFull();
    advance();
  }
}

function renderMsgIdle() {
  const msg = $('#msg'); if (!msg) return;
  const last = app.engine.state.log.at(-1);
  if (app.current && app.waiting) { showSay(app.current, true); return; }
  if (last) {
    const speaker = last.speaker ? L(app.sc.characters?.[last.speaker]?.name) : null;
    msg.replaceChildren(speaker ? h('div', { class: 'se-msg__speaker' }, speaker) : '', h('div', { class: 'se-msg__text' }, L(last.text)));
  } else msg.replaceChildren();
}

// ---------------- commands ----------------

// At home the notebook is the entry point. Other locations keep their local controls.
function homeBoard() {
  return app.engine.homeTasks();
}
function visibleCommands(tasks = homeBoard()) {
  if (!tasks) return app.engine.commands();
  // Pending choices temporarily hide commands, but do not finish the current task.
  if (!app.engine.state.pending && !tasks.some(t => t.id === app.task && t.status === 'open')) app.task = null;
  return tasks.find(t => t.id === app.task)?.commands || [];
}

function renderCommands() {
  const el = $('#cmds'); if (!el) return;
  const eng = app.engine;
  const busy = app.waiting || !!eng.state.pending || !!eng.state.ending;
  if (app.holding) { el.replaceChildren(); return; }
  const home = homeBoard();
  const cmds = visibleCommands(home);
  let head, list;
  const sel = app.verb && cmds.find(c => c.verb === app.verb);
  if (!sel) app.verb = null;
  // R2-03: object-first menu. Things and people on screen are listed directly; picking one shows what you
  // can do with it (or does it, when there is only one thing to do). Move and Think stay as groups.
  const objs = objectsOf(cmds);
  const obj = !sel && app.obj && objs.find(o => o.id === app.obj);
  if (!obj) app.obj = null;
  // NEW markers (blind-02 N6): options that appear after the player first saw this
  // place's menu are flagged until their target list has been opened.
  const st = eng.state;
  const seen = (st.seen ||= {});
  const key = (verb, id) => `${st.scene}/${verb}/${id}`;
  if (!busy && !seen['@' + st.scene]) {
    seen['@' + st.scene] = 1;
    for (const c of cmds) for (const tg of c.targets) seen[key(c.verb, tg.id)] = 1;
  }
  const isNew = (verb, id) => !seen[key(verb, id)];
  const badge = () => h('span', { class: 'se-new' }, U('new_badge'));
  // Lines still playing always show Next, even when a choice is already waiting behind them
  // (Laiken 12/16: the think submenu stayed on screen after 'come back at 10:20').
  const showsNext = app.waiting || (busy && !eng.state.pending);
  if (!showsNext && app.lastPanel === 'next') lockCommands(el);
  app.lastPanel = showsNext ? 'next' : 'menu';
  if (showsNext) {
    head = h('div', { class: 'se-cmds__head' }, '');
    list = h('div', { class: 'se-cmds__list' },
      h('button', { class: 'se-btn se-btn--primary', onclick: advance }, h('span', { class: 'se-key' }, '⏎'), U('next')),
      h('button', { class: 'se-btn se-btn--ghost', onclick: skipLines }, h('span', { class: 'se-key' }, 'S'), U('skip')));
  } else if (sel) {
    head = h('div', { class: 'se-cmds__head' }, `${L(sel.label)} — ${UI['target_prompt_' + sel.verb] ? U('target_prompt_' + sel.verb) : U('target_prompt')}`);
    list = h('div', { class: 'se-cmds__list se-cmds__list--targets' },
      sel.targets.map((tg, i) => h('button', { class: `se-btn${spotClass(tg.id)}`, 'data-pick': i + 1, title: spotTitle(tg.id), onclick: () => !locked() && doAct(sel.verb, tg.id) },
        h('span', { class: 'se-key' }, i + 1), L(tg.label), spotUses(tg.id) === 1 && h('small', { class: 'se-repeat' }, U('spot_used')), isNew(sel.verb, tg.id) && badge())),
      h('button', { class: 'se-btn se-btn--ghost', onclick: () => { Sound.sfx('ui_cancel'); app.verb = null; swapCommands(); } },
        h('span', { class: 'se-key' }, 'Esc'), U('back')));
  } else if (obj) {
    head = h('div', { class: 'se-cmds__head' }, `${L(obj.label)} — ${U('obj_prompt')}`);
    list = h('div', { class: 'se-cmds__list se-cmds__list--targets' },
      obj.acts.map((a, i) => h('button', { class: 'se-btn', 'data-pick': i + 1, onclick: () => !locked() && doAct(a.verb, a.tg.id) },
        h('span', { class: 'se-key' }, i + 1), L(a.verbLabel),
        L(a.tg.label) !== L(obj.label) && h('small', { class: 'se-obj__detail' }, L(a.tg.label)), isNew(a.verb, a.tg.id) && badge())),
      h('button', { class: 'se-btn se-btn--ghost', onclick: () => { Sound.sfx('ui_cancel'); app.obj = null; swapCommands(); } },
        h('span', { class: 'se-key' }, 'Esc'), U('back')));
  } else if (!eng.state.pending) {
    const selected = home?.find(t => t.id === app.task);
    head = h('div', { class: 'se-cmds__head' }, U('command_prompt'), selected ? '　' + L(selected.label) : '');
    const groups = cmds.filter(c => GROUP_VERBS.includes(c.verb));
    let n = 0;
    list = h('div', { class: 'se-cmds__list' },
      home && h('button', { class: 'se-btn', 'data-pick': ++n, onclick: () => !locked() && openNotebook('board') },
        h('span', { class: 'se-key' }, n), U('board')),
      objs.map(o => { const one = o.acts.length === 1 ? o.acts[0] : null; n += 1; return h('button', { class: 'se-btn se-obj', 'data-pick': n,
        onclick: () => !locked() && (one ? doAct(one.verb, one.tg.id) : pickObject(o)) },
        h('span', { class: 'se-key' }, n), L(o.label),
        h('small', { class: 'se-obj__verb' }, one ? L(one.verbLabel) : o.acts.map(a => L(a.verbLabel)).join(' / ')),
        o.acts.some(a => isNew(a.verb, a.tg.id)) && badge()); }),
      (app.newShown = objs.filter(o => o.acts.length === 1).map(o => key(o.acts[0].verb, o.acts[0].tg.id)), null),
      groups.map(c => { n += 1; return h('button', { class: 'se-btn se-btn--group', 'data-pick': n, onclick: () => !locked() && pickVerb(c) },
        h('span', { class: 'se-key' }, n), L(c.label), c.targets.some(tg => isNew(c.verb, tg.id)) && badge()); }));
  } else { // in-panel choice is rendered by renderChoice
    return;
  }
  const free = h('form', { class: 'se-free', onsubmit: onFree },
    h('label', { class: 'se-sr', for: 'free' }, U('free_input')),
    h('input', { id: 'free', name: 'free', autocomplete: 'off', placeholder: U('free_input'), disabled: busy || null }),
    h('button', { class: 'se-btn', type: 'submit', disabled: busy || null }, U('free_send')));
  el.replaceChildren(head, list, ...(home && !app.task ? [] : [free]), h('div', { class: 'se-cmds__help' }, U('keyboard_help')));
  const panel = sel ? 'targets:' + sel.verb : obj ? 'obj:' + obj.id : showsNext ? 'next' : 'verbs';
  if (app.kbNav) { if (app.lastFocusPanel !== panel) app.focusIdx = 0; app.lastFocusPanel = panel; restoreFocus(); }
  $('#msg')?.classList.toggle('is-stale', !!(sel || obj) && !app.waiting);
  if (sel) for (const tg of sel.targets) seen[key(sel.verb, tg.id)] = 1; // seen once listed
  if (obj) for (const a of obj.acts) seen[key(a.verb, a.tg.id)] = 1;
}

// When the Next button gives way to a menu in the same spot, ignore input
// briefly so a fast double click can't pick an option (blind-02 N5).
const LOCK_MS = 450;
function lockCommands(el) {
  app.lockUntil = performance.now() + LOCK_MS;
  el.classList.add('is-locked');
  setTimeout(() => el.classList.remove('is-locked'), LOCK_MS);
}
function locked() { return performance.now() < (app.lockUntil || 0); }

// R3-12 comms spots: 0 uses white, 1 yellow (been here before), 2 grey (burned).
function spotUses(id) { return id === 'spot_other' ? null : /^spot_/.test(id) ? +(app.engine.state.flags[id + '_uses'] || 0) : null; }
function spotClass(id) { const n = spotUses(id); return n == null ? '' : n >= 2 ? ' se-spot se-spot--burned' : n === 1 ? ' se-spot se-spot--used' : ' se-spot'; }
function spotTitle(id) { const n = spotUses(id); return n == null ? null : U(n >= 2 ? 'spot_burned' : n === 1 ? 'spot_used' : 'spot_fresh'); }

// Verbs that stay as a group button (a list of places, or of things to think about).
const GROUP_VERBS = ['move', 'think', 'wait', 'decide'];
// Things and people: every target of a non-group verb, merged by id across verbs, in menu order.
function objectsOf(cmds) {
  const out = []; const byId = new Map();
  for (const c of cmds) {
    if (GROUP_VERBS.includes(c.verb)) continue;
    for (const tg of c.targets) {
      let o = byId.get(tg.id);
      if (!o) { o = { id: tg.id, label: tg.label, acts: [] }; byId.set(tg.id, o); out.push(o); }
      o.acts.push({ verb: c.verb, verbLabel: c.label, tg });
    }
  }
  return out;
}
function pickObject(o) {
  markShown();
  Sound.sfx('ui_select');
  app.obj = o.id;
  swapCommands();
}

function pickVerb(c) {
  markShown();
  Sound.sfx('ui_select');
  // Always open the target list, even with one target, so nothing runs
  // without a second deliberate pick (playtest blind-01 F2).
  app.verb = c.verb;
  swapCommands();
}

// R3-18: a NEW mark goes once it has been on screen and the player made any pick.
function markShown() { const seen = app.engine?.state.seen; if (seen) for (const k of app.newShown || []) seen[k] = 1; app.newShown = []; }

function doAct(verb, target) {
  markShown();
  Sound.sfx('ui_move');
  app.verb = null; app.obj = null;
  app.lastCmd = { scene: app.engine.state.scene, verb, target };
  app.prevZone = scene().tz; app.prevClock = app.engine.state.clock;
  playCue(cueFor(app.engine.state.scene, verb, target));
  play(app.engine.act(verb, target), verb);
  renderCommands();
  if (target === 'dest' && scene() === app.sc.scenes.h_home) openDestinations();
}

function onFree(ev) {
  ev.preventDefault();
  const input = ev.target.free.value;
  const hit = interpret(input, visibleCommands(), app.engine.verbs);
  ev.target.free.value = '';
  ev.target.free.blur(); // hand number keys back to the menu (blind-01 F11)
  if (hit) doAct(hit.verb, hit.target);
  else {
    // Say what can be tried here, so a miss teaches the vocabulary (playtest 12/16 #9).
    const ex = visibleCommands().filter(c => ['look', 'talk', 'ask', 'move'].includes(c.verb)).flatMap(c => c.targets.slice(0, 1).map(tg => `${L(c.label || app.engine.verbs[c.verb])} ${L(tg.label)}`)).slice(0, 3);
    $('#msg').replaceChildren(h('div', { class: 'se-msg__text' }, U('free_unknown') + (ex.length ? `\n${U('free_examples')}: ${ex.join(' / ')}` : '')));
    Sound.sfx('ui_cancel');
  }
}

// ---------------- choices ----------------

function openDestinations(focus = 0) {
  const state = app.engine.state;
  const cards = app.sc.destinationCards;
  const excluded = state.excludedPlaces || [];
  const remaining = cards.length - excluded.length;
  const ja = app.lang === 'ja';
  const list = h('div', { class: 'se-destinations' });
  cards.forEach((card, i) => {
    const crossed = excluded.includes(i);
    const researched = check(card.clue, state);
    const text = crossed ? (ja ? '候補に戻す' : 'Restore') : (ja ? '候補から外す' : 'Rule out');
    const toggle = h('button', { class: 'se-btn', 'data-pick': i + 1,
      disabled: !crossed && remaining === 1,
      onclick: () => {
        app.engine.toggleDestination(i);
        openDestinations(i);
      } }, text);
    list.append(h('article', { class: crossed ? 'is-crossed' : '' },
      h('strong', {}, L(card.advantage)),
      h('div', {}, researched ? L(card.risk) : (ja ? '懸念点は未調査' : 'Risks still unknown')),
      researched && card.context && h('small', {}, L(card.context)),
      toggle));
  });
  const scroll = $('.se-destinations')?.parentElement.scrollTop || 0;
  modal(ja ? '行き先の候補　残り' + remaining + '件' : 'Destinations · ' + remaining + ' remaining', list);
  list.parentElement.scrollTop = scroll;
  const button = list.querySelector('[data-pick="' + (focus + 1) + '"]:enabled') || list.querySelector('button:enabled');
  button?.focus({preventScroll: true});
  app.overlay = () => openDestinations(focus);
}

function renderChoice(e) {
  const opts = app.engine.choiceOptions();
  const destinations = e.ui === 'destinations';
  const excluded = destinations ? app.engine.state.excludedPlaces || [] : [];
  const pick = (i) => { Sound.sfx('ui_select'); closeTerminal(); $('#msg')?.replaceChildren();
    const lc = app.lastCmd; if (lc) playCue(choiceCueFor(lc.scene, lc.verb, lc.target, i));
    app.prevZone = scene().tz; app.prevClock = app.engine.state.clock;
    play(app.engine.choose(i), lc?.verb); };
  // Full-screen choice panels: the green terminal, the laptop screen (R2-02) and the passport counter (R2-14/15).
  if (['terminal', 'laptop', 'counter'].includes(e.ui)) {
    const kind = e.ui;
    const draw = () => {
      closeTerminal();
      const opsList = opts.map((o, i) => h('button', { class: 'se-btn', 'data-pick': i + 1, onclick: () => !locked() && pick(i) },
            h('span', { class: 'se-key' }, i + 1), h('span', {}, L(o.label), o.detail && h('small', {}, L(o.detail)))));
      const status = app.engine.choiceStatus().length > 0 && h('div', { class: 'se-terminal__status' },
        app.engine.choiceStatus().map(x => h('span', { class: x.on ? 'on' : '' }, `${L(x.label)} ${x.on ? '●' : '○'}`)));
      const cancel = app.engine.state.pending?.cancel && h('button', { class: 'se-btn', 'data-cancel': '1', onclick: cancelChoice },
        h('span', { class: 'se-key' }, 'Esc'), U('back'));
      const bar = kind === 'counter'
        ? h('div', { class: 'se-terminal__bar' }, `${L(scene().location)} — ${formatClock(app.engine.state.clock, scene().tz)}`)
        : h('div', { class: 'se-terminal__bar' }, `${formatClock(app.engine.state.clock, scene().tz)} — ${L(scene().location)} — ${U('heat').toUpperCase()} ${app.engine.state.heat}`);
      const prompt = h('div', { class: 'se-terminal__prompt' }, L(e.prompt));
      const body = kind === 'counter'
        ? [bar, h('div', { class: 'se-counter__glass', 'aria-hidden': 'true' }), h('div', { class: 'se-counter__desk' }, prompt, status, opsList, cancel)]
        : [bar, status, prompt, ...opsList, cancel];
      document.body.append(h('div', { class: `se-terminal se-terminal--${kind}`, id: 'terminal', role: 'dialog', 'aria-modal': 'true' },
        h('div', { class: 'se-terminal__box', tabindex: '-1' }, body)));
      Sound.sfx(kind === 'counter' ? 'page' : 'typing');
      setDimmed(true);
      $('#terminal .se-terminal__box')?.focus(); // never an option: Enter must not pick (playtest 12/16 #1)
      app.focusIdx = 0; restoreFocus(); // keyboard players keep a visible focus on the first option
      lockCommands($('#terminal'));
    };
    app.overlay = draw;
    draw();
    return;
  }
  const el = $('#cmds');
  if (app.lastPanel === 'next') lockCommands(el);
  app.lastPanel = 'menu';
  if (e.prompt) $('#msg').replaceChildren(h('div', { class: 'se-msg__text' }, L(e.prompt)));
  // The question heads its own options, so a nested step (e.g. 決め手は？) never reads as a generic menu.
  el.replaceChildren(h('div', { class: 'se-cmds__head' }, e.prompt ? L(e.prompt) : U('command_prompt')),
    h('div', { class: 'se-cmds__list se-cmds__list--targets' },
      destinations && h('button', { class: 'se-btn se-btn--ghost', onclick: () => openDestinations() },
        app.lang === 'ja' ? '候補のカードを見直す' : 'Review destination cards'),
      opts.map((o, i) => !excluded.includes(i) && h('button', { class: 'se-btn', 'data-pick': i + 1, onclick: () => !locked() && pick(i) },
        h('span', { class: 'se-key' }, i + 1), L(o.label))),
      // Esc puts the whole command aside, including nested prompts.
      app.engine.state.pending?.cancel && h('button', { class: 'se-btn se-btn--ghost', onclick: cancelChoice },
        h('span', { class: 'se-key' }, 'Esc'), U('back'))));
  app.overlay = () => renderChoice(e);
  app.focusIdx = 0; restoreFocus();
}

function cancelChoice() {
  if (!app.engine.cancel()) return;
  clearInterval(app.typing);
  clearTimeout(app.holdTimer);
  app.holding = false;
  app.holdTimer = app.typingFull = app.batch = app.lastCmd = app.obj = null;
  fadeIn();
  closeCutin();
  setPortrait(null);
  startPlay([]);
  Sound.clock(app.shownClock);
  Sound.scene({ music: scene().music, ambience: scene().ambience, scene: app.engine.state.scene });
  Sound.sfx('ui_cancel');
}

function closeSheet() {
  const review = $('.se-destinations');
  $('#overlay')?.remove();
  app.overlay = panelView();
  setDimmed(!!$('#terminal'));
  if (app.engine?.state.ending && !$('#ending')) app.overlay?.(); // Load was opened from the ending and closed again
  if (review && app.engine.state.pending?.ui === 'destinations') renderChoice(app.engine.state.pending);
  anchorSoon();
}
function closeTerminal() { $('#terminal')?.remove(); app.overlay = null; setDimmed(!!$('#overlay')); }

function clearToasts() { $('#toasts')?.replaceChildren(); }

// Verb/target swaps animate with View Transitions where the browser has them.
function swapCommands() {
  if (document.startViewTransition && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    // A fast second key press skips the running transition; that rejection is expected.
    // The update runs a frame later; a key pressed meanwhile must not hit the old list (playtest 12/16).
    app.swapPending = true;
    const vt = document.startViewTransition(() => { if (app.swapPending) { app.swapPending = false; renderCommands(); } });
    vt.ready.catch(() => {}); vt.finished.catch(() => {});
  }
  else renderCommands();
}

// ---------------- endings ----------------

function showEnding(id, again = false) {
  const end = app.sc.endings[id];
  const type = end.type || 'neutral';
  const lost = type === 'captured' || type === 'failed';
  if (!again) {
    Sound.ending(lost ? 'captured' : type === 'escaped' ? 'escaped' : 'neutral');
    if (type !== 'captured') save.writeSlot('auto', app.engine.state, slotMeta());
  }
  clearToasts();
  const draw = () => {
    $('#ending')?.remove();
    const stamp = { captured: U('caught'), escaped: U('escaped'), failed: U('failed') }[type] || U('ending');
    document.body.append(h('div', { class: `se-ending se-ending--${type}`, id: 'ending', role: 'dialog', 'aria-modal': 'true' },
      h('div', { class: 'se-ending__box' },
        h('div', { class: 'se-ending__stamp' }, stamp),
        h('div', { class: 'se-ending__title' }, L(end.title)),
        end.by && h('div', { class: 'se-ending__by' }, L(end.by)),
        h('div', { class: 'se-ending__text' }, L(end.text)),
        lost && decidingChoice(),
        lost && causesList(),
        epilogue(id, type),
        lost && app.engine.state.checkpoint &&
          h('button', { class: 'se-btn se-btn--primary', 'data-pick': 1, onclick: retry }, h('span', { class: 'se-key' }, '1'), U(app.engine.state.failedAt ? 'retry_arc' : 'retry')),
        h('button', { class: 'se-btn', 'data-pick': lost ? 2 : 1, onclick: () => { $('#ending')?.remove(); openMenu('load'); } }, U('load')),
        h('button', { class: 'se-btn se-btn--ghost', onclick: () => { $('#ending')?.remove(); showTitle(); } }, U('to_title')))));
    $('#ending .se-btn')?.focus();
  };
  app.overlay = draw;
  draw();
}

function decidingChoice() {
  const st = app.engine.state;
  // R3 fail arcs: name the decision that started the slide, not the last move inside it.
  if (st.failedAt?.choice) return h('div', { class: 'se-ending__decider se-ending__decider--arc' },
    h('span', {}, U('went_wrong')), h('b', {}, L(st.failedAt.choice)),
    h('small', {}, `${L(app.sc.scenes[st.failedAt.scene]?.location) || ''} · ${formatClock(st.failedAt.clock, app.sc.scenes[st.failedAt.scene]?.tz)}`));
  const by = st.endedBy;
  if (!by) return null;
  return h('div', { class: 'se-ending__decider' }, h('span', {}, U('decided_by')), h('b', {}, L(by)));
}

// Endings found on this device, for the "other endings" hint (blind-02 N17).
function endingsFound(add) {
  let set = [];
  try { set = JSON.parse(save.getPref('endings', '[]')); } catch { /* reset */ }
  if (add && !set.includes(add)) { set.push(add); save.setPref('endings', JSON.stringify(set)); }
  return set;
}

function epilogue(id, type) {
  const st = app.engine.state;
  const found = endingsFound(id).filter(e => app.sc.endings[e]).length;
  const total = Object.keys(app.sc.endings).length;
  const startMs = Date.parse(app.sc.meta.startTime);
  const days = Math.max(0, Math.round((st.clock - startMs) / 86400000));
  const facts = st.notes.length;
  const lines = [
    h('div', { class: 'se-epi__stats' },
      h('span', {}, h('b', {}, days), U('epi_days')),
      h('span', {}, h('b', {}, facts), U('epi_facts')),
      h('span', {}, h('b', {}, `${found}/${total}`), U('epi_endings'))),
    found < total && h('div', { class: 'se-epi__hint' }, U('epi_more')),
  ];
  if (type === 'escaped' || type === 'neutral') {
    lines.push(h('div', { class: 'se-epi__credits' }, U('epi_credits'), ' ',
      h('button', { class: 'se-btn se-btn--ghost', onclick: openCredits }, U('credits'))));
  }
  return h('div', { class: 'se-epi' }, lines);
}

function causesList() {
  const top = app.engine.topCauses('heat', 3);
  if (!top.length) return null;
  return h('div', {},
    h('div', { class: 'se-ending__causes-head' }, U('causes')),
    h('ol', { class: 'se-ending__causes' }, top.map(c => h('li', {},
      `${L(c.label) || L(app.sc.scenes[c.scene].location)} `, h('b', {}, `+${c.delta}`),
      h('small', {}, ` ${L(app.sc.scenes[c.scene].location)} · ${formatClock(c.clock, app.sc.scenes[c.scene].tz)}`)))));
}

function retry() {
  $('#ending')?.remove();
  const events = app.engine.retry();
  if (events) startPlay(events);
}

// ---------------- save / load / menu ----------------

function slotMeta() {
  const st = app.engine.state;
  return { scene: st.scene, location: scene().location, clock: st.clock, tz: scene().tz, heat: st.heat, build: app.build };
}

function autosave() {
  if (!app.engine || app.engine.state.ending) return true;
  const ok = save.writeSlot('auto', app.engine.state, slotMeta());
  if (!ok) toast(U('save_failed'), 'danger');
  return ok;
}

function loadSlot(slot) {
  const rec = save.readSlot(slot);
  if (!rec) return;
  try { loadState(rec.state); } catch { toast(U('load_bad'), 'danger'); }
}

function loadState(state) {
  assertLoadable(app.sc, state); // refuse before touching the current game
  app.engine = new Engine(app.sc, state);
  closeOverlay();
  $('#ending')?.remove();
  startPlay([]);
  if (state.ending) { showEnding(state.ending, true); return; }
  if (state.pending?.rest.some(a => a.view === 'home')) setOffice(true);
  if (state.pending?.travelView) showTravelView(state.pending.travelView);
  if (state.pending) renderChoice({ prompt: state.pending.prompt, ui: state.pending.ui });
  else if (state.log.length) openRecap();
}

function closeOverlay() { $('#overlay')?.remove(); closeTerminal(); }

function modal(title, body, onClose) {
  $('#overlay')?.remove();
  const close = () => { closeSheet(); onClose?.(); };
  setDimmed(true);
  const ov = h('div', { class: 'se-overlay', id: 'overlay', role: 'dialog', 'aria-modal': 'true', onclick: (e) => { if (e.target === ov) close(); } },
    h('div', { class: 'se-modal se-glass' },
      h('div', { class: 'se-sheet__grip', 'aria-hidden': 'true' }),
      h('div', { class: 'se-row' }, h('h2', { style: 'flex:1' }, title), h('button', { class: 'se-btn se-btn--ghost', onclick: close }, U('close'))),
      body));
  document.body.append(ov);
  sheetSwipe(ov, close);
  ($('.se-board__task.is-open button', ov) || $('.se-modal button', ov))?.focus();
}

// R2-23: on phones the modal is a bottom sheet; a downward drag that starts on its head closes it.
function sheetSwipe(ov, close) {
  const sheet = $('.se-modal', ov); let y0 = null, dy = 0;
  sheet.addEventListener('touchstart', (e) => { const t = e.target; y0 = (t.closest('.se-sheet__grip') || (t.closest('.se-row') && !t.closest('button'))) && sheet.scrollTop <= 0 ? e.touches[0].clientY : null; dy = 0; }, { passive: true });
  sheet.addEventListener('touchmove', (e) => { if (y0 == null) return; dy = Math.max(0, e.touches[0].clientY - y0); sheet.style.transform = `translateY(${dy}px)`; }, { passive: true });
  sheet.addEventListener('touchend', () => { if (y0 == null) return; y0 = null; sheet.style.transform = ''; if (dy > 90) close(); });
}

function slotLabel(slot) {
  const rec = save.readSlot(slot);
  const name = slot === 'auto' ? U('autosave') : `${U('slot')} ${slot}`;
  if (!rec) return [h('span', {}, name), h('small', {}, U('empty'))];
  if (!isCurrent(rec)) return [h('span', {}, name), h('small', {}, U('stale_save'))];
  return [h('span', {}, `${name} — ${L(rec.meta.location)}`), h('small', {}, `${formatClock(rec.meta.clock, rec.meta.tz)} · ${U('heat')} ${rec.meta.heat}`)];
}

function openMenu(tab = 'main') {
  const draw = () => {
    const inGame = app.mode === 'play' && app.engine;
    const parts = [];
    if (tab === 'main' && inGame) {
      parts.push(h('div', { class: 'se-row' },
        h('button', { class: 'se-btn', onclick: () => { tab = 'save'; draw(); } }, U('save')),
        h('button', { class: 'se-btn', onclick: () => { tab = 'load'; draw(); } }, U('load')),
        h('button', { class: 'se-btn', onclick: () => openRecap() }, U('recap')),
        h('button', { class: 'se-btn', onclick: openCredits }, U('credits')),
        h('button', { class: 'se-btn se-btn--ghost', onclick: () => { closeOverlay(); showTitle(); } }, U('to_title'))));
      parts.push(h('h3', {}, U('text_speed')), h('div', { class: 'se-row' },
        Object.keys(SPEEDS).map(k => h('button', { class: 'se-btn', 'aria-pressed': app.speed === k ? 'true' : 'false',
          onclick: () => { app.speed = k; save.setPref('speed', k); draw(); } }, (app.speed === k ? '● ' : '') + U('speed_' + k)))));
      parts.push(h('h3', {}, U('sound')), h('div', { class: 'se-row' },
        h('button', { class: 'se-btn', 'aria-pressed': Sound.isMuted() ? 'false' : 'true', onclick: () => { toggleMute(); draw(); } }, U(Sound.isMuted() ? 'off' : 'on'))),
        h('div', { class: 'se-volumes' }, ['master', 'music', 'sfx', 'amb'].map(bus => h('label', { class: 'se-volume' },
          h('span', {}, U('vol_' + bus)),
          h('input', { type: 'range', min: 0, max: 100, value: Math.round(Sound.getVolume(bus) * 100),
            oninput: (e) => Sound.setVolume(bus, e.target.value / 100) })))));
    }
    if (tab === 'save' && inGame) {
      parts.push(h('div', { class: 'se-list' }, ['1', '2', '3'].map(s =>
        h('button', { class: 'se-btn se-slot', onclick: () => { const ok = save.writeSlot(s, app.engine.state, slotMeta()); toast(U(ok ? 'saved' : 'save_failed'), ok ? 'ok' : 'danger'); draw(); } }, slotLabel(s)))));
      const code = save.encodeSave(app.engine.state);
      const ta = h('textarea', { class: 'se-textarea se-code', readonly: true, rows: 2, onclick: (e) => e.target.select() }, code);
      // One tap copies. Inside a sandboxed frame the Clipboard API can be refused, so fall back to a selection copy.
      const copy = () => (navigator.clipboard?.writeText(code) || Promise.reject()).catch(() => { ta.select(); if (!document.execCommand('copy')) throw 0; })
        .then(() => toast(U('copied'), 'ok'), () => { ta.select(); toast(U('copy_manual')); });
      parts.push(h('h3', {}, U('export_save')),
        h('button', { class: 'se-btn se-btn--primary', onclick: copy }, U('copy_code')), ta);
    }
    if (tab === 'load') {
      parts.push(h('div', { class: 'se-list' }, save.SLOTS.map(s =>
        h('button', { class: 'se-btn se-slot', disabled: isCurrent(save.readSlot(s)) ? null : true, onclick: () => loadSlot(s) }, slotLabel(s)))));
      if (save.SLOTS.some(s => { const r = save.readSlot(s); return r && !isCurrent(r); }))
        parts.push(h('button', { class: 'se-btn se-btn--ghost', onclick: () => { clearStaleSlots(); toast(U('stale_cleared'), 'ok'); draw(); } }, U('stale_clear')));
      const ta = h('textarea', { class: 'se-textarea', placeholder: U('import_prompt') });
      parts.push(h('h3', {}, U('import_save')), ta, h('button', { class: 'se-btn', onclick: () => {
        try { loadState(save.decodeSave(ta.value, app.sc.meta.id)); } catch { toast(U('import_bad'), 'danger'); }
      } }, U('load')));
    }
    if (tab !== 'main' && inGame) parts.unshift(h('button', { class: 'se-btn se-btn--ghost', onclick: () => { tab = 'main'; draw(); } }, '← ' + U('back')));
    modal(tab === 'save' ? U('save') : tab === 'load' ? U('load') : U('menu'), parts);
    app.overlay = draw;
  };
  draw();
}

// Credits, including the photo licences the portraits require (Art v0.5).
function openCredits() {
  modal(U('credits'), [
    h('p', { class: 'se-credits__lead' }, U('epi_credits')),
    h('h3', {}, U('photo_credits')),
    h('p', {}, L(CREDIT_NOTES.portraits)),
    h('ul', { class: 'se-list se-credits' }, PHOTO_CREDITS.map(c => h('li', {},
      h('b', {}, c.who), ' — ', h('a', { href: c.url, target: '_blank', rel: 'noopener' }, 'Wikimedia Commons'),
      `, ${c.author}, `, h('a', { href: LICENSE_URL[c.license], target: '_blank', rel: 'noopener license' }, c.license),
      c.sa ? ` (${U('share_alike')})` : ''))),
    h('p', {}, L(CREDIT_NOTES.sa)), h('p', {}, L(CREDIT_NOTES.original)), h('p', {}, L(CREDIT_NOTES.maps)),
  ]);
  app.overlay = openCredits;
}

function openLog() {
  // Engine actions can emit several lines at once. Keep queued dialogue out of history.
  const unseen = new Set(app.queue.filter(e => e.type === 'say').map(e => e.text));
  const entries = app.engine.state.log.filter(e => !unseen.has(e.text)).reverse();
  modal(U('log'), [h('ul', { class: 'se-list' }, entries.map(e => h('li', {},
    e.speaker && h('b', {}, (L(app.sc.characters?.[e.speaker]?.name) || e.speaker) + ' '), L(e.text))))]);
  app.overlay = openLog;
}

function openNotebook(tab = 'notes') {
  const draw = () => {
    const st = app.engine.state;
    const selectable = !app.waiting && !app.holding && !st.pending && homeBoard();
    const board = selectable || boardView(app.sc, st);
    const isComms = (n) => /^COMMS_/.test(n.id || '');
    const comms = st.notes.filter(isComms);
    const tabs = [...(board ? ['board'] : []), 'notes', ...(comms.length ? ['comms'] : []), 'theories', 'items', 'timeline'];
    if (!tabs.includes(tab)) tab = 'notes';
    const tabBar = h('div', { class: 'se-tabs', role: 'tablist' }, tabs.map(k =>
      h('button', { class: 'se-tab', role: 'tab', 'aria-selected': tab === k ? 'true' : 'false', onclick: () => { tab = k; draw(); } },
        U(k))));
    let body;
    if (tab === 'comms') body = comms.slice().reverse().map(n => h('li', { class: 'se-comms' }, n.was && h('s', { class: 'se-note-was' }, L(n.was)), ' ', L(n.text)));
    const facts = st.notes.filter(n => !isComms(n));
    if (tab === 'notes') body = facts.length ? facts.slice().reverse().map(n => h('li', { class: n.kind === 'guess' ? '' : 'fact' },
      h('span', { class: `se-fact-tag se-fact-tag--${n.confidence || (n.kind === 'guess' ? 'guess' : 'confirmed')}` },
        U(n.confidence || (n.kind === 'guess' ? 'guess' : 'fact'))),
      n.was && h('s', { class: 'se-note-was' }, L(n.was)), ' ', L(n.text))) : [h('li', {}, U('empty'))];
    if (tab === 'board') {
      const picks = new Map(board.filter(t => selectable && t.status === 'open' && t.commands.length)
        .map((t, i) => [t.id, String(i + 1)]));
      const name = Object.fromEntries(board.map(t => [t.id, L(t.label)]));
      const done = board.filter(t => t.status === 'done').length;
      body = [h('li', { class: 'se-board__head' }, `${U('board_count')} ${done}/${app.sc.meta.missionBoard.tasks.length}`, h('small', {}, U('board_hint'))),
        ...board.map(t => h('li', { class: `se-board__task is-${t.status}` },
          h('span', { class: 'se-board__mark', 'aria-hidden': 'true' }, t.status === 'done' ? '✓' : t.status === 'open' ? '○' : '·'),
          picks.has(t.id)
            ? h('button', { class: 'se-btn', 'data-pick': picks.get(t.id), 'aria-keyshortcuts': picks.get(t.id), onclick: () => {
                app.task = t.id; app.verb = app.obj = null;
                closeSheet(); renderCommands();
              } }, h('span', { class: 'se-key' }, picks.get(t.id)), L(t.label))
            : h('b', {}, L(t.label)),
          h('span', { class: 'se-board__status' }, U('board_' + t.status)),
          t.note ? h('small', { class: 'se-board__note is-solved' }, '🔑 ',
              t.note.after.length ? U('board_after') + t.note.after.map(id => name[id]).join('、') + ' ― ' : '',
              t.note.before.length ? U('board_before') + t.note.before.map(id => name[id]).join('、') + ' ― ' : '',
              L(t.note.text))
            : t.hasNote && t.status !== 'done' ? h('small', { class: 'se-board__note' }, U('board_unknown')) : null)),
      ];
    }
    if (tab === 'items') body = st.items.length ? st.items.map(id => h('li', {}, h('b', {}, L(app.sc.items[id].name)), h('small', {}, L(app.sc.items[id].desc)))) : [h('li', {}, U('empty'))];
    if (tab === 'timeline') body = st.timeline.slice().reverse().map(e => e.choice
      ? h('li', { class: 'se-tl-choice' }, `▶ ${L(e.choice)}`, h('small', {}, formatClock(e.clock, app.sc.scenes[e.scene].tz)))
      : h('li', {}, L(app.sc.scenes[e.scene].location), h('small', {}, formatClock(e.clock, app.sc.scenes[e.scene].tz))));
    if (tab === 'theories') {
      const ta = h('textarea', { class: 'se-textarea se-theories', placeholder: U('theories_hint'),
        oninput: (ev) => { st.theories = ev.target.value; } });
      ta.value = st.theories || '';
      modal(U('notebook'), [tabBar, ta], autosave);
      app.overlay = draw;
      return;
    }
    modal(U('notebook'), [tabBar, h('ul', { class: 'se-list' }, body)]);
    app.overlay = draw;
  };
  draw();
}

function openRecap() {
  const st = app.engine.state;
  const draw = () => {
    const items = [
      h('li', {}, h('b', {}, L(scene().location)), h('small', {}, formatClock(st.clock, scene().tz) + ` · ${U('heat')} ${st.heat}`)),
      ...st.notes.slice(-6).map(n => h('li', {}, L(n.text))),
      ...st.log.slice(-2).map(e => h('li', {}, L(e.text))),
    ];
    modal(U('recap'), h('ul', { class: 'se-list' }, items));
    app.overlay = draw;
  };
  draw();
}

// ---------------- misc ----------------

// R3-19: a rise in pursuit is shown big in the middle of the screen with what caused it.
function heatBurst(delta, reason) {
  if ($('#ending')) return;
  $('#heatburst')?.remove();
  const el = h('div', { class: 'se-heatburst', id: 'heatburst', 'aria-hidden': 'true' },
    h('div', { class: 'se-heatburst__num' }, `+${delta}`),
    h('div', { class: 'se-heatburst__lbl' }, U('heat')), reason && h('div', { class: 'se-heatburst__why' }, L(reason)));
  document.body.append(el);
  setTimeout(() => el.remove(), 2200);
}

function toast(text, kind = '', ms = 2600) {
  if ($('#ending')) return; // the ending card shows causes inline
  const el = h('div', { class: `se-toast ${kind ? 'se-toast--' + kind : ''}` }, text);
  $('#toasts').append(el);
  setTimeout(() => el.remove(), ms);
}

// Keyboard play without a mouse (Laiken 12/16): arrows move a focus that survives re-renders,
// Enter presses the focused button. Focus only appears once the player starts using arrows or Tab,
// so Enter alone never picks an option by accident.
function navButtons(scope) {
  return [...scope.querySelectorAll('button:not([disabled])')].filter(b => !b.closest('.se-free') && b.offsetParent !== null);
}
function restoreFocus() {
  if (!app.kbNav || $('#overlay')) return;
  const scope = $('#ending') || $('#terminal') || $('#cmds'); if (!scope) return;
  const bs = navButtons(scope); if (!bs.length) return;
  bs[Math.min(app.focusIdx || 0, bs.length - 1)].focus({ preventScroll: true });
}
window.addEventListener('pointerdown', () => { app.kbNav = false; }, true);

// R3-17: focus must never fall to <body> after Esc, a closed sheet, or a panel that went away.
// In the artifact viewer the game runs in a frame; with nothing focused inside it, keys stop reaching
// the game. Keyboard players get their button back; everyone else gets the panel itself
// (tabindex -1, so Space/Enter still never press an option by accident).
function anchorFocus() {
  const a = document.activeElement;
  if (a && a !== document.body && a.isConnected) return;
  if (app.kbNav && !$('#overlay')) { restoreFocus(); if (document.activeElement !== document.body) return; }
  const target = $('#overlay .se-modal button') || $('#ending button') || $('#terminal .se-terminal__box') || $('#cmds') || $('#app');
  if (!target) return;
  if (!target.matches('button, [tabindex]')) target.setAttribute('tabindex', '-1');
  try { window.focus(); } catch { /* cross-frame focus can be refused; the element focus below still helps */ }
  target.focus({ preventScroll: true });
}
const anchorSoon = () => setTimeout(anchorFocus, 0);
window.addEventListener('keyup', anchorSoon);
window.addEventListener('click', anchorSoon);
document.addEventListener('focusout', anchorSoon);

function onKey(e) {
  if (e.target.matches?.('input, textarea')) { if (e.key === 'Escape') e.target.blur(); return; }
  const k = e.key;
  if (e.repeat && k.toLowerCase() === 's' && app.engine?.state.scene === 'c4_07_outside') return;
  if (app.holding) {
    e.preventDefault();
    if (k === 's' || k === 'S') skipLines();
    return;
  }
  const scope = $('#ending') || $('#terminal') || $('#overlay') || $('#cmds') || $('#app');
  if (k === 'ArrowDown' || k === 'ArrowUp' || k === 'ArrowRight' || k === 'ArrowLeft' || k === 'Tab') {
    if (k === 'Tab') { app.kbNav = true; return; } // native Tab order; just remember the player is on the keyboard
    const bs = navButtons(scope); if (!bs.length) return;
    e.preventDefault();
    const cur = bs.indexOf(document.activeElement);
    const step = (k === 'ArrowDown' || k === 'ArrowRight') ? 1 : -1;
    const next = (!app.kbNav && !e.target.closest('.se-board__task')) || cur < 0 ? (step > 0 ? 0 : bs.length - 1) : (cur + step + bs.length) % bs.length;
    app.kbNav = true; app.focusIdx = next; bs[next].focus();
    return;
  }
  if ((k === 'Enter' || k === ' ') && app.kbNav && e.target.tagName === 'BUTTON' && scope.contains(e.target) && !e.repeat && !locked()) {
    e.preventDefault(); app.focusIdx = navButtons(scope).indexOf(e.target); e.target.click(); return;
  }
  if (/^[1-9]$/.test(k)) {
    if (e.repeat || e.metaKey || e.ctrlKey || e.altKey) return;
    if (locked() && !$('#terminal') && !$('#overlay') && !$('#ending')) { e.preventDefault(); return; }
    if (app.swapPending) { app.swapPending = false; renderCommands(); }
    const btn = scope.querySelector(`[data-pick="${k}"]`) || (app.mode === 'title' ? [...scope.querySelectorAll('.se-title__box .se-btn')][+k - 1] : null);
    if (btn) { btn.click(); e.preventDefault(); }
    return;
  }
  if (k === 'Escape') {
    if ($('#overlay')) closeSheet();
    else if ($('#terminal') || app.engine?.state.pending?.cancel) cancelChoice();
    else if (app.verb || app.obj) { app.verb = null; app.obj = null; swapCommands(); }
    else if (app.task && !app.waiting && homeBoard()) { app.task = null; swapCommands(); }
    e.preventDefault(); anchorSoon();
    return;
  }
  if ((k === 'Enter' || k === ' ') && e.repeat) { e.preventDefault(); return; } // a held key must not race through lines
  // Enter/Space only advance text. On a choice they do nothing, even on a focused option (playtest 12/16 #1).
  if ((k === 'Enter' || k === ' ') && app.mode === 'play' && app.engine?.state.pending && !app.waiting && !$('#overlay') && !$('#ending')) {
    e.preventDefault(); return;
  }
  if ((k === 'Enter' || k === ' ') && app.mode === 'play' && !$('#overlay') && !$('#terminal') && !$('#ending')) {
    if (e.target.tagName === 'BUTTON' && !app.waiting) return; // let focused buttons handle it
    advance(); e.preventDefault(); return;
  }
  if ((k === 's' || k === 'S') && app.mode === 'play' && app.waiting && !$('#overlay')) { skipLines(); return; }
  if (e.ctrlKey || e.metaKey || e.altKey || e.repeat) return;
  if (k === 'l' || k === 'L') { e.preventDefault(); toggleLang(); return; }
  if ((k === 'h' || k === 'H') && app.mode === 'play' && !$('#terminal') && !$('#ending')) {
    if (app.overlay === openLog) closeSheet(); else openLog();
    return;
  }
  if ((k === 'm' || k === 'M') && !e.metaKey && !e.ctrlKey) { toggleMute(); return; }
  if ((k === 'b' || k === 'B') && app.mode === 'play' && app.engine && boardView(app.sc, app.engine.state)) { $('#overlay') ? closeSheet() : openNotebook('board'); return; }
  if ((k === 'n' || k === 'N') && app.mode === 'play' && app.engine) { $('#overlay') ? closeSheet() : openNotebook(); return; }
}

boot();
