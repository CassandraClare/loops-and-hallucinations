"""Head-to-head on hard mistakes: the pre-registered tests, in plain Python (PREREG.md).
A row (one answer): id, kind, right (0/1), js (how much hiding the subject changes the output), s = {'fair' | 'theirs' | 'all': {detector: score, higher = more likely right}}"""
import random
from collections import defaultdict
from check import auc, interval
OURS, NO_HALF, SHORTCUT, NOT_RIVALS = 'ours', 'ours without half-name', 'change, wrong way round', ('ours', 'ours without half-name', 'change, wrong way round', 'asking again', 'nobody there', 'half a name')
MIN_EACH, MIN_KINDS, MIN_ROWS = 20, 3, 200
mean = lambda x: sum(x) / len(x) if x else float('nan')


def line(rows):
    """a wrong answer above this line is a hard mistake: the average change over right answers"""
    return mean([r['js'] for r in rows if r['right']])


def subset(rows, setting, cut):
    return [r for r in rows if setting == 'all' or r['js'] > cut or (setting == 'theirs' and r['right'])]


def score(rows, setting, n):
    pos, neg = [r['s'][setting][n] for r in rows if r['right']], [r['s'][setting][n] for r in rows if not r['right']]
    return auc(pos, neg) if pos and neg else None


def in_kinds(groups, setting, n):
    """average over kinds; None if a bootstrap draw left a kind with only right or only wrong answers"""
    xs = [score(R, setting, n) for R in groups.values()]; return None if None in xs else mean(xs)


def compare(rows, setting, extra=(), B=2000, seed=0):
    """scores of every detector, and the interval of ours minus the best rival (and minus `extra`)"""
    count = defaultdict(lambda: [0, 0])
    for r in rows:
        count[r['kind']][r['right']] += 1
    kinds = sorted(k for k, c in count.items() if min(c) >= MIN_EACH); names = list(rows[0]['s'][setting]) if rows else []
    out = dict(setting=setting, n_right=sum(r['right'] for r in rows), n_wrong=sum(not r['right'] for r in rows), kinds=kinds, count={k: (c[1], c[0]) for k, c in sorted(count.items())})
    out['pooled'] = {n: score(rows, setting, n) for n in names}; groups = {k: [r for r in rows if r['kind'] == k] for k in kinds}
    if not kinds:
        return out
    out['score'] = {n: in_kinds(groups, setting, n) for n in names}; rivals = [n for n in names if n not in NOT_RIVALS]; best = max(rivals, key=out['score'].get); out['best'] = best
    out['by_kind'] = {k: {n: score(R, setting, n) for n in (OURS, best)} for k, R in groups.items()}; against = [best, *extra]; rng = random.Random(seed); draws = defaultdict(list)
    facts = {}
    for k, R in groups.items():
        g = defaultdict(list)
        for r in R:
            g[r['id']].append(r)
        facts[k] = list(g.values())
    for _ in range(B):
        G = {k: [r for f in rng.choices(F, k=len(F)) for r in f] for k, F in facts.items()}; m = {n: in_kinds(G, setting, n) for n in [OURS, *against]}
        if None not in m.values():
            draws[OURS].append(m[OURS])
            for n in against:
                draws[n].append(m[OURS] - m[n])
    out['ci'] = interval(draws[OURS]); out['gain'] = {n: dict(gain=out['score'][OURS] - out['score'][n], ci=interval(draws[n])) for n in against}
    return out


def report(rows, B=2000):
    cut = line(rows); R = dict(line=cut, hard_share=mean([r['js'] > cut for r in rows if not r['right']]), right_share=mean([r['js'] > cut for r in rows if r['right']]))
    R['fair'] = compare(subset(rows, 'fair', cut), 'fair', (NO_HALF,), B); R['theirs'] = compare(subset(rows, 'theirs', cut), 'theirs', (), B); R['all'] = compare(rows, 'all', (), B)
    f, a = R['fair'], R['all']; R['gate'] = f['n_right'] >= MIN_ROWS and f['n_wrong'] >= MIN_ROWS and len(f['kinds']) >= MIN_KINDS
    won = lambda c, by: 'gain' in c and c['gain'][c['best']]['gain'] >= by and c['gain'][c['best']]['ci'][0] > 0
    R['t1'] = won(f, .05) if R['gate'] else None; R['t2'] = R['theirs']['pooled'].get(SHORTCUT, 0) >= .69 if R['theirs']['n_wrong'] >= MIN_ROWS else None
    R['t3'] = f['gain'][NO_HALF]['ci'][0] > 0 if 'gain' in f else None; R['t4'] = won(a, .02) if 'gain' in a else None
    return R


def show(R):
    v = lambda x: 'UNDECIDED' if x is None else 'PASS' if x else 'fail'; c = lambda g: f"{g['gain']:+.3f} [{g['ci'][0]:.3f}, {g['ci'][1]:.3f}]"
    print(f"\nabove the line: {R['right_share']:.0%} of right answers, {R['hard_share']:.0%} of wrong ones (the hard mistakes)")
    for s, title in (('fair', 'HARD MISTAKES, fair version'), ('theirs', 'HARD MISTAKES, their version'), ('all', 'ALL MISTAKES')):
        x = R[s]; print(f"\n{title}: {x['n_right']} right, {x['n_wrong']} wrong; (right, wrong) by kind {x['count']}; scored: {x['kinds']}")
        if 'score' not in x:
            continue
        print('  within kinds | pooled (0.5 = coin toss)')
        for n, y in sorted(x['score'].items(), key=lambda z: -z[1]):
            print(f"  {y:.3f} | {x['pooled'][n]:.3f}  {n}{'   <- best rival' if n == x['best'] else ''}")
        print(f"  ours interval [{x['ci'][0]:.3f}, {x['ci'][1]:.3f}]; ours and best rival by kind:", {k: tuple(round(z, 2) for z in d.values()) for k, d in x['by_kind'].items()})
        for n, g in x['gain'].items():
            print(f'  ours minus {n}: {c(g)}')
    print(f"\nGATE {'met' if R['gate'] else 'NOT MET'}")
    for t, what in (('t1', 'we beat them on hard mistakes'), ('t2', 'the shortcut is real'), ('t3', 'half a name helps'), ('t4', 'we beat them on all mistakes')):
        print(f'TEST {t[1]} {what} -> {v(R[t])}', flush=True)
