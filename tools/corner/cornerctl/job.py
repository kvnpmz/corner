"""Detached job process for corner build/check.

The parent CLI holds the episode lock and passes the descriptor to this
process.  This process runs one command with its output redirected to a log and
notes when each stage begins.  At the end it records the exit code and timings
in the job file and beside the film's logs.  It lives in its own session, so it
survives the command that started it.  SIGTERM ends the command with everything
it started, and the record says that it was stopped.
"""

from .config import Layout

import argparse
import contextlib
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

from .progress import Stages
from .resources import reserve
from . import telemetry
from .util import end_all, hand_back, iso_utc, same_inode, sidecar_parts

LOOK_SECONDS = 0.5


def _write_json_atomic(path, payload):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + f'.{os.getpid()}.tmp')
    with open(tmp, 'w') as handle:
        json.dump(payload, handle, indent=1, sort_keys=True)
    os.replace(tmp, path)


def _append_event(path, payload):
    if not path:
        return
    try:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'a') as handle:
            handle.write(json.dumps(payload, separators=(',', ':')) + '\n')
    except OSError:
        pass


def _update(args, **fields):
    try:
        job = json.loads(Path(args.job_file).read_text())
    except (OSError, ValueError):
        return
    job.update(fields, pid=os.getpid())
    for path in filter(None, (args.job_file, args.record)):
        if Path(path).parent.is_dir():
            with contextlib.suppress(OSError):
                _write_json_atomic(path, job)


def _follow(proc, args, stages, stopped):
    """Wait for the command. Keep the stage it is in on record, and end all of it when asked to stop."""
    while True:
        try:
            return proc.wait(timeout=LOOK_SECONDS)
        except subprocess.TimeoutExpired:
            pass
        if stopped:
            end_all(proc.pid)
            return proc.wait()
        if stages.update():
            _update(args, stages=stages.began)


def run(argv):
    parser = argparse.ArgumentParser(prog='corner-job')
    parser.add_argument('--lock-fd', type=int, required=True)
    parser.add_argument('--lock-path', required=True)
    parser.add_argument('--job-file', required=True)
    parser.add_argument('--record', default='')
    parser.add_argument('--event-file', default='')
    parser.add_argument('--log', required=True)
    parser.add_argument('--cwd', required=True)
    parser.add_argument('--episode', type=int, required=True)
    parser.add_argument('--kind', required=True)
    parser.add_argument('--mode', default='')
    parser.add_argument('--pool')
    parser.add_argument('--slots', type=int)
    parser.add_argument('--queue-timeout', type=int)
    parser.add_argument('command', nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)

    from .contracts import select, validate
    select(args.cwd,args.episode)
    validate(Path(args.cwd).resolve(),args.episode)
    command = list(args.command)
    if command and command[0] == '--':
        command = command[1:]

    if not same_inode(args.lock_fd, args.lock_path):
        return 3

    try:
        os.ftruncate(args.lock_fd, 0)
        os.lseek(args.lock_fd, 0, os.SEEK_SET)
        os.write(args.lock_fd, str(os.getpid()).encode())
    except OSError:
        pass

    measurement = json.loads(Path(args.job_file).read_bytes())['resources']
    started = measurement['requested']
    started_mono = float(os.environ.pop('CORNER_REQUEST_MONO'))
    admitted = work = work_started = queued = None
    rc = 1
    error = None
    stopped = []

    def cancel(*_):
        stopped.append(True)
        telemetry.cancel(os.environ)

    signal.signal(signal.SIGTERM, cancel)
    stages = Stages(args.log)
    stages.started = started_mono
    try:
        Path(args.log).parent.mkdir(parents=True, exist_ok=True)
        with open(args.log, 'ab') as log:
            log.write((f"\n[{iso_utc(started)}] $ {' '.join(command)}\n").encode())
            log.flush()
            env = dict(os.environ, CORNER_JOB_LOG=str(args.log))

            def notify(message):
                nonlocal queued
                if message and queued is None:
                    queued = time.monotonic()
                _update(args, waiting_for=message)
                log.write(f"[{iso_utc()}] {message or 'slot acquired'}\n".encode())
                log.flush()

            with reserve(Path(args.lock_path).parent, args.pool, args.slots, args.queue_timeout,
                         args.episode, stopped, notify) as slots:
                if stopped:
                    raise InterruptedError('stopped before starting')
                admitted = time.monotonic()
                measurement['admitted'] = time.time()
                work_started = time.time()
                work = time.monotonic()
                try:
                    proc = subprocess.Popen(command, cwd=args.cwd, stdout=log, env=env,
                                            pass_fds=(args.lock_fd, *slots),
                                            stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
                except OSError:
                    work_started = work = None
                    raise
                measurement['work_started'] = work_started
                _update(args, work_started=work_started, resources=measurement)
                rc = _follow(proc, args, stages, stopped)
                stages.update()
    except OSError as exc:
        error = str(exc)
        print(f'FAIL {error}', flush=True)
    ended = time.time()
    measurement.update(telemetry.durations(started_mono, admitted, work, time.monotonic(), queued=queued),
                       completed=ended, activity=telemetry.collect(os.environ, finish=True))
    secs = round(measurement['total_seconds'], 2)

    sha = None
    layout = Layout(args.cwd)
    try:
        sidecar = layout.sidecar
        if sidecar.is_file():
            sha, _ = sidecar_parts(sidecar)
    except OSError:
        pass

    from .jobs import identity
    payload = {
        'identity':identity(args.kind,args.episode,args.mode,command,args.cwd),
        'status': 'done', 'resources': measurement,
        'pid': os.getpid(),
        'episode': args.episode,
        'kind': args.kind,
        'mode': args.mode,
        'command': command,
        'cwd': args.cwd,
        'log': args.log,
        'exit_code': rc,
        'started': started,
        'work_started': work_started,
        'ended': ended,
        'secs': secs,
        'stages': stages.began,
    }
    if stopped and rc:
        payload['stopped'] = True
    if rc==0 and args.kind=='build' and args.mode in ('approve','prep','workprint','candidate'):
        try:
            from .saves import save
            payload['milestone']=save(Path(args.cwd),args.episode,args.mode)
        except Exception as exc:
            payload['save_error']=str(exc)
    if error:
        payload['error'] = error
    event = {
        'ts': iso_utc(ended), 'cmd': args.kind, 'ep': args.episode,
        'mode': args.mode, 'secs': secs, 'resources': measurement, 'log': Path(args.log).name,
        'result': 'ok' if rc == 0 else 'stopped' if stopped else 'fail',
    }
    if stages.began:
        event['stages'] = stages.began
    if sha:
        event['sha'] = sha
    if error:
        event['error'] = error
    _append_event(args.event_file, event)
    if args.record and Path(args.record).parent.is_dir():
        with contextlib.suppress(OSError):
            _write_json_atomic(args.record, payload)
    hand_back(layout.next, layout.library/'vo', layout.root.parent/'.git')
    with contextlib.suppress(OSError):
        _write_json_atomic(args.job_file, payload)
    return 0


def main():
    return run(sys.argv[1:])


if __name__ == '__main__':
    raise SystemExit(main())
