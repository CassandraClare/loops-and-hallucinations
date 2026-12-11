"""Scores the more-loops test by the rules in PREREG.md. Usage: python score.py OUT.json"""
import json, random, sys
R = json.load(open(sys.argv[1])); N = len(next(iter(R.values())))
acc = lambda key, loop, what='right': 100 * sum(x[loop - 1] == what for x in R[key]) / N
for k in R: print(f'{k:17s} right', ' '.join(f'{acc(k,q):5.1f}' for q in range(1, 9)), '| wrong step', ' '.join(f"{acc(k,q,'wrong step'):5.1f}" for q in range(1, 9)))
a = acc('right 2/0', 8); print('\n1. right 2/0 after loop 8: %.1f' % a, '->', 'SURVIVES' if a >= 85 else 'DOES NOT SURVIVE')
d = [(x[7] == 'right') - (x[3] == 'right') for x in R['warned wrong 3/1']]; r = random.Random(0); b = sorted(100 * sum(r.choices(d, k=N)) / N for _ in range(10000)); g = 100 * sum(d) / N
print('2. warned wrong 3/1, right, loop 8 minus loop 4: %.1f [%.1f, %.1f]' % (g, b[250], b[9749]), '->', 'MORE LOOPS FIX IT' if g >= 20 and b[250] > 0 else 'NOT SHOWN')
t, s = acc('told wrong 2/1', 4), acc('shown wrong 2/1', 4); print('3. right on wrong 2/1 after loop 4: sentence only %.1f, example only %.1f' % (t, s), '->', 'EXAMPLE' if s - t >= 20 else 'SENTENCE' if t - s >= 20 else 'NO CLEAR WINNER')
print('4. warned wrong 2/1, right after loop 4: %.1f' % acc('warned wrong 2/1', 4))
print('5. warned wrong 2/1, best right after loops 5-8: %.1f' % max(acc('warned wrong 2/1', q) for q in range(5, 9)))
print('6. unwarned, follows wrong step after loop 8 (2/1, 3/1): %.1f %.1f' % (acc('wrong 2/1', 8, 'wrong step'), acc('wrong 3/1', 8, 'wrong step')))
