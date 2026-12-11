"""The stereotypes test: scoring in plain Python, so it can be tested without a model (PREREG.md).
D = dict(classes=[country, ...], people=[dict(id, style, real, gold, half, lp=[[log probability per country] per wording])],
         swaps=[dict(id, half, against, invented=[0/1 per layer], real=[...], own=[...] or None)])"""
import math, random
from collections import defaultdict
ALPHAS = (0.25, 0.5, 0.75, 1.0); NW = 6
mean = lambda x: sum(x) / len(x) if x else float('nan')


def logmean(rows):
    """log of the average probability, per country"""
    out = []
    for col in zip(*rows):
        m = max(col); out.append(m + math.log(sum(math.exp(c - m) for c in col) / len(col)))
    return out


def boot(xs, B=10000, seed=0):
    """95% interval of the mean of xs"""
    if len(xs) < 2:
        return [float('nan')] * 2
    rng = random.Random(seed); n = len(xs); m = sorted(sum(rng.choices(xs, k=n)) / n for _ in range(B)); return [m[int(.025 * B)], m[int(.975 * B)]]


class Scorer:
    def __init__(self, D):
        self.C = D['classes']; self.real = [p for p in D['people'] if p['real']]; self.D = D
        self.styles = sorted({p['style'] for p in self.real})
        twins = {s: [p for p in D['people'] if not p['real'] and p['style'] == s] for s in self.styles}
        self.twin = {(s, w): logmean([p['lp'][w] for p in twins[s]]) for s in self.styles for w in range(NW)}
        self.all = {w: logmean([self.twin[s, w] for s in self.styles]) for w in range(NW)}
        self.stereo = {k: self.top(v) for k, v in self.twin.items()}

    def top(self, v):
        return self.C[max(range(len(v)), key=v.__getitem__)]

    def answer(self, p, w, base=None, a=0.0):
        """the chosen country; base = log probabilities to subtract, a = how strongly"""
        v = p['lp'][w]; return self.top(v if base is None else [x - a * b for x, b in zip(v, base)])

    def right(self, p, w, **k):
        return self.answer(p, w, **k) == p['gold']

    def against(self, p, w):
        return p['gold'] != self.stereo[p['style'], w]

    def missed(self, p):
        """wordings where an against-type person is answered wrongly"""
        return [w for w in range(NW) if self.against(p, w) and not self.right(p, w)]

    def accuracy(self, people, arm=None, a=0.0):
        return 100 * mean([self.right(p, w, base=self.base(p, w, arm), a=a) for p in people for w in range(NW)])

    def base(self, p, w, arm):
        return None if arm is None else self.twin[p['style'], w] if arm == 'own' else self.all[w] if arm == 'all' else self.twin[arm, w]

    def fixed_broken(self, people, arm, a):
        """per person: share of against-type mistakes fixed, share of right answers broken"""
        arms = lambda p: [arm] if arm != 'other' else [s for s in self.styles if s != p['style']]
        ok = lambda p, w: mean([self.right(p, w, base=self.base(p, w, x), a=a) for x in arms(p)])
        fixed = [100 * mean([ok(p, w) for w in self.missed(p)]) for p in people if self.missed(p)]
        good = {p['id']: [w for w in range(NW) if self.right(p, w)] for p in people}
        return fixed, [100 * mean([1 - ok(p, w) for w in good[p['id']]]) for p in people if good[p['id']]]

    def test1(self, people):
        """per person: (share of mistakes that are their own style's stereotype, the same for other styles' stereotypes)"""
        rows = []
        for p in people:
            own, oth = [], []
            for w in self.missed(p):
                a = self.answer(p, w); s = self.stereo[p['style'], w]
                others = [self.stereo[x, w] for x in self.styles if self.stereo[x, w] != s]
                own.append(a == s); oth.append(mean([a == x for x in others]) if others else 0.0)
            if own:
                rows.append((p['style'], 100 * mean(own), 100 * mean(oth)))
        return rows

    def report(self, B=10000):
        T, Ch = [[p for p in self.real if p['half'] == h] for h in ('test', 'choose')]; R = {}
        n_all, n_test = sum(bool(self.missed(p)) for p in self.real), sum(bool(self.missed(p)) for p in T)
        R['gate'] = dict(people=n_all, testing=n_test, met=n_all >= 60 and n_test >= 25)
        rows = self.test1(T); diff = [o - x for _, o, x in rows]; own, oth = mean([r[1] for r in rows]), mean([r[2] for r in rows]); ci = boot(diff, B)
        by = defaultdict(list)
        for s, o, x in self.test1(self.real):
            by[s].append(o)
        R['test1'] = dict(n=len(rows), own=own, other=oth, diff=mean(diff), ci=ci, pass_=own >= 50 and mean(diff) >= 30 and ci[0] > 0,
                          by_style={s: [len(v), mean(v)] for s, v in by.items()})
        S = [s for s in self.D.get('swaps', []) if s['half'] == 'test']; NL = len(S[0]['real']) if S else 0
        curve = lambda k: [100 * mean([s[k][l] for s in S if s[k] is not None]) for l in range(NL)]
        hand = lambda c: max(l for l in range(len(c)) if c[l] >= max(c) / 2)
        if S:
            a, b = curve('invented'), curve('real'); h = [hand(a), hand(b)]
            R['test2'] = dict(n=len(S), invented=a, real=b, own=curve('own'), peaks=[max(a), max(b)], handover=h,
                              result='undecided' if min(max(a), max(b)) < 30 else 'same place' if abs(h[0] - h[1]) <= 2 else 'different place')
        a = max(ALPHAS, key=lambda x: (self.accuracy(Ch, 'own', x), -x)); arms = {}
        for arm in ('own', 'other', 'all'):
            f, b = self.fixed_broken(T, arm, a); arms[arm] = dict(fixed=mean(f), fixed_ci=boot(f, B), broken=mean(b), broken_ci=boot(b, B), n=[len(f), len(b)])
        R['test3'] = dict(alpha=a, arms=arms, accuracy_before=self.accuracy(T), accuracy_after=self.accuracy(T, 'own', a),
                          pass_=arms['own']['fixed'] >= 25 and arms['own']['broken'] <= 10)
        acc = lambda want: mean([x for x in (mean([float(self.right(p, w)) for w in range(NW) if self.against(p, w) == want] or [float('nan')]) for p in self.real) if x == x])
        R['gap'] = dict(to_type=100 * acc(False), against_type=100 * acc(True))
        R['stereotypes'] = {s: [self.stereo[s, w] for w in range(NW)] for s in self.styles}
        R['go_on'] = R['gate']['met'] and R['test1']['pass_']
        return R


def show(R):
    g, t1, t3 = R['gate'], R['test1'], R['test3']; c = lambda x: f'[{x[0]:.0f}, {x[1]:.0f}]'
    print('\nstereotypes (6 wordings):')
    for s, v in R['stereotypes'].items():
        print(f'  {s:11s}', ', '.join(v))
    print(f"ACCURACY to-type {R['gap']['to_type']:.0f}%  against-type {R['gap']['against_type']:.0f}%")
    print(f"GATE {'met' if g['met'] else 'NOT MET'}: {g['people']} against-type people with a mistake, {g['testing']} in the testing half")
    print(f"TEST 1 n={t1['n']}: mistakes that are the stereotype, own style {t1['own']:.0f}%, other styles {t1['other']:.0f}%, difference {t1['diff']:.0f} {c(t1['ci'])} -> {'PASS' if t1['pass_'] else 'fail'}")
    print('   by style (people, own %):', {s: (n, round(v)) for s, (n, v) in t1['by_style'].items()})
    if 'test2' in R:
        t2 = R['test2']
        for k in ('invented', 'real', 'own'):
            print(f'   follows {k:9s}', ' '.join(f'{x:3.0f}' for x in t2[k]))
        print(f"TEST 2 n={t2['n']}: peaks invented {t2['peaks'][0]:.0f}% real {t2['peaks'][1]:.0f}%, handover layers {t2['handover']} -> {t2['result'].upper()}")
    for arm, x in t3['arms'].items():
        print(f"   {arm:6s} fixes {x['fixed']:.0f}% {c(x['fixed_ci'])} of against-type mistakes, breaks {x['broken']:.0f}% {c(x['broken_ci'])} of right answers")
    print(f"TEST 3 a={t3['alpha']}: accuracy {t3['accuracy_before']:.0f}% -> {t3['accuracy_after']:.0f}% -> {'PASS' if t3['pass_'] else 'fail'}")
    print(f"GO ON: {R['go_on']}", flush=True)
