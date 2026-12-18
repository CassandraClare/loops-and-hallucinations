"""Ouro in plain PyTorch, so that we run no downloaded code and can swap any layer's output in any loop.
Written from modeling_ouro.py (ByteDance/Ouro-1.4B, commit 574fa66, Apache-2.0). Loops and layers count from 0."""
import json, torch, torch.nn.functional as F
from safetensors import safe_open


def rms(x, w, eps=1e-6):
    y = x.float(); y = y * torch.rsqrt(y.pow(2).mean(-1, keepdim=True) + eps)
    return w * y.to(x.dtype)


class Ouro:
    def __init__(self, folder=None, device='cpu', dtype=torch.bfloat16, cfg=None, weights=None):
        self.cfg = cfg or json.load(open(f'{folder}/config.json')); self.device, self.dtype = device, dtype
        if weights is None:
            weights = {}
            with safe_open(f'{folder}/model.safetensors', 'pt') as f:
                for k in f.keys():
                    weights[k] = f.get_tensor(k).to(device=device, dtype=dtype)
        self.w = weights; c = self.cfg
        self.n_layers, self.n_loops, self.heads, self.hd = c['num_hidden_layers'], c['total_ut_steps'], c['num_attention_heads'], c['head_dim']
        assert c['num_key_value_heads'] == self.heads and not c['rope_scaling'] and c['hidden_act'] == 'silu'
        self.inv = 1.0 / (c['rope_theta'] ** (torch.arange(0, self.hd, 2).float() / self.hd))

    def _rope(self, T):
        fr = torch.outer(torch.arange(T).float(), self.inv); e = torch.cat((fr, fr), -1)
        return e.cos().to(self.device, self.dtype), e.sin().to(self.device, self.dtype)

    def _layer(self, i, h, cos, sin, t=0, fz=None, mem=None, att=None):
        p, w = f'model.layers.{i}.', self.w
        B, T, D = h.shape
        x = rms(h, w[p + 'input_layernorm.weight'])
        q, k, v = (F.linear(x, w[p + f'self_attn.{n}_proj.weight']).view(B, T, self.heads, self.hd).transpose(1, 2) for n in 'qkv')
        if fz:  # freeze: hold the last position's query ('q') or every position's keys and values ('kv') at loop fz[...]'s values
            if fz.get('q') is not None:
                if t == fz['q']: mem[('q', i)] = q[:, :, -1:].clone()
                elif t > fz['q']: q = torch.cat((q[:, :, :-1], mem[('q', i)]), 2)
            if fz.get('kv') is not None:
                if t == fz['kv']: mem[('k', i)], mem[('v', i)] = k.clone(), v.clone()
                elif t > fz['kv']: k, v = mem[('k', i)], mem[('v', i)]
        rot = lambda t: t * cos + torch.cat((-t[..., self.hd // 2:], t[..., :self.hd // 2]), -1) * sin
        if att is not None:  # attention from the last position, averaged over heads: (batch, tokens)
            sc = (rot(q)[:, :, -1:] @ rot(k).transpose(-1, -2)).float() / self.hd ** 0.5
            att.append(sc.softmax(-1)[:, :, 0].mean(1).cpu())
        a = F.scaled_dot_product_attention(rot(q), rot(k), v, is_causal=True)
        a = F.linear(a.transpose(1, 2).reshape(B, T, -1), w[p + 'self_attn.o_proj.weight'])
        h = h + rms(a, w[p + 'input_layernorm_2.weight'])
        x = rms(h, w[p + 'post_attention_layernorm.weight'])
        m = F.linear(F.silu(F.linear(x, w[p + 'mlp.gate_proj.weight'])) * F.linear(x, w[p + 'mlp.up_proj.weight']), w[p + 'mlp.down_proj.weight'])
        return h + rms(m, w[p + 'post_attention_layernorm_2.weight'])

    @torch.inference_mode()
    def run(self, ids, read=None, save=None, swap=None, add=None, freeze=None, attn=False):
        """ids: LongTensor (batch, tokens), no padding.
        save: (set of (loop, layer), list of positions) -> dict {(loop, layer): (batch, positions, dim)}.
        swap: {(loop, layer): (positions, values)} replaces that layer's output there; add: the same, but adds.
        read: token ids to score, or None for the whole vocabulary. Scores at the last position after every loop.
        freeze: {'q': loop} and/or {'kv': loop}, held fixed in every later loop (see _layer).
        attn: if True, saved['attn'] is (loops, layers, batch, tokens), the last position's attention averaged over heads.
        Returns (scores (loops, batch, words) on the CPU in float32, saved, layers_called)."""
        ids = ids.to(self.device); cos, sin = self._rope(ids.shape[1]); h = F.embedding(ids, self.w['model.embed_tokens.weight'])
        head = self.w['lm_head.weight'] if read is None else self.w['lm_head.weight'][torch.as_tensor(read, device=self.device)]
        out, saved, calls, mem, A = [], {}, {}, {}, []
        for t in range(self.n_loops):
            for i in range(self.n_layers):
                h = self._layer(i, h, cos, sin, t, freeze, mem, A if attn else None); calls[i] = calls.get(i, 0) + 1
                for table, plus in ((swap, False), (add, True)):
                    if table and (t, i) in table:
                        pos, val = table[(t, i)]; h = h.clone()
                        h[:, pos] = (h[:, pos] + val.to(h)) if plus else val.to(h)
                if save and (t, i) in save[0]:
                    saved[(t, i)] = h[:, save[1]].clone()
            h = rms(h, self.w['model.norm.weight'])
            out.append(F.linear(h[:, -1].float(), head.float()).cpu())
        if attn: saved['attn'] = torch.stack(A).view(self.n_loops, self.n_layers, *A[0].shape)
        return torch.stack(out), saved, calls
