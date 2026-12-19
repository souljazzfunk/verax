import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { Engine, createState, check } from '../src/js/engine.js';
import { interpret } from '../src/js/parser.js';
import { lint, explore } from '../tools/validate.mjs';
import { UI } from '../src/js/i18n.js';

const SC = JSON.parse(readFileSync(new URL('./fixtures/placeholder_scenario.json', import.meta.url), 'utf8'));
const fresh = () => { const e = new Engine(SC, createState(SC)); e.start(); return e; };
const says = (out) => out.filter(e => e.type === 'say').map(e => e.text.en);

test('conditions', () => {
  const st = { flags: { a: true, n: 5 }, items: ['x'], heat: 40, clock: Date.parse('2013-06-09T00:00:00Z'), visited: { s: 1 }, scene: 's' };
  assert.ok(check('a', st)); assert.ok(check('!b', st));
  assert.ok(check({ flag: 'n', gte: 5 }, st)); assert.ok(!check({ flag: 'n', gt: 5 }, st));
  assert.ok(check({ has: 'x' }, st)); assert.ok(check({ heat: { lt: 50 } }, st));
  assert.ok(check({ time: { gte: '2013-06-08T00:00:00Z' } }, st));
  assert.ok(check({ all: ['a', { any: ['b', { visited: 's' }] }] }, st));
  assert.ok(check({ not: { has: 'y' } }, st));
});

test('start enters the start scene with intro text and a checkpoint', () => {
  const e = new Engine(SC, createState(SC));
  const out = e.start();
  assert.equal(out[0].type, 'checkpoint');
  assert.equal(e.state.scene, 'hotel_room');
  assert.equal(says(out).length, 2);
});

test('once-only target disappears after use and gives its item', () => {
  const e = fresh();
  e.act('look', 'bag');
  assert.ok(e.state.items.includes('usb_os'));
  const look = e.commands().find(c => c.verb === 'look');
  assert.ok(!look.targets.some(t => t.id === 'bag'));
});

test('unknown command gives the default response and costs no time', () => {
  const e = fresh();
  const t0 = e.state.clock;
  const out = e.act('look', 'nonexistent');
  assert.deepEqual(says(out), ['Nothing useful here.']);
  assert.equal(e.state.clock, t0);
});

test('terminal choice: secure path, then lawyer contact, then escape', () => {
  const e = fresh();
  e.act('look', 'bag');
  const out = e.act('use', 'laptop');
  assert.equal(out.at(-1).type, 'choice');
  assert.equal(out.at(-1).ui, 'terminal');
  assert.equal(e.commands().length, 0, 'commands are blocked while a choice is open');
  e.choose(1);
  assert.equal(e.state.flags.secure, true);
  e.act('take', 'pillows');
  e.act('call', 'lawyer');
  assert.ok(e.state.items.includes('address'));
  e.act('move', 'lobby');
  assert.equal(e.state.scene, 'hotel_lobby');
  e.act('look', 'desk');
  const end = e.act('move', 'side');
  assert.equal(end.at(-1).type, 'ending');
  assert.equal(e.state.ending, 'escaped_ch1');
});

test('heat threshold fires the knock trigger once; heat max captures', () => {
  const e = fresh();
  e.act('look', 'window');          // 15
  e.act('use', 'laptop');
  const out = e.choose(0);          // +35 => 50 -> knock
  assert.ok(out.some(x => x.type === 'sfx' && x.id === 'knock'));
  assert.ok(e.state.pending);
  e.choose(1);                      // wait
  assert.equal(e.state.firedTriggers.knock, true);
  e.act('call', 'lawyer');          // insecure + unsealed: +15 +15 => 80
  e.act('call', 'lawyer');          // => 100
  assert.equal(e.state.ending, 'caught_heat');
  const top = e.topCauses();
  assert.equal(top.length, 3);
  assert.equal(top[0].delta, 35);
  assert.equal(top[0].label.en, 'Join the hotel Wi-Fi as is');
});

test('retry restores the checkpoint, replays the scene, keeps notebook facts', () => {
  const e = fresh();
  e.act('look', 'window');
  assert.equal(e.state.notes.length, 1);
  e.act('use', 'laptop'); e.choose(0); e.choose(0); // open the door
  assert.equal(e.state.ending, 'caught_door');
  const out = e.retry();
  assert.equal(e.state.ending, null);
  assert.equal(e.state.heat, 10);
  assert.equal(e.state.scene, 'hotel_room');
  assert.equal(says(out).length, 2, 'intro replays as on first visit');
  assert.equal(e.state.notes.length, 1, 'facts survive');
});

test('state survives a JSON round trip (save/load)', () => {
  const e = fresh();
  e.act('look', 'bag'); e.act('use', 'laptop');
  const copy = new Engine(SC, JSON.parse(JSON.stringify(e.state)));
  copy.choose(1);
  assert.equal(copy.state.flags.secure, true);
});

test('counters clamp, track causes, and heatFrom converts them', () => {
  const sc = {
    meta: { id: 't', start: 'a', startTime: '2013-05-19T00:00:00Z', heat: { max: 100 }, defaultResponse: { ja: '-', en: '-' } },
    counters: { trace: { initial: 0, min: 0, max: 100, track: true } },
    scenes: { a: { location: { ja: 'a', en: 'a' }, commands: [
      { verb: 'use', targets: [{ id: 'pc', label: { ja: 'PC', en: 'PC' }, actions: [{ inc: { trace: 80 } }, { time: 1440 }] }] }] } },
    triggers: [{ id: 'AUD-1', if: { time: { gte: '2013-05-20T00:00:00Z' } }, actions: [{ heatFrom: { counter: 'trace', factor: 0.5 } }] }],
    endings: {},
  };
  const e = new Engine(sc); e.start();
  e.act('use', 'pc'); e.act('use', 'pc');
  assert.equal(e.state.flags.trace, 100);
  assert.equal(e.state.heat, 40, 'audit fired once at trace 80');
  assert.equal(e.state.causes.filter(c => c.counter === 'trace').length, 2);
});

test('free-text parser maps JA and EN phrases to available commands', () => {
  const e = fresh();
  const cmds = e.commands();
  assert.deepEqual(interpret('ノートPCを調べる', cmds, e.verbs), { verb: 'look', target: 'laptop' });
  assert.deepEqual(interpret('use the computer', cmds, e.verbs), { verb: 'use', target: 'laptop' });
  assert.deepEqual(interpret('枕を取る', cmds, e.verbs), { verb: 'take', target: 'pillows' });
  assert.deepEqual(interpret('examine the bag', cmds, e.verbs), { verb: 'look', target: 'bag' });
  assert.equal(interpret('dance', cmds, e.verbs), null);
});

test('UI strings are bilingual', () => {
  for (const [k, v] of Object.entries(UI)) {
    assert.ok(v.ja && v.en, `UI.${k} needs ja and en`);
  }
});

test('placeholder scenario lints clean and every ending/scene is reachable without soft-locks', () => {
  const { errors } = lint(SC);
  assert.deepEqual(errors, []);
  const r = explore(SC);
  assert.equal(r.truncated, false);
  assert.deepEqual(r.unreachedEndings, []);
  assert.deepEqual(r.unreachedScenes, []);
  assert.deepEqual(r.softlocks, []);
});

test('clock: Moscow was UTC+4 in 2013 (D-009); JST secondary', () => {
  const ms = Date.parse('2013-06-23T13:00:00Z'); // Sheremetyevo arrival afternoon
  const fmt = (tz) => new Intl.DateTimeFormat('en-GB', { timeZone: tz, hour: '2-digit', minute: '2-digit', hour12: false }).format(ms);
  assert.equal(fmt('Europe/Moscow'), '17:00');
  assert.equal(fmt('Asia/Hong_Kong'), '21:00');
  assert.equal(fmt('Asia/Tokyo'), '22:00');
  assert.equal(fmt('Pacific/Honolulu'), '03:00');
});

test('topCauses lists the biggest causes in chronological order', () => {
  const e = fresh();
  e.state.causes = [
    { counter: 'heat', delta: 5, label: 'a' }, { counter: 'heat', delta: 30, label: 'b' },
    { counter: 'heat', delta: 10, label: 'c' }, { counter: 'heat', delta: 20, label: 'd' }, { counter: 'heat', delta: -9, label: 'e' }];
  assert.deepEqual(e.topCauses().map(c => c.label), ['b', 'c', 'd']);
});

test('scene clockAt moves the clock forward, never back', () => {
  const sc = JSON.parse(JSON.stringify(SC));
  sc.scenes.hotel_lobby.clockAt = '2013-06-10T08:00:00Z';
  const e = new Engine(sc); e.start();
  e.act('look', 'bag'); e.act('use', 'laptop'); e.choose(1); e.act('call', 'lawyer'); e.act('move', 'lobby');
  assert.equal(e.state.clock, Date.parse('2013-06-10T08:00:00Z'));
  e.act('move', 'room');
  sc.scenes.hotel_room.clockAt = '2013-06-09T00:00:00Z';
  assert.ok(e.state.clock >= Date.parse('2013-06-10T08:00:00Z'));
});

test('engine warns when the clock overshoots a scene clockAt by a day or more', () => {
  const sc = JSON.parse(JSON.stringify(SC));
  sc.scenes.hotel_lobby.clockAt = '2013-06-09T02:00:00Z';
  sc.scenes.hotel_room.commands.find(c => c.verb === 'move').targets[0].actions = [{ time: 7200 }, { goto: 'hotel_lobby' }];
  const e = new Engine(sc); e.start();
  e.act('move', 'lobby');
  assert.equal(e.warnings.length, 1);
  assert.match(e.warnings[0], /hotel_lobby/);
});

test('lint warns about time values over two days (minutes, not seconds)', () => {
  const sc = JSON.parse(JSON.stringify(SC));
  sc.scenes.hotel_room.onEnter.push({ time: 86400 });
  const { warnings } = lint(sc);
  assert.ok(warnings.some(w => /time 86400 min = 60\.0 days/.test(w)));
});

test('clockMode "set" moves the clock back for flashbacks', () => {
  const sc = JSON.parse(JSON.stringify(SC));
  Object.assign(sc.scenes.hotel_lobby, { clockAt: '2013-01-09T06:00:00Z', clockMode: 'set' });
  const e = new Engine(sc); e.start();
  e.act('look', 'bag'); e.act('use', 'laptop'); e.choose(1); e.act('call', 'lawyer'); e.act('move', 'lobby');
  assert.equal(e.state.clock, Date.parse('2013-01-09T06:00:00Z'));
  assert.deepEqual(e.warnings, []);
});

test('clockTo moves the clock forward to a named moment, never back', () => {
  const sc = JSON.parse(JSON.stringify(SC));
  sc.scenes.hotel_room.commands.find(c => c.verb === 'think').targets[0].actions = [{ clockTo: '2013-06-09T12:00:00+08:00' }, { clockTo: '2013-06-09T11:00:00+08:00' }];
  const e = new Engine(sc); e.start();
  e.act('think', 'plan');
  assert.equal(e.state.clock, Date.parse('2013-06-09T04:00:00Z'));
});

test('GD-DEDUCE-001: a note with the same id and new text is revised in place and keeps the old text', () => {
  const sc = { meta: { id: 't', start: 'a', startTime: '2013-01-01T00:00:00Z' }, scenes: { a: { commands: [{ verb: 'think', targets: [
    { id: 'w', label: { ja: 'w', en: 'w' }, actions: [{ note: { id: 'MIS_x', text: { ja: '誤', en: 'wrong' }, kind: 'guess' } }] },
    { id: 'r', label: { ja: 'r', en: 'r' }, actions: [{ note: { id: 'MIS_x', text: { ja: '訂正', en: 'revised' }, kind: 'guess' } }] }] }] } }, endings: {} };
  const e = new Engine(sc, createState(sc)); e.start();
  e.act('think', 'w'); e.act('think', 'r');
  const n = e.state.notes.filter(n => n.id === 'MIS_x');
  assert.equal(n.length, 1);
  assert.equal(n[0].text.en, 'revised');
  assert.equal(n[0].was.en, 'wrong');
});

test('R3: fade and pause become events; the choice that sets fail_end is remembered', () => {
  const sc = { meta: { start: 'a', startTime: '2013-01-01T00:00:00Z' }, items: {}, endings: { L: { type: 'failed', title: { ja: '', en: '' }, text: { ja: '', en: '' } } },
    scenes: {
      a: { checkpoint: true, onEnter: [{ fade: 'out', ms: 900 }, { pause: 1500 }, { choice: [
        { label: { ja: '誤り', en: 'Wrong' }, actions: [{ set: { fail_end: 'L' } }, { goto: 'fa_x' }] },
        { label: { ja: '正解', en: 'Right' }, actions: [] }] }] },
      fa_x: { checkpoint: false, onEnter: [{ choice: [{ label: { ja: '足掻く', en: 'Struggle' }, actions: [{ ending: 'L' }] }] }] } } };
  const e = new Engine(sc, createState(sc));
  const out = e.start();
  assert.deepEqual(out.filter(x => x.type === 'fade' || x.type === 'pause'), [{ type: 'fade', dir: 'out', ms: 900 }, { type: 'pause', ms: 1500 }]);
  e.choose(0); e.choose(0);
  assert.equal(e.state.ending, 'L');
  assert.equal(e.state.failedAt.choice.en, 'Wrong');
  assert.equal(e.state.endedBy.en, 'Struggle');
  e.retry();
  assert.equal(e.state.scene, 'a'); assert.equal(e.state.failedAt, undefined);
});
