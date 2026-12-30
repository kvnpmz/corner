"""What the commands, the guides, the shared engine and earlier films offer, read as text without importing any of it."""
import ast
import json
import math
import re
from functools import lru_cache
from textwrap import shorten
from typing import NamedTuple

from .commands.inspect import _DEFS, _assigned, _python, _signature, _top
from .contracts import TEMPLATES, workspace

GUIDES = ('DIRECTING.md', 'FILMMAKING.md', 'CONTRACT.md', '../tools/video_check.md', '../tools/corner/README.md', 'MAINTENANCE.md')
IDLE = set('a an and any are as at be by can do does for from has have he her him his how i if in into is it its like make me my of on one or '
           'she so some someone something that the their them there they this to up use using want was what when where which who why with '
           'you your'.split())
WIDTH = 250
ROWS = 12
SHARE = 7
SOURCE = 45
FILMS = 15
LONG = 60
PIECE = re.compile(r'^(?:def|class) (\w+)[^\n]*(?:\n +"""(.*?)""")?', re.M | re.S)


class Entry(NamedTuple):
    kind: str
    line: str
    name: str
    text: str


def words(text):
    return re.findall(r'[a-z]+|\d+', re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', text).lower())


@lru_cache(maxsize=None)
def singular(word):
    """A word without its plural ending, such as curtain for curtains and box for boxes."""
    for _ in range(2):
        word = re.sub(r'(?<=[sxzh])es$|(?<!s)s$', '', re.sub(r'(?<=\w{2})ie[sd]$', 'y', word))
    return word


@lru_cache(maxsize=None)
def stem(word):
    """What the forms of a word share, such as walk for walks, walking and walker."""
    word = singular(word)
    return re.sub(r'([bdgkmnprt])\1$', r'\1', re.sub(r'(?<=\w{3})(ion|ing|ed|er|e)$', '', word))


def said(word, group):
    """Whether a wanted word is among these in any form. Longer words also match the start of a compound."""
    return any(stem(word) == stem(w) or (len(word) > 3 and w.startswith(word)) for w in group)


def opening(text):
    """The first paragraph of a description, as one line."""
    return ' '.join((text or '').strip().split('\n\n')[0].split())


def about(node):
    return opening(ast.get_docstring(node))


def reads(node, name):
    """How a function or class is written when it is used."""
    return _signature(node, name).replace('(self, ', '(').replace('(self)', '()')


def sections(root):
    """(guide, heading, its lines) in reading order. A # inside an example is not a heading."""
    for guide in GUIDES:
        path = root / guide
        if not path.is_file():
            continue
        fence, heading, lines = False, None, []
        for line in path.read_text().splitlines():
            fence ^= line.startswith('```')
            title = None if fence else re.match(r'#{1,4} (.+)', line)
            if title:
                if heading:
                    yield path.name, heading, lines
                heading, lines = title[1], []
            else:
                lines.append(line)
        if heading:
            yield path.name, heading, lines


def _pieces(lines):
    """(name, text) for each table row, example line and sentence of a section."""
    fence, prose = False, []

    def told():
        text = ' '.join(prose)
        prose.clear()
        return [('', s) for s in re.split(r'(?<=[.?!])\s+(?=[A-Z*`\[])', text) if s]

    for line in [*lines, '']:
        line = line.strip()
        if line.startswith('```') or not line or line.startswith(('|', '* ', '- ')) or fence:
            yield from told()
        if line.startswith('```'):
            fence = not fence
        elif fence and line:
            yield '', line
        elif line.startswith('|') and not re.fullmatch(r'[|\s:-]+', line):
            cells = [c.strip() for c in line.strip('|').split('|')]
            yield cells[0], ' | '.join(c for c in cells if c)
        elif line:
            prose.append(line.removeprefix('* ').removeprefix('- '))


def modules(root, selected=None):
    """(name to import, path, parsed source) for every module of the shared engine."""
    base = root / 'engine'
    for path in _python(base):
        parts = path.relative_to(base).with_suffix('').parts
        name = '.'.join(parts[:-1] if parts[-1] == '__init__' else parts)
        if selected is not None and name not in selected:
            continue
        try:
            yield name, path, ast.parse(path.read_bytes())
        except (SyntaxError, ValueError):
            continue


def _value(node):
    """A constant as one line. A table shows its keys."""
    value = node.value
    if isinstance(value, ast.Constant) and len(str(value.value)) > LONG:
        return ''
    if isinstance(value, ast.Dict) and all(isinstance(k, ast.Constant) for k in value.keys):
        return ': ' + ' '.join(str(k.value) for k in value.keys)
    return ' = ' + ast.unparse(value) if value is not None else ''


def offers(tree, hidden=False):
    """(name, how it reads, description, node) for what a module gives its users."""
    for node in _top(tree.body):
        if isinstance(node, _DEFS):
            if node.name.startswith('_') and not hidden:
                continue
            yield node.name, reads(node, node.name), about(node), node
            for inner in node.body if isinstance(node, ast.ClassDef) else ():
                if isinstance(inner, _DEFS) and (hidden or not inner.name.startswith('_')):
                    name = f'{node.name}.{inner.name}'
                    yield name, reads(inner, name), about(inner), inner
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            for name in sorted(n for n in _assigned(node) if re.fullmatch(r'[A-Z][A-Z0-9_]+', n)):
                yield name, name + _value(node), '', node


def _told(line, text):
    return shorten(f'{line} • {text}' if text else line, WIDTH, placeholder=' …')


def entries(root, registry):
    """Everything that can be looked up."""
    yield from holds(root)
    for name in sorted(set(registry) - {'help'}):
        for command, does in getattr(registry[name], 'EXAMPLES', []):
            yield Entry('command', _told(command, does), f'{name} {does}', command)
    for guide, heading, lines in sections(root):
        body = list(_pieces(lines))
        yield Entry('guide', _told(f'{guide} "{heading}"', body[0][1] if body else ''), heading, '')
        for name, text in body:
            yield Entry('guide', _told(f'{guide} "{heading}"', text), name, text)
    for module, _, tree in modules(root):
        yield Entry('engine', _told(module, about(tree)), module, ast.get_docstring(tree) or '')
        for name, written, does, _ in offers(tree):
            yield Entry('engine', _told(f'{module}.{written}', does), name, f'{module} {written} {does}')


def search(found, wanted):
    """The entries that match most of the wanted words. A name counts more than a mention, and a rare word more than a common one."""
    table = [(e, set(words(e.name)), set(words(e.text))) for e in found]
    score = {}
    for word in wanted:
        hits = [(i, weight) for i, (_, name, text) in enumerate(table)
                if (weight := 3 if said(word, name) else 1 if said(word, text) else 0)]
        for i, weight in hits:
            count, total = score.get(i, (0, 0))
            score[i] = count + 1, total + weight * math.log(1 + len(table) / len(hits))
    if not score:
        return []
    enough = max(total for _, total in score.values()) * .33
    rows, shown = [], {}
    for i in sorted(score, key=lambda i: (-score[i][0], -score[i][1], i)):
        entry = table[i][0]
        if score[i][1] >= enough and shown.get(entry.kind, 0) < SHARE and entry.line not in rows and len(rows) < ROWS:
            shown[entry.kind] = shown.get(entry.kind, 0) + 1
            rows.append(entry.line)
    return rows


def films(root):
    """(film and file, text) of the earlier films' own sources, newest first."""
    archive = workspace(root) / 'archive/corner'
    released = {int(p.name[4:]): p for p in archive.glob('part*') if re.fullmatch(r'part[1-9]\d*', p.name)}
    for number, film in sorted(released.items(), reverse=True):
        if number < FILMS:
            break
        for pattern in ('*.py', f'{film.name}/*.py', 'characters/*.py'):
            for path in sorted(film.glob(pattern)):
                if path.is_file() and not path.is_symlink():
                    yield path.relative_to(archive).as_posix(), path.read_text(errors='replace')


def headline(text):
    """What a source file says about itself first."""
    return opening((re.match(r'"""(.*?)"""', text, re.S) or ('', ''))[1])


def earlier(root, wanted, most=5):
    """Files and pieces of earlier films that match most of the wanted words, by name first and newest first.

    A file that only repeats the starter file of every film is left out.
    """
    started = {path.name: headline(path.read_text()) for path in TEMPLATES.rglob('*.py')}
    found = {}
    for where, text in films(root):
        name, plain, itself = where.rpartition('/')[2], text.lower(), headline(text)
        if itself and itself == started.get(name) or not any(stem(word)[:-1] in plain for word in wanted):
            continue
        for title, does, at in [(name[:-3], itself, None), *((made[1], opening(made[2]), made.start()) for made in PIECE.finditer(text))]:
            marks = [2 if said(word, words(title)) else 1 if said(word, words(does)) else 0 for word in wanted]
            if any(marks) and title not in found:
                line = where if at is None else f'{where}:{text.count(chr(10), 0, at) + 1} {title}'
                found[title] = -sum(map(bool, marks)), -sum(marks), len(found), _told(f'../archive/corner/{line}', does)
    return [line for *_, line in sorted(found.values())[:most]]


def callers(root, module, name, most=3):
    """How the newest films call a function."""
    found = []
    call = re.compile(r'(?<![\w.])(?:\w+\.)*' + re.escape(name.split('.')[-1]) + r'\(')
    for where, text in films(root):
        if re.search(r'^\s*(?:from|import)\b.*\b' + re.escape(module.split('.')[-1]) + r'\b', text, re.M):
            line = next(((i, t) for i, t in enumerate(text.splitlines(), 1) if call.search(t) and not t.lstrip().startswith('def ')), None)
            if line:
                found.append(shorten(f'{where}:{line[0]} {line[1].strip()}', WIDTH, placeholder=' …'))
        if len(found) == most:
            break
    return found


def card(root, module, path, tree):
    """One module: what it says about itself, then one line for everything it offers."""
    itself = [' '.join(p.split()) for p in (ast.get_docstring(tree) or 'It has no description.').split('\n\n')]
    return [f'{module} is {path.relative_to(root)}', *itself, *(_told(written, does) for _, written, does, _ in offers(tree))]


def holds(root):
    """Small working excerpts from the crew restagings. Keep their real IDs so the rest is easy to find."""
    examples = [
        ('Two hands on a pistol • ready + brace', 27, 'ggun', ('g_gun', 'g_brace')),
        ('Phone at the ear • handset', 27, 'bobs', ('b_phone',)),
        ('Phone from pocket to ear • handset', 27, 'phone', ('m_phone', 'answer')),
        ('Hand over a dish • rim', 28, 'dish', ('c_push', 'push', 'f_pull', 'pull')),
        ('Open a hinged lid or folder • pinch + pivot', 26, 'lid', ('g_lift', 'opens')),
        ('Carry a cake or box in both hands • under', 25, 'cake', ('g_enter', 'g_cake')),
    ]
    for title, part, prop, keys in examples:
        rel = f'../test/virtual_crew/part{part}/cues.json'
        path = root / rel
        if not path.is_file():
            continue
        scene = json.loads(path.read_bytes())
        cues = {cue[0]: cue for cue in scene['actions']}
        excerpt = dict(props={prop: scene['props'][prop]}, actions=[cues[k] for k in keys])
        line = f'{title} • {rel} ' + json.dumps(excerpt, separators=(',', ':'))
        yield Entry('hold', line, title, line)


HELPERS = {
    'directions': 'when spoken',
    'motion': 'ease keys pulse',
    'sound': 'clock air EFFECTS shorten',
    'soundstage': 'Session.fx',
    'ensemble.studio': 'scene shadow LIGHTS',
    'marv_pistol': 'prop',
    'acting': 'MANNERS MOODS IDLES direction sights',
    'business': 'GRIPS POSES RESTS pose shown places draw',
    'ensemble.hands': 'SHAPES POINTS spec touching blend repose grip hand_axes',
    'model': 'rx ry rz mix norm Mesh.at Mesh.box Mesh.ball Mesh.tube Mesh.quad Mesh.pack',
}


def helpers(root):
    """Common staging calls on one page, with signatures and choices from the current engine."""
    lines = ['Metres, Y up, +Z forward on a face. Rotations in degrees. Frames at 30 fps, ends exclusive.',
             'corner help MODULE.py for all calls • corner help MODULE.NAME for source and examples']
    for module, _, tree in modules(root, HELPERS):
        selected = HELPERS[module].split()
        calls = [written for name, written, _, _ in offers(tree) if name in selected]
        lines.append(f'{module} • ' + ' • '.join(calls))
    lines.extend(['In staging.pose after the edit resolves, f >= directions.when("line.offer.end-4")',
                  'from ensemble import hands  # hands.grip(business.pose("M", f), "R") gives the right grip centre',
                  'With a model.Mesh named m, m.box([0, .5, 0], [.2, .1, .3], "885533")'])
    return lines


def piece(root, module, path, name, node):
    """One function, class or constant: its source, or only its head when that is long, and films that use it."""
    begin = min([node.lineno, *(d.lineno for d in getattr(node, 'decorator_list', []))])
    source = path.read_text().splitlines()[begin - 1:node.end_lineno]
    where = path.relative_to(root)
    lines = [f'{module}.{name} is {where}:{begin}-{node.end_lineno}']
    if len(source) <= SOURCE:
        lines += source
    else:
        kept = node.body[0].end_lineno if ast.get_docstring(node) else node.lineno
        lines += [*source[:max(kept - begin + 1, 1)], f'  … {len(source)} lines, all of it: corner inspect {where} --symbol {name}']
        if isinstance(node, ast.ClassDef):
            lines += ['  ' + _told(reads(n, n.name), about(n)) for n in node.body
                      if isinstance(n, _DEFS) and not n.name.startswith('_')]
    return lines + [f'Used in ../archive/corner/{line}' for line in callers(root, module, name)]


def named(root, topic):
    """The module, function or section that a topic names exactly, as lines, or None."""
    if topic.casefold() == 'holds':
        return ['Adapt the actor, prop and times. Draw with staging.PROPS and business.draw. '
                'Hand cues work with blocking.base and Python props too.', *(e.line for e in holds(root))]
    if topic.casefold() == 'helpers':
        return helpers(root)
    if topic.casefold() in ('directing', 'directing.md'):
        headings = [name for guide, name, _ in sections(root) if guide == 'DIRECTING.md']
        if headings:
            return ['corner help helpers for staging calls • corner help "HEADING" for one section of DIRECTING.md',
                    *(' • '.join(headings[i:i+4]) for i in range(1, len(headings), 4))]
    for guide, heading, lines in sections(root):
        if topic.casefold() in (heading.casefold(), f'{guide}#{heading}'.casefold()):
            twin = f'engine/{heading.casefold()}.py'
            return [f'{guide} "{heading}"', *'\n'.join(lines).strip().splitlines(),
                    *([f'The shared module: corner help {twin}'] if (root / twin).is_file() else [])]
    dotted = topic.removeprefix('engine/').removesuffix('.py').replace('/', '.')
    if not re.fullmatch(r'\w+(\.\w+)*', dotted):
        return None
    pieces = []
    for module, path, tree in modules(root):
        if dotted == module or module.endswith('.' + dotted):
            return card(root, module, path, tree)
        for name, _, _, node in offers(tree, hidden=True) if '.' in dotted else ():
            if f'.{module}.{name}'.endswith('.' + dotted):
                pieces.append((module, path, name, node))
    if len(pieces) == 1:
        return piece(root, *pieces[0])
    return [f'{module}.{name} in {path.relative_to(root)}' for module, path, name, _ in pieces] or None


def look_up(root, registry, topic):
    """Lines that answer a topic: the thing it names, or the best matches for its words."""
    found = named(root, topic)
    if found:
        return found
    wanted = list({stem(w): w for w in words(topic) if w not in IDLE}.values())
    rows = search(entries(root, registry), wanted) if wanted else []
    return rows + (earlier(root, wanted) if wanted else [])
