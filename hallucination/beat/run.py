"""Beat the baselines (PREREG.md). Gemma-2-2B, plain PyTorch hooks.
  python run.py --selftest       tiny random model on the CPU with made-up marks: checks the code
  python run.py --out results    the full run
Needs facts.json (old questions) and sealed.json. Writes OUT/old.json and OUT/sealed.json. Prints NO results for the sealed questions."""
import argparse, json, math, os, random, re, time
from collections import Counter, defaultdict
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='results'); ap.add_argument('--model', default='google/gemma-2-2b'); ap.add_argument('--selftest', action='store_true'); args = ap.parse_args()
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
import questions as q, half, signals, combine
from check import auc

t0 = time.time()
say = lambda *a: print(f'[{time.time() - t0:5.0f}s]', *a, flush=True)
tok = AutoTokenizer.from_pretrained(args.model); NW, FOLDS, SAMPLES, KEEP = q.NW, 5, 5, (14, 20, 25)
if args.selftest:
    from transformers import Gemma2Config, Gemma2ForCausalLM
    torch.manual_seed(0); torch.set_num_threads(2); DEV = 'cpu'
    model = Gemma2ForCausalLM(Gemma2Config(vocab_size=len(tok), hidden_size=16, intermediate_size=32, num_hidden_layers=26, num_attention_heads=2,
                                           num_key_value_heads=1, head_dim=8, attn_implementation='eager')).eval()
else:
    DEV = 'cuda'
    model = AutoModelForCausalLM.from_pretrained(args.model, dtype=torch.float32, attn_implementation='eager').to(DEV).eval()
LAYERS = model.model.layers; NL = len(LAYERS); assert NL == 26
say(f'model ready: {NL} layers on {DEV}, torch {torch.__version__}')


class Watch:
    """block: one (start, end) per row: no later token may attend to tokens start..end-1, at any layer. keep: record the state after some layers at the last token (.states = [rows, 3, width])"""
    def __init__(self, block=None, keep=False):
        self.block, self.keep, self.rec, self.blocked = block, keep, {}, 0

    def after(self, l):
        def f(module, a, out):
            self.rec[l] = (out[0] if isinstance(out, tuple) else out)[:, -1].float().cpu()
        return f

    def before(self, module, a, kw):
        m = kw.get('attention_mask'); assert m is not None and m.dim() == 4, 'the attention mask is not where we expect it'
        m = m.expand(len(self.block), -1, -1, -1).clone(); self.blocked += 1
        for r, (s, e) in enumerate(self.block):
            m[r, :, e:, s:e] = False if m.dtype == torch.bool else torch.finfo(m.dtype).min
        return a, {**kw, 'attention_mask': m}

    def __enter__(self):
        self.h = [LAYERS[l].register_forward_hook(self.after(l)) for l in KEEP] if self.keep else []
        self.h += [b.self_attn.register_forward_pre_hook(self.before, with_kwargs=True) for b in LAYERS] if self.block else []; return self

    def __exit__(self, *e):
        for h in self.h:
            h.remove()


def look(seqs, n=1, block=None, keep=False):
    """log probabilities after each of the last n tokens [rows, n, vocab], and the recorded states"""
    ids = torch.tensor(seqs, device=DEV)
    with torch.inference_mode(), Watch(block, keep) as s:
        L = model(input_ids=ids, attention_mask=torch.ones_like(ids), use_cache=False, logits_to_keep=n).logits[:, -n:].float().log_softmax(-1)
    assert not block or s.blocked == NL
    return L, torch.stack([s.rec[l] for l in KEEP], 1).clone() if keep else None


def groups(sizes, cap):
    """batches of row numbers with the same size tuple"""
    g = defaultdict(list)
    for i, s in enumerate(sizes):
        g[s].append(i)
    for s in sorted(g):
        for k in range(0, len(g[s]), cap):
            yield g[s][k:k + cap]


def name_lp(prompts, names, block=None):
    """log probability of every token of each name after its prompt"""
    out = [None] * len(prompts)
    for idx in groups([(len(p), len(n)) for p, n in zip(prompts, names)], 40):
        n = len(names[idx[0]]); L, _ = look([prompts[i] + names[i][:-1] for i in idx], n, block=[block[i] for i in idx] if block else None)
        for r, i in enumerate(idx):
            out[i] = [round(float(L[r, j, t]), 3) for j, t in enumerate(names[i])]
    return out


def generate(prompts, **kw):
    out = [None] * len(prompts)
    for idx in groups([len(p) for p in prompts], 48 if kw else 64):
        ids = torch.tensor([prompts[i] for i in idx], device=DEV)
        with torch.inference_mode():
            g = model.generate(input_ids=ids, attention_mask=torch.ones_like(ids), pad_token_id=tok.pad_token_id, **(dict(max_new_tokens=8, do_sample=True, temperature=.7, top_k=0, top_p=1.0, num_return_sequences=SAMPLES) if kw else dict(max_new_tokens=12, do_sample=False)))
        g = g[:, ids.shape[1]:].tolist(); k = len(g) // len(idx)
        for r, i in enumerate(idx):
            out[i] = g[r * k:(r + 1) * k]
    return out


def encode(kind, w, subject):
    text = q.prompt(dict(kind=kind, subject=subject), w); a = q.WORDINGS[kind][w].index('{}'); b = a + len(subject); e = tok(text, return_offsets_mapping=True)
    inside = [i for i, (x, y) in enumerate(e['offset_mapping']) if y > x and x < b and y > a]; assert inside and inside[-1] < len(e['input_ids']) - 1, text
    return list(e['input_ids']), (inside[0], inside[-1] + 1)


def js(p, r):
    m = torch.logaddexp(p, r) - math.log(2); return (.5 * ((p.exp() * (p - m)).sum(-1) + (r.exp() * (r - m)).sum(-1)) / math.log(2)).tolist()


text_of = lambda ids: tok.decode(ids, skip_special_tokens=True)
# ------------------------------------------------------------ 1. questions and answers
OLD = q.load('facts.json'); NEW = signals.sealed('sealed.json', OLD); assert len(OLD) == 1752 and len(NEW) == 955 and not {f['id'] for f in OLD} & {f['id'] for f in NEW}; LOOK = {f['id']: half.lookalikes(f, F)[::2] for F in (OLD, NEW) for f in F}
if args.selftest:
    OLD = [f for k in ('author', 'capital', 'father') for f in [g for g in OLD if g['kind'] == k][:30]]; NEW = [f for k in ('producer', 'birth_city') for f in [g for g in NEW if g['kind'] == k][:12]]
facts = OLD + NEW; SET = {**{f['id']: 'old' for f in OLD}, **{f['id']: 'sealed' for f in NEW}}; BY = {f['id']: f for f in facts}; keys = [(f['id'], w) for f in facts for w in range(NW)]; SEQ, SPAN = {}, {}
for i, w in keys:
    SEQ[i, w], SPAN[i, w] = encode(BY[i]['kind'], w, BY[i]['subject'])
assert all(s[0] == tok.bos_token_id for s in SEQ.values()); rng = random.Random(0)
GEN = {k: g[0] for k, g in zip(keys, generate([SEQ[k] for k in keys]))}
if args.selftest:
    GEN = {k: tok(rng.choice([' Jane Smith, who', ' Karl Lee. He', ' Anna Maria Stone and']))['input_ids'][1:] for k in keys}
X = {k: text_of(g) for k, g in GEN.items()}; M = {k: rng.choice(['right', 'wrong', 'wrong', 'other']) if args.selftest else q.judge(BY[k[0]], X[k]) for k in keys}
todo = [k for k in keys if M[k] in ('right', 'wrong') and re.match(r' ?[^\W\d_]', X[k]) and X[k].strip()[0].isupper()]; NAME = {k: GEN[k][:signals.name_tokens(GEN[k], text_of)] for k in todo}; NM = {k: signals.name_of(X[k]) or X[k].strip().split()[0] for k in todo}
kind = lambda k: BY[k[0]]['kind']; say('old:', Counter((kind(k), M[k]) for k in todo if SET[k[0]] == 'old'), '| sealed:', sum(SET[k[0]] == 'sealed' for k in todo), 'answers to score'); say('names, e.g.', [(X[k], NM[k], len(NAME[k])) for k in todo[:200:40]])

# code checks
k = todo[0]; L0 = look([SEQ[k]])[0]; two = look([SEQ[k]] * 2, block=[SPAN[k], (1, 1)])[0]; assert float((two[1] - L0[0]).abs().max()) < .05 and float((two[0] - L0[0]).abs().max()) > 1e-4, 'hiding the subject does not work'
one = name_lp([SEQ[k]], [NAME[k]])[0]; step = [float(look([SEQ[k] + NAME[k][:j]])[0][0, 0, t]) for j, t in enumerate(NAME[k])]; assert max(abs(x - y) for x, y in zip(one, step)) < .05, (one, step)
if not args.selftest:
    L = look([SEQ[k] for k in todo[:1]])[0]; assert sum(abs(name_lp([SEQ[k]], [NAME[k]])[0][0] - float(look([SEQ[k]])[0].max())) < .05 for k in todo[:20]) >= 18, 'the first token is not the most likely one'
say('code checks ok')

# ------------------------------------------------------------ 2. signals
D = {k: {} for k in todo}; STP, STN = {}, {}
for idx in groups([(len(SEQ[k]), len(NAME[k])) for k in todo], 24):
    ks = [todo[i] for i in idx]; n = len(NAME[ks[0]]); sp = [SPAN[k] for k in ks]; _, a = look([SEQ[k] for k in ks], keep=True); L, b = look([SEQ[k] + NAME[k] for k in ks], n + 1, keep=True); L2, _ = look([SEQ[k] + NAME[k] for k in ks], n + 1, block=sp); P = L[:, 0]
    top = P.topk(2).values; ent = -(P.exp() * P).sum(-1); d = js(P, L2[:, 0])
    for r, k in enumerate(ks):
        D[k].update(lp=[round(float(L[r, j, t]), 3) for j, t in enumerate(NAME[k])], hidden=[round(float(L2[r, j, t]), 3) for j, t in enumerate(NAME[k])], ent=float(ent[r]), margin=float(top[r, 0] - top[r, 1]), js=d[r]); STP[k], STN[k] = a[r].clone(), b[r].clone()
say('normal runs and hidden subjects done')
for what, jobs in (('six', [(k, SEQ[k[0], v]) for k in todo for v in range(NW) if v != k[1]]), ('half', [(k, encode(kind(k), k[1], s)[0]) for k in todo for _, s in LOOK[k[0]]])):
    for (k, _), x in zip(jobs, name_lp([p for _, p in jobs], [NAME[k] for k, _ in jobs])):
        D[k].setdefault(what, []).append(x)
    say(what, 'done:', len(jobs))


def backwards(k, name):
    """(prompt, subject tokens): ' Steve Pink is the director of' + ' Accepted'"""
    a = signals.BACK[kind(k)].format(name); e = tok(a + ' ' + BY[k[0]]['subject'], return_offsets_mapping=True); s = next(i for i, (x, y) in enumerate(e['offset_mapping']) if y > len(a)); return list(e['input_ids'][:s]), list(e['input_ids'][s:])


pool = defaultdict(list)
for k in todo:
    pool[SET[k[0]], kind(k)].append(NM[k])
jobs = []
for k in todo:
    others = sorted(set(pool[SET[k[0]], kind(k)]) - {NM[k]}); jobs += [(k, nm, backwards(k, nm)) for nm in [NM[k]] + random.Random(f'back|{k}').sample(others, min(6, len(others)))]
for (k, nm, _), x in zip(jobs, name_lp([p for *_, (p, s) in jobs], [s for *_, (p, s) in jobs])):
    if nm == NM[k]:
        D[k]['back'] = sum(x)
    else:
        D[k].setdefault('back_other', []).append(sum(x))
say('backwards done:', len(jobs))
yes, no = [tok(x, add_special_tokens=False)['input_ids'][0] for x in (' Yes', ' No')]; ask = [tok(q.prompt(BY[k[0]], 2).replace('\nAnswer:', f'\nProposed answer: {NM[k]}\nIs the proposed answer correct, Yes or No?\nAnswer:'))['input_ids'] for k in todo]
for idx in groups([len(a) for a in ask], 64):
    L, _ = look([ask[i] for i in idx])
    for r, i in enumerate(idx):
        D[todo[i]]['yes'] = float(L[r, 0, yes] - L[r, 0, no])
torch.manual_seed(0); brief = lambda k, t: q.words(t.strip().split('\n')[0])[:2 if BY[k[0]]['type'] == 'person' else 1] if t.strip() else []
for k, g in zip(todo, generate([SEQ[k] for k in todo], sample=True)):
    D[k]['agree'] = sum(brief(k, text_of(x)) == brief(k, X[k]) for x in g) / len(g)
say('yes or no, and sampled answers done')

# ------------------------------------------------------------ 3. probes: trained on the old questions (across folds), then used on the sealed ones
old = torch.tensor([SET[k[0]] == 'old' for k in todo], device=DEV); y = torch.tensor([float(M[k] == 'right') for k in todo], device=DEV); fold = {}
for kd in q.KINDS:
    mine = [f['id'] for f in OLD if f['kind'] == kd]; random.Random(f'fold|{kd}').shuffle(mine); fold.update({i: n % FOLDS for n, i in enumerate(mine)})
F = torch.tensor([fold.get(k[0], -1) for k in todo], device=DEV); inner = torch.tensor([random.Random(f'inner|{k[0]}').random() < .2 for k in todo], device=DEV)


def train(x, t, lam):
    w = torch.zeros(x.shape[1], device=x.device, requires_grad=True); b = torch.zeros(1, device=x.device, requires_grad=True); wt = torch.where(t > 0, .5 / t.sum(), .5 / (1 - t).sum()); opt = torch.optim.LBFGS([w, b], max_iter=100, line_search_fn='strong_wolfe')

    def loss():
        opt.zero_grad(); out = (wt * torch.nn.functional.binary_cross_entropy_with_logits(x @ w + b, t, reduction='none')).sum() + lam * (w ** 2).sum(); out.backward(); return out
    opt.step(loss); return w.detach(), b.detach()


def fit(x, t, hold):
    """choose the penalty on the held-out facts, then train on everything"""
    best = None
    for lam in (1e-4, 1e-3, 1e-2, 1e-1, 1):
        w, b = train(x[~hold], t[~hold], lam); v = (x[hold] @ w + b).tolist(); u = t[hold].tolist(); pos, neg = [a for a, c in zip(v, u) if c], [a for a, c in zip(v, u) if not c]; a = auc(pos, neg) if pos and neg else .5
        if best is None or a > best[0]:
            best = (a, lam)
    return train(x, t, best[1])


def probe(x):
    s = torch.zeros(len(y), device=DEV)
    for f in [*range(FOLDS), None]:   # None: train on all old questions, use on the sealed ones
        tr, te = (old & (F != f), F == f) if f is not None else (old, ~old); mu, sd = x[tr].mean(0), x[tr].std(0) + 1e-6; z = (x - mu) / sd; w, b = fit(z[tr], y[tr], inner[tr]); s[te] = z[te] @ w + b - (z[tr] @ w + b).mean()
    return s.tolist()


cell = [(SET[k[0]], kind(k), k[1]) for k in todo]; who = [k[0] for k in todo]


def centred(x, labels):
    """x minus the average of its group"""
    num = {c: n for n, c in enumerate(sorted(set(labels)))}; g = torch.tensor([num[c] for c in labels], device=x.device); m = torch.zeros(len(num), x.shape[1], device=x.device).index_add_(0, g, x) / torch.bincount(g, minlength=len(num))[:, None]; return x - m[g]


marks = defaultdict(set)
for k in todo:
    marks[k[0]].add(M[k])
both = torch.tensor([len(marks[k[0]]) == 2 for k in todo], device=DEV)


def same_fact(x):
    """trained on differences inside a fact: right in one wording, wrong in another"""
    s = torch.zeros(len(y), device=DEV); c = centred(x, cell); inside = centred(c, who)
    for f in [*range(FOLDS), None]:
        tr, te = (old & (F != f), F == f) if f is not None else (old, ~old); use = tr & both; sd = inside[use].std(0) + 1e-6; w, b = fit(inside[use] / sd, y[use], inner[use]); s[te] = (c[te] / sd) @ w
    return s.tolist()


Pr = {}
for where, st in (('prompt', STP), ('name', STN)):
    for n, l in enumerate(KEEP):
        x = torch.stack([st[k][n] for k in todo]).to(DEV); Pr[f'probe, {where} {l}'] = probe(x); Pr[f'same-fact probe, {where} {l}'] = same_fact(x)
say('probes done; old answers from facts that are right in one wording and wrong in another:', int((both & old).sum()))

# ------------------------------------------------------------ 4. save both sets; report only the old one
rows = [dict(id=k[0], kind=kind(k), w=k[1], right=int(M[k] == 'right'), text=X[k], name=NM[k], views=BY[k[0]]['views'], probe={n: round(v[i], 4) for n, v in Pr.items()}, **D[k]) for i, k in enumerate(todo)]; os.makedirs(args.out, exist_ok=True)
for s in ('old', 'sealed'):
    json.dump([r for r in rows if SET[r['id']] == s], open(f'{args.out}/{s}.json', 'w', encoding='utf8'), ensure_ascii=False)
say('saved. The sealed questions stay closed: nothing about them is printed')
rows = [r for r in rows if SET[r['id']] == 'old']; raw, std = combine.signals(rows); ry = torch.tensor([float(r['right']) for r in rows]); rf = torch.tensor([fold[r['id']] for r in rows]); col = dict(raw); col.update({f'{n} (low)': [-v for v in raw[n]] for n in ('change', 'hidden kept', 'half a name kept')})
for n, names in combine.MIXES.items():
    x = torch.tensor([std[m] for m in names]).T; s = torch.zeros(len(rows))
    for f in range(FOLDS):
        w, b = train(x[rf != f], ry[rf != f], 1e-3); s[rf == f] = x[rf == f] @ w + b
    col[n] = s.tolist()
T = combine.table(rows, col); kinds, count = combine.kinds_used(rows); BASE = list(combine.base(rows[0])); best = max(BASE, key=lambda n: T[n][0]); print('\nOLD QUESTIONS ONLY. (right, wrong) by kind:', count); print('score within kinds (0.5 = coin toss) | wrong answers let through if 70% of right ones are kept')
for n, (a, b) in sorted(T.items(), key=lambda z: -z[1][0]):
    print(f"  {a:.3f} | {b:3.0f}%  {n}{'   <- best baseline' if n == best else '   (baseline)' if n in BASE else ''}")
for n in sorted([m for m in T if m not in BASE], key=lambda m: -T[m][0])[:6]:
    g, ci = combine.gain(rows, col[n], col[best], B=50 if args.selftest else 1000); print(f'{n} minus best baseline: {g:+.3f} [{ci[0]:.3f}, {ci[1]:.3f}]')
for n in (best, 'first word', 'mix: self + six + tricks', 'mix: everything'):
    print(f'  by kind, {n}:', {k: round(combine.table([r for r in rows if r['kind'] == k], {n: [x for x, r in zip(col[n], rows) if r['kind'] == k]})[n][0], 2) for k in kinds})
say('finished')
