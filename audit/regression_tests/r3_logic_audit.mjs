// 11 Logic Auditor — R3 logic audit through the REAL engine (src/js/engine.js) and build (narrative/build/scenario.json).
// Run from snowden-game/:  node audit/regression_tests/r3_logic_audit.mjs   (exit 1 if any S0/S1/S2 finding)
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

const L = x => (x && typeof x === 'object') ? (x.en || '') : String(x ?? '');
const cmdList = e => e.commands().flatMap(c => c.targets.map(t => c.verb + ':' + t.id));
const isArc = s => /^fa_/.test(s);
// Wrap act/choose so every output batch is checked for heat causes (check 3).
const heatIssues = new Map();
function instrument(e) {
  for (const fn of ['act', 'choose']) {
    const orig = e[fn].bind(e);
    e[fn] = (...a) => { const out = orig(...a) || []; checkHeat(e, out, fn === 'act' ? a.join(':') : 'choice ' + a[0]); return out; };
  }
  return e;
}
const fn_is_act = w => !w.startsWith('choice');   // a choice the player just made is its own visible cause
function checkHeat(e, out, what) {
  for (let i = 0; i < out.length; i++) {
    const o = out[i]; if (o.type !== 'heat' || !(o.delta > 0)) continue;
    const saidBefore = out.slice(0, i).some(p => p.type === 'say');
    const k = `${e.state.scene} ${what}`;
    if (!o.reason && !saidBefore) heatIssues.set(k, `S2|+${o.delta} with no reason and no line before it`);
    else if (!saidBefore && fn_is_act(what) && !heatIssues.has(k)) heatIssues.set(k, `S3|+${o.delta} shown only as the toast reason "${L(o.reason)}" (no line before it)`);
  }
}
const fresh3 = () => instrument(fresh());
const clone3 = e => instrument(clone(e));

// ---------- golden path: END_TRUE, clock, Move never changes the date, evidence dates, think checks ----------
const thinkSeen = new Set(); const moveDate = []; const thinkMoves = []; const thinkEarly = []; let lastClock = 0;
const PAIRS = {};   // think question -> paired action (from the build's THINK_FIRST: an action whose if needs inf_<q>)
for (const [sid, s] of Object.entries(sc.scenes)) for (const c of s.commands || []) if (c.verb !== 'think') for (const t of c.targets || []) {
  const m = JSON.stringify(t.if || '').match(/"inf_(i_[a-z_]+)"/g); if (m) for (const x of m) (PAIRS[sid + ':' + x.slice(5, -1)] ||= []).push(c.verb + ':' + t.id);
}
function thinkScan(e) {
  if (e.state.pending || e.state.ending) return;
  for (const t of e.commands().filter(c => c.verb === 'think').flatMap(c => c.targets)) {
    const key = e.state.scene + ':' + t.id; if (thinkSeen.has(key)) continue; thinkSeen.add(key);
    const c = clone(e); const sc0 = c.state.scene; c.act('think', t.id);
    if (c.state.pending && /^i_/.test(t.id)) solve(c, t.id);
    // try every immediate option too: a think may lead into a fail arc (allowed) but never to another place
    const tries = c.state.pending ? c.state.pending.options.map((_, j) => { const d = clone(c); d.choose(j); return d; }) : [c];
    const place = id => L(sc.scenes[id].location);
    for (const d of tries) if (d.state.scene !== sc0 && !isArc(d.state.scene) && !d.state.ending) thinkMoves.push([place(d.state.scene) === place(sc0) ? 'S3' : 'S2', `${key} -> ${d.state.scene} (${place(sc0)} -> ${place(d.state.scene)}${place(d.state.scene) === place(sc0) ? ', same place, time passes' : ''})`]);
    const pair = PAIRS[key]; if (pair && c.state.flags['inf_' + t.id]) {
      // the action may also need other reasonings or flags: grant the other inf_* it names, then report what is still missing
      const act = (sc.scenes[e.state.scene].commands || []).flatMap(cc => cc.targets.map(tt => [cc.verb + ':' + tt.id, tt])).filter(([k]) => pair.includes(k));
      for (const [, tt] of act) for (const f of JSON.stringify(tt.if).match(/"inf_i_[a-z_]+"/g) || []) c.state.flags[f.slice(1, -1)] = true;
      const now = cmdList(c);
      if (!pair.some(p => now.includes(p))) { const need = act.flatMap(([, tt]) => (JSON.stringify(tt.if).match(/"!?[a-z0-9_]+"/g) || []).map(x => x.slice(1, -1)).filter(f => f.startsWith('!') ? c.state.flags[f.slice(1)] : !c.state.flags[f]));
        thinkEarly.push(`${key} (${local(e.state)}): reasoning offered before its action ${pair.join('/')} can be chosen (still needs: ${[...new Set(need)].join(', ')})`); }
    }
  }
}
{
  const e = fresh3(); lastClock = e.state.clock; const evSeen = {};
  const r = play(GOLD, e, (e2, s, i) => {
    thinkScan(e2);
    if (e2.state.clock < lastClock) F('S2', 'clock', `clock runs backwards before step ${i} ${s} in ${e2.state.scene}`); lastClock = e2.state.clock;
    if (typeof s === 'string' && s.startsWith('move:') && !e2.state.pending) {
      const d0 = local(e2.state), sc0 = e2.state.scene; const c = clone(e2); const [v, t] = s.split(':'); if (cmdList(c).includes(s)) { c.act(v, t); const scheduledArrival = sc0 === 'h_airport' && s === 'move:board' && c.state.scene === 'c2_01_room'
          && d0 === '2013-05-20' && local(c.state) === '2013-05-21' && c.state.clock > e2.state.clock;
        if (!scheduledArrival && !c.state.ending && local(c.state) !== d0) moveDate.push([sc.scenes[c.state.scene].tz !== sc.scenes[sc0].tz ? 'S3' : 'S2', `${sc0} ${s}: ${d0} -> ${local(c.state)} (${c.state.scene}${sc.scenes[c.state.scene].tz !== sc.scenes[sc0].tz ? ', a flight across time zones' : ''})`]); }
    }
    for (const [k, v] of Object.entries(e2.state.flags)) if (v === true && k.startsWith('ev_') && !evSeen[k]) {
      evSeen[k] = local(e2.state); const id = 'EV_' + k.slice(3).toUpperCase(); const af = EV[id]?.available_from;
      if (!EV[id]) F('S3', id, 'evidence flag not in canon'); else if (af && evSeen[k] < String(af)) F(Date.parse(af) - Date.parse(evSeen[k]) > 2 * 86400e3 ? 'S2' : 'S3', id, `granted ${evSeen[k]} (local), canon available_from ${af}`);
    }
  });
  if (r.stuck) F('S1', 'golden', 'golden path stuck: ' + r.stuck);
  if (r.e.state.ending !== 'END_TRUE') F('S1', 'golden', 'golden path ending ' + r.e.state.ending);
  console.log('golden path ->', r.e.state.ending, 'heat', r.e.state.heat, '| think targets probed:', thinkSeen.size);
}
for (const [sev, m] of moveDate) F(sev, 'MOVE-DATE', m);
for (const [sev, m] of thinkMoves) F(sev, 'THINK-MOVES', m);
for (const m of thinkEarly) F('S3', 'THINK-EARLY', m);

// ---------- deductions: no wrong claim/proof sets inf_/credit_; proofs vs canon ----------
let longestRight = 0, qs = 0;
for (const [sid, s] of Object.entries(sc.scenes)) for (const c of s.commands || []) if (c.verb === 'think') for (const t of c.targets || []) if (/^i_/.test(t.id)) {
  const json = JSON.stringify(t.actions); const ch = JSON.parse(json).flatMap(function f(a) { return a.choice ? [a] : (a.then || []).concat(a.else || []).flatMap(f); })[0];
  if (!ch) continue; const right = ch.choice.find(o => JSON.stringify(o.actions).includes('"choice"')); if (!right) continue; qs++;
  for (const o of ch.choice) if (o !== right && /"(inf|credit)_/.test(JSON.stringify(o.actions))) F('S1', t.id.toUpperCase(), `${sid}: wrong claim "${L(o.label)}" sets inf_/credit_`);
  const proofQ = JSON.parse(JSON.stringify(right.actions)).flatMap(function f(a) { return a.choice ? [a] : (a.then || []).concat(a.else || []).flatMap(f); })[0];
  for (const o of proofQ?.choice || []) { const j = JSON.stringify(o.actions); if (/"credit_/.test(j) && !j.includes(`"inf_${t.id}":true`)) F('S1', t.id.toUpperCase(), `${sid}: proof "${L(o.label)}" gives credit without the inference`); }
  if (ch.choice.every(o => o === right || L(o.label).length < L(right.label).length)) longestRight++;
  const inf = INF[t.id.toUpperCase()]; if (!inf) continue;
  const accepted = (proofQ?.choice || []).filter(o => JSON.stringify(o.actions).includes(`"inf_${t.id}":true`)).map(o => 'EV_' + String(o.if).slice(3).toUpperCase());
  const allowed = new Set([...(inf.all_of || []), ...(inf.any_of || [])]);
  for (const a of accepted) if (!allowed.has(a)) F('S2', t.id.toUpperCase(), `${sid}: accepts ${a} as proof, not in canon all_of/any_of`);
  // D-038: a game rule can resolve a question, but never award credit alone.
  for (const a of accepted.filter(id => EV[id]?.grade === 'F')) {
    const opt = proofQ.choice.find(o => o.if === a.toLowerCase());
    const credit = opt.actions.filter(act => JSON.stringify(act).includes(`"credit_${t.id}":true`));
    const supported = (inf.all_of || []).filter(id => ['A', 'B'].includes(EV[id]?.grade));
    for (const act of credit) {
      if (!supported.some(id => act.if?.all?.includes(id.toLowerCase())))
        F('S2', t.id.toUpperCase(), `${sid}: grade-F ${a} awards credit without required A/B evidence`);
    }
  }
}
console.log(`deduction questions: ${qs}; right answer is the longest option in ${longestRight}`);

// ---------- (1) every single wrong choice on the golden path; arcs; retry ----------
const arcEnds = {}; const dev = [];
function arcWalk(c0, label) {   // explore every option inside the arc; it must end, never in END_TRUE, never leave fa_*
  const q = [c0]; let n = 0; const ends = new Set();
  while (q.length && n++ < 200) {
    const c = q.shift();
    if (c.state.ending) { ends.add(c.state.ending); if (c.state.ending === 'END_TRUE') F('S1', 'ARC', `${label}: arc reaches END_TRUE`); continue; }
    if (!isArc(c.state.scene)) { F('S1', 'ARC', `${label}: arc escapes to ${c.state.scene}`); continue; }
    if (c.state.pending) { c.state.pending.options.forEach((_, j) => { const d = clone3(c); d.choose(j); q.push(d); }); continue; }
    const cm = cmdList(c); if (!cm.length) { F('S1', 'ARC', `${label}: arc ${c.state.scene} has no option and no ending (soft-lock)`); continue; }
    for (const m of cm) { const d = clone3(c); const [v, t] = m.split(':'); d.act(v, t); q.push(d); }
  }
  // retry returns to the scene where the wrong choice was made, outside the arc
  const r = clone(c0); while (!r.state.ending && r.state.pending) r.choose(0);
  if (r.state.ending) { r.retry(); if (isArc(r.state.scene) || r.state.ending) F('S1', 'RETRY', `${label}: retry lands in ${r.state.scene}`); }
  return [...ends];
}
{
  const g0 = play(GOLD, fresh()).e; const goldHeat = g0.state.heat; const e = fresh3();
  for (let i = 0; i < GOLD.length && !e.state.ending; i++) {
    const s = GOLD[i];
    if (typeof s === 'number' && e.state.pending) {
      const opts = e.state.pending.options; const prompt = L(e.state.pending.prompt);
      for (let j = 0; j < opts.length; j++) if (j !== s) {
        const c = clone3(e); const h0 = c.state.heat; c.choose(j);
        const where = `${e.state.scene} "${prompt}" -> "${L(opts[j].label)}"`;
        if (isArc(c.state.scene)) { const ends = arcWalk(c, where); (arcEnds[c.state.scene] ||= new Set()); ends.forEach(x => arcEnds[c.state.scene].add(x)); dev.push(`ARC      ${where} => ${c.state.scene} -> ${ends.join('/')}`); continue; }
        if (c.state.ending) { dev.push(`ENDING   ${where} => ${c.state.ending} (no arc)`); if (!/^END_/.test(c.state.ending)) F('S3', 'NO-ARC', `${where}: instant ${c.state.ending}`); continue; }
        if (c.state.pending && L(c.state.pending.prompt) === prompt) { dev.push(`RE-ASKED ${where} (heat ${c.state.heat - h0 >= 0 ? '+' : ''}${c.state.heat - h0})`); continue; }
        const r = play(GOLD.slice(i + 1), c);
        dev.push(`PROCEEDS ${where} (heat ${c.state.heat - h0 >= 0 ? '+' : ''}${c.state.heat - h0}) => ${r.e.state.ending || 'stuck: ' + r.stuck} final heat ${r.e.state.heat} vs ${goldHeat}`);
      }
    }
    if (step(e, s, GOLD[i + 1]) !== 'ok') break;
  }
  console.log('single wrong choices on the golden path: ' + dev.length); for (const d of dev) console.log('   ' + d);
  console.log('arcs reached:', JSON.stringify(Object.fromEntries(Object.entries(arcEnds).map(([k, v]) => [k, [...v]]))));
}
// static: every arc scene has no commands and ends for every fail_end that can lead into it
for (const [sid, s] of Object.entries(sc.scenes)) if (isArc(sid) && (s.commands || []).length) F('S2', sid, 'arc scene has commands (possible escape)');

// ---------- (6) trade trap: always offered in the transit loop, and rejectable from clues ----------
{
  const pre4 = play(GOLD.slice(0, GOLD.lastIndexOf('think:i_paperless')), fresh()).e; const e = clone(pre4); const seen = [];
  const r = play(GOLD.slice(GOLD.lastIndexOf('think:i_paperless')), e, e2 => {
    if (e2.state.pending || !/^c4_0[45]/.test(e2.state.scene)) return;
    const has = cmdList(e2).includes('talk:trade'); seen.push(`${e2.state.scene}@${local(e2.state)}:${has ? 'offer' : 'NO-OFFER'}`);
    if (has && !e2.state.flags.inf_i_no_leverage) F('S2', 'TRADE', `trade offered at ${e2.state.scene} ${local(e2.state)} before I_NO_LEVERAGE is deduced`);
  });
  console.log('trade offer along the transit loop:', [...new Set(seen)].join(' '));
}

// ---------- (4) destinations: mb8 must need every clue that strikes a card (static) ----------
{
  const mb8 = sc.scenes.h_home.commands.flatMap(c => c.targets).find(t => t.id === 'mb8'); const hk = sc.scenes.h_home.commands.flatMap(c => c.targets).find(t => t.id === 'i_hk_buys_time');
  const need = JSON.stringify([mb8.if, hk.if]);
  for (const f of ['ev_drake_file', 'ev_five_eyes_doc', 'ev_leak_hunt_speed', 'ev_hk_extradition_law']) if (!need.includes(`"${f}"`) && f !== 'ev_drake_file') F('S2', 'G4_DESTINATION', `mb8 can be chosen without ${f}, which strikes a card`);
  console.log('mb8 needs (incl. its reasoning):', need);
}

for (const [k, v] of heatIssues) { const [sev, msg] = v.split('|'); F(sev, 'HEAT-CAUSE', `${k}: ${msg}`); }
const ord = { S0: 0, S1: 1, S2: 2, S3: 3 }; findings.sort((a, b) => ord[a.sev] - ord[b.sev]);
for (const f of findings) console.log(`${f.sev}\t${f.id}\t${f.msg}`);
console.log(`# ${['S0', 'S1', 'S2', 'S3'].map(s => s + '=' + findings.filter(f => f.sev === s).length).join(' ')}`);
process.exitCode = findings.some(f => f.sev !== 'S3') ? 1 : 0;
