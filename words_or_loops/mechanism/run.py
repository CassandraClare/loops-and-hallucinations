"""Why are box-first mistakes undone? Freeze the last position's attention queries, or every position's keys and values,
at their loop-2 values in loops 3-4. See PREREG.md. Usage: python run.py MODEL_FOLDER OUT.json [N] [SEED]"""
import importlib.util, json, os, random, sys, time, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..'))
import items as I
_s = importlib.util.spec_from_file_location('compare_run', os.path.join(H, '..', 'compare', 'run.py')); C = importlib.util.module_from_spec(_s); _s.loader.exec_module(C)
O = C.O
WORD = ['name has', 'name owns', 'box belongs', 'box owned']
CELLS = [(w, 'wrong') for w in WORD] + [('name has', 'right'), ('box belongs', 'right'), ('none', 'right')]
CONDS = {'plain': None, 'q': {'q': 1}, 'kv': {'kv': 1}}   # loops count from 0: 1 = loop 2


def letters(p, it, w, enc_off):
    """Token positions of the true fact's box letter and the wrong step's box letter in the test question."""
    a, own, wb = it['a'], it['own'], it['wrong_box']; start = p.rindex(O.HEAD)
    true_line = f'{a} has box {own[a]}.'; tl = p.index(true_line, start) + len(true_line) - 2
    ans = p.rindex('Answer:'); wl = p.lower().index(f'box {wb.lower()}', ans) + 4
    assert p[tl] == own[a] and p[wl] == wb
    off = enc_off; pos = lambda c: next(j for j, (x, y) in enumerate(off) if x <= c < y)
    return pos(tl), pos(wl)


if __name__ == '__main__':
    from tokenizers import Tokenizer
    from ouro_lite import Ouro
    F, out = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 200; seed = int(sys.argv[4]) if len(sys.argv) > 4 else 18121
    dev = 'cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu'; m = Ouro(F, dev); m.n_loops = 4; T = 4
    tok = Tokenizer.from_file(F + '/tokenizer.json'); t0 = time.time()
    cid = [tok.encode(' ' + c, add_special_tokens=False).ids for c in I.COLOURS]; assert all(len(x) == 1 for x in cid); cid = [x[0] for x in cid]
    r = random.Random(seed); sets = [[O.X.make(r) for _ in range(3)] for _ in range(N)]; res = json.load(open(out)) if os.path.exists(out) else {}
    for cond, fz in CONDS.items():
        for w, kind in CELLS:
            key = f'{cond} | {w} | {kind}'
            if key in res: continue
            rows, att, ps, groups = [None] * N, [None] * N, [], {}
            for j, s in enumerate(sets):
                t, good, bad = C.prompt(s, w, kind); e = tok.encode(t, add_special_tokens=False)
                lp = letters(t, s[2], w, e.offsets) if (kind == 'wrong' and cond == 'plain') else None
                ps.append((e.ids, good, bad, list(s[2]['col'].values()), lp)); groups.setdefault(len(e.ids), []).append(j)
            for js in groups.values():
                for i in range(0, len(js), 10):
                    jj = js[i:i + 10]; get = ps[jj[0]][4] is not None
                    sc, sv, _ = m.run(torch.tensor([ps[j][0] for j in jj]), read=cid, freeze=fz, attn=get)
                    for z, j in enumerate(jj):
                        _, good, bad, four, lp = ps[j]; pick = [max(four, key=lambda c: float(sc[q, z, I.COLOURS.index(c)])) for q in range(T)]
                        rows[j] = ['right' if c == good else 'wrong step' if c == bad else 'other' for c in pick]
                        if get: att[j] = [[[round(float(sv['attn'][q, L, z, p]), 5) for p in lp] for L in range(m.n_layers)] for q in range(T)]
            res[key] = rows
            if any(a is not None for a in att): res[key + ' | attn'] = att
            json.dump(res, open(out + '.tmp', 'w')); os.replace(out + '.tmp', out)
            print(f'{key:30s} right', ' '.join(f"{100*sum(x[q] == 'right' for x in rows)/N:.0f}" for q in range(T)), '| follows', ' '.join(f"{100*sum(x[q] == 'wrong step' for x in rows)/N:.0f}" for q in range(T)), f'{time.time()-t0:.0f}s', flush=True)
