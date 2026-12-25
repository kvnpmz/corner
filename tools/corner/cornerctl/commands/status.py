"""status command: read-only episode stage and live agent digest."""

from ..config import Layout

import json
import os
import re
import shutil
import subprocess
import time
from datetime import datetime
from pathlib import Path

from .. import attempts, briefs, contracts, jobs, packet, production, progress, recovery, releaselib, repository, series
from ..contract import Result
from ..dialogue import because, flagged
from ..errors import CornerError
from ..sources import codex
from ..util import sha256_file, sidecar_parts

NAME = 'status'
HELP = 'stage, SHA and agent digest; --brief'
EXAMPLES = [
    ('corner status 14', 'stage, candidate SHA, master check, agent digest'),
    ('corner status 14 --brief', 'three lines: stage and SHA, job/verify/agent, NEXT'),
    ('corner status 14 --resume', 'fixed choices, references, lines, shots, changes, warnings and notes'),
    ('corner status 14 --resume --brief', 'return from a note or approval without listing the timeline'),
    ('corner status --brief --json', 'the only slot, or the newest film, as one small JSON object'),
    ('corner status 14 --brief --watch 120', 'wait in-process until the stage changes'),
]

STAGES = dict(production='in-production', free='not-started')
RESUME_LINES = 60
SHA_IN_CARD = re.compile(r'SHA-256[^0-9a-fA-F]{0,20}([0-9a-fA-F]{64})')
BUILD_RE = re.compile(r'(?:next|episodes/part(\d+))/(?:build[.]sh|run|play[.]py|print[.]py|work/iterate)')


def add_arguments(parser):
    parser.add_argument('episode', nargs='?', type=int, default=None,
                        help='episode number (default: the only slot, or the newest film)')
    parser.add_argument('--watch', type=float, default=0,
                        help='poll in-process for at most SECS until stage changes')
    parser.add_argument('--brief', action='store_true',
                        help='three-line digest, or omit the timeline with --resume')
    parser.add_argument('--resume', action='store_true',
                        help='fixed choices, references, lines, shots, changes, warnings and notes')
    return parser


def episode_to_analyse(project, requested):
    if requested is not None:
        return int(requested)
    layout = Layout(project)
    return layout.number() or layout.latest() or 1


def expected_master_sha(project, n):
    layout = Layout(project)
    card = layout.released_card(n)
    if card.is_file():
        try:
            match = SHA_IN_CARD.search(card.read_text(errors='replace'))
            if match:
                return match.group(1).lower(), 'EPISODE card'
        except OSError:
            pass
    return None, None


def _ffprobe_info(path, cfg):
    ffprobe = shutil.which('ffprobe')
    if not ffprobe:
        return None
    try:
        st = path.stat()
        cache = Path(cfg['limits']['cache_dir']) / f"ffprobe-part-{path.parent.name}-{path.name}.{st.st_mtime_ns}.{st.st_size}.json"
        if cache.is_file():
            try:
                return json.loads(cache.read_text())
            except (OSError, ValueError):
                pass
    except OSError:
        cache = None
    try:
        proc = subprocess.run(
            [ffprobe, '-v', 'error', '-select_streams', 'v:0',
             '-show_entries', 'stream=nb_frames,duration', '-of', 'default=nw=1:nk=0',
             str(path)],
            capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.SubprocessError):
        return None
    info = {'frames': None, 'duration': None}
    for line in (proc.stdout or '').splitlines():
        if '=' not in line:
            continue
        key, value = line.split('=', 1)
        try:
            if key == 'nb_frames':
                info['frames'] = int(value)
            elif key == 'duration':
                info['duration'] = float(value)
        except ValueError:
            pass
    if cache is not None and (info['frames'] is not None or info['duration'] is not None):
        try:
            cache.parent.mkdir(parents=True, exist_ok=True)
            tmp = cache.with_suffix('.tmp')
            tmp.write_text(json.dumps(info))
            os.replace(tmp, cache)
        except OSError:
            pass
    return info


def _processes_for(n, project):
    found = []
    project_str = str(project)
    for entry in Path('/proc').iterdir():
        if not entry.name.isdigit() or int(entry.name) == os.getpid():
            continue
        try:
            raw = (entry / 'cmdline').read_bytes()
        except OSError:
            continue
        cmd = raw.replace(b'\x00', b' ').decode('utf-8', 'replace').strip()
        if not cmd:
            continue
        match = BUILD_RE.search(cmd)
        if not match or match[1] not in (None, str(n)):
            continue
        if Layout(project).number() != n or 'corner status' in cmd:
            continue
        try:
            cwd = os.readlink(entry / 'cwd')
        except OSError:
            cwd = ''
        if cwd and not (cwd == project_str or cwd.startswith(project_str + os.sep)):
            continue
        found.append((int(entry.name), cmd))
    return found


def _age_text(ts):
    return 'unknown' if ts is None else jobs.age(ts)


def _agent_for(n, cfg):
    codex_dir = cfg['metrics']['codex_dir']
    index = codex.load_index(cfg['metrics']['codex_index'])
    names = {e.get('id'): e.get('thread_name') or '' for e in index}
    primary = re.compile(
        rf'(make|produce)\s+(the\s+)?corner,?\s*(—|-)?\s*part\s*{n}\b', re.I)
    loose = re.compile(rf'corner.*part\s*{n}\b', re.I)
    name_re = re.compile(rf'corner.*part\s*{n}\b', re.I)

    user_pick = None
    loose_pick = None
    name_pick = None
    for path in codex.recent_rollout_paths(codex_dir, hours=48)[:80]:
        sid = codex.session_id_from_path(path)
        thread_name = names.get(sid, '')
        name_match = bool(name_re.search(thread_name)) and \
            not thread_name.strip().lower().startswith('plan')
        first_user = codex.first_user_message(path)
        looks_like_plan = first_user.strip().lower().startswith('plan ')
        if primary.search(first_user) and not looks_like_plan and user_pick is None:
            user_pick = (path, sid, thread_name)
            break
        if loose.search(first_user) and not looks_like_plan and loose_pick is None:
            loose_pick = (path, sid, thread_name)
        if name_match and name_pick is None:
            name_pick = (path, sid, thread_name)
    pick = user_pick or loose_pick or name_pick
    if not pick:
        return None, 'none found'
    path, sid, thread_name = pick
    summary = codex.summarize(path, cache_dir=cfg['limits']['cache_dir'])
    summary['sid'] = sid
    summary['thread_name'] = thread_name
    summary['complete'] = summary.get('last_event') == 'task_complete'
    summary['age'] = _age_text(summary.get('last_activity'))
    return summary, f'{sid[:8]} {thread_name}'.strip()


def _detect(n, ctx, *, with_agent=True):
    project = ctx.project_root
    layout = Layout(project)
    active = layout.number() == n
    out_part = part_dir = layout.next if active or layout.next.is_dir() else layout.archived(n)
    master = layout.film(n)
    delivery = layout.record(n)
    candidate = out_part / 'candidate.mp4'
    sidecar = out_part / 'candidate.sha256'

    agent, agent_label = _agent_for(n, ctx.cfg) if with_agent else (None, 'not requested')
    procs = _processes_for(n, project)

    now = recovery.situation(ctx.cfg, project, n)
    sidecar_sha, _rel = sidecar_parts(sidecar) if sidecar.is_file() else (None, None)
    candidate_sha = now['candidate'] or (sha256_file(candidate) if candidate.is_file() else None)
    candidate_ok = bool(sidecar_sha and sidecar_sha == candidate_sha)

    stage = STAGES.get(now['state'], now['state'])
    if stage == 'in-production' and candidate_ok and (agent is None or agent.get('complete')):
        from ..production import proof, RefusedError
        try:
            proof(project)
            stage = 'candidate-ready'
        except RefusedError:
            pass
    elif stage == 'in-production' and procs:
        stage = 'building'

    return {
        'stage': stage, 'now': now, 'agent': agent, 'agent_label': agent_label,
        'procs': procs, 'master': master, 'delivery': delivery,
        'candidate': candidate, 'candidate_ok': candidate_ok,
        'candidate_sha': candidate_sha, 'sidecar_sha': sidecar_sha,
        'out_part': out_part, 'part_dir': part_dir,
    }


def _next(n, project, state, verify):
    """(who decides, what comes next). None means a command is all it takes."""
    stage, now = state['stage'], state['now']
    job = now['job']
    if recovery.running(now):
        return None, _job_hint(n, job)
    if stage == 'released':
        others = [k for k in series.live(project) if k != n]
        return None, ('already released; in progress: ' + ', '.join(f'corner status {k}' for k in others[:4]) if others
                      else 'already released; nothing is waiting. The owner names the next part')
    broken = recovery.trouble(now)
    if broken:
        _, _, stop = recovery.advise(broken, now, project, live=True)
        return ('owner', f'stop, {stop}') if stop else (None, f'corner explain {broken.key} --episode {n} • {now["wiring"][:105]}')
    if stage == 'releasing':
        command, why = recovery.carry_on(now)
        return (None, f'{command} • {why}') if command else ('owner', f'stop, {why}')
    if now['state'] == 'taken':
        return 'owner', f'stop, {now["why"]}'
    if now['state'] != 'production':
        return None, now['next']
    if job and job['state'] == 'cut off' and stage != 'candidate-ready':
        return None, f'{job["command"]} • it was cut off, the same command carries on'
    if stage == 'building':
        return None, f'wait, a process of this film is still running: corner status {n}'
    if verify and verify['kind'] == 'verify' and verify['result'] == 'fail':
        return None, f'fix the verify failure: corner verify {n}' + (' --changed' if verify['development'] else '')
    if verify and verify['development'] and Layout(project).candidate.is_file():
        return None, f'run fresh candidate checks: corner verify {n}'
    from ..production import upcoming
    return upcoming(project, n)


def _pause(waiting, next_hint):
    """A planned stop belongs to the work. An approval that no longer fits its movie does not."""
    return 'stopped, the owner has to decide' if next_hint.startswith('stop, ') else f'planned stop, waiting for the {waiting}'


def _render(n, ctx, state):
    project = ctx.project_root
    stage = state['stage']
    agent = state['agent']
    procs = state['procs']
    summary = [f"Part {n} • {stage}"]
    details = {}

    master = state['master']
    delivery = state['delivery']
    candidate = state['candidate']

    if stage == 'released':
        size = master.stat().st_size
        expected, source = expected_master_sha(project, n)
        actual = sha256_file(master)
        if expected:
            verdict = 'verified' if actual == expected else 'MISMATCH'
            line = (f"Master films/part{n}.mp4 {size} bytes SHA-256 {actual} {verdict}"
                    f" ({source})")
        else:
            line = f"Master films/part{n}.mp4 {size} bytes SHA-256 {actual} unverified"
        summary.append(line)
        details['master'] = {'path': str(master), 'bytes': size, 'sha256': actual,
                             'expected': expected, 'verified': expected == actual if expected else None,
                             'source': source}
        details['checks'] = {'path': str(delivery), 'present': delivery.is_file()}
    elif stage == 'releasing':
        summary.append(recovery.sentence(state['now']))
    elif stage == 'candidate-ready':
        size = candidate.stat().st_size
        sha = state['candidate_sha']
        summary.append(f"Candidate episodes/part{n}/candidate.mp4 {size} bytes SHA-256 {sha}")
        summary.append(f"Sidecar episodes/part{n}/candidate.sha256 verifies; waiting for SHA approval")
        details['candidate'] = {'path': str(candidate), 'bytes': size, 'sha256': sha,
                                'sidecar_ok': True}
    elif stage == 'building':
        for pid, cmd in procs[:2]:
            summary.append(f"Building pid {pid}: {cmd[:140]}")
        details['processes'] = [{'pid': pid, 'cmd': cmd[:160]} for pid, cmd in procs]
    elif stage == 'in-production':
        count = sum(1 for _ in state['part_dir'].glob('**/*.py'))
        tail = 'candidate exists; checks or iteration in progress' if candidate.is_file() else 'no candidate yet'
        summary.append(f"episodes/part{n}/ has code ({count} Python files); {tail}")
        details['part'] = {'path': str(state['part_dir'])}
    else:
        summary.append(state['now']['why'])

    if candidate.is_file() and stage not in ('released', 'candidate-ready', 'releasing'):
        size = candidate.stat().st_size
        sha = state['candidate_sha']
        summary.append(
            f"Candidate episodes/part{n}/candidate.mp4 {size} bytes SHA-256 {sha}"
            f" sidecar {'ok' if state['candidate_ok'] else 'missing/mismatch'}")
        details['candidate'] = {'path': str(candidate), 'bytes': size,
                                'sha256': sha, 'sidecar_ok': state['candidate_ok']}

    target = candidate if candidate.is_file() else (master if master.is_file() else None)
    if target is not None:
        info = _ffprobe_info(target, ctx.cfg)
        if info and (info.get('frames') is not None or info.get('duration') is not None):
            bits = []
            if info.get('frames') is not None:
                bits.append(f"{info['frames']} frames")
            if info.get('duration') is not None:
                bits.append(f"{info['duration']:.3f} s")
            summary.append(f"Media {target.relative_to(project)}: " + ', '.join(bits))
            details['media'] = {'path': str(target), **info}

    if procs and stage != 'building':
        summary.append('Running: ' + ', '.join(f"pid {pid} {cmd[:100]}" for pid, cmd in procs[:2]))
        details['processes'] = [{'pid': pid, 'cmd': cmd[:160]} for pid, cmd in procs]

    if agent:
        summary.append(
            f"Agent {agent['sid'][:8]} {agent['age']} turns {agent['turns']} "
            f"calls {agent['calls']} input {agent['input_M']}M compactions "
            f"{agent['compactions']} waiting={'yes' if agent['complete'] else 'no'}")
        for line in (agent.get('assistant_lines') or [])[-3:]:
            summary.append(f"  say: {line[:160]}")
        if agent.get('last_tool_call'):
            summary.append(f"  last tool: {agent['last_tool_call'][:120]}")
        details['agent'] = {
            'session': agent['sid'], 'thread_name': agent.get('thread_name', ''),
            'age': agent['age'], 'turns': agent['turns'], 'calls': agent['calls'],
            'input_M': agent['input_M'], 'compactions': agent['compactions'],
            'waiting': agent['complete'], 'last_event': agent.get('last_event'),
            'assistant_lines': agent.get('assistant_lines', []),
            'last_tool_call': agent.get('last_tool_call', ''),
        }
    else:
        summary.append('Agent none found')

    job = state['now']['job']
    if job and stage != 'released':
        live = progress.describe(progress.look(project, job)) if job['state'] == 'running' and job['log'] else ''
        summary.append('Last job • ' + jobs.describe(job) + (f', {live}' if live else '')
                       + (f" • log {job['log']}" if job['log'] else ''))
        details['job'] = job
    waiting, next_hint = _next(n, project, state, _last_verify(n, ctx, job))
    if waiting:
        summary.append(_pause(waiting, next_hint).capitalize())
    summary.append('NEXT ' + next_hint)
    details.update(next_hint=next_hint, waiting=waiting, contract=state['now']['contract'])
    summary = summary[:int(ctx.cfg['limits']['status_lines']) - 1]
    result = Result(cmd=NAME, episode=n, summary=summary, next=[next_hint],
                    data={'stage': stage, **details}, max_lines=ctx.cfg['limits']['status_lines'])
    return result


def _job_hint(n, job):
    """NEXT while a corner job or corner-release holds the episode lock."""
    if job['kind'] == 'release':
        return f'wait: {job["command"]}'
    return f'wait: rerun {job["command"]} to attach, or corner status {n} --brief'


def _last_verify(n, ctx, job):
    """The newest round of checks, from corner verify or from a build that checks its movie. One that never finished
    and that nothing is running any more was cut off. While a job runs, only the round it began itself counts."""
    found = [(p, kind) for folder, name in ((Layout(ctx.project_root).checks/'cli', ''),
                                            (Path(ctx.cfg['limits']['log_dir']), f'part{n}-'))
             for kind in ('verify', 'build', 'prepare') for p in folder.glob(f'{name}{kind}-*.json')]
    if not found:
        return None
    newest, kind = max(found, key=lambda row: row[0].stat().st_mtime)
    live = bool(job and job['state'] == 'running')
    if live and newest.stat().st_mtime < job['at']:
        return None
    try:
        report = json.loads(newest.read_text())
    except (OSError, ValueError):
        return None
    steps = report.get('steps', [])
    out = {'kind': kind, 'result': report.get('result') or ('running' if live else 'cut off'), 'state': report.get('state'),
           'development': bool(report.get('changed')), 'reused': report.get('reused', 0),
           'passed': report.get('passed'), 'total': report.get('total'),
           'age': _age_text(newest.stat().st_mtime), 'report': str(newest)}
    failed = report.get('failed')
    if failed:
        out['failed'] = f"{failed.get('group')}/{failed.get('name')}"
    running = next((s for s in steps if s.get('status') == 'running'), None)
    if running:
        done = sum(1 for s in steps if s.get('status') in ('pass', 'skip'))
        out['progress'] = f"{done}/{report.get('total')} {running['group']}/{running['name']}"
    return out


def _brief(n, ctx, state):
    project = ctx.project_root
    stage = state['stage']
    data = {'stage': stage, 'brief': True}
    head = [f"Part {n}", stage]
    master = state['master']
    if stage == 'released' and master.is_file():
        expected, _source = expected_master_sha(project, n)
        actual = sha256_file(master)
        verdict = 'verified' if expected and actual == expected else ('MISMATCH' if expected else 'unverified')
        head.append(f"master {actual[:12]} {verdict}")
        data['master'] = {'sha256': actual, 'verified': verdict == 'verified'}
    elif state['candidate'].is_file():
        sha = state['candidate_sha'] or ''
        head.append(f"candidate {sha[:12]} sidecar {'ok' if state['candidate_ok'] else 'mismatch'}")
        data['candidate'] = {'sha256': sha, 'sidecar_ok': state['candidate_ok']}
    else:
        head.append('no candidate')
    if stage == 'releasing':
        try:
            steps = (json.loads((state['out_part'] / 'checks/release' / 'state.json').read_text())
                     .get('steps') or {})
            order = releaselib.load(ctx.cfg).steps_order
            pending = next((s for s in order if (steps.get(s) or {}).get('status') != 'ok'), None)
            if pending:
                head.append(f"next step {pending}")
                data['next_step'] = pending
        except (OSError, ValueError, CornerError):
            pass
    activity = []
    job = state['now']['job']
    running = recovery.running(state['now'])
    verify = _last_verify(n, ctx, job)
    if job and stage != 'released':
        data['job'] = job
    if running:
        name = 'release' if job['kind'] == 'release' else job['command'].removeprefix('corner ')
        if job['kind'] != 'release':
            data['progress'] = progress.look(project, job)
        activity.append(f'{name} is running' + (': ' + progress.describe(data['progress']) if 'progress' in data else ''))
    elif job and stage != 'released' and job['state'] in ('failed', 'cut off', 'stopped') and job['kind'] != 'verify':
        activity.append(f"{jobs.describe(job)}, log {job['log']}")
    if verify and verify['result'] != 'running':
        text = f"{'verify' if verify['kind'] == 'verify' else verify['kind'] + ' checks'} {verify['result']}"
        if verify['development']:
            text += f" (development, {verify['reused']} reused)"
        if verify.get('failed') or verify['result'] == 'cut off' and verify.get('progress'):
            text += f" at {verify.get('failed') or verify['progress']}"
        activity.append(text + f" {verify['age']}")
    if verify:
        data['verify'] = verify
    agent = state['agent']
    if agent:
        activity.append(f"agent {agent['sid'][:8]} {'waiting' if agent['complete'] else 'working'}, "
                        f"last activity {agent['age']}, {agent['calls']} calls")
        data['agent'] = {'session': agent['sid'], 'waiting': agent['complete'],
                         'age': agent['age'], 'calls': agent['calls']}
    waiting, next_hint = _next(n, project, state, verify)
    data.update(next_hint=next_hint, waiting=waiting, contract=state['now']['contract'])
    if waiting:
        activity.insert(0, _pause(waiting, next_hint))
    summary = [' • '.join(head)]
    if activity:
        summary.append(' • '.join(activity))
    summary.append('NEXT ' + next_hint)
    return Result(cmd=NAME, episode=n, summary=summary, next=[next_hint], data=data)


def _notes(text, sha):
    """(what the notes are about, the notes): those on this movie, or the latest and which movie they meant."""
    rows = [(name, words) for name, words in packet.sections(text) if words]
    ours = '\n'.join(words for name, words in rows if sha and name == sha)
    if ours:
        return 'Notes on this movie', ours
    name, words = rows[-1] if rows else ('', 'nobody has written anything yet')
    return f'No notes on this movie yet. The latest are about {name[:12]}' if name else 'Notes that name no movie', words


def _requirements(part):
    """The original decisions and their references, without silently clipping long lines."""
    try:
        film = briefs.split(contracts.read(part/'PROMPT.md').decode(), 'the brief')[1]
    except (OSError, UnicodeError, CornerError):
        return {}
    sections = briefs.sections(film)
    return {name.lower(): sections.get(name, '').splitlines() for name in ('Story', 'Fixed', 'References')}


def _since(root, n):
    """(the newest movie on record, the filmmaker's own files that changed after it), or None before there is one."""
    layout = Layout(root)
    movies = [(datetime.fromisoformat(row['ended']).timestamp(), 'candidate', row['commit'])
              for row in attempts.rounds(layout) if row.get('movie') and row.get('commit')]
    try:
        for line in repository.git(root, 'for-each-ref', '--format=%(committerdate:unix) %(refname:lstrip=3) %(objectname)',
                                   *(f'refs/corner/part{n}/{step}' for step in ('candidate', 'workprint'))).splitlines():
            when, step, commit = line.split()
            movies.append((int(when), step, commit))
        if not movies:
            return None
        _, name, newest = max(movies)
        names = [*repository.git(root, 'diff', '--name-only', '--relative', newest, '--', layout.relative).splitlines(),
                 *repository.git(root, 'ls-files', '-o', '--exclude-standard', '--', layout.relative).splitlines()]
    except CornerError:
        return None
    own = sorted({path.removeprefix(layout.relative + '/') for path in names})
    made = repository.GENERATED | {'.recovery.json'}
    return name, [path for path in own if path not in made and not path.endswith('.partial.mp4')]


def _warnings(root):
    """What the last complete round of checks passed with, but did not like."""
    for full in (True, False):
        try:
            return json.loads(production.receipt(root, full).read_bytes())['warnings']
        except (OSError, ValueError, KeyError, TypeError):
            continue
    return []


def resume_lines(root, n, part, now, sha, brief):
    """Build the same episode-local context for a status request or a fresh revision chat."""
    if not part.is_dir() or part.resolve() != part:
        return [], {}
    names = ('PROMPT.md', 'EPISODE.md', 'SCRIPT.md', 'voices.json', 'approved.json', 'cues.json', 'staging.py',
             'blocking.py', 'mix.py', 'craft.py', 'prepared.json', 'work/early/night/workprint.mp4',
             'candidate.mp4', 'checks/review-packet.md', 'checks/review-notes.txt')
    files = [s for s in names if (part/s).is_file() and (part/s).resolve() == part/s]
    requirements = _requirements(part)
    info = dict(folder=str(part), files=files, candidate_sha256=sha, fixed=[], references=[])
    info.update(requirements)
    lines = [str(part) + ' • ' + ', '.join(files)]
    if sha:
        lines.append(f"Candidate SHA-256 • {sha}")
    if not brief and (part/'contract.toml').is_file() and part.parent == root/'episodes':
        lines.append(f'Live map • python3 -B repo_map.py {n}')
    if not requirements:
        lines.append('No readable brief here. Recover the owner’s decisions before changing the film.')
    for title, entries in [('Story', requirements.get('story')),
                           ('Fixed in the brief • later owner notes take precedence', requirements.get('fixed')),
                           ('References in the brief', requirements.get('references'))]:
        if entries:
            lines.append(title)
            if title == 'Story':
                entries = [' '.join(entries)]
            if len(entries) > 16 or sum(map(len, entries)) > 3200:
                lines.append(f'  See PROMPT.md or --json for all {len(entries)} lines')
            else:
                lines.extend(entries)
    board = {}
    dialogue = None
    paths = [] if brief else [part/'performance.json', part/'shots.json', part/'checks/audio-review.json']
    for path in paths:
        if not path.is_file() or path.resolve() != path:
            continue
        try:
            data = json.loads(path.read_bytes())
            if path.name == 'performance.json':
                info['lines'] = [[e['id'], e['speaker'], e['start'], e['end'], e['text']] for e in data]
                dialogue = len(lines)
                lines += ['Lines as locked • ID, speaker, first and last frame'] + [
                    f'  {key} {who} {a}-{b - 1} {text}' for key, who, a, b, text in info['lines']]
            elif path.name == 'shots.json':
                board = data
                info['shots'] = [s['id'] for s in data['shots']]
                lines.append('Shots • ' + ', '.join(f"{s['id']} {s['start']}-{s['end'] - 1}" for s in data['shots']))
            elif sha and data['sha256'] == sha:
                rows = flagged(data, board['frames'])
                info['inspect'] = [row['id'] for row in rows]
                if rows:
                    lines.append(f'corner review {n} --speech --listen • ' + ', '.join(map(because, rows))[:200])
        except (ValueError, KeyError, TypeError, OSError, CornerError):
            lines.append(f'Unreadable {path.name}')
    if now['approved']:
        info['approved'] = now['approved']
        lines.append(f'Approved by the owner • {now["approved"]}')
    if part == Layout(root).next:
        since = _since(root, n)
        if since:
            info['changed'] = since[1]
            lines.append(f'Changed since the last {since[0]} • ' + (', '.join(since[1])[:400] or 'nothing'))
        info['warnings'] = _warnings(root)
        lines += [f"Open warning • {w['check']}: {w['message']}"[:300] for w in info['warnings'][:6]]
        if len(info['warnings']) > 6:
            lines.append(f"{len(info['warnings']) - 6} more warnings in --json")
        rounds = attempts.rounds(Layout(root))
        if rounds:
            info['rounds'] = len(rounds)
            lines.append(f'On record • {attempts.count(len(rounds))}, corner evidence {n} --history lists them')
    if 'checks/review-notes.txt' in files:
        about, text = _notes((part/'checks/review-notes.txt').read_text(errors='replace'), sha)
        info['notes_tail'] = ' '.join(text[-1200:].split())
        if len(text) > 1200:
            about += ' (last 1200 characters)'
        lines.append(f'{about} • {info["notes_tail"]}')
    if dialogue is not None and len(lines) + 4 >= RESUME_LINES:
        # Keep the recent changes, warnings, notes and NEXT even with a long script.
        lines[dialogue:dialogue + 1 + len(info['lines'])] = ['Locked dialogue and frames in --json']
    return lines, info


def run(args, ctx):
    n = episode_to_analyse(ctx.project_root, args.episode)
    with_agent = not (args.resume and args.brief)
    state = _detect(n, ctx, with_agent=with_agent)
    if args.watch and args.watch > 0:
        start = time.monotonic()

        def moment():
            job = state['now']['job'] or {}
            return state['stage'], job.get('state'), job.get('waiting_for'), list(job.get('stages') or ())

        first = moment()
        while time.monotonic() - start < args.watch and moment() == first:
            time.sleep(min(2.0, max(0.1, args.watch - (time.monotonic() - start))))
            state = _detect(n, ctx, with_agent=with_agent)
    result = _brief(n, ctx, state) if args.brief or args.resume else _render(n, ctx, state)
    if args.resume:
        lines, info = resume_lines(ctx.project_root, n, state['part_dir'], state['now'], state['candidate_sha'], args.brief)
        result.summary[-1:-1] = lines
        result.data['resume'] = info
        result.max_lines = RESUME_LINES
    proc = subprocess.run(['git','for-each-ref','--format=%(refname:short) %(objectname)',
                           f'refs/corner/part{n}/'],cwd=ctx.project_root,capture_output=True,text=True)
    if proc.returncode==0 and proc.stdout.strip():
        result.data['local_milestones'] = proc.stdout.splitlines()
        result.summary.insert(1,'Local milestones • '+', '.join(x.split()[0].split('/')[-1] for x in proc.stdout.splitlines()))
    return result
