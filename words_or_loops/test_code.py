"""Tests that need no Ouro weights: the question maker and the model code on a tiny random model. Run: python test_code.py"""
import random, torch, items as I
from ouro_lite import Ouro


def test_items():
    for name in 'ABC':
        s = I.make_set(name); assert len(s) == I.SEEDS[name][1] and s == I.make_set(name)
        assert len({it['scene'] for it in s}) == len(s)
        for it in s:
            f, h, w, o = it['facts'], it['loops'], it['words'], it['spare']; assert sorted((f, h, w, o)) == list('ABCD')
            assert len(set(it['colour'].values()) | set(it['twin_colour'].values())) == 8
            assert f"{it['who']} has box {f}." in it['scene'] and f"{it['who']} has box {h}." in it['twin_scene'] and f"{it['who']} has box {f}." in it['same_scene']
            al = I.trade(it['scene'], f, h, it['twin_colour']).split('\n'); ws = I.trade(it['scene'], f, w).split('\n'); orig = it['scene'].split('\n')
            assert al[6:] == it['twin_scene'].split('\n')[6:] and sorted(al) == sorted(it['twin_scene'].split('\n')) and [l[:5] for l in al[2:6]] == [l[:5] for l in orig[2:6]]
            assert ws[:6] == orig[:6] and f"{it['who']} has box {w}." in ws and sum(x != y for x, y in zip(ws, orig)) == 2
            a, b, c = (it[k].split('\n') for k in ('scene', 'twin_scene', 'same_scene')); assert len(a) == len(b) == len(c) == 10
            line = [l.startswith(f'Box {o} ') for l in a].index(True)
            assert b[line].startswith(f'Box {h} ') and c[line].startswith(f'Box {f} ')          # twin's answer sits on the spare line
            assert [l.split()[0] for l in a[6:]] == [l.split()[0] for l in b[6:]]               # people in the same order
            assert sum(x != y for x, y in zip(a[6:], b[6:])) == 2 and a[6:] == c[6:]
    assert not {it['scene'] for it in I.make_set('B')} & {it['scene'] for it in I.make_set('C')}


def tiny():
    c = dict(num_hidden_layers=3, total_ut_steps=4, num_attention_heads=2, num_key_value_heads=2, head_dim=8, hidden_size=16, rope_theta=1e6, rope_scaling=None, hidden_act='silu')
    torch.manual_seed(0); w = {'model.embed_tokens.weight': torch.randn(50, 16), 'lm_head.weight': torch.randn(50, 16), 'model.norm.weight': torch.ones(16)}
    for i in range(3):
        p = f'model.layers.{i}.'
        for n in ('input_layernorm', 'input_layernorm_2', 'post_attention_layernorm', 'post_attention_layernorm_2'): w[p + n + '.weight'] = torch.ones(16)
        for n in 'qkvo': w[p + f'self_attn.{n}_proj.weight'] = torch.randn(16, 16)
        for n, s in (('gate', (24, 16)), ('up', (24, 16)), ('down', (16, 24))): w[p + f'mlp.{n}_proj.weight'] = torch.randn(*s)
    return Ouro(cfg=c, weights=w, dtype=torch.float32)


def test_model():
    m = tiny(); x, y = torch.randint(0, 50, (5, 9)), torch.randint(0, 50, (5, 9)); sites = {(t, i) for t in range(4) for i in range(3)}
    base, sv, calls = m.run(x, save=(sites, [2, 3])); assert calls == {0: 4, 1: 4, 2: 4} and base.shape == (4, 5, 50)
    back, _, _ = m.run(x, swap={k: ([2, 3], v) for k, v in sv.items()}); assert torch.equal(base, back)        # own state back: no change
    x2 = x.clone(); x2[:, 5] = (x2[:, 5] + 1) % 50; _, sv2, _ = m.run(x2, save=(sites, [2, 3])); assert all(torch.equal(sv[k], sv2[k]) for k in sv)   # no looking ahead
    by, syall, _ = m.run(y, save=({(2, 1)}, list(range(9))))
    full, _, _ = m.run(x, swap={(2, 1): (list(range(9)), syall[(2, 1)])})
    assert torch.equal(full[2:], by[2:]) and torch.equal(full[:2], base[:2])                                    # swapping everything gives the donor, from that loop on
    plus, _, _ = m.run(x, add={(0, 0): ([2], torch.zeros(5, 1, 16))}); assert torch.equal(plus, base)
    part, _, _ = m.run(x, read=[3, 7]); assert torch.allclose(part, base[..., [3, 7]], atol=1e-5)


for k, f in list(globals().items()):
    if k.startswith('test_'): f(); print('ok', k)
