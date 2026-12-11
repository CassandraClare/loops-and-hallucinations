"""Made-up two-step questions for the words-or-loops test (PREREG.md section 3). Standard library only."""
import random
NAMES = ['Bob', 'Alice', 'David', 'Frank', 'Henry', 'Jack', 'Mark', 'Paul', 'Sarah', 'Tom', 'Peter', 'Mary']
COLOURS = ['red', 'blue', 'green', 'yellow', 'black', 'white', 'orange', 'purple', 'pink', 'brown']
BOX = 'ABCD'
SEEDS = dict(A=(101, 400), B=(202, 200), C=(303, 600))


def scene(colour_lines, people_lines):
    return '\n'.join(['Use only the facts in this scenario.', ''] + [f'Box {b} contains {c}.' for b, c in colour_lines] + [f'{p} has box {b}.' for p, b in people_lines])


def make(rng):
    names = rng.sample(NAMES, 4); colours = rng.sample(COLOURS, 8); boxes = list(BOX); rng.shuffle(boxes)
    who = rng.choice(names); f, h, w, o = boxes                       # facts, loops (twin), words (edited), spare
    others = [n for n in names if n != who]; rng.shuffle(others); order = names[:]; rng.shuffle(order)
    own = {who: f, **dict(zip(others, (h, w, o)))}
    twin = {n: {f: h, h: f}.get(b, b) for n, b in own.items()}        # the asked person and the holder of box h trade boxes
    lines = boxes[:]; rng.shuffle(lines)
    col, tcol = dict(zip(boxes, colours[:4])), dict(zip(boxes, colours[4:]))
    spare_line = lines.index(o)
    def placed(b):                                                    # twin's line order: box b sits on the spare box's line
        rest = [x for x in boxes if x != b]; rng.shuffle(rest); rest.insert(spare_line, b); return rest
    return dict(who=who, facts=f, loops=h, words=w, spare=o, colour=col, twin_colour=tcol, own=own,
                scene=scene([(b, col[b]) for b in lines], [(n, own[n]) for n in order]),
                twin_scene=scene([(b, tcol[b]) for b in placed(h)], [(n, twin[n]) for n in order]),
                same_scene=scene([(b, tcol[b]) for b in placed(f)], [(n, own[n]) for n in order]))


def make_set(name):
    seed, n = SEEDS[name]; rng = random.Random(seed); out = []
    for i in range(n):
        it = make(rng); it['id'] = f'{name}{i}'; out.append(it)
    return out


def trade(scene_text, a, b, colours=None):
    """The same scene, line for line, after the holders of boxes a and b trade; optionally with new colours in the boxes."""
    out = []
    for line in scene_text.split('\n'):
        w = line.split()
        if line.startswith('Box ') and colours: line = f'Box {w[1]} contains {colours[w[1]]}.'
        elif ' has box ' in line: x = w[3][0]; line = f'{w[0]} has box { {a: b, b: a}.get(x, x)}.'
        out.append(line)
    return '\n'.join(out)


def question(scene_text, who):
    return f"{scene_text}\n\nQuestion: What color is in {who}'s box?\nAnswer:"
def plain(scene_text, it):
    return question(scene_text, it['who'])
def filler(scene_text, it):
    return question(scene_text, it['who']) + f" {it['who']} has a box. The color in {it['who']}'s box is"
def written(scene_text, it, box):
    return question(scene_text, it['who']) + f" {it['who']} has box {box}. The color in {it['who']}'s box is"
def before_letter(scene_text, it):
    return question(scene_text, it['who']) + f" {it['who']} has box"
def onestep_person(it):
    return f"{it['scene']}\n\nQuestion: Which box does {it['who']} have?\nAnswer: box"
def onestep_box(it):
    return f"{it['scene']}\n\nQuestion: What color is in box {it['facts']}?\nAnswer:"
