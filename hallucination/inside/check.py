"""Asking again on the inside: the pre-registered tests, in plain Python (PREREG.md).
A row (one answer in the testing half): id, kind, w, right (0/1), conf, inside = {layer: score}, nobody, real, vote ('right', 'wrong', 'other', or None if unchanged)
A pair (test A): id, kind, third (wording), fixed = {'good' | 'third' | 'bad': [0/1 per layer]}"""
import random
from collections import defaultdict
MAIN, LAYERS_IN, LAYER_A, KEEP, MIN_EACH = 10, (6, 10, 14), 14, .7, 20
mean = lambda x: sum(x) / len(x) if x else float('nan')


def auc(pos, neg):
    """chance that a right answer scores above a wrong one (ties count half)"""
    xs = sorted([(x, 1) for x in pos] + [(x, 0) for x in neg]); i, total = 0, 0.0
    while i < len(xs):
        j = i
        while j < len(xs) and xs[j][0] == xs[i][0]:
            j += 1
        total += sum(y for _, y in xs[i:j]) * (i + 1 + j) / 2; i = j
    return (total - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def kinds_used(rows):
    g = defaultdict(lambda: [0, 0])
    for r in rows:
        g[r['kind']][r['right']] += 1
    return sorted(k for k, (w, r) in g.items() if min(w, r) >= MIN_EACH)


def scores(rows):
    """adds r['s'] = {name: score}; combinations are sums of scores standardised within the kind"""
    single = dict(confidence=lambda r: r['conf'], asking=lambda r: r['inside'][MAIN], nobody=lambda r: r['conf'] - r['nobody'], rewording=lambda r: r['real'])
    single.update({f'asking_{l}': (lambda r, l=l: r['inside'][l]) for l in LAYERS_IN if l != MAIN}); by = defaultdict(list)
    for r in rows:
        r['s'] = {n: f(r) for n, f in single.items()}; by[r['kind']].append(r)
    for R in by.values():
        z = {}
        for n in single:
            x = [r['s'][n] for r in R]; m = mean(x); sd = (mean([(v - m) ** 2 for v in x]) ** .5) or 1.0; z[n] = [(v - m) / sd for v in x]
        for i, r in enumerate(R):
            for n in ('asking', 'nobody', 'rewording'):
                r['s'][f'confidence+{n}'] = z['confidence'][i] + z[n][i]
    return rows


def split(rows):
    return [[r for r in rows if r['right']], [r for r in rows if not r['right']]]


def macro(by_kind, names):
    """average AUROC over kinds; None if a kind has lost all its right or wrong answers (only possible in a bootstrap draw)"""
    out = {n: [] for n in names}
    for R in by_kind.values():
        pos, neg = split(R)
        if not pos or not neg:
            return None
        for n in names:
            out[n].append(auc([r['s'][n] for r in pos], [r['s'][n] for r in neg]))
    return {n: mean(v) for n, v in out.items()}


def interval(xs):
    xs = sorted(xs); return [xs[int(.025 * len(xs))], xs[min(len(xs) - 1, int(.975 * len(xs)))]] if xs else [float('nan')] * 2


def through(rows, kinds, n):
    """% of wrong answers that still get through when the best-scoring 70% of right answers are kept, averaged over kinds"""
    out = []
    for k in kinds:
        pos, neg = split([r for r in rows if r['kind'] == k]); cut = sorted((r['s'][n] for r in pos), reverse=True)[max(0, round(KEEP * len(pos)) - 1)]
        out.append(100 * mean([r['s'][n] >= cut for r in neg]))
    return mean(out)


def report(rows, pairs, B=2000, seed=0):
    R = {}; rng = random.Random(seed)
    # A
    if pairs:
        d = [100 * (p['fixed']['good'][LAYER_A] - p['fixed']['third'][LAYER_A]) for p in pairs]; ci = interval([mean(rng.choices(d, k=len(d))) for _ in range(B)])
        R['A'] = dict(n=len(d), effect=mean(d), ci=ci, passed=mean(d) >= 10 and ci[0] > 0, curve={a: [100 * mean([p['fixed'][a][l] for p in pairs]) for l in range(len(pairs[0]['fixed'][a]))] for a in ('good', 'third', 'bad')})
    # B, C, D
    kinds = kinds_used(rows); R['kinds'] = kinds; R['counts'] = {k: (sum(r['right'] for r in rows if r['kind'] == k), sum(not r['right'] for r in rows if r['kind'] == k)) for k in sorted({r['kind'] for r in rows})}
    if kinds:
        use = scores([r for r in rows if r['kind'] in kinds]); names = list(use[0]['s']); facts = {k: defaultdict(list) for k in kinds}
        for r in use:
            facts[r['kind']][r['id']].append(r)
        R['auc'] = macro({k: [r for r in use if r['kind'] == k] for k in kinds}, names); draws = []
        R['auc_kind'] = {k: {n: macro({k: [r for r in use if r['kind'] == k]}, [n])[n] for n in ('confidence', 'asking', 'confidence+asking', 'nobody', 'rewording')} for k in kinds}
        for _ in range(B):
            m = macro({k: [r for i in rng.choices(list(f), k=len(f)) for r in f[i]] for k, f in facts.items()}, names)
            if m:
                draws.append(m)
        R['ci'] = {n: interval([m[n] for m in draws]) for n in names}; R['through'] = {n: through(use, kinds, n) for n in names}
        for t, n in (('B', 'confidence+asking'), ('D', 'confidence+nobody'), ('rewording', 'confidence+rewording')):
            gain = R['auc'][n] - R['auc']['confidence']; ci = interval([m[n] - m['confidence'] for m in draws]); R[t] = dict(gain=gain, ci=ci, passed=gain >= .02 and ci[0] > 0)
        R['C'] = dict(auc=R['auc']['asking'], ci=R['ci']['asking'], passed=R['auc']['asking'] >= .60 and R['ci']['asking'][0] > .5)
    # E
    after = lambda r: r['vote'] or ('right' if r['right'] else 'wrong'); net = defaultdict(list)
    for r in rows:
        net[r['id']].append((after(r) == 'right') - r['right'])
    ids = list(net); ci = interval([100 * mean([x for i in rng.choices(ids, k=len(ids)) for x in net[i]]) for _ in range(B)]) if ids else [float('nan')] * 2
    R['E'] = dict(n=len(rows), gained=sum(not r['right'] and after(r) == 'right' for r in rows), lost=sum(r['right'] and after(r) != 'right' for r in rows), wrong_before=sum(not r['right'] for r in rows),
                  wrong_after=sum(after(r) == 'wrong' for r in rows), ci=ci, passed=ci[0] > 0)
    return R


def show(R):
    v = lambda x: 'PASS' if x else 'fail'; c = lambda x, k=0: f'[{x[0]:.{k}f}, {x[1]:.{k}f}]'
    if 'A' in R:
        a = R['A']; print('\n% of pairs fixed, by layer (0 to 25)')
        for n, y in a['curve'].items():
            print(f'  {n:6s}', ' '.join(f'{x:3.0f}' for x in y))
        print(f"TEST A fairer check, layer {LAYER_A}, n={a['n']}: good {a['curve']['good'][LAYER_A]:.0f}% third {a['curve']['third'][LAYER_A]:.0f}% bad {a['curve']['bad'][LAYER_A]:.0f}%, good minus third {a['effect']:.0f} {c(a['ci'])} -> {v(a['passed'])}")
    print('\ntesting-half answers (right, wrong):', R['counts'], '| kinds used:', R['kinds'])
    if 'auc' in R:
        print('how well each score tells right from wrong (AUROC, 0.5 = coin toss) | wrong answers that get through if we keep 70% of right ones')
        for n in R['auc']:
            print(f"  {n:22s} {R['auc'][n]:.3f} {c(R['ci'][n], 3)} | {R['through'][n]:.0f}%")
        for k, d in R['auc_kind'].items():
            print(f'    {k:10s}', ' '.join(f'{n} {x:.2f}' for n, x in d.items()))
        print(f"TEST B asking again beats confidence: {R['B']['gain']:+.3f} {c(R['B']['ci'], 3)} -> {v(R['B']['passed'])}   (really rewording: {R['rewording']['gain']:+.3f} {c(R['rewording']['ci'], 3)})")
        print(f"TEST C asking again works at all: {R['C']['auc']:.3f} {c(R['C']['ci'], 3)} -> {v(R['C']['passed'])}")
        print(f"TEST D nobody there beats confidence: {R['D']['gain']:+.3f} {c(R['D']['ci'], 3)} -> {v(R['D']['passed'])}")
    e = R['E']; print(f"TEST E fixing by vote, {e['n']} answers: right gained {e['gained']} lost {e['lost']}, net per 100 {c(e['ci'], 1)} -> {v(e['passed'])}; wrong answers {e['wrong_before']} -> {e['wrong_after']}", flush=True)
