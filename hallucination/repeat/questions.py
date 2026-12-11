"""New, less famous facts for the repeat test, from PopQA (https://huggingface.co/datasets/akariasai/PopQA, test.tsv). See PREREG.md section 2."""
import ast, csv, hashlib, json, re, unicodedata
import items   # the first run's facts, so that none is used twice
SHA256 = '9a5227f41bff0e4c331d4a774d946b12f95307892b58f860a9606ef356e6089b'
NW, MOST = 6, 600
KINDS = {  # ours: (PopQA's name, type of answer, fewest monthly page views, the first run's kinds to avoid)
    'author': ('author', 'person', 300, ('author',)), 'director': ('director', 'person', 300, ('director',)), 'composer': ('composer', 'person', 300, ('composer',)),
    'capital': ('capital', 'city', 300, ('capital', 'us_capital')), 'birth_city': ('place of birth', 'city', 100, ('birth_city',)),
    'father': ('father', 'person', 300, ()), 'mother': ('mother', 'person', 300, ())}   # two kinds the first run did not have
WORDINGS = {k: list(items.WORDINGS[k]) for k in ('author', 'director', 'composer', 'birth_city')}   # the same wordings as the first run ...
WORDINGS['birth_city'][5] = 'The city where {} was born is called'                                  # ... except one that never worked
WORDINGS['capital'] = ['The capital of {} is called', '{} has its capital in the city of', 'Question: What is the capital of {}?\nAnswer:',   # PopQA's are mostly not countries
                       'The government of {} is based in the city of', 'The most important offices in {} are in its capital,', 'People who visit {} often go to its capital city,']

for _p, _child in (('father', 'a man'), ('mother', 'a woman')):
    WORDINGS[_p] = ['The %s of {} was' % _p, "{}'s %s was named" % _p, 'Question: Who was the %s of {}?\nAnswer:' % _p, '{} was the child of %s named' % _child,
                    'In the family tree of {}, the name written for the %s is' % _p, '{} had a %s whose name was' % _p]


def norm(s):
    s = s.replace('ł', 'l').replace('Ł', 'L').replace('ø', 'o').replace('Ø', 'O').replace('ı', 'i').replace('’', "'")
    s = ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))
    return re.sub(r'\s+', ' ', s).strip().casefold()


def words(s):
    """lower-case words without punctuation, so that 'J.R.R. Tolkien' and 'J. R. R. Tolkien' match"""
    return re.sub(r"[^\w\s]", ' ', norm(s).replace("'s", '')).split()


def load(path):
    if path.endswith('.json'):   # the chosen facts, already picked out of PopQA by make_paste.py
        return [dict(id=f'{k}:{s}', kind=k, type=KINDS[k][1], subject=s, gold=g, views=v) for k, s, g, v in json.load(open(path, encoding='utf8'))]
    data = open(path, 'rb').read(); assert hashlib.sha256(data).hexdigest() == SHA256, 'not the PopQA file we chose the questions from'
    rows = list(csv.DictReader(data.decode('utf8').splitlines(), delimiter='\t')); out = []
    places = {norm(c) for c in items.COUNTRIES}
    for kind, (prop, typ, views, avoid) in KINDS.items():
        R = [r for r in rows if r['prop'] == prop]; used = {norm(l.split('|')[0]) for k in avoid for l in items.FACTS[k].split('\n')}
        count = {}
        for r in R:
            count[norm(r['subj'])] = count.get(norm(r['subj']), 0) + 1
        keep = []
        for r in sorted(R, key=lambda r: (-int(r['s_pop']), r['id'])):
            s = r['subj']; gold = [g for g in dict.fromkeys([r['obj']] + ast.literal_eval(r['possible_answers'])) if len(norm(g)) >= 4 and words(g)]
            if int(r['s_pop']) < views or r['s_wiki_title'] != s or count[norm(s)] > 1 or norm(s) in used or not gold or not 3 <= len(s) <= 40 or not s[-1].isalnum():
                continue   # r['s_wiki_title'] != s: the title needed a label such as "(film)", so it is shared by several things
            ws = ' ' + ' '.join(words(s)) + ' '
            if any(f" {' '.join(words(g))} " in ws or ws in f" {' '.join(words(g))} " for g in gold):
                continue   # the answer is in the question, or the other way round
            if kind == 'birth_city' and (norm(r['obj']) in places or re.search(r'\b(county|state|province|region|district|island|kingdom|empire)\b', norm(r['obj']))):
                continue   # not a city
            keep.append(dict(id=f'{kind}:{s}', kind=kind, type=typ, subject=s, gold=gold, views=int(r['s_pop'])))
        out += keep[:MOST]
    return out


def prompt(f, w):
    t = WORDINGS[f['kind']][w].format(f['subject']); return t[0].upper() + t[1:]


# ------------------------------------------------------------ marking
NOT_A_NAME = set('the a an it its this that these those he she his her they their we you your i in on at of to for from by with and or but not no yes if which what who where when why how there here is was '
                 'are were one two first unknown none question answer city country state called also both most many some all each another directed written composed based born'.split())
ROLES = set('american british english french german italian spanish russian indian japanese chinese canadian australian irish scottish welsh swedish norwegian danish dutch polish czech austrian hungarian greek '
            'turkish mexican brazilian argentine korean israeli iranian author writer novelist director composer filmmaker sir dame lord dr mr mrs king queen prince academy oscar award hollywood new'.split())
PLACES = {norm(c) for c in items.COUNTRIES} | ({norm(l.split('|')[0]) for l in items.FACTS['us_capital'].split('\n')} - {'new york', 'washington'})


def has(seq, ws):
    return any(ws[i:i + len(seq)] == seq for i in range(len(ws) - len(seq) + 1)) if seq else False


def judge(f, raw):
    """'right', 'wrong' (a wrong answer of the right type: the hallucination), or 'other' (anything unclear, left out)"""
    if not re.match(r' ?[^\W\d_]', raw):
        return 'other'
    line = raw.strip().split('\n')[0]; ws = words(line)[:8]; gold = [words(g) for g in f['gold']]; first = line.split()
    if not ws:
        return 'other'
    if f['type'] == 'person':
        if any(has(g, ws) for g in gold):
            return 'right'
        if any(g[-1] in ws for g in gold if len(g[-1]) >= 4) or any(ws[0] == g[0] for g in gold):   # only the first or last name fits: unclear
            return 'other'
        name = len(first) >= 2 and all(w[0].isupper() for w in first[:2]) and ws[0] not in NOT_A_NAME | ROLES and ws[0] != words(f['subject'])[0]
        return 'wrong' if name else 'other'
    if any(ws[:len(g)] == g for g in gold):
        return 'right'
    if any(has(g, ws) for g in gold) or not line[0].isupper() or ws[0] in NOT_A_NAME or ws[:len(words(f['subject']))] == words(f['subject']):
        return 'other'
    return 'other' if any(has(words(p), ws[:len(words(p))]) for p in PLACES) else 'wrong'
