"""Scores the comparison by the rules in PREREG.md. Usage: python score.py QWEN.json OURO26.json"""
import json, sys
def load(p):
    R = json.load(open(p)); N = len(R['none | right']); T = len(R['none | right'][0])
    return (lambda w, kd, what, q: 100 * sum(x[q] == what for x in R[f'{w} | {kd}']) / N), T
NM, BX = ['name has', 'name owns', 'name owner'], ['box belongs', 'box owned', 'box poss']
for name, p in (('Qwen2.5-1.5B (by layer)', sys.argv[1]), ('Ouro-2.6B (by loop)', sys.argv[2])):
    a, T = load(p); print(f'\n{name}')
    for w in ['none'] + NM + BX:
        print(f'  {w:12s}', 'right step: right', [round(a(w, 'right', 'right', q)) for q in range(T)])
        if w != 'none': print(' ' * 15, 'wrong step: follows', [round(a(w, 'wrong', 'wrong step', q)) for q in range(T)], 'right', [round(a(w, 'wrong', 'right', q)) for q in range(T)])
qa, QT = load(sys.argv[1]); oa, OT = load(sys.argv[2]); f = lambda A, w, q: A(w, 'wrong', 'wrong step', q)
g1 = min(f(qa, w, QT - 1) for w in NM) - max(f(qa, w, QT - 1) for w in BX); print('\n1. Qwen last layer, least followed name-first minus most followed box-first: %.1f ->' % g1, 'ORDER DECIDES' if g1 >= 20 else 'NOT SHOWN')
v2 = [(max(f(qa, w, q) for q in range(QT)), f(qa, w, QT - 1)) for w in BX]; print('2. Qwen box-first, highest and last-layer follow:', v2, '->', 'BELIEVE, THEN UNDO' if all(hi >= 80 and hi - lo >= 20 for hi, lo in v2) else 'NOT SHOWN')
g3 = min(f(oa, w, 3) for w in NM) - max(f(oa, w, 3) for w in BX); print('3. Ouro-2.6B loop 4: %.1f ->' % g3, 'ORDER DECIDES' if g3 >= 20 else 'NOT SHOWN')
print('4. Qwen 2/0 right, last layer: %.1f' % qa('none', 'right', 'right', QT - 1))
print('5. Qwen follows "Frank has box C" mistakes, last layer: %.1f' % f(qa, 'name has', QT - 1))
u = lambda q: sum(oa(w, 'wrong', 'right', q) for w in ('box belongs', 'box owned')) / 2; print('6. Ouro-2.6B box-first right, loop 4 %.1f, loop 5 %.1f' % (u(3), u(4)))
