"""Find earlier designs and inspect their released pictures. Only the owner accepts a look."""
import json
from pathlib import Path
import re

from .. import catalog, contracts, looks, movie, worth
from ..contract import Result
from ..errors import RefusedError, UsageError
from ..util import sha256_file

NAME = 'reference'
HELP = 'find what earlier films made and see released frames'
EXAMPLES = [
    ('corner reference find poster', 'which films made one, and where it is in their code'),
    ('corner reference find "no plans today"', 'compare mentions on film cards and locate source'),
    ('corner reference frames 26 90,910', 'labelled frames from the verified master'),
    ('corner reference render', 'refused, with the way to compare two cuts today'),
    ('corner reference accept --style N', 'refused, only the owner accepts a new look'),
]


def add_arguments(parser):
    parser.add_argument('action', choices=('render', 'accept', 'find', 'frames'))
    parser.add_argument('terms', nargs='*', metavar='WORDS')
    parser.add_argument('--style')
    return parser


def _words(text):
    """The words in a text. A plural counts as its singular, so "curtain" finds "curtains" too."""
    return [catalog.singular(w) for w in re.findall(r'[^\W_]+', text.casefold().replace('\\n', ' '))]


def _sources(root, n, words):
    """Short textual leads, including prints split between two lines. Never import the archive."""
    archive = contracts.local(root.parent, f'archive/corner/part{n}')
    for path in sorted(archive.glob('*.py')):
        if path.is_symlink() or not path.is_file():
            continue
        lines = path.read_text(errors='replace').splitlines()
        for i, line in enumerate(lines):
            if words[0] in _words(line) and set(words) <= set(_words(' '.join(lines[i:i+2]))):
                yield f'../archive/corner/part{n}/{path.name}:{i+1}'
                break


def _told(line):
    """(words to search, what to show, where it is) for a card line, or for each thing on its "Worth copying" line."""
    label, _, fact = line.partition(' • ')
    if label != worth.LABEL:
        return [(line, line, None)]
    return [(said, said, file and f'{file} {name}') for said, file, name in worth.things(fact)]


def _cards(root):
    for card in sorted((root/'films').glob('part*.md')):
        part = re.fullmatch(r'part([1-9]\d*)', card.stem)
        if part and card.resolve() == card and card.is_file():
            yield int(part[1]), card, [row for line in card.read_text().splitlines() for row in _told(line)]


def _find(root, terms):
    words = _words(' '.join(terms))
    if not words:
        raise UsageError('give words to find on the film cards')
    cards = list(_cards(root))
    for near in (False, True):
        matches = []
        for n, card, rows in cards:
            found = [(shown, place) for text, shown, place in rows
                     if (all(catalog.said(w, _words(text)) for w in words) if near else set(words) <= set(_words(text)))]
            if found:
                pieces = [dict(words=shown, source=f'../archive/corner/part{n}/{place}') for shown, place in found if place]
                sources = [p['source'] for p in pieces] or ([] if near else list(_sources(root, n, words))[:3])
                matches.append(dict(part=n, card=f'films/{card.name}', mentions=[shown for shown, _ in found],
                                    pieces=pieces, sources=sources, near=near))
        if matches:
            break
    else:
        raise UsageError('no matching film card, try fewer words or corner help WORDS')
    # What a film offers for copying comes before a story that only mentions the word.
    matches.sort(key=lambda row: (not row['pieces'], -row['part']))
    lines = [('Close matches, no card has exactly those words. ' if near else '') +
             ('Multiple films match. Check the part and design before fitting.' if len(matches) > 1
              else 'Film card match • confirm in the released picture')]
    for row in matches[:10]:
        if row['pieces']:
            lines.append(f"{row['card']} • " + ' • '.join(f"{p['words']} • {p['source']}" for p in row['pieces'][:3]))
            continue
        mention = next((s for s in row['mentions'] if not s.startswith('#')), row['mentions'][0])
        lines.append(f"{row['card']} • {mention[:220]}" + ''.join(f' • {p}' for p in row['sources']))
    if len(matches) > 10:
        lines.append(f'{len(matches)-10} more in --json')
    lines.append('See corner reference frames PART FRAME,FRAME')
    return Result(NAME, summary=lines, data=dict(matches=matches))


def _frames(ctx, terms):
    if len(terms) != 2 or not re.fullmatch(r'[1-9]\d*', terms[0]):
        raise UsageError('use corner reference frames PART FRAME,FRAME')
    n, root = int(terms[0]), ctx.project_root
    path = contracts.local(root, f'films/part{n}.mp4')
    contracts.insist(path.is_file(), f'missing {path.name}')
    layout = contracts.released(root, n)
    digest = sha256_file(path)
    if layout == contracts.CURRENT:
        record = json.loads(contracts.read(path.with_suffix('.checks.json')))
        approved, verified = record.get('approval'), record.get('verified')
        contracts.insist(record.get('episode') == n and isinstance(approved, dict) and isinstance(verified, dict)
                         and approved.get('episode') == n and verified.get('status') == 'ok'
                         and approved.get('approved_sha256') == verified.get('master_sha256') == digest,
                         f'Part {n} does not match its approval')
    # Frame numbers belong to the master, even when the old shot board is missing.
    if not re.fullmatch(r'\d+(,\d+)*', terms[1]):
        raise UsageError('choose comma-separated frame numbers')
    frames = sorted(set(map(int, terms[1].split(','))))
    if len(frames) > looks.MOST:
        raise UsageError(f'choose at most {looks.MOST} frames')
    png, _ = looks.sheet(lambda fs, size: movie.pictures(path, fs, size), frames,
                         [f'Part {n} / f{f}' for f in frames], movie.dimensions(path))
    contracts.insist(sha256_file(path) == digest, 'movie changed while reading frames')
    dest = Path(ctx.cfg['limits']['cache_dir']) / 'references' / f'part{n}-{contracts.sha(png)[:16]}.png'
    movie.save_review(dest, png)
    return Result(NAME, n, summary=[f'{path.name} • {digest}', f'Sheet {dest}'],
                  artifacts=dict(sheet=str(dest)), data=dict(sha256=digest, frames=frames))


def run(args, ctx):
    contracts.between(ctx.project_root)
    if args.action == 'find':
        return _find(ctx.project_root, args.terms)
    if args.action == 'frames':
        return _frames(ctx, args.terms)
    if args.action == 'accept':
        raise RefusedError('no command accepts a look. Only the owner does, by name and in so many words. Until then keep '
                           'the current version')
    raise RefusedError('the approved shots were rehearsed in the slot of Part 19, which is released, so they cannot be '
                       'rendered again this way. Compare the cuts of a film in production instead',
                       next_hint='corner review N --changes --compare MOVIE')
