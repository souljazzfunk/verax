// Scripted playthroughs of narrative/build/scenario.json through the real engine.
// Full-game BFS explodes, so we prove the golden path and one path to every ending.
// Usage (from snowden-game/): node narrative/tools/playthrough.mjs
import { readFileSync } from 'node:fs';
import { Engine, createState } from '../../src/js/engine.js';
const sc = JSON.parse(readFileSync(new URL('../build/scenario.json', import.meta.url)));

// R2 flow (chronological). Each array is one stretch of the golden path.
const PRO = ["look:calls",1,"look:prism","look:xks",0,"look:logs","wait:wait_next","move:next","look:clipping","think:who",2,"wait:wait_go","move:go"];
const H1 = ["look:article","decide:journalist",0,"think:i_network_is_evidence","think:i_crypto_required","move:spot_mall",2,1,"use:send",0,"move:leave","wait:wait","move:spot_res","use:inbox","use:send","move:leave","wait:wait","move:spot_beach","use:inbox","move:leave","think:i_poitras_safe","move:spot_lib","use:send","move:leave","wait:wait","move:spot_univ","use:inbox","use:send",0,"move:leave","wait:wait","move:spot_hotel","use:inbox","move:leave","think:i_verify_then_send","look:check_keys","move:spot_harbor","use:send",0,"move:leave","wait:wait_work","move:work"];   // R3: articles and the plan first; 10 contact spots, replies arrive while waiting at home
const CL = ["look:tv","move:desk","look:monitor","look:heatmap","look:partners","think:r_lie","move:go_home","move:home"];   // 3/12 Clapper + Boundless Informant, then the car
const H2 = ["look:cables","think:i_let_journalists_judge","use:mb4",0,0,0,1,1,0,"move:spot_airport","use:inbox","use:research","move:leave","look:briefing","think:i_carry_before_leave","use:mb5","look:news","look:dest","think:i_where_first","think:i_hk_buys_time","use:mb8",7,"think:i_publish_after_exit","move:spot_roof","use:send",0,0,"move:leave","wait:wait","move:spot_town","use:inbox","use:send","move:leave","wait:wait","move:spot_mall","use:inbox","move:leave","look:medical","think:i_true_cover","use:mb7",0,"talk:lindsay","look:card","think:i_ignorance_protects","use:mb9",0,"wait:depart","think:lindsay","wait:wait_go","move:go","show:passport","move:board"];   // mission board to departure (climax 1)
const C2 = ["use:phone","look:door",0,"wait:wait",0,"use:laptop","look:roving","look:ethics","think:i_publish_on_time","decide:post",1,"think:home","use:invite",1,2,3,0,"wait:wait2","use:laptop","wait:wait_alligator","move:alligator","wait:wait10","decide:decide",3,0,"move:go_decide","look:journalists","look:ceiling","think:i_phones_are_mics","think:i_room_is_watched","talk:phones",0,"use:laptop",1,"wait:next","talk:who",0,"talk:why",0,"talk:you",0,"talk:macaskill",0,"show:ids","wait:next","look:tv","think:i_hunt_begins","wait:next","use:laptop","look:tv","think:i_plan_holds","move:next","call:front","think:i_verify_before_reacting","wait:wait","think:lindsay","talk:greenwald","look:tv","wait:sleep","think:i_reveal_on_own_terms","look:preview","talk:poitras",0,"wait:next"];   // HK wait, meeting, interviews, news, reveal (climax 2)
const ESC = ["call:lawyer",0,"use:pack",0,"use:tidy","use:checkout",1,"move:out",1]; // Mira escape
const C3 = ["ask:where","move:night","think:i_hosts_at_risk","ask:status","look:window","wait:days","look:pundit","ask:carry","ask:court","think:i_no_leverage","think:i_exit_window","decide:decide",2,"wait:wait_go_decide","move:go_decide","look:street","wait:days","ask:request","look:news","look:iceland","talk:intermediary","talk:harrison","wait:wait_move","move:move","look:news","ask:passport","talk:harrison","think:i_second_document","think:i_airspace","use:laptop",0,0,0,"use:map",2,"wait:wait_airport","move:airport","show:passport",0,0,0,0,"move:board",0];   // safe flats, disposal, HKG counter (climax 3)
const C4 = ["show:passport",0,0,0,0,"move:next","talk:answer",2,"wait:next","look:tv","think:i_paperless","wait:stay","look:james","look:around","use:bag",1,"use:food","look:paper","look:tv","talk:harrison","wait:next","look:map","look:routes","use:film",0,"talk:harrison","wait:next","think:i_transit_trap","decide:decide",2,"ask:papers","look:book",0,"look:tv","think:i_no_fair_trial","decide:decide",1];   // SVO, lounge (climax 4), 39 days in the transit zone
const GOLD = [...PRO, ...H1, ...CL, ...H2, ...C2, ...ESC, ...C3, ...C4];

// A single step may move the clock more than JUMP_H hours only when the player can see why:
// a scene cut, a dated/waiting label, or narration that says time passed (blind-02 N8).
const JUMP_H = 6;
const TIME_HINT = /\d+\/\d+|\d+月|\d+日|翌|朝|夜明け|昼|午後|夕方|夜通し|夜が明け|日後|日間|時間後|待つ|待ち|眠|wait|days?\b|morning|afternoon|evening|dawn|overnight|night|later|sleep|hours?\b|weeks?\b/i;
const jumpSeen = new Set();
function checkJump(e, step, before, out) {
  const h = (e.state.clock - before.clock) / 3600000;
  if (h <= JUMP_H || e.state.scene !== before.scene || e.state.ending) return null;
  const [v, t] = typeof step === 'string' ? step.split(':') : [];
  const tgt = (sc.scenes[before.scene].commands || []).filter(c => c.verb === v).flatMap(c => c.targets || []).find(x => x.id === t);
  const text = [tgt?.label?.ja, tgt?.label?.en, ...out.filter(o => o.type === 'say').flatMap(o => [o.text?.ja, o.text?.en])].join(' ');
  if (TIME_HINT.test(text)) return null;
  const key = `${e.state.scene} ${step}`;
  if (jumpSeen.has(key)) return null;
  jumpSeen.add(key);
  return `step ${step} in ${e.state.scene} moves the clock ${h.toFixed(1)}h with no visible time cue`;
}

// D-038: independent answer key. Do not derive the expected clues from success actions.
const proofKey = {
  r_lie: 'bulk_phone_records', i_internal_futile: 'drake_file',
  i_network_is_evidence: 'xks_training', i_crypto_required: 'prism_slides xks_training',
  i_poitras_safe: 'poitras_binney_article', i_verify_then_send: 'key_fingerprint',
  i_let_journalists_judge: 'cablegate_lesson', i_carry_before_leave: 'leave_access_review',
  i_where_first: 'four_to_six_weeks', i_hk_buys_time: 'hk_extradition_law',
  i_publish_after_exit: 'leak_hunt_speed', i_true_cover: 'epilepsy_record',
  i_ignorance_protects: 'lindsay_note', i_publish_on_time: 'post_72h_refusal',
  i_phones_are_mics: 'phone_mic', i_room_is_watched: 'red_hood',
  i_hunt_begins: 'heartbeat_logs', i_plan_holds: 'headlines',
  i_verify_before_reacting: 'fire_alarm', i_reveal_on_own_terms: 'colleague_suspicion',
  i_hosts_at_risk: 'helpers_status', i_no_leverage: 'carry_risk', i_exit_window: 'tibbo_advice',
  i_second_document: 'passport_warning', i_airspace: 'harrison_route',
  i_paperless: 'passport_revoked', i_transit_trap: 'morales_news', i_no_fair_trial: 'holder_letter'
};
const reviewed = new Set();
function checkProofs(e, t, conclusion) {
  if (reviewed.has(t)) return;
  const keys = proofKey[t].split(' ').map(id => 'ev_' + id);
  const opts = e.state.pending.options;
  const fail = msg => { throw new Error(t + ': ' + msg); };
  if (opts.length <= keys.length || !keys.every(k => opts.some(o => o.if === k))) fail('missing clue or distractor');
  for (const [i, opt] of opts.entries()) {
    if (!opt.label.ja || !opt.label.en || !e.state.flags[opt.if]) fail('unavailable clue ' + opt.if);
    const trial = new Engine(sc, structuredClone(e.state));
    const correct = keys.includes(opt.if);
    trial.choose(i);
    const flags = trial.state.flags;
    if (!!flags['inf_' + t] !== correct || !!flags['credit_' + t] !== correct) fail('wrong grade for ' + opt.if);
    if (correct) continue;
    trial.act('think', t);
    trial.choose(conclusion);
    const retry = trial.state.pending?.options.findIndex(o => o.if === keys[0]);
    if (!(retry >= 0)) fail('no retry after ' + opt.if);
    trial.choose(retry);
    if (!flags['inf_' + t] || flags['credit_' + t]) fail('incorrect retry credit');
  }
  reviewed.add(t);
}

function solveDeduction(e, t) {
  const flag = 'inf_' + t;
  const has = (acts, pred) => JSON.stringify(acts || []).includes(pred);
  const c = e.state.pending.options.findIndex(o => has(o.actions, '"choice"'));
  if (c < 0) throw new Error(`deduction ${t}: no correct conclusion`);
  e.choose(c);
  checkProofs(e, t, c);
  const g = e.state.pending?.options.findIndex(o => has(o.actions, `"${flag}":true`));
  if (g == null || g < 0) throw new Error(`deduction ${t}: correct grounds not offered (notebook lacks the evidence)`);
  e.choose(g);
  if (!e.state.flags[flag]) throw new Error(`deduction ${t}: not reached`);
}

const ARCS = new Set();
function run(name, steps, expect) {
  let packed = 0, replied = 0;
  const e = new Engine(sc, createState(sc)); e.start();
  let lastClock = e.state.clock, lastScene = e.state.scene;
  for (const [i, s] of steps.entries()) {
    if (e.state.ending) { if (e.state.ending === expect) break; return fail(`ended early (${e.state.ending}) at step ${i}`); }
    const before = { clock: e.state.clock, scene: e.state.scene };
    let out;
    if (typeof s === 'number') {
      if (!e.state.pending) return fail(`step ${i}: expected a choice, scene ${e.state.scene}`);
      out = e.choose(s);
    } else {
      if (e.state.pending) return fail(`step ${i} ${s}: a choice is pending in ${e.state.scene}`);
      const [v, t] = s.split(':');
      const ok = e.commands().some(c => c.verb === v && c.targets.some(x => x.id === t));
      if (!ok) return fail(`step ${i} ${s}: not available in ${e.state.scene}. Have: ${e.commands().map(c => c.verb + '[' + c.targets.map(x => x.id) + ']').join(' ')}`);
      if (name === 'golden path' && e.state.scene === 'h_home') {
        const cmds = e.homeTasks().flatMap(task => task.commands || []);
        if (!cmds.some(c => c.verb === v && c.targets.some(x => x.id === t))) return fail('No open board task for ' + s);
        if (!e.state.flags.inf_i_verify_then_send && cmds.some(c => c.targets.some(x => x.id === 'check_keys')))
          return fail('Key check visible before deduction');
      }
      out = e.act(v, t);
      // Deductions are questions now (GD-DEDUCE-001): answer them right unless the script picks explicitly.
      if (v === 'think' && e.state.pending && typeof steps[i + 1] !== 'number' && JSON.stringify(e.state.pending.options).includes(`"inf_${t}":true`)) solveDeduction(e, t);
    }
    for (const event of out) {
      if (event.text?.ja.includes('USBを抜き')) packed++;
      if (event.text?.ja.includes('〈ローラへ〉')) replied++;
    }
    // R3-26: a Move changes the place, never the date (same time zone; fail arcs start only after their choice).
    if (typeof s === 'string' && s.startsWith('move:') && !e.state.ending) {
      const tz = sc.scenes[before.scene].tz, day = t => new Date(t).toLocaleDateString('en-CA', { timeZone: tz });
      if (sc.scenes[e.state.scene].tz === tz && day(before.clock) !== day(e.state.clock)) return fail(`step ${i} ${s}: a move changed the date (${day(before.clock)} -> ${day(e.state.clock)})`);
    }
    if (e.state.scene.startsWith('fa_')) ARCS.add(e.state.scene);
    const jump = checkJump(e, s, before, out || []);
    if (jump) { console.log(`FAIL time cue: ${jump}`); process.exitCode = 1; }
    if (e.state.clock < lastClock && true) return fail(`step ${i}: clock went back in ${e.state.scene} (${new Date(e.state.clock).toISOString()})`);
    lastClock = e.state.clock; lastScene = e.state.scene;
  }
  if (name === 'golden path' && (packed !== 1 || replied !== 1)) return fail('Pack-up/reply counts: ' + packed + '/' + replied);
  if (e.warnings.length) return fail(`engine warnings: ${e.warnings.join(' | ')}`);
  const got = e.state.ending;
  if (got !== expect) return fail(`expected ${expect}, got ${got} (scene ${e.state.scene}, heat ${e.state.heat}, trace ${e.state.flags.trace}, disclosure ${e.state.flags.disclosure}, names ${e.state.flags.gave_names})`);
  console.log(`ok   ${name.padEnd(22)} -> ${got}  (heat ${e.state.heat}, trace ${e.state.flags.trace ?? 0}, disclosure ${e.state.flags.disclosure ?? 0})`);
  return true;
  function fail(m) { console.log(`FAIL ${name}: ${m}`); process.exitCode = 1; return false; }
}


const upto = (arr, s, n = 0) => { let i = -1; for (let k = 0; k <= n; k++) i = arr.indexOf(s, i + 1); if (i < 0) throw new Error(`step ${s} not in script`); return arr.slice(0, i); };
const last = (arr, s) => arr.slice(0, arr.lastIndexOf(s));
const sub = (arr, from, to) => { const k = JSON.stringify(from); const i = arr.findIndex((_, j) => JSON.stringify(arr.slice(j, j + from.length)) === k); if (i < 0) throw new Error('sub: ' + from); return [...arr.slice(0, i), ...to, ...arr.slice(i + from.length)]; };
const HAW = [...PRO, ...H1, ...CL];
const careless = H2.map((s, i) => (i > H2.indexOf('use:mb4') && i <= H2.indexOf('use:mb4') + 5) ? 0 : s);  // hand over the private photo and the names list
const H1b = H1.filter(s => s !== 'look:check_keys');
const PRE2 = [...HAW, ...H2];
const PRE_ESC = [...PRE2, ...C2];
const PRE3 = [...PRE_ESC, ...ESC];
const PRE4 = [...PRE3, ...C3];
const MB8 = [...HAW, ...upto(H2, 'use:mb8'), 'use:mb8'];
// R3-24: every wrong decision opens a fail arc (crack, closing in, the end). The trailing 0 answers the arc's closing-in choice.
run('golden path', GOLD, 'END_TRUE');
run('Arrange a safe destination before publication', [...PRO, ...H1, ...CL, ...H2,
  ...C2.slice(0, -1), 'move:leave_early', 'wait:next', 'call:lawyer', 0, ...ESC.slice(4), ...C3, ...C4], 'END_TRUE');
// Hawaii
run('plaintext to Greenwald', [...PRO, ...upto(H1, 'use:send'), 'use:send', 1, 0, 0], 'LOSS_TRACED');
run('work terminal twice', [...PRO, ...upto(H1, 'move:spot_mall'), 'move:spot_mall', 0, 0, 1], 'LOSS_TRACED');
run('unchecked reply key', [...PRO, ...last(H1b, 'use:send'), 'use:send', 0, 2], 'LOSS_HAWAII_INTERCEPT');
run('unchecked alternate key', [...PRO, ...last(H1b, 'use:send'), 'use:send', 1, 0], 'LOSS_HAWAII_INTERCEPT');
run('buried inside', [...HAW, 'think:legal', 'think:i_internal_futile', 'use:mb_ogc', 0, 1], 'LOSS_BURIED');
run('leave before carry', [...HAW, ...upto(H2, 'use:mb5'), 'look:medical', 'think:i_true_cover', 'use:mb7', 0, 'use:mb5', 'use:mb5', 0], 'LOSS_HAWAII_AUDIT');
run('publish before exit', [...HAW, ...upto(H2, 'use:send'), 'use:send', 1, 'move:leave', 'move:spot_town', 'use:send', 1, 2], 'LOSS_HAWAII_SUSPECT');
run('dump', [...HAW, ...upto(H2, 'use:mb4'), 'use:mb4', 0, 0, 0, 1, 1, 1, 0], 'BAD_DUMP');
run('stay in the US', [...MB8, 0, 0], 'LOSS_ARRESTED_US');
run('fly to London', [...MB8, 1, 1], 'LOSS_ARRESTED_UK');
run('fly to Europe', [...MB8, 2, 0], 'LOSS_EXTRADITED_EUROPE');
run('fly to Iceland', [...MB8, 3, 2], 'LOSS_EXTRADITED_ICELAND');
run('fly to Latin America', [...MB8, 4, 2], 'LOSS_SEIZED_LATAM');
run('fly to China/Russia', [...MB8, 5, 1], 'LOSS_DISCREDITED');
run('Middle East, then HK', sub(GOLD, ['use:mb8', 7], ['use:mb8', 6, 'use:mb8', 7]), 'END_TRUE');
run('tell lindsay', [...HAW, ...upto(H2, 'use:mb9'), 'use:mb9', 1, 0, 2], 'LOSS_ENDANGERED');
// Hong Kong
run('quiet tray, feigned sleep', [...PRE2, ...sub(C2, ['wait:wait', 0], ['wait:wait', 1]), ...ESC, ...sub(C3, ['move:board', 0], ['move:board', 1]), ...C4], 'END_TRUE');
run('mira: run out the clock', [...PRE_ESC, 'wait:stay', 'wait:stay', 'wait:stay', 'wait:stay', 'wait:stay', 0], 'LOSS_ARRESTED_MIRA');
run('phone lindsay', [...PRE3, 'ask:where', 'move:night', 'call:ownphone', 1, 1], 'LOSS_TRACED_PHONE');
run('go out twice', [...PRE3, 'ask:where', 'move:night', 'move:outside', 1, 'move:outside', 1, 0], 'LOSS_ENDANGERED_HOSTS');
run('fight in HK', [...PRE3, ...upto(C3, 'decide:decide'), 'decide:decide', 0, 1], 'LOSS_EXTRADITED');
run('ask Beijing', [...PRE3, ...upto(C3, 'decide:decide'), 'decide:decide', 1, 0], 'LOSS_COMPROMISED_CHINA');
run('via Europe', [...PRE3, ...upto(C3, 'use:map'), 'use:map', 0, 2], 'LOSS_ARRESTED_ROUTE');
run('wait at HKIA', [...PRE3, ...upto(C3, 'show:passport'), 'wait:wait', 1, 0], 'LOSS_EXTRADITED_LATE');
run('step out at the HKG counter', [...PRE3, ...upto(C3, 'show:passport'), 'show:passport', 3, 0], 'LOSS_EXTRADITED');
run('leave the counter line', [...PRE3, ...upto(C3, 'show:passport'), 'show:passport', 0, 2, 1], 'LOSS_EXTRADITED');
run('carry documents', [...PRE3, ...sub(C3, ['use:laptop', 0, 0, 0], ['use:laptop', 1, 0, 0]), ...upto(C4, 'talk:answer'), 0], 'LOSS_COMPROMISED');
// Moscow
run('packed bag and short stories', [...PRE4, ...sub(sub(sub(C4, ['use:bag', 1], ['use:bag', 0]), ['use:film', 0], ['use:film', 1]), ['look:book', 0], ['look:book', 1])], 'END_TRUE');
run('accept offer', [...PRE4, ...upto(C4, 'talk:answer'), 'talk:answer', 0, 0], 'LOSS_COMPROMISED');
run('force SU150', [...PRE4, ...upto(C4, 'wait:stay'), 'move:gate', 1, 1], 'LOSS_ARRESTED_GATE');
run('give in during the wait', [...PRE4, ...upto(C4, 'look:paper'), 'talk:trade', 1, 2], 'LOSS_COMPROMISED');
run('president jet (IF)', [...PRE4, ...upto(C4, 'decide:decide'), 'decide:decide', 0, 0], 'END_LATAM');
run('trade with Russia', [...PRE4, ...upto(C4, 'decide:decide'), 'decide:decide', 1, 1], 'LOSS_COMPROMISED');
run('withdraw leave, then carry', [...HAW, ...upto(H2, 'use:mb5'), 'look:medical', 'think:i_true_cover', 'use:mb7', 0, 'use:mb5', 'use:withdraw', ...H2.slice(H2.indexOf('use:mb5')).filter(x => x !== 'look:medical' && x !== 'think:i_true_cover'), ...C2, ...ESC, ...C3, ...C4], 'END_TRUE');
run('Holder passport', [...PRE4, ...upto(C4, 'decide:decide', 1), 'decide:decide', 0, 0], 'LOSS_ARRESTED_HOLDER');
run('careless sorting -> price', [...HAW, ...careless, ...C2, ...ESC, ...C3, ...C4], 'END_PUB');
run('president jet, careless', [...HAW, ...careless, ...C2, ...ESC, ...C3, ...upto(C4, 'decide:decide'), 'decide:decide', 0, 2], 'LOSS_INTERCEPTED');
// Every slip that has a real-world precaution, none fatal on its own: together they add up to capture.
let SL = sub(PRO, ['look:xks', 0], ['look:xks', 1]);
let SH1 = sub(H1, ['move:spot_mall', 2, 1], ['move:spot_mall', 0, 2, 0]);
let SH2 = sub(sub(H2, ['use:mb7', 0], ['use:mb7', 1]), ['move:spot_roof', 'use:send', 0, 0], ['move:spot_roof', 'use:send', 2, 0]);
let SC2 = sub(sub(C2, ['talk:phones', 0], ['talk:phones', 1]), ['decide:post', 1], ['decide:post', 0]);
run('sloppy -> captured', [...SL, ...SH1, ...CL, ...SH2, ...SC2, 'call:lawyer', 0, 'use:pack', 1, 'look:lobby', 'wait:stay', 'use:checkout', 0, 'move:out', ...C3, ...C4], 'caught_heat');
// R3-16 regression: the phones can be put away once only.
{ const e = new Engine(sc, createState(sc)); e.start();
  const pre = [...PRE2, ...upto(C2, 'talk:phones'), 'talk:phones', 0];
  for (const st of pre) { if (typeof st === 'number') e.choose(st); else { const [v, t] = st.split(':'); e.act(v, t); if (v === 'think' && e.state.pending && JSON.stringify(e.state.pending.options).includes(`"inf_${t}":true`)) solveDeduction(e, t); } }
  const again = e.commands().some(c => c.verb === 'talk' && c.targets.some(x => x.id === 'phones'));
  console.log(again ? 'FAIL phones once: talk:phones offered again' : 'ok   phones once            -> not offered again'); if (again) process.exitCode = 1; }
// R3-24: every fail arc is walked to its end by some run above.
{ const all = Object.keys(sc.scenes).filter(k => k.startsWith('fa_')); const miss = all.filter(k => !ARCS.has(k));
  console.log(miss.length ? `FAIL fail arcs never walked: ${miss.join(', ')}` : `ok   fail arcs walked       -> ${all.length}/${all.length}`); if (miss.length) process.exitCode = 1; }

if (reviewed.size !== Object.keys(proofKey).length) throw new Error('Unreviewed deductions: ' + Object.keys(proofKey).filter(t => !reviewed.has(t)));
console.log('ok   deduction proof and retry checks:', reviewed.size);
