"""One bounded stream of measurements from a command's descendants. No audio, arguments or transcripts."""
from contextlib import contextmanager, suppress
import json
import os
from pathlib import Path
import re
import time
import uuid

LIMIT = 64 * 1024


def request(decision, pool=None, slots=0):
    return dict(decision, version=1, id=uuid.uuid4().hex, requested=time.time(),
                pool=pool, slots=slots)


def durations(start, admitted, work, end, *, queued=None):
    """Monotonic seconds. A request that never ran spent no time executing."""
    wait = 0 if queued is None else (end if admitted is None else admitted) - queued
    return dict(queue_seconds=round(wait, 6),
                execution_seconds=round(end - work, 6) if work is not None else 0,
                total_seconds=round(end - start, 6))


def _path(env):
    run = env.get('CORNER_RUN_ID', '')
    if re.fullmatch('[a-f0-9]{32}', run) and env.get('CORNER_LOCK_DIR'):
        return Path(env['CORNER_LOCK_DIR']) / f'run-{run}.jsonl'


def note(stage, **fields):
    path = _path(os.environ)
    if not path:
        return
    row = json.dumps(dict(stage=stage, at=time.time(), **fields), separators=(',', ':')) + '\n'
    with suppress(OSError):
        path.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(path, os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW | os.O_WRONLY, 0o600)
        try:
            if os.fstat(fd).st_size < LIMIT and len(row) <= 1024:
                os.write(fd, row.encode())
        finally:
            os.close(fd)


def collect(env, *, finish=False):
    """A missing or truncated diagnostic must never fail a film."""
    rows = []
    path = _path(env)
    if path:
        if finish:
            with suppress(OSError):
                path.with_suffix('.stop').unlink(missing_ok=True)
        with suppress(OSError):
            with path.open('rb') as f:
                for line in f.read(LIMIT + 1024).splitlines():
                    with suppress(ValueError):
                        row = json.loads(line)
                        if isinstance(row, dict) and 'stage' in row:
                            rows.append(row)
            if finish:
                path.unlink()
    return rows


@contextmanager
def timed(stage, **fields):
    start = time.monotonic()
    ok = False
    try:
        yield
        ok = True
    finally:
        note(stage, seconds=round(time.monotonic() - start, 6), ok=ok, **fields)


def cancel(env):
    path = _path(env)
    if path:
        with suppress(OSError):
            path.with_suffix('.stop').touch()


def cancelled(env):
    path = _path(env)
    return bool(path and path.with_suffix('.stop').exists())
