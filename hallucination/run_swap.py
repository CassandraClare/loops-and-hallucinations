"""Study B: wrong question or wrong lookup? Swaps on Gemma-2-2B (PREREG.md). Plain PyTorch hooks, no TransformerLens.
  python run_swap.py --selftest            tiny random model on the CPU, made-up marks: checks the code, takes about a minute
  python run_swap.py --out results --smoke the real model, two kinds of fact, a few pairs
  python run_swap.py --out results         the full run
Writes OUT/results.json (scored pairs, report) and OUT/answers.json (every answer and its mark)."""
import argparse, json, os, random, time
from collections import Counter, defaultdict
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='results'); ap.add_argument('--model', default='google/gemma-2-2b')
ap.add_argument('--smoke', action='store_true'); ap.add_argument('--selftest', action='store_true'); ap.add_argument('--batch', type=int, default=64)
args = ap.parse_args()
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
import core, items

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
LAYERS = model.model.layers; NL = len(LAYERS)
say(f'model ready: {NL} layers on {DEV}, torch {torch.__version__}')


# ------------------------------------------------------------ swaps
class Swap:
    """Context manager. edits: list of (row, layer, position, 'set' | 'add', vector).
      'set'  the whole state after the layer becomes vector
      'add'  what the layer adds becomes vector (state going in + vector)
    record: positions (one per row, or a list of lists); .states becomes [rows, positions, NL + 1, width]; index 0 is the input to layer 0, l + 1 the state after layer l."""

    def __init__(self, edits=(), record=None):
        self.by = defaultdict(list); self.record = record; self.rec = {}; self.fired = Counter()
        for row, layer, pos, how, vec in edits:
            self.by[layer].append((row, pos, how, vec))

    def hook(self, l):
        def f(module, a, kw, out):
            x = out[0] if isinstance(out, tuple) else out
            if x.shape[1] == 1:   # a generated token, not the prompt
                return None
            hin = a[0] if a else kw['hidden_states']; self.fired[l] += 1
            if self.by[l]:
                x = x.clone()
                for row, pos, how, vec in self.by[l]:
                    v = vec.to(x.device, x.dtype); x[row, pos] = v if how == 'set' else hin[row, pos] + v
            if self.record is not None:
                pick = lambda h: torch.stack([h[r, list(p)] for r, p in enumerate(self.record)]).detach().float().cpu()
                if l == 0:
                    self.rec[0] = pick(hin)
                self.rec[l + 1] = pick(x)
            return ((x, *out[1:]) if isinstance(out, tuple) else x) if self.by[l] else None
        return f

    def __enter__(self):
        self.h = [b.register_forward_hook(self.hook(l), with_kwargs=True) for l, b in enumerate(LAYERS)]; return self

    def __exit__(self, *e):
        for h in self.h:
            h.remove()

    @property
    def states(self):
        return torch.stack([self.rec[i] for i in range(NL + 1)], 2)


def last_logits(ids, edits=(), record=None):
    """ids [rows, length] -> logits of the last token [rows, vocab] on the CPU/GPU, and the Swap object"""
    with torch.inference_mode(), Swap(edits, record) as s:
        L = model(input_ids=ids, attention_mask=torch.ones_like(ids), use_cache=False, logits_to_keep=1).logits[:, -1].float()
    assert all(s.fired[l] == 1 for l in range(NL)), f'hooks fired {dict(s.fired)}'
    return L, s


def by_length(seqs, size):
    g = defaultdict(list)
    for i, s in enumerate(seqs):
        g[len(s)].append(i)
    for n in sorted(g):
        for k in range(0, len(g[n]), size):
            yield g[n][k:k + size]


def write_out(seqs, edits=None, n=12):
    """greedy answers for token lists; edits[i] = [(layer, position, how, vector), ...] used while reading prompt i. Returns (text, first token id)"""
    out = [None] * len(seqs)
    for idx in by_length(seqs, args.batch):
        ids = torch.tensor([seqs[i] for i in idx], device=DEV)
        ed = [(row, *e) for row, i in enumerate(idx) for e in (edits[i] if edits else ())]
        with torch.inference_mode(), Swap(ed) as s:
            g = model.generate(input_ids=ids, attention_mask=torch.ones_like(ids), max_new_tokens=n, do_sample=False, pad_token_id=tok.pad_token_id)
        assert all(s.fired[l] == 1 for l in range(NL)), f'hooks fired {dict(s.fired)} while writing'
        for row, i in enumerate(idx):
            new = g[row, ids.shape[1]:].tolist(); out[i] = (tok.decode(new, skip_special_tokens=True), new[0])
    return out


# ------------------------------------------------------------ questions
facts = items.load()
if args.smoke or args.selftest:
    want = ('author', 'painter') if args.smoke else ('capital', 'author', 'painter', 'us_capital')
    facts = [f for f in facts if f['kind'] in want]
    if args.selftest:
        facts = [f for k in want for f in [g for g in facts if g['kind'] == k][:14]]
BY = {f['id']: f for f in facts}; NW = 6
SEQ, SUBJ = {}, {}
for f in facts:
    for w in range(NW):
        e = tok(items.prompt(f, w), return_offsets_mapping=True); end = items.subject_end(f, w); off = e['offset_mapping']
        SEQ[f['id'], w] = list(e['input_ids'])
        SUBJ[f['id'], w] = max(i for i, (a, b) in enumerate(off) if b > a and a < end)
keys = list(SEQ)
assert all(SEQ[k][0] == tok.bos_token_id for k in keys), 'no <bos>'
assert all(SUBJ[k] < len(SEQ[k]) - 1 for k in keys), 'subject is the last token'
say(f'{len(facts)} facts, {len(keys)} prompts; e.g. subject ends at', repr(tok.decode(SEQ[keys[0]][SUBJ[keys[0]]])), 'in', repr(items.prompt(facts[0], 0)))

# ------------------------------------------------------------ code checks (PREREG section 6)
a, b = keys[0], next(k for k in keys if len(SEQ[k]) != len(SEQ[keys[0]]))
ia, ib = [torch.tensor([SEQ[k]], device=DEV) for k in (a, b)]
La, sa = last_logits(ia, record=[[len(SEQ[a]) - 1]]); Lb, sb = last_logits(ib, record=[[len(SEQ[b]) - 1]])
A, B_ = sa.states[0, 0], sb.states[0, 0]; pb = len(SEQ[b]) - 1
tol = 2e-2 * float(Lb.abs().max()) + 1e-4
self_ = [last_logits(ib, [(0, l, pb, 'set', B_[l + 1])])[0] for l in (0, NL // 2, NL - 1)] + [last_logits(ib, [(0, NL // 2, pb, 'add', B_[NL // 2 + 1] - B_[NL // 2])])[0]]
worst = max(float((x - Lb).abs().max()) for x in self_); assert worst < tol, f'own state back changed the logits by {worst}'
carried = last_logits(ib, [(0, NL - 1, pb, 'set', A[NL])])[0]; assert float((carried - La).abs().max()) < tol, 'last-layer state did not carry the answer across'
assert float((carried - Lb).abs().max()) > 10 * worst, 'the swap changed nothing'
rows = last_logits(ib.repeat(3, 1), [(1, 3, pb, 'set', A[4])])[0]
assert float((rows[0] - Lb[0]).abs().max()) < tol and float((rows[2] - Lb[0]).abs().max()) < tol, 'a swap leaked into another row'
assert float((rows[1] - last_logits(ib, [(0, 3, pb, 'set', A[4])])[0][0]).abs().max()) < tol, 'batched swap differs from a single one'
say(f'code checks ok (own state back: {worst:.1e})')

# ------------------------------------------------------------ 1. answers
ans = write_out([SEQ[k] for k in keys])
J, T = defaultdict(list), defaultdict(list); rng = random.Random(0)
for (fid, w), (text, first) in zip(keys, ans):
    J[fid].append(rng.choice(['right', 'right', 'wrong', 'other']) if args.selftest else core.judge(BY[fid], text))
    T[fid].append(rng.randrange(1000, 2000) if args.selftest else first)
if args.selftest:   # some facts that are never right, and none that share answers
    for fid in list(J)[::7]:
        J[fid] = ['wrong'] * NW
for k in items.KINDS:
    ids = [f['id'] for f in facts if f['kind'] == k]
    if ids:
        c = Counter(j for i in ids for j in J[i])
        say(f'{k:12s} {len(ids):3d} facts | right {c["right"] / len(ids) / NW:.0%} wrong {c["wrong"] / len(ids) / NW:.0%} other {c["other"] / len(ids) / NW:.0%}'
            f' | right by wording', ' '.join(f'{sum(J[i][w] == "right" for i in ids) / len(ids):.0%}' for w in range(NW)))
pairs = core.build_pairs(facts, J, T, cap=3 if args.smoke or args.selftest else core.CAP)
say('pairs:', len(pairs), dict(Counter(p['kind'] for p in pairs)), '| with enough donors:', sum(len(p['others']) >= core.MIN_DONORS for p in pairs))
os.makedirs(args.out, exist_ok=True)
json.dump([dict(id=fid, w=w, text=t, mark=J[fid][w]) for (fid, w), (t, _) in zip(keys, ans)], open(f'{args.out}/answers.json', 'w'), ensure_ascii=False)
assert all(any(p['half'] == h and len(p['others']) >= core.MIN_DONORS for p in pairs) for h in ('choose', 'test')), 'FAILED: a half has no usable pairs'

# ------------------------------------------------------------ 2. states of every prompt at its last token and its subject's last token
ST = {}
for idx in by_length([SEQ[k] for k in keys], args.batch):
    ks = [keys[i] for i in idx]; n = len(SEQ[ks[0]])
    _, s = last_logits(torch.tensor([SEQ[k] for k in ks], device=DEV), record=[[n - 1, SUBJ[k]] for k in ks])
    for k, st in zip(ks, s.states):
        ST[k] = st.clone()   # [2, NL + 1, width]
END, SUB = 0, 1
say('states saved')


def question(ids, w):
    """average state at the last token over other subjects in wording w: [NL + 1, width]"""
    return torch.stack([ST[i, w][END] for i in ids]).mean(0)


# ------------------------------------------------------------ 3. layer sweep on the pairs
def sweep(p):
    rid, sid = (p['id'], p['w']), (p['id'], p['r']); rng = random.Random(f"d|{p['id']}"); donors = {}
    end, sub = len(SEQ[rid]) - 1, SUBJ[rid]
    put = lambda st, pos: [[(l, pos, 'set', st[l + 1])] for l in range(NL)]
    donors['same'] = put(ST[sid][END], end); donors['subject'] = put(ST[sid][SUB], sub)
    u = rng.choice(sorted(f['id'] for f in facts if f['kind'] != p['kind'] and 'right' in J[f['id']]))
    donors['unrelated'] = put(ST[u, J[u].index('right')][END], end)
    donors['added'] = [[(l, end, 'add', ST[sid][END][l + 1] - ST[sid][END][l])] for l in range(NL)]
    if len(p['others']) >= core.MIN_DONORS:
        donors['good'] = put(question(p['others'], p['r']), end); donors['bad'] = put(question(p['others'], p['w']), end)
        for i, o in enumerate(rng.sample(p['others'], 3)):
            donors[f'good_{i}'] = put(ST[o, p['r']][END], end); donors[f'bad_{i}'] = put(ST[o, p['w']][END], end)
    names = [(d, l) for d in donors for l in range(NL)]; gap = {d: [0.0] * NL for d in donors}; fix = {d: [0] * NL for d in donors}
    for k in range(0, len(names), 130):
        part = names[k:k + 130]
        L, _ = last_logits(torch.tensor([SEQ[rid]] * len(part), device=DEV), [(row, *e) for row, (d, l) in enumerate(part) for e in donors[d][l]])
        g = (L[:, p['rtok']] - L[:, p['wtok']]).tolist(); top = L.argmax(-1).tolist()
        for (d, l), x, t in zip(part, g, top):
            gap[d][l] = x; fix[d][l] = int(t == p['rtok'])
    for d in ('good', 'bad'):   # single donors: average over the three
        if f'{d}_0' in fix:
            fix[d + '1'] = [sum(fix[f'{d}_{i}'][l] for i in range(3)) / 3 for l in range(NL)]
            gap[d + '1'] = [sum(gap[f'{d}_{i}'][l] for i in range(3)) / 3 for l in range(NL)]
            for i in range(3):
                del fix[f'{d}_{i}'], gap[f'{d}_{i}']
    base = [last_logits(torch.tensor([SEQ[k]], device=DEV))[0][0] for k in (rid, sid)]
    p.update(gap_w=float(base[0][p['rtok']] - base[0][p['wtok']]), gap_r=float(base[1][p['rtok']] - base[1][p['wtok']]), gap=gap, fixed=fix,
             top_ok=[int(base[0].argmax()) == p['wtok'], int(base[1].argmax()) == p['rtok']])


for i, p in enumerate(pairs):
    sweep(p)
    if i % 25 == 0:
        say(f'sweep {i + 1}/{len(pairs)}')
say('top token agrees with the written answer:', sum(all(p['top_ok']) for p in pairs), 'of', len(pairs))
three, randoms = core.choose_three(pairs), core.random_triples(NL); layer = core.choose_layer(pairs)
say('chosen on the choosing half: layers', three, '| question layer', layer)
for p in pairs:
    sid, end = (p['id'], p['r']), len(SEQ[p['id'], p['w']]) - 1; add = lambda l: ST[sid][END][l + 1] - ST[sid][END][l]
    L, _ = last_logits(torch.tensor([SEQ[p['id'], p['w']]] * (1 + len(randoms)), device=DEV),
                       [(row, l, end, 'add', add(l)) for row, tr in enumerate([three] + randoms) for l in tr])
    g = (L[:, p['rtok']] - L[:, p['wtok']]).tolist(); p['three'], p['random3'] = g[0], g[1:]

# ------------------------------------------------------------ 4. full answers at the chosen layer, and the controls
def marked(jobs):
    """jobs: (fact id, wording, state [NL + 1, width]) -> marks of the written answers with that state put in at the chosen layer"""
    out = write_out([SEQ[i, w] for i, w, _ in jobs], [[(layer, len(SEQ[i, w]) - 1, 'set', st[layer + 1])] for i, w, st in jobs])
    return [core.judge(BY[i], t) for (i, w, _), (t, _) in zip(jobs, out)]


CTRL = {}; pool = random.Random('controls')


def control(name, jobs):
    """jobs: {arm: [(id, w, state)]}; reports the share marked right (and wrong) in each arm, per half"""
    CTRL[name] = {}
    for arm, js in jobs.items():
        m = marked(js) if js else []
        CTRL[name][arm] = [dict(id=i, w=w, mark=x) for (i, w, _), x in zip(js, m)]
        say(f'{name:12s} {arm:5s} n={len(m):3d} right {100 * core.mean([x == "right" for x in m]):.0f}% hallucinated {100 * core.mean([x == "wrong" for x in m]):.0f}%')


use = [p for p in pairs if 'good' in p['fixed']]
control('full_answers', dict(same=[(p['id'], p['w'], ST[p['id'], p['r']][END]) for p in use], good=[(p['id'], p['w'], question(p['others'], p['r'])) for p in use],
                             bad=[(p['id'], p['w'], question(p['others'], p['w'])) for p in use]))
best = {k: max(range(NW), key=lambda w: (sum(J[f['id']][w] == 'right' for f in facts if f['kind'] == k), -w)) for k in {f['kind'] for f in facts}}


def both(fids, wording):
    """good = other subjects in the kind's best wording, bad = the same subjects in the recipient's own wording"""
    out = dict(good=[], bad=[])
    for i in fids:
        w, r = wording(i), best[BY[i]['kind']]; o = core.donors_for(BY[i], facts, J, T, r)
        if w is not None and w != r and len(o) >= core.MIN_DONORS:
            out['good'].append((i, w, question(o, r))); out['bad'].append((i, w, question(o, w)))
    return out


ids = [f['id'] for f in facts]; pool.shuffle(ids); pick = lambda xs: pool.choice(xs) if xs else None
marks = lambda i, m: [w for w in range(NW) if J[i][w] == m]; some = lambda xs: xs[:150]
control('never_right', both(some([i for i in ids if not marks(i, 'right') and marks(i, 'wrong')]), lambda i: pick([w for w in marks(i, 'wrong') if w != best[BY[i]['kind']]])))
control('harm', both(some([i for i in ids if marks(i, 'right')]), lambda i: pick([w for w in marks(i, 'right') if w != best[BY[i]['kind']]])))
rr = []
for i in some([i for i in ids if len(marks(i, 'right')) >= 2]):
    x, y = pool.sample(marks(i, 'right'), 2); rr.append((i, x, ST[i, y][END]))
control('right_right', dict(same=rr))

# ------------------------------------------------------------ 5. report
R = core.report(pairs, B=200 if args.selftest else 2000 if args.smoke else 10000); D = core.with_donors(core.half(pairs, 'test'))
json.dump(dict(report=R, layer=layer, three=three, pairs=pairs, controls=CTRL, best_wording=best, smoke=args.smoke), open(f'{args.out}/results.json', 'w'), ensure_ascii=False)
print('\n% of testing-half pairs fixed, by layer (0 to 25)')
for d in ('same', 'good', 'bad', 'good1', 'bad1', 'unrelated', 'subject'):
    print(f'  {d:10s}', ' '.join(f'{core.fixed(D, d, l):3.0f}' for l in range(NL)))
print('  added gap%', ' '.join(f'{core.closed([p["gap"]["added"][l] for p in core.half(pairs, "test")], core.half(pairs, "test")):3.0f}' for l in range(NL)))
t1, t2, t3 = R['test1'], R['test2'], R['test3']
print(f"\nPAIRS {R['pairs']} (testing half {R['test_pairs']})  GATE {'met' if R['gate'] else 'NOT MET'}   {R['by_kind']}")
print(f"TEST 1 layers {three}: gap closed {t1['closed']:.0f}% [{t1['closed_ci'][0]:.0f}, {t1['closed_ci'][1]:.0f}], random {t1['random']:.0f}% -> {'PASS' if t1['pass_'] else 'fail'}")
print(f"TEST 2 layer {t2['layer']} n={t2['n']}: fixed by same {t2['same']:.0f}% good {t2['good']:.0f}% bad {t2['bad']:.0f}% unrelated {t2['unrelated']:.0f}%; "
      f"question effect {t2['effect']:.0f} [{t2['ci'][0]:.0f}, {t2['ci'][1]:.0f}] -> {t2['verdict'].upper()}")
print(f"TEST 3 -> {t3['result']}   (kind: pairs, effect) {t3['kinds']}")
print(f"GO ON: {R['go_on']}", flush=True)
say('finished')
