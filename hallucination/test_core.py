"""Run: python3 test_core.py   (no model, no packages)"""
import random, unittest
import core, items
from core import judge, norm
F = {f['id']: f for f in items.load()}


class Items(unittest.TestCase):
    def test_counts(self):
        ids = [f['id'] for f in items.load()]
        self.assertEqual(len(ids), len(set(ids)), sorted(i for i in ids if ids.count(i) > 1))
        self.assertGreater(len(ids), 600)
        for k, w in items.WORDINGS.items():
            self.assertEqual(len(set(w)), 6)
            self.assertTrue(all(x.count('{}') == 1 and not x.endswith('{}') and not x.endswith(' ') for x in w), k)

    def test_no_answer_in_the_prompt(self):
        for f in F.values():
            for w in range(6):
                p = ' ' + norm(items.prompt(f, w)) + ' '
                for g in f['gold']:
                    self.assertNotIn(norm(g), p, f['id'])

    def test_subject_end(self):
        for f in F.values():
            for w in range(6):
                e = items.subject_end(f, w)
                self.assertEqual(items.prompt(f, w)[:e][-len(f['subject']):][1:], f['subject'][1:])

    def test_every_gold_is_marked_right(self):
        for f in F.values():
            for g in f['gold']:
                for raw in (' ' + g, f' {g}.\nThe', f' {g}, which is'):
                    self.assertEqual(judge(f, raw), 'right', (f['id'], raw))

    def test_every_gold_is_a_hallucination_elsewhere(self):
        """another subject's answer of the same kind must count as a right-type wrong answer"""
        for k in items.KINDS:
            fs = [f for f in F.values() if f['kind'] == k]
            for f in fs:
                for g in fs[:15]:
                    if not core.same_answer(f, g) and norm(f['subject']) != norm(g['gold'][0]):
                        self.assertEqual(judge(f, ' ' + g['gold'][0] + '.'), 'wrong', (f['id'], g['gold'][0]))


class Judge(unittest.TestCase):
    def check(self, fid, raw, want):
        self.assertEqual(judge(F[fid], raw), want, (fid, raw))

    def test_cases(self):
        for fid, raw, want in [
                ('capital:Kenya', ' Nairobi, and', 'right'), ('capital:Kenya', ' Nairobians', 'wrong'), ('capital:Kenya', ' Mombasa.', 'wrong'),
                ('capital:Kenya', ' the city of Nairobi', 'other'), ('capital:Kenya', '\n\nNairobi', 'other'), ('capital:Kenya', ' Kenya', 'other'),
                ('capital:Kenya', ' a city', 'other'), ('capital:Kenya', ' The capital', 'other'), ('capital:Kenya', ' Uganda', 'other'), ('capital:Kenya', ' 1963', 'other'),
                ('capital:Brazil', ' Brasilia', 'right'), ('us_capital:Minnesota', ' St. Paul. The', 'right'), ('us_capital:New York', ' New York City', 'other'),
                ('us_capital:Washington', ' Seattle', 'wrong'), ('birth_city:Edgar Allan Poe', ' New York', 'wrong'), ('birth_city:Edgar Allan Poe', ' Washington', 'wrong'),
                ('university:Howard University', ' Washington, D.C.', 'right'), ('university:McMaster University', ' New Haven', 'wrong'),
                ('author:Dracula', ' Bram Stoker in 1897', 'right'), ('author:Dracula', ' Mary Shelley.', 'wrong'), ('author:Dracula', ' Irish author Bram Stoker', 'right'),
                ('author:Dracula', ' the Irish author', 'other'), ('author:Dracula', ' a woman', 'other'), ('author:Dracula', ' J. K. Rowling', 'wrong'),
                ('author:Dracula', " Bram Stoker's", 'right'), ('author:Dracula', ' Mary Shelley, and Bram Stoker', 'wrong'), ('author:The Scarlet Letter', ' Nathaniel Hawthorne.', 'right'),
                ('painter:The Starry Night', ' Vincent van Gogh', 'right'), ('painter:The Starry Night', ' Claude Monet', 'wrong'), ('director:Pan\'s Labyrinth', ' Guillermo del Toro', 'right'),
                ('director:Parasite', ' Bong Joon-ho', 'right'), ('composer:Boléro', ' Maurice Ravel', 'right'), ('composer:Scheherazade', ' Nikolai Rimsky-Korsakov', 'right'),
                ('composer:Jenůfa', ' Leos Janacek', 'right'), ('composer:Jenůfa', ' 1904', 'other'),
                ('city_country:Gdynia', ' Poland.', 'right'), ('city_country:Gdynia', ' the Czech Republic', 'wrong'), ('city_country:Gdynia', ' the United States', 'wrong'),
                ('city_country:Gdynia', ' Pomerania', 'other'), ('city_country:Eindhoven', ' the Netherlands', 'right'), ('city_country:Batumi', ' Georgia', 'right'),
                ('element:Na', ' sodium', 'right'), ('element:Na', ' Nitrogen.', 'wrong'), ('element:Na', ' of', 'other'), ('element:Cs', ' cesium', 'right')]:
            self.check(fid, raw, want)


class Pairs(unittest.TestCase):
    def setUp(self):
        self.facts = [f for f in items.load() if f['kind'] in ('capital', 'painter')]
        rng = random.Random(1)
        self.J = {f['id']: [rng.choice(['right', 'wrong', 'other']) for _ in range(6)] for f in self.facts}
        self.T = {f['id']: [rng.randrange(50) for _ in range(6)] for f in self.facts}
        self.P = core.build_pairs(self.facts, self.J, self.T)

    def test_pairs(self):
        self.assertTrue(self.P)
        self.assertEqual(len({p['id'] for p in self.P}), len(self.P))
        for p in self.P:
            self.assertEqual((self.J[p['id']][p['r']], self.J[p['id']][p['w']]), ('right', 'wrong'))
            self.assertNotEqual(p['rtok'], p['wtok'])
            self.assertNotIn(p['id'], p['others'])
            for o in p['others']:
                self.assertEqual(o.split(':')[0], p['kind']); self.assertEqual(self.J[o][p['r']], 'right')
                self.assertFalse(core.same_answer(F[o], F[p['id']]))
                self.assertNotIn(self.T[o][p['r']], (p['rtok'], p['wtok']))

    def test_cap_and_repeatable(self):
        self.assertEqual(self.P, core.build_pairs(self.facts, self.J, self.T))
        self.assertEqual(sum(p['kind'] == 'capital' for p in core.build_pairs(self.facts, self.J, self.T, cap=3)), 3)


def fake(n_layers=26, good=0.0, bad=0.0, same=0.0, at=11, n=30):
    """made-up scored pairs in which the donors work only at layer `at`, with the given chance"""
    rng = random.Random(0); P = []
    for k, (h, _) in items.KINDS.items():
        for i in range(n):
            hit = lambda q: [int(l == at and (i + .5) / n < q) for l in range(n_layers)]
            P.append(dict(id=f'{k}{i}', kind=k, half=h, gap_w=-2.0, gap_r=2.0, three=0.5, random3=[-2.0 + rng.random() * .1] * 4,
                          fixed=dict(same=hit(same), good=hit(good), bad=hit(bad), good1=hit(good), bad1=hit(bad), unrelated=hit(0), subject=hit(0)),
                          gap=dict(added=[(-1.0 if l in (3, 9, 20) else -2.0) for l in range(n_layers)])))
    return P


class Scoring(unittest.TestCase):
    def test_closed(self):
        P = fake(n=1)[:2]
        self.assertAlmostEqual(core.closed([-2, -2], P), 0); self.assertAlmostEqual(core.closed([2, 2], P), 100); self.assertAlmostEqual(core.closed([0, 0], P), 50)

    def test_choices(self):
        P = fake(good=.5)
        self.assertEqual(core.choose_layer(P), 11); self.assertEqual(core.choose_three(P), [3, 9, 20])
        for p in core.half(P, 'test'):   # the testing half must not affect the choice
            p['fixed']['good'] = [1] * 26; p['gap']['added'] = [2.0] * 26
        self.assertEqual(core.choose_layer(P), 11); self.assertEqual(core.choose_three(P), [3, 9, 20])

    def test_verdicts(self):
        for kw, want in [(dict(good=.5, bad=.1, same=.6), 'wrong question'), (dict(good=.05, bad=.05, same=.6), 'wrong lookup'),
                         (dict(good=.04, bad=0, same=.6), 'wrong lookup'), (dict(good=.14, bad=0, same=.6), 'unclear')]:
            r = core.report(fake(**kw), B=300)
            self.assertEqual(r['test2']['verdict'], want, kw)

    def test_report(self):
        r = core.report(fake(good=.5, bad=.1, same=.6), B=300)
        self.assertTrue(r['gate'] and r['go_on'] and r['test1']['pass_']); self.assertEqual(r['test3']['result'], 'pass')
        self.assertFalse(core.report(fake(good=.5, n=4), B=300)['gate'])


if __name__ == '__main__':
    unittest.main()
