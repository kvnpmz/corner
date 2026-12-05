#!/usr/bin/env python3
"""Generate and verify the six-line voice track, then mix a 39.000 s master.wav.

Usage:
  python3 scripts/build_audio.py .
  python3 scripts/build_audio.py . --skip-asr   # debugging only

One default raea voice, no --voice, no --pause. Each line is capped at 5.0 s.
Lines are placed on six 6.5 s beats; speech windows are written back to episode.json.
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
FPS = 30
TOTAL_SECONDS = 39.0
BEAT = 6.5
LEAD = 0.22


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
    ep_path = root / "episode.json"
    if not ep_path.exists():
        fail(f"missing {ep_path}")
    ep = json.loads(ep_path.read_text())
    lines = [str(s).strip() for s in ep.get("script", [])]
    if len(lines) != 6 or any(not s or "TODO" in s for s in lines):
        fail("episode.json needs exactly 6 finished script lines")

    audio = root / "audio"
    audio.mkdir(exist_ok=True)
    windows: list[list[float]] = []
    timing: list[dict] = []
    for i, line in enumerate(lines, 1):
        raw = audio / f"raw_{i}.wav"
        proc = subprocess.run([RAEA, "voice", "say", line, "-o", str(raw)], text=True, capture_output=True)
        if proc.returncode != 0 or not raw.exists():
            fail(f"voice say failed on line {i}: {proc.stdout[-400:]} {proc.stderr[-400:]}")
        sec = duration(raw)
        if sec > 5.0:
            fail(f"line {i} is {sec:.2f}s; max 5.0s. Shorten the words, do not speed the voice.")
        start = round((i - 1) * BEAT + LEAD, 2)
        end = round(start + sec, 2)
        beat_end = i * BEAT
        if end > beat_end - 0.2:
            fail(f"line {i} ends at {end:.2f}s, too close to beat end {beat_end:.1f}s")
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

    ep["speech"] = windows
    ep_path.write_text(json.dumps(ep, indent=2) + "\n")
    (audio / "timing.json").write_text(json.dumps(timing, indent=2) + "\n")

    filters = []
    for i, (start, _) in enumerate(windows):
        ms = int(round(start * 1000))
        filters.append(
            f"[{i}:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
            f"adelay={ms}|{ms},apad,atrim=0:{TOTAL_SECONDS}[a{i}]"
        )
    filters.append("".join(f"[a{i}]" for i in range(6)) + "amix=inputs=6:normalize=0:duration=longest[voice]")
    # A barely audible room tone keeps the quiet beats from reading as a dropout to raea check.
    filters.append(
        f"anoisesrc=color=pink:amplitude=0.0005:duration={TOTAL_SECONDS},"
        "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[tone]"
    )
    filters.append("[voice][tone]amix=inputs=2:normalize=0:duration=longest[bed]")
    inputs = [str(audio / f"raw_{i}.wav") for i in range(1, 7)]
    sfx = ep.get("sfx") or {}
    if sfx:
        shot = root / "media" / "shot.wav"
        if not shot.exists():
            fail(f"missing {shot}")
        at = float(sfx.get("at", 19.5))
        gain = float(sfx.get("gain_db", -16))
        ms = int(round(at * 1000))
        filters.append(
            f"[6:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
            f"volume={gain}dB,adelay={ms}|{ms},apad,atrim=0:{TOTAL_SECONDS}[s]"
        )
        filters.append("[bed][s]amix=inputs=2:normalize=0:duration=longest[mix]")
        filters.append("[mix]loudnorm=I=-14:TP=-1.5:LRA=11[out]")
        inputs.append(str(shot))
    else:
        filters.append("[bed]loudnorm=I=-14:TP=-1.5:LRA=11[out]")

    cmd = ["ffmpeg", "-y", "-v", "error"]
    for p in inputs:
        cmd += ["-i", p]
    cmd += ["-filter_complex", ";".join(filters), "-map", "[out]", "-t", f"{TOTAL_SECONDS:.3f}",
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(audio / "master.wav")]
    proc = subprocess.run(cmd, text=True, capture_output=True)
    if proc.returncode != 0:
        fail(f"ffmpeg mix failed: {proc.stderr[-1200:]}")
    got = duration(audio / "master.wav")
    if abs(got - TOTAL_SECONDS) > 0.001:
        fail(f"master.wav is {got:.6f}s, expected {TOTAL_SECONDS:.6f}s")
    print(f"master.wav: {got:.6f}s")


if __name__ == "__main__":
    main()
