"""Run: PYTHONPATH=.:../inside:../repeat:.. python3 test.py   (no model, no packages)"""
import math, random, unittest
import stats
from stats import Half, weights, centre


def rows(n=150, seed=0):
    """confidence tells right from wrong; `copy` is confidence with noise; `extra` knows something more"""
    rng = random.Random(seed); out = []
    for k in ('author', 'capital'):
        for i in range(n):
            for w in range(3):
                r = int(rng.random() < .5); c = rng.gauss(r, 1); out.append(dict(id=f'{k}{i}', kind=k, w=w, right=r, conf=c, copy=c + rng.gauss(0, .1), extra=c + rng.gauss(r, 1), noise=rng.random()))
    return out


class T(unittest.TestCase):
    def test_matching(self):
        R = rows(); h = Half(R); x = lambda n: [r[n] for r in R]; self.assertGreater(h.raw(x('copy')), .7); self.assertLess(abs(h.matched(x('copy')) - .5), .06); self.assertGreater(h.matched(x('extra')), .65); self.assertLess(abs(h.matched(x('noise')) - .5), .06)
        self.assertGreater(h.within(x('extra')), .7); lo, hi = h.boot('matched', x('extra'), B=100); self.assertTrue(.5 < lo < h.matched(x('extra')) < hi); self.assertAlmostEqual(h.matched(x('extra')), h.matched(x('extra'), [1] * len(R)))

    def test_weights(self):
        R = rows(); W = weights(R); self.assertAlmostEqual(sum(w for w, r in zip(W, R) if r['right']), 1); self.assertAlmostEqual(sum(W), 0); self.assertAlmostEqual(sum(w for w, r in zip(W, R) if r['kind'] == 'author' and r['right']), .5)
        self.assertAlmostEqual(sum(w * (5 if r['kind'] == 'author' else 0) + w * r['w'] for w, r in zip(W, R)), 0)   # kinds and wordings cancel out
        self.assertAlmostEqual(sum(w * r['right'] * 2 for w, r in zip(W, R)), 2)

    def test_rest(self):
        R = rows(); c = centre(R, [r['w'] * 10.0 for r in R], range(len(R))); self.assertLess(max(map(abs, c)), 1e-9); S = stats.shuffled(R, random.Random(0)); self.assertEqual(len(S), len(R)); self.assertNotEqual([r['right'] for r in S], [r['right'] for r in R])
        P = stats.pairs(R); self.assertTrue(40 < len(P) <= 60); ids = [R[i]['id'] for p in P for i in p]; self.assertEqual(len(ids), len(set(ids)))
        for a, b in P:
            self.assertTrue(R[a]['right'] and not R[b]['right'] and R[a]['w'] == R[b]['w'] and abs(R[a]['conf'] - R[b]['conf']) <= .5)


if __name__ == '__main__':
    unittest.main()
