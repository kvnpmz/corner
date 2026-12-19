"""release command: corner-release pass-through, plus a read-only --preflight."""

import argparse
import os
import subprocess
from pathlib import Path

from .. import preflight
from ..contract import Result, emit
from ..errors import EnvError, UsageError

NAME = 'release'
HELP = 'corner-release pass-through; --preflight'
EXAMPLES = [
    ('corner release 14 --preflight', 'read-only: predict every corner-release refusal now'),
    ('corner release 14 --preflight --sha <sha>', 'also check the SHA you are about to approve'),
    ('corner release 14 --sha <sha>', 'run Tier 2 (approve ... deliver), resumable'),
    ('corner release 14 --status', 'running pid, every step, next step'),
]


def add_arguments(parser):
    parser.add_argument('episode', type=int)
    parser.add_argument('--sha')
    parser.add_argument('--preflight', action='store_true',
                        help='read-only: predict corner-release refusals and print fixes')
    return parser


def run(args, ctx):
    raw = [str(args.episode)]
    if args.preflight:
        raw.append('--preflight')
    if args.sha:
        raw += ['--sha', args.sha]
    return run_raw(raw, ctx, ctx.json_mode, ctx.quiet, None)


def _guess_episode(raw):
    for token in raw:
        if token.isdigit():
            return int(token)
    return None


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise UsageError(message)


def _preflight_args(raw):
    parser = _Parser(prog='corner release', add_help=False)
    parser.add_argument('episode', type=int)
    parser.add_argument('--preflight', action='store_true')
    parser.add_argument('--sha')
    args, rest = parser.parse_known_args(raw)
    if rest:
        raise UsageError('--preflight takes only N and an optional --sha, not ' + ' '.join(rest))
    return args


def preflight_result(ctx, n, sha=None):
    report = preflight.run(ctx.cfg, ctx.project_root, n, sha)
    budget = int(ctx.cfg['limits']['output_lines']) - 1
    facts = report['facts']
    if report['stage'] == 'released':
        nxt = f'corner status {n} --brief'
        return Result(cmd=NAME, episode=n, summary=[
            f'preflight part {n}: already released',
            'NEXT ' + nxt], next=[nxt], data={'preflight': report},
            extra_fields=[('preflight', 'released')])
    failures = [f for f in report['findings'] if f['level'] == 'fail']
    warnings = [f for f in report['findings'] if f['level'] == 'warn']
    bits = []
    if facts.get('candidate_sha256'):
        bits.append(f"candidate {facts['candidate_sha256'][:12]}")
    if report.get('next_step') and report['stage'] == 'releasing':
        bits.append(f"next step {report['next_step']}")
    verdict = 'ok' if not failures else 'FAIL'
    head = (f"preflight part {n} {verdict}: {len(failures)} problems, {len(warnings)} warnings, "
            f"{len(report['checked'])} probes" + (f" ({', '.join(bits)})" if bits else ''))
    summary = [head] + preflight.render(failures + warnings, budget - 2)
    sha_now = report.get('sha')
    if failures:
        first = failures[0]
        nxt = (first.get('fixes') or [f"corner explain {first['key']} --episode {n}"])[0]
        summary.append(f"NEXT fix, then corner release {n} --preflight")
    elif report['stage'] == 'releasing':
        nxt = f'corner release {n} --sha {sha_now}'
        summary.append('NEXT ' + nxt)
    else:
        nxt = f'corner gate {n} --sha {sha_now}' if sha_now else f'corner build {n} candidate'
        summary.append('NEXT ' + nxt)
    fields = [('preflight', 'ok' if not failures else 'fail'), ('failures', len(failures)),
              ('warnings', len(warnings))]
    return Result(cmd=NAME, episode=n, summary=summary[:budget], code=1 if failures else 0,
                  token='fail' if failures else 'ok', next=[nxt], data={'preflight': report},
                  errors=[f"{f['key']}: {f['message']}" for f in failures],
                  extra_fields=fields)


def run_raw(raw_args, ctx, json_mode=False, quiet=False, project_override=None):
    if '--preflight' in raw_args:
        args = _preflight_args(raw_args)
        return emit(ctx, preflight_result(ctx, args.episode, args.sha))
    n = _guess_episode(raw_args)
    if n and n >= 18 and '--status' not in raw_args and '--dry-run' not in raw_args and (
            '--sha' in raw_args or any(t.startswith('--sha=') for t in raw_args)):
        from ..production import Layout, proof
        layout = Layout(ctx.project_root)
        if not layout.film(n).exists() and not (layout.release/'approval.json').exists():
            proof(ctx.project_root)
    tool = Path(ctx.cfg['project']['release_tool'])
    if not tool.is_file():
        raise EnvError(f'corner-release tool not found: {tool}')
    child = [str(tool), *raw_args]
    if json_mode and '--json' not in child:
        child.append('--json')
    if quiet and '--quiet' not in child:
        child.append('--quiet')
    if project_override and '--project' not in child:
        child.extend(['--project', str(project_override)])
    env = dict(os.environ)
    proc = subprocess.run(child, cwd=str(ctx.project_root), env=env)
    return proc.returncode
