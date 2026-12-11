"""Run: PYTHONPATH=../inside:../repeat:.. python3 test.py   (no model, no packages)"""
import contextlib, io, random, unittest
import fight, half
from fight import OURS, NO_HALF, SHORTCUT


def rows(ours=1.5, nohalf=1.0, rival=.5, js_wrong=1.0, n=120, seed=0, kinds=4):
    """made-up answers; the numbers say how well each detector separates right from wrong"""
    rng = random.Random(seed); out = []
    for k in range(kinds):
        for i in range(n):
            for w in range(3):
                r = int(rng.random() < .5); js = rng.random() if r else rng.random() * js_wrong
                s = {OURS: rng.gauss(ours * r, 1), NO_HALF: rng.gauss(nohalf * r, 1), 'probability': rng.gauss(rival * r, 1), 'last token': rng.gauss(0, 1), SHORTCUT: -js}
                out.append(dict(id=f'{k}-{i}', kind=f'kind{k}', right=r, js=js, s={x: s for x in ('fair', 'theirs', 'all')}))
    return out


class T(unittest.TestCase):
    def test_win(self):
        R = fight.report(rows(), B=200); self.assertTrue(R['gate']); self.assertEqual((R['t1'], R['t3'], R['t4']), (True, True, True)); self.assertEqual(R['fair']['best'], 'probability')

    def test_lose(self):
        R = fight.report(rows(ours=.5, nohalf=.5, rival=1.5), B=200); self.assertEqual((R['t1'], R['t3'], R['t4']), (False, False, False))

    def test_shortcut(self):
        """the same spread of change for right and wrong answers is enough to make their version leak, and the fair version does not"""
        R = fight.report(rows(), B=50); self.assertTrue(R['t2']); self.assertAlmostEqual(R['theirs']['pooled'][SHORTCUT], .75, delta=.03); self.assertAlmostEqual(R['fair']['pooled'][SHORTCUT], .5, delta=.05)
        self.assertNotIn(R['theirs']['best'], (SHORTCUT, OURS, NO_HALF))

    def test_gate(self):
        self.assertIsNone(fight.report(rows(n=10), B=50)['t1']); self.assertIsNone(fight.report(rows(js_wrong=.4), B=50)['t1']); self.assertIsNone(fight.report(rows(kinds=2, n=300), B=50)['t1'])

    def test_show(self):
        with contextlib.redirect_stdout(io.StringIO()) as o:
            fight.show(fight.report(rows(), B=50)); fight.show(fight.report(rows(n=5), B=50))
        self.assertIn('TEST 4', o.getvalue())

    def test_half_names(self):
        F = [dict(id=f'father:{a} {b}', kind='father', subject=f'{a} {b}', gold=[f'X{a}{b}']) for a in ('Anna', 'Karl Hans', 'Ludwig') for b in ('Feuerbach', 'Fox,', 'Stone')] + [dict(id='father:Eos', kind='father', subject='Eos', gold=['Hyperion'])]
        for f in F:
            L = half.lookalikes(f, F); self.assertEqual(len(L), 8); self.assertEqual(L, half.lookalikes(f, F))
            for keep, s in L:
                self.assertNotEqual(s, f['subject']); words = f['subject'].split()
                if keep == 'first':
                    self.assertTrue(s.startswith(' '.join(words[:-1]) + ' '))
                if keep == 'second':
                    self.assertTrue(s.endswith(words[-1]))
        self.assertEqual({k for k, _ in half.lookalikes(F[-1], F)}, {'none'})
        self.assertEqual(half.halves('The Lord of the Rings', 'author'), ('The Lord of the Rings'.split(), [1], [4]))


if __name__ == '__main__':
    unittest.main()
