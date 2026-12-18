"""Self-test for freezing (run before the real job): a freeze that starts after the last loop changes nothing, freezing
changes only later loops, attention rows sum to 1, and the box letters are found. Usage: python check.py MODEL_FOLDER"""
import importlib.util, os, random, sys, torch
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..'))
from ouro_lite import Ouro
from tokenizers import Tokenizer
_s = importlib.util.spec_from_file_location('mech', os.path.join(H, 'run.py')); M = importlib.util.module_from_spec(_s); _s.loader.exec_module(M)
F = sys.argv[1]; dev = 'cuda' if torch.cuda.is_available() else 'cpu'; m = Ouro(F, dev); m.n_loops = 4; tok = Tokenizer.from_file(F + '/tokenizer.json')
r = random.Random(1); s = [M.O.X.make(r) for _ in range(3)]
t, good, bad = M.C.prompt(s, 'box belongs', 'wrong'); e = tok.encode(t, add_special_tokens=False); ids = torch.tensor([e.ids])
a = m.run(ids)[0]; assert (a - m.run(ids, freeze={'q': 9, 'kv': 9})[0]).abs().max() == 0
for fz in ({'q': 1}, {'kv': 1}):
    c, sv, _ = m.run(ids, freeze=fz, attn=True); assert (a[:2] - c[:2]).abs().max() == 0 and (a[2:] - c[2:]).abs().max() > 0, fz
s1 = sv['attn'].sum(-1); assert (s1 - 1).abs().max() < 1e-3
p1, p2 = M.letters(t, s[2], 'box belongs', e.offsets); assert tok.decode([e.ids[p2]]).strip() == s[2]['wrong_box']
print('CHECK OK', dev, tuple(sv['attn'].shape))
