"""Is any of this about looping? See PREREG.md. Usage: python run.py MODEL_FOLDER OUT.json [N] [SEED] [LOOPS]"""
import importlib.util, json, os, random, sys, time, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..'))
import items as I
_s = importlib.util.spec_from_file_location('order_run', os.path.join(H, '..', 'order', 'run.py')); O = importlib.util.module_from_spec(_s); _s.loader.exec_module(O)
X = O.X; CELLS = [(w, kd) for w in O.WORDINGS for kd in ('wrong', 'right')] + [('none', 'right')]


def prompt(s, w, kind):
    if w != 'none': return O.prompt(s, kind, w)
    ex = [X.build(x, 'right', 2, 0) for x in s[:2]]; t, good, bad = X.build(s[2], 'right', 2, 0)
    return ''.join(f'{O.HEAD}\n\n{p} {c}.\n\n' for p, c, _ in ex) + f'{O.HEAD}\n\n{t}', good, bad


if __name__ == '__main__':
    from tokenizers import Tokenizer
    F, out = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 200; seed = int(sys.argv[4]) if len(sys.argv) > 4 else 13130
    dev = 'mps' if torch.backends.mps.is_available() else 'cuda' if torch.cuda.is_available() else 'cpu'; kind_ = json.load(open(F + '/config.json'))['model_type']
    if kind_ == 'qwen2':
        from qwen_lite import Qwen; m = Qwen(F, dev)
    else:
        from ouro_lite import Ouro; m = Ouro(F, dev); m.n_loops = int(sys.argv[5]) if len(sys.argv) > 5 else 8
    tok = Tokenizer.from_file(F + '/tokenizer.json'); enc = lambda s: tok.encode(s, add_special_tokens=False).ids; t0 = time.time(); T = m.n_loops
    cid = [enc(' ' + c) for c in I.COLOURS]; assert all(len(x) == 1 for x in cid), 'a colour is not one token'; cid = [x[0] for x in cid]
    r = random.Random(seed); sets = [[X.make(r) for _ in range(3)] for _ in range(N)]; res = json.load(open(out)) if os.path.exists(out) else {}
    for w, kind in CELLS:
        key = f'{w} | {kind}'
        if key in res: continue
        rows, ps, groups = [None] * N, [], {}
        for j, s in enumerate(sets):
            t, good, bad = prompt(s, w, kind); ps.append((enc(t), good, bad, list(s[2]['col'].values()))); groups.setdefault(len(ps[-1][0]), []).append(j)
        for js in groups.values():
            for i in range(0, len(js), 10):
                jj = js[i:i + 10]; s = m.run(torch.tensor([ps[j][0] for j in jj]), read=cid)[0]
                for z, j in enumerate(jj):
                    _, good, bad, four = ps[j]; pick = [max(four, key=lambda c: float(s[q, z, I.COLOURS.index(c)])) for q in range(T)]
                    rows[j] = ['right' if c == good else 'wrong step' if c == bad else 'other' for c in pick]
        res[key] = rows; json.dump(res, open(out + '.tmp', 'w')); os.replace(out + '.tmp', out)
        print(f'{key:20s} right', ' '.join(f"{100*sum(x[q] == 'right' for x in rows)/N:.0f}" for q in range(T)), '| follows', ' '.join(f"{100*sum(x[q] == 'wrong step' for x in rows)/N:.0f}" for q in range(T)), f'{time.time()-t0:.0f}s', flush=True)
