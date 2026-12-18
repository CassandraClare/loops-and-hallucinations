"""Real facts: is a wrong written step undone, and does word order decide? See PREREG.md.
Usage: python run.py MODEL_FOLDER OUT.json [N] [SEED]   (Ouro: 4 loops; Qwen: every layer)"""
import json, os, random, sys, time, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, '..'))
import items_real as R
ROOT = os.path.join(H, '..', '..', 'hf'); TOKS = [os.path.join(ROOT, d, 'tokenizer.json') for d in ('ouro-1.4b', 'qwen2.5-1.5b')]
CELLS = [(w, kd) for w in R.WORDINGS for kd in ('wrong', 'right')] + [('none', 'right')]

if __name__ == '__main__':
    from tokenizers import Tokenizer
    F, out = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 200; seed = int(sys.argv[4]) if len(sys.argv) > 4 else 18120
    tks = [Tokenizer.from_file(t) for t in TOKS]; ft = lambda c: tuple(t.encode(' ' + c, add_special_tokens=False).ids[0] for t in tks)
    dev = 'mps' if torch.backends.mps.is_available() else 'cuda' if torch.cuda.is_available() else 'cpu'; kind_ = json.load(open(F + '/config.json'))['model_type']
    if kind_ == 'qwen2':
        from qwen_lite import Qwen; m = Qwen(F, dev)
    else:
        from ouro_lite import Ouro; m = Ouro(F, dev); m.n_loops = 4
    tok = Tokenizer.from_file(F + '/tokenizer.json'); enc = lambda s: tok.encode(s, add_special_tokens=False).ids; T = m.n_loops; t0 = time.time()
    caps = sorted(R.CAPITAL.values()); cid = [enc(' ' + c)[0] for c in caps]
    sets = R.make_set(random.Random(seed), N, ft); res = json.load(open(out)) if os.path.exists(out) else {}
    for w, kind in CELLS:
        key = f'{w} | {kind}'
        if key in res: continue
        rows, ps, groups = [None] * N, [], {}
        for j, s in enumerate(sets):
            p, good, bad, four = R.prompt(s, w, kind); ps.append((enc(p), good, bad, four)); groups.setdefault(len(ps[-1][0]), []).append(j)
        for js in groups.values():
            for i in range(0, len(js), 10):
                jj = js[i:i + 10]; sc = m.run(torch.tensor([ps[j][0] for j in jj]), read=cid)[0]
                for z, j in enumerate(jj):
                    _, good, bad, four = ps[j]; pick = [max(four, key=lambda c: float(sc[q, z, caps.index(c)])) for q in range(T)]
                    rows[j] = ['right' if c == good else 'wrong step' if c == bad else 'other' for c in pick]
        res[key] = rows; json.dump(res, open(out + '.tmp', 'w')); os.replace(out + '.tmp', out)
        idx = range(T) if T <= 8 else range(T - 10, T)
        print(f'{key:24s} right', ' '.join(f"{100*sum(x[q] == 'right' for x in rows)/N:.0f}" for q in idx), '| follows', ' '.join(f"{100*sum(x[q] == 'wrong step' for x in rows)/N:.0f}" for q in idx), f'{time.time()-t0:.0f}s', flush=True)
