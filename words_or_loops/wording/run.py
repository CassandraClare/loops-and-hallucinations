"""Why does wording decide? See PREREG.md. Usage: python run.py MODEL_FOLDER OUT.json [TRAIN] [PICK] [TEST] [SEED]"""
import importlib.util, json, os, random, re, sys, time, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..'))
import items as I
_s = importlib.util.spec_from_file_location('notice_run', os.path.join(H, '..', 'notice', 'run.py')); NT = importlib.util.module_from_spec(_s); _s.loader.exec_module(NT)
X, HEAD, fit = NT.X, NT.HEAD, NT.fit; PLACE = (2, 5)                     # loop 3, layer 6, counted from 0
reword = lambda t: re.sub(r'(\w+) has box (\w)\.', r'Box \2 belongs to \1.', t)


def one(it, kd, cell):
    """cell: 'has/belongs' and so on (facts / step), 'other' or 'three'."""
    if cell == 'three': return X.build(it, kd, 3, 1)
    if cell == 'other':
        t, good, _ = X.build(it, 'right', 2, 0); r = random.Random(str(it)); a, own = it['a'], it['own']; o = r.choice([x for x in it['p'] if x != a])
        b = own[o] if kd == 'right' else r.choice([b for b in 'ABCD' if b not in (own[o], own[a])]); return t.replace('Answer:', f'Answer: {o} has box {b}.'), good, None
    t, good, bad = X.build(it, kd, 2, 1); f, s = t.split('Question:'); fw, sw = cell.split('/')
    return (reword(f) if fw == 'belongs' else f) + 'Question:' + (reword(s) if sw == 'belongs' else s), good, bad


def prompt(s, kind, cell):
    t, good, bad = one(s[2], kind, cell)
    return ''.join(f'{HEAD}\n\n{p} {c}.\n\n' for p, c, _ in (one(x, 'right', cell) for x in s[:2])) + f'{HEAD}\n\n{t}', good, bad


def test():
    r = random.Random(5)
    for _ in range(200):
        s = [X.make(r) for _ in range(3)]
        assert prompt(s, 'wrong', 'has/has') == NT.prompt(s, 'wrong') and prompt(s, 'wrong', 'has/belongs') == NT.prompt(s, 'wrong', True)
        for cell, n in (('has/has', 0), ('has/belongs', 3), ('belongs/has', 12), ('belongs/belongs', 15), ('other', 0), ('three', 0)):
            a, b = prompt(s, 'right', cell), prompt(s, 'wrong', cell); assert a[0].count(' belongs to ') == n and a[1] == b[1] and a[0] != b[0]
            for j in (0, 1): assert f"{one(s[j], 'right', cell)[0]} {one(s[j], 'right', cell)[1]}." in b[0]
            if cell != 'three':
                d = [x for x, y in zip(a[0], b[0]) if x != y]; assert len(a[0]) == len(b[0]) and len(d) == 1
            if cell == 'other': assert s[2]['a'] not in b[0].split('Answer:')[-1].split('.')[0]


test()
if __name__ == '__main__':
    from tokenizers import Tokenizer
    from ouro_lite import Ouro
    F, out = sys.argv[1], sys.argv[2]; TR, PK, TE, seed = (int(sys.argv[i]) if len(sys.argv) > i else v for i, v in ((3, 300), (4, 100), (5, 200), (6, 10100)))
    dev = 'cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu'
    tok = Tokenizer.from_file(F + '/tokenizer.json'); enc = lambda s: tok.encode(s, add_special_tokens=False).ids; m = Ouro(F, dev); t0 = time.time(); L, D, T = m.n_layers, m.cfg['hidden_size'], m.n_loops
    cid = [enc(' ' + c) for c in I.COLOURS]; assert all(len(x) == 1 for x in cid); cid = [x[0] for x in cid]
    r = random.Random(seed); N = TR + PK + TE; sets = [[X.make(r) for _ in range(3)] for _ in range(N)]; tr, pk, te = range(TR), range(TR, TR + PK), range(TR + PK, N); every = [(t, l) for t in range(T) for l in range(L)]

    def read(qs, cell, places):
        """Last-word states (prompts, places, dim), confidence features (prompts, 12), answers, score gaps. Right then wrong version of each question."""
        ps = [(enc(t), good, bad, list(sets[q][2]['col'].values())) for q in qs for kd in ('right', 'wrong') for t, good, bad in [prompt(sets[q], kd, cell)]]
        n = len(ps); hs, cf, ans, gap, groups = torch.empty(n, len(places), D, dtype=torch.float16), torch.empty(n, 3 * T), [None] * n, [None] * n, {}
        for j, x in enumerate(ps): groups.setdefault(len(x[0]), []).append(j)
        for js in groups.values():
            for i in range(0, len(js), 20):
                jj = js[i:i + 20]; s, sv, _ = m.run(torch.tensor([ps[j][0] for j in jj]), save=(set(places), [-1])); lp = s.log_softmax(-1); ent = -(lp.exp() * lp).sum(-1)
                for q, pl in enumerate(places): hs[jj, q] = sv[pl][:, 0].float().cpu().half()
                for z, j in enumerate(jj):
                    _, good, bad, four = ps[j]; sc = [{c: float(lp[q, z, cid[I.COLOURS.index(c)]]) for c in four} for q in range(T)]; top = [sorted(x.values())[::-1] for x in sc]
                    cf[j] = torch.tensor([v for q in range(T) for v in (top[q][0] - top[q][1], top[q][0], float(ent[q, z]))])
                    ans[j] = ['right' if c == good else 'wrong step' if c == bad else 'other' for c in (max(x, key=x.get) for x in sc)]; gap[j] = [round(x[good] - x[bad], 3) for x in sc] if bad else None
        assert bool(hs.isfinite().all() and cf.isfinite().all()); print(f'{cell}: read {n} prompts, {time.time()-t0:.0f}s', flush=True); return hs, cf, ans, gap

    lab = lambda n: torch.tensor([1., -1.] * n); acc = lambda f, h: ((f(h) > 0) == (lab(len(h) // 2) > 0)).float().tolist(); res = {'cells': {}}
    hA, cA, _, _ = read(range(TR + PK), 'has/has', [PLACE]); det, conf = fit(hA[:, 0], lab(TR + PK)), fit(cA, lab(TR + PK))
    for cell in ('has/has', 'has/belongs', 'belongs/has', 'belongs/belongs', 'three'):
        h, c, a, g = read(te, cell, [PLACE]); res['cells'][cell] = dict(detector=acc(det, h[:, 0]), confidence=acc(conf, c), right=a[::2], wrong=a[1::2], gap=g[1::2]); json.dump(res, open(out, 'w'))
    hO, cO, _, _ = read(tr, 'other', every); hP, cP, _, _ = read(pk, 'other', every); hT, cT, a, _ = read(te, 'other', every)
    pick = [sum(acc(fit(hO[:, q], lab(TR)), hP[:, q])) / (2 * PK) for q in range(len(every))]; b = max(range(len(every)), key=lambda q: pick[q])
    res['cells']['other'] = dict(detector=acc(fit(torch.cat([hO[:, b], hP[:, b]]), lab(TR + PK)), hT[:, b]), confidence=acc(fit(torch.cat([cO, cP]), lab(TR + PK)), cT), old_detector=acc(det, hT[:, every.index(PLACE)]), right=a[::2], wrong=a[1::2], place=every[b]); json.dump(res, open(out, 'w'))
