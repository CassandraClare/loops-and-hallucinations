"""More than four loops. See PREREG.md. Usage: python run.py MODEL_FOLDER OUT.json [N] [SEED]"""
import importlib.util, json, os, random, sys, time, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..'))
import items as I
_s = importlib.util.spec_from_file_location('controls_run', os.path.join(H, '..', 'controls', 'run.py')); C = importlib.util.module_from_spec(_s); _s.loader.exec_module(C)
X, HEAD, WARN, LOOPS = C.X, C.HEAD, C.WARN, 8
CELLS = [('right', 2, 0), ('warned wrong', 3, 1), ('warned wrong', 2, 1), ('told wrong', 2, 1), ('shown wrong', 2, 1), ('warned right', 2, 1), ('right', 3, 0), ('wrong', 2, 1), ('wrong', 3, 1)]


def prompt(s, kind, k, w):
    if kind == 'told wrong': t, good, bad = C.prompt(s, 'wrong', k, w); return t.replace(HEAD, WARN), good, bad          # sentence only
    if kind == 'shown wrong': t, good, bad = C.prompt(s, 'warned wrong', k, w); return t.replace(WARN, HEAD), good, bad   # wrong example only
    return C.prompt(s, kind, k, w)


def test():
    r = random.Random(2)
    for _ in range(300):
        s = [X.make(r) for _ in range(3)]; p = {c: prompt(s, c, 2, 1)[0] for c in ('wrong', 'told wrong', 'shown wrong', 'warned wrong')}
        assert p['told wrong'].replace(WARN, HEAD) == p['wrong'] and p['shown wrong'].replace(HEAD, WARN) == p['warned wrong']
        assert p['shown wrong'] != p['wrong'] and 'may be wrong' not in p['shown wrong'] and p['told wrong'].count('may be wrong') == 3


test()
if __name__ == '__main__':
    from tokenizers import Tokenizer
    from ouro_lite import Ouro
    F, out = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 300; seed = int(sys.argv[4]) if len(sys.argv) > 4 else 7170
    dev = 'cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu'
    tok = Tokenizer.from_file(F + '/tokenizer.json'); enc = lambda s: tok.encode(s, add_special_tokens=False).ids; m = Ouro(F, dev); m.n_loops = LOOPS; t0 = time.time()
    cid = [enc(' ' + c) for c in I.COLOURS]; assert all(len(x) == 1 for x in cid); cid = [x[0] for x in cid]
    r = random.Random(seed); sets = [[X.make(r) for _ in range(3)] for _ in range(N)]; res = json.load(open(out)) if os.path.exists(out) else {}
    for kind, k, w in CELLS:
        key = f'{kind} {k}/{w}'
        if key in res: continue
        rows, ps, groups = [None] * N, [], {}
        for j, s in enumerate(sets):
            t, good, bad = prompt(s, kind, k, w); ps.append((enc(t), good, bad, list(s[2]['col'].values()))); groups.setdefault(len(ps[-1][0]), []).append(j)
        for js in groups.values():
            for i in range(0, len(js), 20):
                jj = js[i:i + 20]; s = m.run(torch.tensor([ps[j][0] for j in jj]), read=cid)[0]
                for z, j in enumerate(jj):
                    _, good, bad, four = ps[j]; pick = [max(four, key=lambda c: float(s[q, z, I.COLOURS.index(c)])) for q in range(LOOPS)]
                    rows[j] = ['right' if c == good else 'wrong step' if c == bad else 'other' for c in pick]
        res[key] = rows; json.dump(res, open(out + '.tmp', 'w')); os.replace(out + '.tmp', out)
        print(f'{key:17s} right', ' '.join(f"{100*sum(x[q] == 'right' for x in rows)/N:5.1f}" for q in range(LOOPS)), '| wrong step', ' '.join(f"{100*sum(x[q] == 'wrong step' for x in rows)/N:5.1f}" for q in range(LOOPS)), f'{time.time()-t0:.0f}s', flush=True)
