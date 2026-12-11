"""Run: PYTHONPATH=.:../second:../repeat:.. python3 test.py   (no model, no packages)"""
import unittest
import both


class T(unittest.TestCase):
    def test_subjects(self):
        F = [dict(id=f'a{n}', kind='author', gold=[f'Name{n}']) for n in range(12)] + [dict(id='c', kind='capital', gold=['Rome'])]; J = {f['id']: ['right', 'right', 'wrong'] for f in F}; J['a1'] = ['right', 'wrong', 'wrong']; J['a2'] = ['right', 'other', 'wrong']; T = {f['id']: [7, 7, 7] for f in F}; T['a3'] = [7, 1, 7]; T['a4'] = [2, 7, 7]
        F[5]['gold'] = ['Name0']; p = dict(rtok=1, wtok=2); S = both.subjects(F[0], F, J, T, 0, 1, 'right', p); self.assertEqual(sorted(S), ['a10', 'a11', 'a6', 'a7', 'a8', 'a9'])   # not itself, other kinds, other marks, leaked words or the same answer
        self.assertIsNone(both.subjects(F[0], F, J, T, 0, 2, 'right', p)); self.assertAlmostEqual(both.accuracy(F[0], F, J, 1), 9 / 11)

    def test_third(self):
        F = [dict(id=f'a{n}', kind='author', gold=[f'Name{n}']) for n in range(12)]; T = {f['id']: [7] * 4 for f in F}; J = {f['id']: ['right', 'right', 'wrong', 'wrong'] for f in F}; J['a0'] = ['right', 'wrong', 'wrong', 'wrong']; pick = lambda third, w: both.pick_third(F[0], F, J, T, dict(rtok=1, wtok=2, r=0, w=w, third=third))
        self.assertEqual(pick(1, 2), 1); self.assertEqual(pick(3, 2), 1); self.assertEqual(pick(3, 1), 3)   # kept if it has subjects; replaced if another does; kept if none does

    def test_report(self):
        z = lambda x: [x] * 32; P = [dict(id=str(n), kind='author', fix={'A': z(int(n % 10 < 4)), 'B': z(int(n % 10 < 1)), 'old good': z(0), 'old third': z(0), **({'C': z(1), 'D': z(1)} if n < 50 else {})}, broken=dict(failing=z(1), working=z(0)), full=dict(A=1, B=0), conf=dict(A=-1, B=-1 if n < 45 else -2), easier=n < 30) for n in range(100)] + [dict(id='x', kind='capital', fix={}, broken=None)]
        R = both.report(P, 32, B=300); self.assertEqual([R[k]['n'] for k in ('t1', 't2', 't3', 't4', 'sure', 'added')], [100, 50, 100, 30, 45, 50]); self.assertAlmostEqual(R['t1']['effect'], 30); self.assertTrue(R['t1']['passed'] and R['t3']['passed'] and R['t5']['passed']); self.assertIsNone(R['t2']['passed']); self.assertIsNone(R['t4']['passed']); both.show(R, 'x')


if __name__ == '__main__':
    unittest.main()
