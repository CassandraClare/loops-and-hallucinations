"""Signals per answer, and how well they tell right from wrong (PREREG.md), in plain Python.
A row: id, kind, w, right, lp (log probability of each token of the name), six / half / hidden (the same in other settings), js, ent, margin, back, back_other, yes, agree, views, probe = {name: score}"""
import math, random
from collections import defaultdict
from check import auc, interval
MIN_EACH = 20
mean = lambda x: sum(x) / len(x) if x else float('nan')


def base(r):
    """what others use"""
    return {'first word': r['lp'][0], 'whole name': sum(r['lp']), 'samples agree': r['agree'], 'page views': math.log(r['views']), 'says yes': r['yes'], 'other wordings': mean([sum(x) for x in r['six']]),
            **{n: s for n, s in r['probe'].items() if not n.startswith('same-fact')}}


def new(r):
    total, six, half = sum(r['lp']), [sum(x) for x in r['six']], [sum(x) for x in r['half']]; m = max(six)
    return {'weakest word': min(r['lp']), 'average word': mean(r['lp']), 'margin': r['margin'], 'sureness': -r['ent'], 'weakest word, six ways': mean([min(x) for x in r['six']]), 'best of six ways': m,
            'six ways together': m + math.log(sum(math.exp(x - m) for x in six) / len(six)), 'backwards': r['back'] - mean(r['back_other']), 'half a name': total - mean(half), 'half a name kept': mean(half),
            'hidden': total - sum(r['hidden']), 'hidden kept': sum(r['hidden']), 'change': r['js'], **{n: s for n, s in r['probe'].items() if n.startswith('same-fact')}}


SELF = ['first word', 'whole name', 'weakest word', 'average word', 'margin', 'sureness']
SIX = ['other wordings', 'weakest word, six ways', 'best of six ways', 'six ways together']
TRICKS = ['backwards', 'half a name', 'hidden', 'hidden kept', 'change']
SAME = ['same-fact probe, name 14', 'same-fact probe, name 20']
PROBES = ['probe, name 14', 'probe, name 20', 'probe, prompt 14', 'probe, prompt 20']
OTHER = ['samples agree', 'page views', 'says yes']
MIXES = {'mix: self': SELF, 'mix: self + six ways': SELF + SIX, 'mix: self + six + backwards': SELF + SIX + ['backwards'], 'mix: self + six + tricks': SELF + SIX + TRICKS, 'mix: no probes': SELF + SIX + TRICKS + OTHER,
         'mix: no probes + same-fact': SELF + SIX + TRICKS + OTHER + SAME, 'mix: probes only': PROBES, 'mix: known signals': ['first word', 'whole name', *OTHER, 'other wordings', *PROBES], 'mix: everything': SELF + SIX + TRICKS + OTHER + SAME + PROBES}


def signals(rows):
    """{name: [score per row]}, and the same standardised within each kind (no marks needed)"""
    S = [{**base(r), **new(r)} for r in rows]; raw = {n: [s[n] for s in S] for n in S[0]}; by = defaultdict(list); std = {n: [0.0] * len(rows) for n in raw}
    for i, r in enumerate(rows):
        by[r['kind']].append(i)
    for n, x in raw.items():
        for idx in by.values():
            m = mean([x[i] for i in idx]); sd = mean([(x[i] - m) ** 2 for i in idx]) ** .5 or 1.0
            for i in idx:
                std[n][i] = max(-4.0, min(4.0, (x[i] - m) / sd))
    return raw, std


def kinds_used(rows):
    c = defaultdict(lambda: [0, 0])
    for r in rows:
        c[r['kind']][r['right']] += 1
    return sorted(k for k, v in c.items() if min(v) >= MIN_EACH), {k: (v[1], v[0]) for k, v in sorted(c.items())}


def macro(groups, x):
    out = []
    for idx in groups:
        pos, neg = [x[i] for i, y in idx if y], [x[i] for i, y in idx if not y]
        if not pos or not neg:
            return None
        out.append(auc(pos, neg))
    return mean(out)


def table(rows, col, keep=.7):
    """{name: (AUROC within kinds, % of wrong answers let through when the best 70% of right ones are kept)}"""
    kinds, _ = kinds_used(rows); G = [[(i, r['right']) for i, r in enumerate(rows) if r['kind'] == k] for k in kinds]; out = {}
    for n, x in col.items():
        let = []
        for g in G:
            pos = sorted([x[i] for i, y in g if y], reverse=True); cut = pos[max(0, round(keep * len(pos)) - 1)]; let.append(100 * mean([x[i] >= cut for i, y in g if not y]))
        out[n] = (macro(G, x), mean(let))
    return out


def gain(rows, a, b, B=2000, seed=0):
    """AUROC of scores a minus scores b, with an interval from resampling facts"""
    kinds, _ = kinds_used(rows); F = []
    for k in kinds:
        g = defaultdict(list)
        for i, r in enumerate(rows):
            if r['kind'] == k:
                g[r['id']].append((i, r['right']))
        F.append(list(g.values()))
    d = lambda G: (lambda x, y: None if x is None or y is None else x - y)(macro(G, a), macro(G, b)); rng = random.Random(seed); D = []
    for _ in range(B):
        v = d([[p for f in rng.choices(fs, k=len(fs)) for p in f] for fs in F])
        if v is not None:
            D.append(v)
    return d([[p for f in fs for p in f] for fs in F]), interval(D)
