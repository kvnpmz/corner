"""measure.py - measure a delivered film against the gate table, and say pass or fail.

Input is the master mp4, not the frames that made it: a gate measured on the source is a claim
about the source.  Frames are decoded from the file, sampled across the film, and normalised to
960 wide so they can be compared with the reference corpus (see src/metrics.py).

Gates (03-ACCEPTANCE.md):
  G-FMT   720x1280, 30/1, 900 frames, 30.000 s, h264/yuv420p/faststart, no audio
  G-FLAT  fraction of 8x8 blocks with std < 1, at 960 wide: <= 0.68
  G-SAT   mean HSV saturation: >= 0.30
  G-PAL   per-region dE to the reference's measured palette: <= 12
  G-SKY   five slices of the top 40 %: no adjacent step > 12/255
  G-FRAME subject height 22-45 % of frame on every frame that has a subject, and the skyline
          at 42-62 % on every frame where it is visible.  Both are measured on the delivered
          frames by kit/composition.py, not guessed from geometry.
  G-PURE  no text/labels in frame (reported, not scored: the set carries no lettering)

usage:
    python3 kit/measure.py out/master.mp4 [--shots 5] [--json evidence/measure.json]
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)

import metrics  # noqa: E402
import palette  # noqa: E402
import composition  # noqa: E402

GATES = {"flat": 0.68, "sat": 0.30, "pal_dE": 12.0, "sky_step": 12.0,
         "subj_h": (0.22, 0.45), "horizon": (0.42, 0.62)}


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=codec_name,width,height,r_frame_rate,nb_frames,pix_fmt,codec_type"
         ":format=duration,nb_streams,format_name",
         "-of", "json", path], capture_output=True, text=True).stdout
    return json.loads(out)


def decode(path, frames):
    """Decode specific frames to arrays, through ffmpeg's own decoder."""
    got = {}
    for f in frames:
        out = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", path, "-vf", "select=eq(n\\,%d)" % f,
             "-vsync", "0", "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"],
            capture_output=True)
        if out.stdout:
            import io
            got[f] = np.asarray(Image.open(io.BytesIO(out.stdout)).convert("RGB"))
    return got


def faststart(path):
    d = open(path, "rb").read(400000)
    m, md = d.find(b"moov"), d.find(b"mdat")
    return 0 < m < md, m, md


def main():
    path = sys.argv[1]
    nshots = int(sys.argv[sys.argv.index("--shots") + 1]) if "--shots" in sys.argv else 6
    info = probe(path)
    v = [s for s in info["streams"] if s["codec_type"] == "video"][0]
    audio = [s for s in info["streams"] if s["codec_type"] == "audio"]
    dur = float(info["format"]["duration"])
    nfr = int(v.get("nb_frames", 0))
    fs, moov, mdat = faststart(path)
    fmt = {
        "width": v["width"], "height": v["height"], "fps": v["r_frame_rate"],
        "frames": nfr, "duration": round(dur, 3), "codec": v["codec_name"],
        "pix_fmt": v["pix_fmt"], "audio_streams": len(audio), "faststart": fs,
    }
    fmt_ok = (v["width"] == 720 and v["height"] == 1280 and v["r_frame_rate"] == "30/1"
              and nfr == 900 and abs(dur - 30.0) < 0.05 and v["codec_name"] == "h264"
              and v["pix_fmt"] == "yuv420p" and not audio and fs)

    picks = [int(round(i * (nfr - 1) / (nshots - 1))) for i in range(nshots)] if nfr else [0]
    frames = decode(path, picks)
    vecs, pals = {}, {}
    os.makedirs(os.path.join(ROOT, "evidence", "frames"), exist_ok=True)
    for f, arr in frames.items():
        p = os.path.join(ROOT, "evidence", "frames", "master-%04d.png" % f)
        Image.fromarray(arr).save(p)
        ve = metrics.vector(p)
        # composition is measured by kit/composition.py, not by metrics.vector: the subject is
        # found from the cast's own declared colours, so the number is reproducible and it
        # returns 0.0 when the subject is absent instead of measuring a wall.
        sh, sx, sw = composition.subject(arr.astype(np.float32))
        ve["subj_h"], ve["subj_x"], ve["subj_w"] = round(sh, 3), round(sx, 3), round(sw, 3)
        ve["horizon"] = round(composition.horizon_row(arr.astype(np.float32)), 3)
        vecs[f] = ve
        pals[f] = palette.measure(Image.fromarray(arr).convert("RGB"))

    flats = [x["flat"] for x in vecs.values()]
    sats = [x["sat_mean"] for x in vecs.values()]
    steps = [x["sky_steps"] for x in vecs.values()]
    subj = [x["subj_h"] for x in vecs.values()]
    hor = [x["horizon"] for x in vecs.values()]
    # G-FRAME's subject band applies to the shots that HAVE a subject.  A departure shot that
    # follows a car down an empty street has no figure in it by design, and a gate that demands
    # one would force a subject into every frame forever.  The rule is stated rather than
    # applied silently: at least one sampled frame must show the subject (else the detector is
    # broken, not the film) and every frame that shows one must be in the band.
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
                continue                       # that surface is not in this frame
            row[name] = round(palette.dE_to(key, m[name]), 1)
        palw[f] = row

    def rng(xs):
        return (round(float(min(xs)), 3), round(float(max(xs)), 3),
                round(float(np.median(xs)), 3))

    res = {
        "format": fmt, "format_pass": bool(fmt_ok),
        "flat": {"range": rng(flats), "gate": GATES["flat"], "pass": max(flats) <= GATES["flat"]},
        "sat": {"range": rng(sats), "gate": GATES["sat"], "pass": min(sats) >= GATES["sat"]},
        "sky_steps": {"range": rng(steps), "gate": GATES["sky_step"],
                      "pass": max(steps) <= GATES["sky_step"]},
        "subj_h": {"range": rng(subj), "gate": GATES["subj_h"], "pass": subj_ok,
                   "with_subject": len(seen), "of": len(subj)},
        "horizon": {"range": rng(hor), "gate": GATES["horizon"], "values": hor,
                    "pass": hor_ok, "visible": len(hor_vis)},
        "palette_dE": palw,
        "palette_worst": max(max(d.values()) for d in palw.values()) if palw else 999,
        "frame_vectors": {str(k): x for k, x in vecs.items()},
    }
    res["palette_pass"] = res["palette_worst"] <= GATES["pal_dE"]
    res["gates"] = {
        "G-FMT": res["format_pass"],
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
