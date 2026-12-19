"""fork command: start part N with part M's build/test/release wiring, never its content.

Copy only the build and verification wiring.
Existing files are never overwritten.
"""

import json
import os
import re
import tempfile
import tomllib
from pathlib import Path

from ..config import Layout, TOOL_ROOT
from ..contract import Result
from ..errors import EnvError, RefusedError, UsageError

NAME = 'fork'
HELP = 'copy build/test/release wiring only'
EXAMPLES = [
    ('corner fork 18 --from 17', 'install the shared runner and adapt archived wiring'),
    ('corner fork 18 --from 17 --dry-run', 'preview the files and edit points'),
]

SCRIPT_REF = re.compile(r'(?<![\w/.-])(next/[\w./-]+\.(?:py|sh))(?![\w/.-])')
REGISTRY_LINE = re.compile(r'registry\._registered|registry\.register\(')
VERIFY_KEYS = ('checker', 'checker_shared', 'video_check', 'video_check_deep', 'pass_prefix',
               )
DIRECT = TOOL_ROOT / 'templates/direct'
STARTERS = ('cues.json', 'blocking.py', 'board.py', 'prepare.py', 'play.py', 'table_render.py')


def add_arguments(parser):
    parser.add_argument('episode', type=int, help='new episode number N')
    parser.add_argument('--from', dest='source', type=int, metavar='M',
                        help='episode whose wiring to copy')
    parser.add_argument('--dry-run', action='store_true', help='list the copies only')
    return parser


def renumber(text, m, n):
    """Renumber the archived episode identifiers."""
    text, a = re.subn(rf'(?<![A-Za-z0-9])part{m}(?!\d)', f'part{n}', text)
    text, b = re.subn(rf'(?<![A-Za-z0-9])Part([ -]){m}(?!\d)', rf'Part\g<1>{n}', text)
    return text, a + b


def _renumber_value(value, m, n):
    if isinstance(value, str):
        return renumber(value, m, n)[0]
    if isinstance(value, list):
        return [_renumber_value(item, m, n) for item in value]
    if isinstance(value, dict):
        return {key: _renumber_value(item, m, n) for key, item in value.items()}
    return value


def _toml_value(value):
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, list):
        return '[' + ', '.join(_toml_value(item) for item in value) + ']'
    raise TypeError(f'cannot write {type(value).__name__} to TOML')


def _toml_table(lines, name, table):
    lines.append(f'[{name}]')
    for key, value in table.items():
        if key == 'commands' and isinstance(value, list) and value and isinstance(value[0], list):
            lines.append('commands = [')
            lines.extend(f'  {_toml_value(cmd)},' for cmd in value)
            lines.append(']')
        else:
            lines.append(f'{key} = {_toml_value(value)}')
    lines.append('')


def _inline_code(tokens):
    return any('\n' in str(t) for t in tokens) or '-c' in tokens


def sanitise_release(data, m, n):
    """(toml text, dropped notes): the release wiring of part M's config, for part N."""
    data = _renumber_value(data, m, n)
    dropped = []
    verify_in = data.get('verify') or {}
    verify = {k: verify_in[k] for k in VERIFY_KEYS if k in verify_in}
    for key in ('video_check', 'video_check_deep'):
        if key in verify and _inline_code(verify[key]):
            verify.pop(key)
            dropped.append(f'[verify] {key} inline code')
    if 'engine_check' in verify_in:
        if _inline_code(verify_in['engine_check']):
            dropped.append('[verify] engine_check assertions (the release default applies)')
        else:
            verify['engine_check'] = verify_in['engine_check']
    if verify_in.get('frames'):
        dropped.append('[verify] frames')
    reviews = []
    asserted = 0
    for review in verify_in.get('reviews', []) or []:
        script = review.get('script')
        command = list(review.get('command') or [])
        if _inline_code(command):
            asserted += 1
            command = ['sh', 'next/run', script] + (
                ['{master}'] if any('{master}' in str(t) for t in command) else [])
        entry = {'name': review.get('name'), 'script': script,
                 'required': bool(review.get('required', False)), 'command': command}
        reviews.append({k: v for k, v in entry.items() if v is not None})
    if asserted:
        dropped.append(f'{asserted} review assertions (plain script commands kept)')
    if data.get('episode'):
        dropped.append('[episode] title')
    for name in sorted(set(data) - {'verify', 'pack', 'rebuild', 'guides', 'episode'}):
        dropped.append(f'[{name}]')
    lines = []
    if verify:
        _toml_table(lines, 'verify', verify)
    for review in reviews:
        lines.append('[[verify.reviews]]')
        lines.extend(f'{key} = {_toml_value(value)}' for key, value in review.items())
        lines.append('')
    if data.get('guides'):
        _toml_table(lines, 'guides', data['guides'])
    text = '\n'.join(lines).rstrip() + '\n'
    tomllib.loads(text)
    return text, dropped


def _write_new(path, data, mode):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f'.{path.name}.fork-')
    try:
        with os.fdopen(fd, 'wb') as handle:
            handle.write(data)
        os.chmod(tmp, mode)
        os.link(tmp, path)
    finally:
        os.unlink(tmp)


def _plan(ctx, n, m):
    layout = Layout(ctx.project_root)
    folder = layout.archived(m)
    if not folder.is_dir() or folder.resolve() != folder:
        raise EnvError(f'archive for Part {m} not found')
    spec = ctx.cfg['fork']
    items = list(spec.get('files', [])) + [spec['release_config']]
    plan = []
    for dst in items:
        target = layout.root / dst
        name = target.name
        if (Path(dst).parent != Path('next') or name not in
                ('build.sh', 'run', 'storage.py', 'verify-inputs.toml', 'release.toml')):
            raise RefusedError(f'unsafe wiring path {dst}, story files are never forked')
        if n >= 18 and name == 'run':
            src = DIRECT / name
        elif m <= 16:
            src = (folder / f'build_part{m}.sh' if name == 'build.sh'
                   else folder / f'part{m}' / name)
        else:
            src = folder / name
        if target.exists() or target.is_symlink():
            action = 'kept'
        elif src.is_file() and src.resolve() == src:
            action = 'copy'
        else:
            raise EnvError(f'missing or linked source: {src}')
        plan.append(dict(src=str(src), dst=dst, action=action))
    return plan


def _legacy(text, name, m):
    part = f'part{m}'
    if name == 'run':
        return """#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export PATH=/workspace/venv/bin:$PATH OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/next/work/tmp" XDG_CACHE_HOME="$PWD/next/work/tmp/cache"
unset LIGHT PALE OLD_CAST LABEL ROUGH SILENT PYTHONOPTIMIZE
/workspace/venv/bin/python3 -B next/storage.py
mkdir -p "$TMPDIR"
export CORNER_ENGINE="$PWD/engine"
export PYTHONPATH="$CORNER_ENGINE:$PWD/next"
exec /workspace/venv/bin/python3 -B -P "$@"
"""
    if name == 'storage.py':
        text = text.split('if __name__', 1)[0]
        text = text.replace('root.resolve() / "out"', 'root.resolve() / "next"')
        text = text.replace("project's out directory", "episode directory")
        return text + """if __name__ == "__main__":
    for name in ("next", "library/vo/cache", "library/cast"):
        local(name)
    for child in local("next").rglob("*"):
        if child.is_symlink():
            raise ValueError(f"Refusing symlink {child}")
    if len(sys.argv) > 1:
        output(sys.argv[1])
"""
    if name == 'verify-inputs.toml':
        text = '\n'.join(line for line in text.splitlines() if not line.startswith('#')) + '\n'
        return (text.replace('"media/cast_part{n}", "part5/lib"', '"library/cast"')
                .replace('out/part{n}/verification/', 'next/checks/'))
    if name == 'build.sh':
        text = text.replace('cd "$(dirname "$0")"', 'cd "$(dirname "$0")/.."')
        text = text.replace(f'out/{part}.mp4', f'films/{part}.mp4').replace(f'out/{part}', 'next')
        text = text.replace('v=$o/verification', 'v=$o/checks').replace('$o/tmp', '$o/work/tmp')
        text = text.replace(f'audio/mix_{part}.py', 'next/mix.py')
        text = text.replace(f'audio/{part} media/{{cast_{part},{part}}}', 'next/audio next/media')
        text = text.replace('"$o"/{comparisons,early,detail}', '"$o/work"/{comparisons,early,detail}')
        text = text.replace('$o/early/', '$o/work/early/').replace('$v/night/look', '$o/work/look')
        text = text.replace('--dest "$o/candidate"', '--dest "$v"')
        return re.sub(rf'(?<![/\w]){part}\b', 'next', text)
    return text


def _wiring(src, name, m, n):
    text = src.read_text()
    if name == 'release.toml':
        data = tomllib.loads(text)
        if m <= 16:
            verify = data.get('verify', {})
            verify.pop('checker', None)
            text = sanitise_release(data, m, n)[0]
            return re.sub(rf'\bpart{n}\b', 'next', text)
        return sanitise_release(data, m, n)[0]
    if m <= 16:
        text = _legacy(text, name, m)
    return renumber(text, m, n)[0]


def run(args, ctx):
    layout = Layout(ctx.project_root)
    n, m = args.episode, args.source or layout.latest()
    if n < 1 or m < 1 or n == m:
        raise UsageError('fork needs two different episode numbers')
    if layout.film(n).exists() or layout.archived(n).exists():
        raise RefusedError(f'part {n} is released')
    if layout.next.is_symlink() or layout.number() not in (None, n):
        raise RefusedError('another episode is in production or next is linked')
    plan = _plan(ctx, n, m)
    if n >= 18:
        for name in STARTERS:
            path = layout.next / name
            plan.append(dict(src=str(DIRECT / name), dst=f'next/{name}',
                             action='kept' if path.exists() or path.is_symlink() else 'new'))
    files = []
    if not layout.card.exists():
        files.append((layout.card, f'# Part {n}\n', 0o644))
    for item in plan:
        if item['action'] != 'kept':
            src = Path(item['src'])
            dst = layout.root / item['dst']
            text = src.read_text() if src.parent == DIRECT else _wiring(src, dst.name, m, n)
            if n >= 18 and dst.name == 'build.sh' and '# Directed scene v1' not in text:
                marker = 'case ${1:-candidate} in'
                if marker not in text:
                    raise RefusedError('unrecognized build wrapper, use --from 17')
                guard = (DIRECT / 'guard.sh').read_text()
                # The shared entry point owns the old Part 17 movie cases, including
                # checks, listening and the sidecar. Leave no serial example in a fresh fork.
                if m == 17:
                    before, start, rest = text.partition('\nworkprint|look)\n')
                    block, end, after = rest.partition('  sha256sum -c "$o/candidate.sha256" ;;\n')
                    if start and end and block.count('run next/table_render.py') == 2:
                        text = before + '\n' + after
                        guard = (f'if [[ ${{1:-candidate}} == candidate ]]; then test ! -f films/part{n}.mp4; fi\n'
                                 + guard)
                text = text.replace(marker, guard + '\n' + marker, 1)
                text += """
if [[ ${1:-candidate} == prep ]]; then
  run next/prepare.py verify
  run next/prepare.py mixed
fi
"""
            if n >= 18 and dst.name == 'release.toml':
                existing = tomllib.loads(text).get('verify', {}).get('reviews', [])
                for mode, suffix in [('verify', ''), ('candidate', ', "{master}"')]:
                    name = f'direction-{mode}'
                    if not any(r['name'] == name for r in existing):
                        text += f"""
[[verify.reviews]]
name = "{name}"
script = "next/prepare.py"
required = true
command = ["sh", "next/run", "next/prepare.py", "{mode}"{suffix}]
"""
            files.append((dst, text, src.stat().st_mode & 0o777))
    if not args.dry_run:
        for dst, text, mode in files:
            try:
                _write_new(dst, text.encode(), mode)
            except FileExistsError as exc:
                raise RefusedError(f'{dst} appeared during fork, preserving it') from exc
    points = [f'{dst.relative_to(layout.root)} carries Part {m} cast IDs'
              for dst, text, _ in files if REGISTRY_LINE.search(text)]
    wanted = sorted({name for _, text, _ in files for name in SCRIPT_REF.findall(text)
                     if not (layout.root / name).exists() and name not in {i['dst'] for i in plan}})
    if n >= 18:
        wanted.extend(p for p in ('next/staging.py', 'next/roster.py')
                      if p not in wanted and not (layout.root / p).exists())
    lines = [f"fork {n} from {m}" + (" (dry-run)" if args.dry_run else "")]
    for item in plan:
        if item['action'] == 'new':
            continue
        line = f"{item['action']:5} {item['dst']}"
        src = Path(item['src'])
        if item['action'] == 'copy' and src.parent == DIRECT:
            line += f" from {src.relative_to(TOOL_ROOT)}"
        lines.append(line)
    if any(i['action'] == 'new' for i in plan):
        lines.append('new   scene wiring • engine movie pipeline • edit next/cues.json, see corner help direct')
    lines.extend(f'edit  {s}' for s in points)
    if wanted:
        lines.append(f'Write {len(wanted)} episode scripts including ' +
                     ', '.join(Path(w).name for w in wanted[:5]))
    nxt = f'corner fork {n} --from {m}' if args.dry_run else f'corner verify {n} --dry-run'
    lines.append('NEXT ' + nxt)
    data = dict(plan=plan, edit_points=points, todo=wanted, dry_run=args.dry_run)
    return Result(cmd=NAME, episode=n, summary=lines, next=[nxt], data=data,
                  extra_fields=[('planned' if args.dry_run else 'copied', len(files)), ('from', m)])
