"""Have a fresh viewer look for broken bodies and clothes in a finished review movie."""

from .. import viewing
from ..contract import Result
from ..errors import UsageError

NAME = 'look'
HELP = 'find broken bodies and clothes'
EXAMPLES = [
    ('corner look 18', 'a chat that did not make the film sees one small picture a second'),
    ('corner look 18 --fine 1 "The ring is the rim of his cup."', 'why finding 1 needs no repair, for the owner to read'),
    ('corner look 18 --tell', 'what the owner should know, without looking'),
    ('corner look 18 --repair', 'the message for a chat that repairs what is broken'),
    ('corner look 18 --movie films/part18.mp4 --by codex:gpt-6.3-astra', 'any cut of this film, and nothing is kept'),
]


def add_arguments(parser):
    parser.add_argument('episode', type=int)
    ways = parser.add_mutually_exclusive_group()
    ways.add_argument('--fine', nargs=2, metavar=('NUMBER', 'REASON'), help='say why a finding needs no repair')
    ways.add_argument('--tell', action='store_true', help='print what the owner should know, without looking')
    ways.add_argument('--repair', action='store_true', help='print the message for a chat that repairs what is broken')
    ways.add_argument('--movie', metavar='FILE', help='look at another cut of this film and keep nothing')
    parser.add_argument('--by', metavar='WHO', help='who looks at --movie')
    return parser


def spent(row):
    """What this command sent and used, for the RESULT line."""
    tokens = (row or {}).get('tokens') or {}
    return [('sent', row['shown'] if row else 0), ('tokens', sum(v or 0 for v in tokens.values()))]


def said(lines, **more):
    return Result(NAME, summary=lines, max_lines=len(lines) + 2, **more)


def run(args, ctx):
    if args.by and not args.movie:
        raise UsageError('--by goes with --movie')
    film = viewing.Film(ctx.project_root, args.episode)
    if args.movie:
        row = viewing.elsewhere(film, args.movie, args.by)
        lines = [f'{fault["level"]:6} {viewing.when(fault)} in {viewing.listed(p["shot"] for p in fault["places"])}: '
                 f'{viewing.what(fault)}. {fault["wrong"]}' for fault in row.get('faults', [])]
        lines.append(' • '.join([f'{row["shown"]} pictures by {row["by"] or "nobody"}', *row['missed']]))
        count = len(viewing.broken(row))
        return said(lines, code=int(bool(count)) if row['by'] else 4, data=dict(look=row),
                    extra_fields=[('broken', count), *spent(row)])
    if args.tell:
        return said(viewing.tell(film))
    if args.repair:
        lines = viewing.notes(film)
        return said(lines, data=dict(notes='\n'.join(lines)))
    if args.fine:
        film.settle(*args.fine)
    row = viewing.look(film)
    lines = viewing.report(film)
    if film.closed:
        return said(lines)
    found, _ = film.standing()
    if not found['by']:
        return said(lines, code=4, errors=found['missed'], extra_fields=spent(row))
    left = [f'{viewing.what(fault)} at {viewing.when(fault)}: {fault["wrong"]}' for fault in film.left().values()]
    return said(lines, code=int(bool(left)), errors=left, data=dict(look=found),
                extra_fields=[('broken', len(left)), *spent(row)])
