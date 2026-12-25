"""Build a movie or run an episode mode with log capture and digest."""

from ..config import Layout
from ..contract import Result
from ..errors import EnvError
from ..runner import run_job_command

NAME = 'build'
HELP = 'run a build mode as a background job'
EXAMPLES = [
    ('corner build 14 voices', 'measure alternate reads and report transcripts'),
    ('corner build 14 approve', 'lock the auditioned takes only'),
    ('corner build 14 prep --wait 120', 'one mode; the same command joins it again while it runs'),
    ('corner build 14 models', 'validate posed GLBs in Blender'),
    ('corner build 14 workprint --dry-run', 'show the command only'),
    ('corner build 14 candidate --detach', 'render and check again. corner prepare 14 --candidate commits and prepares first'),
]


def add_arguments(parser):
    parser.add_argument('episode', type=int, help='episode number')
    parser.add_argument('mode', help='build mode, for example candidate')
    parser.add_argument('args', nargs='*', help='arguments passed to the mode')
    parser.add_argument('--wait', type=int, default=None,
                        help='seconds to wait before returning running (default 240)')
    parser.add_argument('--until', choices=['drawing', 'movie'],
                        help='return already when the scene checks have passed, or when the movie is written')
    parser.add_argument('--detach', action='store_true', help='start and return at once')
    parser.add_argument('--dry-run', action='store_true', help='plan only')
    return parser


def run(args, ctx):
    n = args.episode
    wrapper = f'{Layout(ctx.project_root).relative}/build.sh'
    if not (ctx.project_root/wrapper).is_file():
        raise EnvError(f'wrapper not found: {wrapper}', next_hint=f'corner fork {n}')
    if args.mode in ('beat', 'workprint', 'look', 'candidate'):
        from .direct import movie_command
        command = movie_command(args.mode, *args.args)
    else:
        command = ['bash', wrapper, args.mode, *args.args]
    import shlex
    mode = shlex.join([args.mode, *args.args])
    return run_job_command(
        ctx, n, 'build', mode, command, args.wait,
        detach=args.detach, dry_run=args.dry_run, until=args.until)
