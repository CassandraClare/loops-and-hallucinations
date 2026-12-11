"""Part B (PREREG.md): circuit tracing with circuit-tracer and the GemmaScope transcoders. Run after run.py. Loading and graph code follow our gender pilot.
  python trace.py --out results [--minutes 90]
Writes OUT/features.json and OUT/graphs.json (after every pair)."""
import argparse, json, os, random, time
from collections import defaultdict
ap = argparse.ArgumentParser(); ap.add_argument('--out', default='results'); ap.add_argument('--minutes', type=float, default=90); ap.add_argument('--limit', type=int, default=0, help='use only this many answers: a quick code test'); ap.add_argument('--nodes', type=int, default=4096); args = ap.parse_args()
import torch
from circuit_tracer import ReplacementModel, attribute
from circuit_tracer.attribution.targets import CustomTarget
import questions as q, stats
from stats import Half, weights, centre, mean, interval

t0 = time.time()
say = lambda *a: print(f'[{time.time() - t0:5.0f}s]', *a, flush=True)
rows = json.load(open(f'{args.out}/rows.json', encoding='utf8')); BY = {f['id']: f for f in q.load('facts.json')}; OUT = args.out
if args.limit:
    rows = random.Random(0).sample(rows, args.limit); OUT = args.out + '/quick'; os.makedirs(OUT, exist_ok=True); stats.MIN_EACH = 1
DEV = os.environ.get('MAP_DEVICE', 'cuda')


def load():
    """the transcoders from the files already downloaded; nothing is fetched"""
    import re, yaml
    from huggingface_hub import hf_hub_download
    from circuit_tracer.utils.hf_utils import load_transcoders
    cfg = yaml.safe_load(open(hf_hub_download('mntss/gemma-scope-transcoders', 'config.yaml', local_files_only=True))); local = []
    for uri in cfg['transcoders']:
        m = re.match(r'hf://([^/]+/[^/]+)/(.+)$', uri); local.append(hf_hub_download(m.group(1), m.group(2), local_files_only=True))
    cfg.update(transcoders=local, repo_id='mntss/gemma-scope-transcoders', revision=None, subfolder=None, scan_name='mntss/gemma-scope-transcoders')
    tc = load_transcoders(cfg, torch.device('cuda'), torch.bfloat16); return ReplacementModel.from_pretrained_and_transcoders('google/gemma-2-2b', tc, device=torch.device('cuda'), dtype=torch.bfloat16)


model = load(); WU = model.unembed.W_U; NL = model.cfg.n_layers; say('transcoders and model ready')
prompt = lambda r: q.prompt(BY[r['id']], r['w'])
for r in rows[:20]:
    assert model.ensure_tokenized(prompt(r)).squeeze().tolist() == r['seq'], 'the two tokenisers disagree'

# ------------------------------------------------------------ features
I, C, V, NF = [], [], [], None
for n, r in enumerate(rows):
    with torch.inference_mode():
        _, act = model.get_activations(prompt(r), sparse=False)   # [layers, tokens, features]
    assert act.shape[1] == len(r['seq']); NF = act.shape[2]
    for p, pos in enumerate((r['span'][1] - 1, len(r['seq']) - 1)):
        x = act[:, pos].float(); j = x.nonzero(); I.append(torch.full((len(j),), n, dtype=torch.int32)); C.append((p * NL * NF + j[:, 0] * NF + j[:, 1]).cpu()); V.append(x[j[:, 0], j[:, 1]].cpu())
    if n % 1000 == 999:
        say(n + 1, 'answers')
I, C, V = torch.cat(I).long(), torch.cat(C), torch.cat(V); learn = [i for i, r in enumerate(rows) if r['half'] == 'learn']; test = [i for i, r in enumerate(rows) if r['half'] == 'test']; HL, HT = Half([rows[i] for i in learn]), Half([rows[i] for i in test]); M = 2 * NL * NF
isl = torch.zeros(len(rows), dtype=torch.bool); isl[learn] = True; k = isl[I]; w = torch.zeros(len(rows), dtype=torch.float64); w[learn] = torch.tensor(weights([rows[i] for i in learn]), dtype=torch.float64)
acc = lambda v: torch.zeros(M, dtype=torch.float64).index_add_(0, C[k], v[k].double()); hits = acc(torch.ones_like(V)); s1, s2 = acc(V), acc(V * V); diff = acc(V * w[I].float()); n = len(learn); sd = (s2 / n - (s1 / n) ** 2).clamp(min=1e-12).sqrt(); z = torch.where(hits >= max(2, .05 * n), diff / sd, torch.zeros_like(diff)); cand = z.abs().topk(min(400, int((z != 0).sum()))).indices.tolist()
say(f'{len(V) / len(rows):.0f} features on per answer, at the two places; {int((z != 0).sum())} common enough to test'); order = torch.argsort(C, stable=True); C, I, V = C[order], I[order], V[order]; F = []
for c in cand:
    a, b = torch.searchsorted(C, c), torch.searchsorted(C, c, right=True); x = torch.zeros(len(rows)); x[I[a:b]] = V[a:b]; x = centre(rows, x.tolist(), learn); s = HL.matched([x[i] for i in learn])
    if s is None:
        continue
    sign = 1 if s >= .5 else -1; x = [sign * v for v in x]; t = [x[i] for i in test]; F.append(dict(place=('subject', 'last')[c // (NL * NF)], layer=c % (NL * NF) // NF, feature=c % NF, more='right' if sign > 0 else 'made-up', learn=max(s, 1 - s), raw=HT.raw(t), matched=HT.matched(t), within=HT.within(t), x=t))
F.sort(key=lambda f: -f['learn']); f2 = lambda v: 'n/a' if v is None else f'{v:.2f}'; print('\nthe 15 best features by the learning half | testing half: all answers / same confidence / within one fact')
for f in F[:15]:
    print(f"  learning {f['learn']:.2f} | {f2(f['raw'])} / {f2(f['matched'])} / {f2(f['within'])}  layer {f['layer']}, {f['place']}, feature {f['feature']}: fires more for {f['more']} answers")
if F:
    ci = HT.boot('matched', F[0]['x'], 20 if args.limit else 1000); print(f"TEST 3 best feature at the same confidence {f2(F[0]['matched'])} [{ci[0]:.3f}, {ci[1]:.3f}] -> {'PASS' if F[0]['matched'] >= .60 and ci[0] > .5 else 'fail'}", flush=True)
json.dump([{k: v for k, v in f.items() if k != 'x'} for f in F], open(f'{OUT}/features.json', 'w')); del I, C, V, s1, s2, diff, sd, z, hits

# ------------------------------------------------------------ graphs
def graph(r):
    """where the answer traces back to: shares that add up to 1"""
    a, others = r['top'][0], r['top'][1:]; vec = (WU[:, a].float() - WU[:, others].float().mean(1)).to(WU.dtype); T = CustomTarget(token_str='answer', prob=1.0, vec=vec)
    g = attribute(prompt=prompt(r), model=model, attribution_targets=[T], batch_size=256, max_feature_nodes=args.nodes, offload='cpu', verbose=False); A = g.adjacency_matrix.float().abs().cpu(); N, np_ = A.shape[0], g.n_pos; feats = g.active_features[g.selected_features].cpu(); ns = feats.shape[0]
    assert np_ == len(r['seq']) and N == ns + NL * np_ + np_ + 1, (N, ns, NL, np_)
    A /= A.sum(1, keepdim=True).clamp(min=1e-10); cur = A[-1].clone(); cur[-1] = 0; total = cur.clone()
    for _ in range(500):
        cur = cur @ A
        if float(cur.sum()) < 1e-6:
            break
        total += cur
    err, words = total[ns:ns + NL * np_].view(NL, np_), total[ns + NL * np_:ns + NL * np_ + np_]; ends = float(err.sum() + words.sum()); s, e = r['span']; layer = torch.zeros(NL).index_add_(0, feats[:, 0].long(), total[:ns]); out = {'the subject': float(err[:, s:e].sum() + words[s:e].sum()) / ends, "the subject's words": float(words[s:e].sum()) / ends, 'the last token': float(err[:, -1].sum() + words[-1]) / ends, 'the start token': float(err[:, 0].sum() + words[0]) / ends,
           'unexplained': float(err.sum()) / ends, 'unexplained, layers 0-9': float(err[:10].sum()) / ends, 'unexplained, layers 10-19': float(err[10:20].sum()) / ends, 'unexplained, layers 20-25': float(err[20:].sum()) / ends, 'active features': len(g.active_features)}
    share = layer / layer.sum().clamp(min=1e-10); out.update({'features, layers 0-9': float(share[:10].sum()), 'features, layers 10-19': float(share[10:20].sum()), 'features, layers 20-25': float(share[20:].sum())}); return out


P = stats.pairs(rows, per_kind=30 if not args.limit else 1)[:150 if not args.limit else 2]; G, t1 = [], time.time(); say(len(P), 'pairs; average confidence, right and made-up:', f"{mean([rows[a]['conf'] for a, _ in P]):.2f} {mean([rows[b]['conf'] for _, b in P]):.2f}")
for n, (a, b) in enumerate(P):
    if time.time() - t1 > 60 * args.minutes:
        say('time limit reached'); break
    ga, gb = graph(rows[a]), graph(rows[b]); torch.cuda.empty_cache(); G.append(dict(kind=rows[a]['kind'], w=rows[a]['w'], right=rows[a]['id'], wrong=rows[b]['id'], g_right=ga, g_wrong=gb)); json.dump(G, open(f'{OUT}/graphs.json', 'w', encoding='utf8'), ensure_ascii=False)
    if n % 10 == 0:
        say(f'{n + 1} pairs traced')
say(len(G), 'pairs of graphs')
if G:
    rng = random.Random(0); print('what the answer traces back to: right | made-up | difference, right minus made-up')
    for m in G[0]['g_right']:
        D = [g['g_right'][m] - g['g_wrong'][m] for g in G]; ci = interval([mean(rng.choices(D, k=len(D))) for _ in range(2000)]); print(f"  {'TEST 4 ' if m == 'the subject' else ''}{m:26s} {mean([g['g_right'][m] for g in G]):8.3f} | {mean([g['g_wrong'][m] for g in G]):8.3f} | {mean(D):+.3f} [{ci[0]:+.3f}, {ci[1]:+.3f}]" + ((' -> PASS' if ci[0] > 0 or ci[1] < 0 else ' -> fail') if m == 'the subject' else ''))
say('finished')
