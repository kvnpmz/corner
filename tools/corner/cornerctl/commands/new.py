"""Claim the episode number the owner assigned. The same as corner fork N."""
from .fork import run

NAME='new'
HELP='same as fork, needs the number the owner assigned'
EXAMPLES=[('corner new 26','claim Part 26 and install its starter files'),
          ('corner new 26 --dry-run','preview without writing')]


def add_arguments(parser):
    parser.add_argument('episode',type=int,nargs='?',help='the number the owner assigned')
    parser.add_argument('--dry-run',action='store_true')
    parser.set_defaults(source=None)
    return parser
