"""Measure a batch of released films from their own records, for an audit. Reads only, and changes no film or record.

corner/AUDITING.md says in plain words what every number means. auditreport.py turns these measurements into tables."""

import ast
import collections
import contextlib
import functools
import json
import re
import statistics
from pathlib import Path
from types import SimpleNamespace as Row

from . import contracts
from .commands import SPECS
from .config import TOOL_ROOT, Layout
from .errors import CornerError, EnvError, RefusedError
from .sources import claude, codex, goose
from .util import parse_utc, records

GROUPS = dict(voices='voice', approve='voice', prep='voice', compile='preview', preview='preview', rehearse='preview',
              prepare='pre', check='check', verify='verify', listen='listen', trial='trial', eyes='trial', gate='gate',
              release='release')
ORDER = ('copy', 'copy failed', 'draft', 'draft failed', 'verify', 'check', 'pre', 'voice', 'preview', 'release', 'gate',
         'listen', 'trial', 'other')
BUILDS = ORDER[:4]
TYPES = ('read', 'look', 'cli', 'probe', 'frames', 'listen', 'edit')
RESULT = re.compile(r'^RESULT (\S+) cmd=(\S+).*?secs=([\d.]+)(.*)', re.M)


def merged(spans):
    """Overlapping (start, end) pairs as separate stretches."""
    out = []
    for a, b in sorted(spans):
        if out and a <= out[-1][1]:
            out[-1][1] = max(b, out[-1][1])
        else:
            out.append([a, b])
    return out


def clock(spans, others=0):
    """Seconds during which more than `others` of these spans run at the same time."""
    cuts = sorted({t for span in spans for t in span})
    return sum(y - x for x, y in zip(cuts, cuts[1:]) if sum(a <= x < b for a, b in spans) > others)


def queue(log, end):
    """Seconds a job stood in the queue for a free slot, from its own output."""
    turns = re.findall(r'^\[(\S+Z)\] (queued for|slot acquired)', log.read_text(errors='replace'), re.M) if log else ()
    return next((parse_utc(t) for t, what in turns if what == 'slot acquired'), end) - parse_utc(turns[0][0]) if turns else 0


def logged(folder):
    """Every run in a film's event log, with its saved output. It is asked for at a, starts at start and ends at b.

    Its seconds are those after the start, so the queue never counts as work. Legacy rehearsal timestamps mark the beginning."""
    saved, rows = collections.defaultdict(list), []
    for path in (folder/'checks/cli').glob('*Z.log'):
        name, _, stamp = path.stem.rpartition('-')
        saved[name].append((parse_utc(stamp), path))
    seen = set()
    for e in records(folder/'checks/cli/events.jsonl'):
        if not {'cmd', 'ts', 'result'} <= e.keys():
            continue
        mode, secs = (e.get('mode') or '').split(' ')[0], e.get('secs') or 0
        kind = mode if e['cmd'] in ('build', 'direct') else 'candidate' if mode == '--candidate' else e['cmd']
        ok, a = e['result'] == 'ok', parse_utc(e['ts']) - (0 if mode == 'rehearse' else secs)
        group = {'candidate': 'copy', 'workprint': 'draft'}.get(kind)
        group = group + ' failed' * (not ok) if group else GROUPS.get(kind, 'other')
        data = e.get('resources') or {}
        if data.get('version') == 1:
            times = ('requested', 'completed', 'queue_seconds', 'execution_seconds', 'total_seconds')
            if (not data.get('id') or data['id'] in seen or
                    any(not isinstance(data.get(k), (int, float)) for k in times)):
                continue
            seen.add(data['id'])
            a, end = data['requested'], data['completed']
            start = data.get('work_started') or end
            wait, elapsed = data['queue_seconds'], data['execution_seconds']
            offset = data['total_seconds'] - elapsed
            log = folder/'checks/cli'/Path(e.get('log') or '').name
            log = log if log.is_file() else None
        else:
            gap, log = min(((abs(t - a), path) for t, path in saved[e['cmd']]), default=(9, None))
            log = log if gap < 5 else None
            wait = offset = min(secs, queue(log, a + secs))
            start, end, elapsed = a + wait, a + secs, secs - wait
        # A listener can wait while the screening process is busy. Nested
        # occupancy is diagnostic, never another interval in the wall clock.
        activity = data.get('activity', [])
        nested_wait = sum(x.get('queue_seconds', 0) for x in activity if x['stage'] == 'recognition')
        rows.append(Row(a=a, start=start, b=end, secs=elapsed, queued=wait, kind=kind, group=group, ok=ok, result=e['result'],
                        run=data.get('id'), nested_wait=nested_wait, activity=activity,
                        stages={k: max(0, v - offset) for k, v in (e.get('stages') or {}).items()}, sha=e.get('sha'), log=log))
    return sorted(rows, key=lambda j: j.a)


def reason(job):
    """Why a job ended without a result, in the words of its own output."""
    if job.ok or job.result == 'stopped':
        return '' if job.ok else 'stopped'
    lines = job.log.read_text(errors='replace').splitlines() if job.log else []
    told = [x for x in lines if re.match(r'FAIL (?!\d+/\d+ |movie:|prepare:)', x)] or [
        x for x in lines if re.match(r'\w*(?:Error|Exception)\b', x)] or ['no reason in its log']
    text = re.sub(r'^FAIL (?:production: )?| time=[\d.]+s$', '', told[0])
    error = re.search(r'\w*(?:Error|Exception) .+', text) if text.startswith('episodes/') else None
    return error[0] if error else text


def speech(job):
    """Seconds of new speech a voice job recorded."""
    said = last = 0
    for line in job.log.read_text(errors='replace').splitlines() if job.log else ():
        if m := re.match(r'[\w-]+ \d+ \d+ ([\d.]+) .', line):
            last = float(m[1])
        said += last * line.startswith('audition: 0 cached, 1 generated')
    return said


def verified(folder):
    """The groups of checks inside builds, each from its own record. One that a crash cut short is skipped."""
    out = []
    for path in sorted((folder/'checks/cli').glob('verify-*.json')):
        with contextlib.suppress(ValueError):
            r = json.loads(path.read_text())
            if r.get('state') == 'running' or r.get('secs') is None:
                continue
            out.append(Row(a=parse_utc(r['started']), movie='release' in r['groups'], failed=r['failed'], reused=r['reused'],
                           secs=r.get('secs') or 0, steps={x['name'].removeprefix('review-'): x.get('secs') or 0 for x in r['steps']}))
    return out


def nested(shell, logged_ids=()):
    """Corner commands the event log leaves out, timed backwards from the end of their shell command by RESULT lines."""
    lines, rows, end = RESULT.findall(shell.out), [], shell.b
    written = collections.defaultdict(list)
    for name, rest in re.findall(r'(?:^|[\s;&|(/])corner\s+(direct|review)\b([^;&|\n]*)', shell.cmd):
        written[name].append(next(iter(re.sub(r'^\s*\d+\s*', '', rest).split()), '') if name == 'direct' else
                             'listen' if re.search(r'--(?:listen|ask)\b', rest) else 'review')
    turn = collections.Counter(cmd for _, cmd, _, _ in lines)
    for state, cmd, secs, rest in reversed(lines):
        turn[cmd] -= 1
        kind = {'corner-release': 'release' if state == 'ok' else 'release status'}.get(cmd, cmd)
        if cmd in written:
            kind = written[cmd][min(turn[cmd], len(written[cmd]) - 1)]
            kind = 'aim' if kind == 'check' else kind
        start = end - float(secs)
        identified = re.search(r'\brun=([0-9a-f]{32})\b', rest)
        if identified and identified[1] in logged_ids:
            end = start
            continue
        rows.append(Row(a=start, start=start, b=end, secs=float(secs), kind=kind, group=GROUPS.get(kind, 'other'), rest=rest,
                        ok=state in ('ok', 'released'), result=state, round=shell.round))
        end = start
    return rows[::-1]


CORNER = '|'.join(k for k in SPECS if k not in ('help', 'listen'))
RULES = [(kind, re.compile(rule)) for kind, rule in (
    ('read', r'corner\b.*(?:\bhelp\b|--help|-h\b)|corner direct actions|corner(?: direct)?$'),
    ('listen', r'corner listen\b|corner review .*--(?:listen|ask|line)|.*(?:parakeet)?/hear\b'),
    ('cli', rf'corner (?:{CORNER})\b'),
    ('read', r'corner\b'),
    ('look', r'ps|date|uptime|sleep|jobs|true|echo|printf|top|free|vmstat|cat /proc/loadavg|cat /sys/fs'),
    ('look', r'(?:ls|find)\b.*(?:night|audition|voices).*\|\s*wc|ls [^|]*night[^|]*\| ?(?:wc|tail|head|sort)'),
    ('log', r'(?:tail|cat|head|rg|grep)\b.*(?:checks/cli/|\.log|job\.json|corner-logs)'),
    ('probe', r'(?:sh |sudo |\S*/)?(?:run\b|python3?\b|ffprobe|ffmpeg|blender|node\b|sox\b|identify|compare\b|convert\b)'),
    ('probe', r'.*\| ?(?:\S*/)?(?:python3?|run) -|(?:sh )?\S*(?:/|^)run (?:-c|-|work|/)'),
    ('edit', r'sed -i|cat ?>|tee|cp|mv|mkdir|rm|chmod|chown|touch|git (?:add|commit|checkout|apply)|patch'),
    ('edit', r'.*cat ?>+ ?\S+ ?<<'))]
STORED = re.compile(r"""store\(\s*(['"`])([^'"`]+)\1\s*,""")
BODIES = re.compile(r"""store\(\s*(['"`])(?:[^'"`]+)\1\s*,\s*(?:String\.raw)?`(?:[^`\\]|\\.)*`\s*\)""")
SESSION = re.compile(r"\(\s*\d{4,6}\s*(?:,\s*[^)]*)?\)|\[\s*\d{4,6}(?:\s*,\s*\d{4,6})*\s*\]\s*\.map|session_id\s*:\s*\d{4,6}")
QUOTED = re.compile(r"`((?:[^`\\]|\\.)*)`|'((?:[^'\\\n]|\\.)*)'|\"((?:[^\"\\\n]|\\.)*)\"")
SHELLISH = re.compile(r'(?:^|[;&|\s(])(?:corner|cat|sed|rg|ls|head|tail|python3?|ffmpeg|ffprobe|git|grep|find|ps|date|'
                      r'/workspace\S*|\./run|run)\s')
CLAUDE = dict(Read='read', Grep='read', Glob='read', LS='read', Edit='edit', Write='edit', MultiEdit='edit',
              NotebookEdit='edit', TodoWrite='edit', BashOutput='look', TaskOutput='look', Monitor='look')


def pieces(cmd):
    """One command line as separate commands, with here-documents and long quotes folded away."""
    s = re.sub(r'(export PATH=[^;]+;|cd /workspace/corner\s*(?:;|&&)|cd episodes/part\d+;|PYTHONDONTWRITEBYTECODE=1|'
               r'episodes/part\d+/)', '', cmd).strip().replace("'\\''", '"')
    s = re.sub(r"<<-?\s*['\"]?(\w+)['\"]?(.*?)\n\1\b(?=\s|$)", '<<HD ', s, flags=re.S)
    s = re.sub(r"'[^']*'|\"[^\"]*\"", lambda m: 'Q' if len(m[0]) > 60 or '\n' in m[0] else re.sub('[;|&]', ' ', m[0]), s)
    return [x.strip() for x in re.split(r';|&&|\|\||\n', s) if x.strip()]


def kind_of(piece):
    """What one shell command does, by the first rule it fits."""
    s = re.sub(r'^(?:then|do|else|if|while|for \w+ in [^;]*|timeout \d+|nice(?: -n ?\d+)?|time|env|sudo|\{|\(|\w+=\S*)\s+',
               '', piece)
    s = re.sub(r'^(?:/usr/local/bin/|/workspace/venv/bin/)(?=corner\b)', '', re.sub(r'^(?:\w+=\S*\s+)+', '', s))
    return next((kind for kind, rule in RULES if rule.match(s)), 'read')


def rejoined(shell):
    """A build, prepare or check that only attached to a job already running."""
    if not re.search(r'corner (?:build|prepare|check)', shell.cmd):
        return False
    log = re.search(r'^RESULT .*log=\S*?(\d{8}T\d{6}Z)', shell.out, re.M)
    if log and parse_utc(log[1]) < shell.a - 3:
        return True
    return bool(re.search(r'attached to a running|already running|rejoin', shell.out)
                and re.search(r'^RESULT .*cmd=(build|prepare|check)', shell.out, re.M))


def label(trace, jobs):
    """Give every call one purpose from what its commands do, and mark work that also looked at a running job.

    Patches and commands that arrive after their call returned are given back to it. Reading a file only to change it
    is part of the edit."""
    helpers = set()
    for c in trace.calls:
        c.shells, c.patches = [], []
        for m in STORED.finditer(c.src):
            body = c.src[m.end():m.end() + 6000]
            cut = re.search(r"""store\(\s*['"`]""", body)
            if 'write_stdin' in body[:cut.start() if cut else None][:2500]:
                helpers.add(re.escape(m[2]))
    asks = re.compile(r"""write_stdin|load\(\s*['"`](?:%s)['"`]\s*\)""" % ('|'.join(helpers) or 'NONE'))
    for p in trace.patches:
        home = getattr(p, 'call', None) or next((c for c in reversed(trace.calls) if c.a <= p.a), None)
        if home:
            home.patches.append(p)
    cells = [c for c in trace.calls if c.name not in ('wait', *CLAUDE)]
    for s in trace.shells:
        home = getattr(s, 'call', None) or next((c for c in reversed(trace.calls) if c.a <= s.a < (c.b or c.a) + .001), None)
        if home is None:
            before, key = [c for c in cells if c.a <= s.a], re.sub(r'\s+', ' ', s.cmd)[:40]
            home = next((c for c in reversed(before[-12:]) if key and key in re.sub(r'\s+', ' ', c.src.replace('\\n', '\n'))),
                        before[-1] if before else None)
        if home:
            home.shells.append(s)
    long = [j for j in jobs if j.secs > 20]
    for c in trace.calls:
        js = BODIES.sub('', c.src)
        poll, session = bool(asks.search(js)), bool(SESSION.search(js))
        texts = [s.cmd for s in c.shells] or ([] if c.patches or c.name in ('wait', *CLAUDE) else [
            t for m in QUOTED.finditer(js) for t in [next(x for x in m.groups() if x is not None)]
            if len(t) > 3 and SHELLISH.search(t + ' ')])
        kinds, plain = [], True
        for i, text in enumerate(texts):
            if c.shells and rejoined(c.shells[i]):
                kinds.append('look')
                continue
            found = [kind_of(x) for x in pieces(text)]
            kinds += found
            plain &= 'read' not in found or bool(re.match(r'\s*(?:(?:if )?test -f|cat \S+$)', text))
        if c.patches:
            kinds = [k for k in kinds if k != 'read' or not plain] + ['edit']
        some = set(kinds)
        reads, probes = kinds.count('read'), kinds.count('probe')
        if c.name in ('wait', *CLAUDE):
            c.typ = 'frames' if c.images and c.name != 'wait' else CLAUDE.get(c.name, 'look')
        elif 'cli' in some:
            c.typ = 'cli'
        elif c.images:
            c.typ = 'frames'
        elif 'listen' in some:
            c.typ = 'listen'
        elif not texts and not c.patches:
            asked, kept = (poll or session) and 'await' in js, 'store(' in c.src
            c.typ = 'look' if asked and not (kept and len(c.src) > 500) else 'edit' if kept else 'read'
        elif some <= {'look', 'log'}:
            c.typ = 'look' if poll or session or some else 'read'
        elif probes and not (probes == 1 and reads >= 2):
            c.typ = 'probe'
        else:
            c.typ = 'edit' if 'edit' in some and 'read' not in some else 'read'
        running = any(j.a <= c.a <= j.b for j in long)
        c.also = c.typ != 'look' and (poll and session or 'look' in some and running)
        if c.typ == 'look':
            c.found = ('running' if re.search(r'Script running with cell|still running|state=running|session_id|'
                                              r'Process running', c.out[:400]) else
                       'ready' if c.wait < .5 else 'waited')


def weigh(trace):
    """Say what each model step reacted to, and how often what it added was carried along before the next compaction."""
    rank = ('cli', 'frames', 'listen', 'probe', 'edit', 'read', 'look')
    steps = trace.steps
    for i, s in enumerate(steps):
        s.typ = min((c.typ for c in s.calls), key=rank.index, default=None)
        s.also = any(c.also for c in s.calls)
        s.images = sum(c.images for c in s.calls)
        s.content = 'frames' if s.images else s.typ
        s.added = s.carried = 0
        if s.calls and i + 1 < len(steps):
            stop = next((j for j in range(i + 1, len(steps)) if steps[j].kind == 'fold'), len(steps) - 1)
            s.added = max(0, steps[i + 1].input - s.input - s.output)
            s.carried = s.added * (stop - i)
        before = steps[i - 1] if i else None
        s.trigger = before.typ if before and before.calls else 'user'
        s.after_look = bool(before and before.also)


def threads(cfg, registry, n, links):
    """The production sessions of one film: the registered ones if it is in sessions.toml, else those its Goose kickoff
    names, else a thread started without Goose."""
    entry = registry.get('episodes', {}).get(f'P{n}', {})
    named = entry.get('sessions') or links.get(n) or {}
    ids = lambda key: [v] if isinstance(v := (named.get(key) or {}).get('prod', []), str) else list(v)
    found, seen = [], set()
    for sid in ids('codex'):
        path = codex.find_rollout(cfg['metrics']['codex_dir'], sid)
        found.append((sid, 'Codex', path, codex.trace(path) if path else None))
    for sid in ids('claude'):
        path = claude.find_transcript(cfg['metrics']['claude_dir'], sid)
        found.append((sid, 'Claude', path, claude.trace(path, seen) if path else None))
    if not found or any(trace is None or not trace.rounds for *_, trace in found):
        missing = ', '.join(sid for sid, _, _, trace in found if trace is None) or 'none found'
        raise EnvError(f'no readable production thread ({missing}). corner metrics --discover {n} lists candidates')
    return ids('goose'), found, [(parse_utc(a), parse_utc(b)) for a, b in entry.get('sleep', [])]


def film(cfg, root, registry, links, n):
    """Everything measured on one released film, from its kickoff to the round that released it.

    Whatever was said after the release belongs to another job and is only counted."""
    layout, folder = Layout(root), Layout(root).archived(n)
    if not layout.film(n).is_file():
        raise RefusedError('not released yet')
    contracts.released(root, n)
    sids, found, sleep = threads(cfg, registry, n, links)
    f = Row(n=n, folder=folder, goose=sids, threads=[Row(id=i, backend=b, path=p) for i, b, p, _ in found],
            jobs=logged(folder), rounds=[], calls=[], steps=[], shells=[], patches=[], folds=[], notes=[], asks=[], meter=[])
    for *_, trace in sorted(found, key=lambda x: x[-1].rounds[0].a):
        label(trace, f.jobs)
        weigh(trace)
        shift = len(f.rounds)
        for name in ('calls', 'steps', 'shells', 'patches', 'folds', 'notes', 'asks'):
            for x in getattr(trace, name):
                x.round += shift
            getattr(f, name).extend(getattr(trace, name))
        f.rounds += trace.rounds
        f.meter += trace.meter
    for i, r in enumerate(f.rounds, 1):
        r.n, r.secs = i, r.secs - sum(max(0, min(r.b, b) - max(r.a, a)) for a, b in sleep)
    ids = {j.run for j in f.jobs if j.run}
    f.extra = sorted((x for s in f.shells for x in nested(s, ids)), key=lambda x: x.a)
    done = [x.round for x in f.extra if x.kind == 'release' and x.ok]
    f.released, f.later = bool(done), len(f.rounds) - (done[-1] if done else len(f.rounds))
    keep = len(f.rounds) - f.later
    f.rounds = f.rounds[:keep]
    for name in ('calls', 'steps', 'shells', 'patches', 'folds', 'notes', 'asks', 'extra'):
        setattr(f, name, [x for x in getattr(f, name) if 1 <= x.round <= keep])
    for i, c in enumerate(f.calls, 1):
        c.n, c.b = i, c.b or c.a
    for j in f.jobs:
        j.round = next((r.n for r in f.rounds if r.a - 1 <= j.a <= r.b + 1), None)
    f.outside = [j for j in f.jobs if j.round is None]
    f.jobs = [j for j in f.jobs if j.round]
    f.verified = [v for v in verified(folder) if any(r.a - 1 <= v.a <= r.b + 1 for r in f.rounds)]
    unlogged = [x for x in f.extra if x.group in ('release', 'gate', 'listen', 'trial')]
    working = [j for jobs in (f.jobs, unlogged) for j in sorted(jobs, key=lambda j: ORDER.index(j.group))]
    f.timed = [(j.group, j.start, j.b) for j in working] + [('queue', j.start - j.queued, j.start) for j in f.jobs if j.queued]
    f.a, f.b, f.active = f.rounds[0].a, f.rounds[-1].b, sum(r.secs for r in f.rounds)
    for r in f.rounds:
        r.time = spell(f, r.a, r.b + .001)
    f.time = total(r.time for r in f.rounds)
    f.phases = phases(f)
    card = layout.released_card(n).read_text() if layout.released_card(n).is_file() else ''
    f.title = card.partition('\n')[0].split('•')[-1].strip() or f'Part {n}'
    f.seconds = next((float(m[1]) * 60 + float(m[2]) for m in re.finditer(r'(?m)^Duration • (\d+):([\d.]+)', card)), None)
    f.sha = next(iter(re.findall(r'(?m)^SHA-256 • (\w{64})', card)), '')
    f.copies = [j for j in f.jobs if j.kind == 'candidate']
    f.code, f.cast = code(folder, n), directing(folder)
    f.programming = programming(f)
    return f


def spell(f, a, b):
    """A stretch of a film's time, split into thinking and waiting, with every wait charged to the job it was for.

    When several run at once it is the first of them in ORDER. A queue is charged only when nothing runs."""
    busy = [(group, x, y) for group, x, y in f.timed if x < b and y > a]
    held = [(c.a, c.b) for c in f.calls if c.a < b and c.b > a]
    cuts = sorted({a, b, *(t for *_, x, y in (*busy, *held) for t in (x, y) if a < t < b)})
    wait, ran = collections.Counter(), collections.Counter()
    for x, y in zip(cuts, cuts[1:]):
        group = next((group for group, p, q in busy if p <= x < q), 'other')
        ran[group] += y - x
        if any(p <= x < q for p, q in held):
            wait[group] += y - x
    steps = [s for s in f.steps if a <= s.t < b]
    builds = [(p, q) for group, p, q in busy if group in BUILDS]
    return Row(a=a, b=b, secs=b - a, wait=wait, ran=ran, thinking=b - a - sum(wait.values()), steps=steps,
               calls=[c for c in f.calls if a <= c.a < b], jobs=[j for j in f.jobs if a <= j.a < b],
               during=[s for s in steps if any(p <= s.t < q for p, q in builds)])


def total(spells):
    out = Row(secs=0, thinking=0, wait=collections.Counter(), ran=collections.Counter(), steps=[], calls=[], jobs=[], during=[])
    for s in spells:
        for key, value in vars(s).items():
            if key not in 'ab':
                setattr(out, key, getattr(out, key) + value)
    return out


def phases(f):
    """The first round cut at its first voice job, first scene test, first draft, first and last full copy."""
    first, mine = f.rounds[0], [j for j in f.jobs if j.round == 1]
    cuts = [('setup and reading', first.a)]
    for name, kinds in (('voices and take lock', ('voices',)), ('directing and previews', ('prep', 'compile', 'rehearse')),
                        ('drafts and more directing', ('prepare', 'workprint')), ('full copies and review', ('candidate',))):
        start = min((j.a for j in mine if j.kind in kinds and j.a >= cuts[-1][1]), default=None)
        cuts += [(name, start)] if start else []
    copies = [j.b for j in mine if j.kind == 'candidate']
    cuts += [('notes, gate and report', max(copies))] if copies else []
    ends = [t for _, t in cuts[1:]] + [first.b + .001]
    return ([('R1 ' + name, spell(f, a, b)) for (name, a), b in zip(cuts, ends) if b > a]
            + [(f'R{r.n}', r.time) for r in f.rounds[1:]])


FILES = dict(blocking='blocking', staging='staging', mix='sound', craft='craft')
TESTS = re.compile(r'test_|preflight|plan$|positions|fittings|angles|clearance|rush|proof|studies|rehearse|dailies|cases')
PURPOSES = ('scenery and props', 'costume and cast', 'light and shaders', 'movement', 'acting', 'handling', 'camera',
            'sound', 'stage setup', 'checks')
DRAWN = re.compile(r'(?:^|\.)(?:box|tube|lathe|ball|quad|rings|board|rectangle|rounded_rectangle|ellipse|line|text|'
                   r'multiline_text|polygon|panel|wall|padded|disc)$')
HANDLED = re.compile(r'^(?:hands|business|grip|crew|furniture)\.|(?:^|\.)(?:arm|prop|support|palm|touch|underside)$')
FITTED = re.compile(r'(?:^|\.)(?:cuffs|weave|wear|locks|earpiece|pop|dress|paint)$')
FACES = re.compile(r'gaze|glance|look|eye|brow|smile|head|nod|face|expression|mouth|hawk|square', re.I)


def counts(line):
    s = line.strip()
    return bool(s) and not s.startswith(('#', '//'))


def own_files(folder, n):
    """A film's own Python and shader files. Starter files it never changed are left out."""
    starters = {name: contracts.install(name, n) for name, *_ in contracts.template_rows()}
    paths = sorted((*folder.glob('*.py'), *folder.glob('*.glsl'), *(folder/'characters').glob('*.py')))
    return [p for p in paths if starters.get(p.relative_to(folder).as_posix()) != p.read_bytes()]


@functools.lru_cache(maxsize=None)
def runs(folder, n):
    """Every run of five counted lines in a film's own code, to recognise text that travelled between films."""
    out = set()
    for path in own_files(folder, n):
        lines = [x.strip() for x in path.read_text(errors='replace').splitlines() if counts(x)]
        out |= {tuple(lines[i:i + 5]) for i in range(len(lines) - 4)}
    return out


def purpose(name, node, text):
    """Best guess at what one top-level block is for, from its name, arguments and the helpers it calls."""
    calls = [ast.unparse(x.func) for x in ast.walk(node) if isinstance(x, ast.Call)]
    args = [a.arg for a in node.args.args] if isinstance(node, ast.FunctionDef) else []
    drawn, handled = sum(bool(DRAWN.search(c)) for c in calls), sum(bool(HANDLED.search(c)) for c in calls)
    timed = bool({'f', 't', 'frame'} & set(args))
    if re.search(r'\bvec[234]\b|gl_Frag|\bsmoothstep\(', text) and drawn < 3:
        return 'light and shaders'
    if 'shot' in args or name in ('camera', 'travel'):
        return 'camera'
    if name in ('stage', 'prepare', 'draw', 'inputs', 'setup', 'actor') or {'batch_type', 'layers', 'width'} & set(args):
        return 'stage setup'
    if handled and handled * 2 >= drawn:
        return 'handling'
    if drawn >= 3 or drawn and not timed:
        return 'scenery and props'
    if any(FITTED.search(c) for c in calls) or {'man', 'pack'} & set(args):
        return 'costume and cast'
    if timed or args[:1] == ['actor']:
        return 'acting' if FACES.search(name) else 'movement'
    return None


def blocks(path, folder):
    """One code file as (name, first line, last line, purpose). Loose lines take the file's main purpose."""
    rel, text = path.relative_to(folder), path.read_text(errors='replace')
    stem, last = path.stem, len(text.splitlines())
    if path.suffix == '.glsl':
        return [(rel.name, 1, last, 'light and shaders')]
    fixed = 'sound' if stem == 'mix' else 'checks' if stem == 'craft' or TESTS.search(stem) else None
    found = []
    for node in ast.parse(text).body:
        first = min([node.lineno, *(d.lineno for d in getattr(node, 'decorator_list', []))])
        made = getattr(node, 'name', None)
        if made or node.end_lineno - first >= 5:
            why = fixed or purpose(made or '', node, '\n'.join(text.splitlines()[first - 1:node.end_lineno]))
            name = made or next((t.id for t in getattr(node, 'targets', ()) if isinstance(t, ast.Name)), 'data')
            found.append((name, first, node.end_lineno, why or ('costume and cast' if rel.parts[0] == 'characters' else None)))
    sizes = collections.Counter()
    for _, a, b, why in found:
        sizes[why] += b - a + 1
    sizes.pop(None, None)
    rest = fixed or ('stage setup' if stem == 'staging' or not sizes else sizes.most_common(1)[0][0])
    covered = {i for _, a, b, _ in found for i in range(a, b + 1)}
    return ([(name, a, b, why or rest) for name, a, b, why in found]
            + [('', i, i, rest) for i in range(1, last + 1) if i not in covered])


def code(folder, n, archive=None):
    """Size, reuse and estimated purpose of a film's own code, block by block. Earlier films are beside it or in the archive."""
    earlier = [p for k in range(19, n) if (p := (archive or folder.parent)/f'part{k}').is_dir()]
    old = {p.name: runs(p, int(p.name[4:])) for p in earlier}
    out = Row(files=[], blocks=[], physical=0, python=0, shader=0, copied=0, purposes=collections.Counter(),
              fresh=collections.Counter(), sources=collections.Counter(), kinds=collections.Counter(), engine=set())
    shared = {p.stem for name in ('engine', 'kit') for p in (TOOL_ROOT.parents[1]/'corner'/name).glob('*.py')}
    for path in own_files(folder, n):
        text = path.read_text(errors='replace').splitlines()
        lines = [(i, x.strip()) for i, x in enumerate(text, 1) if counts(x)]
        taken = {}
        for i in range(len(lines) - 4):
            run = tuple(x for _, x in lines[i:i + 5])
            source = next((name for name in reversed(old) if run in old[name]), None)
            for k, _ in lines[i:i + 5] if source else ():
                taken.setdefault(k, source)
        size, kept = len(lines), {i for i, _ in lines}
        out.files.append((path.relative_to(folder).as_posix(), size, len(taken)))
        out.physical += len(text)
        out.python += size * (path.suffix == '.py')
        out.shader += size * (path.suffix == '.glsl')
        out.copied += len(taken)
        out.sources.update(taken.values())
        out.kinds[('shader' if path.suffix == '.glsl' else 'characters' if path.parent != folder else
                   FILES.get(path.stem) or ('checks' if TESTS.search(path.stem) else 'other'))] += size
        if path.suffix == '.py':
            out.engine |= shared & set(re.findall(r'(?m)^\s*(?:from|import)\s+(\w+)', '\n'.join(text)))
        for name, a, b, why in blocks(path, folder):
            inside = kept & set(range(a, b + 1))
            out.purposes[why] += len(inside)
            out.fresh[why] += len(inside - set(taken))
            if name and inside:
                out.blocks.append(Row(file=path.relative_to(folder).as_posix(), name=name, a=a, size=len(inside), why=why,
                                      fresh=len(inside - set(taken))))
    out.lines = out.python + out.shader
    return out


@functools.lru_cache(maxsize=None)
def functions(folder, n):
    """Every function a film wrote, nested ones too, with its purpose and the calls of modules it wraps."""
    out = []
    for path in (p for p in own_files(folder, n) if p.suffix == '.py'):
        text, parts = path.read_text(errors='replace'), blocks(path, folder)
        for x in (x for x in ast.walk(ast.parse(text)) if isinstance(x, ast.FunctionDef)):
            inside = list(ast.walk(x))
            own = {a.arg for a in inside if isinstance(a, ast.arg)}
            own |= {a.id for a in inside if isinstance(a, ast.Name) and isinstance(a.ctx, ast.Store)}
            made = (ast.unparse(a.func) for a in inside if isinstance(a, ast.Call))
            wraps = {c for c in made if re.fullmatch(r'\w+(?:\.\w+)+', c) and c.split('.')[0] not in own}
            out.append(Row(name=x.name, file=path.relative_to(folder).as_posix(), a=x.lineno, wraps=', '.join(sorted(wraps)),
                           size=sum(map(counts, text.splitlines()[x.lineno - 1:x.end_lineno])),
                           why=next((why for _, a, b, why in parts if a <= x.lineno <= b), None)))
    return out


def directing(folder):
    """What the film said in cues instead of code."""
    def load(name):
        return json.loads((folder/name).read_text()) if (folder/name).is_file() else {}
    cues, voices = load('cues.json'), load('voices.json')
    shots, actions, cameras = cues.get('shots', []), cues.get('actions', []), cues.get('cameras', {})
    views = collections.Counter({'list': 'fixed', 'dict': 'moving', 'str': 'code'}.get(type(cameras.get(s.get('camera'))).__name__, 'other')
                                for s in shots)
    tuned = [set(a[4]) - {'to', 'already'} for a in actions if len(a) > 4 and isinstance(a[4], dict)]
    actors = [a for a in cues.get('actors', {}).values() if isinstance(a, dict)]
    options = next((p for p in (folder/'checks/night/options.json',) if p.is_file()), None)
    return Row(shots=len(shots), named_shots=sum(isinstance(s.get('at'), str) for s in shots), views=views,
               actions=len(actions), named=sum(len(a) > 3 and isinstance(a[3], str) for a in actions),
               types=collections.Counter(a[2] for a in actions), tuned=sum(map(bool, tuned)), actors=len(actors),
               placed=sum('sit' in a or 'stand' in a for a in actors), idle=sum('idle' in a for a in actors),
               names={k: len(cues.get(k, ())) for k in ('moments', 'marks', 'surfaces', 'props') if cues.get(k)},
               lines=len(voices.get('lines', ())), takes=sum(map(len, json.loads(options.read_text()).values())) if options else None)


IMPORTS = re.compile(r'(?:^|[\n"\'\x60])\s*(?:from\s+[\w.]+\s+import|import)\s+[\w.]+[^\n;\x60"\x27]*(?:\n|;)')
SCRIPTED = ('SCRIPT.md', 'cues.json', 'voices.json', 'EPISODE.md')


def programming(f):
    """Calls that wrote film code: completed patches to it, and other calls carrying Python source."""
    mine = {Path(name).name for name, *_ in f.code.files}
    out = Row(patches=[], inline=[], directing=[])
    for c in f.calls:
        names = {Path(name).name for p in c.patches if p.ok for name in p.files}
        source = '\n'.join(s.cmd for s in c.shells) if c.name in CLAUDE or c.name == 'Bash' else c.src
        if names & mine:
            out.patches.append(c)
        elif not any(p.ok for p in c.patches) and IMPORTS.search(source):
            out.inline.append(c)
        elif names and names <= set(SCRIPTED):
            out.directing.append(c)
    return out


def measure(cfg, root, parts):
    """Measure these films together. A film without readable records is reported, not guessed."""
    from .commands.metrics import load_sessions, productions
    registry = load_sessions(cfg['metrics']['sessions']) if Path(cfg['metrics']['sessions']).is_file() else {}
    links = productions(cfg, [n for n in parts if f'P{n}' not in registry.get('episodes', {})])
    films, lost = [], []
    for n in parts:
        try:
            films.append(film(cfg, root, registry, links, n))
        except (CornerError, OSError) as exc:
            lost.append((n, str(exc)))
    if films:
        conn = goose.connect(cfg['metrics']['goose_db'])
        try:
            for f in films:
                f.said, f.cost, f.models = goose.spending(conn, f.goose, f.a - 60, f.b + 60)
        finally:
            conn.close()
    return films, lost


def neighbours(root, films):
    """Runs of films outside the batch that were in production at the same time."""
    layout, inside = Layout(root), {f.n for f in films}
    a, b, found = min(f.a for f in films), max(f.b for f in films), {}
    for folder in (*layout.archive.glob('part*'), *(layout.root/'episodes').glob('part*')):
        n = int(folder.name[4:]) if folder.name[4:].isdigit() else None
        log = folder/'checks/cli/events.jsonl'
        if n and n not in inside and log.is_file() and log.stat().st_mtime >= a:
            rows = [j for j in logged(folder) if j.b > a and j.a < b]
            found.update({n: rows} if rows else {})
    return found


def median(values):
    values = list(values)
    return statistics.median(values) if values else None
