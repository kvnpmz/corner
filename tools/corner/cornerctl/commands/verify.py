"""verify command: standard, episode and release-preflight checks in one detached job."""

import json
import sys
from pathlib import Path

from .. import preflight, verifycache, verifyplan
from ..contract import Result
from ..errors import EnvError, RefusedError, UsageError
from ..runner import _job_result, run_job_command

NAME = 'verify'
HELP = 'all checks in one job; first failure and fixes'
EXAMPLES = [
    ('corner verify 15 --changed --dry-run', 'plan development checks and reuse'),
    ('corner verify 15 --full', 'fresh checks, the default'),
    ('corner verify 14', 'all three groups in one job; prints only the failure and its fixes'),
    ('corner verify 14 --only standard,episode', 'mid-iteration, before a candidate exists'),
    ('corner verify 14 --only release', 'release preflight and engine check on the candidate'),
    ('corner verify 14 --dry-run', 'show the plan; run nothing'),
    ('corner verify 14 --detach', 'start and return; rerun the same command to attach'),
    ('corner verify 14 --wait 120', 'wait at most 120 s (max 280), then report state=running'),
]


def add_arguments(parser):
    parser.add_argument('episode', type=int, help='episode number')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--changed', action='store_true', help='development only, reuse matching checks')
    mode.add_argument('--full', action='store_true', help='all groups fresh (default)')
    parser.add_argument('--only', metavar='GROUPS', default=None,
                        help='comma list of standard, episode, release (default: all)')
    parser.add_argument('--wait', type=int, default=None,
                        help='seconds to wait before returning running (default 240)')
    parser.add_argument('--detach', action='store_true', help='start and return at once')
    parser.add_argument('--dry-run', action='store_true', help='print the plan only')
    return parser


def _guard(ctx, n):
    if (ctx.project_root / 'out' / f'part{n}.mp4').exists():
        raise RefusedError(
            f'part {n} is released (out/part{n}.mp4 exists); verify is for review candidates',
            next_hint=f'corner release {n} --preflight')
    if not (ctx.project_root / f'part{n}').is_dir():
        raise EnvError(f'part{n}/ not found in {ctx.project_root}',
                       next_hint=f'corner fork {n} --from {n - 1}' if n > 1 else f'corner prompt plan {n}')


def _dry_run(ctx, n, groups, changed):
    plan = verifyplan.build(ctx.cfg, ctx.project_root, n, groups)
    steps = plan['steps']
    runnable = [s for s in steps if not s['skip']]
    summary = [f"verify {n} plan: {len(runnable)} checks to run, {len(steps) - len(runnable)} skipped"]
    summary += verifyplan.compact(plan)
    if changed:
        from ..verifyrun import step_env
        cache = verifycache.Reuse(ctx.cfg, ctx.project_root, n, step_env(ctx.cfg))
        for step in steps:
            name = step['group'] + '/' + step['name']
            native = verifycache.native_probe(step, ctx.cfg, n)
            if step['skip'] or step['blocked']:
                step['action'] = 'skip' if step['skip'] else 'blocked'
            elif native:
                step.update(argv=native, action='validate native cache')
            elif cache.hit(step, cache.inputs(step, preview=True)):
                step['action'] = 'reuse'
            elif isinstance(cache.rules.get(name), dict) and cache.rules[name].get('gpu'):
                step['action'] = 'validate GPU and inputs'
            else:
                step['action'] = 'run'
        summary[0] = f'verify {n} development plan (no gate)'
        for action in ('run', 'reuse', 'validate native cache', 'validate GPU and inputs'):
            names = [s['name'] for s in steps if s['action'] == action]
            if names:
                summary.append(action + ': ' + ', '.join(names)[:180])
        if cache.warning:
            summary.append(cache.warning)
    for note in plan['notes'][:2]:
        summary.append(f'note: {note}')
    data = {'plan': [{k: s[k] for k in ('index', 'group', 'name', 'kind', 'argv', 'skip', 'action') if k in s}
                     | ({'blocked': s['blocked']} if s['blocked'] else {}) for s in steps],
            'notes': plan['notes'], 'groups': groups}
    return Result(cmd=NAME, episode=n, summary=summary, data=data,
                  extra_fields=[('plan', len(runnable))],
                  next=[f"corner verify {n}" + (' --changed' if changed else '') + (f" --only {','.join(groups)}"
                                                if len(groups) < 3 else '')])


def report_path(log_path):
    return Path(str(log_path)).with_suffix('.json') if log_path else None


def read_report(log_path):
    path = report_path(log_path)
    try:
        return json.loads(path.read_text()) if path and path.is_file() else None
    except (OSError, ValueError):
        return None


def _rel(ctx, path):
    try:
        return str(Path(path).resolve().relative_to(ctx.project_root))
    except (ValueError, OSError, TypeError):
        return str(path)


def render_job(ctx, n, kind, job, log_path, attached):
    report = read_report(log_path)
    if not report or report.get('state') != 'done':
        return _job_result(ctx, n, kind, job, log_path, attached=attached)
    budget = int(ctx.cfg['limits']['output_lines']) - 1
    steps = report.get('steps', [])
    total = report.get('total', len(steps))
    passed = report.get('passed', 0)
    skipped = [s for s in steps if s.get('status') == 'skip']
    secs = report.get('secs', 0.0)
    tail = ' (attached)' if attached else ''
    fields = [('passed', passed), ('total', total)]
    if report.get('result') == 'ok':
        counts = []
        for group in report.get('groups', []):
            members = [s for s in steps if s['group'] == group]
            ran = [s for s in members if s.get('status') == 'pass']
            counts.append(f"{group} {len(ran)}/{len(members)}")
        summary = [f"verify {n} ok: {passed} passed, {len(skipped)} skipped in {secs:.1f}s"
                   f" ({', '.join(counts)}){tail}"]
        if report.get('changed'):
            reused = [s['name'] for s in steps if s.get('reused')]
            fields += [('development', 1), ('reused', len(reused))]
            summary.append(f"Development only • {len(reused)} reused: " + (', '.join(reused)[:180] or 'none'))
        if skipped:
            text = ', '.join(f"{s['name']} ({s.get('reason') or s.get('skip')})" for s in skipped[:4])
            summary.append('skipped: ' + text + (' …' if len(skipped) > 4 else ''))
        warnings = [f for s in steps for f in s.get('findings', []) if f.get('level') == 'warn']
        summary += preflight.render(warnings, max(0, budget - len(summary) - 1))
        sha = report.get('sha')
        candidate = ctx.project_root / 'out' / f'part{n}' / 'candidate.mp4'
        if report.get('changed'):
            nxt = f'corner verify {n}' + ('' if candidate.is_file() else ' --only standard,episode')
        elif 'release' in report.get('groups', []) and sha and candidate.is_file():
            nxt = f'corner gate {n} --sha {sha}'
        elif not candidate.is_file():
            nxt = f'corner build {n} candidate'
        else:
            nxt = f'corner verify {n}'
        summary.append('NEXT ' + nxt)
        return Result(cmd=NAME, episode=n, summary=summary[:budget], log=log_path,
                      extra_fields=fields + [('skipped', len(skipped))], next=[nxt],
                      data={'verify': report})
    failed = next((s for s in steps if s.get('status') == 'fail'), None) or {}
    where = f"{failed.get('group')}/{failed.get('name')}"
    head = (f"verify {n} FAIL at {where} (step {failed.get('index')}/{total}"
            + (f", {failed['reason']}" if failed.get('reason') else '')
            + f") after {passed} passed in {secs:.1f}s{tail}")
    summary = [head]
    if report.get('changed'):
        fields += [('development', 1), ('reused', report.get('reused', 0))]
    errors = [f"{where}: {failed.get('reason') or 'failed'}"]
    if failed.get('findings'):
        problems = [f for f in failed['findings'] if f.get('level') == 'fail']
        summary += preflight.render(problems, budget - 3)
        keys = [f['key'] for f in problems]
        errors = [f"{where}: {f['key']}: {f['message']}" for f in problems]
        more = f"corner explain {keys[0]} --episode {n}" if keys else f'corner verify {n}'
    else:
        if failed.get('argv'):
            summary.append('cmd ' + ' '.join(failed['argv'])[:180])
        if failed.get('at'):
            summary.append('at ' + failed['at'])
        fixes = failed.get('fixes') or []
        room = budget - len(summary) - len(fixes[:2]) - 2
        for line in (failed.get('excerpt') or [])[:max(0, room)]:
            summary.append('| ' + line)
        for fix in fixes[:2]:
            summary.append('fix: ' + fix)
        if failed.get('log'):
            summary.append('log ' + _rel(ctx, failed['log']))
        more = f'corner verify {n}'
    if report.get('changed') and more == f'corner verify {n}':
        more += ' --changed --only ' + ','.join(report['groups'])
    summary.append('NEXT ' + more)
    return Result(cmd=NAME, episode=n, summary=summary[:budget], code=1, token='fail',
                  log=log_path, errors=errors, next=[more],
                  extra_fields=fields + [('failed', where)], data={'verify': report})


def _progress(result):
    report = read_report(result.log)
    if not report:
        return
    running = next((s for s in report.get('steps', []) if s.get('status') == 'running'), None)
    done = sum(1 for s in report.get('steps', []) if s.get('status') in ('pass', 'skip'))
    if running:
        result.summary.insert(1, f"progress {done}/{report.get('total')}: "
                                 f"{running['group']}/{running['name']} running")


def run(args, ctx):
    n = args.episode
    if args.full and args.only:
        raise UsageError('--full includes all groups, omit --only')
    groups = verifyplan.parse_groups('standard,episode' if args.changed and args.only is None else args.only)
    if args.changed and 'release' in groups:
        raise UsageError('--changed is development only, release requires fresh checks')
    _guard(ctx, n)
    if args.changed and any(p.exists() or p.is_symlink() for p in (
            ctx.path(f'part{n}', 'frozen'), ctx.path('input-manifest.json'),
            ctx.path('out', f'part{n}', 'source_hashes.json'),
            ctx.path('out', f'part{n}', 'release', 'state.json'))):
        raise RefusedError('development reuse is disabled for frozen or release inputs')
    if args.dry_run:
        return _dry_run(ctx, n, groups, args.changed)
    command = [sys.executable, '-B', '-m', 'cornerctl.verifyrun', '--project',
               str(ctx.project_root), '--episode', str(n), '--groups', ','.join(groups)]
    mode = '+'.join(groups)
    if args.changed:
        command.append('--changed')
        mode = 'changed:' + mode
    result = run_job_command(ctx, n, NAME, mode, command, args.wait,
                             detach=args.detach, render=render_job)
    if any(key == 'state' and value == 'running' for key, value in result.extra_fields):
        if args.changed or args.only:
            retry = f"corner verify {n}" + (' --changed' if args.changed else '') + f" --only {','.join(groups)}"
            result.next = [retry, f'corner status {n} --brief']
            result.summary[-1] = 'NEXT ' + retry
        _progress(result)
    return result
