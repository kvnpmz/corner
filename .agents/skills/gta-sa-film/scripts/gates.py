#!/usr/bin/env python3
"""gates.py - measure a delivered master against every gate, and say pass or fail.

    python3 scripts/gates.py out/master.mp4 [--shots 6] [--json evidence/measure.json]

Input is the **master mp4**, not the frames that made it: a gate measured on the source is a
claim about the source.  Frames are decoded from the file, normalised to 960 px wide (so they can
be compared with the reference corpus), and measured.

Gates (see references/MEASUREMENT.md):
  G-FMT   720x1280, 30/1, 900 frames, 30.000 s, h264/yuv420p/faststart, no audio
  G-FLAT  fraction of 8x8 blocks with std < 1, at 960 wide: <= 0.68
  G-SAT   mean HSV saturation: >= 0.30
  G-PAL   per-region dE to the reference's measured palette: <= 12
  G-SKY   five slices of the top 40 %, sky pixels only: no adjacent step > 12/255
  G-FRAME subject 22-45 % where present; skyline 42-62 % where visible

Exit code 0 only when every gate passes, so it can gate a build.
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(SKILL, "kit"))

import composition  # noqa: E402
import metrics      # noqa: E402
import palette      # noqa: E402

GATES = {
    "flat": 0.68,
    "sat": 0.30,
    "pal_dE": 12.0,
    "sky_step": 12.0,
    "subj_h": (0.22, 0.45),
    "horizon": (0.42, 0.62),
}

def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=codec_name,width,height,r_frame_rate,nb_frames,pix_fmt,codec_type"
         ":format=duration,nb_streams,format_name",
         "-of", "json", path], capture_output=True, text=True).stdout
    return json.loads(out)

def decode(path, frames):
    """Decode specific frames through ffmpeg's own decoder."""
    import io
    got = {}
    for f in frames:
        out = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", path, "-vf", "select=eq(n\\,%d)" % f,
             "-vsync", "0", "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
            capture_output=True)
        if out.stdout:
            got[f] = np.asarray(Image.open(io.BytesIO(out.stdout)).convert("RGB"))
    return got

def faststart(path):
    """moov must precede mdat, or the file is not progressive-downloadable."""
    d = open(path, "rb").read(400000)
    m, md = d.find(b"moov"), d.find(b"mdat")
    return 0 < m < md

def fmt_gate(path):
    info = probe(path)
    v = [s for s in info["streams"] if s["codec_type"] == "video"][0]
    audio = [s for s in info["streams"] if s["codec_type"] == "audio"]
    dur = float(info["format"]["duration"])
    nfr = int(v.get("nb_frames", 0))
    meta = {
        "width": v["width"], "height": v["height"], "fps": v["r_frame_rate"],
        "frames": nfr, "duration": round(dur, 3), "codec": v["codec_name"],
        "pix_fmt": v["pix_fmt"], "audio_streams": len(audio),
        "faststart": faststart(path),
    }
    ok = (v["width"] == 720 and v["height"] == 1280 and v["r_frame_rate"] == "30/1"
          and nfr == 900 and abs(dur - 30.0) < 0.05 and v["codec_name"] == "h264"
          and v["pix_fmt"] == "yuv420p" and not audio and meta["faststart"])
    return meta, bool(ok), nfr

def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    path = sys.argv[1]
    nshots = int(sys.argv[sys.argv.index("--shots") + 1]) if "--shots" in sys.argv else 6

    meta, fmt_ok, nfr = fmt_gate(path)
    picks = [int(round(i * (nfr - 1) / (nshots - 1))) for i in range(nshots)] if nfr else [0]

    vecs, pals = {}, {}
    for f, arr in decode(path, picks).items():
        ref = os.path.join(HERE, "_frame.png")
        Image.fromarray(arr).save(ref)
        ve = metrics.vector(ref)
        sh, sx, sw = composition.subject(arr.astype(np.float32))
        ve["subj_h"], ve["subj_x"], ve["subj_w"] = round(sh, 3), round(sx, 3), round(sw, 3)
        ve["horizon"] = round(composition.horizon_row(arr.astype(np.float32)), 3)
        vecs[f] = ve
        pals[f] = palette.measure(Image.fromarray(arr).convert("RGB"))
    if os.path.exists(os.path.join(HERE, "_frame.png")):
        os.remove(os.path.join(HERE, "_frame.png"))

    flats = [x["flat"] for x in vecs.values()]
    sats = [x["sat_mean"] for x in vecs.values()]
    steps = [x["sky_steps"] for x in vecs.values()]
    subj = [x["subj_h"] for x in vecs.values()]
    hor = [x["horizon"] for x in vecs.values()]

    seen = [s for s in subj if s > 0.01]
    subj_ok = bool(seen) and all(GATES["subj_h"][0] <= s <= GATES["subj_h"][1] for s in seen)
    hor_vis = [h for h in hor if h < 0.99]
    hor_ok = bool(hor_vis) and all(GATES["horizon"][0] <= h <= GATES["horizon"][1] for h in hor_vis)

    palw = {}
    for f, m in pals.items():
        row = {}
        for name, key in (("sky_top", "sky_day_top"), ("asphalt", "asphalt"),
                          ("foliage", "foliage")):
            if m.get(name) is None:
                continue
            row[name] = round(palette.dE_to(key, m[name]), 1)
        palw[f] = row
    pal_worst = max((max(d.values()) for d in palw.values() if d), default=999)

    def rng(xs):
        return (round(float(min(xs)), 3), round(float(max(xs)), 3),
                round(float(np.median(xs)), 3))

    res = {
        "format": meta, "format_pass": fmt_ok,
        "flat": {"range": rng(flats), "gate": GATES["flat"], "pass": max(flats) <= GATES["flat"]},
        "sat": {"range": rng(sats), "gate": GATES["sat"], "pass": min(sats) >= GATES["sat"]},
        "sky_steps": {"range": rng(steps), "gate": GATES["sky_step"],
                      "pass": max(steps) <= GATES["sky_step"]},
        "subj_h": {"range": rng(subj), "gate": list(GATES["subj_h"]), "pass": subj_ok,
                   "with_subject": len(seen), "of": len(subj)},
        "horizon": {"range": rng(hor), "gate": list(GATES["horizon"]), "values": hor,
                    "pass": hor_ok, "visible": len(hor_vis)},
        "palette_dE": palw, "palette_worst": pal_worst,
        "palette_pass": pal_worst <= GATES["pal_dE"],
        "frame_vectors": {str(k): v for k, v in vecs.items()},
    }
    res["gates"] = {
        "G-FMT": fmt_ok,
        "G-FLAT": res["flat"]["pass"],
        "G-SAT": res["sat"]["pass"],
        "G-PAL": res["palette_pass"],
        "G-SKY": res["sky_steps"]["pass"],
        "G-FRAME": res["subj_h"]["pass"] and res["horizon"]["pass"],
    }
    res["pass"] = all(res["gates"].values())

    print(json.dumps({k: res[k] for k in ("format", "flat", "sat", "sky_steps", "subj_h",
                                          "horizon", "palette_dE", "palette_worst",
                                          "gates", "pass")}, indent=1))
    if "--json" in sys.argv:
        with open(sys.argv[sys.argv.index("--json") + 1], "w") as f:
            json.dump(res, f, indent=1)
    return 0 if res["pass"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
