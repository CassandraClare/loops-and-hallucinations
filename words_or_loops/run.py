"""Words or loops, small test (PREREG.md). Writes one JSON file per step; score.py reads them.
Usage: python run.py --model FOLDER --out DIR --step {0,1,2,confirm,3} [--limit N] [--site LAYER,FIRSTLOOP,LASTLOOP]"""
import argparse, json, os, time, torch, items as I
from tokenizers import Tokenizer
from ouro_lite import Ouro
ap = argparse.ArgumentParser(); ap.add_argument('--model', required=True); ap.add_argument('--out', required=True); ap.add_argument('--step', required=True)
ap.add_argument('--limit', type=int, default=0); ap.add_argument('--site'); ap.add_argument('--batch', type=int, default=25); ap.add_argument('--dtype', default='bfloat16'); ap.add_argument('--final', action='store_true', help='the backup: ADD the twin-minus-original difference at the final position')
args = ap.parse_args(); os.makedirs(args.out, exist_ok=True)
dev = 'cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu'
tok = Tokenizer.from_file(f'{args.model}/tokenizer.json'); m = Ouro(args.model, dev, getattr(torch, args.dtype)); t0 = time.time()
enc = lambda s: tok.encode(s, add_special_tokens=False).ids
def one(s):
    x = enc(s); assert len(x) == 1, s; return x[0]
CID = {c: one(' ' + c) for c in I.COLOURS}; CL = list(CID); CIDS = [CID[c] for c in CL]; BID = [one(' ' + b) for b in I.BOX]
LAYERS = list(range(2, 24, 3)); SITES = [(l, r, r) for l in LAYERS for r in range(4)] + ([] if args.final else [(l, r, 3) for l in LAYERS for r in range(3)])
NB, NQ, NA = 7, 6, 12      # tokens: name..."Answer:" | "Question: What color is in" | the filler or written sentence


def data(name):
    s = I.make_set(name); return s[:args.limit] if args.limit else s
def ids(texts):
    x = [enc(t) for t in texts]; assert len({len(v) for v in x}) == 1, 'token lengths differ'; return torch.tensor(x)
def spots(T, where):       # positions inside a filler or written prompt of T tokens
    a = T - NA; return list(range(a - NB, a)) if where == 'before' else list(range(a - NB - NQ, a - NB))
def batches(s):
    for k in range(0, len(s), args.batch): yield s[k:k + args.batch]
def keys(sites): return {(t, l) for l, a, b in sites for t in range(a, b + 1)}


def choose(scores, its, whole=None):
    """For each loop and item: the meaning of the top colour, plus the 8 scores."""
    out = []
    for j, it in enumerate(its):
        eight = list(it['colour'].items()) + list(it['twin_colour'].items()); name = {it[k]: k for k in ('facts', 'loops', 'words', 'spare')}; rec = []
        for t in range(scores.shape[0]):
            v = [float(scores[t, j, CL.index(c)]) for _, c in eight]; b = max(range(8), key=v.__getitem__)
            rec.append(name[eight[b][0]] if b < 4 else 'twin')
        out.append(rec)
    return out
def colours(x, **kw):
    s, sv, calls = m.run(x, read=CIDS, **kw); return s, sv
def donors(its, pool, kind):
    """The donor prompts, and the originals they are compared with in the backup."""
    base = [I.filler(it['scene'], it) for it in its]
    if kind == 'twin': return [I.filler(it['twin_scene'], it) for it in its], base
    if kind == 'aligned': return [I.filler(I.trade(it['scene'], it['facts'], it['loops'], it['twin_colour']), it) for it in its], base
    if kind == 'samebox': return [I.filler(it['same_scene'], it) for it in its], base
    res = []                # shuffled: an unrelated question's twin whose box is not this twin's box
    for it in its:
        k = pool.index(it)
        res.append(next(d for s in range(1, len(pool)) for d in [pool[(k + s) % len(pool)]] if d['loops'] != it['loops'] and d['who'] != it['who']))
    return [I.filler(d['twin_scene'], d) for d in res], [I.filler(d['scene'], d) for d in res]
def save(name, obj): json.dump(obj, open(f"{args.out}/{name}{'b' if args.final else ''}.json", 'w')); print('saved', name, f'{time.time()-t0:.0f}s', flush=True)


def step0():
    s = data('B')[:25]; x = ids([I.filler(it['scene'], it) for it in s]); P = spots(x.shape[1], 'before')
    print('tokens', x.shape[1], '| before:', [tok.id_to_token(int(v)) for v in x[0][P]], '| question:', [tok.id_to_token(int(v)) for v in x[0][spots(x.shape[1], 'question')]])
    k = keys(SITES); base, sv, calls = m.run(x, read=CIDS, save=(k, P)); assert set(calls.values()) == {4} and len(calls) == 24
    back, _, _ = m.run(x, read=CIDS, swap={a: (P, v) for a, v in sv.items()})
    d = float((base - back).abs().max()); print('own state back: largest change', d); assert d <= 1e-3
    save('step0', dict(largest_change=d, device=dev, dtype=args.dtype, tokens=x.shape[1])); print('OK step 0')


def step1():
    s, rec = data('A'), []
    for b in batches(s):
        two = choose(colours(ids([I.plain(it['scene'], it) for it in b]))[0], b)
        p = m.run(ids([I.onestep_person(it) for it in b]), read=BID)[0]; q = colours(ids([I.onestep_box(it) for it in b]))[0]
        s2 = colours(ids([I.plain(it['scene'], it) for it in b]))[0]
        for j, it in enumerate(b):
            four = [CL.index(c) for c in it['colour'].values()]; right = CL.index(it['colour'][it['facts']])
            top4 = lambda z: [four[int(z[t, j, four].argmax())] == right for t in range(4)]
            rec.append(dict(id=it['id'], two=top4(s2), two8=[r == 'facts' for r in two[j]], person=[I.BOX[int(p[t, j].argmax())] == it['facts'] for t in range(4)], box=top4(q)))
    save('step1', rec)


def base_ok(b):            # filter parts: filler right for original and twin; the model writes the right letter itself
    o = choose(colours(ids([I.filler(it['scene'], it) for it in b]))[0], b)
    tw = colours(ids([I.filler(it['twin_scene'], it) for it in b]))[0]
    letter = m.run(ids([I.before_letter(it['scene'], it) for it in b]))[0][3].argmax(-1)
    return [dict(id=it['id'], own=o[j], own_ok=o[j][3] == 'facts', twin_ok=CL[int(tw[3, j].argmax())] == it['twin_colour'][it['loops']],
                 letter_ok=int(letter[j]) == BID[I.BOX.index(it['facts'])]) for j, it in enumerate(b)]


def swapped(texts, its, pool, sites, kind='twin', where='before'):
    """Run `texts` with the donor's states at each site; returns {site: choices}"""
    x = ids(texts); don, orig = donors(its, pool, kind); dx = ids(don); assert x.shape == dx.shape
    P = [x.shape[1] - 1] if args.final and where == 'before' else spots(x.shape[1], where)
    _, sv, _ = m.run(dx, read=CIDS, save=(keys(sites), P)); res = {}
    if args.final:
        _, s0, _ = m.run(ids(orig), read=CIDS, save=(keys(sites), P)); sv = {k: v.float() - s0[k].float() for k, v in sv.items()}
    for l, a, z in sites:
        res[f'{l},{a},{z}'] = choose(colours(x, **{'add' if args.final else 'swap': {(t, l): (P, sv[(t, l)]) for t in range(a, z + 1)}})[0], its)
    return res


def step2():
    s, rec = data('B'), []
    for b in batches(s):
        r = base_ok(b); w = swapped([I.filler(it['scene'], it) for it in b], b, s, SITES)
        for j in range(len(b)): r[j]['swap'] = {k: v[j][3] for k, v in w.items()}; r[j]['swap_all_loops'] = {k: v[j] for k, v in w.items()}
        rec += r; print(len(rec), f'{time.time()-t0:.0f}s', flush=True)
    save('step2', rec)


def site(): return tuple(int(v) for v in args.site.split(','))
def confirm():
    s, rec = data('C'), []
    for b in batches(s):
        r = base_ok(b); fx = [I.filler(it['scene'], it) for it in b]; S = [site()]
        runs = dict(twin=swapped(fx, b, s, S), shuffled=swapped(fx, b, s, S, 'shuffled'), samebox=swapped(fx, b, s, S, 'samebox'), question=swapped(fx, b, s, S, where='question'), aligned=swapped(fx, b, s, S, 'aligned'))
        for j in range(len(b)): r[j].update({k: v[args.site][j] for k, v in runs.items()})
        rec += r; print(len(rec), f'{time.time()-t0:.0f}s', flush=True)
    save('confirm', rec)


def step3():
    s, rec = data('C'), []
    for b in batches(s):
        r = base_ok(b); S = [site()]
        T = dict(filler=[I.filler(it['scene'], it) for it in b], right=[I.written(it['scene'], it, it['facts']) for it in b],
                 edited=[I.written(it['scene'], it, it['words']) for it in b], same=[I.written(it['scene'], it, it['loops']) for it in b],
                 wordscene=[I.filler(I.trade(it['scene'], it['facts'], it['words']), it) for it in b])
        arms = {}
        for k, v in T.items():
            f = m.run(ids(v))[0]; arms['plain_' + k] = choose(f[..., CIDS], b); top = f[3].argmax(-1)
            for j in range(len(b)): r[j].setdefault('top_is_colour', {})[k] = int(top[j]) in CIDS
            arms['swap_' + k] = swapped(v, b, s, S)[args.site]
        x = ids([I.before_letter(it['scene'], it) for it in b]); P = [x.shape[1] - 1] if args.final else list(range(x.shape[1] - 3 - NB, x.shape[1] - 3)); dx = ids([I.before_letter(it['twin_scene'], it) for it in b]); l, a, z = site()
        _, sv, _ = m.run(dx, read=BID, save=(keys(S), P))
        if args.final: _, s0, _ = m.run(x, read=BID, save=(keys(S), P)); sv = {k: v.float() - s0[k].float() for k, v in sv.items()}
        wr = m.run(x, read=BID, **{'add' if args.final else 'swap': {(t, l): (P, sv[(t, l)]) for t in range(a, z + 1)}})[0][3].argmax(-1)
        for j, it in enumerate(b):
            r[j].update({k: v[j] for k, v in arms.items()}); r[j]['writes'] = {it[k]: k for k in ('facts', 'loops', 'words', 'spare')}[I.BOX[int(wr[j])]]
        rec += r; print(len(rec), f'{time.time()-t0:.0f}s', flush=True)
    save('step3', rec)


print('device', dev, args.dtype, flush=True); dict(zip(['0', '1', '2', 'confirm', '3'], [step0, step1, step2, confirm, step3]))[args.step]()
