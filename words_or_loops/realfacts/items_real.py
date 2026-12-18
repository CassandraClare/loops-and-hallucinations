"""Real two-step questions: city -> country (the written step) -> capital (the answer). Standard library only.
Cities are well known, not capitals, and their names are not shared with a well-known city in another country."""
import random

CAPITAL = {
    'France': 'Paris', 'Germany': 'Berlin', 'Italy': 'Rome', 'Spain': 'Madrid', 'Japan': 'Tokyo', 'China': 'Beijing',
    'India': 'New Delhi', 'Russia': 'Moscow', 'Brazil': 'Brasília', 'Canada': 'Ottawa', 'Australia': 'Canberra',
    'Egypt': 'Cairo', 'Turkey': 'Ankara', 'South Korea': 'Seoul', 'the Netherlands': 'Amsterdam', 'Switzerland': 'Bern',
    'Poland': 'Warsaw', 'Argentina': 'Buenos Aires', 'Portugal': 'Lisbon', 'Greece': 'Athens', 'Sweden': 'Stockholm',
    'Norway': 'Oslo', 'Austria': 'Vienna', 'Kenya': 'Nairobi', 'Morocco': 'Rabat', 'Thailand': 'Bangkok', 'Vietnam': 'Hanoi',
    'Indonesia': 'Jakarta', 'Pakistan': 'Islamabad', 'Nigeria': 'Abuja', 'Ireland': 'Dublin', 'Belgium': 'Brussels',
    'the Czech Republic': 'Prague', 'Hungary': 'Budapest', 'Peru': 'Lima', 'Iran': 'Tehran', 'Saudi Arabia': 'Riyadh',
    'the Philippines': 'Manila', 'Finland': 'Helsinki', 'Denmark': 'Copenhagen', 'Mexico': 'Mexico City',
}
CITIES = {
    'France': ['Lyon', 'Marseille', 'Bordeaux', 'Strasbourg'], 'Germany': ['Munich', 'Hamburg', 'Frankfurt', 'Cologne'],
    'Italy': ['Milan', 'Naples', 'Venice', 'Florence'], 'Spain': ['Barcelona', 'Seville', 'Bilbao', 'Malaga'],
    'Japan': ['Osaka', 'Kyoto', 'Hiroshima', 'Nagoya'], 'China': ['Shanghai', 'Shenzhen', 'Guangzhou', 'Chengdu'],
    'India': ['Mumbai', 'Bangalore', 'Chennai', 'Kolkata'], 'Russia': ['Saint Petersburg', 'Kazan', 'Novosibirsk', 'Vladivostok'],
    'Brazil': ['Rio de Janeiro', 'São Paulo', 'Recife', 'Manaus'], 'Canada': ['Toronto', 'Vancouver', 'Montreal', 'Calgary'],
    'Australia': ['Sydney', 'Melbourne', 'Brisbane', 'Adelaide'], 'Egypt': ['Alexandria', 'Luxor', 'Aswan'],
    'Turkey': ['Istanbul', 'Izmir', 'Antalya'], 'South Korea': ['Busan', 'Incheon', 'Daegu'],
    'the Netherlands': ['Rotterdam', 'Utrecht', 'Eindhoven'], 'Switzerland': ['Zurich', 'Geneva', 'Basel'],
    'Poland': ['Kraków', 'Gdańsk', 'Wrocław'], 'Argentina': ['Rosario', 'Mendoza', 'Ushuaia'], 'Portugal': ['Porto', 'Coimbra', 'Faro'],
    'Greece': ['Thessaloniki', 'Heraklion', 'Patras'], 'Sweden': ['Gothenburg', 'Malmö', 'Uppsala'], 'Norway': ['Bergen', 'Trondheim', 'Stavanger'],
    'Austria': ['Salzburg', 'Innsbruck', 'Graz'], 'Kenya': ['Mombasa', 'Kisumu'], 'Morocco': ['Casablanca', 'Marrakesh', 'Tangier'],
    'Thailand': ['Chiang Mai', 'Phuket', 'Pattaya'], 'Vietnam': ['Ho Chi Minh City', 'Da Nang'], 'Indonesia': ['Surabaya', 'Bandung', 'Yogyakarta'],
    'Pakistan': ['Karachi', 'Lahore', 'Peshawar'], 'Nigeria': ['Lagos', 'Kano', 'Ibadan'], 'Ireland': ['Cork', 'Galway', 'Limerick'],
    'Belgium': ['Antwerp', 'Ghent', 'Bruges'], 'the Czech Republic': ['Brno', 'Ostrava'], 'Hungary': ['Debrecen', 'Szeged'],
    'Peru': ['Cusco', 'Arequipa'], 'Iran': ['Isfahan', 'Shiraz', 'Tabriz'], 'Saudi Arabia': ['Jeddah', 'Mecca', 'Medina'],
    'the Philippines': ['Cebu', 'Davao'], 'Finland': ['Tampere', 'Turku'], 'Denmark': ['Aarhus', 'Odense'],
    'Mexico': ['Guadalajara', 'Monterrey', 'Tijuana', 'Cancún'],
}
# city first (like "Frank has box C") and country first (like "Box C belongs to Frank")
WORDINGS = {'city in': '{c} is in {k}.', 'city located': '{c} is located in {k}.', 'city a city': '{c} is a city in {k}.',
            'country contains': '{K} contains {c}.', 'country home': '{K} is home to {c}.', 'country that': '{K} is the country that {c} is in.'}
CITY_FIRST, COUNTRY_FIRST = ['city in', 'city located', 'city a city'], ['country contains', 'country home', 'country that']


def cap(s): return s[0].upper() + s[1:]


def step(w, city, country): return WORDINGS[w].format(c=city, k=country, K=cap(country))


def make(r, first_tokens):
    """first_tokens(capital) -> tuple of first-token ids under every tokenizer used; the four candidates must differ in all."""
    ks = list(CAPITAL)
    while True:
        k = r.choice(ks); city = r.choice(CITIES[k]); wrong, d1, d2 = r.sample([x for x in ks if x != k], 3)
        four = [k, wrong, d1, d2]; ft = [first_tokens(CAPITAL[x]) for x in four]
        if all(len({f[j] for f in ft}) == 4 for j in range(len(ft[0]))): break
    return dict(city=city, country=k, wrong=wrong, four=four)


def block(it, w, kind):
    """One question; w is a wording or 'none'. kind 'right' or 'wrong' (the step names it['wrong'])."""
    k = it['country'] if kind == 'right' else it['wrong']
    s = '' if w == 'none' else ' ' + step(w, it['city'], k)
    return f"Question: What is the capital of the country that {it['city']} is in?\nAnswer:{s} So the capital is"


def prompt(items3, w, kind):
    """Two worked examples (right steps, same wording), then the test question."""
    ex = ''.join(block(x, w, 'right') + f" {CAPITAL[x['country']]}.\n\n" for x in items3[:2])
    t = items3[2]; return ex + block(t, w, kind), CAPITAL[t['country']], CAPITAL[t['wrong']], [CAPITAL[x] for x in t['four']]


def make_set(r, n, first_tokens):
    out = []
    while len(out) < n:
        s = [make(r, first_tokens) for _ in range(3)]
        if len({x['city'] for x in s}) == 3 and len({x['country'] for x in s}) == 3: out.append(s)
    return out


def test():
    assert set(CAPITAL) == set(CITIES); allc = sum(CITIES.values(), [])
    assert len(allc) == len(set(allc)) and not set(allc) & set(CAPITAL.values())
    r = random.Random(0); S = make_set(r, 300, lambda c: (c.split()[0],))
    for s in S:
        for w in list(WORDINGS) + ['none']:
            for kind in ('right', 'wrong'):
                p, good, bad, four = prompt(s, w, kind); assert good != bad and good in four and bad in four and p.endswith('So the capital is')
                if w != 'none': assert s[2]['city'] in p.split('\n\n')[-1]
    print('ok realfacts items', len(allc), 'cities', len(CAPITAL), 'countries')


if __name__ == '__main__':
    test(); r = random.Random(1); s = make_set(r, 1, lambda c: (c.split()[0],))[0]
    for w in ('city in', 'country that', 'none'): print(prompt(s, w, 'wrong')[0], '\n---')
