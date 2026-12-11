"""Head-to-head on hard mistakes (PREREG.md). Gemma-2-2B, plain PyTorch hooks.
  python run.py --selftest       tiny random model on the CPU with made-up marks: checks the code
  python run.py --out results    the full run
Needs facts.json and old_answers.json from the repeat test. Writes OUT/results.json."""
import argparse, json, math, os, random, re, time
from collections import Counter, defaultdict
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='results'); ap.add_argument('--model', default='google/gemma-2-2b'); ap.add_argument('--selftest', action='store_true'); args = ap.parse_args()
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
import questions as q, half, fight, check
from check import auc

t0 = time.time()
say = lambda *a: print(f'[{time.time() - t0:5.0f}s]', *a, flush=True)
tok = AutoTokenizer.from_pretrained(args.model); NW, MIN_VEC, FOLDS, MAIN, SAMPLES = q.NW, 5, 5, 10, 5
SUBJ_SETS, LAST_SETS = {'early': (5, 6, 7), 'middle': (11, 12, 13), 'late': (17, 18, 19)}, (14, 20, 25); SUBJ_LAYERS = sorted(x for s in SUBJ_SETS.values() for x in s)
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
    """edits: (row, layer, state): the state after that layer, at the last prompt token, becomes `state`
    block: one (start, end) per row: no later token may attend to tokens start..end-1, at any layer
    keep: record the last token's state at every layer (.last = [rows, NL, width])
    spans: one (start, end) per row: record the state of token end-1 (.subj = [rows, 9, width]) and the last token's attention to the span (.attn = [rows, NL x heads])"""
    def __init__(self, edits=(), block=None, keep=False, spans=None):
        self.by, self.block, self.keep, self.spans = defaultdict(list), block, keep, spans; self._last, self._subj, self._attn, self.fired, self.blocked = {}, {}, {}, Counter(), Counter()
        for row, l, vec in edits:
            self.by[l].append((row, vec))

    def after_layer(self, l):
        def f(module, a, out):
            x = out[0] if isinstance(out, tuple) else out
            if x.shape[1] == 1:   # a generated token, not the prompt
                return None
            self.fired[l] += 1
            if self.by[l]:
                x = x.clone()
                for row, vec in self.by[l]:
                    x[row, -1] = vec.to(x.device, x.dtype)
            if self.keep:
                self._last[l] = x[:, -1].float().cpu()
            if self.spans and l in SUBJ_LAYERS:
                self._subj[l] = torch.stack([x[r, e - 1] for r, (s, e) in enumerate(self.spans)]).float().cpu()
            return ((x, *out[1:]) if isinstance(out, tuple) else x) if self.by[l] else None
        return f

    def before_attention(self, l):
        def f(module, a, kw):
            m = kw.get('attention_mask'); assert m is not None and m.dim() == 4, 'the attention mask is not where we expect it'
            m = m.expand(len(self.block), -1, -1, -1).clone()
            for r, (s, e) in enumerate(self.block):
                m[r, :, e:, s:e] = False if m.dtype == torch.bool else torch.finfo(m.dtype).min
            self.blocked[l] += 1; return a, {**kw, 'attention_mask': m}
        return f

    def after_attention(self, l):
        def f(module, a, out):
            w = out[1]; assert w is not None, 'no attention weights'
            self._attn[l] = torch.stack([w[r, :, -1, s:e].sum(-1) for r, (s, e) in enumerate(self.spans)]).float().cpu()
        return f

    def __enter__(self):
        self.h = [b.register_forward_hook(self.after_layer(l)) for l, b in enumerate(LAYERS)]
        if self.block:
            self.h += [b.self_attn.register_forward_pre_hook(self.before_attention(l), with_kwargs=True) for l, b in enumerate(LAYERS)]
        if self.spans:
            self.h += [b.self_attn.register_forward_hook(self.after_attention(l)) for l, b in enumerate(LAYERS)]
        return self

    def __exit__(self, *e):
        for h in self.h:
            h.remove()


def look(seqs, **kw):
    """logits after the last token [rows, vocab], and the Watch"""
    ids = torch.tensor(seqs, device=DEV)
    with torch.inference_mode(), Watch(**kw) as s:
        L = model(input_ids=ids, attention_mask=torch.ones_like(ids), use_cache=False, logits_to_keep=1).logits[:, -1].float()
    assert all(s.fired[l] == 1 for l in range(NL)), f'hooks fired {dict(s.fired)}'; assert not s.block or all(s.blocked[l] == 1 for l in range(NL))
    if s.keep:
        s.last = torch.stack([s._last[l] for l in range(NL)], 1).clone()
    if s.spans:
        s.subj = torch.stack([s._subj[l] for l in SUBJ_LAYERS], 1).clone(); s.attn = torch.cat([s._attn[l] for l in range(NL)], 1).clone()
    return L, s


def batches(seqs, size):
    g = defaultdict(list)
    for i, s in enumerate(seqs):
        g[len(s)].append(i)
    for n in sorted(g):
        for k in range(0, len(g[n]), size):
            yield g[n][k:k + size]


def encode(kind, w, subject):
    """token ids, and the (start, end) tokens of the subject"""
    text = q.prompt(dict(kind=kind, subject=subject), w); a = q.WORDINGS[kind][w].index('{}'); b = a + len(subject); e = tok(text, return_offsets_mapping=True)
    inside = [i for i, (x, y) in enumerate(e['offset_mapping']) if y > x and x < b and y > a]; assert inside and inside[-1] < len(e['input_ids']) - 1, text
    return list(e['input_ids']), (inside[0], inside[-1] + 1)


def js(P, Q):
    """Jensen-Shannon divergence of two sets of logits, in bits"""
    p, r = P.log_softmax(-1), Q.log_softmax(-1); m = torch.logaddexp(p, r) - math.log(2); return (.5 * ((p.exp() * (p - m)).sum(-1) + (r.exp() * (r - m)).sum(-1)) / math.log(2)).tolist()


# ------------------------------------------------------------ 1. facts, the repeat test's answers, and every prompt's own state
facts = q.load('facts.json'); assert len(facts) == 1752; LOOK = {f['id']: half.lookalikes(f, facts) for f in facts}
if args.selftest:
    facts = [f for k in ('author', 'capital', 'father') for f in [g for g in facts if g['kind'] == k][:50]]
BY = {f['id']: f for f in facts}; keys = [(f['id'], w) for f in facts for w in range(NW)]; SEQ, SPAN = {}, {}
for i, w in keys:
    SEQ[i, w], SPAN[i, w] = encode(BY[i]['kind'], w, BY[i]['subject'])
assert all(s[0] == tok.bos_token_id for s in SEQ.values())
J, X = defaultdict(list), {}; rng = random.Random(0)
if args.selftest:
    for i, w in keys:
        J[i].append(rng.choice(['right', 'right', 'wrong', 'wrong', 'other'])); X[i, w] = ' Name'
else:
    old = {(a['id'], a['w']): a for a in json.load(open('old_answers.json', encoding='utf8'))}; assert set(old) == set(keys), 'the saved answers are for other questions'
    for i, w in keys:
        J[i].append(old[i, w]['mark']); X[i, w] = old[i, w]['text']
ST, T = {}, {}
for idx in batches([SEQ[k] for k in keys], 64):
    ks = [keys[n] for n in idx]; L, s = look([SEQ[k] for k in ks], keep=True); top = L.argmax(-1).tolist()
    for k, x, t in zip(ks, s.last, top):
        ST[k], T[k] = x.clone(), t
if not args.selftest:
    same = sum(X[k].strip().startswith(tok.decode([T[k]]).strip()) for k in keys) / len(keys); say(f'first tokens match the saved answers {same:.1%} of the time'); assert same > .97, 'the repeat test is not reproduced'

# code checks
k = keys[1]; L0 = look([SEQ[k]])[0]; tol = 2e-2 * float(L0.abs().max()) + 1e-4; worst = max(float((look([SEQ[k]], edits=[(0, l, ST[k][l])])[0] - L0).abs().max()) for l in (0, MAIN, NL - 1))
assert worst < tol, f'own state back changed the logits by {worst}'
assert float((look([SEQ[k]], block=[(1, 1)])[0] - L0).abs().max()) < tol, 'blocking nothing changed the logits'
two = look([SEQ[k]] * 2, block=[SPAN[k], (1, 1)])[0]; assert float((two[0] - L0[0]).abs().max()) > 5 * max(worst, 1e-6), 'hiding the subject changed nothing'
assert float((two[1] - L0[0]).abs().max()) < tol, 'hiding the subject leaked into another row'
_, s = look([SEQ[k]], spans=[SPAN[k]]); assert float(s.attn.min()) >= 0 and 0 < float(s.attn.max()) <= 1 + 1e-3, 'attention weights look wrong'
blocked = look([SEQ[k]], spans=[SPAN[k]], block=[SPAN[k]])[1]; assert float(blocked.attn.max()) < 1e-6, 'the last token still sees the subject'
assert js(L0, L0)[0] < 1e-5 and abs(js(torch.tensor([[99., 0.]]), torch.tensor([[0., 99.]]))[0] - 1) < 1e-4
show = keys[0]; say(f'code checks ok (own state back: {worst:.1e}); hidden words in {q.prompt(BY[show[0]], show[1])!r}:', repr(tok.decode(SEQ[show][SPAN[show][0]:SPAN[show][1]])))

# ------------------------------------------------------------ 2. folds, question vectors, and which answers count
fold = {}
for kind in q.KINDS:
    mine = [f['id'] for f in facts if f['kind'] == kind]; random.Random(f'fold|{kind}').shuffle(mine); fold.update({i: n % FOLDS for n, i in enumerate(mine)})
Q = {}   # (fold, kind, wording): average state of right answers in the other folds
for kind in q.KINDS:
    for w in range(NW):
        for f in range(FOLDS):
            ids = [g['id'] for g in facts if g['kind'] == kind and fold[g['id']] != f and J[g['id']][w] == 'right']
            if len(ids) >= MIN_VEC:
                Q[f, kind, w] = torch.stack([ST[i, w] for i in ids]).mean(0)
vecs = lambda i, w: [v for v in range(NW) if v != w and (fold[i], BY[i]['kind'], v) in Q]
todo = [(i, w) for i, w in keys if J[i][w] in ('right', 'wrong') and re.match(r' ?[^\W\d_]', X[i, w]) and X[i, w].strip()[0].isupper() and (fold[i], BY[i]['kind'], w) in Q and len(vecs(i, w)) >= 2]
say(len(todo), 'answers:', {kd: tuple(sum(BY[i]['kind'] == kd and J[i][w] == m for i, w in todo) for m in ('right', 'wrong')) for kd in q.KINDS})

# ------------------------------------------------------------ 3. what each detector needs
D = {}
for idx in batches([SEQ[k] for k in todo], 32):   # normal run, and with the subject hidden
    ks = [todo[n] for n in idx]; sq, sp = [SEQ[k] for k in ks], [SPAN[k] for k in ks]; L, s = look(sq, spans=sp); L2, _ = look(sq, block=sp); lp = L.log_softmax(-1)
    for r, (k, d) in enumerate(zip(ks, js(L, L2))):
        D[k] = dict(conf=float(lp[r, T[k]]), js=d, subj=s.subj[r].clone(), attn=s.attn[r].clone())
say('subject states, attention and hiding done')
for idx in batches([SEQ[k] for k in todo], 12):   # asking again, and nobody there
    ids, edits, plan = [], [], []
    for n in idx:
        i, w = todo[n]; vs = vecs(i, w); plan.append(((i, w), len(ids), len(vs))); edits.append((len(ids), NL - 1, Q[fold[i], BY[i]['kind'], w][NL - 1])); ids.append(SEQ[i, w])
        for v in vs:
            edits.append((len(ids), MAIN, Q[fold[i], BY[i]['kind'], v][MAIN])); ids.append(SEQ[i, w])
    lp = look(ids, edits=edits)[0].log_softmax(-1)
    for kk, a, m in plan:
        x = lp[a:a + 1 + m, T[kk]].tolist(); D[kk].update(nobody=x[0], asking=sum(x[1:]) / m)
say('asking again and nobody there done')
jobs = [(k, s) for k in todo for _, s in LOOK[k[0]]]; seqs = [encode(BY[k[0]]['kind'], k[1], s)[0] for k, s in jobs]; got = defaultdict(list)
for idx in batches(seqs, 96):
    lp = look([seqs[n] for n in idx])[0].log_softmax(-1)
    for r, n in enumerate(idx):
        got[jobs[n][0]].append(float(lp[r, T[jobs[n][0]]]))
for k in todo:
    assert len(got[k]) == 8; D[k]['half'] = sum(got[k]) / 8
say('half a name done:', len(jobs), 'lookalike questions')
torch.manual_seed(0); brief = lambda i, text: q.words(text.strip().split('\n')[0])[:2 if BY[i]['type'] == 'person' else 1] if text.strip() else []
for idx in batches([SEQ[k] for k in todo], 48):   # five sampled answers
    ks = [todo[n] for n in idx]; ids = torch.tensor([SEQ[k] for k in ks], device=DEV)
    with torch.inference_mode():
        g = model.generate(input_ids=ids, attention_mask=torch.ones_like(ids), max_new_tokens=8, do_sample=True, temperature=.7, top_k=0, top_p=1.0, num_return_sequences=SAMPLES, pad_token_id=tok.pad_token_id)
    for r, k in enumerate(ks):
        texts = [tok.decode(x[ids.shape[1]:].tolist(), skip_special_tokens=True) for x in g[r * SAMPLES:(r + 1) * SAMPLES]]; D[k]['agree'] = sum(brief(k[0], t) == brief(k[0], X[k]) for t in texts) / SAMPLES
say('sampled answers done')

# ------------------------------------------------------------ 4. train and test every detector, across folds
y = torch.tensor([float(J[i][w] == 'right') for i, w in todo], device=DEV); F = torch.tensor([fold[i] for i, w in todo], device=DEV); own = lambda *n: torch.tensor([[D[k][x] for x in n] for k in todo])
feats = {f"their last token's state, layer {l}": torch.stack([ST[k][l] for k in todo]) for l in LAST_SETS}
feats.update({f"their subject's state, {n}": torch.stack([D[k]['subj'][[SUBJ_LAYERS.index(l) for l in ls]].flatten() for k in todo]) for n, ls in SUBJ_SETS.items()})
feats["their attention to the subject"] = torch.stack([D[k]['attn'] for k in todo]); feats[fight.OURS] = own('conf', 'asking', 'nobody', 'half'); feats[fight.NO_HALF] = own('conf', 'asking', 'nobody')
feats = {n: x.float().to(DEV) for n, x in feats.items()}; assert all(torch.isfinite(x).all() for x in feats.values())
inner = torch.tensor([random.Random(f'inner|{i}').random() < .2 for i, w in todo], device=DEV)   # held out inside the training folds to choose the penalty


def train(x, t, lam):
    """logistic regression; both classes weigh the same"""
    w = torch.zeros(x.shape[1], device=x.device, requires_grad=True); b = torch.zeros(1, device=x.device, requires_grad=True); wt = torch.where(t > 0, .5 / t.sum(), .5 / (1 - t).sum())
    opt = torch.optim.LBFGS([w, b], max_iter=100, line_search_fn='strong_wolfe')

    def loss():
        opt.zero_grad(); out = (wt * torch.nn.functional.binary_cross_entropy_with_logits(x @ w + b, t, reduction='none')).sum() + lam * (w ** 2).sum(); out.backward(); return out
    opt.step(loss); return w.detach(), b.detach()


def out_of_fold(x, use):
    """scores for the answers in `use`, each from a detector trained on the other folds"""
    s = torch.zeros(len(y), device=DEV)
    for f in range(FOLDS):
        tr, te = use & (F != f), use & (F == f); mu, sd = x[tr].mean(0), x[tr].std(0) + 1e-6; z = (x - mu) / sd; fit, val = tr & ~inner, tr & inner; best = None
        for lam in (1e-4, 1e-3, 1e-2, 1e-1, 1):
            w, b = train(z[fit], y[fit], lam); v = (z[val] @ w + b).tolist(); t = y[val].tolist(); pos, neg = [a for a, c in zip(v, t) if c], [a for a, c in zip(v, t) if not c]; a = auc(pos, neg) if pos and neg else .5
            if best is None or a > best[0]:
                best = (a, lam)
        w, b = train(z[tr], y[tr], best[1]); s[te] = (z[te] @ w + b) - (z[tr] @ w + b).mean()
    return s.tolist()


rows = [dict(id=i, w=w, kind=BY[i]['kind'], right=int(J[i][w] == 'right'), js=D[i, w]['js'], s={}, views=BY[i]['views'], **{n: D[i, w][n] for n in ('conf', 'asking', 'nobody', 'half', 'agree')}) for i, w in todo]
cut = fight.line(rows)
for setting in ('fair', 'theirs', 'all'):
    keep = {id(r) for r in fight.subset(rows, setting, cut)}; use = torch.tensor([id(r) in keep for r in rows], device=DEV); col = {n: out_of_fold(x, use) for n, x in feats.items()}
    for n, r in enumerate(rows):
        r['s'][setting] = {**{m: c[n] for m, c in col.items()}, 'their probability': r['conf'], 'their page views': r['views'], 'their agreement of samples': r['agree'],
                           'asking again': r['asking'], 'nobody there': r['conf'] - r['nobody'], 'half a name': r['conf'] - r['half'], fight.SHORTCUT: -r['js']}
    say('trained:', setting, f'({int(use.sum())} answers)')

# ------------------------------------------------------------ 5. report
R = fight.report(rows, B=100 if args.selftest else 2000); os.makedirs(args.out, exist_ok=True); json.dump(dict(report=R, rows=rows), open(f'{args.out}/results.json', 'w', encoding='utf8'), ensure_ascii=False); fight.show(R)
if not args.selftest:
    print('\nhard mistakes the model is surest of:')
    for r in sorted([r for r in rows if not r['right'] and r['js'] > cut], key=lambda r: -r['conf'])[:300:20]:
        print(f"  {r['id']}: {X[r['id'], r['w']].strip()[:26]!r} | truth {BY[r['id']]['gold'][0]!r} | confidence {r['conf']:.1f}, with half a name {r['half']:.1f}")
say('finished')
