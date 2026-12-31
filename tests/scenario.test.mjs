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

test('The early network deduction uses logs, while the March map leads to partner agencies', () => {
  const home = at('h_home');
  Object.assign(home.state.flags, { chose_journalist: true, ev_xks_training: true });
  assert.ok(!thinkIds(home).includes('i_network_is_evidence'));
  home.state.flags.ev_heartbeat_logs = true;
  assert.ok(thinkIds(home).includes('i_network_is_evidence'));
  const desk = at('p02_desk');
  const partners = () => desk.commands().some(c => c.targets.some(t => t.id === 'partners'));
  assert.equal(partners(), false);
  desk.act('look', 'heatmap');
  assert.equal(partners(), true);
  const map = desk.act('look', 'partners');
  assert.doesNotMatch(JSON.stringify(map), /空港|airport/i);
  assert.equal(desk.state.flags.ev_five_eyes_doc, true);
  desk.state.flags.inf_r_lie = true;
  assert.equal(partners(), true);
  assert.ok(!desk.act('look', 'partners').some(a => a.type === 'note'));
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

test('Prologue ties Yokota to closing all three files, before the date changes', () => {
  const e = at('pr_01_tunnel');
  const ids = () => e.commands().flatMap(c => c.targets.map(t => t.id));
  assert.ok(!ids().includes('yokota'));
  assert.ok(!ids().includes('partners') && !ids().includes('logs'));
  e.act('look', 'xks'); e.choose(0);
  e.act('look', 'calls'); e.choose(1);
  assert.ok(!ids().includes('wait_next'));
  const events = e.act('look', 'prism');
  assert.ok(events.some(ev => ev.text?.ja.includes('横田')));
  assert.deepEqual(ids(), ['logs']);
  e.act('look', 'logs');
  const cmd = e.commands().find(c => c.verb === 'wait');
  assert.equal(cmd.label.ja, '仕事に戻る');
  assert.doesNotMatch(cmd.targets[0].label.ja, /日まで|待つ/);
  assert.ok(e.act('wait', 'wait_next').some(ev => ev.type === 'time'));
  assert.ok(!ids().includes('wait_next'));
  assert.ok(!JSON.stringify(SC.scenes).includes('横田のことを思い出す'));
});

test('The development page loads the same scenario as the default build', () => {
  assert.deepEqual(JSON.parse(readFileSync(new URL('../src/data/scenario.json', import.meta.url))), SC);
});

test('An early inbox check cannot exhaust the Hawaii route or force a repeat', () => {
  const e = at('h_home');
  const f = e.state.flags;
  Object.assign(f, { chose_journalist: true, inf_i_network_is_evidence: true, inf_i_crypto_required: true,
    x1_sent: true, booted: true, spot_mall_uses: 1, spot_res_uses: 1, spot_beach_uses: 1 });
  const hasTarget = id => e.commands().some(c => c.targets.some(t => t.id === id));
  const start = e.state.clock;
  e.act('wait', 'wait_night');
  assert.equal(e.state.clock - start, 86400000);
  assert.ok(!f.x1_ready);
  assert.ok(!hasTarget('spot_other'));
  e.act('move', 'spot_lib');
  e.act('use', 'inbox');
  assert.ok(!f.x1_got);
  e.act('move', 'leave');
  for (let i = 0; i < 2; i++) {
    assert.ok(hasTarget('spot_other'));
    const heat = e.state.heat;
    const events = e.act('move', 'spot_other');
    const arrived = events.findIndex(a => a.type === 'scene');
    assert.ok(arrived >= 0 && events.findIndex(a => a.text?.ja.includes('いつもの道を外れ')) > arrived);
    assert.equal(e.state.scene, 'h_spot_other');
    assert.equal(e.state.heat, heat);
    e.act('move', 'leave');
  }
  e.act('wait', 'wait');
  e.act('move', 'spot_other');
  e.act('use', 'inbox');
  assert.ok(f.x1_got);
  e.act('move', 'leave');
  f.x3_sent = true;
  assert.ok(hasTarget('spot_univ') && !hasTarget('spot_other'));
});

test('The ordinary details of the break room belong to the first visit only', () => {
  const first = JSON.stringify(SC.scenes.pr_02_break.onEnter);
  const later = JSON.stringify(SC.scenes.p01_breakroom);
  for (const detail of ['コーヒーメーカー', '電子レンジ', '地下三十メートル', 'microwave']) {
    assert.ok(first.includes(detail));
    assert.ok(!later.includes(detail));
  }
  assert.match(later, /上院の公聴会/);
  assert.doesNotMatch(later, /"id":"room"/);
});

test('Date cards follow the clock change and sorting documents stays on the same night', () => {
  const e = at('h_home');
  Object.assign(e.state.flags, { x1_sent: true, clapper_done: true, inf_i_let_journalists_judge: true });
  const events = e.act('wait', 'wait');
  const atTime = events.findIndex(x => x.type === 'time');
  const atDate = events.findIndex(x => x.text?.ja.includes('12月15日'));
  assert.ok(atTime >= 0 && atTime < atDate && atDate < events.findIndex(x => x.text?.ja.includes('あれから')));
  const cards = e.act('use', 'mb4');
  assert.ok(cards.some(x => x.type === 'choice'));
  assert.ok(!cards.some(x => x.type === 'fade' || x.type === 'time'));
});

test('Heat for a personal search arrives once with the reflection, even across a save', () => {
  const e = at('pr_01_tunnel');
  const initial = e.state.heat;
  e.act('look', 'xks');
  assert.ok(!e.choose(1).some(x => x.type === 'heat'));
  assert.equal(e.state.heat, initial);
  const loaded = new Engine(SC, JSON.parse(JSON.stringify(e.state)));
  const out = [];
  loaded._enter('pr_02_break', out);
  const i = out.findIndex(x => x.type === 'heat');
  assert.equal(out[i-1].speaker, 'ed_inner');
  assert.equal(loaded.state.heat, initial + 8);
  loaded._enter('pr_02_break', []);
  assert.equal(loaded.state.heat, initial + 8);
});

test('FBI article remains available at the interview and is the decisive evidence', () => {
  const e = at('c2_03_rules');
  e.act('look', 'journalists');
  assert.ok(ids(e,'look').includes('roving'));
  e.act('look','roving');
  e.act('think','i_phones_are_mics');
  e.choose(e.choiceOptions().findIndex(o => o.label.ja.includes('マイクになる')));
  const answers = e.state.pending.options.filter(o => JSON.stringify(o.actions).includes('"inf_i_phones_are_mics":true'));
  assert.equal(answers.length, 1);
  assert.match(answers[0].label.ja, /FBI/);
});

test('Flight narration has a distinct view for departure, night and Kowloon', () => {
  const e = at('h_airport');
  e.state.flags.cleared = true;
  const events = e.act('move','board');
  assert.deepEqual(events.slice(0, 4), [{type:'fade', dir:'out', ms:1200}, {type:'pause', ms:2000}, {type:'view', id:'takeoff'}, {type:'fade', dir:'in', ms:1200}]);
  const taxi = events.findIndex(x => x.type === 'view' && x.id === 'kowloon');
  assert.deepEqual(events.slice(taxi - 2, taxi), [{type:'fade', dir:'out', ms:1200}, {type:'pause', ms:2000}]);
  assert.equal(events[taxi + 1].dir, 'in');
  assert.deepEqual(events.filter(x => x.type === 'view').map(x => x.id), ['takeoff','night','kowloon']);
});

test('Reconsidering the home line creates neither a trace nor a delayed penalty', {skip: !SC}, () => {
  const e = at('h_home');
  const before = structuredClone(e.state);
  assert.ok(e.act('use', 'home_line').some(a => a.text?.ja.includes('やめておく')));
  for (const k of ['heat', 'pendingHeat', 'flags']) assert.deepEqual(e.state[k], before[k]);
});

test('Leave is requested at work and cancel restores the day and the application', {skip: !SC}, () => {
  const e = at('h_home');
  Object.assign(e.state.flags, {clapper_done: true, inf_i_true_cover: true});
  const before = structuredClone(e.state);
  const events = e.act('use', 'mb7');
  assert.equal(events.find(a => a.type === 'view')?.id, 'office');
  assert.ok(e.cancel());
  assert.deepEqual(e.state, before);
  e.act('use', 'mb7');
  assert.ok(e.choose(0).some(a => a.type === 'view' && a.id === 'home'));
});

test('The restaurant question can be cancelled after returning at 10:20, even after a save', {skip: !SC}, () => {
  const e = at('c2_02_alligator');
  e.act('wait', 'wait10');
  const before = structuredClone(e.state);
  e.act('decide', 'decide');
  e.choose(3);
  assert.match(e.state.pending.prompt.ja, /レストラン/);
  const restored = new Engine(SC, JSON.parse(JSON.stringify(e.state)));
  assert.ok(restored.cancel());
  assert.deepEqual(restored.state, JSON.parse(JSON.stringify(before)));
});

test('Tibbo answers first and the June news advances only once without a blackout', {skip: !SC}, () => {
  const e = at('c3_01_lawyer');
  assert.deepEqual(e.commands().flatMap(c => c.targets.map(t => t.id)), ['where']);
  assert.ok(e.act('ask', 'where').some(a => a.text?.ja.includes('ウォン')));
  const news = at('c3_03_fight');
  assert.equal(news.act('look', 'news').find(a => a.type === 'time')?.noFade, true);
  assert.ok(!news.act('look', 'news').some(a => a.type === 'time'));
});

test('Life in transit changes with the bag decision, without a daily TV loop', {skip: !SC}, () => {
  for (const packed of [true, false]) {
    const e = at('c4_04_nowhere');
    const start = structuredClone(e.state);
    e.act('use','bag');
    e.cancel();
    assert.deepEqual(e.state, start);
    e.act('use','bag');
    e.choose(packed ? 0 : 1);
    const dinner = e.act('use','food');
    assert.ok(dinner.some(a => a.text?.ja.includes(packed ? '昨日のを着て' : '脇の縫い目')));
    assert.ok(!ids(e,'look').includes('tv'));
    e.act('look','paper');
    assert.ok(ids(e,'look').includes('tv'));
    e.act('look','tv');
    assert.ok(!ids(e,'look').includes('tv'));
    e.act('talk','harrison');
    e.act('wait','next');
    assert.equal(e.state.scene,'c4_05_morales');
    e.act('look','map');
    e.act('look','routes');
    assert.ok(!ids(e,'talk').includes('harrison'));
    e.act('use','film');
    e.choose(0);
    assert.ok(ids(e,'talk').includes('harrison'));
    e.act('talk','harrison');
    assert.ok(!ids(e,'talk').includes('harrison'));
    assert.ok(ids(e,'wait').includes('next'));
    const arrival = [];
    e._enter('c4_06b_holder', arrival);
    assert.ok(arrival.some(a => a.text?.ja.includes(packed ? '持ち手' : '紙コップ')));
    assert.ok(!ids(e,'look').includes('tv'));
    e.act('ask','papers');
    e.act('look','book');
    e.choose(1);
    e.act('look','tv');
    assert.equal(new Date(e.state.clock).toISOString().slice(0,10),'2013-07-26');
    assert.ok(e.state.flags.ev_holder_letter);
  }
});

test('First evening at the Mira changes the sound heard during CNN without a suspicion penalty', {skip: !SC}, () => {
  for (const answer of [0, 1]) {
    for (const unplug of [false, true]) {
      const e = at('c2_01_room');
      if (unplug) e.act('use', 'phone');
      e.act('look', 'door');
      e.choose(0);
      const initial = structuredClone(e.state);
      const first = e.act('wait', 'wait');
      assert.ok(first.some(a => a.text?.ja.includes('枕の継ぎ目')));
      assert.ok(first.some(a => a.type === 'sfx' && a.id === 'knock'));
      const out = e.choose(answer);
      assert.equal(out.some(a => a.text?.ja.includes('僕が線を抜いた')), unplug && answer === 0);
      assert.equal(e.state.heat, initial.heat);
      assert.equal(e.state.flags.mira_days, 3);
      e._enter('c2_05_story', []);
      const tv = e.act('look', 'tv');
      const sounds = tv.filter(a => a.type === 'sfx').map(a => a.id);
      assert.ok(sounds.includes(answer ? 'knock' : 'trolley'));
      assert.ok(!sounds.includes(answer ? 'trolley' : 'knock'));
    }
  }
});

test('The minibar and the desk have distinct consequences', {skip: !SC}, () => {
  for (const i of [0, 1]) {
    const e = at('c2_03_rules');
    Object.assign(e.state.flags, {inf_i_phones_are_mics: true, ev_minibar: true});
    e.act('talk', 'phones');
    assert.equal(e.choiceOptions().length, 2);
    const out = e.choose(i);
    assert.equal(out.some(a => a.id === 'compressor'), i === 0);
    assert.equal(!!e.state.flags.phones_away, i === 0);
    assert.equal(!!e.state.pendingHeat?.phones, i === 1);
    assert.ok(!ids(e, 'talk').includes('phones'));
  }
});

test('SU213 keeps its window until the declaration, both after loading and after cancelling', {skip: !SC}, () => {
  for (const i of [0, 1]) {
    const e = at('c3_07_airport');
    e.state.flags.boarding = true;
    const start = structuredClone(e.state);
    const flight = e.act('move', 'board');
    assert.deepEqual(flight.slice(0, 4), [{type:'fade', dir:'out', ms:1200}, {type:'pause', ms:2000}, {type:'view', id:'cruise'}, {type:'fade', dir:'in', ms:1200}]);
    assert.equal(flight.find(a => a.type === 'view')?.id, 'cruise');
    const loaded = new Engine(SC, JSON.parse(JSON.stringify(e.state)));
    assert.equal(loaded.state.pending.travelView, 'cruise');
    e.cancel();
    assert.deepEqual(e.state, start);
    const events = loaded.choose(i);
    assert.equal(events.some(a => a.id === 'ice'), i === 1);
    const statement = events.findIndex(a => a.text?.ja.includes('香港政府'));
    assert.ok(statement > 0 && statement < events.findIndex(a => a.type === 'scene'));
    assert.deepEqual(events.slice(statement + 1, statement + 3), [{type:'fade', dir:'out', ms:1200}, {type:'pause', ms:2000}]);
    assert.equal(loaded.state.scene, 'c4_01_transfer');
    assert.ok(!loaded.state.flags.ev_passport_revoked);
  }
});

test('The travel deadline follows from Laura’s message before researching Hong Kong', () => {
  const e = at('h_home');
  Object.assign(e.state.flags, {x6_got: true, ev_four_to_six_weeks: true, ev_five_eyes_doc: true, ev_drake_file: true});
  assert.ok(thinkIds(e).includes('i_where_first'));
  e.act('think','i_where_first');
  e.choose(e.choiceOptions().findIndex(o => o.label.ja.startsWith('先に行き先')));
  const correct = e.state.pending.options.filter(o => JSON.stringify(o.actions).includes('"inf_i_where_first":true'));
  assert.equal(correct.length, 1);
  assert.match(correct[0].label.ja, /航空券/);
  assert.match(correct[0].label.en, /flights/);
  assert.ok(!thinkIds(at('c2_08_escape')).includes('i_hotel_burned'));
});

test('Destination exclusions survive a save and Esc, and the last place stays selectable', () => {
  const e = at('h_home');
  Object.assign(e.state.flags, {clapper_done:true, ev_leak_hunt_speed:true, inf_i_hk_buys_time:true});
  e.act('use','mb8');
  for (let i=0; i<8; i++) e.toggleDestination(i);
  const saved = new Engine(SC, JSON.parse(JSON.stringify(e.state)));
  assert.equal(saved.state.excludedPlaces.length,7);
  assert.deepEqual(saved.choose(0),[]);
  saved.cancel();
  assert.equal(saved.state.excludedPlaces.length,7);
  saved.toggleDestination(0);
  assert.ok(!saved.state.excludedPlaces.includes(0));
});

test('Sham Shui Po remembers the cube only if Ed played with the child', () => {
  for (const played of [false, true]) {
    const e = at('c3_04_shamshuipo');
    if (played) e.act('talk', 'child');
    const night = e.act('wait', 'days');
    for (const [lang, keys, cube, bread] of [['ja','鍵束','キューブ','パンを'], ['en','Keys jangle','cube','bread']]) {
      const lines = night.map(a => a.text?.[lang]).join(' ');
      assert.ok(lines.includes(keys));
      assert.equal(lines.includes(cube), played);
      assert.equal(lines.includes(bread), !played);
    }
    assert.equal(e.state.scene, 'c3_05_paperwork');
  }
});

test('Mira arrival chat is consumed independently of the Post reply and survives reload', () => {
  const e = at('c2_01_room');
  const has = (engine, verb, id) => engine.commands().some(c => c.verb === verb && c.targets.some(t => t.id === id));
  Object.assign(e.state.flags, {mira_days: 3});
  e.act('use', 'laptop');
  assert.ok(e.state.flags.ev_post_72h_refusal);
  assert.equal(has(e, 'use', 'laptop'), false);
  Object.assign(e.state.flags, {mira_days: 12, invite_done: true});
  e.state.clock = Date.parse('2013-06-02T20:00:00+08:00');
  assert.equal(has(e, 'wait', 'wait_alligator'), false);
  e.act('use', 'laptop');
  const loaded = new Engine(SC, JSON.parse(JSON.stringify(e.state)));
  assert.equal(has(loaded, 'use', 'laptop'), false);
  assert.ok(has(loaded, 'wait', 'wait_alligator'));
  loaded.act('wait', 'wait_alligator');
  const morning = loaded.state.clock;
  loaded.act('use', 'laptop');
  assert.equal(loaded.state.clock, morning);
  assert.equal(has(loaded, 'wait', 'wait_alligator'), false);
  assert.ok(has(loaded, 'move', 'alligator'));
});

test('Destination research stays available after reading Greenwald or composing a message', () => {
  const e = at('h_home');
  Object.assign(e.state.flags, {booted: true, clapper_done: true, x6_ready: true, did_send: true});
  e._enter('h_spot_roof', []);
  const canResearch = () => e.commands().some(c => c.targets.some(t => t.id === 'research'));
  assert.ok(canResearch());
  e.act('use', 'inbox');
  assert.ok(e.state.flags.x6_got);
  assert.ok(canResearch());
  e.act('use', 'research');
  assert.equal(canResearch(), false);
});
