// Scene backdrop. Uses the Art Director's SceneFX runtime for scenes that
// name an `art` id (assets/art/scenes/<id>/scene.json); falls back to a
// plain `image` or a palette gradient. The game works without any art.
const ART_BASE = new URL('../../assets/art/', import.meta.url).href;
const defs = new Map();
let fxLoad = null;
let fx = null;
let shownKey = null;
let lastClock = null;

function loadFxRuntime() {
  if (window.SceneFX) return Promise.resolve(true);
  if (fxLoad) return fxLoad;
  fxLoad = new Promise((resolve) => {
    const inline = window.__ART__;
    if (inline?.css) {
      document.head.append(Object.assign(document.createElement('style'), { textContent: inline.css }));
    } else {
      document.head.append(Object.assign(document.createElement('link'), { rel: 'stylesheet', href: ART_BASE + 'fx/scene-fx.css' }));
    }
    const s = document.createElement('script');
    if (inline?.js) { s.textContent = inline.js; document.head.append(s); resolve(!!window.SceneFX); return; }
    s.src = ART_BASE + 'fx/scene-fx.js';
    s.onload = () => resolve(!!window.SceneFX);
    s.onerror = () => resolve(false);
    document.head.append(s);
  });
  return fxLoad;
}

async function loadDef(id) {
  if (defs.has(id)) return defs.get(id);
  const p = (async () => {
    const inline = window.__ART__?.scenes?.[id];
    if (inline) return inline;
    const base = `${ART_BASE}scenes/${id}/`;
    const def = await (await fetch(base + 'scene.json')).json();
    def.layers = await Promise.all(def.layers.map(async (l) => ({ ...l, svg: l.svg || await (await fetch(base + l.file)).text() })));
    return def;
  })().catch(() => null);
  defs.set(id, p);
  return p;
}

/** Create the fixed background layers once. */
export function mountBackdrop() {
  let bg = document.getElementById('backdrop');
  if (bg) return bg;
  bg = document.createElement('div');
  bg.id = 'backdrop';
  bg.innerHTML = `<div class="se-scene" id="scene" aria-hidden="true">
      <div class="se-scene__fill"></div><div class="se-scene__art"></div><div class="se-scene__overlay"></div>
    </div>
    <div class="se-fx se-fx--grade"></div><div class="se-fx se-fx--grain"></div>`;
  document.body.prepend(bg);
  return bg;
}

export function unmountBackdrop() {
  document.getElementById('backdrop')?.remove();
  if (fx?.raf) cancelAnimationFrame(fx.raf);
  fx = null; shownKey = null;
}

/** Show a scene. `sc` is the scenario scene; `overlay` is an optional image URL. */
export async function showScene(sc, { overlay, label, sceneId } = {}) {
  mountBackdrop();
  await loadCues();
  if (sceneId) sc = { ...sc, art: artFor(sceneId, sc) };
  const key = sc.art || sc.image || (sc.palette || []).join() || label;
  if (key === shownKey) return;
  shownKey = key;
  const art = document.querySelector('#scene .se-scene__art');
  const fill = document.querySelector('#scene .se-scene__fill');
  const ov = document.querySelector('#scene .se-scene__overlay');
  if (overlay) ov.style.backgroundImage = `url("${overlay}")`;
  const [a, b] = sc.palette || ['#24435c', '#070b10'];
  fill.style.background = `radial-gradient(ellipse at 40% 30%, ${a}, ${b} 80%)`;

  if (sc.art && await loadFxRuntime()) {
    const def = await loadDef(sc.art);
    if (def && shownKey === key) {
      const merged = sc.weather === 'rain' ? { ...def, fx: { rain: 220, ...(def.fx || {}) } } : def;
      if (!fx) { art.replaceChildren(); art.classList.add('se-scene__art--fx'); fx = new window.SceneFX(art); }
      document.getElementById('backdrop').classList.add('has-fx'); // SceneFX draws its own grain
      fx.setReducedMotion(matchMedia('(prefers-reduced-motion: reduce)').matches);
      fx.load(merged);
      if (lastClock) fx.setTime?.(new Date(lastClock[0]).toISOString(), lastClock[1]);
      return;
    }
  }
  // Fallback: static image or gradient.
  if (fx?.raf) cancelAnimationFrame(fx.raf);
  fx = null;
  document.getElementById('backdrop').classList.remove('has-fx');
  art.className = 'se-scene__art';
  art.replaceChildren();
  art.style.background = '';
  if (sc.image) {
    art.style.backgroundImage = `url("${sc.image}")`;
    fill.style.backgroundImage = `url("${sc.image}")`;
  } else {
    art.style.background = `radial-gradient(ellipse at 30% 20%, ${a}, ${b} 75%)`;
    const ph = document.createElement('div');
    ph.className = 'se-placeholder-art';
    ph.innerHTML = '<span></span>';
    ph.firstChild.textContent = label || '';
    art.append(ph);
  }
}

/** Heat as 0..1 drives the UX colour grade; SceneFX takes 0..3. */
export function setHeat(frac) {
  const root = document.documentElement;
  root.style.setProperty('--heat', frac.toFixed(3));
  // UX v0.3.1 mapping: 0 -> 0, under half -> 1, half or more -> 2, top segment (> 80%) -> 3.
  const level = frac <= 0 ? 0 : frac < 0.5 ? 1 : frac <= 0.8 ? 2 : 3;
  document.body.classList.toggle('is-critical', level === 3);
  fx?.setHeat(level);
}

export function setDimmed(on) { document.body.classList.toggle('is-dimmed', !!on); }

/** Keep the SceneFX CCTV stamp in step with the game clock. */
export function setClock(ms, tz) { lastClock = [ms, tz]; try { fx?.setTime?.(new Date(ms).toISOString(), tz); } catch { /* older runtime */ } }

// ---------------- v0.3 visual cues (Art Director) ----------------
// assets/art/cues.json maps scenario scenes and commands to pictures:
// scene art + states, close-up cut-ins while a command plays, and full scene changes.
let cues = null;
const cutDefs = new Map();
const added = new Map();      // sceneId -> Set of states added during the visit
let override = null;          // art id that replaces the scene's art until the next scene
let curId = null;

export async function loadCues() {
  if (cues) return cues;
  cues = window.__ART__?.cues || await fetch(ART_BASE + 'cues.json').then(r => r.json()).catch(() => ({}));
  return cues;
}
/** Art id for a scenario scene: command override > cues.json > scenario `art`. */
export function artFor(sceneId, sc) { return override || cues?.scenes?.[sceneId]?.art || sc.art; }
export function cueFor(sceneId, verb, target) { return cues?.commands?.[`${sceneId}/${verb}:${target}`] || null; }
export function choiceCueFor(sceneId, verb, target, i) { return cues?.choices?.[`${sceneId}/${verb}:${target}#${i}`] || null; }
export function enterScene(sceneId) { if (curId !== sceneId) { override = null; curId = sceneId; } closeCutin(); }

/** Recompute which state groups show in the current picture. `check` is the engine's condition test. */
export function refreshStates(sceneId, state, check) {
  if (!fx) return;
  const c = cues?.scenes?.[sceneId];
  const on = new Set(c?.states || []);
  for (const w of c?.when || []) if (check(w.if, state)) w.states.forEach(s => on.add(s));
  for (const s of added.get(sceneId) || []) s.startsWith('-') ? on.delete(s.slice(1)) : on.add(s);
  fx.setStates([...on]);
}

async function cutDef(id) {
  if (cutDefs.has(id)) return cutDefs.get(id);
  const inline = window.__ART__?.cutins?.[id];
  const svg = inline || await fetch(`${ART_BASE}cutins/${id}.svg`).then(r => r.text()).catch(() => null);
  const def = svg ? { id, svg } : null;
  cutDefs.set(id, def);
  return def;
}

/** Apply a command or choice cue. Returns true when the backdrop art changed (caller re-renders the scene). */
export async function applyCue(sceneId, cue) {
  if (!cue) return false;
  if (cue.add || cue.remove) {
    const set = added.get(sceneId) || new Set();
    (cue.add || []).forEach(s => { set.delete('-' + s); set.add(s); });
    (cue.remove || []).forEach(s => { set.delete(s); set.add('-' + s); });
    added.set(sceneId, set);
  }
  if (cue.cutin && fx) { const d = await cutDef(cue.cutin); if (d) fx.cutin(d, { states: cue.cutinStates }); }
  if (cue.art) { override = cue.art; return true; }
  return false;
}
export function closeCutin() { fx?.closeCutin?.(); }

// v0.4: speaker portrait card. Real cast only (cues.portraits); everyone else shows none.
let portraitId = null;
export async function setPortrait(speaker) {
  const id = cues?.portraits?.[speaker] ? speaker : null;
  if (id === portraitId) return;
  portraitId = id;
  const bg = document.getElementById('backdrop'); if (!bg) return;
  let card = bg.querySelector('.se-portrait');
  if (!id) { card?.classList.remove('is-on'); return; }
  const svg = window.__ART__?.portraits?.[id]
    || await fetch(`${ART_BASE}portraits/${cues.portraits[id]}.svg`).then(r => r.ok ? r.text() : null).catch(() => null);
  if (!svg || portraitId !== id) return;
  if (!card) { card = document.createElement('div'); card.className = 'se-portrait'; card.setAttribute('aria-hidden', 'true'); bg.append(card); }
  const msg = document.getElementById('msg');
  if (msg) document.documentElement.style.setProperty('--se-msg-top', `${Math.round(window.innerHeight - msg.getBoundingClientRect().top)}px`);
  card.classList.remove('is-on'); card.innerHTML = svg; void card.offsetWidth; card.classList.add('is-on');
}
