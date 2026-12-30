"""What a finished film offers the next ones: the "Worth copying" line of its card, how it is written and what it points at.

The line lists things a later film could use, with semicolons between them. Each one says what the audience would
call it, adds another word somebody might search for, and ends with its file and name in the film's folder:
wanted poster, flyer (paper.py wanted). corner reference find searches the words and prints the place.
"""
import ast
import json
import re

from . import contracts
from .catalog import IDLE, stem, words
from .errors import CornerError

LABEL = 'Worth copying'
FEW, MANY = 2, 5
EXAMPLE = 'wanted poster, flyer (paper.py wanted); shooting range, grass (grounds.py outdoors)'
THING = re.compile(r'(.+?)\s*\(\s*([\w./-]+\.\w+)\s+([\w-]+)\s*\)')
DECLARED = re.compile(r'\b(?:void|bool|int|float|[iu]?vec[234]|mat[234])\s+(\w+)\s*\(|#define\s+(\w+)')
WIRING = frozenset('base design details draw fit levels main pose prepare process prop reflection solve stage textures upload'.split())


def things(line):
    """(words, file, name) for each thing on the line. One that can't be read keeps its text and has no file."""
    out = []
    for part in filter(None, map(str.strip, line.split(';'))):
        match = THING.fullmatch(part)
        out.append(match.groups() if match else (part, None, None))
    return out


def unclear(line):
    """What is wrong with how the line is written."""
    found, wrong = things(line), []
    if not FEW <= len(found) <= MANY:
        wrong.append(f'{LABEL} has {len(found)}, list {FEW} to {MANY} things with semicolons between them')
    for said, file, _ in found:
        if file is None:
            wrong.append(f'{LABEL} needs a place in brackets after "{said}", its file and its name in the code')
            continue
        first, *others = ({stem(w) for w in words(name) if w not in IDLE} for name in said.split(','))
        if not first or not any(other - first for other in others):
            wrong.append(f'{LABEL} needs a second word for "{said}", one that somebody might search for instead')
    return wrong


def names(path):
    """Everything one of a film's files gives a name: functions, classes and tables, a shader's functions, or a scene's IDs."""
    text = path.read_text(errors='replace')
    if path.suffix == '.json':
        scene = json.loads(text)
        tables = [scene.get(key) or {} for key in ('cameras', 'marks', 'moments', 'props', 'surfaces')]
        return ({name for table in tables for name in table} | {shot['id'] for shot in scene.get('shots', ())}
                | {action[0] for action in scene.get('actions', ())})
    if path.suffix != '.py':
        return {name for pair in DECLARED.findall(text) for name in pair if name}
    tree = ast.parse(text)
    return {x.name for x in ast.walk(tree) if isinstance(x, (ast.FunctionDef, ast.ClassDef))} | {
        t.id for x in tree.body for t in getattr(x, 'targets', ()) if isinstance(t, ast.Name)}


def missing(line, folder, n):
    """What the line points at that isn't in the film's own files."""
    from .audit import own_files
    own, wrong = {p.relative_to(folder).as_posix() for p in own_files(folder, n)} | {'cues.json'}, []
    for _, file, name in things(line):
        if file is None:
            continue
        try:
            path = contracts.local(folder, file)
            if file not in own or not path.is_file():
                wrong.append(f'{LABEL} points at {file}, which is not one of the files this film wrote')
            elif name not in names(path):
                wrong.append(f'{LABEL} points at "{name}", and {file} has nothing by that name')
        except (CornerError, OSError, SyntaxError, LookupError, TypeError, ValueError) as exc:
            wrong.append(f'{LABEL} points at {file}, which cannot be read, {exc}')
    return wrong


def biggest(folder, n, archive, most=6):
    """The largest pieces a film added that no earlier film has, as "file name", for whoever writes the line."""
    from .audit import code
    try:
        found = [b for b in code(folder, n, archive).blocks if b.fresh > 7 and b.name not in WIRING
                 and not b.name.isupper() and b.why not in ('checks', 'stage setup') and not b.file.endswith('.glsl')]
    except (CornerError, OSError, SyntaxError, ValueError):
        return []
    return [f'{b.file} {b.name}' for b in sorted(found, key=lambda b: -b.fresh)[:most]]


def advice(folder, n, archive):
    """How to write the line, with this film's own pieces to choose from."""
    made = biggest(folder, n, archive)
    return f'Write it like this: {EXAMPLE}' + (f'. The biggest new pieces here are {", ".join(made)}' if made else '')
