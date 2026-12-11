"""Repeat test: pairs and the pre-registered tests, in plain Python (PREREG.md).
A scored pair p: id, kind, r, w, others, fixed = {donor: [0/1 per layer]}, full = {'good': 0/1, 'bad': 0/1, 'same': 0/1}, odd = [wrong run, right run] or None"""
import random
from questions import KINDS, NW, norm
LAYER, EARLY, CAP, MIN_DONORS, MAX_DONORS, MIN_PAIRS = 14, 6, 150, 5, 40, 100
mean = lambda x: sum(x) / len(x) if x else float('nan')


def same_answer(f, g):
    return bool({norm(a) for a in f['gold']} & {norm(a) for a in g['gold']})


def build_pairs(facts, J, T, cap=CAP, seed=0):
    """J[id][w] = mark, T[id][w] = first generated token; pairs without enough donors are dropped"""
    out = []
    for kind in KINDS:
        mine = [f for f in facts if f['kind'] == kind]; pairs = []
        for f in mine:
            j, t = J[f['id']], T[f['id']]; rng = random.Random(f"{seed}|{f['id']}")
            opts = [(r, w) for r in range(NW) for w in range(NW) if j[r] == 'right' and j[w] == 'wrong' and t[r] != t[w]]
            if not opts:
                continue
            r, w = rng.choice(opts)
            others = [g['id'] for g in mine if g['id'] != f['id'] and J[g['id']][r] == 'right' and T[g['id']][r] not in (t[r], t[w]) and not same_answer(f, g)]
            if len(others) >= MIN_DONORS:
                pairs.append(dict(id=f['id'], kind=kind, r=r, w=w, rtok=t[r], wtok=t[w], others=rng.sample(others, min(MAX_DONORS, len(others)))))
        random.Random(f'{seed}|{kind}').shuffle(pairs); out += pairs[:cap]
    return out


def boot(xs, B=10000, seed=0):
    """95% interval of the mean"""
    if len(xs) < 2:
        return [float('nan')] * 2
    rng = random.Random(seed); n = len(xs); m = sorted(sum(rng.choices(xs, k=n)) / n for _ in range(B)); return [m[int(.025 * B)], m[int(.975 * B)]]


def fixed(P, d, l):
    return 100 * mean([p['fixed'][d][l] for p in P])


def report(P, B=10000):
    eff = lambda l, Q=P: [100 * (p['fixed']['good'][l] - p['fixed']['bad'][l]) for p in Q]
    R = dict(pairs=len(P), gate=len(P) >= MIN_PAIRS)
    R['by_kind'] = {k: (len(Q), mean(eff(LAYER, Q)), mean(eff(EARLY, Q))) for k in KINDS for Q in [[p for p in P if p['kind'] == k]] if Q}
    e14, e6 = eff(LAYER), eff(EARLY); c14, c6, cd = boot(e14, B), boot(e6, B), boot([a - b for a, b in zip(e14, e6)], B)
    R['t1'] = dict(effect=mean(e14), ci=c14, passed=mean(e14) >= 15 and c14[0] > 0); R['t2'] = dict(effect=mean(e6), ci=c6, passed=mean(e6) >= 10 and c6[0] > 0)
    R['t3'] = dict(difference=mean(e14) - mean(e6), ci=cd, passed=cd[0] > 0)
    big = {k: v for k, v in R['by_kind'].items() if v[0] >= 10}; miss = sum(v[1] < 10 for v in big.values())
    R['t4'] = dict(kinds=len(big), below=miss, passed=None if len(big) < 3 else miss <= 1)
    full = [100 * (p['full']['good'] - p['full']['bad']) for p in P]; cf = boot(full, B)
    R['t5'] = dict(effect=mean(full), ci=cf, passed=mean(full) >= 10 and cf[0] > 0, **{k: 100 * mean([p['full'][k] for p in P]) for k in ('same', 'good', 'bad')})
    odd = [100.0 * (p['odd'][0] > p['odd'][1]) for p in P if p['odd']]; co = boot(odd, B)
    R['t6'] = dict(n=len(odd), share=mean(odd), ci=co, passed=mean(odd) >= 60 and co[0] > 50)
    R['curve'] = [dict(layer=l, effect=mean(eff(l)), ci=boot(eff(l), min(B, 2000))) for l in range(len(P[0]['fixed']['good']))]
    return R


def show(R, P):
    c = lambda x: f'[{x[0]:.0f}, {x[1]:.0f}]'; v = lambda x: 'UNDECIDED' if x is None else 'PASS' if x else 'fail'; NL = len(R['curve'])
    print('\n% of pairs fixed, by layer (0 to 25)')
    for d in ('same', 'good', 'bad', 'unrelated'):
        print(f'  {d:10s}', ' '.join(f'{fixed(P, d, l):3.0f}' for l in range(NL)))
    print('  effect    ', ' '.join(f"{x['effect']:3.0f}" for x in R['curve'])); print('  lower end ', ' '.join(f"{x['ci'][0]:3.0f}" for x in R['curve']))
    print(f"\nGATE {'met' if R['gate'] else 'NOT MET'}: {R['pairs']} pairs")
    print('by kind (pairs, effect at 14, effect at 6):', {k: (n, round(a), round(b)) for k, (n, a, b) in R['by_kind'].items()})
    print(f"TEST 1 it holds, layer 14: good {fixed(P, 'good', LAYER):.0f}% bad {fixed(P, 'bad', LAYER):.0f}%, effect {R['t1']['effect']:.0f} {c(R['t1']['ci'])} -> {v(R['t1']['passed'])}")
    print(f"TEST 2 layer 6: good {fixed(P, 'good', EARLY):.0f}% bad {fixed(P, 'bad', EARLY):.0f}%, effect {R['t2']['effect']:.0f} {c(R['t2']['ci'])} -> {v(R['t2']['passed'])}")
    print(f"TEST 3 later is stronger: {R['t3']['difference']:.0f} {c(R['t3']['ci'])} -> {v(R['t3']['passed'])}")
    print(f"TEST 4 same across kinds: {R['t4']['below']} of {R['t4']['kinds']} kinds below 10 -> {v(R['t4']['passed'])}")
    print(f"TEST 5 full answers: same {R['t5']['same']:.0f}% good {R['t5']['good']:.0f}% bad {R['t5']['bad']:.0f}%, effect {R['t5']['effect']:.0f} {c(R['t5']['ci'])} -> {v(R['t5']['passed'])}")
    print(f"TEST 6 we can see it coming: {R['t6']['share']:.0f}% {c(R['t6']['ci'])} of {R['t6']['n']} -> {v(R['t6']['passed'])}", flush=True)
