"""Claim the next free production slot."""
from .fork import run

NAME='new'
HELP='claim the next free episode and install the current contract'
EXAMPLES=[('corner new --dry-run','preview the next available number')]


def add_arguments(parser):
    parser.add_argument('--from',dest='source',type=int)
    parser.add_argument('--dry-run',action='store_true')
    parser.set_defaults(episode=None)
    return parser
