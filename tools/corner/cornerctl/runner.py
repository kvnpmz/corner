"""Background job runner for corner build and check."""

from .config import Layout

import fcntl
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from .config import TOOL_ROOT
from .contract import Result
from .errors import EnvError, RefusedError, UsageError
from .util import human_bytes, sidecar_parts, utc_stamp

MOVIE_ENTRY = ['sh', 'next/run', 'engine/render_cut.py']

DIGEST_PATTERNS = [
    re.compile(r'^(PASS|FAIL|VERIFY)\b'),
    re.compile(r'Traceback'),
    re.compile(r'Error|AssertionError'),
    re.compile(r'^Encoded .* [0-9.]+$'),
    re.compile(r'status (pass|fail)'),
    re.compile(r'verification_seconds'),
    re.compile(r'\b[0-9a-f]{64}\b'),
]
ERROR_RE = re.compile(r'Traceback|Error|AssertionError|^FAIL\b')


def _write_json(path, payload):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + f'.{os.getpid()}.tmp')
    with open(tmp, 'w') as handle:
        json.dump(payload, handle, indent=1, sort_keys=True)
    os.replace(tmp, path)


def _read_json(path):
    try:
        with open(path, 'r') as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return None


def _mark_reported(job_file, job):
    if not job_file:
        return
    fresh = _read_json(job_file) or dict(job)
    if fresh.get('status') == 'done' and not fresh.get('reported'):
        fresh['reported'] = True
        try:
            _write_json(job_file, fresh)
        except OSError:
            pass


def _alive(pid):
    if not pid:
        return False
    try:
        os.kill(int(pid), 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return False
    return True


def _holder_pid(lock_path):
    try:
        text = Path(lock_path).read_text(errors='replace').strip()
        return int(text.split()[0]) if text else None
    except (OSError, ValueError):
        return None


def _lock_held(lock_path):
    try:
        fd = os.open(str(lock_path), os.O_RDWR)
    except OSError:
        return False
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
        fcntl.flock(fd, fcntl.LOCK_UN)
        return False
    finally:
        os.close(fd)


def _build_env(cfg):
    env = dict(os.environ)
    venv_bin = str(Path(cfg['project']['venv_python']).parent)
    path = env.get('PATH', '')
    parts = path.split(':') if path else []
    if venv_bin not in parts[:1]:
        env['PATH'] = venv_bin + (':' + path if path else '')
    env['OPENBLAS_NUM_THREADS'] = '1'
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    env['PYTHONUNBUFFERED'] = '1'
    pp = env.get('PYTHONPATH', '')
    if str(TOOL_ROOT) not in pp.split(':'):
        env['PYTHONPATH'] = str(TOOL_ROOT) + (':' + pp if pp else '')
    return env


def _log_location(project, episode, kind, cfg):
    out_part = Layout(project).next
    cli_dir = Layout(project).checks / 'cli'
    try:
        if out_part.is_dir():
            cli_dir.mkdir(parents=True, exist_ok=True)
            return cli_dir, f"{kind}-{utc_stamp()}.log", cli_dir / 'events.jsonl'
    except OSError:
        pass
    fallback = Path(cfg['limits']['log_dir'])
    fallback.mkdir(parents=True, exist_ok=True)
    return fallback, f"part{episode}-{kind}-{utc_stamp()}.log", fallback / f'part{episode}-events.jsonl'


def _scan_log(path):
    lines = []
    try:
        size = os.path.getsize(path)
        with open(path, 'r', errors='replace') as handle:
            for raw in handle:
                lines.append(raw.rstrip('\n'))
    except OSError:
        return {'lines': [], 'digest': [], 'first_error': None, 'size': 0}
    digest = []
    first_error = None
    for idx, text in enumerate(lines):
        if any(rx.search(text) for rx in DIGEST_PATTERNS):
            digest.append((idx, text.strip()))
        if first_error is None and ERROR_RE.search(text):
            first_error = idx
    return {'lines': lines, 'digest': digest, 'first_error': first_error, 'size': size}


def _artifacts(project, episode):
    out_part = Layout(project).next
    found = {}
    for name in ('candidate.mp4', 'candidate.sha256', 'contact_sheet.jpg'):
        path = out_part / name
        if path.is_file():
            try:
                found[f'next/{name}'] = path.stat().st_size
            except OSError:
                found[f'next/{name}'] = 0
    return found


def _clip(text, width=180):
    text = ' '.join(str(text).split())
    return text if len(text) <= width else text[:width - 1] + '…'


def _job_result(ctx, episode, kind, job, log_path, attached=False, max_lines=None,
                job_file=None):
    cfg = ctx.cfg
    _mark_reported(job_file, job)
    budget = int(max_lines or cfg['limits']['output_lines']) - 1
    project = ctx.project_root
    rc = int(job.get('exit_code', 1))
    secs = float(job.get('secs', 0.0))
    mode = job.get('mode') or ''
    cmd_text = f"{kind} {episode}" + (f" {mode}" if mode else '')
    artifacts = {} if kind == 'direct' else _artifacts(project, episode)
    scan = _scan_log(log_path)
    summary = []
    errors = []
    next_hints = []
    token = 'ok'
    code = 0

    if rc == 0:
        head = f"{cmd_text} ok exit=0 secs={secs:.1f}"
        if attached:
            head += ' (attached)'
        summary.append(head)
        digest = scan['digest']
        if episode >= 18 and kind == 'build':
            # Nested verification already emits one roll-up per pass.
            digest = [(i, line) for i, line in digest if not re.match(r'^PASS \d+/\d+ ', line)]
        lines_left = budget - 1 - (1 if artifacts else 0)
        if digest:
            for _idx, text in digest[:max(0, lines_left)]:
                summary.append(_clip(text))
            if len(digest) > lines_left > 0:
                summary.append(f"... {len(digest) - lines_left} more digest lines in log")
        else:
            summary.append('log clean: no digest lines')
        if artifacts:
            parts = [f"{name} ({human_bytes(size)})" for name, size in artifacts.items()]
            summary.append('artifacts: ' + ', '.join(parts))
        if kind == 'build' and episode >= 18:
            from .production import next_step
            next_hints = [next_step(project, episode)]
            summary = summary[:budget-1] + ['NEXT ' + next_hints[0]]
        elif kind == 'build':
            next_hints = [f"corner prompt release {episode} --sha <sha>",
                          f"corner status {episode}"]
        else:
            next_hints = [f"corner status {episode}"]
    else:
        code = 1
        token = 'fail'
        errors.append(f"{cmd_text} exited {rc}")
        head = f"{cmd_text} failed exit={rc} secs={secs:.1f}"
        if attached:
            head += ' (attached)'
        summary.append(head)
        excerpt_lines = int(cfg['limits']['error_excerpt_lines'])
        excerpt_bytes = int(cfg['limits']['error_excerpt_bytes'])
        first = scan['first_error']
        lines = scan['lines']
        if first is None:
            first = max(0, len(lines) - 1)
            start = max(0, len(lines) - min(excerpt_lines, max(1, budget - 3)))
        else:
            start = max(0, first - 3)
        max_excerpt = max(1, budget - 3)
        used = 0
        added = 0
        for text in lines[start:start + excerpt_lines]:
            if added >= max_excerpt:
                break
            clip = _clip(text, 200)
            if not clip:
                continue
            if used + len(clip) + 1 > excerpt_bytes:
                break
            used += len(clip) + 1
            summary.append(clip)
            added += 1
        if not added:
            summary.append('no output captured')
        next_hints = [f"inspect {log_path}", _resume_command(kind, episode, mode)]
        if len(summary) < budget:
            summary.append('NEXT ' + next_hints[0])

    summary = summary[:budget]
    result = Result(cmd=kind, episode=episode, summary=summary, code=code,
                    token=token, artifacts={k: str(project / k) for k in artifacts},
                    errors=errors, next=next_hints, log=str(log_path))
    return result


def _resume_command(kind, episode, mode):
    if kind == 'check' and mode == 'replay':
        return f'corner check {episode} --replay'
    return f'corner {kind} {episode}' + (f' {mode}' if kind in ('build', 'direct') and mode else '')


def run_job_command(ctx, episode, kind, mode, command, wait_seconds,
                    detach=False, dry_run=False, max_lines=None, render=None):
    """Run command as the episode's detached job; render(ctx, episode, kind, job,
    log_path, attached) may format a finished job of this kind."""
    cfg = ctx.cfg
    project = ctx.project_root
    budget = int(max_lines or cfg['limits']['output_lines']) - 1
    master = Layout(project).film(episode)
    if master.exists():
        raise RefusedError(
            f"part {episode} is released (films/part{episode}.mp4 exists); refusing to run {kind}",
            next_hint=f"corner status {episode}")
    if dry_run:
        summary = [
            f"dry-run: would run {' '.join(command)}",
            f"cwd {project}",
            f"episode part {episode} is not released",
        ]
        return Result(cmd=kind, episode=episode, summary=summary,
                      next=[command[-1] if command else ''],
                      code=0)

    max_wait = min(int(cfg['limits']['max_wait_seconds']), 280)
    if wait_seconds is None:
        wait_seconds = int(cfg['limits']['build_wait_seconds'])
    if detach:
        wait_seconds = 0
    if wait_seconds < 0:
        raise UsageError('--wait must be zero or positive')
    if wait_seconds > max_wait:
        raise UsageError(
            f'--wait must be at most {max_wait} seconds so the command returns '
            'within the five minute tool timeout')

    lock_dir = Path(cfg['limits']['lock_dir'])
    lock_dir.mkdir(parents=True, exist_ok=True)
    lock_path = lock_dir / f'part{episode}.lock'
    job_file = lock_dir / f'part{episode}.job.json'

    def movie(cmd):
        return (cmd or [])[:len(MOVIE_ENTRY)] == MOVIE_ENTRY

    def require_compatible(job):
        if (episode >= 18 or 'direct' in (kind, job.get('kind')) or movie(command) or movie(job.get('command'))) and (
                job.get('kind') != kind or job.get('command') != command or job.get('cwd') != str(project)):
            raise RefusedError('different job, attach to the same command',
                               next_hint=f'corner status {episode} --brief')
        replay = ('check', 'replay')
        if replay in ((kind, mode), (job.get('kind'), job.get('mode'))) and job.get('command') != command:
            raise RefusedError('diagnostic replay requires the same check command',
                               next_hint=f'corner status {episode} --brief')
        if (kind == 'verify' or job.get('kind') == 'verify') and (
                job.get('kind') != kind or job.get('mode') != mode or job.get('cwd') != str(project)):
            raise RefusedError('different job, verify requires the same groups and mode',
                               next_hint=f'corner status {episode} --brief')

    def finish(job, log_path, attached):
        if attached:
            require_compatible(job)
        if render is not None and job.get('kind') == kind:
            _mark_reported(job_file, job)
            return render(ctx, episode, kind, job, str(log_path), attached)
        return _job_result(ctx, episode, kind, job, log_path, attached=attached,
                           max_lines=max_lines, job_file=job_file)

    fd = os.open(str(lock_path), os.O_RDWR | os.O_CREAT, 0o644)
    acquired = False
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            acquired = True
        except BlockingIOError:
            acquired = False

        if not acquired:
            holder = _holder_pid(lock_path)
            job = _read_json(job_file)
            os.close(fd)
            fd = None
            if not job or int(job.get('episode', -1)) != episode:
                raise RefusedError(
                    f"another corner job or release is running for part {episode}"
                    + (f" (pid {holder})" if holder else ""),
                    next_hint=f"corner status {episode}")
            require_compatible(job)
            if job.get('status') == 'done':
                jpid = job.get('pid')
                if holder is not None and jpid is not None and int(holder) != int(jpid):
                    raise RefusedError(
                        f"another corner job or release is running for part {episode}"
                        f" (pid {holder})", next_hint=f"corner status {episode}")
                log_path = job.get('log') or ''
                return finish(job, log_path, True)
            job = _wait_attached(job, job_file, lock_path,
                                 wait_seconds, budget, episode, kind, mode,
                                 project, cfg)
            if job.get('_still_running'):
                return job['_result']
            log_path = job.get('log') or ''
            return finish(job, log_path, True)

        prior = _read_json(job_file)
        if (prior and prior.get('status') == 'done'
                and int(prior.get('episode', -1)) == episode
                and prior.get('kind') == kind
                and (prior.get('mode') or '') == (mode or '')
                and ((episode < 18 and not movie(command)) or (prior.get('command') == command and prior.get('cwd') == str(project)))
                and not prior.get('reported')):
            log_path = prior.get('log') or ''
            return finish(prior, log_path, True)

        os.ftruncate(fd, 0)
        os.lseek(fd, 0, os.SEEK_SET)
        os.write(fd, str(os.getpid()).encode())

        cli_dir, log_name, event_file = _log_location(project, episode, kind, cfg)
        log_path = cli_dir / log_name
        if kind in ('verify', 'direct') and log_path.exists():
            log_path = cli_dir / f'{log_path.stem}-{time.time_ns()}.log'
        started = time.time()
        meta = {
            'status': 'running', 'episode': episode, 'kind': kind,
            'mode': mode, 'command': command, 'cwd': str(project),
            'log': str(log_path), 'started': started, 'pid': None,
        }
        _write_json(job_file, meta)

        child_argv = [
            sys.executable, '-B', '-m', 'cornerctl.job',
            '--lock-fd', str(fd), '--lock-path', str(lock_path),
            '--job-file', str(job_file), '--event-file', str(event_file),
            '--log', str(log_path), '--cwd', str(project),
            '--episode', str(episode), '--kind', kind, '--mode', mode,
            '--', *command,
        ]
        env = _build_env(cfg)
        out_handle = open(log_path, 'ab')
        try:
            proc = subprocess.Popen(
                child_argv, cwd=str(TOOL_ROOT), env=env,
                stdin=subprocess.DEVNULL, stdout=out_handle,
                stderr=subprocess.STDOUT, start_new_session=True,
                pass_fds=(fd,), close_fds=True)
        finally:
            out_handle.close()
        os.lseek(fd, 0, os.SEEK_SET)

        deadline = time.monotonic() + wait_seconds
        while True:
            job = _read_json(job_file)
            if job and job.get('status') == 'done':
                return finish(job, str(log_path), False)
            now = time.monotonic()
            if now >= deadline:
                break
            if proc.poll() is not None:
                time.sleep(0.15)
                job = _read_json(job_file)
                if job and job.get('status') == 'done':
                    return finish(job, str(log_path), False)
                break
            time.sleep(0.05)

        job = _read_json(job_file)
        if job and job.get('status') == 'done':
            return finish(job, str(log_path), False)
        elapsed = round(time.monotonic() - (deadline - wait_seconds), 1)
        pid = proc.pid
        cmd_text = f"{kind} {episode}" + (f" {mode}" if mode else '')
        summary = [
            f"{cmd_text} running pid={pid} elapsed={elapsed:.0f}s",
            f"log {log_path}",
            f"rerun {_resume_command(kind, episode, mode)} to keep waiting, or corner status {episode}",
        ]
        result = Result(cmd=kind, episode=episode, summary=summary[:budget],
                        code=0, token='ok', log=str(log_path),
                        extra_fields=[('state', 'running'), ('pid', pid)],
                        next=[_resume_command(kind, episode, mode), f"corner status {episode}"])
        return result
    finally:
        if fd is not None:
            try:
                os.close(fd)
            except OSError:
                pass


def _wait_attached(job, job_file, lock_path, wait_seconds, budget, episode,
                   kind, mode, project, cfg):
    start = time.monotonic()
    deadline = start + wait_seconds
    log_path = job.get('log') or ''
    while True:
        current = _read_json(job_file)
        if current and current.get('status') == 'done':
            return current
        if not _lock_held(lock_path):
            time.sleep(0.1)
            current = _read_json(job_file)
            if current and current.get('status') == 'done':
                return current
            break
        if time.monotonic() >= deadline:
            break
        time.sleep(0.05)

    current = _read_json(job_file)
    if current and current.get('status') == 'done':
        return current
    elapsed = round(time.monotonic() - start, 1)
    running_kind = (current or job).get('kind', kind)
    running_mode = (current or job).get('mode', '')
    holder = _holder_pid(lock_path) or (current or job).get('pid')
    cmd_text = f"{kind} {episode}" + (f" {mode}" if kind == 'build' and mode else '')
    summary = [
        f"{cmd_text} attached to running {running_kind} {running_mode} pid={holder} elapsed={elapsed:.0f}s",
        f"log {log_path}",
        f"rerun {_resume_command(kind, episode, mode)} to keep waiting, or corner status {episode}",
    ]
    result = Result(cmd=kind, episode=episode, summary=summary[:budget],
                    code=0, token='ok', log=str(log_path) if log_path else None,
                    extra_fields=[('state', 'running')],
                    next=[_resume_command(kind, episode, mode), f"corner status {episode}"])
    return {'_still_running': True, '_result': result}
