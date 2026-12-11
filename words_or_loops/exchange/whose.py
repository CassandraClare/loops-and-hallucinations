"""Exploratory, added after the run: whose box colour does the model give after each loop? Same questions as run.py. Usage: python whose.py MODEL_FOLDER OUT.json [N] [SEED]"""
import json, sys, torch
import run as X
I = X.I
if __name__ == '__main__':
    from tokenizers import Tokenizer
    from ouro_lite import Ouro
    F, out = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 300; seed = int(sys.argv[4]) if len(sys.argv) > 4 else 5150
    dev = 'cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu'
    tok = Tokenizer.from_file(F + '/tokenizer.json'); enc = lambda s: tok.encode(s, add_special_tokens=False).ids; m = Ouro(F, dev)
    cid = [enc(' ' + c)[0] for c in I.COLOURS]; r = X.random.Random(seed); sets = [[X.make(r) for _ in range(3)] for _ in range(N)]; res = {}
    for kind, k, w in [('right', 3, 0), ('right', 3, 1), ('right', 4, 0), ('right', 4, 1), ('right', 4, 2)]:
        rows = []
        for s in sets:
            ex = [X.build(x, kind, k, w) for x in s[:2]]; t = X.build(s[2], kind, k, w)[0]; it = s[2]
            ids = enc('Use only the facts in this scenario.\n\n' + 'Use only the facts in this scenario.\n\n'.join([f'{p} {c}.\n\n' for p, c, _ in ex] + [t]))
            z = m.run(torch.tensor([ids]), read=cid)[0]; who = {it['col'][it['own'][x]]: x for x in it['p']}
            pick = [who[max(who, key=lambda c: float(z[q, 0, I.COLOURS.index(c)]))] for q in range(4)]
            a, fr, bo = it['a'], it['fr'], it['bo']
            name = {3: {fr[a]: 'right', a: 'self'}, 4: {fr[bo[a]]: 'right', a: 'self', bo[a]: 'boss'}}[k]
            rows.append([name.get(x, "a's friend" if k == 4 and x == fr[a] else 'other') for x in pick])
        res[f'{kind} {k}/{w}'] = rows; json.dump(res, open(out, 'w'))
        print(f'{kind} {k}/{w}', flush=True)
        for q in range(4): print('   loop', q + 1, {n: round(100 * sum(x[q] == n for x in rows) / N, 1) for n in ('right', 'self', 'boss', "a's friend", 'other')}, flush=True)
