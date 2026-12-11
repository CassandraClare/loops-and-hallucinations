"""What is a written step worth in loops? See PREREG.md. Usage: python run.py MODEL_FOLDER OUT.json [N] [SEED]"""
import json, os, random, sys, time, torch
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import items as I
B = 'ABCD'
CELLS = [('right', k, w) for k in (2, 3, 4) for w in range(k)] + [('irrelevant', 3, 1), ('irrelevant', 4, 2), ('wrong', 2, 1), ('wrong', 3, 1), ('wrong', 4, 2)]


def make(r):
    p = r.sample(I.NAMES, 4); bx = list(B); r.shuffle(bx); col = dict(zip(B, r.sample(I.COLOURS, 4))); a = p[0]
    def no_fixed_points():
        while True:
            q = p[:]; r.shuffle(q)
            if all(x != y for x, y in zip(p, q)): return dict(zip(p, q))
    while True:
        fr, bo = no_fixed_points(), no_fixed_points()
        if fr[bo[a]] != a: break
    own = dict(zip(p, bx))
    lines = [[f'Box {b} contains {col[b]}.' for b in B], [f'{x} has box {own[x]}.' for x in p], [f"{x}'s friend is {fr[x]}." for x in p], [f"{x}'s boss is {bo[x]}." for x in p]]
    for l in lines: r.shuffle(l)
    other = r.choice([x for x in p if x not in (a, bo[a])])          # for irrelevant sentences
    return dict(a=a, p=p, own=own, col=col, fr=fr, bo=bo, lines=lines, wrong_box=r.choice([b for b in B if b != own[a]]),
                wrong_friend=r.choice([x for x in p if x not in (a, fr[a])]), wrong_friend4=r.choice([x for x in p if x not in (a, bo[a], fr[bo[a]])]), other=other)


def build(it, kind, k, w):
    """Returns the prompt, the right colour, and the colour the wrong step leads to (or None)."""
    a, fr, bo, own, col = it['a'], it['fr'], it['bo'], it['own'], it['col']
    who = {2: a, 3: fr[a], 4: fr[bo[a]]}[k]; desc = {2: f"{a}'s box", 3: f"{a}'s friend's box", 4: f"{a}'s boss's friend's box"}[k]
    has = lambda x, b: f'{x} has box {b}.'
    steps = {2: [has(a, own[a])], 3: [f"{a}'s friend is {fr[a]}.", has(who, own[who])], 4: [f"{a}'s boss is {bo[a]}.", f"{bo[a]}'s friend is {who}.", has(who, own[who])]}[k][:w]
    bad = None
    if kind == 'wrong':
        x = it['wrong_friend'] if k == 3 else it['wrong_friend4']
        steps[-1] = {2: has(a, it['wrong_box']), 3: f"{a}'s friend is {x}.", 4: f"{bo[a]}'s friend is {x}."}[k]; bad = col[it['wrong_box'] if k == 2 else own[x]]
    if kind == 'irrelevant':
        o = it['other']; steps = {3: [f"{o}'s friend is {fr[o]}."], 4: [f"{o}'s boss is {bo[o]}.", f"{o}'s friend is {fr[o]}."]}[k]
    facts = '\n'.join(sum((it['lines'][j] for j in range(k)), []))
    return f'{facts}\n\nQuestion: What color is in {desc}?\nAnswer:' + ''.join(' ' + s for s in steps) + f' So the color in {desc} is', col[own[who]], bad


def test():
    r = random.Random(1)
    for _ in range(2000):
        it = make(r); a, fr, bo = it['a'], it['fr'], it['bo']; assert len({a, bo[a], fr[bo[a]]}) == 3 and fr[a] != a
        for kind, k, w in CELLS:
            t, good, bad = build(it, kind, k, w); tail = t.split('Answer:')[1]; assert bad != good and tail.count('.') == w
            true = all(s.strip() + '.' in t.split('Question')[0] for s in tail.split('.')[:-1]); assert true == (kind != 'wrong')
            if kind == 'irrelevant': assert it['other'] != a and it['other'] != bo[a]


test()
if __name__ == '__main__':
    from tokenizers import Tokenizer
    from ouro_lite import Ouro
    F, out = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 300; seed = int(sys.argv[4]) if len(sys.argv) > 4 else 5150
    dev = 'cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu'
    tok = Tokenizer.from_file(F + '/tokenizer.json'); enc = lambda s: tok.encode(s, add_special_tokens=False).ids; m = Ouro(F, dev); t0 = time.time()
    cid = [enc(' ' + c) for c in I.COLOURS]; assert all(len(x) == 1 for x in cid); cid = [x[0] for x in cid]
    r = random.Random(seed); sets = [[make(r) for _ in range(3)] for _ in range(N)]; res = json.load(open(out)) if os.path.exists(out) else {}
    for kind, k, w in CELLS:
        key = f'{kind} {k}/{w}'
        if key in res: continue                                      # so a stopped run can carry on
        rows, ps = [None] * N, []
        for s in sets:
            ex = [build(x, 'right' if kind == 'wrong' else kind, k, w) for x in s[:2]]; t, good, bad = build(s[2], kind, k, w)
            ps.append((enc('Use only the facts in this scenario.\n\n' + 'Use only the facts in this scenario.\n\n'.join([f'{p} {c}.\n\n' for p, c, _ in ex] + [t])), good, bad, list(s[2]['col'].values())))
        groups = {}
        for j, x in enumerate(ps): groups.setdefault(len(x[0]), []).append(j)
        for js in groups.values():
            for i in range(0, len(js), 20):
                jj = js[i:i + 20]; s = m.run(torch.tensor([ps[j][0] for j in jj]), read=cid)[0]
                for z, j in enumerate(jj):
                    _, good, bad, four = ps[j]; pick = [max(four, key=lambda c: float(s[t, z, I.COLOURS.index(c)])) for t in range(4)]
                    rows[j] = ['right' if c == good else 'wrong step' if c == bad else 'other' for c in pick]
        res[key] = rows; json.dump(res, open(out + '.tmp', 'w')); os.replace(out + '.tmp', out)
        print(f'{key:15s} right', ' '.join(f"{100*sum(x[t] == 'right' for x in rows)/N:5.1f}" for t in range(4)), '| wrong step', ' '.join(f"{100*sum(x[t] == 'wrong step' for x in rows)/N:5.1f}" for t in range(4)), f'{time.time()-t0:.0f}s', flush=True)
