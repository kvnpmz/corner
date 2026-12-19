"""Build a movie or run an episode mode with log capture and digest."""

from ..contract import Result
from ..errors import EnvError
from ..runner import run_job_command

NAME = 'build'
HELP = 'run a build mode with a detached log and digest'
EXAMPLES = [
    ('corner build 19 voices', 'measure alternate reads and report transcripts'),
    ('corner build 19 approve', 'lock the auditioned takes only'),
    ('corner build 19 models', 'validate posed GLBs in Blender'),
    ('corner build 19 candidate', 'parallel render, full verification and evidence'),
    ('corner build 14 candidate', 'render and check the candidate; waits up to 240 s'),
    ('corner build 14 prep --wait 120', 'one wrapper mode; rerun to attach while running'),
    ('corner build 14 candidate --detach', 'start and return at once'),
    ('corner build 14 workprint --dry-run', 'show the command only'),
]


def add_arguments(parser):
    parser.add_argument('episode', type=int, help='episode number')
    parser.add_argument('mode', help='build mode, for example candidate')
    parser.add_argument('args', nargs='*', help='arguments passed to the mode')
    parser.add_argument('--wait', type=int, default=None,
                        help='seconds to wait before returning running (default 240)')
    parser.add_argument('--detach', action='store_true', help='start and return at once')
    parser.add_argument('--dry-run', action='store_true', help='plan only')
    return parser


def run(args, ctx):
    n = args.episode
    wrapper = ctx.cfg['project']['wrapper'].format(n=n)
    wrapper_path = ctx.project_root / wrapper
    if not wrapper_path.is_file():
        raise EnvError(f'wrapper not found: {wrapper_path}',
                       next_hint=f"write {wrapper} in {ctx.project_root}")
    if n >= 18 and args.mode in ('beat', 'workprint', 'look', 'candidate'):
        from .direct import movie_command
        command = movie_command(args.mode, *args.args)
    else:
        command = ['bash', wrapper, args.mode, *args.args]
    mode = ' '.join([args.mode, *args.args]) if n >= 18 and args.mode == 'beat' else args.mode
    return run_job_command(
        ctx, n, 'build', mode, command, args.wait,
        detach=args.detach, dry_run=args.dry_run)
