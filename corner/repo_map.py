#!/usr/bin/env python3
"""Index of the live Python for agent sessions: run bare to write REPO_MAP.txt, --check to fail when it is stale, covers root scripts, engine/, kit/glb.py and the newest forked episode, capped at 4,000 tokens.

    python3 -B repo_map.py           regenerate REPO_MAP.txt
    python3 -B repo_map.py --check   exit 1 if REPO_MAP.txt is stale or over budget
    python3 -B repo_map.py 26        print Part 26's map without touching the shared file

The map is built from source with ast alone: no project imports, clocks or
absolute paths, and every list is sorted, so the same tree always yields the
same bytes. Never edit REPO_MAP.txt by hand. corner fork rebuilds it.

All of the project's Python is several times the token budget, so the map
lists only the live code named in FILMMAKING.md: root scripts, engine/,
kit/glb.py, which engine/rig.py imports, and the newest episode corner fork
stamped with contract.toml. That episode's slot output directories and its
files still byte-identical to the fork templates are left out. Each file gets
one wrapped line of "lineno name(params)" entries for its classes, functions
and methods (as Class.name). Defs inside function bodies are only counted.
When the map would exceed the budget, parameter lists go first, then the
episode's entries, then every entry but the file name.

The footer names what the body leaves out and the links a search for an
import cannot follow: files run by path, star imports, imports of computed
names, sys.path changes, the episode modules the engine imports and the
optional episode hooks that the engine and the fork templates read with
getattr or hasattr.
"""
import argparse
import ast
import collections
import contextlib
import difflib
import fcntl
import itertools
import os
import re
import sys
import tempfile
import textwrap
import tomllib
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NAME = "REPO_MAP.txt"
BUDGET = 4000
WIDTH = 100
UNSCANNED = {"__pycache__"}
OUTPUT = {"work", "versions", "audio", "checks", "media"}
EXTRA = ("kit/glb.py",)
AUTHORED = ("staging",)
DEFS = (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
LEVELS = ("params", "names", "episode files", "files")
RUNNERS = {"run_path", "runpy.run_path", "run_module", "runpy.run_module"}
IMPORTERS = {"import_module", "importlib.import_module", "__import__"}
PATHS = {"sys.path.insert", "sys.path.append"}
HOOKS = {"getattr", "hasattr"}


def natural(text):
    """Sort key that puts part9 before part10, with the raw text as tie-break."""
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", text)], text


def listing(names):
    """'a', 'a and b' or 'a, b and c'."""
    names = list(names)
    return ", ".join(names[:-1]) + " and " + names[-1] if len(names) > 1 else "".join(names)


def python_files(root, current):
    """Scan only the selected production. Siblings may move to the archive during this walk."""
    found = []
    for top, dirs, files in os.walk(root, onerror=lambda error: sys.exit(f"cannot scan: {error}")):
        dirs[:] = [d for d in dirs if d not in UNSCANNED and not d.startswith(".")]
        if Path(top) == root / "episodes":
            dirs[:] = [d for d in dirs if current and d == f"part{current}"]
        if Path(top).is_relative_to(root / "episodes"):
            dirs[:] = [d for d in dirs if d not in OUTPUT]
        for name in files:
            path = Path(top, name)
            if name.endswith(".py") and not path.is_symlink():
                found.append(path.relative_to(root).as_posix())
    return sorted(found, key=natural)


def forked(root):
    """Numbers of the episodes corner fork stamped with contract.toml, oldest first."""
    base = root / "episodes"
    numbers = []
    for slot in (base.iterdir() if base.is_dir() and not base.is_symlink() else ()):
        match = re.fullmatch(r"part([1-9]\d*)", slot.name)
        if match and slot.is_dir() and not slot.is_symlink() and (slot / "contract.toml").is_file():
            numbers.append(int(match[1]))
    return sorted(numbers)


def contract(root, n):
    """Contract stamped on episode n, or for None the CURRENT one corner fork installs next."""
    try:
        if n is None:
            tree = ast.parse((root.parent / "tools/corner/cornerctl/contracts.py").read_bytes())
            name = next((node.value.value for node in tree.body if isinstance(node, ast.Assign)
                         and [ast.unparse(t) for t in node.targets] == ["CURRENT"]
                         and isinstance(node.value, ast.Constant)), None)
        else:
            name = tomllib.loads((root / f"episodes/part{n}/contract.toml").read_text()).get("contract")
    except (OSError, SyntaxError, ValueError):
        name = None
    return name if isinstance(name, str) and re.fullmatch(r"[\w.-]+", name) else None


def templates(root, name):
    """{relative path: bytes} of the Python templates corner fork installs for contract name."""
    base = root.parent / "tools/corner/templates" / name if name else None
    if base is None or base.is_symlink() or not base.is_dir():
        return {}
    return {p.relative_to(base).as_posix(): p.read_bytes() for p in sorted(base.rglob("*.py"))
            if p.is_file() and not p.is_symlink() and UNSCANNED.isdisjoint(p.parts)}


def copies(root, n, tmpl):
    """Paths in episode n still byte-identical to the template corner fork wrote there."""
    slot = f"episodes/part{n}/"
    found = set()
    for rel, data in tmpl.items():
        path = root / slot / rel
        if path.is_file() and not path.is_symlink() and path.read_bytes() == data.replace(b"@N@", str(n).encode()):
            found.add(slot + rel)
    return found


def parse(data, name):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return ast.parse(data, name)


def located(dirs, name):
    """True when an import of the top-level name would find a module or a folder in dirs."""
    return any((d / f"{name}.py").is_file() or (d / name).is_dir() for d in dirs)


def tops(tree):
    """Top-level names of every absolute import in tree."""
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(a.name.partition(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names.add(node.module.partition(".")[0])
    return names


def bound(tree, modules):
    """Local name -> episode module, for each plain import of one of modules and each function
    parameter named after one, which is how the engine passes play and mix around."""
    found = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                top = alias.name.partition(".")[0]
                if top in modules:
                    found[alias.asname or top] = alias.name if alias.asname else top
        elif isinstance(node, ast.arg) and node.arg in modules:
            found.setdefault(node.arg, node.arg)
    return found


def hooks(tree, modules):
    """(module, name) for getattr(m, "name", ...) and hasattr(m, "name") on episode modules,
    including m bound by a loop over a tuple of them."""
    found = set()

    def visit(node, loops):
        if (isinstance(node, (ast.For, ast.AsyncFor)) and isinstance(node.target, ast.Name)
                and isinstance(node.iter, (ast.Tuple, ast.List)) and node.iter.elts
                and all(isinstance(e, ast.Name) and e.id in modules for e in node.iter.elts)):
            loops = {**loops, node.target.id: [modules[e.id] for e in node.iter.elts]}
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in HOOKS
                and len(node.args) >= 2 and isinstance(node.args[0], ast.Name)
                and isinstance(node.args[1], ast.Constant) and isinstance(node.args[1].value, str)):
            owner = node.args[0].id
            for module in loops.get(owner) or ([modules[owner]] if owner in modules else []):
                found.add((module, node.args[1].value))
        for child in ast.iter_child_nodes(node):
            visit(child, loops)

    visit(tree, {})
    return found


def forwards(tree, modules):
    """Episode modules that a module-level __getattr__ hands unknown names to."""
    found = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == "__getattr__":
            for call in ast.walk(node):
                if (isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id == "getattr"
                        and call.args and isinstance(call.args[0], ast.Name) and call.args[0].id in modules):
                    found.add(modules[call.args[0].id])
    return found


def scoped(tree):
    """(node, enclosing qualified def or '<module>') for every node below tree."""
    stack = [(tree, "")]
    while stack:
        node, prefix = stack.pop()
        for child in ast.iter_child_nodes(node):
            yield child, prefix[:-1] or "<module>"
            stack.append((child, prefix + child.name + "." if isinstance(child, DEFS) else prefix))


def loaded(root, path, arg):
    """Project-relative file named by a run_path argument built from __file__ and string parts."""
    text = ast.unparse(arg)
    strings = sorted((c for c in ast.walk(arg) if isinstance(c, ast.Constant) and isinstance(c.value, str)),
                     key=lambda c: (c.lineno, c.col_offset))
    ups = sum(isinstance(n, ast.Attribute) and n.attr == "parent" for n in ast.walk(arg)) - 1
    if "__file__" not in text or "parents" in text or not strings or ups < 0:
        return None
    base = Path(path).parent
    for _ in range(ups):
        base = base.parent
    rel = os.path.normpath(base.joinpath(*(c.value for c in strings)).as_posix())
    return rel if not rel.startswith("..") and (root / rel).is_file() else None


def links(root, trees, shared, slot, tmpl, names):
    """Footer sentences for the links a search for an import misses, every list sorted."""
    runs, computed, added, stars = [], [], [], collections.defaultdict(set)
    for path, tree in trees.items():
        for node, scope in scoped(tree):
            if isinstance(node, ast.ImportFrom) and any(a.name == "*" for a in node.names):
                stars["." * node.level + (node.module or "")].add(path)
            if not isinstance(node, ast.Call) or not node.args:
                continue
            func = ast.unparse(node.func)
            if func in RUNNERS:
                target = loaded(root, path, node.args[0])
                runs.append((path, node.lineno, scope, target or ast.unparse(node.args[0])))
            elif func in IMPORTERS:
                computed.append((path, node.lineno, scope, textwrap.shorten(ast.unparse(node), 60)))
            elif func in PATHS and isinstance(node.args[-1], ast.Constant) and isinstance(node.args[-1].value, str):
                added.append((path, node.lineno, node.args[-1].value))
    out = [f"{p}:{n} {s} runs {t} by path." for p, n, s, t in sorted(runs)]
    if stars:
        out.append("Star imports: " + "; ".join(
            f"from {m} into {listing(sorted(stars[m], key=natural))}" for m in sorted(stars)) + ".")
    out += [f"{p}:{n} {s} imports from a string: {c}." for p, n, s, c in sorted(computed)]
    known = shared + ([slot] if slot else [])
    for path, line, folder in sorted(added):
        found = sorted({m for tree in trees.values() for m in tops(tree)
                        if m not in names and not located(known, m) and located([root / folder], m)})
        out.append(f"{path}:{line} puts {folder} on sys.path" + (f" for import {listing(found)}." if found else "."))
    common = {p: t for p, t in trees.items() if not p.startswith("episodes/")}
    imported = sorted({m for tree in common.values() for m in tops(tree) if m in names})
    if imported:
        out.append(f"Engine imports of {listing(imported)} load the episode's files.")
    sources = list(common.items())
    for rel, data in sorted(tmpl.items()):
        with contextlib.suppress(SyntaxError, ValueError):
            sources.append((f"the fork's {rel}", parse(data, rel)))
    pairs, forwarded = set(), set()
    for label, tree in sources:
        modules = bound(tree, names)
        pairs |= hooks(tree, modules)
        forwarded |= {(label, m) for m in forwards(tree, modules)}
    grouped = collections.defaultdict(set)
    for module, hook in pairs:
        grouped[module].add(hook)
    if grouped:
        out.append("Optional episode hooks, read with getattr or hasattr: " + "; ".join(
            f"{m} {' '.join(sorted(grouped[m]))}" for m in sorted(grouped)) + ".")
    out += [f"{label[0].upper()}{label[1:]} passes any other name to {m} (module __getattr__)."
            for label, m in sorted(forwarded)]
    return out


def outline(node, prefix=""):
    """(qualified name, node) for classes and functions outside function bodies, in source order."""
    for child in ast.iter_child_nodes(node):
        if isinstance(child, DEFS):
            yield prefix + child.name, child
            if isinstance(child, ast.ClassDef):
                yield from outline(child, prefix + child.name + ".")
        else:
            yield from outline(child, prefix)


def default(node):
    """'=value' for a short default, '=...' for a long one, '' for none."""
    if node is None:
        return ""
    text = ast.unparse(node)
    return "=" + (text if len(text) <= 12 else "...")


def parameters(args):
    """The parameter list as written, with short defaults and the / and * markers."""
    positional = args.posonlyargs + args.args
    defaults = [None] * (len(positional) - len(args.defaults)) + args.defaults
    out = [a.arg + default(d) for a, d in zip(positional, defaults)]
    if args.posonlyargs:
        out.insert(len(args.posonlyargs), "/")
    if args.vararg or args.kwonlyargs:
        out.append("*" + (args.vararg.arg if args.vararg else ""))
    out += [a.arg + default(d) for a, d in zip(args.kwonlyargs, args.kw_defaults)]
    if args.kwarg:
        out.append("**" + args.kwarg.arg)
    return ", ".join(out)


def entry(name, node, brief=False):
    """'lineno [@decorator] [class|async] name(params)', or name alone when brief."""
    words = [str(node.lineno)]
    for d in node.decorator_list:
        d = d.func if isinstance(d, ast.Call) else d
        words.append("@" + (d.attr if isinstance(d, ast.Attribute) else getattr(d, "id", "...")))
    if isinstance(node, ast.ClassDef):
        bases = ", ".join(ast.unparse(b) for b in node.bases)
        return " ".join(words + ["class", name + (f"({bases})" if bases else "")])
    if isinstance(node, ast.AsyncFunctionDef):
        words.append("async")
    return " ".join(words + [name if brief else f"{name}({parameters(node.args)})"])


def wrap(head, entries, sep="; "):
    """'head: a; b; c', or 'head: a b c' for sep ' ', broken between entries at WIDTH with
    continuation lines indented."""
    lines = [head + (":" if entries else "")]
    for i, text in enumerate(entries):
        if i and len(lines[-1]) + len(sep) + len(text) > WIDTH:
            lines[-1] += sep.rstrip()
            lines.append("  " + text)
        else:
            lines[-1] += (sep if i else " ") + text
    return lines


def comment(text, bullet=False):
    """text as '# ' lines wrapped at WIDTH, as a '# - ' item with indented continuations when bullet."""
    return textwrap.wrap(text, WIDTH, initial_indent="# - " if bullet else "# ",
                         subsequent_indent="#   " if bullet else "# ",
                         break_long_words=False, break_on_hyphens=False)


def scan(root, episode=None):
    """Everything render needs, read once: listed files and trees, counts and footer sentences."""
    numbers = forked(root)
    if episode is not None and episode not in numbers:
        raise ValueError(f"Part {episode} is not a forked episode in episodes/")
    current = episode if episode is not None else (numbers[-1] if numbers else None)
    paths = python_files(root, current)
    slot = f"episodes/part{current}/" if current else None
    name = contract(root, current)
    tmpl = templates(root, name)
    left = copies(root, current, tmpl) if current else set()
    others = {f"episodes/part{n}/" for n in numbers if n != current}
    listed, groups = [], set()
    for path in paths:
        if "/" not in path or path.startswith("engine/") or path in EXTRA or (slot and path.startswith(slot)):
            if path not in left:
                listed.append(path)
        else:
            groups.add(path.split("/")[0] + "/")
    trees, count = {}, collections.Counter()
    for path in listed:
        try:
            trees[path] = parse((root / path).read_bytes(), path)
        except (SyntaxError, ValueError) as error:
            trees[path] = f"not parsed ({type(error).__name__}, line {getattr(error, 'lineno', '?')})"
            continue
        defs = list(outline(trees[path]))
        for _, node in defs:
            count["classes" if isinstance(node, ast.ClassDef) else "functions"] += 1
        count["inner"] += sum(isinstance(n, DEFS) for n in ast.walk(trees[path])) - len(defs)
    shared = [root.parent / "tools/corner", root / "engine", root]
    modules = {Path(rel).stem for rel in tmpl if "/" not in rel} | set(AUTHORED)
    if current:
        modules |= {p.stem for p in (root / slot).glob("*.py")}
    modules = {m for m in modules if not located(shared, m)}
    parsed = {p: t for p, t in trees.items() if not isinstance(t, str)}
    foot = []
    if left:
        foot += comment(f"Not listed, unchanged from ../tools/corner/templates/{name}/: "
                        f"{listing(sorted(p.removeprefix(slot) for p in left))}.")
    if others:
        foot += comment(f"Also forked, not listed: {listing(sorted(others, key=natural))}.")
    found = links(root, parsed, shared, root / slot if slot else None, tmpl, modules)
    if found:
        foot.append("# Links an import search misses:")
        for sentence in found:
            foot += comment(sentence, bullet=True)
    foot += comment("Callers in the engine, episodes and tools/corner, resolved on the runner's path"
                    " (tools/corner, engine, episode, project root): corner inspect FILE.py --callers NAME.")
    if groups:
        foot += comment("Other Python: " + ", ".join(sorted(groups, key=natural)) + ".")
    return dict(listed=listed, trees=trees, count=count, slot=slot, foot=foot, episode=episode)


def render(info, level="params"):
    """The full text of REPO_MAP.txt at one of LEVELS."""
    brief, slot, count = level != "params", info["slot"], info["count"]
    body = []
    for path in info["listed"]:
        tree = info["trees"][path]
        if isinstance(tree, str):
            body.append(f"{path}: {tree}")
        elif level == "files" or (level == "episode files" and slot and path.startswith(slot)):
            body.append(path)
        else:
            body += wrap(path, [entry(name, node, brief) for name, node in outline(tree)], " " if brief else "; ")
    episode = info["episode"]
    label = "the selected episode" if episode else "the newest forked episode"
    scope = ("root *.py, engine/, kit/glb.py and " + slot + f", {label}, less its"
             " slot output and unchanged templates" if slot else
             "root *.py, engine/ and kit/glb.py. No episode is forked; corner fork adds the new one")
    head = [
        "# REPO_MAP.txt: index of the Corner's live Python, generated by repo_map.py. Do not edit.",
        (f"# View again: python3 -B repo_map.py {episode}" if episode else
         "# Update: python3 -B repo_map.py   Check (exit 1 when stale): python3 -B repo_map.py --check"),
        *comment(f"Scope: {scope}."),
        f"# {len(info['listed'])} files, {count['classes']} classes, {count['functions']} functions."
        f" Entries: {'lineno name, space separated' if brief else 'lineno name(params)'};"
        " methods as Class.name.",
    ]
    if level == "files":
        head.append("# Only filenames fit the budget. Use corner inspect for definitions.")
    else:
        head.append(f"# The {count['inner']} defs nested inside function bodies are not listed.")
        if brief:
            head.append("# Parameter lists are left out: with them the map would exceed its token budget.")
        if level == "episode files" and slot:
            head.append(f"# Only file names are listed for {slot}: use corner inspect FILE.py --outline.")
    return "\n".join(head + [""] + body + [""] + info["foot"]) + "\n"


def estimate_tokens(text):
    """Deliberately high token count from the stdlib alone: one per line break, per
    symbol, per 3 digits and per 6 letters of a word."""
    count = text.count("\n")
    for piece in re.findall(r"[A-Za-z]+|\d+|\S", text):
        count += -(-len(piece) // (6 if piece[0].isalpha() else 3 if piece[0].isdigit() else 1))
    return count


def build(root=ROOT, episode=None):
    """(text, tokens, episode slot) at the most detailed level within the budget, else the plainest."""
    info = scan(root, episode)
    for level in LEVELS:
        text = render(info, level)
        tokens = estimate_tokens(text)
        if tokens <= BUDGET:
            break
    return text, tokens, info["slot"]


def write(path, data):
    """Replace path atomically, keeping its owner and mode, or the folder's owner and 0644 when new."""
    try:
        old = path.stat()
        mode, owner = old.st_mode & 0o777, (old.st_uid, old.st_gid)
    except FileNotFoundError:
        folder = path.parent.stat()
        mode, owner = 0o644, (folder.st_uid, folder.st_gid)
    handle, temp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(handle, "wb") as out:
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
        os.chmod(temp, mode)
        if owner != (os.geteuid(), os.getegid()):
            with contextlib.suppress(PermissionError):
                os.chown(temp, *owner)
        os.replace(temp, path)
    except BaseException:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(temp)
        raise


def main(argv=None, root=ROOT):
    parser = argparse.ArgumentParser(description="Write or check REPO_MAP.txt.")
    parser.add_argument("--check", action="store_true",
                        help="exit 1 if REPO_MAP.txt differs from a fresh render or is over budget")
    parser.add_argument("episode", type=int, nargs="?", metavar="N",
                        help="print a forked episode's map to stdout only (default file uses newest)")
    args = parser.parse_args(argv)
    if args.episode is not None:
        if args.check:
            parser.error("--check applies only to the shared map")
        try:
            text, tokens, _ = build(root, args.episode)
        except ValueError as exc:
            parser.error(str(exc))
        if tokens > BUDGET:
            sys.exit(f"repo map would be ~{tokens} tokens, over the {BUDGET} budget")
        sys.stdout.write(text)
        return
    # Serialize scan through replace so an older fork/release cannot publish last.
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_SH if args.check else fcntl.LOCK_EX)
        shared_map(root, args.check)
    finally:
        os.close(fd)


def shared_map(root, check):
    text, tokens, slot = build(root)
    data, path = text.encode(), root / NAME
    if tokens > BUDGET:
        sys.exit(f"repo map would be ~{tokens} tokens, over the {BUDGET} budget; narrow the scope")
    old = path.read_bytes() if path.is_file() else b""
    detail = f"{len(data)} bytes, ~{tokens} tokens, " + (f"lists {slot}" if slot else "no episode forked")
    if not check:
        if old != data:
            write(path, data)
        print(f"{'wrote' if old != data else 'unchanged'} {NAME}: {detail}")
        return
    if old != data:
        diff = difflib.unified_diff(old.decode(errors="replace").splitlines(), text.splitlines(),
                                    f"{NAME} (on disk)", f"{NAME} (from source)",
                                    lineterm="", n=0)
        sys.stderr.writelines(line + "\n" for line in itertools.islice(diff, 40))
        sys.exit(f"{NAME} is out of date; run: python3 -B repo_map.py")
    print(f"{NAME} is current: {detail}")


if __name__ == "__main__":
    main()
