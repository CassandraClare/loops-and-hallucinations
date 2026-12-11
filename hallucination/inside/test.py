"""Run: python3 test.py   (no model, no packages)"""
import contextlib, io, random, unittest
import check


def rows(conf=1.0, inside=1.0, nobody=0.0, n=60, vote=None, seed=0):
    """made-up answers: how many standard deviations each score separates right from wrong"""
    rng = random.Random(seed); out = []
    for k in ('author', 'capital', 'mother'):
        for i in range(n):
            for w in range(3):
                r = int(rng.random() < .5); c = rng.gauss(conf * r, 1)
                out.append(dict(id=f'{k}{i}', kind=k, w=w, right=r, conf=c, inside={l: rng.gauss(inside * r, 1) for l in check.LAYERS_IN}, nobody=c - rng.gauss(nobody * r, 1), real=rng.gauss(inside * r, 1), vote=vote(r, rng) if vote else None))
    return out


def pairs(good=.5, third=.1, n=100):
    f = lambda p: lambda x: [int(x < p)] * 26
    return [dict(id=str(i), kind='author', third=0, fixed=dict(good=f(good)((i + .5) / n), third=f(third)((i + .5) / n), bad=f(0)(1))) for i in range(n)]


class T(unittest.TestCase):
    def test_auc(self):
        self.assertEqual(check.auc([2, 3], [0, 1]), 1); self.assertEqual(check.auc([0], [1]), 0); self.assertEqual(check.auc([1, 1], [1]), .5)
        rng = random.Random(1); a, b = [rng.randrange(9) for _ in range(40)], [rng.randrange(7) for _ in range(30)]
        self.assertAlmostEqual(check.auc(a, b), sum((x > y) + .5 * (x == y) for x in a for y in b) / 1200)

    def test_passes(self):
        R = check.report(rows(1, 1, 1), pairs(), B=200); self.assertTrue(all(R[t]['passed'] for t in 'ABCD'), {t: R[t] for t in 'BCD'}); self.assertEqual(len(R['kinds']), 3)
        self.assertLess(R['through']['confidence+asking'], R['through']['confidence'])

    def test_fails(self):
        R = check.report(rows(1, 0, 0), pairs(good=.3, third=.3), B=200); self.assertFalse(any(R[t]['passed'] for t in 'ABCDE'), R)

    def test_vote(self):
        good = check.report(rows(vote=lambda r, g: None if r else 'right' if g.random() < .3 else None), pairs(), B=200)['E']; self.assertTrue(good['passed']); self.assertEqual(good['lost'], 0)
        self.assertEqual(good['wrong_before'] - good['wrong_after'], good['gained'])
        bad = check.report(rows(vote=lambda r, g: 'wrong' if r and g.random() < .3 else None), pairs(), B=200)['E']; self.assertFalse(bad['passed']); self.assertGreater(bad['lost'], 0)

    def test_small_kinds_left_out_and_show(self):
        R = check.report(rows(n=3), pairs(), B=50); self.assertEqual(R['kinds'], []); R2 = check.report(rows(), pairs(), B=50)
        with contextlib.redirect_stdout(io.StringIO()) as o:
            check.show(R); check.show(R2)
        self.assertIn('TEST B', o.getvalue())

    def test_keep_70(self):
        R = [dict(id=str(i), kind='a', right=1, s=dict(x=i)) for i in range(10)] + [dict(id=f'w{i}', kind='a', right=0, s=dict(x=i)) for i in range(10)]
        self.assertEqual(check.through(R, ['a'], 'x'), 70)


if __name__ == '__main__':
    unittest.main()
