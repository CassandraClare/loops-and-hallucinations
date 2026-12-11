"""Does the model notice a wrong step? See PREREG.md. Usage: python run.py MODEL_FOLDER OUT.json [TRAIN] [PICK] [TEST] [SEED]"""
import importlib.util, json, os, random, sys, time, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..'))
import items as I
_s = importlib.util.spec_from_file_location('exchange_run', os.path.join(H, '..', 'exchange', 'run.py')); X = importlib.util.module_from_spec(_s); _s.loader.exec_module(X)
HEAD = 'Use only the facts in this scenario.'; LAM = 0.1


def prompt(s, kind, new=False):
    """Two right examples, then a question whose written step is right or wrong. new: reword every written step."""
    def b(it, kd):
        t, good, bad = X.build(it, kd, 2, 1)
        if new:
            x = it['own'][it['a']] if kd == 'right' else it['wrong_box']; old = f"Answer: {it['a']} has box {x}."; assert old in t; t = t.replace(old, f"Answer: Box {x} belongs to {it['a']}.")
        return t, good, bad
    ex = [b(x, 'right') for x in s[:2]]; t, good, bad = b(s[2], kind)
    return ''.join(f'{HEAD}\n\n{p} {c}.\n\n' for p, c, _ in ex) + f'{HEAD}\n\n{t}', good, bad


def fit(A, y):
    """Ridge on standardised features. A: (n, d), y: +1 / -1. Returns a function giving scores."""
    A = A.float(); mu, sd = A.mean(0), A.std(0) + 1e-6; Z = (A - mu) / sd; d = Z.shape[1]
    a = torch.linalg.solve(Z @ Z.T / d + LAM * torch.eye(len(Z)), y); w = Z.T @ a / d
    return lambda B: ((B.float() - mu) / sd) @ w


def test():
    r = random.Random(4)
    for _ in range(300):
        s = [X.make(r) for _ in range(3)]
        for new in (False, True):
            a, b = prompt(s, 'right', new), prompt(s, 'wrong', new); d = [i for i, (x, y) in enumerate(zip(a[0], b[0])) if x != y]
            assert len(a[0]) == len(b[0]) and len(d) == 1 and a[0][d[0]] in 'ABCD' and a[1] == b[1] != b[2] and a[0].count(' belongs to ') == (3 if new else 0)
    g = torch.Generator().manual_seed(0); A = torch.randn(200, 50, generator=g); y = torch.where(A[:, 3] > 0, 1., -1.); f = fit(A[:150], y[:150]); assert ((f(A[150:]) > 0) == (y[150:] > 0)).float().mean() > .8


test()
if __name__ == '__main__':
    from tokenizers import Tokenizer
    from ouro_lite import Ouro
    F, out = sys.argv[1], sys.argv[2]; TR, PK, TE, seed = (int(sys.argv[i]) if len(sys.argv) > i else v for i, v in ((3, 300), (4, 100), (5, 200), (6, 9190)))
    dev = 'cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu'
    tok = Tokenizer.from_file(F + '/tokenizer.json'); enc = lambda s: tok.encode(s, add_special_tokens=False).ids; m = Ouro(F, dev); t0 = time.time(); L, D = m.n_layers, m.cfg['hidden_size']; T = m.n_loops
    cid = [enc(' ' + c) for c in I.COLOURS]; assert all(len(x) == 1 for x in cid); cid = [x[0] for x in cid]
    r = random.Random(seed); N = TR + PK + TE; sets = [[X.make(r) for _ in range(3)] for _ in range(N)]; want = {(t, l) for t in range(T) for l in range(L)}

    def read(qs, new):
        """Hidden states at the last word, (prompts, loops, layers, dim), and the answers; right then wrong version of each question."""
        ps = [(enc(t), good, bad, list(sets[q][2]['col'].values())) for q in qs for kd in ('right', 'wrong') for t, good, bad in [prompt(sets[q], kd, new)]]
        hs, ans, groups = torch.empty(len(ps), T, L, D, dtype=torch.float16), [None] * len(ps), {}
        for j, x in enumerate(ps): groups.setdefault(len(x[0]), []).append(j)
        for js in groups.values():
            for i in range(0, len(js), 20):
                jj = js[i:i + 20]; s, sv, _ = m.run(torch.tensor([ps[j][0] for j in jj]), read=cid, save=(want, [-1]))
                for (t, l), v in sv.items(): hs[jj, t, l] = v[:, 0].float().cpu().half()
                for z, j in enumerate(jj):
                    _, good, bad, four = ps[j]; pick = [max(four, key=lambda c: float(s[q, z, I.COLOURS.index(c)])) for q in range(T)]
                    ans[j] = ['right' if c == good else 'wrong step' if c == bad else 'other' for c in pick]
        assert bool(hs.isfinite().all()); print(f'read {len(ps)} prompts, {time.time()-t0:.0f}s', flush=True); return hs, ans

    lab = lambda n: torch.tensor([1., -1.] * n)
    hA, aA = read(range(TR), False); hP, aP = read(range(TR, TR + PK), False); hT, aT = read(range(TR + PK, N), False); hN, aN = read(range(TR + PK, N), True)
    hB = torch.cat([hA, hP]); acc = lambda f, h, n: ((f(h) > 0) == (lab(n) > 0)).float()
    pick = {(t, l): float(acc(fit(hA[:, t, l], lab(TR)), hP[:, t, l], PK).mean()) for t in range(T) for l in range(L)}; best = max(pick, key=pick.get)
    sh = random.Random(1); ys = torch.tensor([v for _ in range(TR + PK) for v in sh.choice(([1., -1.], [-1., 1.]))])
    res = dict(pick={f'{t},{l}': v for (t, l), v in pick.items()}, best=best, loops=[])
    f = fit(hB[:, best[0], best[1]], lab(TR + PK)); res['usual'] = acc(f, hT[:, best[0], best[1]], TE).tolist(); res['new'] = acc(f, hN[:, best[0], best[1]], TE).tolist()
    res['shuffled'] = float(acc(fit(hB[:, best[0], best[1]], ys), hT[:, best[0], best[1]], TE).mean())
    for t in range(T):
        l = max(range(L), key=lambda l: pick[(t, l)]); f = fit(hB[:, t, l], lab(TR + PK)); res['loops'].append(dict(layer=l, usual=float(acc(f, hT[:, t, l], TE).mean()), new=float(acc(f, hN[:, t, l], TE).mean())))
    res['answers'] = dict(usual_right=aT[::2], usual_wrong=aT[1::2], new_right=aN[::2], new_wrong=aN[1::2]); json.dump(res, open(out, 'w'))
