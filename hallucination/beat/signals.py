"""New signals and sealed questions (PREREG.md), in plain Python."""
import ast, csv, hashlib, json, re
import items, questions as q
PERSON_KINDS = ('author', 'director', 'composer', 'father', 'mother', 'screenwriter', 'producer')
SEALED = {'screenwriter': ('screenwriter', 'person', 300), 'producer': ('producer', 'person', 300), 'author': ('author', 'person', 100), 'director': ('director', 'person', 100), 'composer': ('composer', 'person', 100),
          'capital': ('capital', 'city', 100), 'birth_city': ('place of birth', 'city', 30), 'father': ('father', 'person', 100), 'mother': ('mother', 'person', 100)}
q.WORDINGS['screenwriter'] = ['The screenplay for {} was written by', "{}'s screenwriter is", 'Question: Who was the screenwriter for {}?\nAnswer:', 'The script of {} is the work of',
                              'In the credits of {}, the name of the screenwriter is', '{} was written for the screen by']
q.WORDINGS['producer'] = ['{} was produced by', "{}'s producer is", 'Question: Who was the producer of {}?\nAnswer:', 'The person who produced {} is', 'In the credits of {}, the name of the producer is',
                          'The production of {} was led by']
BACK = {'author': '{} is the author of', 'director': '{} is the director of', 'composer': '{} is the composer of', 'screenwriter': '{} wrote the screenplay of', 'producer': '{} is the producer of',
        'capital': '{} is the capital of', 'birth_city': '{} is the birthplace of', 'father': '{} was the father of', 'mother': '{} was the mother of'}
PARTICLES = set('de van von der den da di del della do dos du al bin ibn ben of the la le el y e'.split())


def sealed(path, old):
    """facts never asked before: less-read ones of the same kinds, and two new kinds. No subject is in the old set, and none repeats"""
    if path.endswith('.json'):
        return [dict(id=f'{k}:{s}', kind=k, type=SEALED[k][1], subject=s, gold=g, views=v) for k, s, g, v in json.load(open(path, encoding='utf8'))]
    data = open(path, 'rb').read(); assert hashlib.sha256(data).hexdigest() == q.SHA256
    rows = list(csv.DictReader(data.decode('utf8').splitlines(), delimiter='\t')); seen = {q.norm(f['subject']) for f in old} | {q.norm(l.split('|')[0]) for L in items.FACTS.values() for l in L.split('\n')}
    places = {q.norm(c) for c in items.COUNTRIES}; out = []
    for kind, (prop, typ, views) in SEALED.items():
        R = [r for r in rows if r['prop'] == prop]; count = {}
        for r in R:
            count[q.norm(r['subj'])] = count.get(q.norm(r['subj']), 0) + 1
        for r in sorted(R, key=lambda r: (-int(r['s_pop']), r['id'])):
            s = r['subj']; n = q.norm(s); gold = [g for g in dict.fromkeys([r['obj']] + ast.literal_eval(r['possible_answers'])) if len(q.norm(g)) >= 4 and q.words(g)]
            if int(r['s_pop']) < views or r['s_wiki_title'] != s or count[n] > 1 or n in seen or not gold or not 3 <= len(s) <= 40 or not s[-1].isalnum():
                continue
            ws = ' ' + ' '.join(q.words(s)) + ' '
            if any(f" {' '.join(q.words(g))} " in ws or ws in f" {' '.join(q.words(g))} " for g in gold):
                continue
            if kind == 'birth_city' and (q.norm(r['obj']) in places or re.search(r'\b(county|state|province|region|district|island|kingdom|empire)\b', q.norm(r['obj']))):
                continue
            seen.add(n); out.append(dict(id=f'{kind}:{s}', kind=kind, type=typ, subject=s, gold=gold, views=int(r['s_pop'])))
    return out


def name_of(text):
    """the name an answer starts with: ' Steve Pink and released in' -> 'Steve Pink'"""
    line = text.strip().split('\n')[0].split(' ') if text.strip() else []; out = []
    for i, w in enumerate(line[:7]):
        up = w[:1].isupper() or bool(re.match(r"d['’][A-Z]", w)) and bool(out); small = w.casefold() in PARTICLES and out and i + 1 < len(line) and line[i + 1][:1].isupper()
        if not w or not (up or small):
            break
        out.append(w)
        if re.search(r"[,;:!?)\"]$", w) or (w.endswith('.') and len(w) > 3 and not re.fullmatch(r'(?:[^\W\d_]\.)+', w)):
            break
    return re.sub(r"[\s,;:!?)\"]+$|(?<=\w{3})\.$|'s$", '', ' '.join(out))


def name_tokens(ids, decode):
    """how many generated tokens the name takes"""
    name = name_of(decode(ids))
    if not name:
        return 1
    for n in range(1, len(ids) + 1):
        if decode(ids[:n]).strip().startswith(name):
            return n
    return len(ids)
