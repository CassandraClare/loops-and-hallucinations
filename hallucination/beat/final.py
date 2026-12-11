"""The sealed test (PREREG.md, section 7). Opened once, after this file was committed.
  python final.py --rehearse   old questions only: trains on half the facts, tests on the other half
  python final.py              the real thing
Needs torch, and ../data/hallucination_beat/results. Run with PYTHONPATH=.:../inside"""
import json, random, sys
import torch
import combine as c
D, FINAL, KNOWN, B = '../data/hallucination_beat/results/', 'mix: everything', 'mix: known signals', 2000; torch.manual_seed(0); rehearse = '--rehearse' in sys.argv
old = json.load(open(D + 'old.json', encoding='utf8'))
if rehearse:
    ids = sorted({r['id'] for r in old}); random.Random('rehearse').shuffle(ids); a = set(ids[::2]); new = [r for r in old if r['id'] not in a]; old = [r for r in old if r['id'] in a]
else:
    new = json.load(open(D + 'sealed.json', encoding='utf8'))
assert not {r['id'] for r in old} & {r['id'] for r in new}
for r in old + new:
    r.setdefault('back_other', [r['back']])   # a kind with only one name has nothing to compare with


def learn(names):
    """logistic regression on the old questions (every kind, and right and wrong, count the same), used on the new ones"""
    x, z = [torch.tensor([s[n] for n in names]).T for s in (std_old, std_new)]; t = torch.tensor([float(r['right']) for r in old]); w = torch.zeros(len(old))
    for k in {r['kind'] for r in old}:
        for v in (0, 1):
            idx = [i for i, r in enumerate(old) if r['kind'] == k and r['right'] == v]; w[idx] = 1 / len(idx)
    w /= w.sum(); a = torch.zeros(len(names), requires_grad=True); b = torch.zeros(1, requires_grad=True); opt = torch.optim.LBFGS([a, b], max_iter=200, line_search_fn='strong_wolfe')

    def loss():
        opt.zero_grad(); l = (w * torch.nn.functional.binary_cross_entropy_with_logits(x @ a + b, t, reduction='none')).sum() + .01 * (a ** 2).sum(); l.backward(); return l
    opt.step(loss); return (z @ a + b).detach().tolist()


_, std_old = c.signals(old); raw, std_new = c.signals(new); kinds, count = c.kinds_used(new); print('REHEARSAL, old questions only' if rehearse else 'SEALED QUESTIONS'); print('(right, wrong) by kind:', count, '| scored:', kinds)
if len(kinds) < 3:
    print('UNDECIDED: fewer than 3 kinds can be scored')
col = dict(raw); col.update({n: learn(m) for n, m in c.MIXES.items()}); T = c.table(new, col); BASE = list(c.base(new[0])); best = max(BASE, key=lambda n: T[n][0])
for n, (a, b) in sorted(T.items(), key=lambda z: -z[1][0]):
    print(f"  {a:.3f} | {b:3.0f}%  {n}{'   <- FINAL DETECTOR' if n == FINAL else '   <- best baseline' if n == best else '   (baseline)' if n in BASE else ''}")
(g, ci), (h, cj) = c.gain(new, col[FINAL], col[best], B=B), c.gain(new, col[FINAL], col[KNOWN], B=B)
print(f"MAIN TEST final detector minus best baseline ({best}): {g:+.3f} [{ci[0]:+.3f}, {ci[1]:+.3f}] -> {'WIN' if g >= .02 and ci[0] > 0 else 'no win'}")
print(f"SECOND TEST final detector minus the mix of known signals: {h:+.3f} [{cj[0]:+.3f}, {cj[1]:+.3f}] -> {'PASS' if cj[0] > 0 else 'fail'}")
for k in kinds:
    i = [n for n, r in enumerate(new) if r['kind'] == k]; S = c.table([new[n] for n in i], {n: [col[n][m] for m in i] for n in (FINAL, KNOWN, best)}); print(f'  {k:13s}', {n: f'{a:.2f}' for n, (a, _) in S.items()})
