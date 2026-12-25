"""Admission to expensive work across episode jobs sharing a lock directory."""
import fcntl
import os
import shlex
import time
from contextlib import contextmanager

from .errors import UsageError


def _build(mode):
    name = shlex.split(mode)[0]
    if name == 'voices':
        return 'voice'
    if name in ('candidate', 'look', 'workprint'):
        return 'render'


def _prepare(mode):
    return 'render' if mode == '--candidate' else None


POLICIES = dict(build=_build, prepare=_prepare)


def allocation(kind, mode, limits):
    """Resolve the submitting client's policy once, before detaching."""
    pool = POLICIES[kind](mode) if kind in POLICIES else None
    if not pool:
        return []
    name = pool + '_slots'
    slots, seconds = limits[name], limits['queue_timeout_seconds']
    if type(slots) is not int or not 0 <= slots <= 64:
        raise UsageError(f'{name} must be an integer from 0 (unlimited) to 64')
    if not slots:
        return []
    if type(seconds) is not int or not 1 <= seconds <= 86400:
        raise UsageError('queue_timeout_seconds must be an integer from 1 to 86400')
    return ['--pool', pool, '--slots', str(slots), '--queue-timeout', str(seconds)]


@contextmanager
def reserve(folder, pool, slots, timeout, episode, stopped, notify):
    """Hold one kernel lock through command exit. File contents are diagnostic only.

    Never unlink slots. Pass the open descriptor to the command so even an
    abrupt supervisor exit cannot admit a second job while that command runs.
    """
    if not pool:
        yield ()
        return
    deadline = time.monotonic() + timeout
    waiting = None
    while not stopped:
        if waiting and time.monotonic() >= deadline:
            raise TimeoutError(f'{waiting} for {timeout} s, queue timeout expired')
        owners = []
        for index in range(slots):
            path = folder / f'{pool}-{index}.lock'
            fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o644)
            try:
                try:
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    owner = os.pread(fd, 32, 0)
                    if owner.isdigit():
                        owners.append('Part ' + owner.decode())
                    continue
                os.ftruncate(fd, 0)
                os.write(fd, str(episode).encode())
                if waiting:
                    notify(None)
                yield (fd,)
                return
            finally:
                os.close(fd)
        message = f'queued for a {pool} slot' + (' behind ' + ', '.join(owners) if owners else '')
        if waiting != message:
            notify(message)
            waiting = message
        time.sleep(max(0, min(deadline - time.monotonic(), 0.25)))
    raise InterruptedError('stopped while queued')
