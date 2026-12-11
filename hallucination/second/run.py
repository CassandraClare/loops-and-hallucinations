"""Does the misread question hold on other models? (PREREG.md) Plain PyTorch hooks; the code up to the swaps is the repeat test's.
  python run.py --selftest                                          tiny random model on the CPU with made-up marks: checks the code
  python run.py --model allenai/OLMo-2-1124-7B --out results/olmo7b  one model
Needs facts.json. Writes OUT/results.json and OUT/answers.json."""
import argparse, json, os, random, time
from collections import Counter, defaultdict
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='results'); ap.add_argument('--model', default='google/gemma-2-2b'); ap.add_argument('--data', default='facts.json')
ap.add_argument('--selftest', action='store_true'); ap.add_argument('--batch', type=int, default=64); args = ap.parse_args()
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
import questions as q, score, second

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
LAYERS = model.model.layers; NL = len(LAYERS); LAYER, EARLY = second.layers(NL); BOS = [tok.bos_token_id] if args.selftest or 'gemma' in args.model else []   # OLMo-2 adds no start token
say(f'{args.model} ready: {NL} layers (main {LAYER}, early {EARLY}) on {DEV}, torch {torch.__version__}')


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
    facts = [f for k in ('author', 'capital', 'father') for f in [g for g in facts if g['kind'] == k][:60]]
BY = {f['id']: f for f in facts}; SEQ = {(f['id'], w): tok(q.prompt(f, w))['input_ids'] for f in facts for w in range(NW)}; keys = list(SEQ)
assert all(SEQ[k][:len(BOS)] == BOS for k in keys)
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
pairs = score.build_pairs(facts, J, T, cap=40 if args.selftest else score.CAP); say('pairs:', len(pairs), dict(Counter(p['kind'] for p in pairs)))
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
def swap(seq, states):
    """the first word after putting each state in, at every layer: {name: [first token per layer]}"""
    top = []
    for st in states.values():
        L, _ = look(torch.tensor([seq] * NL, device=DEV), [(l, l, st[l]) for l in range(NL)]); top.append(L.argmax(-1).tolist())
    return dict(zip(states, top))


for n, p in enumerate(pairs):
    i, r, w = p['id'], p['r'], p['w']; third = [v for v in range(NW) if v != w and J[i][v] == 'wrong']; also = [v for v in range(NW) if v != r and J[i][v] == 'right']; qs = lambda v: question(p['others'], v)
    p['third'] = random.Random(f'third|{i}').choice(third) if third else None; p['also'] = random.Random(f'also|{i}').choice(also) if also else None
    p['fix'] = {a: [int(t == p['rtok']) for t in x] for a, x in swap(SEQ[i, w], {'good': qs(r), 'bad': qs(w), **({'third': qs(p['third'])} if third else {})}).items()}
    p['broken'] = {a: [int(t != p['rtok']) for t in x] for a, x in swap(SEQ[i, r], {'failing': qs(w), 'working': qs(p['also']), 'own': qs(r)}).items()} if also else None
    if n % 50 == 0:
        say(f'swaps {n + 1}/{len(pairs)}')

# ------------------------------------------------------------ 4. full answers at the main layer
for arm, key in (('good', 'r'), ('third', 'third'), ('bad', 'w')):
    P = [p for p in pairs if p[key] is not None]; out = write_out([SEQ[p['id'], p['w']] for p in P], [[(LAYER, question(p['others'], p[key])[LAYER])] for p in P])
    for p, (text, _) in zip(P, out):
        p.setdefault('full', {})[arm] = int(q.judge(BY[p['id']], text) == 'right'); p.setdefault('text', {})[arm] = text
say('full answers written')

# ------------------------------------------------------------ 5. report
R = second.report(pairs, NL, B=200 if args.selftest else 10000); json.dump(dict(model=args.model, report=R, pairs=pairs), open(f'{args.out}/results.json', 'w'), ensure_ascii=False)
wrong = [(i, w) for i, w in keys if J[i][w] == 'wrong']; print(f"\nclear answers: {sum(J[i][w] == 'right' for i, w in keys)} right, {len(wrong)} wrong; of the wrong ones, {100 * sum('right' in J[i] for i, _ in wrong) / max(1, len(wrong)):.0f}% are right in another wording")
second.show(R, args.model); A = {(i, w): t for (i, w), (t, _) in zip(keys, ans)}; print('12 pairs to check by hand (right wording -> wrong wording | accepted):')
for p in random.Random(7).sample(pairs, min(12, len(pairs))):
    print(f"  {p['id']}: {A[p['id'], p['r']][:28]!r} -> {A[p['id'], p['w']][:34]!r} | {BY[p['id']]['gold'][:2]}")
say('finished')
