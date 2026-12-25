"""End the running job of one episode together with everything it started."""

import os
from pathlib import Path
import signal
import time

from .. import jobs, progress
from ..config import Layout
from ..contract import Result
from ..errors import EnvError, RefusedError
from ..runner import _lock_held, _mark_reported, _read_json

NAME = 'stop'
HELP = 'end the running job'
EXAMPLES = [
    ('corner stop 29', 'end the job; finished movies and passed checks stay'),
]
PATIENCE = 20


def add_arguments(parser):
    parser.add_argument('episode', type=int)
    return parser


def _ours(pid):
    """The lock names the job's own process, except in the first moments, when it names the command that starts it."""
    try:
        return b'cornerctl.job' in Path(f'/proc/{pid}/cmdline').read_bytes()
    except OSError:
        return False


def run(args, ctx):
    n, root = args.episode, ctx.project_root
    job = jobs.last(ctx.cfg, root, n)
    if not job or job['state'] != 'running':
        return Result(NAME, n, summary=[f'Nothing is running for Part {n}' + (f'. Last job: {jobs.describe(job)}' if job else ''),
                                        f'NEXT corner status {n} --brief'], next=[f'corner status {n} --brief'])
    if job['kind'] == 'release':
        raise RefusedError(f'Part {n} is being released, and a delivery is never cut short', next_hint=job['command'])
    if not _ours(job['pid']):
        raise RefusedError('the job is only just starting, ask again in a second', next_hint=f'corner stop {n}')
    seen = progress.look(root, job)
    folder = Path(ctx.cfg['limits']['lock_dir'])
    os.kill(int(job['pid']), signal.SIGTERM)
    deadline = time.monotonic() + PATIENCE
    while _lock_held(folder / f'part{n}.lock'):
        if time.monotonic() > deadline:
            raise EnvError(f'the job did not end within {PATIENCE} s (pid {job["pid"]})', next_hint=f'corner status {n}')
        time.sleep(0.05)
    record = folder / f'part{n}.job.json'
    _mark_reported(record, _read_json(record) or {})
    kept = Layout(root).candidate.is_file()
    return Result(NAME, n, log=job['log'], next=[f'corner status {n} --brief', job['command']], summary=[
        f"Stopped {job['command'].removeprefix('corner ')} while {seen['doing'] or 'it was starting'}, after {seen['elapsed']} s",
        ('The newest finished movie is still in place. ' if kept else '')
        + 'Checks that passed count again for unchanged files',
        f"NEXT change what you wanted to change, then {job['command']}"])
