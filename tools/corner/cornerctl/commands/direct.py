"""Bounded queries, stills and measurements run beside a build. Writers and movies use the episode job lock."""
import json
import os
import re
import subprocess
import time
from textwrap import shorten

from .. import ownstage, resources, telemetry
from ..config import Layout, TOOL_ROOT
from ..contract import Result
from ..errors import FailError, RefusedError, UsageError
from ..looks import MOST
from ..job import _append_event
from ..production import wiring
from ..runner import MOVIE_ENTRY, _build_env, _log_location, await_audition, run_job_command
from ..series import insist_unapproved
from ..util import iso_utc

NAME = 'direct'
HELP = 'check, measure and preview a scene'
EXAMPLES = [
    ('corner direct 19 takes --timing', 'draft line spans from picks, take zero where undecided'),
    ('corner direct 19 take hook', 'inspect individual alternatives and clip paths'),
    ('corner direct actions', 'looks, moods, hands, props, walks and gestures, with their settings'),
    ('corner direct 18 shot wide', 'cast, lines and actions, or corner direct 18 actor M for one actor'),
    ('corner direct 18 compile', 'write performance and edit from locked takes'),
    ('corner direct 18 preview reply', 'shot with audio, or corner direct 18 rehearse reply --motion for jumps'),
    ('corner direct 18 rehearse table --captions', 'sample captions and both sides of the cuts'),
    ("""corner direct 18 rehearse 60 --try 'reach={"grip":"pinch"}' --contacts""", 'compare holds, add --draft before lock'),
    ('corner direct 18 eyes reply,table', 'sample encoded eye colour on named shots before a candidate'),
    ('corner direct 18 where 14,55 --on M,cup', 'eyes, gaze, hands and props in metres and pixels'),
    ('corner direct 18 trial 120:240', 'eyelines, faces, contacts and craft.check, all at once'),
    ('corner direct 18 levels hook,120:150', 'each stem under a line or span'),
]
SPEC = re.compile(r'[A-Za-z_0-9:,-]+')
ID = re.compile(r'[A-Za-z_][A-Za-z_0-9-]*')
OPTIONS = dict(rehearse=('crop', 'wide', 'lens', 'captions', 'try', 'draft', 'contacts', 'motion'), where=('on', 'at', 'bone'), takes=('timing',))
STALE = 'The files changed since the last prep, so this shows them as they are now'


def add_arguments(parser):
    parser.add_argument('episode', nargs='?', type=int)
    parser.add_argument('verb', choices=('actions', 'takes', 'take', 'check', 'shot', 'actor', 'compile', 'preview',
                                         'rehearse', 'eyes', 'where', 'trial', 'levels'))
    parser.add_argument('target', nargs='?', metavar='ID', help='an ID, or frames, START:END[:STEP] ranges and IDs')
    parser.add_argument('--crop', metavar='X,Y,W,H', help='rehearse: a region at full size')
    parser.add_argument('--captions', action='store_true', help='rehearse: sample captions and cuts in named shots')
    parser.add_argument('--timing', action='store_true', help='takes: project the dialogue clock before approval')
    parser.add_argument('--wide', action='store_true', help='rehearse: up to 1440x2560 for fine detail')
    parser.add_argument('--lens', action='append', metavar='X,Y,Z,X,Y,Z,FOV', help='rehearse: try a camera, repeat for more')
    parser.add_argument('--try', action='append', metavar='ID=JSON', help='rehearse: vary cue or props.NAME settings, repeat for alternatives')
    parser.add_argument('--draft', action='store_true', help='rehearse: use audition picks, take zero if undecided')
    parser.add_argument('--contacts', action='store_true', help='rehearse: measure raw mesh overlaps in mm')
    parser.add_argument('--motion', action='store_true', help='rehearse: scan adjacent frames of one short shot or range')
    parser.add_argument('--on', metavar='ID,...', help='where: these actors and props, also off screen')
    parser.add_argument('--at', action='append', metavar='X,Y,Z', help='where: a point to find and to look at')
    parser.add_argument('--bone', metavar='NAME,...', help='where: more joints, such as foot.L')
    parser.add_argument('--wait', type=int)
    parser.add_argument('--detach', action='store_true')
    parser.add_argument('--dry-run', action='store_true')
    return parser


def query(ctx, cmd, engine):
    root = ctx.project_root
    paths = [TOOL_ROOT, engine, Layout(root).next, root]
    env = dict(_build_env(ctx.cfg), CORNER_SLOT=Layout(root).relative, PYTHONPATH=os.pathsep.join(map(str, paths)), CORNER_ENGINE=str(engine),
               OPENBLAS_NUM_THREADS='1', PYTHONDONTWRITEBYTECODE='1', MESA_SHADER_CACHE_DISABLE='true',
               PYTHONHASHSEED='0')
    for name in ('PYTHONOPTIMIZE', 'ROUGH', 'SILENT', 'LIGHT', 'PALE', 'OLD_CAST', 'LABEL'):
        env.pop(name, None)
    proc = subprocess.run([ctx.cfg['project']['venv_python'], '-B', '-P', *cmd],
                          cwd=root, env=env, capture_output=True, text=True, timeout=120)
    if proc.returncode:
        error = (proc.stderr or proc.stdout or f'check {Layout(root).relative}/cues.json').strip().splitlines()
        raise FailError(error[-1][:300], next_hint='corner help direct')
    return json.loads(proc.stdout.strip().splitlines()[-1])


def beside(ctx, layout, module, *args):
    """Run one of the film's own tools without its lock, and return the answer it prints last."""
    mode = ('eyes' if '--eyes' in args else 'rehearse') if module == 'previews' else args[0]
    decision = resources.plan(ctx.cfg['limits'])
    env = _build_env(ctx.cfg, decision)
    if mode not in ('rehearse', 'eyes', 'trial', 'where', 'levels'):
        return _read(layout, module, args, env)

    n = layout.number()
    path = _log_location(layout.root, n, NAME, ctx.cfg)[2]
    measurement = telemetry.request(decision)
    env['CORNER_RUN_ID'] = ctx.run_id = measurement['id']
    started = time.monotonic()
    result = 'fail'
    try:
        answer = _read(layout, module, args, env)
        result = 'fail' if mode == 'trial' and answer['failed'] else 'ok'
        return answer
    finally:
        measurement.update(telemetry.durations(started, started, started, time.monotonic()),
                           admitted=measurement['requested'], work_started=measurement['requested'],
                           completed=time.time(), synchronous=True, activity=telemetry.collect(env, finish=True))
        _append_event(path, dict(ts=iso_utc(measurement['completed']), cmd=NAME, ep=n, mode=mode,
                                 secs=measurement['total_seconds'], result=result, resources=measurement))


def _read(layout, module, args, env):
    proc = subprocess.run(['sh', f'{layout.relative}/run', '-m', f'cornerctl.{module}', *args],
                          cwd=layout.root, env=env, capture_output=True, text=True, timeout=240)
    if proc.returncode:
        text = [line for line in (proc.stderr or proc.stdout or 'no reason given').splitlines() if line.strip()]
        raise (UsageError if proc.returncode == 2 else FailError)(text[-1][:400], next_hint='corner help direct')
    return json.loads(proc.stdout.strip().splitlines()[-1])


def movie_command(mode, *args):
    """Movie selection belongs to Corner, independent of the episode's render script."""
    return [*MOVIE_ENTRY, mode, *args]


def run(args, ctx):
    n, mode, key = args.episode, args.verb, args.target
    if mode in VIEWS:
        if mode == 'eyes' and not all(ID.fullmatch(s) for s in (key or '').split(',')):
            raise UsageError('choose shot IDs, for example reply,table')
        if not SPEC.fullmatch(key or '') and (key or mode in ('rehearse', 'where')):
            raise UsageError('name frames, START:END[:STEP] ranges or IDs, such as 0,14,40:80:10,table')
    elif bool(key) != (mode in ('actor', 'shot', 'preview', 'take')) or (key and not ID.fullmatch(key)):
        raise UsageError('supply one ID for shot, actor, take or preview only')
    given = {name for names in OPTIONS.values() for name in names if getattr(args, name)}
    if given - set(OPTIONS.get(mode, ())):
        raise UsageError(f"--{sorted(given - set(OPTIONS.get(mode, ())))[0]} does not go with {mode}")
    if mode == 'actions':
        engine = ctx.project_root / 'engine'
        if not (engine / 'directions.py').is_file():
            engine = TOOL_ROOT.parents[1] / 'corner/engine'
        cues = query(ctx, ['-c', 'import directions,json; print(json.dumps(directions.catalog()))'], engine)
        from ..catalog import holds
        examples = list(holds(engine.parent))
        gestures = cues.pop('gestures')
        lines = [' • '.join([f"{k}: {' '.join(row.pop('settings'))}", *(f"{name}: {', '.join(names)}" for name, names in row.items())])
                 for k, row in json.loads(json.dumps(cues)).items()]
        lines += [f"{k}: {','.join(row['controls'])} rise={row['rise']} fall={row['fall']}" for k, row in gestures.items()]
        lines.extend(['phrase: custom keys', 'camera: cut, ease, linear, python • at + over or until within the shot • with THING fixes it there, follow THING goes along',
                      'Rise from a chair • ["up","G","place","moment.bell",{"stand":true,"over":30}] • use sit to settle'])
        if examples:
            lines.extend([e.line for e in examples[:2]])
            lines.append('corner help holds • pocket, handoff, lid, carry • rehearse FRAME --try ID=JSON --contacts')
        return Result(cmd=NAME, summary=lines, max_lines=len(lines) + 4,
                      data=dict(cues=cues, holds=[e.line for e in examples], actions=gestures, custom='phrase', camera=['cut', 'ease', 'linear', 'python', 'with', 'follow']))
    if not n:
        raise UsageError(f'name the episode, for example corner direct 26 {mode}')
    layout = Layout(ctx.project_root)
    if (layout.next.resolve() != layout.next or layout.archived(n).exists()
            or any(p.is_symlink() for p in layout.next.rglob('*'))):
        raise RefusedError('use an active unlinked episode')
    if not (layout.next / 'cues.json').is_file():
        raise RefusedError(f'episodes/part{n}/cues.json is missing, put back its last version from Git')
    wiring(layout)
    if mode in ('take', 'takes'):
        reader = f'corner direct {n} {mode}' + (f' {key}' if key else ' --timing' if args.timing else '')
        pending = await_audition(ctx, n, 0 if args.detach else args.wait, reader)
        if pending:
            return pending
    if args.timing:
        data = beside(ctx, layout, 'measure', 'timing')
        rows = [f"{r['line']} #{r['pick']}{'*' if r['assumed'] else ''} {r['start']}–{r['end']-1}" for r in data['rows']]
        lines = [f"Draft dialogue through {data['end']} frames ({data['end']/30:.2f} s) • * assumed, no pick",
                 *(' | '.join(rows[i:i+3]) for i in range(0, len(rows), 3))]
        return Result(cmd=NAME, episode=n, summary=lines, data=dict(timing=data))
    if mode in ('take', 'takes'):
        return takes(ctx, layout, n, key)
    if mode in VIEWS:
        words = [key] * bool(key)
        for name in sorted(given):
            value = getattr(args, name)
            words += [f'--{name}'] if value is True else [f'--{name}={v}' for v in (value if isinstance(value, list) else [value])]
        return VIEWS[mode](ctx, layout, args, words)
    if mode in ('compile', 'preview'):
        insist_unapproved(layout, n)
        if mode == 'compile':
            command = ['sh', 'next/run', 'next/prepare.py']
            artifact = layout.next / 'direction.json'
        else:
            command = movie_command('beat', key)
            artifact = layout.next / f'work/detail/{key}.mp4'
        label = mode if not key else f'{mode} {key}'
        result = run_job_command(ctx, n, NAME, label, command, args.wait,
                                 detach=args.detach, dry_run=args.dry_run)
        if result.code == 0 and not args.dry_run and ('state', 'running') not in result.extra_fields:
            if not artifact.is_file():
                raise FailError(f'missing {artifact.name}, check the fork wiring')
            result.artifacts[mode] = str(artifact)
            if mode == 'preview':
                from .. import motion
                from ..util import sha256_file
                sheet = artifact.with_suffix('.preview.png')
                path = artifact.with_suffix('.preview.json')
                if not sheet.is_file() or not path.is_file():
                    raise FailError('missing preview sheet or report, rerun preview')
                report = json.loads(path.read_bytes())
                if report['sha256'] != sha256_file(artifact):
                    raise FailError('preview changed, rerun preview')
                result.artifacts.update(sheet=str(sheet), motion=str(path))
                result.data = dict(result.data or {}, preview_report=report)
                result.summary[:0] = [f'Sheet {sheet}', *[motion.describe(r) for r in report['motion'][:4]]]
        return result
    data = query(ctx, ['-c', 'import directed,sys; directed.main(*sys.argv[1:])', mode] +
                 ([key] if key else []), ctx.project_root / 'engine')
    if mode == 'check':
        cuts = [f'{k}@{f}' for k, f in data['cuts'].items()]
        lines = [f"{data['frames']} frames, {len(cuts)} shots, {len(data['beats'])} actions, "
                 f"{len(data['subtitles'])} subtitles",
                 'cuts ' + shorten(' '.join(cuts), 160, placeholder=' … (--json)')]
    elif mode == 'shot':
        shot = data['shot']
        lines = [f"{key} [{shot['start']},{shot['end']}) camera={shot['camera']} visible={shot['visible']}",
                 f"lines={shot['lines']} offscreen={shot['offscreen']} {shot['action']}"[:180]]
        if 'move' in shot:
            lines.append(f"camera moves from frame {shot['move']['first']} to {shot['move']['last']}")
        if 'hold' in shot:
            hold = shot['hold']
            lines.append(f"hold [{hold['start']},{hold['end']}) {hold['why']}")
        lines.extend(f"subtitle [{t['start']},{t['end']}) {' / '.join(t['text'].splitlines())}"
                     for t in data['subtitles'])
    else:
        lines = [f"{key} shots={data['shots']}"[:180], f"lines={data['lines']}"[:180]]
    lines.extend(f"{k} {v['actor']} {v['action']} [{v['start']},{v['end']}) peak={v['peak']}"
                 for k, v in data['beats'].items())
    return Result(cmd=NAME, summary=[shorten(line, 190, placeholder=' … (--json)') for line in lines], data=data)


def takes(ctx, layout, n, key):
    path = layout.checks/'night/options.json'
    if not path.is_file():
        raise RefusedError('missing audition', next_hint=f'corner build {n} voices')
    bank = json.loads(path.read_bytes())
    if key and key not in bank:
        raise UsageError(f'unknown line {key}')
    lines, items = [], {}
    for name, options in bank.items():
        if key and name != key:
            continue
        items[name] = []
        for i, item in enumerate(options):
            e = item['event']
            words = lambda t: re.sub(r'[\W_]', '', t.casefold())
            flag = words(item['heard']) != words(e['text'])
            items[name].append(dict(index=i, frames=e['end'], db=item['db'], pitch=item['pitch'],
                                    heard=item['heard'], inspect=flag, clip=item['clip'], sha256=e['sha256']))
            if key:
                lines.append(f"{i} {e['end']}f {item['db']}dB pitch {item['pitch']} Hz "
                             + shorten(item['heard'], 80) + ' • ' + item['clip'])
                spoken = beside(ctx, layout, 'measure', 'take', key)['rows'] if not i else spoken
                items[name][i].update(spoken[i])
                lines.append(f"  {spoken[i]['word_source']} take frames " + ' '.join(f'{f} {word}' for f, word in spoken[i]['words'])
                             + ' • silent ' + (', '.join(f'{a} to {b}' for a, b in spoken[i]['silent']) or 'nowhere'))
                if 'placed' in spoken[i]:
                    lines.append('  film frames ' + ' '.join(f'{word}={f}' for word, f in spoken[i]['placed'].items()))
        if not key:
            lines.append(name+' '+ ' / '.join(f"{r['index']}={r['frames']}f {r['db']}dB"
                         + ('*' if r['inspect'] else '') for r in items[name]))
    if key and any(r['silent'] for r in items[key]):
        lines.append('Shorten a pause with "shorten":[first,end] inside the quiet take frames • corner help shorten pause')
    if not key:
        pairs = ['  |  '.join(lines[i:i+2]) for i in range(0, len(lines), 2)]
        lines = ['* transcript differs • corner direct %s take ID' % n] + pairs[:12] + (
            ['All lines in --json'] if len(pairs)>12 else [])
    return Result(cmd=NAME, episode=n, summary=[shorten(line,180) for line in lines], data=dict(takes=items))


def _stills(ctx, layout, args, words):
    """A sheet of the live scene. A picture is never changed, so an earlier sheet stays for comparison."""
    n = args.episode
    insist_unapproved(layout, n)
    if args.dry_run:
        return Result(cmd=NAME, episode=n, summary=[f'dry-run: would run sh {layout.relative}/run -m cornerctl.previews '
                                                    + ' '.join(words)])
    answer = beside(ctx, layout, 'previews', *words)
    where = os.path.relpath(answer['sheet'], layout.root)
    return Result(cmd=NAME, episode=n, data=answer, artifacts=dict(sheet=where, rehearse=answer['sheet']), summary=[
        f"Sheet {where} {answer['size'][0]}x{answer['size'][1]}" + (' • nothing changed since that sheet' if answer['known'] else ''),
        f"{len(answer['frames'])} frames • " + shorten(', '.join(answer['shots']), 150),
        *_rehearsal_notes(answer), *ownstage.question(layout.next, n)], max_lines=28)


def _rehearsal_notes(answer):
    if 'assumed' in answer:
        yield 'Draft audition' + (' • take zero assumed for ' + ', '.join(answer['assumed']) if answer['assumed'] else '')
    else:
        yield from _now(answer)
    if 'alternatives' in answer:
        yield 'v0 as written • ' + ' • '.join(f'v{i} {v}' for i, v in enumerate(answer['alternatives'], 1))
    if 'motion' in answer:
        row = answer['motion']
        yield (f"Peak luma change {row['change']:.2f} at {row['pair']} • small preview, limit {row['limit']}"
               + (' • inspect jump' if row['inspect'] else ''))
    if 'contacts' in answer:
        yield from answer['unchecked']
        yield 'Raw overlap in mm / allowance • zero can mean a gap • --json for all pairs'
        for sample in answer['contacts']:
            pairs = sample['pairs']
            top = sorted(pairs, key=lambda p: p['mm'] - p['give'], reverse=True)
            hits = [f"{p['pair']} {p['mm']:g}/{p['give']:g}" for p in top if p['at'] is not None]
            label = ' • '.join(hits[:3]) or ('no overlap' if pairs else 'no pairs to measure')
            yield f"v{sample['version']} frame {sample['frame']} • {label}"


def _eyes(ctx, layout, args, words):
    insist_unapproved(layout, args.episode)
    if args.dry_run:
        return Result(cmd=NAME, episode=args.episode, summary=[f'dry-run: sample encoded eyes in {args.target}'])
    answer = beside(ctx, layout, 'previews', '--eyes', *words)
    lines = ['Encoded samples only • the full screen still checks the candidate']
    for row in answer['rows']:
        verdict = 'WARN ' + row['warning'] if row['warning'] else 'clear'
        frames = ','.join(map(str, row['frames'])) or 'none'
        hidden = f" • behind text {row['covered']}" if row['covered'] else ''
        lines.append(f"{row['shot']} {row['actor']} • {verdict} • red L/R {row['redPerEye']} • {frames}{hidden}")
    return Result(cmd=NAME, episode=args.episode, data=answer, summary=lines + _now(answer), max_lines=len(lines)+2)


def _now(answer):
    return [] if answer['current'] else [STALE]


def _place(found):
    """A point as metres and as the pixel it falls on."""
    at = ' '.join(f'{v:g}' for v in found.get('at', ()))
    return (f"{at} at {found['px'][0]},{found['px'][1]}" if found['px'] else f'{at} off screen').strip()


def _where(ctx, layout, args, words):
    answer = beside(ctx, layout, 'measure', 'where', *words)
    lines = []
    for row in answer['rows']:
        if 'point' in row:
            lines.append(f"{row['frame']} {row['shot']} {row['point']} {_place(row)}")
            continue
        if 'props' in row:
            lines.append(' • '.join([f"{row['frame']} {row['shot']}", *(f'{k} {_place(found)}' for k, found in row['props'].items())]))
            continue
        parts = [f"{row['frame']} {row['shot']} {row['actor']}"]
        if 'eyes' in row:
            parts[0] += ' eyes ' + _place(dict(at=row['eyes'], px=row['px']))
            if row['looks']:
                parts.append('gaze misses ' + ', '.join(f'{k} by {v:g}°' for k, v in row['looks'].items()))
        parts += [f'{name} {_place(found)}' for name, found in
                  ({f'hand {side}': v for side, v in row.get('hands', {}).items()} | row['carries'] | row['bones']).items()]
        lines.append(' • '.join(parts))
    room = 2 * MOST
    more = [f'{len(lines) - room} more rows in --json'] if len(lines) > room else []
    return Result(cmd=NAME, episode=args.episode, data=answer, max_lines=room + 4,
                  summary=['metres, then pixels of the 720x1280 picture', *lines[:room], *more, *_now(answer)])


def _trial(ctx, layout, args, words):
    answer = beside(ctx, layout, 'measure', 'trial', *words)
    failed, advice = answer['failed'], answer['advice']
    lines = [*(f'FAIL {line}' for line in failed), *(f'WARN {line}' for line in advice)]
    room = 20
    if len(lines) > room:
        lines[room:] = [f'{len(lines) - room} more in --json']
    lines.append(('Checked ' if lines else 'PASS ') + ', '.join(answer['checked']))
    return Result(cmd=NAME, episode=args.episode, data=answer, max_lines=room + 4, code=int(bool(failed)),
                  token='fail' if failed else 'ok', errors=failed, summary=[shorten(line, 260) for line in lines] + _now(answer))


def _levels(ctx, layout, args, words):
    answer = beside(ctx, layout, 'measure', 'levels', *words)
    lines = [f"{r['name']} {r['start']}-{r['end']} speech {r['dialogue']:.1f}, leads by {r['leads']:g} • "
             + ' '.join(f'{k} {r[k]:.1f}' if r[k] > -90 else f'no {k}' for k in ('music', 'foley', 'atmosphere'))
             + f" • peak {r['peak']:g}"
             for r in answer['rows']]
    room = 2 * MOST
    more = [f'{len(lines) - room} more rows in --json'] if len(lines) > room else []
    old = [] if answer['current'] else [f'This is the last mix. The scene changed since, run corner build {args.episode} prep']
    return Result(cmd=NAME, episode=args.episode, data=answer, max_lines=room + 4,
                  summary=['dB below full scale, before mastering', *lines[:room], *more, *old])


VIEWS = dict(rehearse=_stills, eyes=_eyes, where=_where, trial=_trial, levels=_levels)
