#!/usr/bin/env python3
"""calibrate.py - run every measure over a reference corpus, and print what it reports.

    python3 scripts/calibrate.py [--ref DIR] [--only flat,sky,subject,horizon,palette]

**Run this first, in every session.** It is the cheapest instrument check in the project and the
most expensive thing to skip: four shipped measures in this skill's history scored authentic
San Andreas frames as failures, and each one was gating the film against the wrong property
while hiding a real fault behind a fake one (see references/MEASUREMENT.md).

A gate that does not reproduce the reference cannot gate a film. So this prints, for each gate,
the reference's own distribution next to the threshold the gate uses. If the two disagree, the
measure has drifted and no number from `gates.py` means anything until it is fixed.

The reference corpus is 12 authentic San Andreas cutscene frames used for ANALYSIS ONLY. Nothing
from it is shipped, copied or re-rendered. If `--ref` does not exist, this says so and exits
cleanly — a film can be built and measured without the corpus, and the targets are recorded in
references/MEASUREMENT.md either way.
"""
import glob
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(SKILL, "kit"))

DEFAULT_REF = "/workspace/films/ps2/_refs/ref/frames/*.png"

EXPECT = {
    "flat":    (0.037, 0.660, "<= 0.68", "fraction of 8x8 blocks, std < 1"),
    "sat":     (0.170, 0.600, ">= 0.30", "mean HSV saturation"),
    "sky":     (0.000, 14.0, "<= 12/255", "adjacent step over the top 40 %, sky pixels only"),
    "horizon": (0.450, 1.001, "0.42-0.62 where visible",
                "skyline; 1.0 = not visible, which is every interior"),
    "palette": (0.000, 46.0, "<= 12 on the film",
                "dE per named region; the reference spans 0.9-44.7 against its own "
                "hand-sampled design values, which is why the film is scored on masks"),
}

def main():
    ap = sys.argv[1:]
    ref = ap[ap.index("--ref") + 1] if "--ref" in ap else DEFAULT_REF
    only = ap[ap.index("--only") + 1].split(",") if "--only" in ap else None

    paths = sorted(glob.glob(ref)) if any(c in ref for c in "*?[") else sorted(
        glob.glob(os.path.join(ref, "*.png")))
    if not paths:
        print("no reference frames at %s" % ref)
        print("the targets are still recorded in references/MEASUREMENT.md; "
              "this check needs the analysis corpus present.")
        return 0

    import composition
    import metrics
    import palette as pal

    rows = {"flat": [], "sat": [], "sky": [], "horizon": [], "palette": []}
    for p in paths:
        v = metrics.vector(p)
        rows["flat"].append(v["flat"])
        rows["sat"].append(v["sat_mean"])
        rows["sky"].append(v["sky_steps"])
        rows["horizon"].append(composition.horizon_row(metrics.load(p)))
        m = pal.measure(p)
        for name in ("sky_top", "asphalt", "foliage"):
            if m.get(name) is not None:
                rows["palette"].append(pal.dE_to(
                    {"sky_top": "sky_day_top"}.get(name, name), m[name]))

    print("%-9s %22s %14s  %s" % ("gate", "reference measures", "gate", "note"))
    bad = []
    for k in ("flat", "sat", "sky", "horizon", "palette"):
        if only and k not in only:
            continue
        xs = [x for x in rows[k] if x == x]
        if not xs:
            continue
        lo, hi = min(xs), max(xs)
        e_lo, e_hi, gate, note = EXPECT[k]
        ok = lo >= e_lo - 1e-6 and hi <= e_hi + 1e-6
        if not ok:
            bad.append(k)
        print("%-9s %8.3f .. %8.3f %14s  %s%s"
              % (k, lo, hi, gate, note, "" if ok else "   <-- DRIFTED from %.3f..%.3f"
                 % (e_lo, e_hi)))

    print()
    if bad:
        print("DRIFT in: %s" % ", ".join(bad))
        print("Fix the measure before trusting gates.py.  See references/MEASUREMENT.md.")
        print("A likely cause is a change of definition, not of the corpus: check aspect ratio,")
        print("whether a mask is applied, and whether a fixed region box is in use.")
        return 1
    print("every measure reproduces the reference. gates.py can be trusted.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
