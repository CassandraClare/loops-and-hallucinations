"""Run: PYTHONPATH=.:../repeat:.. python3 test.py   (no model, no packages)"""
import unittest
import second


def pair(n, good, third, bad, failing, working, has=True):
    return dict(id=f'x{n}', kind=('author', 'capital', 'father')[n % 3], third=2 if has else None, fix={'good': [good] * 32, 'bad': [bad] * 32, **({'third': [third] * 32} if has else {})}, broken={'failing': [failing] * 32, 'working': [working] * 32, 'own': [0] * 32} if has else None, full={'good': good, 'bad': bad, **({'third': third} if has else {})})


class T(unittest.TestCase):
    def test_layers(self):
        self.assertEqual([second.layers(n) for n in (26, 32, 16)], [(14, 6), (17, 8), (8, 3)])

    def test_report(self):
        P = [pair(n, int(n % 10 < 4), int(n % 10 == 0), 0, int(n % 10 < 5), int(n % 10 == 0)) for n in range(100)] + [pair(n, 0, 0, 0, 0, 0, has=False) for n in range(100, 120)]; R = second.report(P, 32, B=300)
        self.assertEqual((R['t1']['n'], R['t2']['n'], R['t5']['n']), (100, 120, 100)); self.assertAlmostEqual(R['t1']['effect'], 30); self.assertAlmostEqual(R['t5']['effect'], 40); self.assertTrue(R['t1']['passed'] and R['t3']['passed'] and R['t5']['passed'])
        R = second.report(P[:30], 32, B=100); self.assertIsNone(R['t1']['passed']); self.assertIsNone(R['t5']['passed']); second.show(R, 'x')
        R = second.report([pair(n, n % 2, n % 2, n % 2, n % 2, n % 2) for n in range(100)], 32, B=100); self.assertFalse(R['t1']['passed'] or R['t2']['passed'] or R['t5']['passed'])


if __name__ == '__main__':
    unittest.main()
