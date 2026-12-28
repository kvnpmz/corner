"""One reader for every episode card, so a draft and a released card follow the same rules.

A card is "# Part N • The Corner • Title" and then one "Label • fact" line per fact. The
filmmaker keeps the story facts in the live EPISODE.md. Corner adds the facts of the approved
movie at release, so nobody copies a hash, a path or a frame count by hand.
"""
import json
import os
import re

from . import contracts, worth
from .errors import RefusedError

LIMIT = 15
SERIES = 'The Corner'
WRITTEN = ('Story', 'Cast', 'Wardrobe', 'Ending', worth.LABEL)
GENERATED = ('Master', 'SHA-256', 'Source commit', 'Script', 'Frames', 'Duration')
HEAD = re.compile(r'# Part ([1-9][0-9]*)(?:\s*•\s*(.*))?')
LINE = re.compile(r'([^•:]+?)\s*[•:]\s*(.*)')
UNFINISHED = re.compile(r'\{\{|\}\}|\b(?:TODO|TBD|SOURCE_COMMIT)\b')
KNOWN = {label.casefold(): label for label in (*WRITTEN, *GENERATED)}
ROOM = LIMIT - 1 - len(GENERATED)


def heading(n, title):
    return f'# Part {n} • {SERIES} • {title}'


def starter(n, title=None):
    """The card a new production starts with. Every TODO is the filmmaker's to replace."""
    return '\n'.join([heading(n, title or 'TODO'), *(f'{label} • TODO' for label in WRITTEN)]) + '\n'


def read(text, n):
    """(title, facts in order, everything wrong). Lines that Corner writes itself are left out."""
    lines = [(i, line.strip()) for i, line in enumerate(text.splitlines(), 1) if line.strip()]
    wrong, facts, seen, title = [], {}, set(), ''
    head = HEAD.fullmatch(lines[0][1]) if lines else None
    if not head or int(head[1]) != n:
        wrong.append(f'the first line must be "{heading(n, "title")}"')
    else:
        names = [name.strip() for name in (head[2] or '').split('•')]
        title = ' • '.join(name for name in names if name and name != SERIES)
        if not title or UNFINISHED.search(title):
            wrong.append('the title is missing')
    for i, line in lines[1:]:
        match = LINE.fullmatch(line)
        if not match:
            wrong.append(f'line {i} is not "Label • fact"')
            continue
        label = KNOWN.get(match[1].casefold(), match[1])
        if label.casefold() in seen:
            wrong.append(f'{label} appears twice')
        elif label not in GENERATED:
            facts[label] = match[2]
            if not match[2] or UNFINISHED.search(match[2]):
                wrong.append(f'{label} is unfinished')
            elif label == worth.LABEL:
                wrong += worth.unclear(match[2])
        seen.add(label.casefold())
    missing = [label for label in WRITTEN if label not in facts]
    if missing:
        wrong.append('nothing says ' + ', '.join(missing))
    if len(facts) > ROOM:
        wrong.append(f'{len(facts)} facts, keep the {ROOM} that matter so the released card stays within {LIMIT} lines')
    return title, facts, wrong


def problems(layout, n):
    """What the filmmaker still has to write in the live card."""
    try:
        _, facts, wrong = read(contracts.read(layout.card).decode(), n)
    except (OSError, UnicodeDecodeError) as exc:
        return [f'it cannot be read, {exc}']
    if not any(worth.LABEL in line for line in wrong):
        wrong += worth.missing(facts[worth.LABEL], layout.next, n)
    if any(worth.LABEL in line for line in wrong):
        wrong.append(worth.advice(layout.next, n, layout.archive))
    return wrong


def movie_facts(layout, n, sha, commit):
    """The lines Corner writes, from the verified candidate and its approval."""
    frames = json.loads(contracts.read(layout.checks/'checks.json'))['frames']
    minutes, seconds = divmod(frames/30, 60)
    values = (layout.film(n).relative_to(layout.root).as_posix(), sha, commit,
              os.path.relpath(layout.archived(n)/'SCRIPT.md', layout.root), f'{frames} at 30 fps',
              f'{int(minutes)}:{seconds:06.3f}')
    return dict(zip(GENERATED, values, strict=True))


def final(text, n, own):
    """The card to release. Finishing a finished card changes nothing."""
    title, facts, wrong = read(text, n)
    if wrong:
        raise RefusedError(f'episodes/part{n}/EPISODE.md is not finished: ' + '. '.join(wrong))
    return '\n'.join([heading(n, title), *(f'{label} • {fact}' for label, fact in (own | facts).items())]) + '\n'
