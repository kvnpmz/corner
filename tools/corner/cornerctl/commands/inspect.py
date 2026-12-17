"""Static, bounded inspection. Never import an episode just to read its source."""

import ast
import difflib
import hashlib
import subprocess
from pathlib import Path

from ..contract import Result
from ..errors import UsageError, RefusedError

NAME = 'inspect'
HELP = 'bounded Python definitions, outlines and diffs'
EXAMPLES = [
    ('corner inspect engine/wardrobe.py --symbol hand', 'source, including decorators'),
    ('corner inspect engine/model.py --outline --page 2', 'continue the signature list'),
    ('corner inspect engine/look.py --summary', 'module description and top-level names'),
    ('corner inspect engine/look.py --imports', 'imports including local imports'),
    ('corner inspect engine/model.py --callers norm', 'syntactic call sites in this file'),
    ('corner inspect engine/look.py --changed', 'diff against Git HEAD'),
    ('corner inspect engine/look.py --changed --base saved/look.py', 'compare local copies'),
    ('corner inspect engine/model.py --budget 400 --if-sha 0123456789ab', 'omit unchanged file'),
]


def add_arguments(parser):
    parser.add_argument('file', type=Path)
    mode = parser.add_mutually_exclusive_group()
    for flag in ('outline', 'summary', 'imports', 'changed'):
        mode.add_argument('--' + flag, action='store_true')
    mode.add_argument('--symbol', metavar='QUALIFIED_NAME')
    mode.add_argument('--callers', metavar='NAME')
    parser.add_argument('--base', type=Path, help='local baseline for --changed')
    parser.add_argument('--if-sha', help='omit output if this file SHA prefix still matches')
    parser.add_argument('--budget', type=int, default=600, help='approximate tokens per page')
    parser.add_argument('--page', type=int, default=1)


def _path(root, name):
    path = (root / name).resolve()
    if not path.is_relative_to(root) or path.suffix != '.py' or not path.is_file():
        raise RefusedError('expected a Python file inside the project')
    return path


def _before(args, root, rel):
    if args.base:
        return _path(root, args.base).read_text()
    try:
        return subprocess.check_output(['git', 'show', 'HEAD:./' + rel], cwd=root,
                                       stderr=subprocess.DEVNULL, text=True)
    except (OSError, subprocess.CalledProcessError):
        raise UsageError('no Git baseline for this file, supply --base FILE') from None


_DEFS = (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)


def _walk(node, prefix=''):
    for child in ast.iter_child_nodes(node):
        owner = prefix
        if isinstance(child, _DEFS):
            owner = prefix + child.name + '.'
        yield child, prefix
        yield from _walk(child, owner)


def _signature(node, name):
    if isinstance(node, ast.ClassDef):
        return 'class ' + name
    return ('async ' if isinstance(node, ast.AsyncFunctionDef) else '') + name + '(' + ast.unparse(node.args) + ')'


def _lines(args, source, root, rel):
    lines = source.splitlines()
    if args.changed:
        return list(difflib.unified_diff(_before(args, root, rel).splitlines(), lines,
                                         fromfile=str(args.base or 'HEAD'), tofile=rel,
                                         n=2, lineterm='')) or ['No line changes']
    try:
        tree = ast.parse(source, filename=rel)
    except SyntaxError as exc:
        raise UsageError(f'{rel}:{exc.lineno} {exc.msg}') from None
    results = []
    matches = []
    if args.summary:
        doc = ast.get_docstring(tree)
        if doc:
            results.append(' '.join(doc.split())[:220])
    for node, prefix in _walk(tree):
        if args.imports:
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                results.append(f'{node.lineno} {ast.unparse(node)}')
        elif args.callers:
            if isinstance(node, ast.Call):
                func = ast.unparse(node.func)
                if func == args.callers or func.endswith('.' + args.callers):
                    results.append(f'{node.lineno} {prefix[:-1] or "<module>"}: {lines[node.lineno-1].strip()}')
        elif isinstance(node, _DEFS):
            name = prefix + node.name
            if args.symbol:
                if name == args.symbol or ('.' not in args.symbol and node.name == args.symbol):
                    matches.append((name, node))
            elif not args.summary or not prefix:
                results.append(f'{node.lineno} {_signature(node, name)}')
    if args.symbol:
        exact = [m for m in matches if m[0] == args.symbol]
        matches = exact or matches
        if len(matches) != 1:
            names = ', '.join(f'{name}@{node.lineno}' for name, node in matches)
            raise UsageError('ambiguous name: ' + names[:250] if names else 'definition not found, use --outline')
        node = matches[0][1]
        first = min([node.lineno] + [d.lineno for d in node.decorator_list])
        results = [f'{i} {lines[i-1]}' for i in range(first, node.end_lineno + 1)]
    return results or ['No matches']


def _pages(lines, budget, *, text_mode):
    """Split by approximate token count and keep each character across pages."""
    cap = budget * 3
    pages = [[]]
    left = cap
    for line in lines:
        for i in range(0, max(1, len(line)), cap):
            part = line[i:i + cap]
            if (text_mode and len(pages[-1]) >= 12) or left < len(part):
                pages.append([])
                left = cap
            pages[-1].append(part)
            left -= len(part) + 1
    return pages


def run(args, ctx):
    if not 64 <= args.budget <= 4000 or args.page < 1:
        raise UsageError('expected --budget 64..4000 and --page >= 1')
    if args.base and not args.changed:
        raise UsageError('--base needs --changed')
    path = _path(ctx.project_root, args.file)
    rel = path.relative_to(ctx.project_root).as_posix()
    raw = path.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    data = {'file': rel, 'sha256': sha}
    if args.if_sha:
        prefix = args.if_sha.lower()
        if not 12 <= len(prefix) <= 64 or set(prefix) - set('0123456789abcdef'):
            raise UsageError('expected a 12–64 digit SHA-256 prefix')
        if sha.startswith(prefix):
            return Result(NAME, summary=[f'{rel} unchanged {sha[:12]}'], data=data | {'unchanged': True})
    pages = _pages(_lines(args, raw.decode(), ctx.project_root, rel), args.budget,
                   text_mode=not ctx.json_mode)
    if args.page > len(pages):
        raise UsageError(f'only {len(pages)} page(s)')
    data.update(page=args.page, pages=len(pages))
    lines = [f'{rel} {sha[:12]} page {args.page}/{len(pages)}']
    if ctx.json_mode:
        data['content'] = '\n'.join(pages[args.page-1])
    else:
        lines.extend(pages[args.page-1])
    if args.page < len(pages):
        lines.append(f'NEXT --page {args.page + 1}')
    return Result(NAME, summary=lines, data=data)
