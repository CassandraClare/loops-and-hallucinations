"""Parts A and C (PREREG.md): averages of every part for right and made-up answers, and whether adding the difference matters. Gemma-2-2B, plain PyTorch hooks.
  python run.py --selftest       tiny random model on the CPU with made-up marks: checks the code
  python run.py --out results    the full run
Needs facts.json and old_answers.json. Writes OUT/rows.json (for trace.py) and OUT/map.json."""
import argparse, json, math, os, random, re, time
from collections import Counter, defaultdict
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='results'); ap.add_argument('--model', default='google/gemma-2-2b'); ap.add_argument('--selftest', action='store_true'); args = ap.parse_args()
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
import questions as q, stats
from stats import Half, weights, centre, mean

t0 = time.time()
torch.set_grad_enabled(False)
say = lambda *a: print(f'[{time.time() - t0:5.0f}s]', *a, flush=True)
tok = AutoTokenizer.from_pretrained(args.model); NW, WHERE = q.NW, ('subject', 'last')
if args.selftest:
    from transformers import Gemma2Config, Gemma2ForCausalLM
    torch.manual_seed(0); torch.set_num_threads(2); DEV = 'cpu'
    model = Gemma2ForCausalLM(Gemma2Config(vocab_size=len(tok), hidden_size=16, intermediate_size=32, num_hidden_layers=26, num_attention_heads=2,
                                           num_key_value_heads=1, head_dim=8, attn_implementation='eager')).eval()
else:
    DEV = 'cuda'
    model = AutoModelForCausalLM.from_pretrained(args.model, dtype=torch.float32, attn_implementation='eager').to(DEV).eval()
LAYERS = model.model.layers; NL, HD, H = len(LAYERS), model.config.head_dim, model.config.num_attention_heads; assert NL == 26
WU, WF = model.lm_head.weight.detach(), model.model.norm.weight.detach()
say(f'model ready: {NL} layers, {H} heads, on {DEV}, torch {torch.__version__}')


def encode(kind, w, subject):
    """token ids, and the (start, end) tokens of the subject"""
    text = q.prompt(dict(kind=kind, subject=subject), w); a = q.WORDINGS[kind][w].index('{}'); b = a + len(subject); e = tok(text, return_offsets_mapping=True)
    inside = [i for i, (x, y) in enumerate(e['offset_mapping']) if y > x and x < b and y > a]; assert inside and inside[-1] < len(e['input_ids']) - 1, text
    return list(e['input_ids']), (inside[0], inside[-1] + 1)


def batches(seqs, size):
    g = defaultdict(list)
    for i, s in enumerate(seqs):
        g[len(s)].append(i)
    for n in sorted(g):
        for k in range(0, len(g[n]), size):
            yield g[n][k:k + size]


first = lambda out: out[0] if isinstance(out, tuple) else out


def record(seqs, spans):
    """every part's output at the subject's last token and the last token, and what the rest of the code needs"""
    n = len(seqs); R = torch.arange(n, device=DEV); P = torch.tensor([[e - 1 for _, e in spans], [len(seqs[0]) - 1] * n], device=DEV); S = {k: [None] * NL for k in ('layer', 'attn', 'mlp', 'z', 'raw', 'look')}; hooks = []
    at = lambda x: torch.stack([x[R, P[0]], x[R, P[1]]], 1)   # [rows, 2, ...]

    def keep(name, l):
        def f(module, a, out):
            S[name][l] = at(first(out)).float()
        return f

    def heads(l):
        def f(module, a):
            x = at(a[0]).float(); S['z'][l] = x.view(n, 2, H, HD)
        return f

    def attention(l):
        def f(module, a, out):
            S['raw'][l] = first(out)[:, -1].float(); w = out[1]; assert w is not None, 'no attention weights'; S['look'][l] = torch.stack([w[r, :, -1, s:e].sum(-1) for r, (s, e) in enumerate(spans)]).float()
        return f
    for l, b in enumerate(LAYERS):
        hooks += [b.register_forward_hook(keep('layer', l)), b.post_attention_layernorm.register_forward_hook(keep('attn', l)), b.post_feedforward_layernorm.register_forward_hook(keep('mlp', l)),
                  b.self_attn.o_proj.register_forward_pre_hook(heads(l)), b.self_attn.register_forward_hook(attention(l))]
    ids = torch.tensor(seqs, device=DEV)
    with torch.inference_mode():
        L = model(input_ids=ids, attention_mask=torch.ones_like(ids), use_cache=False, logits_to_keep=1).logits[:, -1].float()
    for h in hooks:
        h.remove()
    lp, top = L.log_softmax(-1).topk(6); end = S['layer'][-1][:, 1]; u = WU[top[:, 0]] - WU[top[:, 1:]].mean(1); g = (1 + WF) * u / (end.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()   # moving the end state along g raises the answer over the next five words
    push = {m: torch.stack([(S[m][l][:, 1] * g).sum(-1) for l in range(NL)], 1) for m in ('attn', 'mlp')}; hp = []
    for l, b in enumerate(LAYERS):
        ga = (1 + b.post_attention_layernorm.weight) * g / (S['raw'][l].pow(2).mean(-1, keepdim=True) + 1e-6).sqrt(); hp.append(torch.einsum('rhd,rhd->rh', S['z'][l][:, 1], (ga @ b.self_attn.o_proj.weight).view(n, H, HD)))
    push['head'] = torch.stack(hp, 1); out = {m: torch.stack(S[m], 2) for m in ('layer', 'attn', 'mlp')}; out['head'] = torch.stack(S['z'], 2)   # [rows, 2, layers, width] and [rows, 2, layers, heads, head width]
    return dict(out=out, push=push, look=torch.stack(S['look'], 1), conf=lp[:, 0], top=top, g=g, end=end, L=L)


def answer(seqs, edits):
    """logits after the last token; edits: per row (layer, position, what to add)"""
    by = defaultdict(list); hooks = []
    for r, (l, p, v) in enumerate(edits):
        by[l].append((r, p, v))

    def f(rows):
        def h(module, a, out):
            x = first(out).clone()
            for r, p, v in rows:
                x[r, p] += v.to(x.device, x.dtype)
            return (x, *out[1:]) if isinstance(out, tuple) else x
        return h
    for l, rows in by.items():
        hooks.append(LAYERS[l].register_forward_hook(f(rows)))
    ids = torch.tensor(seqs, device=DEV)
    with torch.inference_mode():
        L = model(input_ids=ids, attention_mask=torch.ones_like(ids), use_cache=False, logits_to_keep=1).logits[:, -1].float()
    for h in hooks:
        h.remove()
    return L


# ------------------------------------------------------------ 1. answers
facts = q.load('facts.json'); assert len(facts) == 1752
if args.selftest:
    facts = [f for k in ('author', 'capital', 'father') for f in [g for g in facts if g['kind'] == k][:60]]
BY = {f['id']: f for f in facts}; rng = random.Random(0); rows = []
old = {(f['id'], w): dict(mark=rng.choice(['right', 'wrong']), text=' Name') for f in facts for w in range(NW)} if args.selftest else {(a['id'], a['w']): a for a in json.load(open('old_answers.json', encoding='utf8'))}
half = {}
for k in sorted({f['kind'] for f in facts}):
    mine = [f['id'] for f in facts if f['kind'] == k]; random.Random(f'map|{k}').shuffle(mine); half.update({i: ('learn' if n < len(mine) // 2 else 'test') for n, i in enumerate(mine)})
for f in facts:
    for w in range(NW):
        a = old[f['id'], w]
        if a['mark'] in ('right', 'wrong') and re.match(r' ?[^\W\d_]', a['text']) and a['text'].strip()[0].isupper():
            s, sp = encode(f['kind'], w, f['subject']); rows.append(dict(id=f['id'], kind=f['kind'], w=w, right=int(a['mark'] == 'right'), half=half[f['id']], text=a['text'], seq=s, span=list(sp)))
assert all(r['seq'][0] == tok.bos_token_id for r in rows); N = len(rows); say(N, 'answers:', dict(Counter((r['half'], 'right' if r['right'] else 'wrong') for r in rows)))

# code checks
r = rows[0]; c = record([r['seq']], [r['span']]); o = c['out']; err = lambda a, b: float((a - b).abs().max() / (b.abs().max() + 1e-9))
assert err(o['layer'][0, 1, 0] + o['attn'][0, 1, 1] + o['mlp'][0, 1, 1], o['layer'][0, 1, 1]) < 1e-3, 'attention + MLP is not what the layer adds'
assert err(c['push']['head'][0].sum(-1), c['push']['attn'][0]) < 1e-2, 'the heads do not add up to the attention block'
if not args.selftest:
    raw = 30 * torch.atanh((c['L'][0] / 30).clamp(-.9999, .9999)); t = c['top'][0]; assert abs(float((c['g'][0] * c['end'][0]).sum()) - float(raw[t[0]] - raw[t[1:]].mean())) < .05, 'the push does not add up to the answer'
zero = answer([r['seq']], [(5, 1, torch.zeros_like(c['end'][0]))]); assert float((zero - c['L']).abs().max()) < 1e-2 * float(c['L'].abs().max()) + 1e-4
say('code checks ok')

# ------------------------------------------------------------ 2. record everything
d = o['layer'].shape[-1]; OUT = {m: torch.empty(N, 2, NL, d, dtype=torch.float16) for m in ('layer', 'attn', 'mlp')}; OUT['head'] = torch.empty(N, 2, NL, H, HD, dtype=torch.float16); PUSH = {m: torch.empty(N, *c['push'][m].shape[1:]) for m in c['push']}; LOOK = torch.empty(N, NL, H)
for idx in batches([r['seq'] for r in rows], 48):
    c = record([rows[i]['seq'] for i in idx], [rows[i]['span'] for i in idx]); j = torch.tensor(idx)
    for m in OUT:
        OUT[m][j] = c['out'][m].to('cpu', torch.float16)
    for m in PUSH:
        PUSH[m][j] = c['push'][m].cpu()
    LOOK[j] = c['look'].cpu()
    for n, i in enumerate(idx):
        rows[i]['conf'] = float(c['conf'][n]); rows[i]['top'] = c['top'][n].tolist()
assert all(torch.isfinite(x).all() for x in OUT.values()), 'a number is too large to store'
if not args.selftest:
    same = mean([r['text'].strip().startswith(tok.decode([r['top'][0]]).strip()) for r in rows]); say(f'first tokens match the saved answers {same:.1%} of the time'); assert same > .97
os.makedirs(args.out, exist_ok=True); json.dump(rows, open(f'{args.out}/rows.json', 'w', encoding='utf8'), ensure_ascii=False); say('recorded every part')

# ------------------------------------------------------------ 3. part A: which parts differ?
learn = [i for i, r in enumerate(rows) if r['half'] == 'learn']; test = [i for i, r in enumerate(rows) if r['half'] == 'test']; HL, HT = Half([rows[i] for i in learn]), Half([rows[i] for i in test]); at = lambda x, idx: [x[i] for i in idx]
ids = sorted({rows[i]['id'] for i in learn}); random.Random('fold').shuffle(ids); foldA = set(ids[::2]); FA, FB = [i for i in learn if rows[i]['id'] in foldA], [i for i in learn if rows[i]['id'] not in foldA]
conf = [r['conf'] for r in rows]; cc = centre(rows, conf, learn); say('kinds scored:', list(HT.kinds), '| facts right in one wording and wrong in another, testing half:', len(HT.facts))
print(f"confidence, testing half: {HT.raw(at(conf, test)):.3f} | at the same confidence {HT.matched(at(conf, test)):.3f} (should be near 0.5) | within one fact {HT.within(at(cc, test)):.3f}")
PARTS = [(m, p, l, None) for m in ('layer', 'attn', 'mlp') for p in range(2) for l in range(NL)] + [('head', p, l, h) for p in range(2) for l in range(NL) for h in range(H)]
load = lambda m, p, l, h: (OUT[m][:, p, l] if h is None else OUT[m][:, p, l, h]).to(DEV).float(); NAME = {'layer': 'layer', 'attn': 'attention block', 'mlp': 'MLP', 'head': 'head'}
label = lambda m, p, l, h, what: f"{NAME[m]} {l}{'' if h is None else f'.{h}'}, {WHERE[p]}, {what}"


def directions(x, idx, marks=None):
    """average right minus wrong output over these rows, plain and scaled"""
    w = torch.tensor(weights(marks if marks is not None else [rows[i] for i in idx]), device=DEV); d = w @ x[idx]; return d, d / (x[idx].var(0) + 1e-6)


SC, SIGN = {}, {}   # {name: (learning score at the same confidence, score of every row)}
def add(name, x, score=None):
    x = centre(rows, x, learn); s = score if score is not None else HL.matched(at(x, learn)); SC[name] = (s, x)
    if score is None and s < .5:   # nothing was fitted, so the learning half only decides which way round it goes
        SC[name] = (1 - s, [-v for v in x])


DIFF = {}
for m, p, l, h in PARTS:
    x = load(m, p, l, h); full = directions(x, learn); half_ = {f: directions(x, idx) for f, idx in (('A', FA), ('B', FB))}; DIFF[m, p, l, h] = float(full[0].norm() / x[learn].norm(dim=-1).mean())
    for n, what in enumerate(('average difference', 'scaled difference')):
        cross = torch.zeros(N, device=DEV); cross[FB] = x[FB] @ half_['A'][n]; cross[FA] = x[FA] @ half_['B'][n]; sc = []
        for idx in (FA, FB):
            v = centre(rows, cross.tolist(), idx); sc.append(Half([rows[i] for i in idx]).matched(at(v, idx)))
        add(label(m, p, l, h, what), (x @ full[n]).tolist(), score=mean([s for s in sc if s is not None]))
    add(label(m, p, l, h, 'size'), x.norm(dim=-1).tolist())
for m in ('attn', 'mlp'):
    for l in range(NL):
        add(label(m, 1, l, None, 'push'), PUSH[m][:, l].tolist())
for l in range(NL):
    for h in range(H):
        add(label('head', 1, l, h, 'push'), PUSH['head'][:, l, h].tolist()); add(f'head {l}.{h}, attention to the subject', LOOK[:, l, h].tolist())
say(len(SC), 'measures scored'); res = {}
for n, (s, x) in SC.items():
    t = at(x, test); res[n] = dict(learn=s, raw=HT.raw(t), matched=HT.matched(t), within=HT.within(t))
rng = random.Random(1); luck = []
for b in range(4 if args.selftest else 20):
    fake = stats.shuffled([rows[i] for i in learn], rng); best = 0
    for part in PARTS[:6 * NL]:
        x = load(*part); t = centre(rows, (x @ directions(x, learn, fake)[0]).tolist(), learn); best = max(best, HT.matched(at(t, test)))
    luck.append(best)
say('shuffled marks done')
print('\nHow well does each part tell right from made-up, on facts it has not seen? (0.5 = coin toss) all answers / at the same confidence | size of the average difference, % of the output')
print('          ' + ''.join(f'{f"{NAME[m]}, {WHERE[p]}":>26s}' for p in range(2) for m in ('layer', 'attn', 'mlp')))
for l in range(NL):
    print(f'layer {l:2d}  ' + ''.join(f"{res[label(m, p, l, None, 'average difference')]['raw']:>12.2f} / {res[label(m, p, l, None, 'average difference')]['matched']:.2f} |{100 * DIFF[m, p, l, None]:3.0f}%" for p in range(2) for m in ('layer', 'attn', 'mlp')))
print('with shuffled marks, the best layer, attention block or MLP reaches, at the same confidence:', ' '.join(f'{x:.2f}' for x in sorted(luck)))
print('\nthe 15 best measures by the learning half | testing half: all answers / same confidence / within one fact')
for n in sorted(res, key=lambda n: -res[n]['learn'])[:15]:
    v = res[n]; print(f"  learning {v['learn']:.2f} | {v['raw']:.2f} / {v['matched']:.2f} / {v['within']:.2f}  {n}")
for what in ('push', 'size', 'attention to the subject'):
    n = max([m for m in res if m.endswith(what)], key=lambda m: res[m]['learn']); v = res[n]; print(f"  best {what}: learning {v['learn']:.2f} | {v['raw']:.2f} / {v['matched']:.2f} / {v['within']:.2f}  {n}")
pick = max(res, key=lambda n: res[n]['learn']); t = at(SC[pick][1], test); B = 100 if args.selftest else 1000; ci = {h: HT.boot(h, t, B) for h in ('raw', 'matched', 'within')}; v = res[pick]; t1 = v['matched'] >= .65 and ci['matched'][0] > .5; t2 = v['within'] >= .60 and ci['within'][0] > .5
show = lambda h: f'{v[h]:.3f} [{ci[h][0]:.3f}, {ci[h][1]:.3f}]'
print(f"\nCHOSEN PART: {pick}\n  all answers {show('raw')}\nTEST 1 at the same confidence {show('matched')} -> {'PASS' if t1 else 'fail'}\nTEST 2 within one fact {show('within')} (confidence alone: {HT.within(at(cc, test)):.3f}) -> {'PASS' if t2 else 'fail'}", flush=True)

# ------------------------------------------------------------ 4. part C: does adding the difference matter?
GOLD = {}
for i in {r['id'] for r in rows}:
    GOLD[i] = {tok(' ' + g, add_special_tokens=False)['input_ids'][0] for g in BY[i]['gold']}
def difference(p, l, marks):
    x = load('layer', p, l, None)[learn]; out = {}
    for k in HL.kinds:
        idx = [n for n, r in enumerate(marks) if r['kind'] == k]; out[k] = (torch.tensor(weights([marks[n] for n in idx]), device=DEV) @ x[idx])
    return out
fakes = [stats.shuffled([rows[i] for i in learn], random.Random(f'fake|{b}')) for b in range(3)]
def add_to(idx, p, l, size, fake=None):
    """[(row, does the true answer come first, did the answer change)] after adding the difference; fake: use a difference from shuffled marks, made the same length"""
    D = difference(p, l, [rows[i] for i in learn])
    if fake is not None:
        F = difference(p, l, fake); D = {k: F[k] * D[k].norm() / (F[k].norm() + 1e-9) for k in D}
    out = []
    for b in batches([rows[i]['seq'] for i in idx], 64):
        js = [idx[n] for n in b]; top = answer([rows[j]['seq'] for j in js], [(l, rows[j]['span'][1] - 1 if p == 0 else len(rows[j]['seq']) - 1, size * D[rows[j]['kind']]) for j in js]).argmax(-1).tolist(); out += [(j, int(x in GOLD[rows[j]['id']]), int(x != rows[j]['top'][0])) for j, x in zip(js, top)]
    return out
sample = lambda idx, n, s: random.Random(s).sample(idx, min(n, len(idx))); usable = lambda idx: [i for i in idx if not rows[i]['right'] and rows[i]['kind'] in HL.kinds and rows[i]['top'][0] not in GOLD[rows[i]['id']]]
L_, T_ = sample(usable(learn), 30 if args.selftest else 200, 'learn'), sample(usable(test), 40 if args.selftest else 800, 'test'); grid = {}
for p in range(2):
    for l in range(0, NL, 13) if args.selftest else range(NL):
        for size in (1, 4):
            a, b = add_to(L_, p, l, size), add_to(L_, p, l, size, fakes[0]); grid[p, l, size] = (100 * mean([x for _, x, _ in a]), 100 * mean([x for _, x, _ in b]), 100 * mean([x for *_, x in a]), 100 * mean([x for *_, x in b]))
print('\nAdding the difference to made-up answers, learning half: % where the true answer comes first (control) | % where the answer changes (control)')
for (p, l, size), (a, b, x, y) in sorted(grid.items(), key=lambda z: z[1][1] - z[1][0])[:8]:
    print(f'  layer {l}, {WHERE[p]}, {size}x: {a:.0f}% ({b:.0f}%) | {x:.0f}% ({y:.0f}%)')
p, l, size = max(grid, key=lambda g: grid[g][0] - grid[g][1]); real = {j: (x, y) for j, x, y in add_to(T_, p, l, size)}; ctrl = defaultdict(list)
for f in fakes:
    for j, x, y in add_to(T_, p, l, size, f):
        ctrl[j].append((x, y))
by = defaultdict(list)
for j in T_:
    by[rows[j]['id']].append(real[j][0] - mean([x for x, _ in ctrl[j]]))
g = list(by.values()); rng = random.Random(2); boot = [100 * mean([x for f in rng.choices(g, k=len(g)) for x in f]) for _ in range(B)]; gain = 100 * mean([x for f in g for x in f]); c5 = stats.interval(boot); t5 = gain >= 3 and c5[0] > 0
good = sample([i for i in test if rows[i]['right'] and rows[i]['kind'] in HL.kinds], 40 if args.selftest else 400, 'good'); hurt = 100 * mean([y for *_, y in add_to(good, p, l, size)])
print(f"TEST 5 layer {l}, {WHERE[p]}, {size}x, {len(T_)} made-up answers: the true answer comes first {100 * mean([x for x, _ in real.values()]):.1f}%, control {100 * mean([x for c in ctrl.values() for x, _ in c]):.1f}%; gain {gain:.1f} [{c5[0]:.1f}, {c5[1]:.1f}] -> {'PASS' if t5 else 'fail'}; the answer changes {100 * mean([y for _, y in real.values()]):.0f}%, control {100 * mean([y for c in ctrl.values() for _, y in c]):.0f}%; right answers that change: {hurt:.0f}%")
json.dump(dict(measures=res, luck=luck, size={' '.join(map(str, k)): v for k, v in DIFF.items()}, pick=pick, ci=ci, grid={f'{WHERE[p]} {l} {s}': v for (p, l, s), v in grid.items()}, part_c=dict(gain=gain, ci=c5, hurt=hurt), chosen=SC[pick][1]), open(f'{args.out}/map.json', 'w'))
say('finished')
