#!/usr/bin/env python3
"""Build the film's voice track from film.json, then mix a mastered master.wav.

Usage:
  python3 scripts/build_audio.py PROJECT [--skip-asr]   # debugging only

The number of lines is however many beats the film has (4-8, or more if the film says so): there is
no six-line rule. Each beat carries its own start/end and its own line. A line is spoken once, capped
so it finishes inside its beat, transcribed back and compared with the text (ratio >= 0.92), and mixed
at the beat's start. A quiet pink-noise room tone sits under everything so the gaps do not read as a
dropout. Optional shot.wav at film.json's sfx.at. Mixed and mastered to -14 LUFS.

Writes: audio/raw_N.wav, audio/asr_N.json, audio/timing.json, audio/master.wav, src/timing.ts.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

RAEA = "/workspace/tools/raea-dist/raea/bin/raea"
LEAD = 0.22  # a beat's line starts this far into the beat
TAIL = 0.20  # and must end this far before the next beat
MAX_LINE = 6.0  # seconds; a longer line is rewritten shorter, never sped up
ROOM_TONE = 0.0005


def fail(msg: str) -> None:
    raise SystemExit(f"build_audio: {msg}")


def norm(s: str) -> str:
    s = s.lower().replace("’", "'")
    s = re.sub(r"[^a-z0-9' ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def last_json(text: str) -> dict:
    for line in reversed(text.splitlines()):
        line = line.strip()
        if line.startswith("{"):
            try:
                return json.loads(line)
            except json.JSONDecodeError:
                continue
    fail(f"no JSON in raea voice output: {text[-500:]}")


def duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        text=True,
    ).strip()
    return float(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("project", nargs="?", default=".")
    ap.add_argument("--skip-asr", action="store_true")
    args = ap.parse_args()
    root = Path(args.project).resolve()
    film_path = root / "film.json"
    if not film_path.exists():
        fail(f"missing {film_path}")
    film = json.loads(film_path.read_text())
    beats = film.get("beats") or []
    total = float(film["duration"])
    fps = int(film.get("fps", 30))
    if not beats:
        fail("film.json has no beats")
    lines = [str(b.get("line", "")).strip() for b in beats]
    if any(not s or "TODO" in s for s in lines):
        fail(f"film.json needs a finished line per beat ({len(lines)} beats)")

    audio = root / "audio"
    audio.mkdir(exist_ok=True)
    windows: list[list[float]] = []
    timing: list[dict] = []
    for i, (beat, line) in enumerate(zip(beats, lines), 1):
        b0 = float(beat["start"])
        b1 = float(beat["end"])
        budget = min(MAX_LINE, b1 - b0 - LEAD - TAIL)
        if budget <= 0.5:
            fail(f"beat {i} is too short for a line ({b0:.2f}-{b1:.2f}s)")
        raw = audio / f"raw_{i}.wav"
        proc = subprocess.run([RAEA, "voice", "say", line, "-o", str(raw)], text=True, capture_output=True)
        if proc.returncode != 0 or not raw.exists():
            fail(f"voice say failed on line {i}: {proc.stdout[-400:]} {proc.stderr[-400:]}")
        sec = duration(raw)
        if sec > budget:
            fail(f"line {i} is {sec:.2f}s; it must fit {budget:.2f}s in its beat. Shorten the words, do not speed the voice.")
        start = round(b0 + LEAD, 2)
        end = round(start + sec, 2)
        windows.append([start, end])

        asr_text = None
        if not args.skip_asr:
            hp = subprocess.run([RAEA, "voice", "hear", str(raw)], text=True, capture_output=True)
            if hp.returncode != 0:
                fail(f"voice hear failed on line {i}: {hp.stdout[-400:]} {hp.stderr[-400:]}")
            asr = last_json(hp.stdout)
            asr_text = str(asr.get("text", ""))
            ratio = difflib.SequenceMatcher(None, norm(line), norm(asr_text)).ratio()
            (audio / f"asr_{i}.json").write_text(json.dumps({"text": asr_text, "seconds": sec}, indent=2) + "\n")
            if ratio < 0.92:
                fail(f"line {i} ASR mismatch ({ratio:.2f}): expected={line!r} got={asr_text!r}")
        timing.append({"line": i, "text": line, "start": start, "end": end, "seconds": round(sec, 3), "asr": asr_text})
        print(f"line {i}: {sec:.2f}s  {start:.2f}–{end:.2f}s  {line}")

    film["speech"] = windows
    film_path.write_text(json.dumps(film, indent=2) + "\n")
    (audio / "timing.json").write_text(json.dumps(timing, indent=2) + "\n")

    # the composition reads its clock from here, so the captions and the choreography cannot drift
    n = len(windows)
    frames = int(round(total * fps))
    beats_ts = ", ".join(f"[{float(b['start']):.3f}, {float(b['end']):.3f}]" for b in beats)
    speech_ts = ", ".join(f"[{a:.3f}, {b:.3f}]" for a, b in windows)
    caps_ts = ",\n  ".join(json.dumps([str(c) for c in b.get("captions", [])]) for b in beats)
    src = root / "src"
    src.mkdir(exist_ok=True)
    (src / "timing.ts").write_text(
        "// Generated by scripts/build_audio.py from film.json. Do not hand-edit: re-run the builder.\n"
        f"export const FPS = {fps};\n"
        f"export const TOTAL_SECONDS = {total:.3f};\n"
        f"export const TOTAL_FRAMES = {frames};\n"
        f"export const BEATS: [number, number][] = [{beats_ts}];\n"
        f"export const SPEECH: [number, number][] = [{speech_ts}];\n"
        f"export const CAPTIONS: string[][] = [\n  {caps_ts},\n];\n"
    )

    filters = []
    for i, (start, _) in enumerate(windows):
        ms = int(round(start * 1000))
        filters.append(
            f"[{i}:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
            f"adelay={ms}|{ms},apad,atrim=0:{total:.3f}[a{i}]"
        )
    filters.append("".join(f"[a{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0:duration=longest[voice]")
    filters.append(
        f"anoisesrc=color=pink:amplitude={ROOM_TONE}:duration={total:.3f},"
        "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[tone]"
    )
    filters.append("[voice][tone]amix=inputs=2:normalize=0:duration=longest[bed]")
    inputs = [str(audio / f"raw_{i}.wav") for i in range(1, n + 1)]
    sfx = film.get("sfx") or {}
    if sfx:
        shot = root / "media" / f"{sfx.get('name', 'shot')}.wav"
        if not shot.exists():
            fail(f"missing {shot}")
        at = float(sfx.get("at", 19.5))
        gain = float(sfx.get("gain_db", -16))
        ms = int(round(at * 1000))
        filters.append(
            f"[{n}:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
            f"volume={gain}dB,adelay={ms}|{ms},apad,atrim=0:{total:.3f}[s]"
        )
        filters.append("[bed][s]amix=inputs=2:normalize=0:duration=longest[mix]")
        filters.append("[mix]loudnorm=I=-14:TP=-1.5:LRA=11[out]")
        inputs.append(str(shot))
    else:
        filters.append("[bed]loudnorm=I=-14:TP=-1.5:LRA=11[out]")

    cmd = ["ffmpeg", "-y", "-v", "error"]
    for p in inputs:
        cmd += ["-i", p]
    cmd += ["-filter_complex", ";".join(filters), "-map", "[out]", "-t", f"{total:.3f}",
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(audio / "master.wav")]
    proc = subprocess.run(cmd, text=True, capture_output=True)
    if proc.returncode != 0:
        fail(f"ffmpeg mix failed: {proc.stderr[-1200:]}")
    got = duration(audio / "master.wav")
    if abs(got - total) > 0.001:
        fail(f"master.wav is {got:.6f}s, expected {total:.6f}s")
    print(f"master.wav: {got:.6f}s  ({n} lines, {frames} frames at {fps} fps)")


if __name__ == "__main__":
    main()
