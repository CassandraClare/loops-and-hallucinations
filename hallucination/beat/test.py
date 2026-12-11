"""Run: PYTHONPATH=.:../versus:../inside:../repeat:.. python3 test.py   (no model, no packages)"""
import random, unittest
import combine, signals as s


def rows(n=80, seed=0):
    rng = random.Random(seed); out = []
    for k in ('author', 'capital', 'mother'):
        for i in range(n):
            for w in range(3):
                r = int(rng.random() < .5); g = lambda d=0.0: rng.gauss(d * r - 5, 1)
                out.append(dict(id=f'{k}{i}', kind=k, w=w, right=r, lp=[g(), g(2)], six=[[g(), g()] for _ in range(5)], half=[[g(), g()]] * 4, hidden=[g(), g()], js=rng.random(), ent=rng.random(), margin=rng.random(), back=g(), back_other=[g()] * 6, yes=g(), agree=.4,
                                views=200, probe={f'{p}, {a} {l}': g() for p in ('probe', 'same-fact probe') for a in ('name', 'prompt') for l in (14, 20, 25)}))
    return out


class T(unittest.TestCase):
    def test_signals(self):
        R = rows(); raw, std = combine.signals(R); self.assertEqual(set(raw), set(std))
        for names in combine.MIXES.values():
            self.assertTrue(set(names) <= set(raw), set(names) - set(raw))
        T = combine.table(R, raw); self.assertGreater(T['weakest word'][0], T['first word'][0] + .1); self.assertAlmostEqual(T['first word'][0], .5, delta=.07); self.assertAlmostEqual(T['page views'][0], .5); self.assertLess(T['whole name'][1], 45)
        g, ci = combine.gain(R, raw['whole name'], raw['first word'], B=100); self.assertGreater(ci[0], 0); self.assertTrue(ci[0] < g < ci[1]); g, ci = combine.gain(R, raw['margin'], raw['first word'], B=100); self.assertTrue(ci[0] < 0 < ci[1])

    def test_names(self):
        for text, want in ((' Steve Pink and released in', 'Steve Pink'), (' St. Petersburg. It is', 'St. Petersburg'), (' J. K. Rowling, who', 'J. K. Rowling'), (' Ludwig van Beethoven.\n\nQ', 'Ludwig van Beethoven'), (' S.P. Muthuraman and', 'S.P. Muthuraman'),
                           (' Jacques d’Arc. He was', 'Jacques d’Arc'), (' Catherine the Great. She', 'Catherine the Great'), (" Jane Austen's novel", 'Jane Austen'), (' Rosenheim. The city', 'Rosenheim'), (' the city', ''), ('', '')):
            self.assertEqual(s.name_of(text), want, text)
        toks = [' Steve', ' P', 'ink', ' and', ' released']; self.assertEqual(s.name_tokens(list(range(5)), lambda ids: ''.join(toks[i] for i in ids)), 3)


if __name__ == '__main__':
    unittest.main()
