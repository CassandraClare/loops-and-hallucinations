"""Scores the word-order test by the rules in PREREG.md. Usage: python score.py OUT.json"""
import json, sys
R = {k: v['rows'] for k, v in json.load(open(sys.argv[1])).items()}; W = sorted({k.split(' | ')[0] for k in R}, key=lambda w: w.startswith('box')); N = len(R[W[0] + ' | right'])
acc = lambda w, kd, what, loop: 100 * sum(x[loop - 1] == what for x in R[f'{w} | {kd}']) / N
for w in W: print(f'{w:12s}', 'right step: right', [acc(w, 'right', 'right', q) for q in range(1, 5)], '| wrong step: follows', [acc(w, 'wrong', 'wrong step', q) for q in range(1, 5)], 'right', [acc(w, 'wrong', 'right', q) for q in range(1, 5)])
nm, bx = ([w for w in W if w.startswith(p)] for p in ('name', 'box')); a, b = min(acc(w, 'wrong', 'wrong step', 4) for w in nm), max(acc(w, 'wrong', 'wrong step', 4) for w in bx)
print('\n1. least followed name-first %.1f, most followed box-first %.1f ->' % (a, b), 'ORDER DECIDES' if a - b >= 20 else 'NOT SHOWN')
up = [acc(w, 'wrong', 'right', 4) - acc(w, 'wrong', 'right', 2) for w in bx]; print('2. box-first, right, loop 4 minus loop 2:', [round(x, 1) for x in up], '->', 'LATER LOOPS UNDO IT' if min(up) >= 20 else 'NOT SHOWN')
print('3. lowest right step after loop 4: %.1f' % min(acc(w, 'right', 'right', 4) for w in W))
