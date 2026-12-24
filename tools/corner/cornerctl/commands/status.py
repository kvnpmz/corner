"""status command: read-only episode stage and live agent digest."""

from ..config import Layout

import json
import os
import re
import shlex
import shutil
import subprocess
import time
from pathlib import Path

from .. import releaselib, series
from ..contract import Result
from ..dialogue import because, flagged
from ..errors import CornerError
from ..sources import codex
from ..util import SHA_RE, human_bytes, sha256_file, sidecar_parts

NAME = 'status'
HELP = 'stage, SHA and agent digest; --brief'
EXAMPLES = [
    ('corner status 14', 'stage, candidate SHA, master check, agent digest'),
    ('corner status 14 --brief', 'three lines: stage and SHA, job/verify/agent, NEXT'),
    ('corner status 14 --resume', 'slot files, shot IDs, dialogue flags and recent review notes'),
    ('corner status --brief --json', 'the only slot, or the newest film, as one small JSON object'),
    ('corner status 14 --brief --watch 120', 'wait in-process until the stage changes'),
]

SHA_IN_CARD = re.compile(r'SHA-256[^0-9a-fA-F]{0,20}([0-9a-fA-F]{64})')
BUILD_RE = re.compile(r'(?:next|episodes/part(\d+))/(?:build[.]sh|run|play[.]py|print[.]py|work/iterate)')


def add_arguments(parser):
    parser.add_argument('episode', nargs='?', type=int, default=None,
                        help='episode number (default: the only slot, or the newest film)')
    parser.add_argument('--watch', type=float, default=0,
                        help='poll in-process for at most SECS until stage changes')
    parser.add_argument('--brief', action='store_true',
                        help='three-line digest: stage and SHA, job/verify/agent, NEXT')
    parser.add_argument('--resume', action='store_true',
                        help='extend the digest with local context after a restart')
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
    if ts is None:
        return 'unknown'
    delta = max(0, time.time() - float(ts))
    if delta < 120:
        return f'{int(delta)}s ago'
    if delta < 7200:
        return f'{int(delta // 60)}m ago'
    return f'{int(delta // 3600)}h ago'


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


def _detect(n, ctx):
    project = ctx.project_root
    layout = Layout(project)
    active = layout.number() == n
    out_part = part_dir = layout.next if active or layout.next.is_dir() else layout.archived(n)
    master = layout.film(n)
    delivery = layout.record(n)
    candidate = out_part / 'candidate.mp4'
    sidecar = out_part / 'candidate.sha256'

    agent, agent_label = _agent_for(n, ctx.cfg)
    procs = _processes_for(n, project)

    sidecar_sha, _rel = sidecar_parts(sidecar) if sidecar.is_file() else (None, None)
    candidate_ok = False
    candidate_sha = None
    if candidate.is_file():
        real = sha256_file(candidate)
        candidate_sha = real
        candidate_ok = bool(sidecar_sha and sidecar_sha == real)

    if master.exists():
        from ..durable import complete
        from ..errors import RefusedError
        try:
            complete(layout,n)
            stage = 'released'
        except (OSError,ValueError,KeyError,RefusedError):
            stage = 'releasing'
    elif active and (layout.release / 'state.json').exists():
        stage = 'releasing'
    elif candidate_ok and (agent is None or agent.get('complete')):
        stage = 'candidate-ready'
        if layout.card.is_file():
            from ..production import proof, RefusedError
            try:
                proof(project)
            except RefusedError:
                stage = 'in-production'
    elif procs:
        stage = 'building'
    elif part_dir.is_dir() and any(part_dir.glob('*.py')):
        stage = 'in-production'
    elif (part_dir / 'PROMPT.md').is_file():
        stage = 'planned'
    else:
        stage = 'not-started'

    return {
        'stage': stage, 'agent': agent, 'agent_label': agent_label,
        'procs': procs, 'master': master, 'delivery': delivery,
        'candidate': candidate, 'candidate_ok': candidate_ok,
        'candidate_sha': candidate_sha, 'sidecar_sha': sidecar_sha,
        'out_part': out_part, 'part_dir': part_dir,
    }


def _next_hint(n, project, stage, verify=None):
    if verify and verify.get('development') and stage not in ('released','releasing'):
        if verify.get('result')=='fail':
            return f'fix the verify failure: corner verify {n} --changed'
        if Layout(project).candidate.is_file():
            return f'run fresh candidate checks: corner verify {n}'
    if stage in ('candidate-ready', 'in-production'):
        from ..production import next_step
        return next_step(project, n)
    if verify and verify.get('development') and stage not in ('released', 'releasing'):
        if verify.get('result') == 'fail':
            return f'fix the verify failure: corner verify {n} --changed'
        if stage == 'candidate-ready':
            return f'run fresh candidate checks: corner verify {n}'
        if stage == 'in-production':
            return f'before rendering: corner verify {n} --only standard,episode'
    hints = {
        'releasing': f"watch the release: corner status {n}; or corner release {n} --sha <sha>",
        'candidate-ready': f"review episodes/part{n}/candidate.mp4, then corner prompt release {n} --sha <sha>",
        'building': f"wait: rerun the build command or corner status {n}",
        'in-production': f"render the candidate: corner build {n} candidate",
        'planned': f"start production: corner prompt produce {n}",
        'not-started': f"plan the episode: corner prompt plan {n}",
    }
    if stage == 'released':
        others = [k for k in series.live(project) if k != n]
        return ('already released; in progress: ' + ', '.join(f'corner status {k}' for k in others[:4]) if others else
                'already released; nothing is waiting. The owner names the next part')
    return hints.get(stage, f"corner status {n}")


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
        summary.append(f"Release in progress for Part {n}")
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
    elif stage == 'planned':
        summary.append(f"episodes/part{n}/PROMPT.md present; no code yet")
    else:
        summary.append(f"no episodes/part{n}/ code or PROMPT.md yet")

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

    job = _job_state(n, ctx)
    next_hint = _job_hint(n, job) if job else _next_hint(n, project, stage, _last_verify(n, ctx))
    summary.append('NEXT ' + next_hint)
    details['next_hint'] = next_hint
    summary = summary[:int(ctx.cfg['limits']['status_lines']) - 1]
    result = Result(cmd=NAME, episode=n, summary=summary, next=[next_hint],
                    data={'stage': stage, **details}, max_lines=ctx.cfg['limits']['status_lines'])
    return result


def _job_state(n, ctx):
    """The corner job or release holding the episode lock, if any."""
    from ..runner import MOVIE_ENTRY, _holder_pid, _lock_held, _read_json
    lock_dir = Path(ctx.cfg['limits']['lock_dir'])
    lock = lock_dir / f'part{n}.lock'
    if not (lock.is_file() and _lock_held(lock)):
        return None
    info = {'state': 'running', 'pid': _holder_pid(lock), 'kind': 'release'}
    job = _read_json(lock_dir / f'part{n}.job.json')
    if job and int(job.get('episode', -1)) == n and job.get('status') == 'running':
        started = float(job.get('started') or time.time())
        info.update(kind=job.get('kind'), mode=job.get('mode') or '',
                    secs=int(time.time() - started), log=job.get('log'))
        info['command']=job.get('command')
    return info


def _job_hint(n, job):
    """NEXT while a corner job or corner-release holds the episode lock."""
    kind = job.get('kind') or 'release'
    mode = job.get('mode') or ''
    from ..jobs import resume
    if kind=='release':
        return f'wait: corner release {n} --status'
    command=resume(kind,n,mode,job.get('command'))
    return f'wait: rerun {command} to attach, or corner status {n} --brief'


def _last_verify(n, ctx):
    places = [Layout(ctx.project_root).checks / 'cli',
              Path(ctx.cfg['limits']['log_dir'])]
    found = []
    for place in places:
        pattern = 'verify-*.json' if place.name == 'cli' else f'part{n}-verify-*.json'
        found += [p for p in place.glob(pattern) if p.is_file()] if place.is_dir() else []
    if not found:
        return None
    newest = max(found, key=lambda p: p.stat().st_mtime)
    try:
        report = json.loads(newest.read_text())
    except (OSError, ValueError):
        return None
    steps = report.get('steps', [])
    out = {'result': report.get('result') or 'running', 'state': report.get('state'),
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
    job = _job_state(n, ctx)
    verify = _last_verify(n, ctx)
    if job:
        text = f"job {job['kind']}{(' ' + job['mode']) if job.get('mode') else ''} running"
        if job.get('secs') is not None:
            text += f" {job['secs']}s"
        if job['kind'] == 'verify' and verify and verify.get('progress'):
            text += f" ({verify['progress']})"
        activity.append(text)
        data['job'] = job
    if verify and not (job and job['kind'] == 'verify'):
        text = f"verify {verify['result']}"
        if verify['development']:
            text += f" (development, {verify['reused']} reused)"
        if verify.get('failed'):
            text += f" at {verify['failed']}"
        activity.append(text + f" {verify['age']}")
    if verify:
        data['verify'] = verify
    agent = state['agent']
    if agent:
        activity.append(f"agent {agent['sid'][:8]} {'waiting' if agent['complete'] else 'working'}, "
                        f"last activity {agent['age']}, {agent['calls']} calls")
        data['agent'] = {'session': agent['sid'], 'waiting': agent['complete'],
                         'age': agent['age'], 'calls': agent['calls']}
    next_hint = _next_hint(n, project, stage, verify)
    if job:
        next_hint = _job_hint(n, job)
    elif verify and not verify['development'] and verify.get('result') == 'fail' and stage != 'released' :
        next_hint = f"fix the verify failure: corner verify {n}"
    data['next_hint'] = next_hint
    summary = [' • '.join(head)]
    if activity:
        summary.append(' • '.join(activity))
    summary.append('NEXT ' + next_hint)
    return Result(cmd=NAME, episode=n, summary=summary, next=[next_hint], data=data)


def _resume(result, state, root, n):
    part = state['part_dir']
    if not part.is_dir() or part.resolve() != part:
        return
    names = ('PROMPT.md', 'SCRIPT.md', 'voices.json', 'approved.json', 'cues.json', 'staging.py',
             'blocking.py', 'mix.py', 'craft.py', 'prepared.json', 'work/early/night/workprint.mp4',
             'checks/review-notes.txt')
    files = [s for s in names if (part/s).is_file() and (part/s).resolve() == part/s]
    info = dict(folder=str(part), files=files)
    lines = [str(part) + ' • ' + ', '.join(files)]
    if (part/'contract.toml').is_file() and part.parent == root/'episodes':
        lines.append(f'Live map • python3 -B repo_map.py {n}')
    board = {}
    for path in (part/'shots.json', part/'checks/audio-review.json'):
        if not path.is_file() or path.resolve() != path:
            continue
        try:
            data = json.loads(path.read_bytes())
            if path.name == 'shots.json':
                board = data
                info['shots'] = [s['id'] for s in data['shots']]
                lines.append('Shots • ' + ', '.join(info['shots'])[:240])
            elif state['candidate_sha'] and data['sha256'] == state['candidate_sha']:
                rows = flagged(data, board['frames'])
                info['inspect'] = [row['id'] for row in rows]
                if rows:
                    lines.append(f'corner review {n} --speech --listen • ' + ', '.join(map(because, rows))[:200])
        except (ValueError, KeyError, TypeError, OSError, CornerError):
            lines.append(f'Unreadable {path.name}')
    if 'checks/review-notes.txt' in files:
        with (part/'checks/review-notes.txt').open('rb') as stream:
            stream.seek(max(0, stream.seek(0, os.SEEK_END)-1200))
            notes = stream.read().decode(errors='replace')
        info['notes_tail'] = ' '.join(notes.split())
        lines.append('Recent notes (historical) • ' + info['notes_tail'])
    result.summary[-1:-1] = lines
    result.data['resume'] = info


def run(args, ctx):
    n = episode_to_analyse(ctx.project_root, args.episode)
    state = _detect(n, ctx)
    if args.watch and args.watch > 0:
        start = time.monotonic()
        first_stage = state['stage']
        while time.monotonic() - start < args.watch:
            if state['stage'] != first_stage:
                break
            time.sleep(min(2.0, max(0.1, args.watch - (time.monotonic() - start))))
            state = _detect(n, ctx)
    result = _brief(n, ctx, state) if args.brief or args.resume else _render(n, ctx, state)
    if args.resume:
        _resume(result, state, ctx.project_root, n)
    proc = subprocess.run(['git','for-each-ref','--format=%(refname:short) %(objectname)',
                           f'refs/corner/part{n}/'],cwd=ctx.project_root,capture_output=True,text=True)
    if proc.returncode==0 and proc.stdout.strip():
        result.data['local_milestones'] = proc.stdout.splitlines()
        result.summary.insert(1,'Local milestones • '+', '.join(x.split()[0].split('/')[-1] for x in proc.stdout.splitlines()))
    return result
