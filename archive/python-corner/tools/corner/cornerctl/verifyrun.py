"""Detached body of corner verify: run the plan in order and stop at the first failure.

cornerctl.job starts this module with the episode lock held and its stdout in the job
log (CORNER_JOB_LOG).  Each step writes its own log under <job log stem>/, and the JSON
report next to the job log is rewritten after every step, so a caller can attach,
show progress and, at the end, print only the failure and its repair hints.
"""

from .config import Layout
from . import scene_reuse

import argparse
import json
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

from . import attempts, packet, production, preflight, recovery, releaselib, repairs, resources, verifycache, verifyplan
from .config import load_config
from .errors import CornerError
from .util import iso_utc, utc_stamp

ERROR_RE = re.compile(r'^(?:FAIL\b|ERROR\b|fatal:|timed out after|cannot start:|near_freeze_ranges |'
                      r'suspect_exposure |unexpected_duplicates |large_changes )')
FRAME_RE = re.compile(r'File "([^"]+)", line (\d+)')
RAISED_RE = re.compile(r'^(\w+(?:Error|Exception|Exit)\b.*)$', re.M)
NAMED_RE = re.compile(r'\bframes? (\d+)(?:\s?(?:-|to)\s?(\d+))?(?:.*?\bworst at (\d+))?')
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
        return releaselib.load(cfg).checks.base_env(limits=cfg['limits'])
    except CornerError:
        keep = ('PATH', 'LANG', 'LANGUAGE', 'LC_ALL', 'TZ', 'TERM', 'XDG_RUNTIME_DIR')
        env = {k: v for k, v in os.environ.items() if k in keep}
        env['PATH'] = (str(Path(cfg['project']['venv_python']).parent) + ':'
                       + env.get('PATH', '/usr/local/bin:/usr/bin:/bin'))
        env.update(PYTHONDONTWRITEBYTECODE='1', PYTHONUNBUFFERED='1', OPENBLAS_NUM_THREADS='1')
        env.update(resources.environment(cfg["limits"]))
        return env


def run_command(argv, cwd, env, log_path, timeout):
    started = time.monotonic()
    env = dict(env, CORNER_STEP_DEADLINE=str(started + timeout))
    if os.environ.get('CORNER_RUN_ID'):
        env['CORNER_RUN_ID'] = os.environ['CORNER_RUN_ID']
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


def complaints(text):
    """The lines of a failed step that say what is wrong."""
    return [s for s in text.splitlines() if ERROR_RE.match(s)] + RAISED_RE.findall(text)[-1:]


def look(text, n, movie):
    """The command that shows the frames a failure names, or None when it names none or says how itself."""
    lines = complaints(text)
    if any(f'corner {name} {n} ' in line for line in lines for name in ('review', 'direct')):
        return None
    named = [int(f) for line in lines for found in NAMED_RE.finditer(line) for f in found.groups() if f]
    frames = ','.join(map(str, sorted(list(dict.fromkeys(named))[:12])))
    if not frames:
        return None
    return f'corner review {n} --frames {frames} --sheet' if movie else f'corner direct {n} rehearse {frames}'


def diagnose(text, root, limit):
    """(excerpt lines, 'file:line message' or None) for a failed step's output."""
    lines = [s for s in text.splitlines() if s.strip() and not s.startswith('$ ')]
    raised = RAISED_RE.findall(text)
    chosen = complaints(text)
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


def hints(text, now, root):
    """(keys, commands, notes) for the known failures in this text, as they apply to the film right now."""
    entries = repairs.match(text[:65536] + '\n' + text[-65536:])
    keys, fixes, notes = [], [], []
    for entry in ([e for e in entries if e.key != 'traceback'] or entries)[:2]:
        commands, note, stop = recovery.advise(entry, now, root)
        keys.append(entry.key)
        fixes += [command for command in commands if command not in fixes]
        notes += ['stop, ' + stop] if stop else [note] if note else []
    return keys, fixes[:3], notes[:1]


def concerns(report, prior):
    """Warnings behind the passes. A reused check keeps the ones it gave when it ran."""
    reused = {s['name'] for s in report['steps'] if s.get('reused')}
    return [w for w in (prior or {}).get('warnings', []) if w['check'] in reused] + [
        dict(check=s['name'], message=f['message']) for s in report['steps'] if s['name'] not in reused
        for f in s.get('findings') or [] if f['level'] == 'warn']


def main(argv=None):
    parser = argparse.ArgumentParser(prog='corner-verify-run')
    parser.add_argument('--project', required=True)
    parser.add_argument('--episode', type=int, required=True)
    parser.add_argument('--groups', default='all')
    parser.add_argument('--candidate-build', action='store_true')
    parser.add_argument('--changed', action='store_true')
    parser.add_argument('--full', action='store_true')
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
        report_path = Layout(root).checks / 'cli' / f'verify-{utc_stamp()}-{time.time_ns()}.json'
    step_dir = report_path.with_suffix('')
    step_dir.mkdir(parents=True, exist_ok=True)
    limit = int(cfg['verify'].get('excerpt_lines', 8))
    timeout = int(cfg['verify'].get('step_timeout_seconds', 1800))
    started = time.time()
    began = time.monotonic()
    if args.candidate_build and (groups != list(verifyplan.GROUPS) or args.changed):
        parser.error('candidate builds require all groups and fresh checks')
    plan = verifyplan.build(cfg, root, n, groups, candidate_build=args.candidate_build)
    steps = plan['steps']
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
    write_json(report_path, report)
    env = step_env(cfg) | ({'CORNER_FRESH': '1'} if args.full else {})
    cache = verifycache.Reuse(cfg, root, n, env)
    if cache.warning:
        report['notes'].append(cache.warning)

    initial = signature = movie_before = prior = None
    validated = False
    reuse = set()
    scene, partial = {}, {}
    if certify:
        try:
            production.wiring(Layout(root))
            initial = production.sources(root)
            signature = production.verification_inputs(root, cfg, steps, scene=None if full else scene)
            if full:
                movie_before = production.file_hash(root, Layout(root).relative+'/candidate.mp4')
        except (CornerError, OSError, ValueError, TypeError, KeyError) as exc:
            steps[0]['blocked'] = dict(level='fail', key='direction-stale', message=str(exc))
        if not args.full and not any(s['blocked'] for s in steps):
            for scope in ([True, False] if full else [False]):
                try:
                    prior = production.proof(root, scope)
                except CornerError:
                    continue
                allowed = steps if scope else verifyplan.build(cfg, root, n, ['standard', 'episode'])['steps']
                reuse = {s['name'] for s in allowed if not s['skip']} & set(prior['passed'])
                reuse -= {'preflight', 'candidate-sidecar', 'direction-ready'}
                validated = scope == full
                if scope and args.candidate_build:
                    reuse.add('candidate-sidecar')
                break
        if not reuse:
            if not full and not args.full and not os.getenv('CORNER_FRESH'):
                partial = scene_reuse.matches(root, scene)
            production.receipt(root, False).unlink(missing_ok=True)
        if full and not validated:
            production.receipt(root, True).unlink(missing_ok=True)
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
        if step['name'] in reuse and not step['blocked']:
            record.update(status='pass', reused=True, secs=0, verified=prior['verified'])
            report['passed'] += 1
            report['reused'] += 1
            print(f'REUSE {label}', flush=True)
            write_json(report_path, report)
            continue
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
                result = preflight.run(cfg, root, n, skip=('lock','sources','production','review'))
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
        if certify and step['name'] in ('video-normal', 'video-deep'):
            step_environment = dict(env, CORNER_VERIFY_INPUTS='1')
        if step['name'] in partial:
            step_environment = step_environment | partial[step['name']]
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
        if step['name'] in partial:
            record['retained'] = [s[6:] for s in text.splitlines() if s.startswith('REUSE ')]
            if 'retimed=retained' in text:
                record['retained'].append(step['name'] + ' retiming trials')
            for item in record['retained']:
                print(f'REUSE {item}', flush=True)
        reason = None
        if timed_out:
            reason = f'timed out after {timeout} s'
        elif code != 0:
            reason = f'exit {code}'
        elif step['prefix'] and step['prefix'] not in text.encode()[:HEAD_BYTES].decode(errors='replace'):
            reason = f"exit 0 without the PASS line {step['prefix'].strip()!r} in its first 4 KB"
        if reason is None:
            warnings = [s for s in text.splitlines() if s.startswith("WARN ")]
            if step['name'] == 'direction-ready':
                warnings += ['WARN ' + line for line in verifyplan.strays(Layout(root).next)]
            elif step['name'].startswith('test_') and not text.partition('\n')[2].strip():
                warnings.append(f"WARN {step['name']}.py passed without a word, so nothing shows that it tested anything. "
                                'End it with a PASS line, or start its tests with unittest.main().')
            if warnings:
                record['findings'] = [dict(key=step['name'], level='warn', message=s[5:]) for s in warnings]
                for warning in warnings:
                    print(warning, flush=True)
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
        keys, fixes, notes = hints(text + '\n' + reason, recovery.situation(cfg, root, n), root)
        view = look(text, n, any('candidate.mp4' in token for token in step['argv']))
        record.update(status='fail', reason=reason, excerpt=excerpt, at=where, look=view,
                      keys=keys, fixes=fixes, notes=notes)
        print(f'FAIL {label}: {reason} ({secs:.1f}s) log={log_path}', flush=True)
        for line in excerpt:
            print(line, flush=True)
        if view:
            print('LOOK ' + view, flush=True)
        report['failed'] = {k: step[k] for k in ('index', 'group', 'name')}
        break

    if certify and not report['failed']:
        try:
            if not initial or initial != production.sources(root):
                raise ValueError(f'inputs changed during verification, run corner build {n} prep')
            movie = production.file_hash(root, Layout(root).relative+'/candidate.mp4') if full else None
            if full and (report.get('sha') != movie or movie_before != movie):
                raise ValueError('candidate changed during verification')
            evidence = production.evidence(root, movie)
            if reuse and not prior['evidence'].items() <= evidence.items():
                raise ValueError('verified evidence changed while reusing checks')
            index = dict(episode=n, sha256=movie, sources=initial, verified=iso_utc(),
                         verification_inputs=signature,
                         passed=[s['name'] for s in report['steps'] if s['status']=='pass'],
                         evidence=evidence, warnings=concerns(report, prior))
            if not validated:
                write_json(production.receipt(root, full), scene_reuse.seal(index, scene))
            current = production.proof(root, full)
            if full and not validated:
                pre = verifyplan.build(cfg, root, n, ['standard','episode'])['steps']
                passed = [s['name'] for s in pre if not s['skip'] and s['name'] in index['passed']]
                pre_index = dict(index, sha256=None, passed=passed,
                           warnings=[w for w in index['warnings'] if w['check'] in passed],
                           verification_inputs=production.verification_inputs(root, cfg, pre, scene=scene),
                           evidence=production.evidence(root, None))
                write_json(production.receipt(root, False), scene_reuse.seal(pre_index, scene))
        except (CornerError, OSError, ValueError, KeyError, TypeError) as exc:
            production.receipt(root, full).unlink(missing_ok=True)
            report['total'] += 1
            report['failed'] = dict(index=report['total'], group=groups[-1], name='evidence')
            report['steps'].append(dict(report['failed'], status='fail', reason=str(exc)))
            print(f'FAIL evidence {exc}', flush=True)
    report.update(result='fail' if report['failed'] else 'ok', ended=iso_utc())
    try:
        attempts.record(Layout(root), report)
    except (CornerError, OSError, ValueError, KeyError, TypeError) as exc:
        print(f'WARN checks/{attempts.NAME} did not get this round: {exc}', flush=True)
    if certify and full and not report['failed']:
        try:
            packet.write(root, n, cfg, current)
            print(f"PASS review packet {Layout(root).relative}/checks/{packet.PAGE}", flush=True)
        except (CornerError, OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            print(f'WARN review packet not written, corner evidence {n} --packet retries: {exc}', flush=True)
    if report['failed']:
        production.receipt(root, True).unlink(missing_ok=True)
        failed = next((s for s in steps if s['name'] == report['failed']['name']), {})
        if report['failed']['group'] != 'release' and not failed.get('movie_review'):
            production.receipt(root, False).unlink(missing_ok=True)
    report['state'] = 'done'
    report['secs'] = round(time.monotonic() - began, 2)
    write_json(report_path, report)
    print(f"VERIFY {report['result']} passed={report['passed']} skipped={report['skipped']} "
          f"total={len(steps)} reused={report['reused']} secs={report['secs']:.1f}", flush=True)
    return 0 if report['result'] == 'ok' else 1


if __name__ == '__main__':
    raise SystemExit(main())
