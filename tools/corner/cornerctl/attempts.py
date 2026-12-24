"""What each round of checks found, kept after the next round writes over its reports.

checks/attempts.jsonl gets one line for every verify run that really ran a check. It is history for
the filmmaker and the owner. No check reads it, and it proves nothing about the finished movie.
"""
import json
import re

from . import contracts
from .errors import CornerError
from .repository import git
from .util import owned, sha256_file

NAME = 'attempts.jsonl'
GATES = 'review-production-gates'
ROUTINE = ('direction-ready', 'preflight')
DETAIL = re.compile(r', \d+ edge crossings, deepest at \([^)]*\)')


def _json(path):
    try:
        return json.loads(path.read_bytes())
    except (OSError, ValueError):
        return None


def sweep(layout):
    """The clipping report in checks/, when it describes the current cut."""
    report, cut = _json(layout.checks/'clearance.json'), layout.next/'direction.json'
    same = isinstance(report, dict) and cut.is_file() and report.get('direction') == sha256_file(cut)
    return report if same else None


def _commit(layout):
    """The commit that holds this film's sources, or None while some are uncommitted."""
    part = layout.relative
    try:
        if git(layout.root, '--no-optional-locks', 'status', '--porcelain', '-uno', '--', part).strip():
            return None
        return git(layout.root, 'log', '-1', '--format=%H', '--', part).strip() or None
    except CornerError:
        return None


def _found(report):
    """What the sweep looked at in a few numbers, and each clipping case once."""
    return dict(figures={who: row['frames'] for who, row in report['figures'].items()},
                pairs=[[row['first'], row['second'], row['allow'][1]] for row in report['declared']],
                left_out=report['skipped'], floor=report['floor'],
                cases=[{key: row[key] for key in ('kind', 'first', 'second', 'on', 'worst', 'value', 'allow')}
                       | dict(text=DETAIL.sub('', row['text'])) for row in report['cases']])


def read(path):
    """Every recorded round, oldest first. A line cut short by a crash is left out."""
    rows = []
    for line in path.read_text(errors='replace').splitlines() if path.is_file() else []:
        try:
            row = json.loads(line)
            if isinstance(row, dict) and type(row.get('round')) is int:
                rows.append(row)
        except ValueError:
            pass
    return rows


def rounds(layout):
    return read(contracts.local(layout.checks, NAME))


def record(layout, report):
    """Add this run as one line, unless it only repeated results that were already there."""
    fresh = [s for s in report['steps'] if s['status'] in ('pass', 'fail') and not s.get('reused')
             and (s.get('log') or s['name'] in ('preflight', 'evidence'))]
    broken = next((s for s in fresh if s['status'] == 'fail'), None)
    if report['failed'] and not broken or not broken and all(s['name'] in ROUTINE for s in fresh):
        return None
    told = broken and (broken.get('excerpt') or [f['message'] for f in broken.get('findings') or []
                                                 if f['level'] == 'fail'] or [broken.get('reason')])
    cut, film = layout.next/'direction.json', layout.candidate
    swept = sweep(layout) if any(s['name'] == GATES for s in fresh) else None
    row = dict(
        round=max((r['round'] for r in rounds(layout)), default=0) + 1, ended=report['ended'],
        result=report['result'], groups=report['groups'], commit=_commit(layout),
        cut=sha256_file(cut) if cut.is_file() else None,
        movie=sha256_file(film) if 'release' in report['groups'] and film.is_file() else None,
        ran=[s['name'] for s in fresh if s['name'] != 'evidence'], reused=report['reused'],
        failed=broken and dict(check=broken['name'], lines=[str(line).removeprefix('FAIL ')[:300] for line in told[:8]]),
        warnings=[dict(check=s['name'], message=f['message']) for s in fresh
                  for f in s.get('findings') or [] if f['level'] == 'warn'],
        clearance=swept and _found(swept))
    path = contracts.local(layout.checks, NAME)
    torn = path.is_file() and path.stat().st_size and not path.read_bytes().endswith(b'\n')
    with path.open('a') as out:
        out.write(('\n' if torn else '') + json.dumps(row, sort_keys=True) + '\n')
        owned(path, layout.checks)
    return row


def _plain(text):
    """One finding keeps its identity when only its numbers move."""
    return re.sub(r'\d+(?:\.\d+)?', '#', str(text))


def _ending(case, now):
    """How a clipping case ended, judged by what the current sweep still looks at."""
    first, second = case['first'], case['second']
    if case['kind'] in ('crossing', 'empty'):
        pair = next((p for p in now['declared'] if {p['first'], p['second']} == {first, second}), None)
        if pair is None:
            return 'That pair is not checked any more.'
        if case['kind'] == 'crossing' and pair['allow'][1] >= case['value'] > case['allow']:
            return f'Up to {1000 * pair["allow"][1]:g} mm is allowed there now.'
        return 'The pair is still checked and clear now.'
    if first in now['skipped']:
        return f'{first} is left out of that check now, {str(now["skipped"][first]).rstrip(".")}.'
    return 'Clear now.' if first in now['figures'] else f'{first} is not in the film any more.'


def settled(rows, index, now):
    """Findings of earlier rounds that the current evidence no longer has, each with how it ended."""
    found = {}

    def note(key, row, text, ending):
        seen = found.setdefault(key, dict(first=row['round']))
        seen.update(last=row['round'], cut=row['cut'], movie=row['movie'], commit=row['commit'], what=text, how=ending)

    open_cases = {(c['kind'], c['first'], c['second']) for c in now['cases']}
    open_warnings = {(w['check'], _plain(w['message'])) for w in index.get('warnings') or []}
    passed = index['passed']
    for row in rows:
        cases = (row.get('clearance') or {}).get('cases') or []
        for case in cases:
            key = case['kind'], case['first'], case['second']
            if key not in open_cases:
                note(key, row, case['text'], _ending(case, now))
        failed = row.get('failed')
        if failed and not (failed['check'] == GATES and cases):
            check, line = failed['check'], (failed['lines'] or ['no message'])[0]
            note((check, _plain(line)), row, f'{check}: {line}',
                 'That check passes now.' if check in passed else 'That check is not part of the run any more.')
        for warning in row.get('warnings') or []:
            key = warning['check'], _plain(warning['message'])
            if key not in open_warnings:
                note(key, row, f'{warning["check"]}: {warning["message"]}',
                     'Not reported any more.' if warning['check'] in passed else
                     'That check is not part of the run any more.')
    return sorted(found.values(), key=lambda row: (row['last'], row['first']))


def count(rows):
    return f'{rows} round of checks' if rows == 1 else f'{rows} rounds of checks'


def describe(row):
    """One round in one line for a terminal."""
    failed = row['failed']
    text = f'{row["round"]} • {row["ended"]} • '
    if failed:
        cases = (row['clearance'] or {}).get('cases') or []
        what = cases[0]['text'] + (f' and {len(cases) - 1} more' if len(cases) > 1 else '') if cases else (
            failed['lines'] or ['no message'])[0]
        return text + f'failed at {failed["check"]}: {what}'
    said = len(row['warnings'])
    return text + f'{len(row["ran"])} checks ran and passed' + (
        f', {row["reused"]} were reused' if row['reused'] else '') + (
        f', {said} warning' + 's' * (said > 1) if said else '')
