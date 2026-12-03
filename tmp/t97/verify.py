#!/usr/bin/env python3
"""t97: post-re-TTS silence, speech total, subtitle alignment, mp4 probes."""
import json, hashlib, re, subprocess, sys, wave
from pathlib import Path
import numpy as np

SR = 48000


def load(p):
    with wave.open(str(p), "rb") as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
        return a, w.getframerate()


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def probe(p):
    fmt = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "format=duration,size,bit_rate", "-of", "json",
                          str(p)], capture_output=True, text=True).stdout
    st = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                         "stream=codec_type,codec_name,width,height,r_frame_rate,"
                         "nb_frames,duration,channels,sample_rate", "-count_frames",
                         "-of", "json", str(p)], capture_output=True, text=True).stdout
    f = json.loads(fmt)["format"]
    s = json.loads(st).get("streams", [])
    v = next((x for x in s if x["codec_type"] == "video"), {})
    a = next((x for x in s if x["codec_type"] == "audio"), {})
    return dict(path=str(p), bytes=int(f["size"]), dur=round(float(f["duration"]), 3),
                sha256=sha(p), video={k: v.get(k) for k in
                                      ("codec_name", "width", "height", "r_frame_rate",
                                       "nb_read_frames", "duration")},
                audio={k: a.get(k) for k in ("codec_name", "channels", "sample_rate",
                                             "duration")})


def main(proj):
    proj = Path(proj)
    a, sr = load(proj / "edit/mix.wav")
    x = a.astype(np.float64) / 32768.0
    hop = 0.005
    n = int(hop * sr)
    m = len(a) // n
    db = 20 * np.log10(np.maximum(np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(axis=1)), 1e-9))
    live = db > -45.0
    # contiguous silent runs among frames
    runs, i = [], 0
    while i < m:
        if not live[i]:
            j = i
            while j < m and not live[j]:
                j += 1
            runs.append((round(i * hop, 3), round(j * hop, 3), round((j - i) * hop, 3)))
            i = j
        else:
            i += 1
    runs.sort(key=lambda r: -r[2])
    zero_total = float((a == 0).sum()) / sr
    print(json.dumps(dict(
        mix=dict(dur=round(len(a) / sr, 4), bytes=(proj / "edit/mix.wav").stat().st_size,
                 sha256=sha(proj / "edit/mix.wav")),
        speech_seconds=round(float(live.sum()) * hop, 3),
        silent_runs_ge_0p05=[r for r in runs if r[2] >= 0.05][:10],
        n_silent_runs_ge_0p05=len([r for r in runs if r[2] >= 0.05]),
        zero_run_total=round(zero_total, 3),
    ), indent=1))

    # subtitle cues vs clause speech spans
    srt = (proj / "subs/subs.srt").read_text()
    blocks = re.findall(r"(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)\n(.*?)(?:\n\n|$)", srt, re.S)
    cues = [dict(t0=int(h1) * 3600 + int(m1) * 60 + int(s1) + int(ms1) / 1000.0,
                 t1=int(h2) * 3600 + int(m2) * 60 + int(s2) + int(ms2) / 1000.0,
                 text=" ".join(t.split())) for h1, m1, s1, ms1, h2, m2, s2, ms2, t in blocks]
    edits = [json.loads(l) for l in (proj / "edit.jsonl").read_text().splitlines() if l.strip()]
    clips = {e["scene"]: e for e in edits if e.get("type") == "clip"}
    spans = {}
    for cid, e in clips.items():
        v, vsr = load(proj / e["vo"])
        vx = v.astype(np.float64) / 32768.0
        mm = len(v) // n
        d = 20 * np.log10(np.maximum(np.sqrt((vx[:mm * n].reshape(mm, n) ** 2).mean(axis=1)), 1e-9))
        lv = np.where(d > -45.0)[0]
        spans[cid] = None if not len(lv) else (e["start"] + lv[0] * hop, e["start"] + (lv[-1] + 1) * hop)
    print(json.dumps(dict(cues=len(cues), first=cues[0], last=cues[-1],
                          spans={k: ([round(z, 3) for z in v] if v else None) for k, v in spans.items()}),
                     indent=1))
    print(json.dumps(dict(new=probe(proj / "out/008-blue-soldier-hunts.mp4"),
                          old=probe("/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts/out/008-blue-soldier-hunts.mp4"),
                          ref=probe("/workspace/shorts/ref/fs-ytP2dzZs/video.mp4")), indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
