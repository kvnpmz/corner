"""Where a long job is. The job writes down when each stage began, and everybody else only reads that.

A stage begins with a line that the job prints anyway. The times of the last good run of the same job tell
how long the rest should take.
"""

from .config import Layout

import json
import re
import time
from pathlib import Path

STAGES = dict(scene='checking the scene', drawing='drawing the movie',
              movie='checking the finished movie')
MARKS = ((re.compile(r'^Verifying standard,episode$'), 'scene'),
         (re.compile(r'^PASS clearance '), 'drawing'),
         (re.compile(r'^PASS (?:reuse )?(?:workprint|look|candidate) \S+\.mp4\b'), 'movie'))
FRAME = re.compile(r'^(\d+) \d+(?:\.\d+)?$')
TAIL_BYTES = 4096


class Stages:
    """Follow a job's own log and keep the seconds at which each stage began."""

    def __init__(self, log):
        self.log, self.place, self.rest, self.began = Path(log), 0, b'', {}
        self.started = time.monotonic()

    def update(self):
        """Read what is new. True when another stage has begun."""
        try:
            with open(self.log, 'rb') as handle:
                handle.seek(self.place)
                data = handle.read()
        except OSError:
            return False
        self.place += len(data)
        *lines, self.rest = (self.rest + data).split(b'\n')
        count = len(self.began)
        for line in lines:
            text = line.decode('utf-8', 'replace')
            for mark, stage in MARKS:
                later = list(STAGES)[list(STAGES).index(stage):]
                if mark.match(text) and not any(name in self.began for name in later):
                    self.began[stage] = round(time.monotonic() - self.started, 1)
        return len(self.began) > count


def _last_good(root, job):
    """The newest finished run of the same job that kept its stages."""
    try:
        lines = (Layout(root).checks / 'cli/events.jsonl').read_text().splitlines()
    except OSError:
        return None
    for line in reversed(lines):
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if (event.get('cmd') == job['kind'] and (event.get('mode') or '') == (job.get('mode') or '')
                and event.get('result') == 'ok' and isinstance(event.get('stages'), dict)):
            return event
    return None


def _left(before, stage, elapsed, inside):
    """Seconds left if this run goes on like the last good one, or None when they had different stages."""
    marks = [(name, before['stages'][name]) for name in STAGES if name in before['stages']] + [('', before['secs'])]
    if stage is None:
        return max(0, marks[0][1] - elapsed) + before['secs'] - marks[0][1]
    for (name, start), (_, end) in zip(marks, marks[1:]):
        if name == stage:
            return max(0, end - start - inside) + before['secs'] - end
    return None


def checks(root, since):
    """(done, total, name of the check now running) of the newest round of checks this job began, or None."""
    found = []
    for path in (Layout(root).checks / 'cli').glob('*.json'):
        try:
            if path.name.startswith(('verify-', 'build-', 'prepare-')) and path.stat().st_mtime >= since:
                found.append((path.stat().st_mtime, path))
        except OSError:
            continue
    for _, path in sorted(found, reverse=True):
        try:
            report = json.loads(path.read_text())
        except (OSError, ValueError):
            continue
        if isinstance(report.get('steps'), list):
            running = next((s['name'] for s in report['steps'] if s.get('status') == 'running'), None)
            done = sum(s.get('status') in ('pass', 'skip') for s in report['steps'])
            return done, report.get('total'), running
    return None


def _drawn(root, log):
    """Which frame of how many the encoder reported last."""
    try:
        with open(log, 'rb') as handle:
            handle.seek(0, 2)
            handle.seek(max(0, handle.tell() - TAIL_BYTES))
            lines = handle.read().decode('utf-8', 'replace').splitlines()
        count = json.loads((Layout(root).next / 'shots.json').read_text())['frames']
    except (OSError, ValueError, KeyError, TypeError):
        return None
    frame = next((int(m[1]) for line in reversed(lines) if (m := FRAME.match(line))), None)
    return None if frame is None else (frame, count)


def look(root, job, now=None):
    """What a running job is doing: its stage, the seconds so far, what is done of it and the seconds left."""
    elapsed = (now or time.time()) - float(job.get('started') or 0)
    if job.get('waiting_for'):
        return dict(stage='queued', doing=job['waiting_for'], detail=None, elapsed=int(elapsed), left=None)
    began = job.get('stages') or {}
    stage = next((name for name in reversed(STAGES) if name in began), None)
    detail = None
    if stage in ('scene', 'movie') or job['kind'] == 'verify':
        found = checks(root, float(job.get('started') or 0))
        if found and found[2]:
            detail = f'{found[0]} of {found[1]} passed, now {found[2]}'
    elif stage == 'drawing' and (drawn := _drawn(root, job.get('log') or '')):
        detail = f'frame {drawn[0]} of {drawn[1]}'
    if job.get('nested_wait'):
        detail = ', '.join(filter(None, (detail, 'recognition ' + job['nested_wait'])))
    before = _last_good(root, job)
    left = before and _left(before, stage, elapsed, elapsed - began.get(stage, 0))
    return dict(stage=stage, doing=STAGES.get(stage), detail=detail, elapsed=int(elapsed),
                left=None if left is None else int(left))


def describe(seen):
    """One line for a person who only wants to know whether to go on waiting."""
    text = ', '.join(part for part in (seen['doing'], seen['detail']) if part) or 'working'
    if seen['left'] is None:
        return f"{text}, {seen['elapsed']} s so far"
    left = f"about {seen['left']} s left" if seen['left'] >= 5 else 'nearly done'
    return f"{text}, {seen['elapsed']} s so far, {left}"
