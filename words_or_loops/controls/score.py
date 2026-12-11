"""Scores the three checks by the rules in PREREG.md. Usage: python score.py OUT.json"""
import json, random, sys
R = json.load(open(sys.argv[1])); N = len(next(iter(R.values())))
acc = lambda key, t, what='right': 100 * sum(x[t] == what for x in R[key]) / N
for k in R: print(f'{k:17s} right', ' '.join(f'{acc(k,t):5.1f}' for t in range(4)), '| wrong step', ' '.join(f"{acc(k,t,'wrong step'):5.1f}" for t in range(4)))
d = [(x[1] == 'right') - (y[1] == 'right') for x, y in zip(R['right 3/1'], R['recap 3/1'])]; r = random.Random(0); b = sorted(100 * sum(r.choices(d, k=N)) / N for _ in range(10000)); g = 100 * sum(d) / N
print('\n1. right step beats recap after loop 2: %.1f [%.1f, %.1f]' % (g, b[250], b[9749]), '->', 'MORE THAN REPEATING' if g >= 20 and b[250] > 0 else 'REPEATING MAY EXPLAIN IT')
gaps = [max(v) - min(v) for t in (1, 2, 3) for v in [[acc(f'even {c}', t) for c in ('2/0', '3/1', '4/2')]]]
print('2. spread after loops 2-4:', ' '.join(f'{x:.1f}' for x in gaps), '->', 'LENGTH STILL COSTS' if max(gaps) > 10 else 'IT WAS THE EXTRA FACTS')
f = [acc(f'warned wrong {c}', 3, 'wrong step') for c in ('2/1', '3/1')]
print('3. warned, still follows the wrong step (2/1, 3/1): %.1f %.1f' % tuple(f), '->', 'STUBBORN TRUST' if min(f) >= 60 else 'IT WAS OUR EXAMPLES' if max(f) <= 30 else 'PARTLY OUR EXAMPLES')
print('4. warned right 3/1 after loop 4: %.1f' % acc('warned right 3/1', 3))
