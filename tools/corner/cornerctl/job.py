"""Detached job process for corner build/check.

The parent CLI holds the episode lock and passes the descriptor to this
process.  This process runs one command with its output redirected to a log,
then records the exit code and timings in the job file and beside the film's
logs.  It lives in its own session, so it survives the command that started it.
"""

from .config import Layout

import argparse
import contextlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

from .util import hand_back, iso_utc, same_inode, sidecar_parts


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

    started = time.time()
    started_mono = time.monotonic()
    rc = 1
    error = None
    try:
        Path(args.log).parent.mkdir(parents=True, exist_ok=True)
        with open(args.log, 'ab') as log:
            log.write((f"\n[{iso_utc(started)}] $ {' '.join(command)}\n").encode())
            log.flush()
            env = dict(os.environ, CORNER_JOB_LOG=str(args.log))
            proc = subprocess.run(command, cwd=args.cwd, stdout=log, env=env,
                                  stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
            rc = proc.returncode
    except OSError as exc:
        error = str(exc)
    ended = time.time()
    secs = round(time.monotonic() - started_mono, 2)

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
        'status': 'done',
        'pid': os.getpid(),
        'episode': args.episode,
        'kind': args.kind,
        'mode': args.mode,
        'command': command,
        'cwd': args.cwd,
        'log': args.log,
        'exit_code': rc,
        'started': started,
        'ended': ended,
        'secs': secs,
    }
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
        'mode': args.mode, 'secs': secs,
        'result': 'ok' if rc == 0 else 'fail',
    }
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
