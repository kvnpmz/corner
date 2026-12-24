"""Bounded queries run read-only. Writers and renders use the episode job lock."""
import json
import os
import re
import subprocess
from textwrap import shorten

from ..config import Layout, TOOL_ROOT
from ..contract import Result
from ..errors import FailError, RefusedError, UsageError
from ..production import wiring
from ..runner import MOVIE_ENTRY, run_job_command

NAME = 'direct'
HELP = 'check, compile or preview cues'
EXAMPLES = [
    ('corner direct 19 takes', 'compact audition measurements and transcript flags'),
    ('corner direct 19 take hook', 'inspect individual alternatives and clip paths'),
    ('corner direct actions', 'controls and default timing'),
    ('corner direct 18 check --json', 'resolve the scene without writing'),
    ('corner direct 18 shot wide', 'cast, lines, hold, subtitles and actions'),
    ('corner direct 18 actor M', 'shots, speech and beats'),
    ('corner direct 18 compile', 'write performance and edit from locked takes'),
    ('corner direct 18 preview reply', 'prep if needed and render an action or shot'),
    ('corner direct 18 rehearse 0,14,55', 'render 1–12 compiled frames without a mix'),
]


def add_arguments(parser):
    parser.add_argument('episode', nargs='?', type=int)
    parser.add_argument('verb', choices=('actions', 'takes', 'take', 'check', 'shot', 'actor', 'compile', 'preview', 'rehearse'))
    parser.add_argument('target', nargs='?', metavar='ID')
    parser.add_argument('--wait', type=int)
    parser.add_argument('--detach', action='store_true')
    parser.add_argument('--dry-run', action='store_true')
    return parser


def query(ctx, cmd, engine):
    root = ctx.project_root
    paths = [TOOL_ROOT, engine, Layout(root).next, root]
    env = dict(os.environ, CORNER_SLOT=Layout(root).relative, PYTHONPATH=os.pathsep.join(map(str, paths)), CORNER_ENGINE=str(engine),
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


def movie_command(mode, *args):
    """Movie selection belongs to Corner, independent of the episode's render script."""
    return [*MOVIE_ENTRY, mode, *args]


def run(args, ctx):
    n, mode, key = args.episode, args.verb, args.target
    if mode == 'rehearse':
        if not re.fullmatch(r'[0-9]{1,6}(?:,[0-9]{1,6}){0,11}', key or ''):
            raise UsageError('supply 1–12 comma-separated frame numbers')
    elif bool(key) != (mode in ('actor', 'shot', 'preview', 'take')) or (key and not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9-]*', key)):
        raise UsageError('supply one ID for shot, actor, take or preview only')
    if mode == 'actions':
        engine = ctx.project_root / 'engine'
        if not (engine / 'gestures.py').is_file():
            engine = TOOL_ROOT.parents[1] / 'corner/engine'
        catalog = query(ctx, ['-c', 'import gestures,json; print(json.dumps(gestures.ACTIONS))'], engine)
        lines = [f'{k}: {",".join(values)} rise={a} fall={b}' for k, (values, a, b, _) in catalog.items()]
        return Result(cmd=NAME, summary=lines + ['phrase: custom keys', 'camera: cut, ease, linear, python'],
                      data=dict(actions=catalog, custom='phrase', camera=['cut', 'ease', 'linear', 'python']))
    if not n:
        raise UsageError('use corner direct N with a directed episode')
    layout = Layout(ctx.project_root)
    if (layout.next.resolve() != layout.next or layout.archived(n).exists()
            or any(p.is_symlink() for p in layout.next.rglob('*'))):
        raise RefusedError('use an active unlinked episode')
    if not (layout.next / 'cues.json').is_file():
        raise RefusedError(f'missing episodes/part{n}/cues.json', next_hint=f'corner fork {n}')
    wiring(layout)
    if mode in ('take', 'takes'):
        return takes(layout, n, key)
    if mode in ('compile', 'preview', 'rehearse'):
        if (layout.release / 'approval.json').exists() or (layout.next/'release/approval.json').exists():
            raise RefusedError('episode already approved')
        if mode == 'compile':
            command = ['sh', 'next/run', 'next/prepare.py']
            artifact = layout.next / 'direction.json'
        elif mode == 'rehearse':
            command = ['sh', 'next/run', '-m', 'cornerctl.previews', key]
            artifact = layout.next / f'work/detail/rehearse-{key}.png'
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
            if mode == 'rehearse':
                result.summary.insert(0, f'Sheet {artifact}')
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


def takes(layout, n, key):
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
        if not key:
            lines.append(name+' '+ ' / '.join(f"{r['index']}={r['frames']}f {r['db']}dB"
                         + ('*' if r['inspect'] else '') for r in items[name]))
    if not key:
        pairs = ['  |  '.join(lines[i:i+2]) for i in range(0, len(lines), 2)]
        lines = ['* transcript differs • corner direct %s take ID' % n] + pairs[:12] + (
            ['All lines in --json'] if len(pairs)>12 else [])
    return Result(cmd=NAME, episode=n, summary=[shorten(line,180) for line in lines], data=dict(takes=items))
