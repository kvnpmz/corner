#!/usr/bin/env python3
"""List relative links in Markdown files that point at nothing.

  check_links.py FILE_OR_FOLDER...

Web links, mail links and links to a heading in the same page are skipped, and so
are links inside code. Prints file:line: target for each missing target and exits 1
when there are any.
"""
import argparse
import os
import re
import sys
from urllib.parse import unquote

INLINE = re.compile(r"!?\[(?:[^\[\]]|\[[^\[\]]*\])*\]\(\s*(<[^>]*>|[^)\s]+)(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^)]*\)))?\s*\)")
REFERENCE = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*(<[^>]*>|\S+)")
FENCE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
CODE = re.compile(r"(`+)(.+?)\1")
SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
SKIP = {".git", "node_modules", "venv", ".venv", "__pycache__"}


def markdown_files(paths):
    found = []
    for path in paths:
        if os.path.isdir(path):
            for base, folders, files in os.walk(path):
                folders[:] = sorted(folder for folder in folders if folder not in SKIP)
                found.extend(os.path.join(base, name) for name in sorted(files) if name.endswith(".md"))
        else:
            found.append(path)
    return found


def links(text):
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        mark = FENCE.match(line)
        if fence:
            if mark and mark.group(1)[0] == fence[0] and len(mark.group(1)) >= len(fence) and not line.strip(" `~"):
                fence = None
            continue
        if mark:
            fence = mark.group(1)
            continue
        plain = CODE.sub(lambda match: " " * len(match.group(0)), line)
        for match in INLINE.finditer(plain):
            yield number, match.group(1)
        match = REFERENCE.match(plain)
        if match:
            yield number, match.group(1)


def target_of(raw):
    value = raw.strip()
    if value.startswith("<") and value.endswith(">"):
        value = value[1:-1].strip()
    if not value or value.startswith("#") or SCHEME.match(value):
        return None
    value = value.split("#", 1)[0].split("?", 1)[0]
    return unquote(value) if value else None


def main(argv=None):
    parser = argparse.ArgumentParser(prog="check_links.py", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("paths", nargs="+")
    args = parser.parse_args(argv)
    files = markdown_files(args.paths)
    checked = 0
    missing = []
    for path in files:
        try:
            with open(path, encoding="utf-8", errors="replace") as handle:
                text = handle.read()
        except OSError as error:
            missing.append(f"{path}: can't read it, {error.strerror}")
            continue
        for number, raw in links(text):
            target = target_of(raw)
            if target is None:
                continue
            checked += 1
            full = target if target.startswith("/") else os.path.join(os.path.dirname(path), target)
            if not os.path.lexists(full):
                missing.append(f"{path}:{number}: {raw}")
    for line in missing:
        print(line)
    print(f"{checked} links in {len(files)} files, {len(missing)} missing", file=sys.stderr)
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main())
