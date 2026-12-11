"""Half-name lookalikes (PREREG.md section 3): keep half of a name and fill the rest with words from other subjects of the same kind. No hand-made names needed."""
import random
SMALL = set('the a an of and in on to for from with by at is or vs de da di del della do dos van von der den la le les el los las al y no i ii iii iv v vi part st'.split())
PEOPLE = ('birth_city', 'father', 'mother'); K = 4


def big(words):
    """positions of the words that carry the name"""
    return [i for i, w in enumerate(words) if w.strip('.,:;!?\'"()').casefold() not in SMALL and any(c.isalnum() for c in w)]


def halves(subject, kind):
    """(words, positions of the first half, positions of the second half). People: everything but the last word, and the last word. One-word names have no halves"""
    words = subject.split(); b = big(words)
    if len(b) < 2:
        return words, [], []
    cut = len(b) - 1 if kind in PEOPLE else (len(b) + 1) // 2
    return words, b[:cut], b[cut:]


def lookalikes(fact, facts, seed=0):
    """[(which half is kept: 'first', 'second' or 'none', lookalike subject)]: K for each half, or 2K whole replacements for a one-word name"""
    rng = random.Random(f"{seed}|{fact['id']}"); words, first, second = halves(fact['subject'], fact['kind']); gold = {g.casefold() for g in fact['gold']}
    others = [f for f in facts if f['kind'] == fact['kind'] and f['id'] != fact['id'] and not gold & {g.casefold() for g in f['gold']}]; out = []
    if not first:
        return [('none', f['subject']) for f in rng.sample(others, 2 * K)]
    for keep, swap, part in (('first', second, 2), ('second', first, 1)):
        n = 0
        for f in rng.sample(others, len(others)):
            w2, a, b = halves(f['subject'], f['kind']); pool = a if part == 1 else b
            if not pool:
                continue
            new = list(words)
            for j, i in enumerate(swap):
                new[i] = w2[pool[j]].strip('.,:;!?') if j < len(pool) else None   # a shorter half leaves words out
            s = ' '.join(w for w in new if w)
            if s.casefold() != fact['subject'].casefold():
                out.append((keep, s)); n += 1
            if n == K:
                break
        assert n == K, fact
    return out
