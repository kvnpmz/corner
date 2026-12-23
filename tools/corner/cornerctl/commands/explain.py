"""explain command: name a failure's cause and its exact repair commands."""

import sys

from .. import preflight, repairs
from ..contract import Result
from ..errors import CornerError

NAME = 'explain'
HELP = 'error text or key: cause and exact fixes'
EXAMPLES = [
    ('corner explain "the live engine changed after the candidate was reviewed" --episode 14',
     'match the text; check Part 14 live'),
    ('corner explain engine-cache --episode 14', 'a catalogue key, checked live'),
    ('corner explain "RESULT refused cmd=corner-release ep=14 step=promote"', 'episode read from the text'),
    ('corner release 14 --preflight | corner explain -', 'read the error text from stdin'),
    ('corner explain', 'list every known failure key'),
]
STDIN_LIMIT = 256 * 1024


def add_arguments(parser):
    parser.add_argument('error', nargs='*',
                        help='error text, a RESULT line or a catalogue key; - reads stdin')
    parser.add_argument('--episode', type=int, default=None,
                        help='episode to diagnose live (default: read from the text)')
    return parser


def _catalogue(ctx):
    keys = [entry.key for entry in repairs.CATALOGUE]
    summary = [f'{len(keys)} known failures; corner explain KEY --episode N for causes and fixes']
    line = ''
    for key in keys:
        if len(line) + len(key) + 2 > 140:
            summary.append(line)
            line = ''
        line = f'{line}, {key}' if line else key
    if line:
        summary.append(line)
    data = {'catalogue': [{'key': e.key, 'title': repairs.fill(e.title, repairs.values())} for e in repairs.CATALOGUE]}
    return Result(cmd=NAME, summary=summary, data=data, extra_fields=[('known', len(keys))])


def _live(ctx, n, sha, entry):
    """(findings or None, reason, sha) from the entry's probe for episode n."""
    if n is None:
        return None, None, sha
    try:
        checker = preflight.Preflight(ctx.cfg, ctx.project_root, n, sha)
    except CornerError as exc:
        return None, f'live check unavailable: {exc}', sha
    if not entry.probe:
        checker._quiet_candidate()
        return None, None, checker.sha()
    try:
        checker.run([entry.probe] if entry.probe == 'candidate' else ['candidate', entry.probe])
    except CornerError as exc:
        return None, f'live check unavailable: {exc}', sha
    report = checker.report()
    if report['stage'] == 'released':
        return [], f'part {n} is released; nothing is pending', report['sha']
    keys = {entry.key, *[e.key for e in repairs.CATALOGUE if e.probe == entry.probe]}
    found = [f for f in report['findings'] if f['key'] in keys or f['key'] == 'episode-missing']
    if not found:
        return [], f'part {n}: the {entry.probe} checks pass now', report['sha']
    return found, None, report['sha']


def run(args, ctx):
    words = list(args.error or [])
    if words == ['-']:
        text = sys.stdin.read(STDIN_LIMIT)
    else:
        text = ' '.join(words)
    if not text.strip():
        return _catalogue(ctx)
    entries = repairs.lookup(text)
    n = args.episode if args.episode is not None else repairs.infer_episode(text)
    sha = repairs.infer_sha(text)
    python = ctx.cfg['project']['venv_python']
    if not entries:
        vals = repairs.values(n, sha, ctx.project_root, python)
        summary = ['no known cause matches this text',
                   repairs.fill('fix: corner verify {n}', vals),
                   repairs.fill('fix: corner status {n} --brief', vals)]
        return Result(cmd=NAME, episode=n, summary=summary, extra_fields=[('match', 'none')],
                      data={'match': None, 'fixes': [s[5:] for s in summary[1:]]})
    entry = entries[0]
    found, reason, sha = _live(ctx, n, sha, entry)
    vals = repairs.values(n, sha, ctx.project_root, python)
    budget = int(ctx.cfg['limits']['output_lines']) - 1
    summary = [f'{entry.key}: {repairs.fill(entry.title, vals)}', f'cause: {repairs.fill(entry.cause, vals)}']
    fixes = []
    if found:
        fails = sum(1 for f in found if f.get('level') == 'fail')
        bits = ([f'{fails} problem(s)'] if fails else []) + (
            [f'{len(found) - fails} warning(s)'] if len(found) > fails else [])
        summary.append(f'live part {n}: ' + ', '.join(bits))
        summary += preflight.render(found, budget - len(summary) - 1)
        for item in found:
            for fix in item.get('fixes', []):
                if fix not in fixes:
                    fixes.append(fix)
    else:
        if reason:
            summary.append('live: ' + reason)
        fixes = [repairs.fill(t, vals) for t in entry.fixes]
        summary += ['fix: ' + fix for fix in fixes]
        if entry.notes:
            summary.append('note: ' + repairs.fill(entry.notes, vals))
    if len(entries) > 1:
        summary.append('also matches: ' + ', '.join(e.key for e in entries[1:5]))
    if n is None:
        summary.append('note: pass --episode N for exact commands and a live check')
    data = {'match': entry.key, 'title': repairs.fill(entry.title, vals), 'cause': repairs.fill(entry.cause, vals), 'fixes': fixes,
            'live': found, 'also': [e.key for e in entries[1:]], 'episode': n}
    extra = [('match', entry.key)]
    if found is not None:
        extra.append(('live', len(found)))
    return Result(cmd=NAME, episode=n, summary=summary[:budget], extra_fields=extra,
                  next=fixes[:2], data=data)
