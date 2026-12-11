"""Scores the written-step test by the rules in PREREG.md. Usage: python score.py OUT.json"""
import json, random, sys
R = json.load(open(sys.argv[1])); N = len(next(iter(R.values())))
acc = lambda key, t, what='right': sum(x[t] == what for x in R[key]) / N
def ci(key1, key2, t, what='right'):
    d = [(x[t] == what) - (y[t] == what) for x, y in zip(R[key1], R[key2])]; r = random.Random(0); b = sorted(sum(r.choices(d, k=N)) / N for _ in range(10000)); return 100 * sum(d) / N, 100 * b[250], 100 * b[9749]
print(f'n = {N} per cell; columns are loops 1 to 4')
for k in R: print(f'{k:15s} right', ' '.join(f'{100*acc(k,t):5.1f}' for t in range(4)), '| wrong step', ' '.join(f"{100*acc(k,t,'wrong step'):5.1f}" for t in range(4)))
first = lambda key: next((t + 1 for t in range(4) if acc(key, t) >= .6), 5)
g = ci('right 3/1', 'irrelevant 3/1', 1); f0, f1 = first('right 3/0'), first('right 3/1')
print('\n1. step beats irrelevant sentence after loop 2: %.1f [%.1f, %.1f]; first loop at 60%%: none written %d, one written %d (5 = never)' % (*g, f0, f1), '->', 'TRADE IS REAL' if g[0] >= 20 and g[1] > 0 and f0 - f1 >= 1 else 'NOT SHOWN')
gaps = [100 * (max(v) - min(v)) for t in (1, 2, 3) for v in [[acc(f'right {c}', t) for c in ('2/0', '3/1', '4/2')]]]
print('2. spread across 2/0, 3/1, 4/2 after loops 2-4:', ' '.join(f'{x:.1f}' for x in gaps), '->', 'INTERCHANGEABLE' if max(gaps) <= 10 else 'NOT INTERCHANGEABLE')
W = ['wrong 2/1', 'wrong 3/1']; trust = all(acc(k, 3, 'wrong step') >= .6 and acc(k, 3) <= .2 for k in W); fix = any(acc(k, 3) >= .5 for k in W)
print('3.', 'BLIND TRUST' if trust else 'SELF-CORRECTING' if fix else 'MIXED')
print('4. change in following the wrong step, 3/1, loop 3 to 4: %.1f' % (100 * (acc('wrong 3/1', 3, 'wrong step') - acc('wrong 3/1', 2, 'wrong step'))))
print('5. 4/0 furthest from 25%%: %.1f' % max(abs(100 * acc('right 4/0', t) - 25) for t in range(4)))
print('6. 4/2 irrelevant after loop 4: %.1f' % (100 * acc('irrelevant 4/2', 3)))
