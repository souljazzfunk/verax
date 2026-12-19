// Regressions against the real scenario (blind playtest 01). Skips if the build is absent.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { Engine, createState } from '../src/js/engine.js';

const PATH = new URL('../narrative/build/scenario.json', import.meta.url);
const SC = existsSync(PATH) ? JSON.parse(readFileSync(PATH, 'utf8')) : null;
const at = (scene) => { const e = new Engine(SC, createState(SC)); e.start(); e.state.pending = null; e._enter(scene, []); return e; };
const has = (...scenes) => !!SC && scenes.every(id => SC.scenes[id]);
const gone = (...scenes) => has(...scenes) ? false : 'scene removed in the R2 rewrite';
const thinkIds = (e) => (e.commands().find(c => c.verb === 'think')?.targets || []).map(t => t.id);

test('F1: 3/15 Think never collapses to a dead end before the clues are read', { skip: gone('c1_01_flashback') }, () => {
  const e = at('c1_01_flashback');
  for (let i = 0; i < 4; i++) {
    const ids = thinkIds(e);
    assert.ok(ids.length >= 1, `Think has options on pass ${i}`);
    assert.ok(ids.some(id => !/wait/.test(id)), 'a non-wait Think option stays available');
    const wait = ids.find(id => /wait/.test(id));
    if (wait) { e.act('think', wait); while (e.state.pending) e.choose(0); }
  }
});

test('F5: Oahu moves keep the clock in spring 2013, with narration', { skip: gone('c1_03_wardrive') }, () => {
  const e = at('c1_03_wardrive');
  for (let i = 0; i < 4; i++) {
    const move = e.commands().find(c => c.verb === 'move');
    if (!move) break;
    const t = move.targets.find(x => x.id !== 'done' && x.id !== 'home') || move.targets[0];
    const out = e.act('move', t.id);
    if (e.state.scene !== 'c1_03_wardrive') break;
    assert.ok(out.some(x => x.type === 'say'), `move ${t.id} prints a line`);
  }
  assert.ok(e.state.clock < Date.parse('2013-05-20T00:00:00Z'), new Date(e.state.clock).toISOString());
  assert.deepEqual(e.warnings, []);
});

const ids = (e, verb) => (e.commands().find(c => c.verb === verb)?.targets || []).map(t => t.id);
const run = (e, verb, id) => { const out = e.act(verb, id); return out; };

test('blind-02 N1: Mira waits take two steps and land on June 2 either way', { skip: !SC || SC.scenes.c2_01_room?.clockAt ? 'R2: Mira days are separate dated scenes (covered by playthrough.mjs)' : false }, () => {
  for (const postChoice of [0, 1]) {
    const e = at('c2_01_room');
    run(e, 'think', 'wait');
    assert.equal(new Date(e.state.clock).toISOString().slice(0, 10), '2013-05-24');
    run(e, 'use', 'laptop');
    if (ids(e, 'think').includes('i_publish_on_time')) run(e, 'think', 'i_publish_on_time');
    run(e, 'think', 'post'); e.choose(postChoice);
    if (ids(e, 'use').includes('sign')) { run(e, 'use', 'sign'); e.choose(3); } // Scenario 12/16: meeting signal is now a choice
    assert.ok(ids(e, 'think').includes('wait2'));
    run(e, 'think', 'wait2');
    assert.equal(new Date(e.state.clock).toISOString().slice(0, 10), '2013-06-02', `post choice ${postChoice}`);
    run(e, 'use', 'laptop');
    assert.ok(ids(e, 'move').includes('alligator'));
    assert.deepEqual(e.warnings, []);
  }
});

// blind-02 N4/N6 removed in R3: staying now needs I_PAPERLESS and the TV is a daily loop (narrative/R3_report.md).

test('playtest 12/16: "the connection itself is evidence" waits for the partner-agency page', { skip: gone('c1_03b_readboard') }, () => {
  const e = at('c1_03b_readboard');
  e.state.flags.ev_heartbeat_logs = true;
  e.act('look', 'readboard'); while (e.state.pending) e.choose(0);
  assert.ok(!thinkIds(e).includes('i_network_is_evidence'), 'not offered before the partner page');
  e.act('look', 'partners'); while (e.state.pending) e.choose(0);
  assert.ok(thinkIds(e).includes('i_network_is_evidence'), 'offered after the partner page');
});

// R2 (2026-12-17): scene fields the UI reads.
const allChoices = (node, out = []) => { if (Array.isArray(node)) node.forEach(n => allChoices(n, out)); else if (node && typeof node === 'object') { if (Array.isArray(node.choice)) out.push(node); Object.values(node).forEach(v => allChoices(v, out)); } return out; };

test('R2: hub scenes keep the clock (no clockAt)', { skip: gone('h_home') }, () => {
  for (const [id, sc] of Object.entries(SC.scenes)) if (/^h_(home|spot_)/.test(id)) assert.ok(!sc.clockAt, id);
});

test('R2: exit counter and SVO arrival use the counter screen', { skip: gone('c3_07_airport', 'c4_01_transfer') }, () => {
  for (const id of ['c3_07_airport', 'c4_01_transfer']) {
    const uis = allChoices(SC.scenes[id]).map(c => c.ui).filter(Boolean);
    assert.ok(uis.includes('counter'), `${id} has a counter choice (${uis})`);
  }
});

test('R2: the checkout escape shows a countdown with a label in both languages', { skip: gone('c2_08_escape') }, () => {
  const cd = SC.scenes.c2_08_escape.countdown;
  assert.ok(cd && !Number.isNaN(Date.parse(cd.until)), 'countdown.until parses');
  assert.ok(cd.label.ja && cd.label.en);
  assert.ok(Date.parse(cd.until) > Date.parse(SC.scenes.c2_08_escape.clockAt), 'deadline is after the scene opens');
});

test('R2: Hawaii mission board shows nine tasks and hides the order until it is deduced', { skip: !SC?.meta?.missionBoard && 'no board' }, async () => {
  const { boardView } = await import('../src/js/engine.js');
  const e = new Engine(SC, createState(SC)); e.start();
  assert.equal(boardView(SC, e.state), null, 'hidden in the prologue');
  e.state.flags.h_intro = true;
  const b = boardView(SC, e.state);
  assert.equal(b.length, 9);
  assert.ok(b.every(t => t.note === null), 'no order shown before any deduction');
  assert.equal(b.find(t => t.id === 'MB1').status, 'open');
  assert.equal(b.find(t => t.id === 'MB7').status, 'locked');
  // every flag the board reads is one the scenario sets somewhere
  const blob = JSON.stringify(SC.scenes);
  for (const t of SC.meta.missionBoard.tasks) {
    for (const c of [t.done, t.available, t.note?.flag]) if (typeof c === 'string') {
      const f = c.replace(/^!/, '');
      assert.ok(blob.includes(`"${f}":true`) || blob.includes(`"${f}": true`) || /^inf_/.test(f), `${t.id} reads ${f}, which the scenario sets`);
    }
  }
  e.state.flags.clapper_done = true; e.state.flags.mb5 = true; e.state.flags.inf_i_carry_before_leave = true;
  const b2 = boardView(SC, e.state);
  assert.equal(b2.find(t => t.id === 'MB5').status, 'done');
  assert.deepEqual(b2.find(t => t.id === 'MB7').note.after, ['MB5']);
  e.state.visited.h_depart = 1;
  assert.equal(boardView(SC, e.state), null, 'gone once Ed leaves Hawaii');
});
