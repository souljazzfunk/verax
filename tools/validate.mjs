#!/usr/bin/env node
// Scenario validator: bilingual completeness, references, and an
// exhaustive-ish state search for reachable endings and soft-locks.
// Usage: node tools/validate.mjs [scenario.json] [--max-states=20000]
import { readFileSync } from 'node:fs';
import { Engine, createState } from '../src/js/engine.js';

const TEXT_KEYS = new Set(['say', 'label', 'text', 'title', 'name', 'desc', 'location', 'sublocation', 'prompt', 'detail', 'cause', 'subtitle', 'kicker', 'defaultResponse']);

export function lint(sc) {
  const errors = [], warnings = [];
  const err = (p, m) => errors.push(`${p}: ${m}`);
  // 1. bilingual text
  (function walk(node, path) {
    if (Array.isArray(node)) return node.forEach((n, i) => walk(n, `${path}[${i}]`));
    if (!node || typeof node !== 'object') return;
    for (const [k, v] of Object.entries(node)) {
      if (TEXT_KEYS.has(k) && v && typeof v === 'object' && !Array.isArray(v)) {
        if (!('ja' in v) && !('en' in v)) { walk(v, `${path}.${k}`); continue; }
        for (const lang of ['ja', 'en']) if (typeof v[lang] !== 'string' || !v[lang].trim()) err(`${path}.${k}`, `missing ${lang}`);
      } else if (TEXT_KEYS.has(k) && typeof v === 'string' && k !== 'speaker') err(`${path}.${k}`, 'plain string, needs {ja,en}');
      else walk(v, `${path}.${k}`);
    }
  })(sc, '$');

  // 2. references
  const scenes = sc.scenes || {}, items = sc.items || {}, endings = sc.endings || {}, chars = sc.characters || {};
  if (!scenes[sc.meta?.start]) err('$.meta.start', `unknown scene ${sc.meta?.start}`);
  if (Number.isNaN(Date.parse(sc.meta?.startTime))) err('$.meta.startTime', 'not an ISO date');
  const capture = sc.meta?.heat?.captureEnding;
  if (capture && !endings[capture]) err('$.meta.heat.captureEnding', `unknown ending ${capture}`);
  for (const id of sc.meta?.startItems || []) if (!items[id]) err('$.meta.startItems', `unknown item ${id}`);
  for (const [id, e] of Object.entries(endings)) if (!['captured', 'escaped', 'failed', 'neutral'].includes(e.type)) err(`$.endings.${id}`, `bad type ${e.type}`);
  for (const [id, s] of Object.entries(scenes)) {
    if (!s.tz) warnings.push(`$.scenes.${id}: no tz, clock shows UTC`);
    else try { new Intl.DateTimeFormat('en', { timeZone: s.tz }); } catch { err(`$.scenes.${id}.tz`, `bad time zone ${s.tz}`); }
  }
  (function refs(node, path) {
    if (Array.isArray(node)) return node.forEach((n, i) => refs(n, `${path}[${i}]`));
    if (!node || typeof node !== 'object') return;
    if (typeof node.goto === 'string' && !scenes[node.goto]) err(path, `goto unknown scene ${node.goto}`);
    if (typeof node.time === 'number' && node.time > 2880) warnings.push(`${path}: time ${node.time} min = ${(node.time / 1440).toFixed(1)} days (time is in minutes)`);
    if (typeof node.ending === 'string' && !endings[node.ending]) err(path, `unknown ending ${node.ending}`);
    for (const k of ['give', 'take', 'has']) if (typeof node[k] === 'string' && !items[node[k]]) err(path, `${k} unknown item ${node[k]}`);
    if (typeof node.speaker === 'string' && !chars[node.speaker]) err(path, `unknown speaker ${node.speaker}`);
    if (typeof node.visited === 'string' && !scenes[node.visited]) err(path, `visited unknown scene ${node.visited}`);
    for (const [k, v] of Object.entries(node)) if (typeof v === 'object') refs(v, `${path}.${k}`);
  })({ scenes, triggers: sc.triggers || [] }, '$');
  return { errors, warnings };
}

// Breadth-first search over player inputs. States are keyed by their
// gameplay-relevant fields; log/timeline/causes are ignored.
export function explore(sc, maxStates = 20000, { coarse = false } = {}) {
  // The clock only matters when some condition reads it; otherwise it would make the space infinite.
  const timeMatters = /"time":\{"(gte|gt|lte|lt)"/.test(JSON.stringify(sc));
  const clockKey = (ms) => coarse ? Math.floor(ms / 86400000) : Math.floor(ms / 60000);
  // Coarse mode (for reachability on the full game): deduction bookkeeping (miss_/credit_/mis_), hindsight
  // markers (hs_) are ignored, the clock counts by day only, and heat is bucketed by 10. Endings that depend on
  // exact heat may then be found by a representative path only.
  const NOISE = /^(miss_|credit_|mis_|hs_)/;
  const flagsOf = (st) => coarse ? Object.fromEntries(Object.entries(st.flags).filter(([k]) => !NOISE.test(k))) : st.flags;
  const key = (st) => JSON.stringify([st.scene, flagsOf(st), st.items.slice().sort(), coarse ? Math.floor(st.heat / 10) : st.heat, st.used, st.firedTriggers,
    st.pending && [st.pending.prompt, st.pending.options.map(o => o.label?.en ?? '')], st.ending, timeMatters ? clockKey(st.clock) : 0]);
  const start = new Engine(sc, createState(sc));
  start.start();
  const seen = new Set([key(start.state)]);
  const queue = [{ state: start.state, path: [] }];
  const endings = {}; const softlocks = []; const dataWarnings = new Set(); const scenesSeen = new Set();
  let truncated = false;
  while (queue.length) {
    const { state, path } = queue.shift();
    scenesSeen.add(state.scene);
    if (state.ending) { endings[state.ending] ||= path; continue; }
    const moves = [];
    const probe = new Engine(sc, JSON.parse(JSON.stringify(state)));
    // Coarse mode follows only right answers in deduction questions (a wrong pick only costs time and credit).
    if (state.pending) state.pending.options.forEach((o, i) => { if (!(coarse && (o.actions || []).some(a => a.inc && Object.keys(a.inc).some(k => k.startsWith('miss_'))))) moves.push(['choose', i]); });
    else for (const c of probe.commands()) for (const t of c.targets) moves.push(['act', c.verb, t.id]);
    if (moves.length === 0) { softlocks.push(path); continue; }
    for (const m of moves) {
      const eng = new Engine(sc, JSON.parse(JSON.stringify(state)));
      if (m[0] === 'choose') eng.choose(m[1]); else eng.act(m[1], m[2]);
      for (const w of eng.warnings) dataWarnings.add(w.replace(/ at \S+,/, ','));
      const k = key(eng.state);
      if (seen.has(k)) continue;
      if (seen.size >= maxStates) { truncated = true; break; }
      seen.add(k);
      queue.push({ state: eng.state, path: [...path, m.slice(1).join(':')] });
    }
  }
  const unreachedEndings = Object.keys(sc.endings).filter(e => !endings[e]);
  const unreachedScenes = Object.keys(sc.scenes).filter(s => !scenesSeen.has(s));
  return { states: seen.size, truncated, endings, unreachedEndings, unreachedScenes, softlocks, dataWarnings: [...dataWarnings] };
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const file = process.argv.find(a => a.endsWith('.json')) || new URL('../src/data/scenario.json', import.meta.url).pathname;
  const max = +(process.argv.find(a => a.startsWith('--max-states='))?.split('=')[1] || 20000);
  const sc = JSON.parse(readFileSync(file, 'utf8'));
  const { errors, warnings } = lint(sc);
  warnings.forEach(w => console.log('warn ', w));
  errors.forEach(e => console.log('ERROR', e));
  if (errors.length) { console.log(`\n${errors.length} error(s). Search skipped.`); process.exit(1); }
  const r = explore(sc, max, { coarse: process.argv.includes('--coarse') });
  console.log(`\nStates explored: ${r.states}${r.truncated ? ' (truncated)' : ''}`);
  for (const [id, path] of Object.entries(r.endings)) console.log(`ending ${id.padEnd(16)} shortest: ${path.join(' > ')}`);
  if (r.unreachedEndings.length) console.log('UNREACHED endings:', r.unreachedEndings.join(', '));
  if (r.unreachedScenes.length) console.log('UNREACHED scenes:', r.unreachedScenes.join(', '));
  r.dataWarnings.slice(0, 20).forEach(w => console.log('warn ', w));
  if (r.softlocks.length) console.log(`SOFT-LOCKS: ${r.softlocks.length}, e.g. ${r.softlocks[0].join(' > ')}`);
  const bad = r.softlocks.length || (!r.truncated && (r.unreachedEndings.length || r.unreachedScenes.length));
  console.log(bad ? '\nFAIL' : '\nOK');
  process.exit(bad ? 1 : 0);
}
