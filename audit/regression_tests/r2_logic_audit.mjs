// 11 Logic Auditor — R2 logic audit through the REAL engine (src/js/engine.js) and build (narrative/build/scenario.json).
// SUPERSEDED for R3+ by r3_logic_audit.mjs (2026-12-17 JST). Kept for the R2 record; its Hawaii block scripts predate R3.
// Run from snowden-game/:  node audit/regression_tests/r2_logic_audit.mjs   (exit 1 if any S0/S1/S2 finding)
// Reads playthrough step scripts from narrative/tools/playthrough.mjs so it follows the scenario's own golden path.
import { readFileSync } from 'node:fs';
import { Engine, createState, boardView } from '../../src/js/engine.js';
const root = new URL('../../', import.meta.url);
const sc = JSON.parse(readFileSync(new URL('narrative/build/scenario.json', root)));
const pt = readFileSync(new URL('narrative/tools/playthrough.mjs', root), 'utf8');
const arr = n => JSON.parse(pt.match(new RegExp(`const ${n} = (\\[.*?\\]);`))[1]);
const [PRO, H1, CL, H2, C2, ESC, C3, C4] = ['PRO', 'H1', 'CL', 'H2', 'C2', 'ESC', 'C3', 'C4'].map(arr);
const GOLD = [...PRO, ...H1, ...CL, ...H2, ...C2, ...ESC, ...C3, ...C4];
// Canon (YAML) via a tiny JSON export made by the python side is avoided: we only need these tables.
const yaml = await import('node:child_process').then(cp => (p, q) => JSON.parse(cp.execFileSync('python3', ['-I', '-c',
  `import yaml,json,sys,datetime;print(json.dumps(yaml.safe_load(open(sys.argv[1])),default=str))`, p], { encoding: 'utf8', maxBuffer: 1 << 26 })));
const canonP = f => new URL('canon/' + f, root).pathname;
const GATES = yaml(canonP('deductions/hypothesis_matrix.yaml')).gates;
const INF = Object.fromEntries(yaml(canonP('deductions/inferences.yaml')).inferences.map(i => [i.id, i]));
const EV = Object.fromEntries(yaml(canonP('evidence/evidence_catalog.yaml')).evidence.map(e => [e.id, e]));
const findings = []; const F = (sev, id, msg) => findings.push({ sev, id, msg });
const TZ = { 'Pacific/Honolulu': -10, 'Asia/Hong_Kong': 8, 'Europe/Moscow': 4 };
const local = st => { const z = TZ[sc.scenes[st.scene].tz] ?? 0; return new Date(st.clock + z * 3600e3).toISOString().slice(0, 10); };

// ---------- helpers ----------
function fresh() { const e = new Engine(sc, createState(sc)); e.start(); return e; }
function clone(e) { const c = new Engine(sc, JSON.parse(JSON.stringify(e.state))); return c; }
function solve(e, t) {
  const has = (a, p) => JSON.stringify(a || []).includes(p);
  const c = e.state.pending.options.findIndex(o => has(o.actions, '"choice"')); if (c < 0) return false; e.choose(c);
  const g = e.state.pending?.options.findIndex(o => has(o.actions, `"inf_${t}":true`)); if (g == null || g < 0) return false; e.choose(g); return true;
}
function step(e, s, next) {
  if (typeof s === 'number') { if (!e.state.pending) return 'no-choice'; e.choose(s); return 'ok'; }
  if (e.state.pending) return 'pending';
  const [v, t] = s.split(':');
  if (!e.commands().some(c => c.verb === v && c.targets.some(x => x.id === t))) return v === 'think' && e.state.flags['inf_' + t] ? 'ok' : 'unavailable';   // already reasoned: skip
  e.act(v, t);
  if (v === 'think' && e.state.pending && typeof next !== 'number' && JSON.stringify(e.state.pending.options).includes(`"inf_${t}":true`)) solve(e, t);
  return 'ok';
}
function play(steps, e = fresh(), hook) {
  for (let i = 0; i < steps.length; i++) { if (e.state.ending) break; hook?.(e, steps[i], i); const r = step(e, steps[i], steps[i + 1]); if (r !== 'ok') return { e, stuck: `${steps[i]}: ${r} @${e.state.scene}` }; }
  return { e };
}

// ---------- (5) + (4) golden path: gate moments, credit available before gate, dates ----------
const PROMPT_GATE = {
  'Which key do you send the first sample with?': 'G1_CHANNEL', 'Who decides what gets published?': 'G1c_SELECTION',
  'When does the first story run?': 'G1d_PLAN', 'Where do you fly?': 'G4_DESTINATION', 'What goes in the reason field?': 'G3b_LEAVE',
  'What do you leave?': 'G3_LINDSAY', 'Do you still give everything to the Post?': 'G1b_POST', 'Where do you meet?': 'G4b_RENDEZVOUS', 'Where should the meeting be?': 'G4b_RENDEZVOUS',
  'The phones?': 'G5_ROOM', 'Enter the passphrase': 'G5b_PASSWORD', 'Which way out?': 'G7_LEAVE_MIRA', 'The memory cards?': 'G10_DOCUMENTS',
  'Which route out?': 'G11_EXIT_ROUTE', 'What do you hand over?@c3_07_airport': 'G11a_COUNTER', 'Your answer?': 'G11b_LOUNGE',
  'Fight in Hong Kong, or leave?@c3_03_fight': 'G8_HK_STRATEGY', 'How do you leave the transit zone?': 'G12b_ASYLUM',
  "The Attorney General's letter: no death penalty, no torture, a one-way passport home": 'G12c_HOLDER', 'Which machine?': 'G2_NETWORK'};
const STEP_GATE = { 'use:mb5': 'G3c_CARRY', 'call:front': 'G5c_ALARM', 'move:stay': 'G12a_HAVANA', 'ask:status': 'G9_HOSTS' };
const G = Object.fromEntries(GATES.map(g => [g.gate, g]));
const seenGate = {}; const possible = {};
const INF_IDS = Object.keys(INF).map(x => x.toLowerCase());
function scanPossible(e) {
  if (e.state.pending || e.state.ending) return;
  const avail = new Set(e.commands().filter(c => c.verb === 'think').flatMap(c => c.targets.map(t => t.id)));
  for (const i of INF_IDS) if (!possible[i] && avail.has(i)) { const c = clone(e); c.act('think', i); if (c.state.pending && solve(c, i)) possible[i] = local(e.state); }
}
function gateCheck(e, gid, where) {
  if (seenGate[gid]) return; seenGate[gid] = true;
  const g = G[gid]; if (!g) return F('S3', gid, 'gate id not in canon');
  const hist = g.options.find(o => o.historical);
  const missing = (hist.requires_inference || []).filter(r => !e.state.flags['inf_' + r.toLowerCase()] && !possible[r.toLowerCase()]);
  if (missing.length) F('S2', gid, `at the gate (${where}, ${local(e.state)}) ${missing.join(', ')} could not yet be deduced on any earlier step of the golden path — credit only after the choice (R2-18 check 4)`);
  const d = String(g.date); const l = local(e.state);
  if (Math.abs(Date.parse(l) - Date.parse(d)) > 3 * 86400e3) F('S3', gid, `decided in-game on ${l}, canon date ${d}`);
}
{
  const e = fresh(); let lastClock = e.state.clock; const evSeen = {};
  const hook = (e, s) => {
    if (STEP_GATE[s]) gateCheck(e, STEP_GATE[s], s);
  };
  const origChoose = e.choose.bind(e);
  e.choose = i => { const p = e.state.pending; const pr = p?.prompt?.en; const gid = PROMPT_GATE[`${pr}@${e.state.scene}`] || PROMPT_GATE[pr]; if (gid) gateCheck(e, gid, `"${pr}"`); return origChoose(i); };
  const r = play(GOLD, e, (e2, s, i) => {
    scanPossible(e2); hook(e2, s);
    if (e2.state.clock < lastClock) F('S2', 'clock', `clock runs backwards at step ${i} ${s}`); lastClock = e2.state.clock;
    for (const [k, v] of Object.entries(e2.state.flags)) if (v === true && k.startsWith('ev_') && !evSeen[k]) {
      evSeen[k] = local(e2.state); if (process.env.EVDUMP) console.log("GRANT", k, evSeen[k]); const id = 'EV_' + k.slice(3).toUpperCase(); const af = EV[id]?.available_from;
      if (!EV[id]) F('S3', id, 'evidence flag not in canon'); else if (af && evSeen[k] < String(af)) F(Date.parse(af) - Date.parse(evSeen[k]) > 2 * 86400e3 ? 'S2' : 'S3', id, `granted ${evSeen[k]} (local), canon available_from ${af}`);
    }
  });
  if (r.stuck) F('S1', 'golden', 'golden path stuck: ' + r.stuck);
  if (r.e.state.ending !== 'END_TRUE') F('S1', 'golden', 'golden path ending ' + r.e.state.ending);
  for (const g of GATES) if (!seenGate[g.gate]) F('S3', g.gate, 'gate moment not identified on golden path (no prompt/step mapping)');
}

// ---------- (1)+(3) deductions: claim and proofs vs canon; credit only when no miss ----------
const thinkTargets = [];
for (const [sid, s] of Object.entries(sc.scenes)) for (const c of s.commands || []) if (c.verb === 'think') for (const t of c.targets || []) if (/^i_/.test(t.id)) thinkTargets.push({ sid, t });
let longestRight = 0, qs = 0;
for (const { sid, t } of thinkTargets) {
  const id = t.id.toUpperCase(); const inf = INF[id];
  const ch = (t.actions || []).find(a => a.choice) || JSON.parse(JSON.stringify(t.actions)).flatMap(a => a.then || []).find(a => a.choice);
  if (!ch) continue;
  const right = ch.choice.find(o => JSON.stringify(o.actions).includes('"choice"'));
  if (right) { qs++; const L = o => (o.label.en || '').length; if (ch.choice.every(o => o === right || L(o) < L(right))) longestRight++; }
  const proofQ = right?.actions.find(a => a.choice);
  const accepted = (proofQ?.choice || []).filter(o => JSON.stringify(o.actions).includes(`"inf_${t.id}":true`)).map(o => 'EV_' + String(o.if).slice(3).toUpperCase());
  if (!inf) { if (!/^I_PAPERLESS$/.test(id)) F('S3', id, `deduction in ${sid} has no canon inference`); continue; }
  const allowed = new Set([...(inf.all_of || []), ...(inf.any_of || [])]);
  for (const a of accepted) if (!allowed.has(a)) F('S2', id, `${sid}: accepts ${a} as proof, not in canon all_of/any_of`);
  const all = inf.all_of || [];
  for (const a of accepted) if (all.length && !all.includes(a)) F(EV[a]?.grade === 'F' ? 'S2' : 'S3', id, `${sid}: credit on ${a} alone, but canon requires all_of ${all.join('+')}${EV[a]?.grade === 'F' ? ' (accepted proof is grade F game fiction)' : ''}`);
  const lbl = (t.label?.en || '').toLowerCase(); const ans = (right?.label?.en || '').toLowerCase();
  const words = ans.split(/\W+/).filter(w => w.length > 5); const hit = words.filter(w => lbl.includes(w));
  if (words.length >= 3 && hit.length / words.length > 0.5) F('S2', id, `think label "${t.label.en}" repeats the answer "${right.label.en}"`);
}
if (qs && longestRight / qs > 0.6) F('S3', 'THINK', `the correct conclusion is the longest option in ${longestRight}/${qs} deduction questions — answerable by length`);

// ---------- (2) Hawaii order: every order of the board tasks ----------
// think-first build (D-012): each board block starts with the reasoning that unlocks it, taken from the scenario's own H2 script
const pre = play([...PRO, ...H1, ...CL, 'look:cables', 'move:spot_lib', 'use:inbox', 'use:research', 'move:leave']).e;
const BLOCK = { SORT: ['think:i_let_journalists_judge', 'use:mb4', 0, 0, 0, 1, 1, 0], CARRY: ['look:briefing', 'think:i_carry_before_leave', 'use:mb5'],
  DEST: ['think:i_where_first', 'think:i_hk_buys_time', 'use:mb8', 3], LEAVE: ['look:medical', 'think:i_true_cover', 'use:mb7', 0], NOTE: ['look:card', 'think:i_ignorance_protects', 'use:mb9', 0],
  PLAN: ['think:i_publish_after_exit', 'move:spot_mall', 'use:send', 0, 0, 'move:leave', 'move:spot_res', 'use:inbox', 'use:send', 0, 'move:leave', 'move:spot_beach', 'use:inbox', 'move:leave'] };
const perms = a => a.length <= 1 ? [a] : a.flatMap((x, i) => perms([...a.slice(0, i), ...a.slice(i + 1)]).map(p => [x, ...p]));
const byRule = {}, recov = {}; let orders = 0;
// BFS from a stuck Hawaii state: can any sequence of non-fatal actions still reach the departure (or does a loss fire)?
function canFinish(e0, limit = 1500) {
  const key = e => JSON.stringify([e.state.scene, e.state.flags, e.state.pending && e.state.pending.options.length]);
  const seen = new Set([key(e0)]); const q = [e0]; let losses = new Set();
  while (q.length && seen.size < limit) {
    const e = q.shift();
    const moves = e.state.pending ? e.state.pending.options.map((_, i) => i) : e.commands().flatMap(c => c.targets.map(t => c.verb + ':' + t.id)).filter(s => !/^think:|^look:|^talk:/.test(s));
    for (const m of moves) {
      const c = clone(e); try { if (typeof m === 'number') c.choose(m); else { const [v, id] = m.split(':'); c.act(v, id); } } catch { continue; }
      if (c.commands().some(x => x.verb === 'move' && x.targets.some(t => t.id === 'depart'))) return 'RECOVERABLE';
      if (c.state.ending) { losses.add(c.state.ending); continue; }
      const k = key(c); if (!seen.has(k)) { seen.add(k); q.push(c); }
    }
  }
  return losses.size ? 'ONLY-LOSS:' + [...losses].join('/') : (seen.size >= limit ? 'UNKNOWN(limit)' : 'SOFTLOCK');
}
for (const order of perms(Object.keys(BLOCK))) {
  orders++;
  const e = clone(pre); let blocked = [];
  for (const b of order) { const r = play(BLOCK[b], e); if (r.stuck) blocked.push(b); if (e.state.ending) break; }
  const depart = e.commands().some(c => c.verb === 'move' && c.targets.some(t => t.id === 'depart'));
  const o = order.join('>'); const pos = x => order.indexOf(x);
  const rules = [];
  if (pos('LEAVE') < pos('CARRY')) rules.push('leave-before-carry');
  if (pos('PLAN') < pos('DEST') || pos('PLAN') < pos('CARRY')) rules.push('plan-before-dest/carry');
  if (pos('CARRY') < pos('SORT')) rules.push('carry-before-sort');
  if (pos('LEAVE') < pos('PLAN')) rules.push('leave-before-plan');
  if (pos('NOTE') < pos('LEAVE')) rules.push('note-before-leave');
  const key = rules.join(',') || 'valid';
  const res = e.state.ending || (depart ? 'DEPART' : 'NO-DEPART') ; (byRule[key] ||= {})[res] = ((byRule[key] ||= {})[res] || 0) + 1;
  if (process.env.RECOVER && !e.state.ending && res !== 'DEPART' && !recov[key]) { const r2 = canFinish(e) + ' (e.g. ' + o + ')'; (recov[key] ||= {})[r2] = ((recov[key] ||= {})[r2] || 0) + 1; }
  if (!rules.length && res !== 'DEPART') F('S1', 'HAWAII', `valid order ${o} cannot depart (blocked ${blocked})`);
  if (rules.includes('leave-before-carry') && res === 'DEPART') F('S1', 'HAWAII', `order ${o} skips carry-before-leave and still departs`);
}
if (process.env.RECOVER) console.log('RECOVER (experimental BFS, 1500 nodes; cannot redo the long comms chain, so ONLY-LOSS here is not proof of a dead end):'); for (const [k, v] of Object.entries(recov)) console.log('   ' + k.padEnd(60), JSON.stringify(v));
// soft-lock: leave before carry, one warning, then the player avoids the fatal retry
{
  const e = clone(pre); play([...BLOCK.SORT, ...BLOCK.LEAVE], e);
  const r0 = play(BLOCK.CARRY, e); console.log('G3c leave-then-carry block:', r0.stuck || 'ok', '| think i_carry_before_leave offered:', e.commands().some(c => c.verb === 'think' && c.targets.some(t => t.id === 'i_carry_before_leave')), '| inf set:', !!e.state.flags.inf_i_carry_before_leave);
  if (!e.state.flags.warn_audit && e.commands().some(c => c.verb === 'use' && c.targets.some(t => t.id === 'mb5'))) e.act('use', 'mb5');
  console.log('G3c after mb5 attempt: warn_audit', !!e.state.flags.warn_audit, 'ending', e.state.ending);
  play([...BLOCK.DEST, ...BLOCK.NOTE], e);
  let cmds = e.commands().flatMap(c => c.targets.map(t => c.verb + ':' + t.id));
  if (!e.state.ending && cmds.includes('use:withdraw')) { const rr = ['use:withdraw', 'use:mb5', 'use:mb7', 0, 'use:mb9', 0, ...BLOCK.PLAN].map(x => [x, (e.state.ending || step(e, x))]); console.log('G3c withdraw path:', JSON.stringify(rr.filter(r => r[1] !== 'ok' && r[1] !== '')), 'flags', ['mb4','mb5','mb7','mb8','mb9','plan_when'].filter(f => e.state.flags[f]).join(',')); cmds = e.commands().flatMap(c => c.targets.map(t => c.verb + ':' + t.id)); console.log('G3c recovery via withdraw ->', e.state.ending || (cmds.includes('move:depart') ? 'depart unlocked' : 'still stuck: ' + cmds.slice(0, 10).join(' '))); }
  if (!e.state.ending && !cmds.includes('move:depart')) F('S2', 'G3c_CARRY', `after "leave before carry" + one warning the game has no exit: mb5 can never complete, depart never unlocks, no ending fires (soft-lock until the player repeats the fatal step). Available: ${cmds.slice(0, 12).join(' ')}`);
}
// plan "leave it to the journalists" (canon H1d_JOURNALISTS_DECIDE = HEAT_UP)
{
  const e = clone(pre); play([...BLOCK.SORT, ...BLOCK.CARRY, ...BLOCK.DEST], e); const h0 = e.state.heat;
  play(['think:i_publish_after_exit', 'move:spot_mall', 'use:send'], e);
  const pick = re => { const i = e.state.pending?.options.findIndex(o => re.test(o.label.en)); if (i >= 0) e.choose(i); return i; };
  console.log('G1d prompt:', e.state.pending?.prompt?.en, '| options:', (e.state.pending?.options || []).map(o => o.label.en).join(' / '));
  const pj = pick(/journalist/i); if (e.state.pending) e.choose(0);
  console.log('G1d "leave it to the journalists" -> option', pj, 'plan_when', e.state.flags.plan_when, 'heat', h0, '->', e.state.heat, '| note:', e.state.notes.find(n => n.id === 'PS_PLAN')?.text.en);
  if (pj < 0) F('S2', 'G1d_PLAN', 'audit could not find the "journalists decide" option: check by hand');
  const note = e.state.notes.find(n => n.id === 'PS_PLAN');
  if (e.state.flags.plan_when === 'open' && e.state.heat <= h0) F('S2', 'G1d_PLAN', `"Leave it to the journalists" (canon HEAT_UP) costs nothing (heat ${h0}->${e.state.heat})`);
  if (e.state.flags.plan_when === 'open' && note && /after you leave/i.test(note.text.en)) F('S2', 'G1d_PLAN', `after choosing "Leave it to the journalists" the notebook records the correct plan: "${note.text.en}"`);
}
// key A unverified (canon H1_SEND_UNVERIFIED = LOSS_HAWAII_INTERCEPT)
{
  const H1u = H1.filter(s => s !== 'think:check_keys'); const k = H1u.lastIndexOf('use:send'); H1u[k + 1] = 0;
  const r = play([...PRO, ...H1u]); console.log('G1 unverified key A ->', r.e.state.ending || 'no ending', r.stuck || '');
  { const H1b = [...H1u]; H1b[k + 1] = 1; const rb = play([...PRO, ...H1b]); console.log('G1 unverified key B ->', rb.e.state.ending || 'no ending', rb.stuck || '');
    if (!rb.e.state.ending) F('S2', 'G1_CHANNEL', 'unverified key B send has no loss'); }
  if (!r.e.state.ending) F('S2', 'G1_CHANNEL', `sending unverified with "Key A" (a coin-flip guess) only adds trace ${r.e.state.flags.trace}; canon H1_SEND_UNVERIFIED is LOSS_HAWAII_INTERCEPT. Guessing is rewarded half the time`);
}
// board must not show order notes before the deduction
{
  const v = boardView(sc, pre.state) || []; for (const t of v) if (t.note) F('S2', 'BOARD', `${t.id} shows order note before its deduction`);
}

// ---------- (1b) every single deviation from the golden path's choices: does END_TRUE still happen? ----------
{
  const g0 = play(GOLD).e; const goldHeat = g0.state.heat, goldDisc = g0.state.flags.disclosure ?? g0.state.disclosure; const e = fresh(); const dev = [];
  for (let i = 0; i < GOLD.length && !e.state.ending; i++) {
    const s = GOLD[i];
    if (typeof s === 'number' && e.state.pending) {
      const opts = e.state.pending.options; const prompt = e.state.pending.prompt?.en || '';
      for (let j = 0; j < opts.length; j++) if (j !== s) {
        const c = clone(e); const h0 = c.state.heat, t0 = c.state.flags.trace || 0; c.choose(j);
        const kind = c.state.pending?.prompt?.en === prompt && c.state.pending.options.length === opts.length ? 'RE-ASKED' : 'PROCEEDS';
        const cost = `heat ${c.state.heat - h0 >= 0 ? '+' : ''}${c.state.heat - h0}, trace +${(c.state.flags.trace || 0) - t0}`;
        if (kind === 'RE-ASKED') { dev.push(`RE-ASKED  ${e.state.scene} "${prompt}" -> "${opts[j].label.en}" (${cost})`); continue; }
        const r = play(GOLD.slice(i + 1), c);
        if (r.e.state.ending === 'END_TRUE') dev.push(`PROCEEDS  ${e.state.scene} "${prompt}" -> "${opts[j].label.en}" (golden "${opts[s].label.en}") immediate ${cost}; final heat ${r.e.state.heat} vs golden ${goldHeat}, disclosure ${r.e.state.flags.disclosure ?? r.e.state.disclosure} vs ${goldDisc}`);
      }
    }
    if (step(e, s, GOLD[i + 1]) !== 'ok') break;
  }
  console.log('single deviations that still reach END_TRUE: ' + dev.length); for (const d of dev) console.log('   ' + d);
}
// ---------- (1) random walks: END_TRUE only with historical choices ----------
let seed = 20261216; const rnd = n => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed % n; };
const ends = {}; const badTrue = {};
const starts = [['HAW', pre]];
for (const [name, base] of starts) for (let k = 0; k < 3000; k++) {
  const e = clone(base);
  for (let s = 0; s < 400 && !e.state.ending; s++) {
    if (e.state.pending) { e.choose(rnd(e.state.pending.options.length)); continue; }
    const cmds = e.commands().flatMap(c => c.targets.map(t => [c.verb, t.id])); if (!cmds.length) break;
    const [v, t] = cmds[rnd(cmds.length)]; try { e.act(v, t); } catch (err) { F('S1', 'ENGINE', `${err.message} at ${e.state.scene} ${v}:${t}`); break; }
  }
  const end = e.state.ending || (e.state.scene.startsWith('h_') ? 'still-hawaii' : 'left:' + e.state.scene); ends[end] = (ends[end] || 0) + 1;
}
console.log('random walks from Hawaii board (3000 x 400 steps):', JSON.stringify(ends));
console.log('hawaii order matrix (rule set -> outcome counts, of', orders, 'orders):'); for (const [k, v] of Object.entries(byRule)) console.log('  ', k.padEnd(60), JSON.stringify(v));

const ord = { S0: 0, S1: 1, S2: 2, S3: 3 }; findings.sort((a, b) => ord[a.sev] - ord[b.sev]);
for (const f of findings) console.log(`${f.sev}\t${f.id}\t${f.msg}`);
console.log(`# ${['S0', 'S1', 'S2', 'S3'].map(s => s + '=' + findings.filter(f => f.sev === s).length).join(' ')}`);
process.exitCode = findings.some(f => f.sev !== 'S3') ? 1 : 0;
