#!/usr/bin/env python3
"""Index of the live Python for agent sessions: run bare to write REPO_MAP.txt, --check to fail when it is stale, covers root scripts, engine/ and the newest partN/ without frozen/ or runtime/, capped at 4,000 tokens.

    python3 -B repo_map.py           regenerate REPO_MAP.txt
    python3 -B repo_map.py --check   exit 1 if REPO_MAP.txt is stale or over budget

The map is built from source with ast alone: no project imports, clocks or
absolute paths, and every list is sorted, so the same tree always yields the
same bytes. Never edit REPO_MAP.txt by hand.

All of the project's Python is several times the token budget, so the map
lists in full only the live code named in FILMMAKING.md: root scripts,
engine/, the newest partN/ (without its frozen/ snapshot or vendored
runtime/), audio/mix_partN.py and kit/glb.py, which engine/rig.py imports.
Each file gets one wrapped line of "lineno name(params)" entries for its
classes, functions and methods (as Class.name). Defs inside function bodies
are only counted. When the map with parameter lists would exceed the budget
they are left out and the entries are "lineno name". The directories holding
every other Python file are named at the end.
"""
import argparse
import ast
import collections
import difflib
import itertools
import os
import re
import sys
import textwrap
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MAP = ROOT / "REPO_MAP.txt"
BUDGET = 4000  # tokens, as counted by estimate_tokens()
WIDTH = 100
UNSCANNED = {"out", "to_be_deleted", "__pycache__"}  # generated, quarantined, cache
SEALED = {"frozen", "runtime"}  # release snapshots and vendored packages
EXTRA = ("kit/glb.py",)  # engine/rig.py puts kit/ on sys.path and imports glb
DEFS = (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)


def natural(text):
    """Sort key that puts part9 before part10, with the raw text as tie-break."""
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", text)], text


def python_files():
    """Relative paths of every .py file, skipping symlinks and hidden or unscanned dirs."""
    found = []
    for top, dirs, files in os.walk(ROOT, onerror=lambda error: sys.exit(f"cannot scan: {error}")):
        dirs[:] = [d for d in dirs if d not in UNSCANNED and not d.startswith(".")]
        for name in files:
            path = Path(top, name)
            if name.endswith(".py") and not path.is_symlink():
                found.append(path.relative_to(ROOT).as_posix())
    return sorted(found, key=natural)


def newest_episode(paths):
    """Highest N whose partN/ has Python of its own, not just frozen or vendored copies."""
    found = [int(m[1]) for p in paths if (m := re.fullmatch(r"part(\d+)/(.+)", p))
             and SEALED.isdisjoint(m[2].split("/")[:-1])]
    return max(found, default=None)


def is_live(path, episode):
    """True for the files the map lists entry by entry."""
    parts = path.split("/")
    if len(parts) == 1 or parts[0] == "engine":
        return True
    if parts[0] == f"part{episode}":
        return SEALED.isdisjoint(parts[1:-1])
    return path in (f"audio/mix_part{episode}.py", *EXTRA)


def group(path):
    """Footer bucket: the top directory, or the frozen/ or runtime/ dir holding the file."""
    parts = path.split("/")
    for i, part in enumerate(parts[:-1]):
        if part in SEALED:
            return "/".join(parts[:i + 1]) + "/"
    return parts[0] + "/"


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


def wrap(head, entries):
    """'head: a; b; c' broken between entries at WIDTH, continuation lines indented."""
    lines = [head + (":" if entries else "")]
    for i, text in enumerate(entries):
        if i and len(lines[-1]) + 2 + len(text) > WIDTH:
            lines[-1] += ";"
            lines.append("  " + text)
        else:
            lines[-1] += ("; " if i else " ") + text
    return lines


def render(brief=False):
    """The full text of REPO_MAP.txt, without parameter lists when brief."""
    paths = python_files()
    episode = newest_episode(paths)
    body, count = [], collections.Counter()
    for path in (p for p in paths if is_live(p, episode)):
        count["files"] += 1
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                tree = ast.parse((ROOT / path).read_bytes(), path)
        except (SyntaxError, ValueError) as error:
            line = getattr(error, "lineno", "?")
            body.append(f"{path}: not parsed ({type(error).__name__}, line {line})")
            continue
        listed = list(outline(tree))
        for _, node in listed:
            count["classes" if isinstance(node, ast.ClassDef) else "functions"] += 1
        count["inner"] += sum(isinstance(n, DEFS) for n in ast.walk(tree)) - len(listed)
        body += wrap(path, [entry(name, node, brief) for name, node in listed])
    others = sorted({group(p) for p in paths if not is_live(p, episode)}, key=natural)
    part = f"part{episode}"
    head = [
        "# REPO_MAP.txt: index of the Corner's live Python, generated by repo_map.py. Do not edit.",
        "# Update: python3 -B repo_map.py   Check (exit 1 when stale): python3 -B repo_map.py --check",
        f"# Scope: root *.py, engine/, {part}/ minus frozen/ and runtime/, audio/mix_{part}.py, "
        + ", ".join(EXTRA),
        f"# {count['files']} files, {count['classes']} classes, {count['functions']} functions."
        f" Entries: lineno name{'' if brief else '(params)'}; methods as Class.name.",
        f"# The {count['inner']} defs nested inside function bodies are not listed.",
        *(["# Parameter lists are left out: with them the map would exceed its token budget."]
          if brief else []),
        "",
    ]
    foot = ["", *textwrap.wrap(
        "Other Python, not mapped (historical, frozen or vendored), is in: " + ", ".join(others)
        + ". Not scanned: out/, to_be_deleted/.", WIDTH, initial_indent="# ",
        subsequent_indent="# ", break_long_words=False, break_on_hyphens=False)]
    return "\n".join(head + body + foot) + "\n"


def estimate_tokens(text):
    """Deliberately high token count from the stdlib alone: one per line break, per
    symbol, per 3 digits and per 6 letters of a word."""
    count = text.count("\n")
    for piece in re.findall(r"[A-Za-z]+|\d+|\S", text):
        count += -(-len(piece) // (6 if piece[0].isalpha() else 3 if piece[0].isdigit() else 1))
    return count


def main(argv=None):
    parser = argparse.ArgumentParser(description="Write or check REPO_MAP.txt.")
    parser.add_argument("--check", action="store_true",
                        help="exit 1 if REPO_MAP.txt differs from a fresh render or is over budget")
    check = parser.parse_args(argv).check
    text = render()
    if estimate_tokens(text) > BUDGET:
        text = render(brief=True)
    data, tokens = text.encode(), estimate_tokens(text)
    if tokens > BUDGET:
        sys.exit(f"repo map would be ~{tokens} tokens, over the {BUDGET} budget; narrow the scope")
    if not check:
        MAP.write_bytes(data)
        print(f"wrote {MAP.name}: {len(data)} bytes, ~{tokens} tokens")
        return
    old = MAP.read_bytes() if MAP.exists() else b""
    if old != data:
        diff = difflib.unified_diff(old.decode(errors="replace").splitlines(), text.splitlines(),
                                    f"{MAP.name} (on disk)", f"{MAP.name} (from source)",
                                    lineterm="", n=0)
        sys.stderr.writelines(line + "\n" for line in itertools.islice(diff, 40))
        sys.exit(f"{MAP.name} is out of date; run: python3 -B repo_map.py")
    print(f"{MAP.name} is current: {len(data)} bytes, ~{tokens} tokens")


if __name__ == "__main__":
    main()
