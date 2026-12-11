"""Three checks on the written-step test. See PREREG.md. Usage: python run.py MODEL_FOLDER OUT.json [N] [SEED]"""
import importlib.util, json, os, random, sys, time, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..'))
import items as I
_s = importlib.util.spec_from_file_location('exchange_run', os.path.join(H, '..', 'exchange', 'run.py')); X = importlib.util.module_from_spec(_s); _s.loader.exec_module(X)
CELLS = [('right', 3, 0), ('right', 3, 1), ('recap', 3, 1), ('even', 2, 0), ('even', 3, 1), ('even', 4, 2), ('wrong', 3, 1), ('warned wrong', 2, 1), ('warned wrong', 3, 1), ('warned right', 3, 1)]
HEAD, WARN = 'Use only the facts in this scenario.', 'Use only the facts in this scenario. The sentence after "Answer" may be wrong.'


def one(it, kind, k, w):
    """One scenario: prompt, right colour, colour the wrong step leads to (or None)."""
    if kind == 'recap':
        t, good, bad = X.build(it, 'right', 3, 0); return t.replace('Answer:', 'Answer: ' + ' '.join(it['lines'][2][::-1])), good, bad
    if kind == 'even':
        t, good, bad = X.build(it, 'right', k, w); return '\n'.join(sum(it['lines'], [])) + '\n\nQuestion' + t.split('\n\nQuestion')[1], good, bad
    return X.build(it, kind, k, w)


def prompt(s, kind, k, w):
    """Two worked examples, then the question."""
    warned = kind.startswith('warned'); base = kind.split()[-1]
    exk = ['right', 'wrong'] if warned else ['right' if base == 'wrong' else base] * 2; head = WARN if warned else HEAD
    t, good, bad = one(s[2], base, k, w)
    return ''.join(f'{head}\n\n{p} {c}.\n\n' for p, c, _ in (one(x, e, k, w) for x, e in zip(s, exk))) + f'{head}\n\n{t}', good, bad


def test():
    r = random.Random(1)
    for _ in range(500):
        s = [X.make(r) for _ in range(3)]
        for kind, k, w in CELLS:
            t, good, bad = prompt(s, kind, k, w); last = t.split(HEAD)[-1]; assert (bad is None) == (not kind.endswith('wrong')) and good != bad and t.endswith(' is')
            assert last.split('Answer:')[0].count('.') - ('warned' in kind) == (16 if kind == 'even' else 4 * k)
            assert last.split('Answer:')[1].count('.') == (4 if kind == 'recap' else w) and t.count('may be wrong') == (3 if 'warned' in kind else 0)
        for c in ('right', 'wrong', 'warned right', 'warned wrong'):
            for j in (0, 1): assert f" is {s[j]['col'][s[j]['own'][s[j]['fr'][s[j]['a']]]]}.\n" in prompt(s, c, 3, 1)[0]   # examples always give the right colour


test()
if __name__ == '__main__':
    from tokenizers import Tokenizer
    from ouro_lite import Ouro
    F, out = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 300; seed = int(sys.argv[4]) if len(sys.argv) > 4 else 6160
    dev = 'cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu'
    tok = Tokenizer.from_file(F + '/tokenizer.json'); enc = lambda s: tok.encode(s, add_special_tokens=False).ids; m = Ouro(F, dev); t0 = time.time()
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
                    _, good, bad, four = ps[j]; pick = [max(four, key=lambda c: float(s[q, z, I.COLOURS.index(c)])) for q in range(4)]
                    rows[j] = ['right' if c == good else 'wrong step' if c == bad else 'other' for c in pick]
        res[key] = rows; json.dump(res, open(out + '.tmp', 'w')); os.replace(out + '.tmp', out)
        print(f'{key:17s} right', ' '.join(f"{100*sum(x[q] == 'right' for x in rows)/N:5.1f}" for q in range(4)), '| wrong step', ' '.join(f"{100*sum(x[q] == 'wrong step' for x in rows)/N:5.1f}" for q in range(4)), f'{time.time()-t0:.0f}s', flush=True)
