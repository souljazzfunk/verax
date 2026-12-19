#!/usr/bin/env python3
"""Mechanical checks for canon/ (owner: 02 Mystery Architect).
Run:  python3 -I canon/tools/validate_canon.py           (check only)
      python3 -I canon/tools/validate_canon.py --write   (check, then regenerate deductions/deduction_graph.json)
Checks (date-level since v0.3.0, after Logic Auditor LA-019):
  - ids resolve; every core truth is taught; outcomes are defined
  - exactly one historical option per gate
  - every inference required by a safe option is reachable by the option's in-world date
    (evidence.available_from <= gate.date, or option.date when an option opens later)
  - every wrong option has at least one rejecting clue the player holds before that date (no unfair traps)
  - flashback gates (played after the prologue) may also use chapter-P clues
  - no clue marked payoff_of an option may reject or enable that option (no circular clues)
  - timeline events with time + jst agree with the tz offset"""
import json, sys, pathlib, datetime as dt, yaml, re
root = pathlib.Path(__file__).resolve().parents[1]
L = lambda p: yaml.safe_load(open(root / p))
truth = L('truth/case_truth.yaml'); ev = L('evidence/evidence_catalog.yaml'); tl = L('timeline/master_timeline.yaml')
inf = L('deductions/inferences.yaml')['inferences']; hyp = L('deductions/hypothesis_matrix.yaml')
D = lambda x: x if isinstance(x, dt.date) else dt.date.fromisoformat(str(x)[:10])
order = {'FB': 0, 'P': 1, 'C1': 2, 'C2': 3, 'C3': 4, 'C4': 5}
E = {e['id']: e for e in ev['evidence']}; I = {i['id']: i for i in inf}
errors, warns = [], []
losses = {l['id'] for l in truth['loss_conditions']} | set(hyp['outcome_types'])
truths = {t['id'] for t in truth['core_truths']}
for t in truth['core_truths']:
    for e in t['taught_by']:
        if e not in E: errors.append(f"{t['id']}: unknown evidence {e}")
for e in E.values():
    if e['chapter'] not in order: errors.append(f"{e['id']}: bad chapter {e['chapter']}")
    if 'available_from' not in e: errors.append(f"{e['id']}: no available_from")
    for t in e.get('supports', []):
        if t not in truths: errors.append(f"{e['id']}: unknown truth {t}")
for t in truths - {t for e in E.values() for t in e.get('supports', [])}: warns.append(f"truth {t} has no evidence 'supports' link")
def avail(eid, day, gate):
    if eid not in E: return False
    e = E[eid]
    if gate.get('flashback') and e['chapter'] == 'P': return True
    return D(e['available_from']) <= day and order[e['chapter']] <= order[gate['chapter']]
def inf_ok(iid, day, gate):
    i = I[iid]
    return all(avail(e, day, gate) for e in i.get('all_of', [])) and \
        ((not i.get('any_of')) or any(avail(e, day, gate) for e in i['any_of']))
for i in inf:
    for e in i.get('all_of', []) + i.get('any_of', []):
        if e not in E: errors.append(f"{i['id']}: unknown evidence {e}")
nodes, edges, used_inf = [], [], set()
for e in E.values(): nodes.append({'id': e['id'], 'type': 'evidence', 'chapter': e['chapter'], 'available_from': str(e['available_from']), 'label': e['title']})
for i in inf:
    nodes.append({'id': i['id'], 'type': 'inference', 'label': i['text']})
    for e in i.get('all_of', []): edges.append({'from': e, 'to': i['id'], 'rel': 'required'})
    for e in i.get('any_of', []): edges.append({'from': e, 'to': i['id'], 'rel': 'alternative'})
payoff = {e['payoff_of']: eid for eid, e in E.items() if e.get('payoff_of')}
for g in hyp['gates']:
    if 'date' not in g: errors.append(f"{g['gate']}: no date"); continue
    hist = [o for o in g['options'] if o.get('historical')]
    nodes.append({'id': g['gate'], 'type': 'gate', 'chapter': g['chapter'], 'date': str(g['date']), 'label': g['question']})
    if len(hist) != 1: errors.append(f"{g['gate']}: {len(hist)} historical options")
    for o in g['options']:
        day = D(o.get('date', g['date']))
        nodes.append({'id': o['id'], 'type': 'option', 'historical': bool(o.get('historical')), 'outcome': o.get('outcome', 'PASS'), 'label': o['text']})
        edges.append({'from': g['gate'], 'to': o['id'], 'rel': 'option'})
        for pay_opt, pe in payoff.items():
            if pe in o.get('rejected_by', []) and pay_opt in [x['id'] for x in g['options']]:
                errors.append(f"{o['id']}: rejected by {pe}, which is the payoff of {pay_opt} (circular)")
        if o.get('historical') or o.get('alt_safe'):
            if o.get('historical') and not o.get('requires_inference'): warns.append(f"{o['id']}: historical option needs no inference")
            for r in o.get('requires_inference', []):
                used_inf.add(r)
                if r not in I: errors.append(f"{o['id']}: unknown inference {r}"); continue
                if not inf_ok(r, day, g): errors.append(f"{o['id']}: inference {r} not reachable by {day}")
                edges.append({'from': r, 'to': o['id'], 'rel': 'enables'})
        else:
            if o.get('outcome') not in losses: errors.append(f"{o['id']}: unknown outcome {o.get('outcome')}")
            rb = o.get('rejected_by', [])
            if not rb: errors.append(f"{o['id']}: wrong option with no rejecting evidence")
            for e in rb:
                if e not in E: errors.append(f"{o['id']}: unknown evidence {e}")
                else: edges.append({'from': e, 'to': o['id'], 'rel': 'rejects'})
            if rb and not any(avail(e, day, g) for e in rb): errors.append(f"{o['id']}: no rejecting clue held by {day} (unfair trap)")
            late = [e for e in rb if e in E and not avail(e, day, g)]
            if late: warns.append(f"{o['id']}: {late} arrive after {day} (payoff only)")
for i in set(I) - used_inf: warns.append(f"inference {i} unused by any gate")
for e in set(E) - {x['from'] for x in edges}: warns.append(f"evidence {e} feeds nothing (flavour / payoff / foreshadow)")
OFF = {'HST': -10, 'HKT': 8, 'MSK': 4, 'EDT': -4, 'BST': 1, 'CEST': 2, 'EEST': 3, 'JST': 9}
for t in tl['events']:
    if 'time' in t and 'jst' in t and str(t.get('tz', '')).split()[0] in OFF:
        m1 = re.match(r'~?(\d\d):(\d\d)', str(t['time'])); m2 = re.match(r'~?(\d\d):(\d\d)', str(t['jst']))
        if m1 and m2:
            diff = (int(m2[1]) - int(m1[1])) % 24; want = (9 - OFF[str(t['tz']).split()[0]]) % 24
            if diff != want: errors.append(f"{t['id']}: time {t['time']} {t['tz']} vs jst {t['jst']} (offset {diff}h, want {want}h)")
if '--write' in sys.argv and not errors:
    json.dump({'id': 'CANON-DEDUCTION-GRAPH', 'version': hyp.get('version', '0.3.0'), 'generated_by': 'tools/validate_canon.py --write',
               'nodes': nodes, 'edges': edges}, open(root / 'deductions/deduction_graph.json', 'w'), ensure_ascii=False, indent=1)
    print('wrote deductions/deduction_graph.json')
print(f"evidence={len(E)} inferences={len(I)} gates={len(hyp['gates'])} nodes={len(nodes)} edges={len(edges)}")
for w in warns: print('WARN ', w)
for e in errors: print('ERROR', e)
sys.exit(1 if errors else 0)
