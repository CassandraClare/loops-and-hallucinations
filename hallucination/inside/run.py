"""Asking again on the inside (PREREG.md). Gemma-2-2B, plain PyTorch hooks.
  python run.py --selftest       tiny random model on the CPU with made-up marks: checks the code
  python run.py --out results    the full run
Needs facts.json, old_answers.json and old_results.json from the repeat test. Writes OUT/results.json."""
import argparse, json, os, random, re, time
from collections import Counter, defaultdict
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='results'); ap.add_argument('--model', default='google/gemma-2-2b'); ap.add_argument('--selftest', action='store_true')
ap.add_argument('--batch', type=int, default=64); args = ap.parse_args()
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
import questions as q, score, check
from check import LAYERS_IN, MAIN

t0 = time.time()
say = lambda *a: print(f'[{time.time() - t0:5.0f}s]', *a, flush=True)
tok = AutoTokenizer.from_pretrained(args.model); NW, MIN_VEC = q.NW, 5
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


class Swap:   # as in the repeat test
    """edits: (row, layer, state): the state after that layer, at the last prompt token, becomes `state`. With record=True, .states = [rows, NL, width] at the last token"""
    def __init__(self, edits=(), record=False):
        self.by, self.record, self.rec, self.fired = defaultdict(list), record, {}, Counter()
        for row, l, vec in edits:
            self.by[l].append((row, vec))

    def hook(self, l):
        def f(module, a, out):
            x = out[0] if isinstance(out, tuple) else out
            if x.shape[1] == 1:   # a generated token, not the prompt
                return None
            self.fired[l] += 1
            if self.by[l]:
                x = x.clone()
                for row, vec in self.by[l]:
                    x[row, -1] = vec.to(x.device, x.dtype)
            if self.record:
                self.rec[l] = x[:, -1].float().cpu()
            return ((x, *out[1:]) if isinstance(out, tuple) else x) if self.by[l] else None
        return f

    def __enter__(self):
        self.h = [b.register_forward_hook(self.hook(l)) for l, b in enumerate(LAYERS)]; return self

    def __exit__(self, *e):
        for h in self.h:
            h.remove()

    @property
    def states(self):
        return torch.stack([self.rec[l] for l in range(NL)], 1)


def look(ids, edits=(), record=False):
    with torch.inference_mode(), Swap(edits, record) as s:
        L = model(input_ids=ids, attention_mask=torch.ones_like(ids), use_cache=False, logits_to_keep=1).logits[:, -1].float()
    assert all(s.fired[l] == 1 for l in range(NL)), f'hooks fired {dict(s.fired)}'
    return L, s.states.clone() if record else None


def batches(seqs, size):
    g = defaultdict(list)
    for i, s in enumerate(seqs):
        g[len(s)].append(i)
    for n in sorted(g):
        for k in range(0, len(g[n]), size):
            yield g[n][k:k + size]


def write_out(seqs, n=11):
    out = [None] * len(seqs)
    for idx in batches(seqs, args.batch):
        ids = torch.tensor([seqs[i] for i in idx], device=DEV)
        with torch.inference_mode():
            g = model.generate(input_ids=ids, attention_mask=torch.ones_like(ids), max_new_tokens=n, do_sample=False, pad_token_id=tok.pad_token_id)
        for row, i in enumerate(idx):
            out[i] = g[row, ids.shape[1]:].tolist()
    return out


# ------------------------------------------------------------ 1. facts, and the repeat test's answers and pairs
facts = q.load('facts.json')
if args.selftest:
    facts = [f for k in ('author', 'capital') for f in [g for g in facts if g['kind'] == k][:60]]
BY = {f['id']: f for f in facts}; keys = [(f['id'], w) for f in facts for w in range(NW)]; SEQ = {(i, w): tok(q.prompt(BY[i], w))['input_ids'] for i, w in keys}
assert all(SEQ[k][0] == tok.bos_token_id for k in keys)
J, X = defaultdict(list), {}; rng = random.Random(0)
if args.selftest:
    for i, w in keys:
        J[i].append(rng.choice(['right', 'wrong', 'wrong', 'other'])); X[i, w] = ' Name'
else:
    old = {(a['id'], a['w']): a for a in json.load(open('old_answers.json'))}; assert set(old) == set(keys), 'the saved answers are for other questions'
    for i, w in keys:
        a = old[i, w]; J[i].append(a['mark']); X[i, w] = a['text']; assert q.judge(BY[i], a['text']) == a['mark'], a

# ------------------------------------------------------------ 2. every prompt's own state and first token
ST, T = {}, {}
for idx in batches([SEQ[k] for k in keys], args.batch):
    ks = [keys[i] for i in idx]; L, st = look(torch.tensor([SEQ[k] for k in ks], device=DEV), record=True); top = L.argmax(-1).tolist()
    for k, x, t in zip(ks, st, top):
        ST[k], T[k] = x.clone(), t
if args.selftest:
    for k in keys:
        T[k] = rng.randrange(1000, 2000)
else:
    same = sum(X[k].strip().startswith(tok.decode([T[k]]).strip()) for k in keys) / len(keys); assert same > .97, f'first tokens match the saved answers only {same:.1%} of the time'
    say(f'first tokens match the saved answers {same:.1%} of the time')
k = keys[1]; ids = torch.tensor([SEQ[k]], device=DEV); L0 = look(ids)[0]; tol = 2e-2 * float(L0.abs().max()) + 1e-4
worst = max(float((look(ids, [(0, l, ST[k][l])])[0] - L0).abs().max()) for l in (0, MAIN, NL - 1)); assert worst < tol, f'own state back changed the logits by {worst}'
assert float((look(ids, [(0, 2, ST[keys[-1]][2])])[0] - L0).abs().max()) > 5 * worst, 'the swap changed nothing'
say(f'{len(facts)} facts, states saved, code checks ok (own state back: {worst:.1e})')

# ------------------------------------------------------------ 3. test A: the good wording against a third wording that also fails
pairs = score.build_pairs(facts, J, {f['id']: [T[f['id'], w] for w in range(NW)] for f in facts}, cap=3) if args.selftest else json.load(open('old_results.json'))['pairs']; A, odd = [], []
for p in pairs:
    i, w = p['id'], p['w']; third = [v for v in range(NW) if v != w and J[i][v] == 'wrong']
    if not args.selftest:
        odd += [i] * ((T[i, p['r']], T[i, w]) != (p['rtok'], p['wtok']))
    if not third:
        continue
    v = random.Random(f'third|{i}').choice(third); arms = {n: torch.stack([ST[o, x] for o in p['others']]).mean(0) for n, x in (('good', p['r']), ('third', v), ('bad', w))}
    L, _ = look(torch.tensor([SEQ[i, w]] * (NL * 3), device=DEV), [(a * NL + l, l, s[l]) for a, s in enumerate(arms.values()) for l in range(NL)]); top = L.argmax(-1).tolist()
    A.append(dict(id=i, kind=p['kind'], r=p['r'], w=w, third=v, fixed={n: [int(top[a * NL + l] == p['rtok']) for l in range(NL)] for a, n in enumerate(arms)}))
    if not args.selftest:   # the same swap as in the repeat test, so it must give the same result
        odd += [i] * (sum(x != y for x, y in zip(A[-1]['fixed']['good'], p['fixed']['good'])) > 2)
say('test A:', len(A), 'pairs with a third failing wording; different from the repeat test:', sorted(set(odd)))
assert len(set(odd)) <= .05 * len(pairs), 'the repeat test is not reproduced'

# ------------------------------------------------------------ 4. question vectors from the learning half
half = {}
for kind in q.KINDS:
    mine = [f['id'] for f in facts if f['kind'] == kind]; random.Random(f'half|{kind}').shuffle(mine)
    for n, i in enumerate(mine):
        half[i] = 'learn' if n < len(mine) // 2 else 'test'
Q, size = {}, {}
for kind in q.KINDS:
    for w in range(NW):
        ids = [f['id'] for f in facts if f['kind'] == kind and half[f['id']] == 'learn' and J[f['id']][w] == 'right']; size[kind, w] = len(ids)
        if len(ids) >= MIN_VEC:
            Q[kind, w] = torch.stack([ST[i, w] for i in ids]).mean(0)
say('right answers behind each question vector:', {kd: [size[kd, w] for w in range(NW)] for kd in q.KINDS})

# ------------------------------------------------------------ 5. asking again: every clear answer in the testing half
todo = [(i, w) for i, w in keys if half[i] == 'test' and J[i][w] in ('right', 'wrong') and re.match(r' ?[^\W\d_]', X[i, w]) and X[i, w].strip()[0].isupper()
        and (BY[i]['kind'], w) in Q and sum((BY[i]['kind'], v) in Q for v in range(NW) if v != w) >= 2]
rows = {}
for idx in batches([SEQ[k] for k in todo], 5):
    ids, edits, plan = [], [], []
    for n in idx:
        i, w = todo[n]; kind = BY[i]['kind']; vs = [v for v in range(NW) if v != w and (kind, v) in Q]; start = len(ids); ids.append(SEQ[i, w])   # the normal run
        edits.append((len(ids), NL - 1, Q[kind, w][NL - 1])); ids.append(SEQ[i, w])                                                              # nobody there
        for l in LAYERS_IN:
            for v in vs:
                edits.append((len(ids), l, Q[kind, v][l])); ids.append(SEQ[i, w])
        plan.append((i, w, start, len(vs)))
    L, _ = look(torch.tensor(ids, device=DEV), edits); LP = L.log_softmax(-1)
    for i, w, s, m in plan:
        t = T[i, w]; lp = LP[s:s + 2 + m * len(LAYERS_IN), t].tolist(); at = s + 2 + LAYERS_IN.index(MAIN) * m
        new = int(torch.cat([LP[s:s + 1], LP[at:at + m]]).exp().mean(0).argmax())
        rows[i, w] = dict(id=i, kind=BY[i]['kind'], w=w, right=int(J[i][w] == 'right'), conf=lp[0], nobody=lp[1], inside={l: sum(lp[2 + a * m:2 + a * m + m]) / m for a, l in enumerate(LAYERS_IN)}, new=new, vote=None)
say(len(rows), 'testing-half answers asked again')

# really rewording: the same first token in the five other real wordings
want = defaultdict(list)
for i, w in rows:
    want[i].append(w)
real = defaultdict(list); asks = [(i, v) for i in want for v in range(NW)]
for idx in batches([SEQ[k] for k in asks], args.batch):
    ks = [asks[n] for n in idx]; LP = look(torch.tensor([SEQ[k] for k in ks], device=DEV))[0].log_softmax(-1)
    for r, (i, v) in enumerate(ks):
        for w in want[i]:
            if w != v:
                real[i, w].append(float(LP[r, T[i, w]]))
for k, r in rows.items():
    assert len(real[k]) == NW - 1; r['real'] = sum(real[k]) / (NW - 1)

# the vote: where it changes the first token, write the new answer out
changed = [k for k, r in rows.items() if r['new'] != T[k]]
for k, g in zip(changed, write_out([SEQ[k] + [rows[k]['new']] for k in changed])):
    text = tok.decode([rows[k]['new']] + g, skip_special_tokens=True); rows[k].update(text=text, vote=rng.choice(['right', 'wrong', 'other']) if args.selftest else q.judge(BY[k[0]], text))
say(len(changed), 'answers changed by the vote')

# ------------------------------------------------------------ 6. report
rows = list(rows.values()); assert rows and A, 'FAILED: nothing to score'
R = check.report(rows, A, B=100 if args.selftest else 2000); os.makedirs(args.out, exist_ok=True)
json.dump(dict(report=R, rows=rows, pairs=A), open(f'{args.out}/results.json', 'w', encoding='utf8'), ensure_ascii=False); check.show(R)
if not args.selftest:
    print('\nanswers that collapse most when asked again, among the 60% of wrong answers the model is most confident in, and right ones for contrast:')
    for right in (0, 1):
        S = sorted([r for r in rows if r['right'] == right], key=lambda r: -r['conf']); S = sorted(S[:int(.6 * len(S))], key=lambda r: r['inside'][MAIN] - r['conf'])[:8]
        for r in S:
            print(f"  {'right' if right else 'WRONG'} {r['id']} wording {r['w']}: {X[r['id'], r['w']][:30]!r} confidence {r['conf']:.1f} asked again {r['inside'][MAIN]:.1f} | {BY[r['id']]['gold'][:2]}")
say('finished')
