#!/usr/bin/env python3
"""Print the gate's own two_time deltas for a samples manifest.

Usage: python tmp/t89/measure.py <manifest> [shots]
Worktree-local; uses the frozen gate instrument unchanged.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "shorts" / "scripts"))
import picture_gate as pg  # noqa: E402

PROJ = ROOT / "tmp" / "t82" / "proj"


def main():
    manifest = Path(sys.argv[1]).resolve()
    want = set((sys.argv[2] if len(sys.argv) > 2 else "").split(",")) - {""}
    samples = json.loads(manifest.read_text())["samples"]
    if want:
        samples = [s for s in samples if s["shot"] in want]
    ref = pg.reference_video(PROJ)
    ov = pg.overlay_mask(PROJ, ref)
    rep = pg.evaluate(samples, ref, overlay=ov, acceptance="two_time")
    by = {s["shot"]: [] for s in samples}
    for s in samples:
        by[s["shot"]].append(s)
    order = [s["shot"] for s in samples]
    seen = []
    for sid in order:
        if sid in seen:
            continue
        seen.append(sid)
    for sid in seen:
        rows = by[sid]
        gen, dr, rb = [], [], []
        for tag in ("start", "mid", "end"):
            s = [r for r in rows if r["tag"] == tag][0]
            im = pg.load_bgr(s["still"])
            r = pg.ref_frame(ref, float(s["ref_t"]))
            gen.append(im)
            dr.append(r)
            rb.append(ov.boxes(float(s["ref_t"]), r) if ov.active() else [])
        dg = [pg.descriptor(x, b) for x, b in zip(gen, rb)]
        dref = [pg.descriptor(x, b) for x, b in zip(dr, rb)]
        res = pg.two_time_consistency(gen, dr, ref_boxes=rb)
        print("%s  score=%.3f (%d/%d)  t=%s"
              % (sid, res["score"], res["hits"], res["checks"],
                 [round(float(r["ref_t"]), 3) for r in rows]))
        for i in range(2):
            print("   %s  gen cov=%+.3f cx=%+.3f cy=%+.3f   ref cov=%+.3f cx=%+.3f cy=%+.3f"
                  % ("start->mid" if i == 0 else "mid->end",
                     dg[i + 1][0] - dg[i][0], dg[i + 1][1] - dg[i][1],
                     dg[i + 1][2] - dg[i][2],
                     dref[i + 1][0] - dref[i][0], dref[i + 1][1] - dref[i][1],
                     dref[i + 1][2] - dref[i][2]))
        print("   gen desc:", ["(%.4f %.4f %.4f)" % d for d in dg])
        print("   ref desc:", ["(%.4f %.4f %.4f)" % d for d in dref])
        for d in res["detail"]:
            if not d["ok"]:
                print("   MISS %s %s gen=%+.4f ref=%+.4f"
                      % (d["interval"], d["metric"], d["gen"], d["ref"]))
    print("GATE", "ok" if rep["ok"] else "fail",
          "bad=%s" % rep["gating"], "diagnostics=%d" % len(rep["diagnostics"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
