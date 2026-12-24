"""The approved look. No command renders it again or accepts a new one, so this one says what to do instead."""
from ..contracts import between
from ..errors import RefusedError

NAME='reference'
HELP='the approved look, and how to compare cuts'
EXAMPLES=[('corner reference render','refused, with the way to compare two cuts today'),
          ('corner reference accept --style N','refused, only the owner accepts a new look')]


def add_arguments(parser):
    parser.add_argument('action',choices=('render','accept'))
    parser.add_argument('--style')
    return parser


def run(args,ctx):
    between(ctx.project_root)
    if args.action=='accept':
        raise RefusedError('no command accepts a look. Only the owner does, by name and in so many words. Until then keep '
                           'the current version')
    raise RefusedError('the approved shots were rehearsed in the slot of Part 19, which is released, so they cannot be '
                       'rendered again this way. Compare the cuts of a film in production instead',
                       next_hint='corner review N --changes --compare MOVIE')
