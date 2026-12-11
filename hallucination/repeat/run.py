"""Does "wrong question" hold on new facts? (PREREG.md) Gemma-2-2B, plain PyTorch hooks.
  python run.py --selftest       tiny random model on the CPU with made-up marks: checks the code
  python run.py --out results    the full run
Needs facts.json (made by make_paste.py). Writes OUT/results.json and OUT/answers.json."""
import argparse, json, os, random, time
from collections import Counter, defaultdict
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='results'); ap.add_argument('--model', default='google/gemma-2-2b'); ap.add_argument('--data', default='facts.json')
ap.add_argument('--selftest', action='store_true'); ap.add_argument('--batch', type=int, default=64); args = ap.parse_args()
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
import questions as q, score
from score import LAYER, MAX_DONORS

t0 = time.time()
say = lambda *a: print(f'[{time.time() - t0:5.0f}s]', *a, flush=True)
tok = AutoTokenizer.from_pretrained(args.model); NW = q.NW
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


class Swap:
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


def batches(seqs):
    g = defaultdict(list)
    for i, s in enumerate(seqs):
        g[len(s)].append(i)
    for n in sorted(g):
        for k in range(0, len(g[n]), args.batch):
            yield g[n][k:k + args.batch]


def write_out(seqs, edits=None, n=12):
    """greedy answers; edits[i] = a list of (layer, state) used while reading prompt i. Returns [(text, first token)]"""
    out = [None] * len(seqs)
    for idx in batches(seqs):
        ids = torch.tensor([seqs[i] for i in idx], device=DEV); ed = [(row, l, v) for row, i in enumerate(idx) for l, v in (edits[i] if edits else ())]
        with torch.inference_mode(), Swap(ed) as s:
            g = model.generate(input_ids=ids, attention_mask=torch.ones_like(ids), max_new_tokens=n, do_sample=False, pad_token_id=tok.pad_token_id)
        assert all(s.fired[l] == 1 for l in range(NL)), f'hooks fired {dict(s.fired)} while writing'
        for row, i in enumerate(idx):
            new = g[row, ids.shape[1]:].tolist(); out[i] = (tok.decode(new, skip_special_tokens=True), new[0])
    return out


# ------------------------------------------------------------ 1. answers
facts = q.load(args.data)
if args.selftest:
    facts = [f for k in ('author', 'capital', 'father') for f in [g for g in facts if g['kind'] == k][:16]]
BY = {f['id']: f for f in facts}; SEQ = {(f['id'], w): tok(q.prompt(f, w))['input_ids'] for f in facts for w in range(NW)}; keys = list(SEQ)
assert all(SEQ[k][0] == tok.bos_token_id for k in keys)
say(len(facts), 'facts', dict(Counter(f['kind'] for f in facts)), '|', len(keys), 'prompts')
a, b = keys[0], next(k for k in keys if SEQ[k] != SEQ[keys[0]]); ia, ib = [torch.tensor([SEQ[k]], device=DEV) for k in (a, b)]   # code checks
(La, sa), (Lb, sb) = look(ia, record=True), look(ib, record=True); tol = 2e-2 * float(Lb.abs().max()) + 1e-4
worst = max(float((look(ib, [(0, l, sb[0, l])])[0] - Lb).abs().max()) for l in (0, LAYER, NL - 1)); assert worst < tol, f'own state back changed the logits by {worst}'
assert float((look(ib, [(0, NL - 1, sa[0, NL - 1])])[0] - La).abs().max()) < tol, 'the last-layer state did not carry the answer across'
R3 = look(ib.repeat(3, 1), [(1, 2, sa[0, 2])])[0]; assert max(float((R3[i] - Lb[0]).abs().max()) for i in (0, 2)) < tol, 'a swap leaked into another row'
assert float((R3[1] - Lb[0]).abs().max()) > 5 * worst, 'the swap changed nothing'
say(f'code checks ok (own state back: {worst:.1e})')

ans = write_out([SEQ[k] for k in keys]); J, T = defaultdict(list), defaultdict(list); rng = random.Random(0)
for (i, w), (text, first) in zip(keys, ans):
    J[i].append(rng.choice(['right', 'right', 'wrong', 'other']) if args.selftest else q.judge(BY[i], text)); T[i].append(rng.randrange(1000, 2000) if args.selftest else first)
for k in q.KINDS:
    ids = [f['id'] for f in facts if f['kind'] == k]; c = Counter(m for i in ids for m in J[i])
    if ids:
        say(f'{k:10s} {len(ids):3d} facts | right {c["right"] / len(ids) / NW:.0%} wrong {c["wrong"] / len(ids) / NW:.0%} other {c["other"] / len(ids) / NW:.0%} | right by wording',
            ' '.join(f'{sum(J[i][w] == "right" for i in ids) / len(ids):.0%}' for w in range(NW)))
pairs = score.build_pairs(facts, J, T, cap=3 if args.selftest else score.CAP); say('pairs:', len(pairs), dict(Counter(p['kind'] for p in pairs)))
os.makedirs(args.out, exist_ok=True); json.dump([dict(id=i, w=w, text=t, mark=J[i][w]) for (i, w), (t, _) in zip(keys, ans)], open(f'{args.out}/answers.json', 'w'), ensure_ascii=False)
assert pairs, 'FAILED: no pairs'

# ------------------------------------------------------------ 2. the state of every prompt at its last token
ST = {}
for idx in batches([SEQ[k] for k in keys]):
    ks = [keys[i] for i in idx]; _, st = look(torch.tensor([SEQ[k] for k in ks], device=DEV), record=True)
    for k, x in zip(ks, st):
        ST[k] = x.clone()
say('states saved')
question = lambda ids, w: torch.stack([ST[i, w] for i in ids]).mean(0)   # [NL, width]

# ------------------------------------------------------------ 3. swaps
for n, p in enumerate(pairs):
    k = (p['id'], p['w']); u = random.Random(f"u|{p['id']}").choice(sorted(f['id'] for f in facts if f['kind'] != p['kind'] and 'right' in J[f['id']]))
    donors = dict(same=ST[p['id'], p['r']], good=question(p['others'], p['r']), bad=question(p['others'], p['w']), unrelated=ST[u, J[u].index('right')])
    L, _ = look(torch.tensor([SEQ[k]] * (NL * len(donors)), device=DEV), [(i * NL + l, l, st[l]) for i, st in enumerate(donors.values()) for l in range(NL)])
    top = L.argmax(-1).tolist(); gap = (L[:, p['rtok']] - L[:, p['wtok']]).tolist()
    p['fixed'] = {d: [int(top[i * NL + l] == p['rtok']) for l in range(NL)] for i, d in enumerate(donors)}
    p['gap'] = {d: [round(gap[i * NL + l], 3) for l in range(NL)] for i, d in enumerate(donors)}
    if n % 50 == 0:
        say(f'swaps {n + 1}/{len(pairs)}')

# ------------------------------------------------------------ 4. full answers at layer 14
for arm, make in (('same', lambda p: ST[p['id'], p['r']]), ('good', lambda p: question(p['others'], p['r'])), ('bad', lambda p: question(p['others'], p['w']))):
    out = write_out([SEQ[p['id'], p['w']] for p in pairs], [[(LAYER, make(p)[LAYER])] for p in pairs])
    for p, (text, _) in zip(pairs, out):
        p.setdefault('full', {})[arm] = int(q.judge(BY[p['id']], text) == 'right'); p.setdefault('text', {})[arm] = text
say('full answers written')


# ------------------------------------------------------------ 5. how unusual a run looks before it answers (layer 14)
def oddness(i, w):
    """distance from the average right answer in this kind and wording (leaving this fact out), in standard deviations above the right answers' own distances"""
    good = [f['id'] for f in facts if f['kind'] == BY[i]['kind'] and f['id'] != i and J[f['id']][w] == 'right']
    if len(good) < 10:
        return None
    X = torch.stack([ST[g, w][LAYER] for g in good]); n = len(good); total = X.sum(0); cos = torch.nn.functional.cosine_similarity
    own = 1 - cos(X, (total - X) / (n - 1), dim=-1)   # each right answer against the average of the others
    return float((1 - cos(ST[i, w][LAYER], total / n, dim=0) - own.mean()) / (own.std() + 1e-9))


for p in pairs:
    o = [oddness(p['id'], p['w']), oddness(p['id'], p['r'])]; p['odd'] = None if None in o else o

# ------------------------------------------------------------ 6. report
R = score.report(pairs, B=200 if args.selftest else 10000)
json.dump(dict(report=R, pairs=pairs), open(f'{args.out}/results.json', 'w'), ensure_ascii=False); score.show(R, pairs)
A = {(i, w): t for (i, w), (t, _) in zip(keys, ans)}; print('\n30 pairs to check by hand (right wording -> wrong wording | accepted):')
for p in random.Random(7).sample(pairs, min(30, len(pairs))):
    print(f"  {p['id']}: {A[p['id'], p['r']][:28]!r} -> {A[p['id'], p['w']][:34]!r} | {BY[p['id']]['gold'][:2]}")
say('finished')
