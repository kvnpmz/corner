"""Find earlier designs and inspect their released pictures. Only the owner accepts a look."""
import json
from pathlib import Path
import re

from .. import contracts, looks, movie
from ..contract import Result
from ..errors import RefusedError, UsageError
from ..util import sha256_file

NAME = 'reference'
HELP = 'find earlier designs and see released frames'
EXAMPLES = [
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
    return re.findall(r'[^\W_]+', text.casefold().replace('\\n', ' '))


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


def _find(root, terms):
    words = _words(' '.join(terms))
    if not words:
        raise UsageError('give words to find on the film cards')
    matches = []
    for card in (root/'films').glob('part*.md'):
        part = re.fullmatch(r'part([1-9]\d*)', card.stem)
        if not part or card.resolve() != card or not card.is_file():
            continue
        n = int(part[1])
        lines = [line for line in card.read_text().splitlines() if set(words) <= set(_words(line))]
        if lines:
            matches.append(dict(part=n, card=f'films/{card.name}', mentions=lines,
                                sources=list(_sources(root, n, words))[:3]))
    if not matches:
        raise UsageError('no matching film card, try fewer words or corner help WORDS')
    matches.sort(key=lambda row: -row['part'])
    lines = ['Multiple films match. Check the part and design before fitting.' if len(matches) > 1
             else 'Film card match • confirm in the released picture']
    for row in matches[:10]:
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
