"""Run forced video checks or replay counterexamples for diagnosis."""

from ..config import Layout

import os

from ..contract import Result
from ..errors import EnvError
from ..runner import run_job_command

NAME = 'check'
HELP = 'run video_check --force [--deep]; log + digest'
EXAMPLES = [
    ('corner check 14', 'forced normal video_check as a job'),
    ('corner check 14 --deep', 'forced deep video_check'),
    ('corner check 15 --replay', 'diagnose saved cases from corner check, never certify a pass'),
    ('corner check 14 --detach', 'start and return at once'),
]


def add_arguments(parser):
    parser.add_argument('episode', type=int, help='episode number')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--deep', action='store_true', help='run the deep check')
    mode.add_argument('--replay', action='store_true', help='diagnostic only, rerun saved cases')
    parser.add_argument('--wait', type=int, default=None,
                        help='seconds to wait before returning running (default 240)')
    parser.add_argument('--detach', action='store_true', help='start and return at once')
    parser.add_argument('--dry-run', action='store_true', help='plan only')
    return parser


def run(args, ctx):
    n = args.episode
    checker = ctx.cfg['project']['checker']
    if not ctx.project_root.joinpath(checker).is_file() and not os.path.isfile(checker):
        raise EnvError(f'video_check.py not found: {checker}')
    python = ctx.cfg['project']['venv_python']
    command = [python, str(checker), Layout(ctx.project_root).next.name, '--root', str(ctx.project_root)]
    if args.deep:
        command.append('--deep')
    command.append('--replay' if args.replay else '--force')
    mode = 'replay' if args.replay else 'deep' if args.deep else 'normal'
    return run_job_command(
        ctx, n, 'check', mode, command, args.wait,
        detach=args.detach, dry_run=args.dry_run)
