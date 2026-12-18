"""fork command: start part N with part M's build/test/release wiring, never its content.

Copied: the files and directories in [fork] (wrapper, run, storage and preserve guards,
pinned requirements, vendored runtime) and the wiring keys of part M's release.toml,
with partM identifiers rewritten to partN.  Never copied, whatever [fork] says: story,
script, storyboard, blocking, cameras, choreography, cast, references, tests, frozen
trees, iterations and assertions about M's frames, takes, captions or words.
Existing files are never overwritten.
"""

import datetime
import json
import os
import re
import shutil
import tempfile
import tomllib
from pathlib import Path

from ..contract import Result
from ..errors import EnvError, RefusedError, UsageError
from ..util import human_bytes

NAME = 'fork'
HELP = 'copy build/test/release wiring only'
EXAMPLES = [
    ('corner fork 14 --from 13', 'wrapper, run, guards, pins, runtime, release.toml wiring'),
    ('corner fork 14 --from 13 --dry-run', 'list the copies and edit points; write nothing'),
]

FORBIDDEN = re.compile(
    r'storyboard|board|blocking|camera|choreograph|acting|animation|articulation|performance'
    r'|shots|staging|script|episode|prompt|characters|reference|frozen|iterations|approved'
    r'|audition|mix_part', re.I)
SCRIPT_REF = re.compile(r'(?<![\w/.-])(part\d+/[\w./-]+\.(?:py|sh|json))(?![\w/.-])')
REGISTRY_LINE = re.compile(r'registry\._registered|registry\.register\(')
VERIFY_KEYS = ('checker', 'checker_shared', 'video_check', 'video_check_deep', 'pass_prefix',
               'history', 'proof_required')
PACK_KEYS = ('docs', 'docs_required', 'strict_links', 'extra_docs', 'extra_dirs', 'extra_sources')
REBUILD_KEYS = ('commands', 'promote', 'verify')
CACHE_IGNORE = shutil.ignore_patterns('__pycache__', '*.pyc', '*.pyo')


def add_arguments(parser):
    parser.add_argument('episode', type=int, help='new episode number N')
    parser.add_argument('--from', dest='source', type=int, required=True, metavar='M',
                        help='episode whose wiring to copy')
    parser.add_argument('--dry-run', action='store_true', help='list the copies only')
    return parser


def renumber(text, m, n):
    """Rewrite partM, build_partM, out/partM, Part M and Part-M identifiers to N."""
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
            command = ['sh', f'part{n}/run', script] + (
                ['{master}'] if any('{master}' in str(t) for t in command) else [])
        entry = {'name': review.get('name'), 'script': script,
                 'required': bool(review.get('required', False)), 'command': command}
        reviews.append({k: v for k, v in entry.items() if v is not None})
    if asserted:
        dropped.append(f'{asserted} review assertions (plain script commands kept)')
    pack_in = data.get('pack') or {}
    pack = {k: pack_in[k] for k in PACK_KEYS if k in pack_in}
    if 'extra_sources' in pack:
        clips = [s for s in pack['extra_sources'] if re.search(r'/clip-[\d-]+\.mp4$', str(s))]
        pack['extra_sources'] = [s for s in pack['extra_sources'] if s not in clips]
        if clips:
            dropped.append(f'{len(clips)} clip ranges from [pack] extra_sources')
        takes = [path for path in pack['extra_sources']
                 if re.fullmatch(r'audio/vo/cache/[^/]+\.wav', str(path))]
        if takes:
            pack['extra_sources'] = [path for path in pack['extra_sources'] if path not in takes]
            dropped.append(f'{len(takes)} prior voice WAV paths, add the new take list to [pack]')
    if pack_in.get('iterations'):
        dropped.append('[pack] iterations')
    rebuild_in = data.get('rebuild') or {}
    rebuild = {k: rebuild_in[k] for k in REBUILD_KEYS if k in rebuild_in}
    if data.get('episode'):
        dropped.append('[episode] title')
    for name in sorted(set(data) - {'verify', 'pack', 'rebuild', 'guides', 'episode'}):
        dropped.append(f'[{name}]')
    stamp = datetime.date.today().isoformat()
    lines = [f'# Forked from part{m}/release.toml by corner fork on {stamp}: release wiring only.',
             f'# Not copied: the title, Part {m} assertions (frames, takes, captions, words),',
             f'# clip ranges and iteration stamps. Add Part {n} checks once its story exists.', '']
    if verify:
        _toml_table(lines, 'verify', verify)
    for review in reviews:
        lines.append('[[verify.reviews]]')
        lines.extend(f'{key} = {_toml_value(value)}' for key, value in review.items())
        lines.append('')
    if pack:
        _toml_table(lines, 'pack', pack)
    if rebuild:
        _toml_table(lines, 'rebuild', rebuild)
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


def _tree_size(path):
    total = 0
    for item in path.rglob('*'):
        if item.is_file() and '__pycache__' not in item.parts and item.suffix not in ('.pyc', '.pyo'):
            total += item.stat().st_size
    return total


def _plan(ctx, n, m):
    root = ctx.project_root
    spec = ctx.cfg['fork']
    items = []
    for template in spec.get('files', []):
        items.append(('file', template.format(n=m), template.format(n=n)))
    for template in spec.get('dirs', []):
        items.append(('dir', template.format(n=m), template.format(n=n)))
    if spec.get('release_config'):
        items.append(('toml', spec['release_config'].format(n=m), spec['release_config'].format(n=n)))
    for _kind, src, dst in items:
        for rel in (src, dst):
            parts = Path(rel).parts
            if Path(rel).is_absolute() or '..' in parts:
                raise UsageError(f'[fork] path must stay inside the project: {rel}')
            if any(FORBIDDEN.search(part) for part in parts):
                raise RefusedError(f'[fork] names {rel}; story, board, blocking, camera and '
                                   'choreography files are never forked')
    plan = []
    for kind, src, dst in items:
        source, dest = root / src, root / dst
        if not source.exists():
            plan.append({'kind': kind, 'src': src, 'dst': dst, 'action': 'absent'})
        elif dest.exists() or dest.is_symlink():
            plan.append({'kind': kind, 'src': src, 'dst': dst, 'action': 'kept'})
        else:
            plan.append({'kind': kind, 'src': src, 'dst': dst, 'action': 'copy'})
    return plan


def _edit_points(root, n, m, written):
    points = []
    wanted = []
    supplied = {rel for rel, text in written}
    for rel, text in written:
        for number, line in enumerate(text.splitlines(), 1):
            if REGISTRY_LINE.search(line):
                points.append(f'{rel}:{number} carries Part {m} cast registry IDs; set Part {n} cast')
        if rel == f'part{n}/release.toml':
            config = tomllib.loads(text)
            checker = config.get('verify', {}).get('checker')
            sources = config.get('pack', {}).get('extra_sources', [])
            inherited = [path for path in sources
                         if str(path).endswith(('.srt', '/take-decisions.json'))]
            if checker and str(checker).startswith(f'out/part{n}/'):
                inherited.insert(0, checker)
            if inherited:
                points.append(f'{rel} review episode paths in verify, pack and rebuild: '
                              + ', '.join(inherited))
        for ref in SCRIPT_REF.findall(text):
            if ref in supplied or ref.startswith(f'part{n}/frozen/'):
                continue
            if ref.startswith(f'part{n}/') and not (root / ref).exists() and ref not in wanted:
                wanted.append(ref)
    return points, wanted


def run(args, ctx):
    n, m = args.episode, args.source
    if n < 1 or m < 1 or n == m:
        raise UsageError('fork needs two different episode numbers: corner fork N --from M')
    root = ctx.project_root
    if not (root / f'part{m}').is_dir():
        raise EnvError(f'part{m}/ not found in {root}', next_hint=f'corner status {m}')
    if (root / 'out' / f'part{n}.mp4').exists():
        raise RefusedError(f'part {n} is released (out/part{n}.mp4 exists); refusing to fork into it',
                           next_hint=f'corner status {n}')
    plan = _plan(ctx, n, m)
    copies = [item for item in plan if item['action'] == 'copy']
    written = []
    lines = []
    for item in plan:
        src, dst = root / item['src'], root / item['dst']
        if item['action'] != 'copy':
            lines.append(f"{item['action']:6s} {item['dst']}"
                         + (f" (Part {m} has no {item['src']})" if item['action'] == 'absent' else ''))
            continue
        if item['kind'] == 'dir':
            size = _tree_size(src)
            if not args.dry_run:
                tmp = Path(tempfile.mkdtemp(dir=dst.parent if dst.parent.exists() else root,
                                            prefix=f'.{dst.name}.fork-'))
                try:
                    shutil.copytree(src, tmp / 'tree', symlinks=True, ignore=CACHE_IGNORE)
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    os.rename(tmp / 'tree', dst)
                finally:
                    shutil.rmtree(tmp, ignore_errors=True)
            lines.append(f"copy   {item['dst']}/ ({human_bytes(size)}, bytes as-is, no caches)")
            continue
        raw = src.read_bytes()
        if item['kind'] == 'toml':
            try:
                data = tomllib.loads(raw.decode())
            except (UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
                raise EnvError(f"cannot read {item['src']}: {exc}")
            text, dropped = sanitise_release(data, m, n)
            lines.append(f"wiring {item['dst']} (dropped: {'; '.join(dropped) or 'nothing'})")
        else:
            try:
                text, count = renumber(raw.decode(), m, n)
            except UnicodeDecodeError:
                raise RefusedError(f"{item['src']} is not text; list binary trees under [fork] dirs")
            lines.append(f"copy   {item['dst']} ({count} identifiers part{m} -> part{n})")
        if not args.dry_run:
            try:
                _write_new(dst, text.encode(), src.stat().st_mode & 0o777)
            except FileExistsError:
                lines[-1] = f"kept   {item['dst']} (appeared while forking)"
                item['action'] = 'kept'
                continue
        written.append((item['dst'], text))
    points, wanted = _edit_points(root, n, m, written)
    lines += [f'edit   {point}' for point in points[:3]]
    if wanted:
        lines.append(f'todo   {len(wanted)} scripts the wiring runs are Part {n} work: '
                     + ', '.join(Path(w).name for w in wanted[:6]) + (' …' if len(wanted) > 6 else ''))
    verb = 'would copy' if args.dry_run else 'copied'
    head = (f"fork {n} from {m}{' (dry-run)' if args.dry_run else ''}: {verb} {len(copies)} of "
            f"{len(plan)} wiring items; story, board, blocking, cameras and choreography stay in part{m}")
    nxt = f'corner fork {n} --from {m}' if args.dry_run else f'corner verify {n} --dry-run'
    budget = int(ctx.cfg['limits']['output_lines']) - 2
    summary = [head] + lines[:budget - 1] + ['NEXT ' + nxt]
    data = {'plan': plan, 'edit_points': points, 'todo': wanted, 'dry_run': args.dry_run}
    return Result(cmd=NAME, episode=n, summary=summary, next=[nxt], data=data,
                  extra_fields=[('copied' if not args.dry_run else 'planned', len(copies)),
                                ('from', m)])
