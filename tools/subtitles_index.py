#!/usr/bin/env python3
"""Build a per-collection transcript digest from `collection.json`.

Each collection directory holds a manifest plus the caption files the manifest
points at. The script writes one `<slug>.txt` per video and concatenates them
into `all-transcripts.txt`, so an agent can read a whole course in one file.
"""
import json
import re
import sys
from pathlib import Path

PREFERRED = (".en.txt", ".en-orig.txt", ".txt", ".whisper.txt")

def find_transcript(root: Path, video: dict, dirs: list) -> Path | None:
    vid = video["id"]
    if video.get("transcript"):
        p = root / video["transcript"]
        return p if p.exists() else None
    for d in dirs:
        base = root / d
        if not base.is_dir():
            continue
        for suffix in PREFERRED:
            for p in sorted(base.glob(f"*{vid}*")):
                if p.name.endswith(suffix) and p.stat().st_size > 120:
                    return p
        direct = base / f"{vid}.txt"
        if direct.exists() and direct.stat().st_size > 120:
            return direct
    return None

def clean(text: str) -> str:
    text = re.sub(r"^\s*\[[\d:.]+\]\s*", "", text, flags=re.M)
    text = re.sub(r"\n{3,}", "\n\n", text.strip())
    return text

def main():
    root = Path(sys.argv[1])
    man = json.loads((root / "collection.json").read_text(encoding="utf-8"))
    dirs = man.get("transcript_dirs", ["."])
    parts, missing = [], []

    for video in man["videos"]:
        num = video["slug"].split("-")[0]
        head = f"{num}. {video['title']}"
        src = find_transcript(root, video, dirs)
        if src is None:
            gap = video.get("gap", "no transcript available")
            parts.append(f"{head}\n{'=' * len(head)}\n[No transcript - {gap}]\n")
            missing.append(video["slug"])
            continue
        body = clean(src.read_text(encoding="utf-8", errors="replace"))
        track = "whisper" if ".whisper" in src.name else (
            "en-orig (raw ASR)" if ".en-orig" in src.name else "en (punctuated)")
        parts.append(f"{head}\n{'=' * len(head)}\nsource: {video['id']}  track: {track}\n\n{body}\n")
        (root / f"{video['slug']}.txt").write_text(body + "\n", encoding="utf-8")

    digest = "\n\n".join(parts)
    (root / "all-transcripts.txt").write_text(digest, encoding="utf-8")
    print(f"{root.name}: {len(man['videos'])} videos, {len(digest)} chars, {len(missing)} missing")
    if missing:
        print("  missing:", ", ".join(missing))

if __name__ == "__main__":
    main()
