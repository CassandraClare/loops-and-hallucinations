"""Scores the reversal test by the rules in PREREG.md. Usage: python score.py OUT.json"""
import json, random, sys
R = {k: v['rows'] for k, v in json.load(open(sys.argv[1])).items()}; N = len(next(iter(R.values())))
acc = lambda key, loop, what='right': 100 * sum(x[loop - 1] == what for x in R[key]) / N
ok = lambda key, i, loop: R[key][i][loop - 1] == 'right'
def ci(f):
    d = [f(i) for i in range(N)]; r = random.Random(0); b = sorted(100 * sum(r.choices(d, k=N)) / N for _ in range(10000)); return 100 * sum(d) / N, b[250], b[9749]
for k in R: print(f'{k:17s} right', ' '.join(f'{acc(k,q):5.1f}' for q in range(1, 9)), '| wrong step', ' '.join(f"{acc(k,q,'wrong step'):5.1f}" for q in range(1, 9)))
W, T, G, H = 'warned wrong 2/1', 'twice wrong 2/1', 'twice right 2/1', 'right 3/0'
fall = lambda k: lambda i: ok(k, i, 4) - ok(k, i, 8)
a = ci(fall(W)); b = ci(lambda i: fall(W)(i) - fall(H)(i))
print('\n1. warned wrong loses %.1f [%.1f, %.1f]; more than right 3/0 by %.1f [%.1f, %.1f]' % (*a, *b), '->', 'THE FALL IS REAL' if a[0] >= 20 and a[1] > 0 and b[0] >= 10 and b[1] > 0 else 'NOT SHOWN')
print('2. after loop 4: twice wrong %.1f, twice right %.1f' % (acc(T, 4), acc(G, 4)), '->', 'REAL CHECKING' if acc(T, 4) >= 70 and acc(G, 4) >= 85 else 'NOT SHOWN')
c = ci(lambda i: ok(T, i, 4) - ok(W, i, 4)); print('3. twice wrong minus warned wrong after loop 4: %.1f [%.1f, %.1f]' % c, '->', 'SHOWING MORE FIXES MORE' if c[0] >= 20 and c[1] > 0 else 'NOT SHOWN')
print('4. twice wrong loses %.1f from loop 4 to 8' % ci(fall(T))[0])
