#!/usr/bin/env python3
"""frames + mix.wav + subs.ass -> out/<id>.mp4 (h264 720x1280, captions burned)"""
import json, re, subprocess, sys
from pathlib import Path
import yaml
import check as qc

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "shorts.yaml").read_text())


def die(r):
    print("STEP fail export " + r)
    sys.exit(1)


def main(proj: Path) -> int:
    story = json.loads((proj / "story.json").read_text())
    look = json.loads((proj / "look.json").read_text())
    words_file = proj / "vo" / "words.json"
    if not words_file.exists():
        die("missing vo/words.json for pre-export gate")
    problems = qc.gate(story, look, json.loads(words_file.read_text()))
    if problems:
        die("gate: " + "; ".join(problems[:3]))
    E = CFG["export"]
    PUB = CFG.get("publish") or {}
    D = CFG.get("draft") or {}
    draft = bool(look.get("draft") or story.get("draft"))
    crf, preset = (D.get("crf", 28), D.get("preset", "ultrafast")) if draft \
        else (E["crf"], E["preset"])
    out = proj / "out"
    out.mkdir(exist_ok=True)
    mp4 = out / (story["id"] + ".mp4")
    for need in ("frames/frames.json", "edit/mix.wav", "subs/subs.ass"):
        if not (proj / need).exists():
            die("missing " + need)
    fps, dur = story["fps"], story["dur"]
    v2 = bool(look.get("v2"))
    vf = [] if v2 else ["subtitles=subs/subs.ass"]
    for b in ([] if v2 else (look.get("beats") or [])):
        ov = b.get("overlay") or {}
        labels = list(ov.get("labels") or [])
        if ov.get("velocity_arrows"):
            labels.append("velocity ->")
        for i, label in enumerate(labels[:2]):
            text = re.sub(r"[^A-Za-z0-9 _.-]", "", str(label))[:36]
            if not text:
                continue
            vf.append("drawtext=text='%s':x=40:y=%d:fontsize=28:fontcolor=white:"
                      "box=1:boxcolor=black@0.45:boxborderw=8:enable='between(t,%.2f,%.2f)'"
                      % (text, 80 + i * 42, float(b.get("t0", 0)), float(b.get("t1", dur))))
    venc = (["-b:v", "6M", "-maxrate", str(PUB.get("maxrate") or "8M"),
             "-bufsize", "16M"] if v2 else ["-crf", str(crf)])
    flt = ("[0:v]," + ",".join(vf) + "[v]") if vf else "[0:v]null[v]"
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", str(fps),
           "-i", "frames/f_%05d.png", "-i", "edit/mix.wav",
           "-filter_complex", flt,
           "-map", "[v]", "-map", "1:a",
           "-c:v", "libx264", "-preset", preset, "-threads", "1", *venc,
           "-pix_fmt", "yuv420p", "-r", str(fps),
           "-c:a", "aac", "-b:a", E["audio_bitrate"],
           "-t", str(dur), str(mp4)]
    r = subprocess.run(cmd, cwd=str(proj), capture_output=True, text=True)
    if r.returncode != 0:
        die("ffmpeg: " + (r.stderr.strip().splitlines() or ["?"])[-1])
    print("STEP ok export %s %.1f MB" % (mp4.name, mp4.stat().st_size / 1e6))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(main(Path(a[a.index("--project") + 1]).resolve()))
