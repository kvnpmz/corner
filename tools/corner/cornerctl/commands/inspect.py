"""Static, bounded inspection. Never import an episode just to read its source."""

import ast
import difflib
import hashlib
import os
import re
import subprocess
from pathlib import Path

from ..config import TOOL_ROOT
from ..contract import Result
from ..errors import UsageError, RefusedError

NAME = 'inspect'
HELP = 'Python definitions, outlines, callers and diffs'
EXAMPLES = [
    ('corner inspect engine/wardrobe.py --symbol hand', 'source, including decorators'),
    ('corner inspect engine/model.py --outline --page 2', 'continue the signature list'),
    ('corner inspect engine/look.py --summary', 'module description and top-level names'),
    ('corner inspect engine/look.py --imports', 'imports including local imports'),
    ('corner inspect engine/registry.py --callers lookup', 'calls across engine, episodes and tools/corner'),
    ('corner inspect engine/look.py --changed', 'diff against Git HEAD'),
    ('corner inspect engine/look.py --changed --base saved/look.py', 'compare local copies'),
    ('corner inspect engine/model.py --budget 400 --if-sha 0123456789ab', 'omit unchanged file'),
]
OUTPUT = {'work', 'versions', 'audio', 'checks', 'media'}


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


def _python(base, skip=()):
    """Python files below base in sorted order, without caches, hidden folders, links or skip folders."""
    found = []
    for top, dirs, files in os.walk(base):
        dirs[:] = sorted(d for d in dirs if not d.startswith('.') and d != '__pycache__' and d not in skip)
        found += [Path(top, f) for f in sorted(files) if f.endswith('.py') and not Path(top, f).is_symlink()]
    return found


def _top(body):
    """Module-level statements, including those inside if, try and with blocks."""
    for node in body:
        yield node
        if isinstance(node, (ast.If, ast.Try, ast.With)):
            for block in ('body', 'orelse', 'finalbody'):
                yield from _top(getattr(node, block, []))
            for handler in getattr(node, 'handlers', []):
                yield from _top(handler.body)


def _assigned(node):
    targets = node.targets if isinstance(node, ast.Assign) else [node.target]
    return {n.id for t in targets for n in ast.walk(t) if isinstance(n, ast.Name)}


class _Program:
    """Imports resolved as the episode runner resolves them, over parsed modules shared between searches."""

    def __init__(self, path, trees):
        self.path = path
        self.trees = trees

    def tree(self, file):
        if file not in self.trees:
            try:
                self.trees[file] = ast.parse(file.read_bytes(), filename=str(file))
            except (OSError, SyntaxError, ValueError):
                self.trees[file] = None
        return self.trees[file]

    def find(self, file, module, level=0):
        """The file Python loads for the import, or None for unknown, namespace or third-party modules."""
        if level:
            base = file.parent
            for _ in range(level - 1):
                base = base.parent
            bases, parts = [base], module.split('.') if module else []
        else:
            bases, parts = self.path, module.split('.') if module else []
        if not parts:
            init = bases[0] / '__init__.py'
            return init if init.is_file() else None
        for i, part in enumerate(parts):
            package, portions = None, []
            for base in bases:
                if (base / part / '__init__.py').is_file():
                    package = base / part
                    break
                if (base / f'{part}.py').is_file():
                    return base / f'{part}.py' if i == len(parts) - 1 else None
                if (base / part).is_dir():
                    portions.append(base / part)
            if package is None and not portions:
                return None
            bases = [package] if package else portions
        init = bases[0] / '__init__.py'
        return init if len(bases) == 1 and init.is_file() else None

    def origin(self, file, name, seen=None):
        """(file, name) of the definition name means in module file, through from-imports, aliases and
        star imports, or None for a name bound by a plain import or defined outside the search path."""
        seen = set() if seen is None else seen
        tree = self.tree(file) if file else None
        if tree is None or (file, name) in seen:
            return None
        seen.add((file, name))
        stars = []
        for node in _top(tree.body):
            if isinstance(node, _DEFS) and node.name == name:
                return file, name
            if isinstance(node, (ast.Assign, ast.AnnAssign)) and name in _assigned(node):
                return file, name
            if isinstance(node, ast.Import):
                if any((a.asname or a.name.partition('.')[0]) == name for a in node.names):
                    return None
            if isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    if alias.name == '*':
                        stars.append(node)
                    elif (alias.asname or alias.name) == name:
                        sub = self.find(file, '.'.join(filter(None, [node.module, alias.name])), node.level)
                        if sub is not None:
                            return None
                        return self.origin(self.find(file, node.module, node.level), alias.name, seen)
        for node in stars:
            source = self.find(file, node.module, node.level)
            exported = self._exports(source)
            if (name in exported if exported is not None else not name.startswith('_')):
                found = self.origin(source, name, seen)
                if found:
                    return found
        return None

    def _exports(self, file):
        tree = self.tree(file) if file else None
        for node in (_top(tree.body) if tree else ()):
            if isinstance(node, ast.Assign) and '__all__' in _assigned(node):
                try:
                    return set(ast.literal_eval(node.value))
                except (ValueError, TypeError, SyntaxError):
                    return None
        return None

    def bindings(self, file, target, head, carried=None):
        """Names in file for the target module and for its head symbol, whether file imports from the
        target at all, and the parameters named carried, the way the engine passes episode modules."""
        modules, names, related = set(), set(), file == target
        tree = self.tree(file)
        params = {n.arg for n in ast.walk(tree) if isinstance(n, ast.arg) and n.arg == carried} if carried else set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if self.find(file, alias.name) == target:
                        modules.add(alias.asname or alias.name)
            elif isinstance(node, ast.ImportFrom):
                base = self.find(file, node.module, node.level)
                related = related or base == target
                for alias in node.names:
                    if alias.name == '*':
                        exported = self._exports(base)
                        if ((head in exported if exported is not None else not head.startswith('_'))
                                and self.origin(base, head) == (target, head)):
                            names.add(head)
                        continue
                    sub = self.find(file, '.'.join(filter(None, [node.module, alias.name])), node.level)
                    if sub == target:
                        modules.add(alias.asname or alias.name)
                    elif sub is None and alias.name == head and self.origin(base, head) == (target, head):
                        names.add(alias.asname or alias.name)
        if file == target:
            names.add(head)
        return modules, names, related or bool(modules), params


def _definition(tree, name):
    """'function', 'class' or 'method' when name is defined at the top of tree or as Class.method."""
    head, _, method = name.partition('.')
    for node in _top(tree.body):
        if isinstance(node, ast.ClassDef) and node.name == head:
            if not method:
                return 'class'
            if '.' not in method and any(isinstance(n, _DEFS) and n.name == method for n in node.body):
                return 'method'
        elif not method and isinstance(node, _DEFS) and node.name == head:
            return 'function'
        elif not method and isinstance(node, (ast.Assign, ast.AnnAssign)) and head in _assigned(node):
            return 'function'
    return None


def _slots(root):
    """Episode folders, oldest first."""
    return sorted((p for p in (root / 'episodes').glob('part*')
                   if re.fullmatch(r'part[1-9]\d*', p.name) and p.is_dir() and not p.is_symlink()),
                  key=lambda p: int(p.name[4:]))


def _scope(root, target):
    """(episode slot or None, files) groups to search, each resolved with that slot on the runner path."""
    slots = _slots(root)
    own = next((s for s in slots if target.is_relative_to(s)), None)
    shared = [p for p in sorted(root.glob('*.py')) if not p.is_symlink()]
    shared += _python(root / 'engine')
    shared += [p for p in [root / 'kit' / 'glb.py'] if p.is_file()]
    shared += _python(TOOL_ROOT)
    return [(own, shared)] + [(s, _python(s, OUTPUT)) for s in ([own] if own else slots)]


def _verdict(func, head, method, bound, inside):
    """'' for a resolved call of the target, '~' for one matched by name alone, None for neither.
    bound holds the modules, names, classes and parameters that mean the target in the caller."""
    modules, names, classes, params = bound
    if isinstance(func, ast.Call) and isinstance(func.func, ast.Name) and func.func.id == 'getattr':
        if (method or len(func.args) < 2 or not isinstance(func.args[1], ast.Constant)
                or func.args[1].value != head):
            return None
        owner = ast.unparse(func.args[0])
        return '' if owner in modules else '~' if owner in params else None
    if isinstance(func, ast.Name):
        return '' if not method and func.id in names else None
    if not isinstance(func, ast.Attribute) or func.attr != (method or head):
        return None
    owner = ast.unparse(func.value)
    if method:
        return '' if owner in classes or (inside and owner in ('self', 'cls')) else '~'
    return '' if owner in modules else '~' if owner in params else None


def _area(rel):
    match = re.match(r'(episodes/part\d+)/', rel)
    if match:
        return match[1]
    if rel.startswith('..'):
        return 'tools/corner'
    return rel.split('/')[0] if '/' in rel else 'root'


def _callers(args, root, path, rel, tree, lines):
    """Call sites of the definition args.callers names in path, across every program that can import it."""
    name = args.callers
    kind = _definition(tree, name)
    trees = {path: tree}
    note = []
    if kind is None and '.' not in name:
        own = next((slot for slot in _slots(root) if path.is_relative_to(slot)), None)
        program = _Program([TOOL_ROOT, root / 'engine', *([own] if own else []), root, root / 'kit'], trees)
        source, original = program.origin(path, name) or (None, name)
        if source is not None and source != path and source.is_relative_to(root):
            source_tree = program.tree(source)
            kind = _definition(source_tree, original)
            if kind:
                where = os.path.relpath(source, root)
                note = [f'{name} is imported here from {where}'
                        + (f', where it is named {original}' if original != name else '')]
                path, tree, name = source, source_tree, original
    if kind is None:
        found = [f'{n.lineno} {p[:-1] or "<module>"}: {lines[n.lineno-1].strip()}'
                 for n, p in _walk(tree) if isinstance(n, ast.Call)
                 and (ast.unparse(n.func) == name or ast.unparse(n.func).endswith('.' + name))]
        return [f'{name} is not defined in {rel}; call sites in this file only'] + (found or ['No matches'])
    head, _, method = name.partition('.')
    leaf = (method or head).encode()
    groups = _scope(root, path)
    carried = path.stem if any(slot and path.parent == slot for slot, _ in groups) else None
    sites = {}
    for slot, files in groups:
        program = _Program([TOOL_ROOT, root / 'engine', *([slot] if slot else []), root, root / 'kit'], trees)
        for file in files:
            if file != path and leaf not in file.read_bytes():
                continue
            caller = program.tree(file)
            if caller is None:
                continue
            modules, names, related, params = program.bindings(file, path, head, carried)
            if not (modules or names or params or (method and related)):
                continue
            bound = (modules, names, names | {f'{m}.{head}' for m in modules}, params)
            text = None
            for node, prefix in _walk(caller):
                if isinstance(node, ast.Call):
                    items = [(node, node.func)]
                elif isinstance(node, _DEFS):
                    items = [(d, d) for d in node.decorator_list if not isinstance(d, ast.Call)]
                else:
                    continue
                for item, func in items:
                    mark = _verdict(func, head, method, bound, file == path and prefix.startswith(head + '.'))
                    if mark is None:
                        continue
                    if text is None:
                        text = file.read_text(errors='replace').splitlines()
                    where = os.path.relpath(file, root)
                    code = text[item.lineno - 1].strip() if item.lineno <= len(text) else ''
                    sites[(where, item.lineno, item.col_offset)] = (
                        f'{mark}{where}:{item.lineno} {prefix[:-1] or "<module>"}: {code}')
    order = sorted(sites, key=lambda k: (k[0] != os.path.relpath(path, root), *k))
    found = [sites[k] for k in order]
    areas = {}
    for where, _, _ in order:
        areas[_area(where)] = areas.get(_area(where), 0) + 1
    files = len({k[0] for k in order})
    summary = (f'{len(found)} call{"s" * (len(found) != 1)} in {files} file{"s" * (files != 1)}: '
               + ', '.join(f'{n} {a}' for a, n in sorted(areas.items())) if found
               else 'No calls in the engine, episodes or tools/corner')
    hint = ['~ marks a call matched by name alone, its receiver unresolved'] if any(s.startswith('~') for s in found) else []
    return note + [summary] + hint + found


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
    if args.callers:
        return _callers(args, root, root / rel, rel, tree, lines)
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
