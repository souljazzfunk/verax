// Save slots in localStorage, plus portable save codes for moving devices.
const PREFIX = 'snow-escape:';
export const SLOTS = ['auto', '1', '2', '3'];

const store = (() => {
  try { localStorage.setItem(PREFIX + 't', '1'); localStorage.removeItem(PREFIX + 't'); return localStorage; }
  catch { const m = new Map(); return { getItem: k => m.get(k) ?? null, setItem: (k, v) => m.set(k, v), removeItem: k => m.delete(k) }; }
})();

// False when the browser refuses the write (storage full); the game goes on without the save.
function put(key, value) {
  try { store.setItem(PREFIX + key, value); return true; } catch { return false; }
}

export function writeSlot(slot, state, meta) {
  const rec = { savedAt: Date.now(), meta, state };
  return put('slot:' + slot, JSON.stringify(rec));
}

export function readSlot(slot) {
  const raw = store.getItem(PREFIX + 'slot:' + slot);
  if (!raw) return null;
  try { return JSON.parse(raw); } catch { return null; }
}

export function clearSlot(slot) { store.removeItem(PREFIX + 'slot:' + slot); }

export function latestSlot() {
  return SLOTS.map(s => ({ s, r: readSlot(s) })).filter(x => x.r)
    .sort((a, b) => b.r.savedAt - a.r.savedAt)[0]?.s ?? null;
}

export function getPref(key, fallback) {
  return store.getItem(PREFIX + 'pref:' + key) ?? fallback;
}
export function setPref(key, value) { return put('pref:' + key, value); }

// Save codes. SE2 scrambles the JSON so the code doesn't read as story
// text (blind-02 N16). It is not encryption; it only hides spoilers.
const KEY = new TextEncoder().encode('snow-escape/2013');
const scramble = (bytes) => bytes.map((b, i) => b ^ KEY[i % KEY.length] ^ ((i * 31) & 0xff));
const toB64 = (bytes) => { let bin = ''; for (const b of bytes) bin += String.fromCharCode(b); return btoa(bin); };
const fromB64 = (str) => Uint8Array.from(atob(str.replace(/\s/g, '')), c => c.charCodeAt(0));

export function encodeSave(state) {
  const bytes = new TextEncoder().encode(JSON.stringify(state));
  return 'SE2.' + toB64(scramble(bytes));
}

export function decodeSave(code, scenarioId) {
  const m = /^SE([12])\.([A-Za-z0-9+/=\s]+)$/.exec(code.trim());
  if (!m) throw new Error('bad code');
  let bytes = fromB64(m[2]);
  if (m[1] === '2') bytes = scramble(bytes);
  const state = JSON.parse(new TextDecoder().decode(bytes));
  if (state.scenarioId !== scenarioId || typeof state.scene !== 'string') throw new Error('wrong scenario');
  return state;
}
