"""Is it the order of the words? See PREREG.md. Usage: python run.py MODEL_FOLDER OUT.json [N] [SEED]"""
import importlib.util, json, os, random, sys, time, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..'))
import items as I
_s = importlib.util.spec_from_file_location('exchange_run', os.path.join(H, '..', 'exchange', 'run.py')); X = importlib.util.module_from_spec(_s); _s.loader.exec_module(X)
HEAD = 'Use only the facts in this scenario.'
WORDINGS = {'name has': '{p} has box {b}.', 'name owns': '{p} owns box {b}.', 'name owner': '{p} is the owner of box {b}.', 'box belongs': 'Box {b} belongs to {p}.', 'box owned': 'Box {b} is owned by {p}.', 'box poss': "Box {b} is {p}'s."}


def prompt(s, kind, wording):
    def b(it, kd):
        t, good, bad = X.build(it, kd, 2, 1); x = it['own'][it['a']] if kd == 'right' else it['wrong_box']; old = f"Answer: {it['a']} has box {x}."; assert t.count(old) == 1
        return t.replace(old, 'Answer: ' + WORDINGS[wording].format(p=it['a'], b=x)), good, bad
    ex = [b(x, 'right') for x in s[:2]]; t, good, bad = b(s[2], kind)
    return ''.join(f'{HEAD}\n\n{p} {c}.\n\n' for p, c, _ in ex) + f'{HEAD}\n\n{t}', good, bad


def test():
    r = random.Random(6)
    for _ in range(200):
        s = [X.make(r) for _ in range(3)]; P = {w: prompt(s, 'wrong', w)[0] for w in WORDINGS}; assert len(set(P.values())) == 6 and prompt(s, 'wrong', 'name has')[2] != prompt(s, 'wrong', 'name has')[1]
        for w in WORDINGS:
            st = P[w].split('Answer: ')[-1].split(' So the')[0]; name, box = st.index(s[2]['a']), st.lower().index(f"box {s[2]['wrong_box'].lower()}"); assert (name < box) == w.startswith('name') and P[w].split('Answer: ')[-1].replace(st, '') == P['name has'].split('Answer: ')[-1].split('.', 1)[1]


test()
if __name__ == '__main__':
    from tokenizers import Tokenizer
    from ouro_lite import Ouro
    F, out = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 200; seed = int(sys.argv[4]) if len(sys.argv) > 4 else 11110
    dev = 'cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu'
    tok = Tokenizer.from_file(F + '/tokenizer.json'); enc = lambda s: tok.encode(s, add_special_tokens=False).ids; m = Ouro(F, dev); t0 = time.time(); T = m.n_loops
    cid = [enc(' ' + c) for c in I.COLOURS]; assert all(len(x) == 1 for x in cid); cid = [x[0] for x in cid]
    r = random.Random(seed); sets = [[X.make(r) for _ in range(3)] for _ in range(N)]; res = json.load(open(out)) if os.path.exists(out) else {}
    for w in WORDINGS:
        for kind in ('right', 'wrong'):
            key = f'{w} | {kind}'
            if key in res: continue
            rows, gaps, ps, groups = [None] * N, [None] * N, [], {}
            for j, s in enumerate(sets):
                t, good, bad = prompt(s, kind, w); ps.append((enc(t), good, bad, list(s[2]['col'].values()))); groups.setdefault(len(ps[-1][0]), []).append(j)
            for js in groups.values():
                for i in range(0, len(js), 20):
                    jj = js[i:i + 20]; s = m.run(torch.tensor([ps[j][0] for j in jj]), read=cid)[0]
                    for z, j in enumerate(jj):
                        _, good, bad, four = ps[j]; sc = [{c: float(s[q, z, I.COLOURS.index(c)]) for c in four} for q in range(T)]
                        rows[j] = ['right' if c == good else 'wrong step' if c == bad else 'other' for c in (max(x, key=x.get) for x in sc)]; gaps[j] = [round(x[good] - x[bad], 3) for x in sc] if bad else None
            res[key] = dict(rows=rows, gaps=gaps); json.dump(res, open(out + '.tmp', 'w')); os.replace(out + '.tmp', out)
            print(f'{key:20s} right', ' '.join(f"{100*sum(x[q] == 'right' for x in rows)/N:5.1f}" for q in range(T)), '| wrong step', ' '.join(f"{100*sum(x[q] == 'wrong step' for x in rows)/N:5.1f}" for q in range(T)), f'{time.time()-t0:.0f}s', flush=True)
