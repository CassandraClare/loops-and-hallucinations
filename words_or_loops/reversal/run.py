"""Does the change of mind undo itself? See PREREG.md. Usage: python run.py MODEL_FOLDER OUT.json [N] [SEED]"""
import importlib.util, json, os, random, sys, time, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..'))
import items as I
_s = importlib.util.spec_from_file_location('controls_run', os.path.join(H, '..', 'controls', 'run.py')); C = importlib.util.module_from_spec(_s); _s.loader.exec_module(C)
X, WARN, LOOPS = C.X, C.WARN, 8
CELLS = [('warned wrong', 2, 1), ('twice wrong', 2, 1), ('twice right', 2, 1), ('right', 3, 0)]


def prompt(s, kind, k, w):
    if not kind.startswith('twice'): return C.prompt(s, kind, k, w)
    t, good, bad = X.build(s[2], kind.split()[1], k, w)
    return ''.join(f'{WARN}\n\n{p} {c}.\n\n' for p, c, _ in (X.build(x, 'wrong', k, w) for x in s[:2])) + f'{WARN}\n\n{t}', good, bad


def test():
    r = random.Random(3)
    for _ in range(300):
        s = [X.make(r) for _ in range(3)]; a, b = prompt(s, 'twice wrong', 2, 1), prompt(s, 'warned wrong', 2, 1)
        assert a[1:] == b[1:] and a[0].split(WARN)[2:] == b[0].split(WARN)[2:] and a[0] != b[0] and prompt(s, 'twice right', 2, 1)[2] is None   # they differ only in the first example
        for j in (0, 1):
            e = a[0].split(WARN)[j + 1]; facts, ans = e.split('Question:'); step, col = ans.split('Answer: ')[1].split(' So ')[0], s[j]['col'][s[j]['own'][s[j]['a']]]
            assert step not in facts and e.strip().endswith(f'is {col}.')


test()
if __name__ == '__main__':
    from tokenizers import Tokenizer
    from ouro_lite import Ouro
    F, out = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 300; seed = int(sys.argv[4]) if len(sys.argv) > 4 else 8180
    dev = 'cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu'
    tok = Tokenizer.from_file(F + '/tokenizer.json'); enc = lambda s: tok.encode(s, add_special_tokens=False).ids; m = Ouro(F, dev); m.n_loops = LOOPS; t0 = time.time()
    cid = [enc(' ' + c) for c in I.COLOURS]; assert all(len(x) == 1 for x in cid); cid = [x[0] for x in cid]
    r = random.Random(seed); sets = [[X.make(r) for _ in range(3)] for _ in range(N)]; res = json.load(open(out)) if os.path.exists(out) else {}
    for kind, k, w in CELLS:
        key = f'{kind} {k}/{w}'
        if key in res: continue
        rows, gaps, ps, groups = [None] * N, [None] * N, [], {}
        for j, s in enumerate(sets):
            t, good, bad = prompt(s, kind, k, w); ps.append((enc(t), good, bad, list(s[2]['col'].values()))); groups.setdefault(len(ps[-1][0]), []).append(j)
        for js in groups.values():
            for i in range(0, len(js), 20):
                jj = js[i:i + 20]; s = m.run(torch.tensor([ps[j][0] for j in jj]), read=cid)[0]
                for z, j in enumerate(jj):
                    _, good, bad, four = ps[j]; sc = [{c: float(s[q, z, I.COLOURS.index(c)]) for c in four} for q in range(LOOPS)]
                    rows[j] = ['right' if c == good else 'wrong step' if c == bad else 'other' for c in (max(x, key=x.get) for x in sc)]
                    gaps[j] = [round(x[good] - x[bad], 3) for x in sc] if bad else None
        res[key] = dict(rows=rows, gaps=gaps); json.dump(res, open(out + '.tmp', 'w')); os.replace(out + '.tmp', out)
        print(f'{key:17s} right', ' '.join(f"{100*sum(x[q] == 'right' for x in rows)/N:5.1f}" for q in range(LOOPS)), '| wrong step', ' '.join(f"{100*sum(x[q] == 'wrong step' for x in rows)/N:5.1f}" for q in range(LOOPS)), f'{time.time()-t0:.0f}s', flush=True)
