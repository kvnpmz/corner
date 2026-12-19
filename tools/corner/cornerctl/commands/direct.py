"""Bounded queries run read-only. Writers and renders use the episode job lock."""
import json
import os
import re
import subprocess
from textwrap import shorten

from ..config import Layout, TOOL_ROOT
from ..contract import Result
from ..errors import FailError, RefusedError, UsageError
from ..runner import MOVIE_ENTRY, run_job_command

NAME = 'direct'
HELP = 'check, compile or preview cues'
EXAMPLES = [
    ('corner direct actions', 'controls and default timing'),
    ('corner direct 18 check --json', 'resolve the scene without writing'),
    ('corner direct 18 shot wide', 'cast, lines and actions'),
    ('corner direct 18 actor M', 'shots, speech and beats'),
    ('corner direct 18 compile', 'write performance and edit from locked takes'),
    ('corner direct 18 preview reply', 'prep if needed and render an action or shot'),
]


def add_arguments(parser):
    parser.add_argument('episode', nargs='?', type=int)
    parser.add_argument('verb', choices=('actions', 'check', 'shot', 'actor', 'compile', 'preview'))
    parser.add_argument('target', nargs='?', metavar='ID')
    parser.add_argument('--wait', type=int)
    parser.add_argument('--detach', action='store_true')
    parser.add_argument('--dry-run', action='store_true')
    return parser


def query(ctx, cmd, engine):
    root = ctx.project_root
    paths = [engine, root / 'next', root / 'next/media', root]
    env = dict(os.environ, PYTHONPATH=os.pathsep.join(map(str, paths)), CORNER_ENGINE=str(engine),
               OPENBLAS_NUM_THREADS='1', PYTHONDONTWRITEBYTECODE='1', MESA_SHADER_CACHE_DISABLE='true',
               PYTHONHASHSEED='0')
    for name in ('PYTHONOPTIMIZE', 'ROUGH', 'SILENT', 'LIGHT', 'PALE', 'OLD_CAST', 'LABEL'):
        env.pop(name, None)
    proc = subprocess.run([ctx.cfg['project']['venv_python'], '-B', '-P', *cmd],
                          cwd=root, env=env, capture_output=True, text=True, timeout=120)
    if proc.returncode:
        error = (proc.stderr or proc.stdout or 'check next/cues.json').strip().splitlines()
        raise FailError(error[-1][:300], next_hint='corner help direct')
    return json.loads(proc.stdout.strip().splitlines()[-1])


def wiring(layout):
    """A fork preserves local files, including any incompatible pre-director entry points."""
    templates = TOOL_ROOT / 'templates/direct'
    for name in ('build.sh', 'run', 'prepare.py', 'board.py', 'play.py'):
        path = layout.next / name
        source = path.read_bytes() if path.resolve() == path and path.is_file() else b''
        if name == 'build.sh':
            valid = (templates / 'guard.sh').read_bytes() in source
        else:
            valid = source == (templates / name).read_bytes()
        if not valid:
            raise RefusedError(f'next/{name} is missing or lacks the directed movie wiring',
                               next_hint='merge the fork entry points from tools/corner/templates/direct, see DIRECTING.md')
    for name in ('render_cut.py', 'movie.py', 'packed.py'):
        path = layout.root / 'engine' / name
        if not path.is_file() or path.resolve() != path:
            raise RefusedError(f'restore the live engine/{name} before using this episode')


def movie_command(mode, *args):
    """Movie selection belongs to Corner, independent of the episode's render script."""
    return [*MOVIE_ENTRY, mode, *args]


def run(args, ctx):
    n, mode, key = args.episode, args.verb, args.target
    if bool(key) != (mode in ('actor', 'shot', 'preview')) or (key and not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9-]*', key)):
        raise UsageError('supply one ID for shot, actor or preview only')
    if mode == 'actions':
        engine = ctx.project_root / 'engine'
        if not (engine / 'gestures.py').is_file():
            engine = TOOL_ROOT.parents[1] / 'corner/engine'
        catalog = query(ctx, ['-c', 'import gestures,json; print(json.dumps(gestures.ACTIONS))'], engine)
        lines = [f'{k}: {",".join(values)} rise={a} fall={b}' for k, (values, a, b, _) in catalog.items()]
        return Result(cmd=NAME, summary=lines + ['phrase: custom keys', 'camera: cut, ease, linear, python'],
                      data=dict(actions=catalog, custom='phrase', camera=['cut', 'ease', 'linear', 'python']))
    if not n or n < 18:
        raise UsageError('use corner direct N with a directed episode (18+)')
    layout = Layout(ctx.project_root)
    if (layout.next.resolve() != layout.next or layout.archived(n).exists()
            or any(p.is_symlink() for p in layout.next.rglob('*'))):
        raise RefusedError('use an active unlinked episode')
    if not (layout.next / 'cues.json').is_file():
        raise RefusedError('missing next/cues.json', next_hint=f'corner fork {n}')
    if mode in ('compile', 'preview'):
        wiring(layout)
        if (layout.release / 'approval.json').exists() or (layout.next/'release/approval.json').exists():
            raise RefusedError('episode already approved')
        command = (['sh', 'next/run', 'next/prepare.py'] if mode == 'compile'
                   else movie_command('beat', key))
        label = mode if not key else f'{mode} {key}'
        result = run_job_command(ctx, n, NAME, label, command, args.wait,
                                 detach=args.detach, dry_run=args.dry_run)
        if result.code == 0 and not args.dry_run and ('state', 'running') not in result.extra_fields:
            artifact = layout.next / (f'work/detail/{key}.mp4' if key else 'direction.json')
            if not artifact.is_file():
                raise FailError(f'missing {artifact.name}, check the fork wiring')
            result.artifacts[mode] = str(artifact)
        return result
    data = query(ctx, ['-c', 'import directed,sys; directed.main(*sys.argv[1:])', mode] +
                 ([key] if key else []), ctx.project_root / 'engine')
    if mode == 'check':
        cuts = [f'{k}@{f}' for k, f in data['cuts'].items()]
        lines = [f"{data['frames']} frames, {len(cuts)} shots, {len(data['beats'])} actions",
                 'cuts ' + shorten(' '.join(cuts), 160, placeholder=' … (--json)')]
    elif mode == 'shot':
        shot = data['shot']
        lines = [f"{key} [{shot['start']},{shot['end']}) camera={shot['camera']} visible={shot['visible']}",
                 f"lines={shot['lines']} offscreen={shot['offscreen']} {shot['action']}"[:180]]
    else:
        lines = [f"{key} shots={data['shots']}"[:180], f"lines={data['lines']}"[:180]]
    lines.extend(f"{k} {v['actor']} {v['action']} [{v['start']},{v['end']}) peak={v['peak']}"
                 for k, v in data['beats'].items())
    return Result(cmd=NAME, summary=[shorten(line, 190, placeholder=' … (--json)') for line in lines], data=data)
