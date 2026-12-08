#!/usr/bin/env python3
"""Convert YouTube .srt caption files to readable .txt transcripts.

Auto-generated captions arrive as short rolling cues that repeat the same
words as the caption scrolls. This collapses consecutive duplicate cues and
rewraps everything into paragraphs.
"""
import re
import sys
from pathlib import Path

TS = re.compile(r"\d{2}:\d{2}:\d{2}[,.]\d{3}\s*-->")

def cues(path):
    """Yield (start_seconds, text) for each cue in an SRT file."""
    raw = path.read_text(encoding="utf-8", errors="replace").replace("\ufeff", "")
    for block in re.split(r"\n\s*\n", raw):
        lines = [ln.strip() for ln in block.strip().splitlines()]
        if not lines:
            continue
        idx = next((i for i, ln in enumerate(lines) if TS.search(ln)), None)
        if idx is None:
            continue
        h, m, rest = lines[idx].split(" ")[0].split(":")
        s = rest.replace(",", ".").split(".")
        start = int(h) * 3600 + int(m) * 60 + int(float(f"{s[0]}.{s[1]}"))
        text = " ".join(ln for ln in lines[idx + 1 :] if ln)
        text = re.sub(r"<[^>]+>", "", text)
        text = re.sub(r"\[(?:Music|Applause|Laughter|__)+\]", "", text, flags=re.I)
        text = re.sub(r"\s+", " ", text).strip()
        if text:
            yield start, text

def transcript(path, max_chars=800, gap=6):
    """Collapse rolling duplicates, then wrap into paragraphs."""
    out, prev, buf, para_start = [], "", [], None
    for start, text in cues(path):
        if text == prev:
            continue
        prev = text
        if para_start is None:
            para_start = start
        if buf and (len(" ".join(buf)) + len(text) > max_chars or start - para_start > gap * 6):
            out.append(" ".join(buf))
            buf, para_start = [], start
        buf.append(text)
    if buf:
        out.append(" ".join(buf))
    return "\n\n".join(out) + "\n"

def main():
    for arg in sys.argv[1:]:
        for src in sorted(Path(arg).rglob("*.srt")):
            dst = src.with_suffix(".txt")
            dst.write_text(transcript(src), encoding="utf-8")
            print(f"{dst}  ({len(dst.read_text(encoding='utf-8'))} chars)")

if __name__ == "__main__":
    main()
