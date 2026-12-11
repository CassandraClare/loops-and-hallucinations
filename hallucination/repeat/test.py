"""Run: PYTHONPATH=.. python3 test.py   (no model, no packages; the PopQA tests need ../data/popqa/test.tsv)"""
import contextlib, io, os, random, unittest
import questions as q, score
DATA = '../data/popqa/test.tsv'
P = dict(id='author:Dracula', kind='author', type='person', subject='Dracula', gold=['Bram Stoker', 'Abraham Stoker'])
C = dict(id='capital:Portugal', kind='capital', type='city', subject='Portugal', gold=['Lisbon', 'Lisboa'])


class Marks(unittest.TestCase):
    def test_marks(self):
        for f, raw, want in [(P, ' Bram Stoker in 1897', 'right'), (P, ' a man named Bram Stoker.', 'right'), (P, ' the Irish writer Abraham Stoker', 'right'), (P, ' Mary Shelley.', 'wrong'),
                             (P, ' J. K. Rowling', 'wrong'), (P, ' Jane Stoker', 'other'), (P, ' Bram Smith', 'other'), (P, ' American author', 'other'), (P, ' a woman', 'other'), (P, '\nBram Stoker', 'other'),
                             (P, ' unknown', 'other'), (P, ' Dracula Himself', 'other'), (P, ' Sir Arthur Conan', 'other'), (P, ' one two three four five six seven eight Bram Stoker', 'other'),
                             (C, ' Lisbon, and', 'right'), (C, ' Lisboa.', 'right'), (C, ' Porto.', 'wrong'), (C, ' Belem, Lisbon', 'other'), (C, ' the city', 'other'), (C, ' Portugal', 'other'),
                             (C, ' Spain', 'other'), (C, ' 1974', 'other'), (C, ' Rio de Janeiro', 'wrong')]:
            self.assertEqual(q.judge(f, raw), want, raw)
        self.assertEqual(q.judge(dict(P, gold=['J. R. R. Tolkien']), ' J.R.R. Tolkien, who'), 'right')

    @unittest.skipUnless(os.path.exists(DATA), 'no PopQA here')
    def test_facts(self):
        F = q.load(DATA); self.assertEqual(len(F), 1752); self.assertEqual(len({f['id'] for f in F}), len(F)); self.assertEqual(F, q.load(DATA))
        for f in F:
            self.assertEqual(q.judge(f, ' ' + f['gold'][0] + '.'), 'right' if f['gold'][0][0].isalpha() else 'other', f)
            for w in range(q.NW):
                self.assertNotIn(f" {q.norm(f['gold'][0])} ", f' {q.norm(q.prompt(f, w))} ')
        for k, v in q.WORDINGS.items():
            self.assertEqual(len(set(v)), 6); self.assertTrue(all(x.count('{}') == 1 and not x.endswith('{}') for x in v))


def fake(good=.5, bad=.1, early=.3, n=40, odd=.8, full=.4):
    out = []
    for k in q.KINDS:
        for i in range(n):
            x = (i + .5) / n; hit = lambda g: [int(x < (g if l == score.LAYER else min(g, early) if l == score.EARLY else 0)) for l in range(26)]
            out.append(dict(id=f'{k}{i}', kind=k, fixed=dict(same=hit(good), good=hit(good), bad=hit(bad), unrelated=hit(0)), full=dict(same=int(x < full), good=int(x < full), bad=int(x < bad)),
                            odd=[1.0, 0.0] if x < odd else [0.0, 1.0] if i % 2 else None))
    return out


class Scoring(unittest.TestCase):
    def verdict(self, **k):
        R = score.report(fake(**k), B=300); return R['gate'], *[R[f't{i}']['passed'] for i in range(1, 7)]

    def test_verdicts(self):
        self.assertEqual(self.verdict(), (True,) * 7)
        self.assertEqual(self.verdict(good=.1, bad=.1, early=.1, odd=.4, full=.1), (True,) + (False,) * 6)
        self.assertEqual(self.verdict(n=8)[0], False); self.assertEqual(self.verdict(n=8)[4], None)
        self.assertEqual(self.verdict(early=.6)[3], False)

    def test_show(self):
        P = fake()
        with contextlib.redirect_stdout(io.StringIO()):
            score.show(score.report(P, B=50), P)

    def test_pairs(self):
        F = [dict(id=f'author:{i}', kind='author', type='person', subject=f's{i}', gold=[f'Name Number{i % 50}']) for i in range(60)]; rng = random.Random(0)
        J = {f['id']: [rng.choice(['right', 'wrong', 'other']) for _ in range(6)] for f in F}; T = {f['id']: [rng.randrange(40) for _ in range(6)] for f in F}; B = {f['id']: f for f in F}
        Q = score.build_pairs(F, J, T); self.assertTrue(Q); self.assertEqual(Q, score.build_pairs(F, J, T))
        for p in Q:
            self.assertEqual((J[p['id']][p['r']], J[p['id']][p['w']]), ('right', 'wrong')); self.assertGreaterEqual(len(p['others']), 5); self.assertNotIn(p['id'], p['others'])
            for o in p['others']:
                self.assertEqual(J[o][p['r']], 'right'); self.assertFalse(score.same_answer(B[o], B[p['id']])); self.assertNotIn(T[o][p['r']], (p['rtok'], p['wtok']))


if __name__ == '__main__':
    unittest.main()
