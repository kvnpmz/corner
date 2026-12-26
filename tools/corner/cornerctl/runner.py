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

from . import progress, resources, telemetry
from .config import TOOL_ROOT
from .contract import Result
from .errors import FailError, RefusedError, UsageError
from .util import human_bytes, utc_stamp

MOVIE_ENTRY = ['sh', 'next/run', 'engine/render_cut.py']
RECORD = 'job.json'

DIGEST_PATTERNS = [
    re.compile(r'^(PASS|FAIL|VERIFY|WARN)\b'),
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
    if fresh.get('log') == job.get('log') and fresh.get('status') == 'done' and not fresh.get('reported'):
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


def _build_env(cfg, decision=None):
    env = dict(os.environ)
    venv_bin = str(Path(cfg['project']['venv_python']).parent)
    path = env.get('PATH', '')
    parts = path.split(':') if path else []
    if venv_bin not in parts[:1]:
        env['PATH'] = venv_bin + (':' + path if path else '')
    env.update(resources.environment(cfg['limits'], decision))
    for key in ('CORNER_RUN_ID', 'CORNER_STEP_DEADLINE', 'CORNER_TRANSCRIBE_FD'):
        env.pop(key, None)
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
                found[str(path.relative_to(project))] = path.stat().st_size
            except OSError:
                found[str(path.relative_to(project))] = 0
    return found


def _clip(text, width=180):
    text = ' '.join(str(text).split())
    return text if len(text) <= width else text[:width - 1] + '…'


def _picture_risks(episode, digest):
    """Keep the early findings visible even when many individual shots have warnings."""
    exposures = dict.fromkeys(line for _, line in digest if line.startswith('WARN sampled exposure '))
    risks = dict.fromkeys(m[1] for _, line in digest
                          if (m := re.match(r"^WARN .+'s eyes in ([\w-]+): encoded risk,", line)))
    lines = [_clip(line, 300) for line in exposures]
    if risks:
        lines.append(f"Recheck {len(risks)} encoded eye risks • corner direct {episode} eyes {','.join(risks)}")
    return lines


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

    if job.get('stopped'):
        again = _resume_command(kind, episode, mode)
        summary = [f'{cmd_text} was stopped after {secs:.0f} s. Nothing failed',
                   f'NEXT corner status {episode} --brief, or {again} to start it again']
        return Result(cmd=kind, episode=episode, summary=summary, code=1, token='fail', log=str(log_path),
                      errors=[summary[0]], next=[f'corner status {episode} --brief', again])
    if rc == 0:
        head = f"{cmd_text} ok exit=0 secs={secs:.1f}"
        if attached:
            head += ' (attached)'
        summary.append(head)
        digest = scan['digest']
        if kind in ('build', 'prepare'):
            summary.extend(_picture_risks(episode, digest))
            digest = [(i, line) for i, line in digest if not re.match(r'^PASS \d+/\d+ |^WARN sampled exposure ', line)]
            digest.sort(key=lambda item: not item[1].startswith('WARN '))
        lines_left = budget - len(summary) - (1 if artifacts else 0)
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
        if kind in ('build', 'prepare'):
            from .production import next_step
            next_hints = [next_step(project, episode)]
            summary = summary[:budget-1] + ['NEXT ' + next_hints[0]]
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
        again = _resume_command(kind, episode, mode)
        command, note = recovery.hint(cfg, project, episode, '\n'.join(summary[1:]))
        next_hints = [command, again] if command else [f"inspect {log_path}", again]
        tail = [note] if note else []
        tail.append(f'NEXT {command}, then {again}' if command and command != again else f'NEXT {next_hints[0]}')
        summary = summary[:budget - len(tail)] + tail

    if job.get('save_error'):
        retry = f'corner save {episode} {mode}'
        summary = [f"Local save failed: {job['save_error']}", 'NEXT '+retry] + summary
        next_hints.insert(0,retry)
        code, token = 1, 'fail'
    if job.get('milestone'):
        summary.insert(1,'Local milestone '+job['milestone'])
    summary = summary[:budget]
    result = Result(cmd=kind, episode=episode, summary=summary, code=code,
                    token=token, artifacts={k: str(project / k) for k in artifacts},
                    errors=errors, next=next_hints, log=str(log_path))
    return result


from .jobs import resume as _resume_command, matches, identity, overtaken
from . import recovery


def _wait_seconds(cfg, requested):
    limits = cfg['limits']
    seconds = limits['build_wait_seconds'] if requested is None else requested
    maximum = limits['max_wait_seconds']
    if type(seconds) is not int or seconds < 0:
        raise UsageError('--wait must be zero or positive')
    if type(maximum) is not int or seconds > maximum:
        raise UsageError(f'--wait takes at most {maximum} seconds. The job goes on by itself, and the same command '
                         'joins it again')
    return seconds


def _await(ctx, job_file, deadline, until, alive, initial):
    """The job's record once it is over, has reached a stage, or time is up.

    A person or agent at the terminal is told once when each stage begins.
    """
    told = {}
    queued = None
    while True:
        job = _read_json(job_file)
        if not job or job.get('log') != initial.get('log'):
            raise RefusedError('job record replaced while waiting', next_hint=f"corner status {initial['episode']} --brief")
        if job.get('status') == 'done':
            return job
        if queued != job.get('waiting_for'):
            queued = job.get('waiting_for')
            if not (ctx.json_mode or ctx.quiet):
                print(queued or 'Slot acquired, starting work', file=sys.stderr, flush=True)
        began = job.get('stages') or {}
        if began != told:
            if not (ctx.json_mode or ctx.quiet):
                print(progress.describe(progress.look(ctx.project_root, job)), file=sys.stderr, flush=True)
                if 'drawing' in began and 'drawing' not in told and until != 'drawing':
                    for warning in _picture_risks(job['episode'], _scan_log(job['log'])['digest']):
                        print(warning, file=sys.stderr, flush=True)
            told = began
        if not alive():
            final = _read_json(job_file) or {}
            if final.get('log') == job['log'] and final.get('status') == 'done':
                return final
            raise FailError('job was cut off before reporting a result',
                            next_hint=f"corner status {initial['episode']} --brief")
        remaining = deadline - time.monotonic()
        if until in began or remaining <= 0:
            return job
        time.sleep(min(remaining, 0.25 if not until else 0.1))


def _going_on(ctx, episode, kind, mode, job, log_path, until, attached, detached, reader=None):
    """What a wait says when it ends before the job does."""
    root = ctx.project_root
    seen = progress.look(root, job)
    again = _resume_command(kind, episode, mode)
    name = again.removeprefix('corner ')
    summary = [f"{name} is running{' (attached)' if attached else ''}: {progress.describe(seen)}", f'log {log_path}']
    if log_path and kind in ('build', 'prepare'):
        summary.extend(_picture_risks(episode, _scan_log(log_path)['digest']))
    following = [reader or again, f'corner status {episode} --brief']
    reached = until in (job.get('stages') or {})
    if reached:
        movie = _artifacts(root, episode).keys() & {str(Layout(root).candidate.relative_to(root))}
        if until == 'movie' and 'candidate' in name and movie:
            following.insert(0, f'corner review {episode} --shot ID --sheet')
            summary.append(f'NEXT look at {movie.pop()} now, the checks go on: {following[0]}. Then {again}')
        else:
            summary.append(f'NEXT {again} waits for the rest')
    else:
        summary.append(f'NEXT {following[0]} waits for the rest. It returns as soon as the job is over')
    summary.append(f'corner stop {episode} ends it, if you already know what has to change')
    accepted = detached or reached
    return Result(cmd='direct' if reader else kind, episode=episode, summary=summary, code=0 if accepted else 5,
                  token='ok' if accepted else 'running', log=str(log_path) if log_path else None,
                  extra_fields=[('state', 'running'), ('stage', seen['stage'] or 'start')], next=following,
                  data=dict(state='running', progress=seen))


def await_audition(ctx, episode, wait_seconds, reader):
    """Join an active audition as a reader. Never launch voices or consume the writer's result."""
    seconds = _wait_seconds(ctx.cfg, wait_seconds)
    folder = Path(ctx.cfg['limits']['lock_dir'])
    record = folder / f'part{episode}.job.json'
    lock = folder / f'part{episode}.lock'
    job = _read_json(record) or _read_json(Layout(ctx.project_root).checks / 'cli' / RECORD)
    if not (job and job.get('cwd') == str(ctx.project_root) and job.get('episode') == episode
            and job.get('kind') == 'build' and job.get('mode', '').split()[:1] == ['voices']):
        return
    if job.get('status') == 'running':
        if not record.is_file():
            raise FailError('audition was cut off', next_hint=f'corner status {episode} --brief')
        job = _await(ctx, record, time.monotonic() + seconds, None, lambda: _lock_held(lock), job)
        if job.get('status') != 'done':
            return _going_on(ctx, episode, 'build', job['mode'], job, job['log'], None, True, False, reader)
    if job.get('exit_code') != 0:
        raise FailError(f"audition did not finish successfully, see {job['log']}",
                        next_hint=f'corner build {episode} voices')


def run_job_command(ctx, episode, kind, mode, command, wait_seconds,
                    detach=False, dry_run=False, max_lines=None, render=None, until=None):
    """Run command as the episode's detached job; render(ctx, episode, kind, job,
    log_path, attached) may format a finished job of this kind.  until names a
    stage of progress.STAGES at which the wait may already end."""
    cfg = ctx.cfg
    project = ctx.project_root
    master = Layout(project).film(episode)
    if master.exists():
        raise RefusedError(
            f"part {episode} is released (films/part{episode}.mp4 exists); refusing to run {kind}",
            next_hint=f"corner status {episode}")
    from .contracts import paths
    command = paths(episode, command)
    if dry_run:
        summary = [
            f"dry-run: would run {' '.join(command)}",
            f"cwd {project}",
            f"episode part {episode} is not released",
        ]
        return Result(cmd=kind, episode=episode, summary=summary,
                      next=[command[-1] if command else ''],
                      code=0)

    detached = detach or wait_seconds == 0
    wait_seconds = _wait_seconds(cfg, 0 if detach else wait_seconds)
    decision = resources.plan(cfg['limits'])
    allocation = resources.allocation(kind, mode, cfg['limits'])

    lock_dir = Path(cfg['limits']['lock_dir'])
    lock_dir.mkdir(parents=True, exist_ok=True)
    lock_path = lock_dir / f'part{episode}.lock'
    job_file = lock_dir / f'part{episode}.job.json'

    def require_compatible(job):
        if not matches(job,kind,episode,mode,command,project):
            raise RefusedError('different job, attach to the same command',
                               next_hint=f'corner status {episode} --brief')

    def finish(job, log_path, attached):
        if attached:
            require_compatible(job)
        if render is not None and job.get('kind') == kind:
            _mark_reported(job_file, job)
            result = render(ctx, episode, kind, job, str(log_path), attached)
        else:
            result = _job_result(ctx, episode, kind, job, log_path, attached=attached,
                                 max_lines=max_lines, job_file=job_file)
        newer = overtaken(project, episode, job)
        if newer:
            result.summary[0] += (f". {', '.join(newer[:4])}{' and more' if len(newer) > 4 else ''} changed after this began, "
                                  'so run it again for the new version')
            result.data = dict(result.data or {}, overtaken=newer)
        return result

    fd = os.open(str(lock_path), os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o644)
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
            job = _await(ctx, job_file, time.monotonic() + wait_seconds, until, lambda: _lock_held(lock_path), job)
            log_path = job.get('log') or ''
            if job.get('status') != 'done':
                return _going_on(ctx, episode, kind, mode, job, log_path, until, True, detached)
            return finish(job, log_path, True)

        prior = _read_json(job_file)
        if (prior and prior.get('status') == 'done'
                and int(prior.get('episode', -1)) == episode
                and prior.get('kind') == kind
                and (prior.get('mode') or '') == (mode or '')
                and matches(prior,kind,episode,mode,command,project)
                and not prior.get('reported')):
            log_path = prior.get('log') or ''
            return finish(prior, log_path, True)

        os.ftruncate(fd, 0)
        os.lseek(fd, 0, os.SEEK_SET)
        os.write(fd, str(os.getpid()).encode())

        cli_dir, log_name, event_file = _log_location(project, episode, kind, cfg)
        log_path = cli_dir / log_name
        if log_path.exists():
            log_path = cli_dir / f'{log_path.stem}-{time.time_ns()}.log'
        pool = resources.pool_for(kind, mode)
        measurement = telemetry.request(decision, pool, cfg['limits'][pool + '_slots'] if pool else 0)
        requested_mono = time.monotonic()
        started = measurement['requested']
        meta = {
            'resources': measurement,
            'identity':identity(kind,episode,mode,command,project),
            'status': 'running', 'episode': episode, 'kind': kind,
            'mode': mode, 'command': command, 'cwd': str(project),
            'log': str(log_path), 'started': started, 'pid': None,
        }
        _write_json(job_file, meta)
        record = Layout(project).checks / 'cli' / RECORD
        if record.parent.is_dir():
            _write_json(record, meta)

        child_argv = [
            sys.executable, '-B', '-m', 'cornerctl.job',
            '--lock-fd', str(fd), '--lock-path', str(lock_path),
            '--job-file', str(job_file), '--record', str(record), '--event-file', str(event_file),
            '--log', str(log_path), '--cwd', str(project),
            '--episode', str(episode), '--kind', kind, '--mode=' + mode,
            *allocation, '--', *command,
        ]
        env = _build_env(cfg, decision)
        env.update(CORNER_RUN_ID=measurement['id'], CORNER_REQUEST_MONO=str(requested_mono))
        out_handle = open(log_path, 'ab')
        try:
            proc = subprocess.Popen(
                child_argv, cwd=str(TOOL_ROOT), env=env,
                stdin=subprocess.DEVNULL, stdout=out_handle,
                stderr=subprocess.STDOUT, start_new_session=True,
                pass_fds=(fd,), close_fds=True)
        finally:
            out_handle.close()
        job = _await(ctx, job_file, time.monotonic() + wait_seconds, until, lambda: proc.poll() is None, meta)
        if job.get('status') == 'done':
            return finish(job, str(log_path), False)
        return _going_on(ctx, episode, kind, mode, job, log_path, until, False, detached)
    finally:
        if fd is not None:
            try:
                os.close(fd)
            except OSError:
                pass
