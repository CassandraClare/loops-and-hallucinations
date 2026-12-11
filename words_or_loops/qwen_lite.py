"""Qwen2.5 in plain PyTorch, so that we run no downloaded code. Written from the Qwen2 architecture (grouped-query attention, biases on q/k/v, tied embeddings).
run() reads the answer after EVERY LAYER through the final norm and output layer ("logit lens"), so an ordinary model's layers can be set beside a looped model's loops.
Only the last layer's reading is the model's real answer."""
import json, torch, torch.nn.functional as F
from safetensors import safe_open


def rms(x, w, eps):
    y = x.float(); return w * (y * torch.rsqrt(y.pow(2).mean(-1, keepdim=True) + eps)).to(x.dtype)


class Qwen:
    def __init__(self, folder, device='cpu', dtype=torch.bfloat16):
        c = self.cfg = json.load(open(f'{folder}/config.json')); self.device, self.dtype = device, dtype
        assert c['model_type'] == 'qwen2' and c['hidden_act'] == 'silu' and c['tie_word_embeddings'] and not c.get('rope_scaling') and not c['use_sliding_window']
        self.w = {}
        with safe_open(f'{folder}/model.safetensors', 'pt') as f:
            for k in f.keys(): self.w[k] = f.get_tensor(k).to(device=device, dtype=dtype)
        self.n_layers, self.heads, self.kv, self.eps = c['num_hidden_layers'], c['num_attention_heads'], c['num_key_value_heads'], c['rms_norm_eps']
        self.hd = c['hidden_size'] // self.heads; self.n_loops = self.n_layers                     # one reading per layer
        self.inv = 1.0 / (c['rope_theta'] ** (torch.arange(0, self.hd, 2).float() / self.hd))

    def _layer(self, i, h, cos, sin):
        p, w = f'model.layers.{i}.', self.w; B, T, D = h.shape
        x = rms(h, w[p + 'input_layernorm.weight'], self.eps)
        proj = lambda n, k: F.linear(x, w[p + f'self_attn.{n}_proj.weight'], w[p + f'self_attn.{n}_proj.bias']).view(B, T, k, self.hd).transpose(1, 2)
        q, k, v = proj('q', self.heads), proj('k', self.kv), proj('v', self.kv)
        rot = lambda t: t * cos + torch.cat((-t[..., self.hd // 2:], t[..., :self.hd // 2]), -1) * sin
        r = self.heads // self.kv; k, v = rot(k).repeat_interleave(r, 1), v.repeat_interleave(r, 1)
        a = F.scaled_dot_product_attention(rot(q), k, v, is_causal=True)
        h = h + F.linear(a.transpose(1, 2).reshape(B, T, -1), w[p + 'self_attn.o_proj.weight'])
        x = rms(h, w[p + 'post_attention_layernorm.weight'], self.eps)
        return h + F.linear(F.silu(F.linear(x, w[p + 'mlp.gate_proj.weight'])) * F.linear(x, w[p + 'mlp.up_proj.weight']), w[p + 'mlp.down_proj.weight'])

    @torch.inference_mode()
    def run(self, ids, read=None, save=None):
        """ids: (batch, tokens), no padding. Returns (scores (layers, batch, words) in float32 on the CPU, saved {(0, layer): states}, None)."""
        ids = ids.to(self.device); fr = torch.outer(torch.arange(ids.shape[1]).float(), self.inv); e = torch.cat((fr, fr), -1)
        cos, sin = e.cos().to(self.device, self.dtype), e.sin().to(self.device, self.dtype); E = self.w['model.embed_tokens.weight']
        head = E if read is None else E[torch.as_tensor(read, device=self.device)]; h = F.embedding(ids, E); out, saved = [], {}
        for i in range(self.n_layers):
            h = self._layer(i, h, cos, sin); out.append(F.linear(rms(h[:, -1], self.w['model.norm.weight'], self.eps).float(), head.float()).cpu())
            if save and (0, i) in save[0]: saved[(0, i)] = h[:, save[1]].clone()
        return torch.stack(out), saved, None
