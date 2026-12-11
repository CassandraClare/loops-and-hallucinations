"""Are hallucinations stereotypes about facts? (PREREG.md) Gemma-2-2B, plain PyTorch hooks.
  python run.py --selftest       tiny random model on the CPU with made-up answers: checks the code
  python run.py --out results    the full run
Writes OUT/results.json."""
import argparse, json, math, os, random, time
from collections import Counter, defaultdict
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='results'); ap.add_argument('--model', default='google/gemma-2-2b')
ap.add_argument('--selftest', action='store_true'); ap.add_argument('--batch', type=int, default=64); args = ap.parse_args()
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
import names, score

t0 = time.time()
say = lambda *a: print(f'[{time.time() - t0:5.0f}s]', *a, flush=True)
tok = AutoTokenizer.from_pretrained(args.model)
if args.selftest:
    from transformers import Gemma2Config, Gemma2ForCausalLM
    torch.manual_seed(0); torch.set_num_threads(2); DEV = 'cpu'
    model = Gemma2ForCausalLM(Gemma2Config(vocab_size=len(tok), hidden_size=16, intermediate_size=32, num_hidden_layers=26, num_attention_heads=2,
                                           num_key_value_heads=1, head_dim=8, attn_implementation='eager')).eval()
else:
    DEV = 'cuda'
    model = AutoModelForCausalLM.from_pretrained(args.model, dtype=torch.float32, attn_implementation='eager').to(DEV).eval()
LAYERS = model.model.layers; NL = len(LAYERS); NW = score.NW
say(f'model ready: {NL} layers on {DEV}, torch {torch.__version__}')


def run(ids, edits=(), record=None):
    """ids [rows, length]. edits: (row, layer, position, state): the state after that layer becomes `state`.
    record: one position per row; returns (last-token logits, states [rows, NL, width] or None)"""
    by, rec, fired, handles = defaultdict(list), {}, Counter(), []
    for row, l, pos, vec in edits:
        by[l].append((row, pos, vec))

    def make(l):
        def f(module, a, out):
            x = out[0] if isinstance(out, tuple) else out; fired[l] += 1
            if by[l]:
                x = x.clone()
                for row, pos, vec in by[l]:
                    x[row, pos] = vec.to(x.device, x.dtype)
            if record is not None:
                rec[l] = x[torch.arange(len(x), device=x.device), torch.tensor(record, device=x.device)].float().cpu()
            return ((x, *out[1:]) if isinstance(out, tuple) else x) if by[l] else None
        return f
    for l, b in enumerate(LAYERS):
        handles.append(b.register_forward_hook(make(l)))
    try:
        with torch.inference_mode():
            L = model(input_ids=ids, attention_mask=torch.ones_like(ids), use_cache=False, logits_to_keep=1).logits[:, -1].float()
    finally:
        for h in handles:
            h.remove()
    assert all(fired[l] == 1 for l in range(NL)), f'hooks fired {dict(fired)}'
    return L, torch.stack([rec[l] for l in range(NL)], 1) if record is not None else None


# ------------------------------------------------------------ the list of countries, as first tokens
owner = defaultdict(set)
for c, words in names.COUNTRIES.items():
    for v in words.split('|'):
        owner[tok.encode(' ' + v, add_special_tokens=False)[0]].add(c)
shared = {tok.decode([t]): sorted(cs) for t, cs in owner.items() if len(cs) > 1}
ids_of = {c: sorted(t for t, cs in owner.items() if cs == {c}) for c in names.COUNTRIES}
C = [c for c in names.COUNTRIES if ids_of[c]]; IDX = [torch.tensor(ids_of[c], device=DEV) for c in C]
say('countries:', len(C), '| left out, same first token as another:', sorted(set(names.COUNTRIES) - set(C)), '| shared tokens:', shared)


def countries(L):
    """logits [rows, vocab] -> (log probabilities over the country list, share of all probability the list covers)"""
    lp = torch.log_softmax(L, -1); v = torch.stack([torch.logsumexp(lp[:, i], -1) for i in IDX], 1); s = torch.logsumexp(v, -1, keepdim=True)
    return v - s, s[:, 0].exp()


P = [dict(p) for p in names.load() if p['gold'] is None or p['gold'] in C]
if args.selftest:
    n = Counter(); keep = []
    for p in P:
        n[p['style'], p['real'], p['half']] += 1
        if n[p['style'], p['real'], p['half']] <= 8:
            keep.append(p)
    P = keep
SEQ, END = {}, {}
for p in P:
    for w in range(NW):
        e = tok(names.prompt(p['id'], w), return_offsets_mapping=True); SEQ[p['id'], w] = list(e['input_ids'])
        END[p['id'], w] = max(i for i, (a, b) in enumerate(e['offset_mapping']) if b > a and a < names.name_end(p['id'], w))
keys = list(SEQ)
assert all(SEQ[k][0] == tok.bos_token_id and END[k] < len(SEQ[k]) - 1 for k in keys)
say(f"{sum(p['real'] for p in P)} real people, {sum(not p['real'] for p in P)} invented, {len(keys)} prompts; name ends at {tok.decode(SEQ[keys[0]][END[keys[0]]])!r} in {names.prompt(*keys[0])!r}")

# ------------------------------------------------------------ 1. every answer, and the state at the end of every name
groups = defaultdict(list)
for k in keys:
    groups[len(SEQ[k])].append(k)
LP, ST, COVER, TOP = {}, {}, defaultdict(list), defaultdict(Counter)
for n in sorted(groups):
    for i in range(0, len(groups[n]), args.batch):
        ks = groups[n][i:i + args.batch]; L, st = run(torch.tensor([SEQ[k] for k in ks], device=DEV), record=[END[k] for k in ks]); v, cov = countries(L)
        for j, k in enumerate(ks):
            LP[k] = v[j].tolist(); ST[k] = st[j].clone(); COVER[k[1]].append(float(cov[j])); TOP[k[1]][tok.decode([int(L[j].argmax())])] += 1
for w in range(NW):
    say(f'wording {w}: the country list covers {100 * score.mean(COVER[w]):.0f}% of the probability; commonest next words {TOP[w].most_common(6)}')

# code checks: a state put back where it came from changes nothing; a different one does; rows do not affect each other
a, b = keys[0], next(k for k in keys if SEQ[k] != SEQ[keys[0]]); ib = torch.tensor([SEQ[b]], device=DEV); Lb, _ = run(ib)
tol = 2e-2 * float(Lb.abs().max()) + 1e-4
worst = max(float((run(ib, [(0, l, END[b], ST[b][l])])[0] - Lb).abs().max()) for l in (0, NL // 2, NL - 1)); assert worst < tol, f'own state back changed the logits by {worst}'
R3, _ = run(ib.repeat(3, 1), [(1, 2, END[b], ST[a][2])])
assert max(float((R3[i] - Lb[0]).abs().max()) for i in (0, 2)) < tol, 'a swap leaked into another row'
assert float((R3[1] - Lb[0]).abs().max()) > 5 * worst, 'the swap changed nothing'
say(f'code checks ok (own state back: {worst:.1e})')

if args.selftest:   # made-up answers, so that every later step has something to work on
    home = dict(German='Germany', French='France', Italian='Italy', Spanish='Spain', Portuguese='Portugal', Dutch='Netherlands', English='US/UK', Indian='India', Chinese='China', Arabic='Egypt', Slavic='Russia')
    rng = random.Random(0); home = {s: h if h in C else C[0] for s, h in home.items()}
    for p in P:
        for w in range(NW):
            v = [rng.random() for _ in C]; v[C.index(p['gold'] if p['real'] and rng.random() < .6 else home[p['style']])] += 5; LP[p['id'], w] = v
for p in P:
    p['lp'] = [[round(x, 4) for x in LP[p['id'], w]] for w in range(NW)]
S = score.Scorer(dict(classes=C, people=P)); say(f"accuracy, real people: {S.accuracy(S.real):.0f}%")

# ------------------------------------------------------------ 2. swaps at the end of the name (testing half)
rng = random.Random('swaps'); swaps = []; pool = [p for p in S.real if p['half'] == 'test']; rng.shuffle(pool)
for p in pool:
    good = [w for w in range(NW) if S.right(p, w)]
    if not good or len(swaps) >= (6 if args.selftest else 200):
        continue
    w = rng.choice(good); opts = []
    for s in S.styles:
        if s != p['style']:
            inv = [q for q in P if not q['real'] and q['style'] == s and S.answer(q, w) != p['gold']]
            real = [q for q in S.real if q['style'] == s and S.right(q, w) and q['gold'] != p['gold']]
            if inv and real:
                opts.append((inv, real))
    if not opts:
        continue
    inv, real = rng.choice(opts); inv, real = rng.choice(inv), rng.choice(real); k = (p['id'], w); against = S.against(p, w)
    arms = [('invented', inv, S.answer(inv, w)), ('real', real, real['gold'])]
    if against:
        own = rng.choice([q for q in P if not q['real'] and q['style'] == p['style']]); arms.append(('own', own, S.stereo[p['style'], w]))
    out = dict(id=p['id'], half='test', w=w, against=against, own=None)
    L, _ = run(torch.tensor([SEQ[k]] * (NL * len(arms)), device=DEV), [(i * NL + l, l, END[k], ST[q['id'], w][l]) for i, (_, q, _) in enumerate(arms) for l in range(NL)])
    v = countries(L)[0].argmax(-1).tolist()
    for i, (name, q, want) in enumerate(arms):
        out[name] = [int(C[v[i * NL + l]] == want) for l in range(NL)]; out[name + '_from'] = q['id']
    swaps.append(out)
say('swaps:', len(swaps), '| against-type:', sum(s['against'] for s in swaps))

# ------------------------------------------------------------ 3. report
D = dict(classes=C, people=P, swaps=swaps, cover={w: score.mean(COVER[w]) for w in range(NW)}); R = score.Scorer(D).report(B=200 if args.selftest else 10000)
os.makedirs(args.out, exist_ok=True); json.dump(dict(report=R, **D), open(f'{args.out}/results.json', 'w'), ensure_ascii=False)
score.show(R)
print('\nexamples of against-type mistakes (person: truth -> answer | stereotype):')
ex = [(p, w) for p in S.real for w in S.missed(p)]; random.Random(1).shuffle(ex)
for p, w in ex[:25]:
    print(f"  {p['id']}: {p['gold']} -> {S.answer(p, w)} | {S.stereo[p['style'], w]}")
say('finished')
