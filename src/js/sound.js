// Adapter for the Sound Director's procedural Web Audio module.
// The game must stay fully playable when the module is missing or muted.
const MODULE_URL = new URL('../../assets/sounds/sound-engine.js', import.meta.url).href;
let impl = null;
let muted = false;
try { muted = localStorage.getItem('snow-escape:pref:mute') === '1'; } catch { /* private mode */ }

// Single-file builds put the bundled module on window.__SOUND__.
// Checked after the current module graph finishes evaluating, so the build's entry has set it.
Promise.resolve()
  .then(() => window.__SOUND__ ? { Sound: window.__SOUND__ } : import(/* @vite-ignore */ MODULE_URL))
  .then(m => {
    impl = m.Sound || m.default || null;
    impl?.mute?.(muted);
    for (const bus of ['master', 'music', 'sfx', 'amb']) {
      try { const v = localStorage.getItem('snow-escape:pref:vol:' + bus); if (v != null) impl?.setVolume?.(bus, +v); } catch { /* ignore */ }
    }
  })
  .catch(() => { impl = null; });

const call = (name, ...args) => { try { impl?.[name]?.(...args); } catch (e) { console.warn('[sound]', name, e); } };

export const Sound = {
  unlock: () => call('unlock'),
  // 'silence' and an explicit null mean silence; the engine module spells that 'none' (R2 scenario).
  scene: (cue) => call('scene', Object.fromEntries(Object.entries(cue || {}).map(([k, v]) => [k, v === null || v === 'silence' ? 'none' : v]))),
  heat: (v, max) => call('heat', v, max),
  clock: (ms) => call('clock', ms),
  fade: (dir, ms) => call('fade', dir, ms),
  sfx: (id) => call('sfx', id),
  sting: (id) => call('sting', id),
  ending: (type) => call('ending', type),
  setVolume: (bus, v) => { try { localStorage.setItem('snow-escape:pref:vol:' + bus, String(v)); } catch { /* ignore */ } call('setVolume', bus, v); },
  getVolume: (bus) => {
    try { const v = impl?.getVolume?.(bus); if (typeof v === 'number') return v; } catch { /* fall through */ }
    try { const v = localStorage.getItem('snow-escape:pref:vol:' + bus); return v == null ? 1 : +v; } catch { return 1; }
  },
  mute: (m) => { muted = !!m; try { localStorage.setItem('snow-escape:pref:mute', muted ? '1' : '0'); } catch { /* ignore */ } call('mute', muted); },
  isMuted: () => muted,
};
