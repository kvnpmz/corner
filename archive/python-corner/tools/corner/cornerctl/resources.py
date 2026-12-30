"""Admission to expensive work across episode jobs sharing a lock directory."""
from collections.abc import Callable
from pathlib import Path
import fcntl
import os
import shlex
import time
from contextlib import contextmanager
from contextvars import ContextVar

from . import capacity, telemetry
from .errors import UsageError


def _build(mode):
    name = shlex.split(mode)[0]
    if name == 'voices':
        return 'voice'
    if name in ('candidate', 'look', 'workprint'):
        return 'render'


def _prepare(mode):
    return 'render' if mode == '--candidate' else None


POLICIES: dict[str, Callable[[str], str | None]] = dict(build=_build, prepare=_prepare)


def pool_for(kind, mode):
    return POLICIES[kind](mode) if kind in POLICIES else None


def validate(limits):
    for name, high in [('voice_slots', 64), ('render_slots', 64), ('transcribe_slots', 64),
                       ('cpu_threads', 4096), ('mesh_workers', 6), ('queue_timeout_seconds', 86400)]:
        low = int(name == 'queue_timeout_seconds')
        if type(limits[name]) is not int or not low <= limits[name] <= high:
            raise UsageError(f'{name} must be an integer from {low} to {high}')
    if not isinstance(limits['sizing'], str) or limits['sizing'] not in capacity.SIZING:
        raise UsageError('sizing must be current or quota')
    if limits['transcribe_backend'] not in ('vulkan', 'cpu'):
        raise UsageError('transcribe_backend must be vulkan, the graphics chip, or cpu, the processor')
    if not isinstance(limits['lock_dir'], str) or not Path(limits['lock_dir']).is_absolute():
        raise UsageError('lock_dir must be an absolute path')


def plan(limits):
    validate(limits)
    c = capacity.detect(limits['cpu_threads'])
    return dict(cpu_budget=c.budget, visible=c.visible, sizing=limits['sizing'],
                mesh_workers=capacity.workers(c, limits['sizing'], limits['mesh_workers']),
                transcribe_slots=limits['transcribe_slots'], transcribe_backend=limits['transcribe_backend'])


def environment(limits, decision=None):
    decision = decision or plan(limits)
    return dict(CORNER_MESH_WORKERS=str(decision['mesh_workers']),
                CORNER_TRANSCRIBE_SLOTS=str(decision['transcribe_slots']),
                CORNER_TRANSCRIBE_BACKEND=decision['transcribe_backend'],
                CORNER_QUEUE_TIMEOUT=str(limits['queue_timeout_seconds']),
                CORNER_LOCK_DIR=limits['lock_dir'])


def allocation(kind, mode, limits):
    """Resolve the submitting client's policy once, before detaching."""
    pool = pool_for(kind, mode)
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
    if _owner.get() is not None:
        raise RuntimeError('recognition must be the last reservation')
    if not pool or not slots:
        yield ()
        return
    deadline = time.monotonic() + timeout
    waiting = None
    while not (stopped() if callable(stopped) else stopped):
        if time.monotonic() >= deadline:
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
                if time.monotonic() >= deadline:
                    raise TimeoutError(f'{pool} queue timeout expired')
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

_owner = ContextVar('recognition_owner', default=None)


@contextmanager
def recognition(kind, requests, misses):
    owned = _owner.get()
    if owned is not None:
        yield owned
        return
    slots = int(os.environ.get('CORNER_TRANSCRIBE_SLOTS', 0))
    folder = Path(os.environ.get('CORNER_LOCK_DIR', '/dev/shm/corner-locks'))
    episode = os.environ.get('CORNER_SLOT', '').partition('part')[2]
    start = time.monotonic()
    deadline = float(os.environ.get('CORNER_STEP_DEADLINE', 'inf'))
    timeout = min(int(os.environ.get('CORNER_QUEUE_TIMEOUT', 1800)), deadline - start)
    if slots:
        folder.mkdir(parents=True, exist_ok=True)
    admitted = queued = None
    requested = time.time()
    ok = False

    def notify(message):
        nonlocal queued
        if message and queued is None:
            queued = time.monotonic()
        telemetry.note('recognition', kind=kind, waiting=message)

    def cancelled():
        return telemetry.cancelled(os.environ)

    try:
        with reserve(folder, 'transcribe', slots, timeout, episode, cancelled, notify) as fds:
            if time.monotonic() >= deadline or cancelled():
                raise InterruptedError('recognition stopped or verification deadline reached')
            admitted = time.monotonic()
            token = _owner.set(fds)
            try:
                yield fds
                ok = True
            finally:
                _owner.reset(token)
    finally:
        telemetry.note('recognition', kind=kind, requested=requested, slots=slots, ok=ok,
                       requests=requests, misses=misses, reused=requests - misses,
                       **telemetry.durations(start, admitted, admitted, time.monotonic(), queued=queued))
