"""Multiple-choice deductions for 考える (GD-DEDUCE-001).
Owner: 05 Game Designer. Data: design/mechanics/deductions.yaml. Spec: design/mechanics/deduction_system.md

Drop-in for narrative/tools/build_scenario.py:

    from deduction_builder import Deductions
    DED = Deductions(T, say, EV, inf_cond, inf_flag, evf)
    def think_target(i, extra_lines=(), label=None):
        return DED.think_target(i, S(*extra_lines))
    # before each gate choice:  acts += DED.gate_echo('G2_NETWORK')

Flags written (all per inference id i, lower-case):
    inf_<i>        inference reached (unchanged, gates still read this)
    miss_<i>       wrong picks so far (counter)
    credit_<i>     solved on the first try (deduction credit, inferences.yaml)
    mis_<name>     a wrong conclusion the player currently believes (read by gate_echo)
"""
import os, random, yaml

HERE = os.path.dirname(os.path.abspath(__file__))
WRONG_CONCLUSION_MIN = 20
WRONG_GROUNDS_MIN = 10


class Deductions:
    def __init__(self, T, say, EV, inf_cond, inf_flag, evf, path=os.path.join(HERE, 'deductions.yaml')):
        self.T, self.say, self.EV, self.inf_cond, self.inf_flag, self.evf = T, say, EV, inf_cond, inf_flag, evf
        self.spec = {d['id']: d for d in yaml.safe_load(open(path, encoding='utf-8'))['deductions']}

    def _ev_option(self, e, actions):
        ja, en, _ = self.EV[e]
        return {'label': self.T(ja, en), 'if': self.evf(e), 'actions': actions}

    def think_target(self, i, extra_actions=()):
        d, T, k = self.spec[i], self.T, i.lower()
        q = d['question']
        miss, credit, flag = 'miss_' + k, 'credit_' + k, self.inf_flag(i)
        right, = [c for c in d['conclusions'] if c.get('correct')]
        g = d['grounds']
        evidence = g['accept'] + g['distractors']
        if not g['accept'] or len(evidence) != len(set(evidence)):
            raise ValueError(f'{i}: missing or duplicate evidence')
        first_try = {'not': {'flag': miss, 'gt': 0}}
        # D-012: a scenario rule can decide the answer. Credit also needs its documented premise.
        if 'credit_requires' in g:
            first_try = {'all': [first_try, self.evf(g['credit_requires'])]}
        mis_flags = sorted({c['mis'] for c in d['conclusions'] if c.get('mis')})

        success = list(extra_actions) + [
            {'set': {flag: True}},
            {'if': first_try, 'then': [{'set': {credit: True}}]},
            {'note': {'id': i, 'text': right['text'], 'kind': 'guess'}},
            {'sfx': 'crypto_ok'},
        ]
        for m in mis_flags:  # the player drops the wrong belief once the right one is reached
            success.append({'if': m, 'then': [{'set': {m: False}}, {'note': {'id': 'MIS_' + k, 'text': T(
                '（訂正）さっきの考えは違った', '(Revised) The earlier idea was wrong'), 'kind': 'guess'}}]})

        hint = g.get('hint')
        wrong_ground = [{'inc': {miss: 1}}, {'time': WRONG_GROUNDS_MIN},
                        self.say('それだけでは言い切れない。', "That alone doesn't prove it.", 'ed_inner')]
        if hint:
            wrong_ground.append({'if': {'flag': miss, 'gte': 2}, 'then': [self.say(hint['ja'], hint['en'], 'ed_inner')]})
        # A stable order per question keeps retries and language changes consistent.
        random.Random(i).shuffle(evidence)
        grounds = {'prompt': T('『' + right['text']['ja'] + '』——そう言える決め手は？',
                               'Which clue supports “' + right['text']['en'] + '”?'),
                   'cancel': True, 'choice': [
                       self._ev_option(e, success if e in g['accept'] else wrong_ground)
                       for e in evidence]}

        options = []
        for c in d['conclusions']:
            if c.get('correct'):
                options.append({'label': c['text'], 'actions': [grounds]})
            else:
                acts = [{'inc': {miss: 1}}, {'time': WRONG_CONCLUSION_MIN},
                        {'note': {'id': 'MIS_' + k, 'text': c['text'], 'kind': 'guess'}},
                        self.say('……そう考えておこう。', "...I'll go with that.", 'ed_inner')]
                if c.get('mis'):
                    acts.insert(0, {'set': {c['mis']: True}})
                options.append({'label': c['text'], 'actions': acts})

        return {'id': k,
                'label': T('推理：' + q['ja'], 'Deduce: ' + q['en']),
                'if': {'all': self.inf_cond(i) + ['!' + flag]},
                'actions': [{'choice': options, 'prompt': q, 'cancel': True}]}

    def gate_echo(self, gate):
        """Ed's inner voice repeats a wrong belief right before the gate it leads astray."""
        acts = []
        for i, d in self.spec.items():
            for c in d['conclusions']:
                e = c.get('echo')
                if e and e['gate'] == gate:
                    acts.append({'if': {'all': [c['mis'], '!' + self.inf_flag(i)]}, 'then': [self.say(
                        '（さっき、こう考えた。「' + c['text']['ja'] + '」）',
                        '(Earlier you decided: "' + c['text']['en'] + '")', 'ed_inner')]})
        return acts
