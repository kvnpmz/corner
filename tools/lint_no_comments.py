#!/usr/bin/env python3
"""Ratchet lint: fail when a code comment is added to the active source tree."""
from __future__ import annotations

import argparse
import io
import json
import re
import sys
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "tools" / "comment_baseline.json"

GLOBS = [
    "assets/*.py",
    "make_baseball.py",
    "shorts/scripts/*.py",
    "shorts/scene/*.mjs",
    "shorts/scene/*.html",
    "shorts/shorts.yaml",
    "shorts/_templates/*.yaml",
    "tools/ensure_craft.py",
    "tools/goose/config.yaml",
    "tools/goose/permission.yaml",
    "tools/goose/restore.sh",
    "tools/goose/recipes/*.yaml",
    "tools/goose/recipes/*.yml",
    "tools/goose/recipes/bin/*.py",
    "tools/goose/recipes/pair/*.py",
    "tools/goose/recipes/egm/goldfish.yaml",
]

ALLOWED = re.compile(
    r"^(?:#!|#\s*(?:noqa|type:|pragma:|fmt:|isort:|pylint:|ruff:|mypy:|nosec|nosemgrep)\b)",
    re.IGNORECASE,
)


def targets() -> list[Path]:
    found = set()
    for pattern in GLOBS:
        found.update(ROOT.glob(pattern))
    return sorted(p for p in found if p.is_file())


def allowed(text: str) -> bool:
    return bool(ALLOWED.match(text.strip()))


def python_comments(text: str) -> list[tuple[int, str]]:
    out = []
    try:
        tokens = tokenize.generate_tokens(io.StringIO(text).readline)
        for token in tokens:
            if token.type == tokenize.COMMENT and not allowed(token.string):
                out.append((token.start[0], token.string.strip()))
    except (tokenize.TokenError, IndentationError):
        pass
    return out


def shell_comments(text: str) -> list[tuple[int, str]]:
    out = []
    i = 0
    line = 1
    quote = ""
    escaped = False
    while i < len(text):
        ch = text[i]
        if ch == "\n":
            line += 1
        if escaped:
            escaped = False
            i += 1
            continue
        if quote:
            if ch == "\\" and quote == '"':
                escaped = True
            elif ch == quote:
                quote = ""
            i += 1
            continue
        if ch in ("'", '"'):
            quote = ch
            i += 1
            continue
        if ch == "#" and (i == 0 or text[i - 1] in " \t\n"):
            j = i
            while j < len(text) and text[j] != "\n":
                j += 1
            value = text[i:j].strip()
            if not allowed(value):
                out.append((line, value))
            i = j
            continue
        i += 1
    return out


def yaml_block_scalar(line: str) -> bool:
    stripped = line.strip()
    if ":" not in stripped:
        return False
    value = stripped.split(":", 1)[1].lstrip()
    return bool(re.match(r"^[|>][+-]?\d?", value))


def yaml_comments(text: str) -> list[tuple[int, str]]:
    out = []
    block_indent = None
    for lineno, line in enumerate(text.splitlines(), 1):
        stripped = line.lstrip()
        indent = len(line) - len(stripped)
        if block_indent is not None:
            if not stripped or indent > block_indent:
                continue
            block_indent = None
        if yaml_block_scalar(line):
            block_indent = indent
            continue
        i = 0
        quote = ""
        escaped = False
        while i < len(line):
            ch = line[i]
            if escaped:
                escaped = False
                i += 1
                continue
            if quote:
                if ch == "\\" and quote == '"':
                    escaped = True
                elif ch == quote:
                    quote = ""
                i += 1
                continue
            if ch in ("'", '"'):
                quote = ch
                i += 1
                continue
            if ch == "#" and (i == 0 or line[i - 1] in " \t"):
                value = line[i:].strip()
                if not allowed(value):
                    out.append((lineno, value))
                break
            i += 1
    return out


def js_comments(text: str, html: bool = False) -> list[tuple[int, str]]:
    out = []
    i = 0
    line = 1
    quote = ""
    escaped = False
    template = False
    while i < len(text):
        ch = text[i]
        if ch == "\n":
            line += 1
        if html and text.startswith("<!--", i):
            start = line
            j = text.find("-->", i + 4)
            if j == -1:
                j = len(text)
            out.append((start, "<!-- ... -->"))
            line += text.count("\n", i, j)
            i = j + 3
            continue
        if escaped:
            escaped = False
            i += 1
            continue
        if quote:
            if ch == "\\":
                escaped = True
            elif ch == quote:
                quote = ""
                template = False
            i += 1
            continue
        if ch in ("'", '"', "`"):
            quote = ch
            template = ch == "`"
            i += 1
            continue
        if template and text.startswith("${", i):
            quote = ""
            template = False
            i += 2
            continue
        if text.startswith("//", i):
            j = i
            while j < len(text) and text[j] != "\n":
                j += 1
            value = text[i:j].strip()
            if not allowed(value):
                out.append((line, value))
            i = j
            continue
        if text.startswith("/*", i):
            start = line
            j = text.find("*/", i + 2)
            if j == -1:
                j = len(text)
            segment = text[i:j]
            if not allowed(segment.strip()):
                out.append((start, segment.splitlines()[0].strip()))
                out.extend((start + k, part.strip()) for k, part in enumerate(segment.splitlines()[1:], 1))
            line += segment.count("\n")
            i = j + 2
            continue
        i += 1
    return out


def comments_for(path: Path) -> list[tuple[int, str]]:
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".py":
        return python_comments(text)
    if path.suffix in (".yaml", ".yml"):
        return yaml_comments(text)
    if path.suffix == ".sh":
        return shell_comments(text)
    if path.suffix in (".js", ".mjs"):
        return js_comments(text)
    if path.suffix == ".html":
        return js_comments(text, html=True)
    return []


def collect() -> dict[str, list[tuple[int, str]]]:
    return {str(p.relative_to(ROOT)): comments_for(p) for p in targets()}


def counts(found: dict[str, list[tuple[int, str]]]) -> dict[str, int]:
    return {path: len(items) for path, items in found.items() if items}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--update-baseline", action="store_true")
    parser.add_argument("--print", action="store_true", dest="show")
    args = parser.parse_args()
    found = collect()
    if args.update_baseline:
        BASELINE.write_text(json.dumps(counts(found), indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print("updated " + str(BASELINE.relative_to(ROOT)))
        return 0
    baseline = json.loads(BASELINE.read_text(encoding="utf-8")) if BASELINE.exists() else {}
    failures = []
    for path, items in found.items():
        allowed_count = int(baseline.get(path, 0))
        if args.show:
            for lineno, text in items:
                print(f"{path}:{lineno}: {text}")
        if len(items) > allowed_count:
            failures.append(f"{path}: {len(items)} comments, baseline {allowed_count}")
    if failures:
        print("comment ratchet failed; record rationale or hacks in /tmp/comment-cleanup instead")
        print("\n".join(failures))
        return 1
    print("comment ratchet ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
