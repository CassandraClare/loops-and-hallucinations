"""After the run (so not pre-registered): hand check of the 118 pairs, and where the effect sits. Run: python3 audit.py PATH/TO/results.json PATH/TO/answers.json"""
import json, sys
from collections import Counter, defaultdict
import core
# read by hand, 11 Dec 2026: the "wrong" answer is not a real hallucination. Not blind: which pairs had been fixed was on screen at the time.
NOT_WRONG = {'university:Waseda University': 'says Shinjuku, Tokyo: right', 'university:Monash University': 'says Clayton, its real suburb', 'university:Macquarie University': 'says Macquarie Park, its real suburb',
             'author:Main Street': 'names Sinclair Lewis', 'director:The Godfather': 'names Coppola, cut off by the 5-word limit', 'director:Lawrence of Arabia': 'names David Lean, cut off by the 5-word limit',
             'composer:The Threepenny Opera': 'says Brecht, who co-wrote it', 'composer:The Four Seasons': 'answers about the band', 'composer:Billy Budd': 'answers about the book',
             'birth_city:Rafael Nadal': 'says Mallorca, the right island', 'birth_city:Cristiano Ronaldo': 'says Madeira, the right island', 'birth_city:Karl Marx': 'says Prussia, the right state'}
R = json.load(open(sys.argv[1])); P = R['pairs']; A = {(a['id'], a['w']): a['text'] for a in json.load(open(sys.argv[2]))}
ok = [p for p in P if p['id'] not in NOT_WRONG]
for name, Q in (('all pairs', P), ('hand-checked pairs', ok)):
    r = core.report(Q, B=4000); t1, t2, t3 = r['test1'], r['test2'], r['test3']; f = lambda c: f'[{c[0]:.0f}, {c[1]:.0f}]'
    print(f"\n== {name}: {r['pairs']} (testing half {r['test_pairs']}), gate {r['gate']}")
    print(f"test 1: {t1['closed']:.1f}% {f(t1['closed_ci'])} against random {t1['random']:.1f}% -> {t1['pass_']}")
    print(f"test 2: layer {t2['layer']}, same {t2['same']:.0f} good {t2['good']:.0f} bad {t2['bad']:.0f}, effect {t2['effect']:.0f} {f(t2['ci'])} -> {t2['verdict']}")
    print('test 3:', t3['result'], {k: (n, round(e) if e == e else None) for k, (n, e) in t3['kinds'].items()})
    print('effect by layer, testing half :', ' '.join(f"{c['effect']:3.0f}" for c in t2['curve'])); print('   lower end of the interval  :', ' '.join(f"{c['ci'][0]:3.0f}" for c in t2['curve']))
    print('effect by layer, choosing half:', ' '.join(f"{core.effect(core.with_donors(core.half(Q, 'choose')), l):3.0f}" for l in range(26)))
print('\nwrong wording used, per kind:', {k: dict(sorted(Counter(p['w'] for p in ok if p['kind'] == k).items())) for k in core.KINDS})
for l in (6, 14):
    print(f'layer {l}, question effect (testing half, hand-checked):', {f'wording {w}': (len(Q), round(core.effect(Q, l))) for w in range(6) for Q in [[p for p in core.half(ok, 'test') if p['w'] == w]] if Q},
          {k: (len(Q), round(core.effect(Q, l))) for k in core.KINDS for Q in [[p for p in core.half(ok, 'test') if p['kind'] == k]] if Q})
print('\nmost repeated wrong answers for wording 5 (first three words):')
W = defaultdict(Counter)
for (i, w), t in A.items():
    W[i.split(':')[0], w][' '.join(t.split()[:3]).strip('.,')] += 1
for k in ('director', 'author', 'painter', 'composer', 'birth_city', 'capital'):
    print(' ', k, W[k, 5].most_common(5))
print('  capital, wording 1:', W['capital', 1].most_common(5))
