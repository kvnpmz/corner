#!/usr/bin/env python3
"""Create a new tactical-explainer film project from the frozen 007-derived template.

Usage:
  python3 scripts/new_episode.py --topic "Why cover beats concealment"
  python3 scripts/new_episode.py --topic "..." --slug why-cover-works --title "Why cover works"

The script copies the template, adds the project scripts, and writes episode.json.
It does not invent the six spoken lines; fill those in episode.json, then run
build_audio.py, apply_episode.py, and preflight.py.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path

SYSTEM = Path(__file__).resolve().parent.parent
FILMS = Path("/workspace/films")
TEMPLATE = SYSTEM / "template"
PROJECT_SCRIPTS = [
    "apply_episode.py",
    "build_audio.py",
    "preflight.py",
    "render_stage.py",
    "verify.py",
]


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:48] or "tactical-film"


def next_number() -> int:
    nums = []
    for p in FILMS.iterdir():
        if p.is_dir():
            m = re.match(r"(\d{3})-", p.name)
            if m:
                nums.append(int(m.group(1)))
    return max(nums, default=0) + 1


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--topic", required=True, help="one-line tactical lesson")
    ap.add_argument("--slug", help="project slug; defaults from topic")
    ap.add_argument("--title", help="short on-screen/report title; defaults from topic")
    ap.add_argument("--project", help="exact project directory (default: next numbered film)")
    args = ap.parse_args()

    slug = args.slug or slugify(args.topic)
    title = args.title or args.topic.rstrip(".")
    number = next_number()
    if args.project:
        dest = Path(args.project).resolve()
        vindex = sum(ord(c) for c in slug) % 3
    else:
        dest = FILMS / f"{number:03d}-{slug}"
        vindex = (number - 7) % 3
    if dest.exists():
        raise SystemExit(f"refusing: {dest} already exists")
    if not TEMPLATE.exists():
        raise SystemExit(f"missing template: {TEMPLATE}")

    shutil.copytree(TEMPLATE, dest)
    (dest / "audio").mkdir(exist_ok=True)
    for name in PROJECT_SCRIPTS:
        shutil.copy2(SYSTEM / "scripts" / name, dest / "scripts" / name)
    for name in ("SPEC_TEMPLATE.md", "FAST_PATH_TEMPLATE.md"):
        shutil.copy2(SYSTEM / name, dest / name)

    variants = [
        {"layout": "A", "camera": "A", "mirror": False, "azimuthDeg": 0, "gridSpacing": 1.5, "frontWall": True, "omitCrates": []},
        {"layout": "A", "camera": "B", "mirror": False, "azimuthDeg": 0, "gridSpacing": 2.0, "frontWall": False, "omitCrates": ["crate-right-far"]},
        {"layout": "A", "camera": "C", "mirror": False, "azimuthDeg": 12, "gridSpacing": 1.5, "frontWall": False, "omitCrates": ["crate-left-near"]},
    ]
    episode = {
        "id": dest.name,
        "title": title,
        "slug": slug,
        "topic": args.topic,
        "style": "tactical-v1",
        # the room alternates on the episode's parity so two consecutive films can never share a set,
        # which is the failure the novelty gate exists to catch
        "variant": {**variants[vindex], "layout": "A" if number % 2 == 0 else "B"},
        "script": [f"TODO line {i}" for i in range(1, 7)],
        "captions": [["TODO"] for _ in range(6)],
        "speech": [],
        "sfx": {"name": "shot", "at": 19.5, "gain_db": -16},
    }
    (dest / "episode.json").write_text(json.dumps(episode, indent=2) + "\n")
    (dest / "stills").mkdir(exist_ok=True)
    (dest / "workprint").mkdir(exist_ok=True)
    (dest / "frames").mkdir(exist_ok=True)

    print(f"created {dest}")
    print(f"PROJECT={dest}")
    print("next: fill episode.json (6 lines, 6 caption-fragment arrays), then:")
    print(f"  cd {dest}")
    print("  python3 scripts/build_audio.py .")
    print("  python3 scripts/apply_episode.py .")
    print("  python3 scripts/preflight.py .")


if __name__ == "__main__":
    main()
