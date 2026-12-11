"""Scores the noticing test by the rules in PREREG.md. Usage: python score.py OUT.json"""
import json, random, sys
R = json.load(open(sys.argv[1])); TE = len(R['answers']['usual_wrong'])
def ci(v):
    d = [(v[2 * i] + v[2 * i + 1]) / 2 for i in range(len(v) // 2)]; r = random.Random(0); b = sorted(100 * sum(r.choices(d, k=len(d))) / len(d) for _ in range(10000)); return 100 * sum(d) / len(d), b[250], b[9749]
u, n = ci(R['usual']), ci(R['new']); fol = {k: 100 * sum(x[3] == 'wrong step' for x in R['answers'][k + '_wrong']) / TE for k in ('usual', 'new')}
print(f"best place: loop {R['best'][0]+1}, layer {R['best'][1]+1} of 24; {TE} test questions")
print('detector, usual wording %.1f [%.1f, %.1f]; new wording %.1f [%.1f, %.1f]; shuffled labels %.1f' % (*u, *n, 100 * R['shuffled']))
for t, x in enumerate(R['loops']): print(f"  loop {t+1}: layer {x['layer']+1:2d}, usual {100*x['usual']:.1f}, new {100*x['new']:.1f}")
for k, v in R['answers'].items(): print(f'{k:12s}', {w: [round(100 * sum(x[t] == w for x in v) / TE, 1) for t in range(4)] for w in ('right', 'wrong step', 'other')})
print('\nverdict:', 'NOTICES BUT FOLLOWS' if u[0] >= 80 and n[0] >= 70 and min(fol.values()) >= 80 else 'DOES NOT NOTICE' if u[0] < 65 else 'UNCLEAR', '| follows after loop 4: usual %.1f, new %.1f' % (fol['usual'], fol['new']))
print('1. usual %.1f   2. new %.1f   3. loop 4 minus loop 1: %.1f   4. new wording follows: %.1f' % (u[0], n[0], 100 * (R['loops'][3]['usual'] - R['loops'][0]['usual']), fol['new']))
