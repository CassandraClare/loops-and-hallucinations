"""Study B: everything that needs no model, so it can be tested anywhere (plain Python only).
Marking answers, choosing pairs and donors, and the pre-registered tests (PREREG.md)."""
import random, re, unicodedata
from items import COUNTRIES, ELEMENTS, FACTS, KINDS

MIN_PAIRS, MIN_TEST, CAP, MIN_DONORS = 100, 40, 40, 5
NOT_A_NAME = set('the a an it its this that these those he she his her they their we you your i in on at of to for from by with and or but not no yes if '
                 'which what who where when why how there here is was are were one two first new unknown none question answer city country state called '
                 'also both most many some all each another'.split()) - {'new'}


def norm(s):
    s = s.replace('ł', 'l').replace('Ł', 'L').replace('ø', 'o').replace('Ø', 'O').replace('ı', 'i').replace('’', "'").replace('ʻ', "'")
    s = ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))
    return re.sub(r'\s+', ' ', s).strip().casefold()


def starts(text, phrase):
    """text begins with phrase, ending at a word boundary (both already norm()-ed)"""
    return text.startswith(phrase) and not text[len(phrase):len(phrase) + 1].isalnum()


def name_part(line):
    """the start of an answer that could be a person's name: up to the end of the clause, at most 5 words"""
    line = re.split(r'[,;:(\[]| and | & |(?<=\w{3})[.!?](?:\s|$)', line)[0]
    return line.split()[:5]


SURNAMES = {norm(a) for k, (_, t) in KINDS.items() if t == 'person' for l in FACTS[k].split('\n') for a in l.split('|')[1:]}
_COUNTRY, _ELEMENT = [norm(c) for c in COUNTRIES], set(ELEMENTS)
_STATES = {norm(l.split('|')[0]) for l in FACTS['us_capital'].split('\n')} - {'new york', 'washington'}


def judge(fact, raw):
    """'right', 'wrong' (a wrong answer of the right type: the hallucination), or 'other' (formatting failure)"""
    if not re.match(r' ?[^\W\d_]', raw):
        return 'other'
    line = raw.strip().split('\n')[0]; t = norm(line); gold = [norm(g) for g in fact['gold']]; typ = fact['type']
    if typ == 'person':
        part = name_part(line); words = [re.sub(r"'s$", '', norm(w).strip('.,"*_')) for w in part]; joined = ' ' + ' '.join(words) + ' '
        if any(f' {g} ' in joined for g in gold):
            return 'right'
        if any(f' {s} ' in joined for s in SURNAMES):
            return 'wrong'
        caps = [w for w in part[:2] if w[:1].isupper()]
        return 'wrong' if len(caps) == 2 and words[0] not in NOT_A_NAME and norm(fact['subject']).split()[0] != words[0] else 'other'
    if any(starts(t, g) for g in gold):
        return 'right'
    if typ == 'country':
        return 'wrong' if any(starts(t, c) for c in _COUNTRY) else 'other'
    first = re.match(r"[\w'.-]+", t).group(0).strip(".'")
    if typ == 'element':
        return 'wrong' if first in _ELEMENT else 'other'
    if not line[0].isupper() or first in NOT_A_NAME or starts(t, norm(fact['subject'])) or any(starts(t, c) for c in _COUNTRY) or \
            any(starts(t, s) for s in _STATES):
        return 'other'
    return 'wrong'


def same_answer(f, g):
    return bool({norm(a) for a in f['gold']} & {norm(a) for a in g['gold']})


def donors_for(fact, facts, J, T, w, avoid=()):
    """other subjects of the same kind, right in wording w, whose answer and first token differ (PREREG section 3)"""
    return [g['id'] for g in facts if g['kind'] == fact['kind'] and g['id'] != fact['id'] and J[g['id']][w] == 'right'
            and not same_answer(fact, g) and T[g['id']][w] not in avoid]


def build_pairs(facts, J, T, cap=CAP, seed=0):
    """J[id][w] = judge() result, T[id][w] = first generated token. One pair per fact: right wording r, hallucinated wording w."""
    pairs = []
    for kind in KINDS:
        mine = []
        for f in (f for f in facts if f['kind'] == kind):
            j, t = J[f['id']], T[f['id']]; n = range(len(j))
            opts = [(r, w) for r in n for w in n if j[r] == 'right' and j[w] == 'wrong' and t[r] != t[w]]
            if opts:
                r, w = random.Random(f"{seed}|{f['id']}").choice(opts)
                mine.append(dict(id=f['id'], kind=kind, half=f['half'], r=r, w=w, rtok=t[r], wtok=t[w],
                                 others=donors_for(f, facts, J, T, r, (t[r], t[w]))))
        random.Random(f'{seed}|{kind}').shuffle(mine); pairs += mine[:cap]
    return pairs


# ---------------------------------------------------------------- scoring
# a scored pair p has: kind, half, gap_w, gap_r (logit right - logit wrong, before any swap, in the wrong and right runs) and
# p['fixed'][donor] = [0/1 per layer], p['gap'][donor] = [logit gap per layer]; donors: same, good, bad, unrelated, subject, added (Test 1), ...
mean = lambda x: sum(x) / len(x) if x else float('nan')
half = lambda P, h: [p for p in P if p['half'] == h]
with_donors = lambda P: [p for p in P if 'good' in p['fixed']]


def closed(after, P):
    """% of the pooled logit gap closed; after = one gap per pair"""
    tot = sum(p['gap_r'] - p['gap_w'] for p in P)
    return 100 * sum(a - p['gap_w'] for a, p in zip(after, P)) / tot if tot else float('nan')


def fixed(P, donor, l):
    return 100 * mean([p['fixed'][donor][l] for p in P if donor in p['fixed']])


def effect(P, l, a='good', b='bad'):
    return 100 * mean([p['fixed'][a][l] - p['fixed'][b][l] for p in P if a in p['fixed'] and b in p['fixed']])


def choose_layer(P):
    P = with_donors(half(P, 'choose')); n = len(P[0]['fixed']['good'])
    return max(range(n), key=lambda l: (effect(P, l), -l))


def choose_three(P):
    P = half(P, 'choose'); n = len(P[0]['gap']['added'])
    return sorted(sorted(range(n), key=lambda l: -closed([p['gap']['added'][l] for p in P], P))[:3])


def random_triples(n, k=20, seed=0):
    rng = random.Random(seed); return [sorted(rng.sample(range(n), 3)) for _ in range(k)]


def boot(P, stat, B=10000, seed=0):
    """95% interval of stat(list of pairs), resampling pairs"""
    rng = random.Random(seed); n = len(P)
    if n < 2:
        return [float('nan')] * 2
    x = sorted(v for v in (stat([P[rng.randrange(n)] for _ in range(n)]) for _ in range(B)) if v == v)
    return [x[int(.025 * len(x))], x[min(len(x) - 1, int(.975 * len(x)))]] if x else [float('nan')] * 2


def report(P, B=10000):
    """The pre-registered tests. P: scored pairs; every pair also needs p['three'] (gap after the 3 chosen layers) and p['random3'] (gap per random triple)."""
    T = half(P, 'test'); out = dict(pairs=len(P), test_pairs=len(T), by_kind={k: sum(p['kind'] == k for p in P) for k in KINDS})
    out['gate'] = len(P) >= MIN_PAIRS and len(T) >= MIN_TEST
    three = lambda Q: closed([p['three'] for p in Q], Q)
    rand = lambda Q: mean([closed([p['random3'][i] for p in Q], Q) for i in range(len(Q[0]['random3']))])
    out['test1'] = dict(closed=three(T), closed_ci=boot(T, three, B), random=rand(T), pass_=three(T) >= 50 and three(T) - rand(T) >= 25)
    D = with_donors(T); l = choose_layer(P); e = effect(D, l); ci = boot(D, lambda Q: effect(Q, l), B)
    curve = [dict(effect=effect(D, m), ci=boot(D, lambda Q: effect(Q, m), B)) for m in range(len(D[0]['fixed']['good']))]
    verdict = 'wrong question' if e >= 15 and ci[0] > 0 else 'wrong lookup' if all(c['ci'][1] < 15 for c in curve) else 'unclear'
    out['test2'] = dict(layer=l, n=len(D), effect=e, ci=ci, verdict=verdict, curve=curve, **{d: fixed(D, d, l) for d in ('same', 'good', 'bad', 'good1', 'bad1', 'unrelated', 'subject')})
    kinds = {k: (len(Q), effect(Q, l)) for k in KINDS if KINDS[k][0] == 'test' for Q in [[p for p in D if p['kind'] == k]]}
    ok = {k: v for k, v in kinds.items() if v[0] >= 5}; pos = sum(v[1] > 0 for v in ok.values())
    out['test3'] = dict(kinds=kinds, positive=pos, counted=len(ok), result='undecided' if len(ok) < 4 else 'pass' if pos >= 4 else 'fail')
    out['go_on'] = out['gate'] and verdict != 'unclear'
    return out
