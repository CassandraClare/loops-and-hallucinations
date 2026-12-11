"""Does the undoing last past loop 4? See PREREG_extra.md. Usage: python extra.py run MODEL_FOLDER OUT.json [N] [SEED] | python extra.py score OUT.json"""
import json, os, random, sys, time, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import run as O
I, X, LOOPS, WS = O.I, O.X, 8, ('box belongs', 'box owned', 'name has', 'name owns')
if sys.argv[1] == 'score':
    R = json.load(open(sys.argv[2])); N = len(R[WS[0] + ' | wrong']); acc = lambda w, kd, what, q: 100 * sum(x[q - 1] == what for x in R[f'{w} | {kd}']) / N
    for w in WS: print(f'{w:12s} right step: right', [acc(w, 'right', 'right', q) for q in range(1, 9)], '\n', ' ' * 11, 'wrong step: follows', [acc(w, 'wrong', 'wrong step', q) for q in range(1, 9)], '\n', ' ' * 11, 'wrong step: right', [acc(w, 'wrong', 'right', q) for q in range(1, 9)])
    loss = [acc(w, 'wrong', 'right', 4) - acc(w, 'wrong', 'right', 8) for w in WS[:2]]
    print('\nbox-first, right, lost from loop 4 to 8:', loss, '->', 'FRAGILE' if min(loss) >= 20 else 'LASTING' if max(loss) < 10 else 'IN BETWEEN')
    print('3. lowest right step after loop 8: %.1f' % min(acc(w, 'right', 'right', 8) for w in WS))
    print('4. smallest name-first minus box-first, follows, loop 8: %.1f' % (min(acc(w, 'wrong', 'wrong step', 8) for w in WS[2:]) - max(acc(w, 'wrong', 'wrong step', 8) for w in WS[:2])))
else:
    from tokenizers import Tokenizer
    from ouro_lite import Ouro
    F, out = sys.argv[2], sys.argv[3]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 200; seed = int(sys.argv[5]) if len(sys.argv) > 5 else 12120
    dev = 'mps' if torch.backends.mps.is_available() else 'cuda' if torch.cuda.is_available() else 'cpu'
    tok = Tokenizer.from_file(F + '/tokenizer.json'); enc = lambda s: tok.encode(s, add_special_tokens=False).ids; m = Ouro(F, dev); m.n_loops = LOOPS; t0 = time.time()
    cid = [enc(' ' + c)[0] for c in I.COLOURS]; r = random.Random(seed); sets = [[X.make(r) for _ in range(3)] for _ in range(N)]; res = json.load(open(out)) if os.path.exists(out) else {}
    for w in WS:
        for kind in ('wrong', 'right'):
            key = f'{w} | {kind}'
            if key in res: continue
            rows, ps, groups = [None] * N, [], {}
            for j, s in enumerate(sets):
                t, good, bad = O.prompt(s, kind, w); ps.append((enc(t), good, bad, list(s[2]['col'].values()))); groups.setdefault(len(ps[-1][0]), []).append(j)
            for js in groups.values():
                for i in range(0, len(js), 20):
                    jj = js[i:i + 20]; s = m.run(torch.tensor([ps[j][0] for j in jj]), read=cid)[0]
                    for z, j in enumerate(jj):
                        _, good, bad, four = ps[j]; pick = [max(four, key=lambda c: float(s[q, z, I.COLOURS.index(c)])) for q in range(LOOPS)]
                        rows[j] = ['right' if c == good else 'wrong step' if c == bad else 'other' for c in pick]
            res[key] = rows; json.dump(res, open(out + '.tmp', 'w')); os.replace(out + '.tmp', out); print(key, f'{time.time()-t0:.0f}s', flush=True)
