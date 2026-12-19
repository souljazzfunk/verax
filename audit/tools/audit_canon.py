#!/usr/bin/env python3
"""Logic Auditor (11) — independent checks on canon/. Read-only: never writes into canon/.
Run: python3 -I snowden-game/audit/tools/audit_canon.py
Adds what canon/tools/validate_canon.py cannot see, because that tool compares CHAPTERS only:
  A. Date-level fairness: every wrong option needs a rejecting clue the player can hold BEFORE the gate's
     in-world date; every required inference must be reachable by that date.
  B. Circular clues: a clue that only exists as the result of choosing the option it rejects.
  C. Time-zone arithmetic of every timeline event that carries time + jst/utc.
Dates are read from canon fields (since v0.3.0). Circular pairs remain the auditor's semantic list."""
import sys, pathlib, re, datetime as dt, yaml
root = pathlib.Path(__file__).resolve().parents[2] / 'canon'
L = lambda p: yaml.safe_load(open(root / p))
E = {e['id']: e for e in L('evidence/evidence_catalog.yaml')['evidence']}
I = {i['id']: i for i in L('deductions/inferences.yaml')['inferences']}
G = L('deductions/hypothesis_matrix.yaml')['gates']
TL = {t['id']: t for t in L('timeline/master_timeline.yaml')['events']}
D = lambda s: dt.date.fromisoformat(s)

# v0.3.0+: dates come from canon (gate.date, option.date, evidence.available_from, gate.flashback).
GATE_DATE = {g['gate']: str(g['date']) for g in G}
OPTION_DATE = {o['id']: str(o['date']) for g in G for o in g['options'] if o.get('date')}
FLASHBACK = {g['gate'] for g in G if g.get('flashback')}
EV_DATE = {k: str(e['available_from']) for k, e in E.items() if e.get('available_from')}
EV_DATE_SRC = {}
# Clue that exists only BECAUSE of the option it is meant to reject (or shows the answer of the right option).
CIRCULAR = {('H1_POST_ONLY', 'EV_POST_72H_REFUSAL'): 'the refusal is learnt only by going to the Post',
 ('H12_HAVANA_FORCE', 'EV_HAVANA_SEAT'): 'empty seat 17A is footage of the flight leaving',
 
 ('H12_HOLDER', 'EV_HOLDER_LETTER'): 'the option IS the letter'}

out = []  # (sev, id, msg)
CIRCULAR = {k: v for k, v in CIRCULAR.items() if any(o['id'] == k[0] and k[1] in o.get('rejected_by', []) for g in G for o in g['options'])}
fa = E.get('EV_FIRE_ALARM', {}).get('player_sees', '')
if re.search(r'desk|test', str(fa), re.I):
    for g in G:
        for o in g['options']:
            if 'EV_FIRE_ALARM' in o.get('rejected_by', []) and not o.get('historical'):
                CIRCULAR[(o['id'], 'EV_FIRE_ALARM')] = "player_sees reveals the desk's answer (result of the historical option)"
def f(sev, i, m): out.append((sev, i, m))
miss = [e for e in E if e not in EV_DATE]
for e in miss: f('S3', e, 'no auditor date; add to EV_DATE')
ev_ok = lambda e, d: e in EV_DATE and D(EV_DATE[e]) <= d
def inf_ok(iid, d):
    i = I[iid]; return all(ev_ok(e, d) for e in i.get('all_of', [])) and (not i.get('any_of') or any(ev_ok(e, d) for e in i['any_of']))
for g in G:
    gd = D(GATE_DATE[g['gate']])
    for o in g['options']:
        d = D(OPTION_DATE.get(o['id'], GATE_DATE[g['gate']]))
        if o.get('historical'):
            for r in o.get('requires_inference', []):
                if not inf_ok(r, gd):
                    lack = [e for e in I[r].get('all_of', []) if not ev_ok(e, gd)]
                    sev = 'S2' if g['gate'] in FLASHBACK else 'S1'
                    f(sev, o['id'], f"inference {r} not reachable by story date {gd} (missing {lack or 'all any_of'})" + (" — flashback: player has it from the prologue, but the real Snowden did not; frame as hindsight or drop from requires_inference" if sev == 'S2' else ''))
            continue
        rb = o.get('rejected_by', [])
        fair = [e for e in rb if ev_ok(e, d) and (o['id'], e) not in CIRCULAR]
        for e in rb:
            if (o['id'], e) in CIRCULAR: f('S2', o['id'], f"circular clue {e}: {CIRCULAR[(o['id'], e)]}")
            elif not ev_ok(e, d): f('S3', o['id'], f"{e} ({EV_DATE.get(e)}) arrives after option date {d}: payoff only" + (f" [{EV_DATE_SRC[e]}]" if e in EV_DATE_SRC else ''))
        if not fair:
            sev = 'S1' if str(o.get('outcome', '')).startswith('LOSS') else 'S2'
            f(sev, o['id'], f"UNFAIR: no non-circular rejecting clue held by {d} (outcome {o.get('outcome')})")
        if o['id'] in OPTION_DATE and D(OPTION_DATE[o['id']]) > gd:
            f('S2', o['id'], f"option only exists from {d}, after the historical decision {gd}; split {g['gate']} into dated sub-gates")
# Inferences whose any_of contains an anachronistic clue for every gate that uses them
for iid, i in I.items():
    for e in i.get('all_of', []) + i.get('any_of', []):
        if e == 'EV_JAMES_ERROR' and E[e]['chapter'] != 'C4':
            f('S2', iid, f"{e} cannot be known before departure (public 06-23..25)")
# Time-zone arithmetic
OFF = {'HKT': 8, 'MSK': 4, 'HST': -10, 'EDT': -4, 'BST': 1, 'JST': 9}
for t in TL.values():
    tm, tz = t.get('time'), t.get('tz')
    if not tm or tz not in OFF: continue
    m = re.search(r'(\d{1,2}):(\d{2})', str(tm)); 
    if not m: continue
    h = int(m.group(1)); 
    if t.get('jst'):
        mj = re.search(r'(\d{1,2}):(\d{2})', str(t['jst']))
        if mj and (h + 9 - OFF[tz]) % 24 != int(mj.group(1)): f('S2', t['id'], f"JST mismatch: {tm} {tz} vs {t['jst']}")
    if t.get('utc'):
        mu = re.search(r'(\d{1,2}):(\d{2})', str(t['utc']))
        if mu and (h - OFF[tz]) % 24 != int(mu.group(1)): f('S2', t['id'], f"UTC mismatch: {tm} {tz} vs {t['utc']}")
order = {'S0': 0, 'S1': 1, 'S2': 2, 'S3': 3}
out.sort(key=lambda x: (order[x[0]], x[1]))
for s, i, m in out: print(f"{s}\t{i}\t{m}")
print(f"# total={len(out)} " + ' '.join(f"{k}={sum(1 for x in out if x[0]==k)}" for k in order))
sys.exit(1 if any(x[0] in ('S0', 'S1') for x in out) else 0)
