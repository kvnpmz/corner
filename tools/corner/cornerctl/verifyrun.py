"""Detached body of corner verify: run the plan in order and stop at the first failure.

cornerctl.job starts this module with the episode lock held and its stdout in the job
log (CORNER_JOB_LOG).  Each step writes its own log under <job log stem>/, and the JSON
report next to the job log is rewritten after every step, so a caller can attach,
show progress and, at the end, print only the failure and its repair hints.
"""

from .config import Layout

import argparse
import json
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

from . import production, preflight, releaselib, repairs, verifycache, verifyplan
from .config import load_config
from .errors import CornerError
from .util import iso_utc, utc_stamp

ERROR_RE = re.compile(r'^(?:FAIL\b|ERROR\b|fatal:|timed out after|cannot start:|near_freeze_ranges |'
                      r'suspect_exposure |unexpected_duplicates |large_changes )')
FRAME_RE = re.compile(r'File "([^"]+)", line (\d+)')
RAISED_RE = re.compile(r'^(\w+(?:Error|Exception|Exit)\b.*)$', re.M)
HEAD_BYTES = 4096


def write_json(path, payload):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + f'.{os.getpid()}.tmp')
    tmp.write_text(json.dumps(payload, indent=1, sort_keys=True, default=str))
    os.replace(tmp, path)


def step_env(cfg):
    """The clean environment corner-release uses for its checks."""
    try:
        return releaselib.load(cfg).checks.base_env()
    except CornerError:
        keep = ('PATH', 'LANG', 'LANGUAGE', 'LC_ALL', 'TZ', 'TERM', 'XDG_RUNTIME_DIR')
        env = {k: v for k, v in os.environ.items() if k in keep}
        env['PATH'] = (str(Path(cfg['project']['venv_python']).parent) + ':'
                       + env.get('PATH', '/usr/local/bin:/usr/bin:/bin'))
        env.update(PYTHONDONTWRITEBYTECODE='1', PYTHONUNBUFFERED='1', OPENBLAS_NUM_THREADS='1')
        return env


def run_command(argv, cwd, env, log_path, timeout):
    started = time.monotonic()
    with open(log_path, 'wb') as log:
        log.write(('$ ' + ' '.join(argv) + '\n').encode())
        log.flush()
        try:
            proc = subprocess.Popen(argv, cwd=str(cwd), env=env, stdout=log,
                                    stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                    start_new_session=True)
        except OSError as exc:
            log.write(f'cannot start: {exc}\n'.encode())
            return 127, time.monotonic() - started, False
        try:
            code = proc.wait(timeout=timeout)
            timed_out = False
        except subprocess.TimeoutExpired:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except OSError:
                pass
            proc.wait()
            code, timed_out = -9, True
            log.write(f'\ntimed out after {timeout} s\n'.encode())
    return code, time.monotonic() - started, timed_out


def _clip(text, width=200):
    text = ' '.join(str(text).split())
    return text if len(text) <= width else text[:width - 1] + '…'


def diagnose(text, root, limit):
    """(excerpt lines, 'file:line message' or None) for a failed step's output."""
    lines = [s for s in text.splitlines() if s.strip() and not s.startswith('$ ')]
    findings = [s for s in lines if ERROR_RE.match(s)]
    raised = RAISED_RE.findall(text)
    chosen = findings + raised[-1:]
    if not chosen:
        chosen = [s for s in lines if not s.startswith(('PASS ', 'verification_seconds '))][-limit:]
    excerpt = [_clip(line) for line in chosen][:limit]
    where = None
    frames = FRAME_RE.findall(text)
    root_text = str(root) + os.sep
    local = [(f, l) for f, l in frames if not f.startswith('/') or f.startswith(root_text)]
    if local:
        name, line_no = local[-1]
        if name.startswith(root_text):
            name = name[len(root_text):]
        where = _clip(f'{name}:{line_no} ' + (raised[-1] if raised else ''), 180).strip()
    return excerpt, where


def hints(text, vals, group):
    entries = [e for e in repairs.match(text[:65536] + '\n' + text[-65536:])]
    specific = [e for e in entries if e.key != 'traceback']
    chosen = (specific or entries)[:2]
    fixes, notes, keys = [], [], []
    for entry in chosen:
        keys.append(entry.key)
        for template in entry.fixes[:2]:
            fix = repairs.fill(template, vals)
            if fix not in fixes:
                fixes.append(fix)
        if entry.notes:
            notes.append(repairs.fill(entry.notes, vals))
    return keys, fixes[:3], notes[:1]


def main(argv=None):
    parser = argparse.ArgumentParser(prog='corner-verify-run')
    parser.add_argument('--project', required=True)
    parser.add_argument('--episode', type=int, required=True)
    parser.add_argument('--groups', default='all')
    parser.add_argument('--candidate-build', action='store_true')
    parser.add_argument('--changed', action='store_true')
    args = parser.parse_args(argv)

    cfg = load_config(args.project)
    root = Path(args.project).resolve()
    n = args.episode
    from .contracts import select, validate
    select(root,n)
    validate(root,n)
    cfg['verify']['script_command'] = ['sh', Layout(root).relative+'/run','{script}']
    groups = verifyplan.parse_groups(args.groups)
    if args.changed and 'release' in groups:
        parser.error('release checks require fresh verification')
    job_log = os.environ.get('CORNER_JOB_LOG')
    if job_log:
        report_path = Path(job_log).with_suffix('.json')
    else:
        report_path = Layout(root).checks / 'cli' / f'verify-{utc_stamp()}.json'
    step_dir = report_path.with_suffix('')
    step_dir.mkdir(parents=True, exist_ok=True)
    limit = int(cfg['verify'].get('excerpt_lines', 8))
    timeout = int(cfg['verify'].get('step_timeout_seconds', 1800))
    started = time.time()
    if args.candidate_build and (groups != list(verifyplan.GROUPS) or args.changed):
        parser.error('candidate builds require all groups and fresh checks')
    plan = verifyplan.build(cfg, root, n, groups, candidate_build=args.candidate_build)
    steps = plan['steps']
    vals = repairs.values(n, None, root, cfg['project']['venv_python'])
    report = {
        'episode': n, 'groups': groups, 'state': 'running', 'result': None,
        'changed': args.changed, 'reused': 0,
        'started': iso_utc(started), 'total': len(steps), 'passed': 0, 'skipped': 0,
        'notes': plan['notes'], 'steps': [], 'failed': None, 'log': job_log,
    }
    for step in steps:
        report['steps'].append({k: step[k] for k in ('index', 'group', 'name', 'kind', 'argv', 'skip')}
                               | {'status': 'pending'})
    certify = not args.changed and {'standard','episode'} <= set(groups)
    full = 'release' in groups
    if certify:
        production.receipt(root, False).unlink(missing_ok=True)
        if full:
            production.receipt(root, True).unlink(missing_ok=True)
    write_json(report_path, report)
    env = step_env(cfg)
    cache = verifycache.Reuse(cfg, root, n, env)
    if cache.warning:
        report['notes'].append(cache.warning)

    initial = None
    if certify:
        try:
            production.wiring(Layout(root))
            initial = production.sources(root)
        except (CornerError, OSError, ValueError, TypeError, KeyError):
            pass  # Let direction-ready give the specific diagnosis.
    for step, record in zip(steps, report['steps']):
        label = f"{step['index']}/{len(steps)} {step['group']} {step['name']}"
        if step['skip']:
            record.update(status='skip', reason=step['skip'])
            report['skipped'] += 1
            print(f'SKIP {label}: {step["skip"]}', flush=True)
            write_json(report_path, report)
            continue
        record['status'] = 'running'
        record['started'] = iso_utc()
        write_json(report_path, report)
        print(f'RUN  {label}', flush=True)
        if step['blocked']:
            finding = step['blocked']
            record.update(status='fail', secs=0.0, findings=[finding])
            print(f"FAIL {label}: {finding['key']}: {finding['message']}", flush=True)
            report['failed'] = {k: step[k] for k in ('index', 'group', 'name')}
            break
        if step['kind'] == 'preflight':
            t0 = time.monotonic()
            try:
                result = preflight.run(cfg, root, n, skip=('lock','production','guide-draft'))
            except CornerError as exc:
                result = {'ok': False, 'findings': [{'key': 'preflight-error', 'level': 'fail',
                                                     'message': str(exc)}], 'sha': None}
            secs = round(time.monotonic() - t0, 2)
            problems = [f for f in result['findings'] if f['level'] == 'fail']
            warnings = [f for f in result['findings'] if f['level'] == 'warn']
            report['sha'] = result.get('sha')
            record.update(secs=secs, findings=problems + warnings,
                          status='fail' if problems else 'pass')
            if problems:
                print(f'FAIL {label}: ' + ', '.join(f['key'] for f in problems), flush=True)
                report['failed'] = {k: step[k] for k in ('index', 'group', 'name')}
                break
            report['passed'] += 1
            print(f'PASS {label} {secs:.1f}s', flush=True)
            write_json(report_path, report)
            continue
        probe = verifycache.native_probe(step, cfg, n)
        native = probe if args.changed else None
        step_environment = env
        if native:
            record['argv'] = native
            step_environment = dict(env, XDG_CACHE_HOME=str(cache.folder / step['name']))
        elif probe:
            cache.invalidate_native(step)
        key = cache.inputs(step)
        if args.changed and cache.hit(step, key):
            record.update(status='pass', reused=True, fingerprint=key, secs=0)
            report['passed'] += 1
            report['reused'] += 1
            print(f'REUSE {label}', flush=True)
            write_json(report_path, report)
            continue
        if step['group'] + '/' + step['name'] in cache.rules:
            cache.invalidate(step)
        log_path = step_dir / f"{step['index']:02d}-{step['name']}.log"
        record['log'] = str(log_path)
        code, secs, timed_out = run_command(record['argv'], root, step_environment, log_path, timeout)
        record['secs'] = round(secs, 2)
        record['exit'] = code
        text = log_path.read_text(errors='replace')
        reason = None
        if timed_out:
            reason = f'timed out after {timeout} s'
        elif code != 0:
            reason = f'exit {code}'
        elif step['prefix'] and step['prefix'] not in text.encode()[:HEAD_BYTES].decode(errors='replace'):
            reason = f"exit 0 without the PASS line {step['prefix'].strip()!r} in its first 4 KB"
        if reason is None:
            if native and f'PASS {Layout(root).relative} cached shots=' in text:
                record['reused'] = True
                report['reused'] += 1
            if key:
                record['fingerprint'] = key
                cache.save(step, key)
            record['status'] = 'pass'
            report['passed'] += 1
            print(f'PASS {label} {secs:.1f}s', flush=True)
            write_json(report_path, report)
            continue
        if native:
            cache.invalidate_native(step)
        excerpt, where = diagnose(text, root, limit)
        keys, fixes, notes = hints(text + '\n' + reason, vals, step['group'])
        record.update(status='fail', reason=reason, excerpt=excerpt, at=where,
                      keys=keys, fixes=fixes, notes=notes)
        print(f'FAIL {label}: {reason} ({secs:.1f}s) log={log_path}', flush=True)
        for line in excerpt:
            print(line, flush=True)
        report['failed'] = {k: step[k] for k in ('index', 'group', 'name')}
        break

    if certify and not report['failed']:
        try:
            if not initial or initial != production.sources(root):
                raise ValueError('inputs changed during verification, rerun prep')
            movie = production.file_hash(root, Layout(root).relative+'/candidate.mp4') if full else None
            if full and report.get('sha') != movie:
                raise ValueError('candidate changed during verification')
            index = dict(episode=n, sha256=movie, sources=initial, verified=iso_utc(),
                         passed=[s['name'] for s in report['steps'] if s['status']=='pass'],
                         evidence=production.evidence(root, movie))
            write_json(production.receipt(root, full), index)
            production.proof(root, full)
            if full:
                write_json(production.receipt(root, False), dict(index, sha256=None,
                           evidence=production.evidence(root, None)))
        except (CornerError, OSError, ValueError, KeyError, TypeError) as exc:
            production.receipt(root, full).unlink(missing_ok=True)
            report['total'] += 1
            report['failed'] = dict(index=report['total'], group=groups[-1], name='evidence')
            report['steps'].append(dict(report['failed'], status='fail', reason=str(exc)))
            print(f'FAIL evidence {exc}', flush=True)
    if certify and report['failed']:
        # An older successful cut cannot outrank a newer failed verification.
        production.receipt(root, True).unlink(missing_ok=True)
    report['state'] = 'done'
    report['result'] = 'fail' if report['failed'] else 'ok'
    report['ended'] = iso_utc()
    report['secs'] = round(time.time() - started, 2)
    write_json(report_path, report)
    print(f"VERIFY {report['result']} passed={report['passed']} skipped={report['skipped']} "
          f"total={len(steps)} secs={report['secs']:.1f}", flush=True)
    return 0 if report['result'] == 'ok' else 1


if __name__ == '__main__':
    raise SystemExit(main())
