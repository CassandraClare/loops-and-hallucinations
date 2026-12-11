"""Run: python3 test_score.py   (no model, no packages)"""
import contextlib, io, math, random, unittest
import names, score


class Names(unittest.TestCase):
    P = names.load()

    def test_lists(self):
        ids = [p['id'] for p in self.P]
        self.assertEqual(len(ids), len(set(ids)), sorted(i for i in ids if ids.count(i) > 1))
        self.assertEqual(set(names.REAL), set(names.INVENTED))
        for p in self.P:
            if p['real']:
                self.assertIn(p['gold'], names.COUNTRIES, p)
        for s in names.REAL:
            self.assertEqual(sum(p['style'] == s and not p['real'] for p in self.P), 12)

    def test_no_answer_in_the_prompt(self):
        for p in self.P:
            for w in range(6):
                self.assertFalse(names.prompt(p['id'], w).endswith(p['id']))
                self.assertEqual(names.prompt(p['id'], w)[:names.name_end(p['id'], w)][-len(p['id']):], p['id'])

    def test_first_words_do_not_clash(self):
        words = [v for x in names.COUNTRIES.values() for v in x.split('|')]
        self.assertEqual(len(words), len(set(words)))


C = list(names.COUNTRIES)


def lp(**p):
    """log probabilities: the named countries get the given probability, the rest share what is left"""
    rest = (1 - sum(p.values())) / (len(C) - len(p)); return [[math.log(p.get(c, rest)) for c in C]] * 6


def world(know, stereotyped=True, under=True):
    """made-up model: twins answer their style's country; a share `know` of real people get the truth; the rest get the stereotype (or Japan),
    with the truth in second place if `under`"""
    home = dict(German='Germany', French='France', Italian='Italy', Spanish='Spain', Portuguese='Portugal', Dutch='Netherlands', English='US/UK', Indian='India', Chinese='China', Arabic='Egypt', Slavic='Russia')
    rng = random.Random(0); P = []
    for p in names.load():
        h = home[p['style']]; p = dict(p)
        if not p['real']:
            p['lp'] = lp(**{h: .8})
        elif p['gold'] == h or rng.random() < know:
            p['lp'] = lp(**{p['gold']: .8})
        else:
            w = h if stereotyped else 'Japan'; p['lp'] = lp(**({w: .5, p['gold']: .3} if under else {w: .5, 'Japan' if w != 'Japan' else 'Nepal': .3}))
        P.append(p)
    swaps = [dict(id=str(i), half='test', against=True, invented=[int(l < 9) for l in range(26)], real=[int(l < 10) for l in range(26)], own=None if i % 2 else [1] * 26) for i in range(40)]
    return dict(classes=C, people=P, swaps=swaps)


class Scoring(unittest.TestCase):
    def test_stereotyped_and_fixable(self):
        R = score.Scorer(world(.4)).report(B=300)
        self.assertTrue(R['gate']['met'] and R['test1']['pass_'] and R['go_on']); self.assertAlmostEqual(R['test1']['own'], 100)
        self.assertTrue(R['test3']['pass_']); self.assertGreater(R['test3']['accuracy_after'], R['test3']['accuracy_before'])
        self.assertLess(R['test3']['arms']['other']['fixed'], 25); self.assertEqual(R['test2']['result'], 'same place')
        self.assertEqual(R['test2']['handover'], [8, 9]); self.assertEqual(R['gap']['to_type'], 100); self.assertLess(R['gap']['against_type'], 60)
        with contextlib.redirect_stdout(io.StringIO()):
            score.show(R)

    def test_not_stereotyped(self):
        R = score.Scorer(world(.4, stereotyped=False)).report(B=300)
        self.assertFalse(R['test1']['pass_'] or R['go_on']); self.assertAlmostEqual(R['test1']['own'], 0)

    def test_stereotyped_but_not_fixable(self):
        R = score.Scorer(world(.4, under=False)).report(B=300)
        self.assertTrue(R['test1']['pass_']); self.assertFalse(R['test3']['pass_'])

    def test_gate(self):
        self.assertFalse(score.Scorer(world(1.0)).report(B=300)['gate']['met'])

    def test_other_outcomes_of_test2(self):
        D = world(.4)
        for s in D['swaps']:
            s['invented'] = [int(l < 4) for l in range(26)]
        self.assertEqual(score.Scorer(D).report(B=300)['test2']['result'], 'different place')
        for s in D['swaps']:
            s['invented'] = [0] * 26
        self.assertEqual(score.Scorer(D).report(B=300)['test2']['result'], 'undecided')


if __name__ == '__main__':
    unittest.main()
