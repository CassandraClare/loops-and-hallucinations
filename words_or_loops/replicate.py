"""Checks our Ouro against the closest paper's published step-1 numbers, in its exact prompt format (which has blank lines that
its printed example leaves out). Fresh questions, outside sets A, B and C. Usage: python replicate.py MODEL_FOLDER [N]"""
import random, sys, torch
from tokenizers import Tokenizer
from ouro_lite import Ouro
F, N = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 200
dev = 'cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu'
tok = Tokenizer.from_file(F + '/tokenizer.json'); m = Ouro(F, dev); enc = lambda s: tok.encode(s, add_special_tokens=False).ids
P, B, C = ['Alice', 'Bob', 'Carol', 'David'], list('ABCD'), ['red', 'blue', 'green', 'yellow']
for style in ('blank lines (their code)', 'no blank lines (their printed example)'):
    r = random.Random(999); gap = '\n\n' if 'code' in style else '\n'; qs = {'two': [], 'person': [], 'box': []}
    for _ in range(N):
        bx, cl = B[:], C[:]; r.shuffle(bx); r.shuffle(cl); own, col = dict(zip(P, bx)), dict(zip(B, cl)); po, bo = P[:], B[:]; r.shuffle(po); r.shuffle(bo); w = r.choice(P)
        sc = 'Use only the facts in this scenario.' + gap + '\n'.join([f'Box {b} contains {col[b]}.' for b in bo] + [f'{p} has box {own[p]}.' for p in po]) + gap
        qs['two'].append((sc + f"Question: What color is in {w}'s box?\nAnswer:", C, col[own[w]])); qs['box'].append((sc + f'Question: What color is in box {own[w]}?\nAnswer:', C, col[own[w]]))
        qs['person'].append((sc + f'Question: Which box does {w} have?\nAnswer: box', B, own[w]))
    print(style)
    for k, v in qs.items():
        hit = [0] * 4; groups = {}
        for q in v: groups.setdefault(len(enc(q[0])), []).append(q)
        for g in groups.values():
            for i in range(0, len(g), 25):
                b = g[i:i + 25]; s = m.run(torch.tensor([enc(q[0]) for q in b]), read=[enc(' ' + c)[0] for c in b[0][1]])[0]
                for t in range(4): hit[t] += sum(b[j][1][int(s[t, j].argmax())] == b[j][2] for j in range(len(b)))
        print(f'  {k:7s}', ' '.join(f'{100*h/N:.1f}' for h in hit))
print('published, 1.4B: two-step 58.3 after loop 1 and 93.8 after loop 3; one-step 95.5-99.5 from loop 1')
