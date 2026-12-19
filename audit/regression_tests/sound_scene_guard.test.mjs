// LA-060 guard (11 Logic Auditor, 2026-12-17 JST): the scenario scene id must reach Sound.scene,
// or every per-scene sound direction (SCENE_SOUND) is silently dropped.
// Run from snowden-game/:  node --test audit/regression_tests/sound_scene_guard.test.mjs
// Engine (09/10): please copy into tests/ so `node --test tests/*.test.mjs` runs it.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const root = new URL('../../', import.meta.url);
const read = p => readFileSync(new URL(p, root), 'utf8');

test('main.js: the scene event passes the scene id to Sound.scene', () => {
  const src = read('src/js/main.js');
  const i = src.indexOf("case 'scene':");
  assert.ok(i > 0, "main.js has no case 'scene' handler");
  const block = src.slice(i, src.indexOf('break;', i));
  assert.match(block, /Sound\.scene\(\{[^}]*\bscene:\s*app\.engine\.state\.scene\b/, 'Sound.scene call in the scene handler lacks `scene: app.engine.state.scene`');
});

test('dist/index.html: the built bundle still passes the scene id', () => {
  const html = read('dist/index.html');
  assert.match(html, /\.scene\(\{music:\w+\.music,ambience:\w+\.ambience,scene:\w+\.engine\.state\.scene\}\)/, 'built bundle drops the scene id (rebuild after fixing main.js)');
});

test('sound.js adapter forwards the scene key to the sound module', async () => {
  const got = [];
  globalThis.localStorage = { getItem: () => null, setItem: () => {} };
  globalThis.window = { __SOUND__: { scene: cue => got.push(cue), mute: () => {} } };
  const { Sound } = await import(new URL('src/js/sound.js', root).href + '?guard');
  await new Promise(r => setTimeout(r, 0));
  Sound.scene({ music: 'm', ambience: 'a', scene: 'h_home' });
  assert.equal(got.at(-1)?.scene, 'h_home', 'adapter dropped the scene key: ' + JSON.stringify(got.at(-1)));
});

test('every SCENE_SOUND key is a real scenario scene (no dead direction)', async () => {
  const sc = JSON.parse(read('narrative/build/scenario.json'));
  const { SCENE_SOUND } = await import(new URL('assets/music/cues.js', root).href);
  const dead = Object.keys(SCENE_SOUND).filter(k => !sc.scenes[k]);
  assert.deepEqual(dead, [], 'SCENE_SOUND names scenes that do not exist: ' + dead.join(', '));
});
