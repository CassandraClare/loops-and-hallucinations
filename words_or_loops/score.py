"""Scores the words-or-loops test by the rules fixed in PREREG.md. Standard library only. Usage: python score.py DIR"""
import json, os, random, sys
D = sys.argv[1]; B = sys.argv[2] if len(sys.argv) > 2 else ''  # 'b' scores the backup
load = lambda n: json.load(open(f'{D}/{n}.json')) if os.path.exists(f'{D}/{n}.json') else None
WHO = ('facts', 'loops', 'words', 'spare', 'twin'); pct = lambda x: f'{100*x:.1f}'


def boot(rows, stat, n=10000, seed=0):
    r = random.Random(seed); v = []
    for _ in range(n):
        x = stat(r.choices(rows, k=len(rows)))
        if x is not None: v.append(x)
    v.sort(); return v[int(.025 * len(v))], v[int(.975 * len(v)) - 1]
def show(rows, stat, n=10000):
    a, b = boot(rows, stat, n); return f'{pct(stat(rows))} [{pct(a)}, {pct(b)}]'
mean = lambda v: sum(v) / len(v)
share = lambda rows, f, w: mean([f(r) == w for r in rows])


s = load('step1')
if s:
    print(f'STEP 1 (n={len(s)})')
    for k in ('two', 'two8', 'person', 'box'): print(f'  {k:7s} right after loops 1-4:', ' '.join(pct(mean([r[k][t] for r in s])) for t in range(4)))
    gain = lambda k: (lambda rows: mean([r[k][2] - r[k][0] for r in rows])); g = gain('two')
    extra = lambda rows: g(rows) - max(gain('person')(rows), gain('box')(rows))
    ci = boot(s, g); print('  gain loop 1 to 3:', show(s, g), '| minus the larger one-step gain:', show(s, extra))
    print('  GO' if g(s) >= .10 and ci[0] > 0 and extra(s) >= .10 else '  STOP')

s = load('step2' + B)
if s:
    ok = [r for r in s if r['own_ok'] and r['twin_ok'] and r['letter_ok']]; print(f'STEP 2 choice (Set B, kept {len(ok)} of {len(s)})')
    t = {k: share(ok, lambda r: r['swap'][k], 'loops') for k in ok[0]['swap']}; best = sorted(t, key=t.get, reverse=True)
    for k in best[:8]: print(f'  layer {int(k.split(",")[0])+1}, loops {int(k.split(",")[1])+1}-{int(k.split(",")[2])+1}:', ' '.join(f'{w} {pct(share(ok, lambda r: r["swap"][k], w))}' for w in WHO))
    one, held = max(v for k, v in t.items() if k.split(',')[1] == k.split(',')[2]), max((v for k, v in t.items() if k.split(',')[1] != k.split(',')[2]), default=0)
    print(f'  best one-loop swap {pct(one)}, best held swap {pct(held)}'); print('  SITE', best[0])

s = load('confirm' + B)
if s:
    ok = [r for r in s if r['own_ok'] and r['twin_ok'] and r['letter_ok']]; print(f'STEP 2 confirm (Set C, kept {len(ok)} of {len(s)}; filler right {pct(mean([r["own_ok"] for r in s]))}, right letter {pct(mean([r["letter_ok"] for r in s]))})')
    for k in [k for k in ('own', 'twin', 'shuffled', 'samebox', 'question', 'aligned') if k in s[0]]: print(f'  {k:9s}', ' '.join(f'{w} {pct(share(ok, lambda r: r[k][3], w))}' for w in WHO), '| by loop, loops share:', ' '.join(pct(share(ok, lambda r: r[k][t], 'loops')) for t in range(4)))
    L, S = share(ok, lambda r: r['twin'][3], 'loops'), share(ok, lambda r: r['shuffled'][3], 'loops'); print('  loops share', show(ok, lambda x: share(x, lambda r: r['twin'][3], 'loops')))
    print('  STOP (too few)' if len(ok) < 300 else '  STOP' if L < .35 or S > .25 else '  GO, weak swap' if L < .5 else '  GO')

s = load('step3' + B)
if s:
    ok = [r for r in s if r['own_ok'] and r['twin_ok'] and r['letter_ok']]
    ARMS = [('1 filler', 'plain_filler'), ('2 filler + swap', 'swap_filler'), ('3 right words', 'plain_right'), ('4 edited words', 'plain_edited'), ('5 right + swap', 'swap_right'), ('6 CLASH', 'swap_edited'), ('7 both same', 'swap_same')] + ([('8 facts say it', 'plain_wordscene'), ('9 facts + swap', 'swap_wordscene')] if 'swap_wordscene' in s[0] else [])
    for title, rows in ((f'kept {len(ok)}', ok), (f'all {len(s)}', s)):
        print('STEP 3,', title)
        for n, k in ARMS: print(f'  {n:16s}', ' '.join(f'{w} {pct(share(rows, lambda r: r[k][3], w))}' for w in WHO), '| words share after loops 2-4:', ' '.join(pct(share(rows, lambda r: r[k][t], 'words')) for t in (1, 2, 3)))
        sh = lambda x, k, w: share(x, lambda r: r[k][3], w)
        def keep(x): a, b = sh(x, 'plain_edited', 'words'), sh(x, 'swap_filler', 'loops'); return (sh(x, 'swap_edited', 'words') / a, sh(x, 'swap_edited', 'loops') / b) if a and b else None
        W, L = keep(rows); ci = boot(rows, lambda x: (lambda k: k and k[0] - k[1])(keep(x)), 5000)
        v = 'WORDS IGNORED' if sh(rows, 'plain_edited', 'words') < .25 else 'WORDS LEAD' if W >= .8 and L <= .5 and ci[0] > 0 else 'LOOPS LEAD' if L >= .8 and W <= .5 and ci[1] < 0 else 'SHARED'
        print(f'  words keep {pct(W)}, loops keep {pct(L)}, difference [{pct(ci[0])}, {pct(ci[1])}] -> {v}', '' if sh(rows, 'plain_right', 'facts') >= .8 else '(FAILED: arm 3 under 80%)')
        print('  box the model writes after a swap:', {w: pct(mean([r['writes'] == w for r in rows])) for w in WHO[:4]}, '| top word is a colour:', {k: pct(mean([r['top_is_colour'][k] for r in rows])) for k in rows[0]['top_is_colour']})
