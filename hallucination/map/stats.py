"""How well a number tells right from made-up answers (PREREG.md), in plain Python. A row has: id, kind, w, right (0/1), conf."""
import random
from collections import defaultdict
from check import auc, interval
MIN_EACH, BINS = 20, 10
mean = lambda x: sum(x) / len(x) if x else float('nan')


class Half:
    """a set of rows, with its groups worked out once"""
    def __init__(self, rows):
        self.rows, by = rows, defaultdict(list)
        for i, r in enumerate(rows):
            by[r['kind']].append(i)
        ok = lambda idx: min(sum(rows[i]['right'] for i in idx), sum(1 - rows[i]['right'] for i in idx)) >= MIN_EACH
        self.kinds = {k: idx for k, idx in sorted(by.items()) if ok(idx)}; self.bins = {}
        for k, idx in self.kinds.items():
            o = sorted(idx, key=lambda i: rows[i]['conf']); self.bins[k] = [o[len(o) * b // BINS:len(o) * (b + 1) // BINS] for b in range(BINS)]
        f = defaultdict(list)
        for i, r in enumerate(rows):
            f[r['id']].append(i)
        self.facts = [idx for idx in f.values() if len({rows[i]['right'] for i in idx}) == 2]; self.where = f

    def _split(self, idx, x, times=None):
        pos, neg = [], []
        for i in idx:
            (pos if self.rows[i]['right'] else neg).extend([x[i]] * (times[i] if times else 1))
        return pos, neg

    def raw(self, x, times=None):
        out = []
        for idx in self.kinds.values():
            p, n = self._split(idx, x, times)
            if not p or not n:
                return None
            out.append(auc(p, n))
        return mean(out)

    def matched(self, x, times=None):
        """only pairs of answers in the same tenth of confidence"""
        out = []
        for B in self.bins.values():
            top = bottom = 0
            for idx in B:
                p, n = self._split(idx, x, times)
                if p and n:
                    top += auc(p, n) * len(p) * len(n); bottom += len(p) * len(n)
            if not bottom:
                return None
            out.append(top / bottom)
        return mean(out)

    def within(self, x, times=None):
        """only pairs of answers about the same fact; every fact counts once"""
        out = []
        for idx in self.facts:
            t = times[idx[0]] if times else 1
            if t:
                out += [auc(*self._split(idx, x))] * t
        return mean(out) if out else None

    def boot(self, how, x, B=1000, seed=0):
        rng = random.Random(seed); ids = defaultdict(list); D = []
        for i, idx in self.where.items():
            ids[self.rows[idx[0]]['kind']].append(i)
        for _ in range(B):
            times = [0] * len(self.rows)
            for mine in ids.values():
                for i in rng.choices(mine, k=len(mine)):
                    for j in self.where[i]:
                        times[j] += 1
            v = getattr(self, how)(x, times)
            if v is not None:
                D.append(v)
        return interval(D)


def weights(rows):
    """a number per row, so that (weights @ outputs) is the average right minus wrong output, inside each kind and wording; every kind counts the same"""
    cell = defaultdict(lambda: ([], []))
    for i, r in enumerate(rows):
        cell[r['kind'], r['w']][r['right']].append(i)
    W, per = [0.0] * len(rows), defaultdict(float); size = {c: len(n) * len(p) / (len(n) + len(p)) for c, (n, p) in cell.items() if n and p}
    for (k, _), s in size.items():
        per[k] += s
    for c, s in size.items():
        n, p = cell[c]; s /= per[c[0]] * len(per)
        for i in p:
            W[i] = s / len(p)
        for i in n:
            W[i] = -s / len(n)
    return W


def centre(rows, x, learn):
    """x minus the learning half's average for the same kind and wording"""
    c = defaultdict(list)
    for i in learn:
        c[rows[i]['kind'], rows[i]['w']].append(x[i])
    m = {k: mean(v) for k, v in c.items()}; every = mean([x[i] for i in learn]); return [v - m.get((r['kind'], r['w']), every) for r, v in zip(rows, x)]


def shuffled(rows, rng):
    """the same rows with the marks of facts swapped around inside each kind"""
    marks, kinds, cells, new = defaultdict(dict), defaultdict(list), defaultdict(list), []
    for r in rows:
        marks[r['id']][r['w']] = r['right']; cells[r['kind'], r['w']].append(r['right'])
        if r['id'] not in kinds[r['kind']]:
            kinds[r['kind']].append(r['id'])
    to = {}
    for ids in kinds.values():
        p = ids[:]; rng.shuffle(p); to.update(zip(ids, p))
    for r in rows:
        m = marks[to[r['id']]]; new.append(dict(r, right=m[r['w']] if r['w'] in m else rng.choice(cells[r['kind'], r['w']])))
    return new


def pairs(rows, per_kind=30, gap=.5, seed=0):
    """(right, made-up) answers of the same kind and wording with nearly the same confidence; each fact is used once"""
    out = []
    for k in sorted({r['kind'] for r in rows}):
        R = [i for i, r in enumerate(rows) if r['kind'] == k]
        C = sorted([(abs(rows[a]['conf'] - rows[b]['conf']), a, b) for a in R if rows[a]['right'] for b in R if not rows[b]['right'] and rows[a]['w'] == rows[b]['w'] and rows[a]['id'] != rows[b]['id']]); used, mine = set(), []
        for d, a, b in C:
            if d <= gap and len(mine) < per_kind and not {rows[a]['id'], rows[b]['id']} & used:
                used |= {rows[a]['id'], rows[b]['id']}; mine.append((a, b))
        out += mine
    random.Random(seed).shuffle(out); return out
