"""Choosing subjects, and the pre-registered tests, in plain Python (PREREG.md). A pair: id, kind, r, w, rtok, wtok, third (the failing wording), and, where there were enough subjects,
fix = {'A' | 'B' (right in both), 'C' | 'D' (wrong in both), 'old good' | 'old third': [0/1 per layer]}, broken = {'failing' | 'working': [0/1 per layer]}, full = {'A' | 'B': 0/1}, conf = {'A' | 'B': average confidence}, easier (is the failing wording at least as accurate overall?)"""
import random
from score import boot, mean, same_answer
from second import layers
MIN_PAIRS, MIN_EASY, FEW, MANY = 60, 40, 5, 40


def subjects(f, facts, J, T, a, b, mark, p):
    """other subjects of this kind with the same mark in wordings a and b, which cannot leak this fact's right or wrong answer"""
    bad = (p['rtok'], p['wtok']); out = [g['id'] for g in facts if g['kind'] == f['kind'] and g['id'] != f['id'] and J[g['id']][a] == J[g['id']][b] == mark and T[g['id']][a] not in bad and T[g['id']][b] not in bad and not same_answer(f, g)]
    return None if len(out) < FEW else random.Random(f"{mark}|{f['id']}|{a}|{b}").sample(out, min(MANY, len(out)))


def pick_third(f, facts, J, T, p):
    """the failing wording to compare with: the earlier one if it has enough subjects, or another"""
    fails = [v for v in range(len(J[f['id']])) if v != p['w'] and J[f['id']][v] == 'wrong']; ok = [v for v in fails if subjects(f, facts, J, T, p['r'], v, 'right', p)]
    if p.get('third') in ok or not ok:
        return p['third'] if p.get('third') is not None else (fails[0] if fails else None)
    return random.Random(f"third|{f['id']}").choice(ok)


def accuracy(f, facts, J, w):
    """share of the other subjects of this kind that are answered right in wording w"""
    x = [J[g['id']][w] == 'right' for g in facts if g['kind'] == f['kind'] and g['id'] != f['id']]; return sum(x) / len(x)


def test(P, a, b, need, B, n_min=MIN_PAIRS):
    d = [100 * (a(p) - b(p)) for p in P]; ci = boot(d, B) if len(d) > 1 else [float('nan')] * 2; e = mean(d)
    return dict(n=len(d), a=100 * mean([a(p) for p in P]), b=100 * mean([b(p) for p in P]), effect=e, ci=ci, passed=None if len(d) < n_min else bool(e >= need and ci[0] > 0))


def report(P, NL, B=10000):
    L, E = layers(NL); has = lambda k: [p for p in P if k in p.get('fix', {})]; X = has('A'); Y = has('C'); K = [p for p in P if p.get('broken')]; Z = [p for p in X if 'C' in p['fix']]; fx = lambda arm, l=L: lambda p: p['fix'][arm][l]; br = lambda arm, l=L: lambda p: p['broken'][arm][l]
    R = dict(layers=[L, E], pairs=len(P), t1=test(X, fx('A'), fx('B'), 10, B), t1_early=test(X, fx('A', E), fx('B', E), 10, B), old=test(X, fx('old good'), fx('old third'), 10, B), t2=test(Y, fx('C'), fx('D'), 5, B), t2_early=test(Y, fx('C', E), fx('D', E), 5, B), added=test(Z, fx('A'), fx('C'), 0, B),
             t3=test(K, br('failing'), br('working'), 10, B), t3_early=test(K, br('failing', E), br('working', E), 10, B), t4=test([p for p in X if p['easier']], fx('A'), fx('B'), 5, B, MIN_EASY), t5=test(X, lambda p: p['full']['A'], lambda p: p['full']['B'], 10, B))
    sure = [p for p in X if p['conf']['B'] >= p['conf']['A']]; R['sure'] = test(sure, fx('A'), fx('B'), 5, B, MIN_EASY); R['conf'] = [mean([p['conf'][a] for p in X]) for a in 'AB']
    R['kinds'] = {k: [len(Q), test(Q, fx('A'), fx('B'), 10, 200)['effect']] for k in sorted({p['kind'] for p in X}) for Q in [[p for p in X if p['kind'] == k]]}
    R['curve'] = {**{f'fixed, {a}': [100 * mean([p['fix'][a][l] for p in (X if a in 'AB' else Y)]) for l in range(NL)] for a in 'ABCD'}, **{f'broken, {a}': [100 * mean([p['broken'][a][l] for p in K]) for l in range(NL)] for a in ('failing', 'working')}}; return R


def show(R, name):
    v = lambda x: 'UNDECIDED' if x is None else 'PASS' if x else 'fail'; L, E = R['layers']

    def t(k, what, a, b, verdict=True):
        r = R[k]; print(f"{what}, n={r['n']}: {a} {r['a']:.0f}% {b} {r['b']:.0f}%, difference {r['effect']:.0f} [{r['ci'][0]:.0f}, {r['ci'][1]:.0f}]" + (f" -> {v(r['passed'])}" if verdict else ''))
    print(f'\n=== {name}: % of pairs, by layer (0 to {len(R["curve"]["fixed, A"]) - 1})')
    for n, x in R['curve'].items():
        print(f'  {n:16s}', ' '.join(f'{y:3.0f}' for y in x))
    t('t1', f'TEST 1 fixing, subjects right in both, layer {L}', 'working (A)', 'failing (B)'); t('t1_early', f'   (early layer {E})', 'A', 'B'); t('old', '   (the old comparison, same pairs)', 'working', 'failing', False)
    t('t2', f'TEST 2 fixing, subjects wrong in both, layer {L}', 'working (C)', 'failing (D)'); t('t2_early', f'   (early layer {E})', 'C', 'D'); t('added', '   (what finding the answer adds)', 'A', 'C', False)
    t('t3', f'TEST 3 breaking, subjects right in both, layer {L}', 'failing', 'working'); t('t3_early', f'   (early layer {E})', 'failing', 'working'); t('t4', 'TEST 4 where the failing wording is as accurate overall', 'A', 'B'); t('t5', 'TEST 5 full answers', 'A', 'B')
    t('sure', '   (where the model was as sure about the subjects in the failing wording)', 'A', 'B', False); print(f"   average confidence about the subjects: A {R['conf'][0]:.2f}, B {R['conf'][1]:.2f} | by kind (pairs, A minus B): {({k: (n, round(x)) for k, (n, x) in R['kinds'].items()})}", flush=True)
