"""The pre-registered tests, in plain Python (PREREG.md). A pair: id, kind, r, w, third (wording or None), also (wording or None),
fix = {'good' | 'third' | 'bad': [0/1 per layer]}, broken = {'failing' | 'working' | 'own': [0/1 per layer]} or None, full = {'good' | 'third' | 'bad': 0/1}"""
from score import boot, mean
MIN_FIX = MIN_BREAK = 60


def layers(n):
    """the main and the early layer: as deep as layers 14 and 6 of Gemma's 26"""
    return round(15 / 26 * n) - 1, round(7 / 26 * n) - 1


def test(P, a, b, need, B, n_min=2):
    d = [100 * (a(p) - b(p)) for p in P]; ci = boot(d, B); e = mean(d)
    return dict(n=len(d), a=100 * mean([a(p) for p in P]), b=100 * mean([b(p) for p in P]), effect=e, ci=ci, passed=None if len(d) < n_min else e >= need and ci[0] > 0)


def report(P, NL, B=10000):
    L, E = layers(NL); T = [p for p in P if p['third'] is not None]; K = [p for p in P if p['broken']]; g = lambda group, arm, l: lambda p: p[group][arm][l]; f = lambda arm: lambda p: p['full'][arm]
    R = dict(layers=[L, E], pairs=len(P), t1=test(T, g('fix', 'good', L), g('fix', 'third', L), 10, B, MIN_FIX), t1_early=test(T, g('fix', 'good', E), g('fix', 'third', E), 10, B, MIN_FIX), t2=test(P, g('fix', 'good', L), g('fix', 'bad', L), 15, B),
             t3=test(T, f('good'), f('third'), 10, B, MIN_FIX), t5=test(K, g('broken', 'failing', L), g('broken', 'working', L), 10, B, MIN_BREAK), t5_early=test(K, g('broken', 'failing', E), g('broken', 'working', E), 10, B, MIN_BREAK))
    by = {k: [p for p in P if p['kind'] == k] for k in sorted({p['kind'] for p in P})}; R['kinds'] = {k: [len(Q), test(Q, g('fix', 'good', L), g('fix', 'bad', L), 10, 200)['effect']] for k, Q in by.items()}
    big = [v for v in R['kinds'].values() if v[0] >= 10]; R['t4'] = dict(kinds=len(big), below=sum(v[1] < 10 for v in big), passed=None if len(big) < 3 else sum(v[1] < 10 for v in big) <= 1)
    R['curve'] = {**{f'fixed, {a}': [100 * mean([p['fix'][a][l] for p in T]) for l in range(NL)] for a in ('good', 'third', 'bad')}, **{f'broken, {a}': [100 * mean([p['broken'][a][l] for p in K]) for l in range(NL)] for a in ('failing', 'working', 'own')}}; return R


def show(R, name):
    v = lambda x: 'UNDECIDED' if x is None else 'PASS' if x else 'fail'; L, E = R['layers']
    t = lambda k, what, a, b: print(f"{what}, n={R[k]['n']}: {a} {R[k]['a']:.0f}% {b} {R[k]['b']:.0f}%, difference {R[k]['effect']:.0f} [{R[k]['ci'][0]:.0f}, {R[k]['ci'][1]:.0f}] -> {v(R[k]['passed'])}")
    print(f'\n=== {name}: % of pairs, by layer (0 to {len(R["curve"]["fixed, good"]) - 1})')
    for n, x in R['curve'].items():
        print(f'  {n:16s}', ' '.join(f'{y:3.0f}' for y in x))
    t('t1', f'TEST 1 it holds, layer {L}', 'good', 'third'); t('t1_early', f'   (early layer {E})', 'good', 'third'); t('t2', f'TEST 2 against the failing wording, layer {L}', 'good', 'bad'); t('t3', 'TEST 3 full answers', 'good', 'third')
    print(f"TEST 4 same across kinds: {R['t4']['below']} of {R['t4']['kinds']} kinds below 10 -> {v(R['t4']['passed'])}   (pairs, effect): {({k: (n, round(x)) for k, (n, x) in R['kinds'].items()})}")
    t('t5', f'TEST 5 the wrong question breaks right answers, layer {L}', 'failing', 'working'); t('t5_early', f'   (early layer {E})', 'failing', 'working'); print(flush=True)
