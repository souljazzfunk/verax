import { test } from 'node:test';
import assert from 'node:assert/strict';
globalThis.localStorage ??= { _m: new Map(), getItem(k) { return this._m.get(k) ?? null; }, setItem(k, v) { this._m.set(k, v); }, removeItem(k) { this._m.delete(k); } };
const { encodeSave, decodeSave } = await import('../src/js/save.js');

test('save codes round-trip and hide story text (blind-02 N16)', () => {
  const state = { scenarioId: 'x', scene: 'c4_04_nowhere', notes: [{ text: { ja: 'ハリソン', en: 'Harrison' } }] };
  const code = encodeSave(state);
  assert.match(code, /^SE2\./);
  assert.ok(!Buffer.from(code.slice(4), 'base64').toString('utf8').includes('Harrison'), 'decoded base64 is not readable JSON');
  assert.deepEqual(decodeSave(code, 'x'), state);
  const old = 'SE1.' + Buffer.from(JSON.stringify(state)).toString('base64');
  assert.deepEqual(decodeSave(old, 'x'), state, 'old SE1 codes still load');
  assert.throws(() => decodeSave(code, 'other'));
});

test('engine records the deciding choice on an ending (blind-02 N9)', async () => {
  const { readFileSync } = await import('node:fs');
  const { Engine } = await import('../src/js/engine.js');
  const SC = JSON.parse(readFileSync(new URL('./fixtures/placeholder_scenario.json', import.meta.url), 'utf8'));
  const e = new Engine(SC); e.start();
  e.act('look', 'window'); e.act('use', 'laptop'); e.choose(0); e.choose(0);
  assert.equal(e.state.ending, 'caught_door');
  assert.equal(e.state.endedBy.en, 'Open the door');
});

test('a save that does not fit the scenario is rejected before it is loaded', async () => {
  const { readFileSync } = await import('node:fs');
  const { Engine, assertLoadable } = await import('../src/js/engine.js');
  const SC = JSON.parse(readFileSync(new URL('../src/data/scenario.json', import.meta.url), 'utf8'));
  const e = new Engine(SC); e.start();
  const good = () => JSON.parse(JSON.stringify(e.state));
  assert.doesNotThrow(() => assertLoadable(SC, good()));
  const broken = {
    'unknown scene': s => { s.scene = 'nope'; },
    'inherited name as scene': s => { s.scene = 'toString'; },
    'no flags': s => { delete s.flags; },
    'notes not a list': s => { s.notes = {}; },
    'clock not a number': s => { s.clock = null; },
    'unknown item': s => { s.items = ['nope']; },
    'unknown timeline scene': s => { s.timeline = [{ scene: 'nope', clock: 0 }]; },
    'unknown ending': s => { s.ending = 'nope'; },
    'broken pending choice': s => { s.pending = {}; },
    'checkpoint in an unknown scene': s => { s.checkpoint = { ...good(), scene: 'nope' }; },
  };
  for (const [name, mutate] of Object.entries(broken)) {
    const s = good(); mutate(s);
    assert.throws(() => assertLoadable(SC, s), /bad save/, name);
  }
  for (const s of [null, undefined, {}]) assert.throws(() => assertLoadable(SC, s), /bad save/);
});

test('a full storage is reported, not thrown', async () => {
  const { writeSlot, setPref } = await import('../src/js/save.js');
  const original = localStorage.setItem;
  assert.equal(writeSlot('1', {}, {}), true);
  localStorage.setItem = () => { throw new Error('QuotaExceededError'); };
  try {
    assert.equal(writeSlot('1', {}, {}), false);
    assert.doesNotThrow(() => setPref('lang', 'ja'));
  } finally { localStorage.setItem = original; }
});
