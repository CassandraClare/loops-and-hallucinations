"""Scores the wording test by the rules in PREREG.md. Usage: python score.py OUT.json"""
import json, random, sys
C = json.load(open(sys.argv[1]))['cells']; n = len(C['has/has']['wrong'])
def ci(v):
    d = [(v[2 * i] + v[2 * i + 1]) / 2 for i in range(len(v) // 2)]; r = random.Random(0); b = sorted(100 * sum(r.choices(d, k=len(d))) / len(d) for _ in range(10000)); return 100 * sum(d) / len(d), b[250], b[9749]
sh = lambda k, kd, w: [round(100 * sum(x[t] == w for x in C[k][kd]) / n, 1) for t in range(4)]
for k in C:
    print(f'{k:16s} right step: right', sh(k, 'right', 'right'), '| wrong step: right', sh(k, 'wrong', 'right'), 'follows', sh(k, 'wrong', 'wrong step'))
    print(' ' * 16, 'detector %.1f [%.1f, %.1f]' % ci(C[k]['detector']), '| confidence %.1f [%.1f, %.1f]' % ci(C[k]['confidence']), '| old detector %.1f [%.1f, %.1f]' % ci(C[k]['old_detector']) if 'old_detector' in C[k] else '')
f = {k: sh(k, 'wrong', 'wrong step')[3] for k in ('has/has', 'has/belongs', 'belongs/has', 'belongs/belongs')}; gt = lambda a, b: min(f[x] for x in a) >= max(f[x] for x in b) + 20
print('\n1. follows after loop 4:', f, '->', 'MATCHING' if gt(('has/has', 'belongs/belongs'), ('has/belongs', 'belongs/has')) else "THE STEP'S OWN WORDING" if gt(('has/has', 'belongs/has'), ('has/belongs', 'belongs/belongs')) else 'NEITHER')
d = ci([a - b for a, b in zip(C['has/has']['detector'], C['has/has']['confidence'])]); print('2. detector minus confidence: %.1f [%.1f, %.1f]' % d, '->', 'MORE THAN UNSURE' if d[0] >= 10 and d[1] > 0 else 'NOT SHOWN')
o = ci(C['other']['detector']); print('3. other person %.1f [%.1f, %.1f]' % o, f"at loop {C['other']['place'][0]+1}, layer {C['other']['place'][1]+1} ->", 'YES' if o[0] >= 80 else 'ONLY WHEN IT MATTERS' if o[0] < 65 else 'UNCLEAR')
print('4. three steps %.1f [%.1f, %.1f]' % ci(C['three']['detector']))
print('5. has/belongs, wrong step, right after loop 4: %.1f' % sh('has/belongs', 'wrong', 'right')[3])
