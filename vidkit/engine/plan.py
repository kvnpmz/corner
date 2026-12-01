#!/usr/bin/env python3
"""plan.py — shot variety, planned and checked.

A 30 s short is 10 beats. If eight of them are "orbit at 30 m", the film is one
shot with ten captions, no matter how many sets exist. This module forces each
beat to declare what it is, then fails the build when the set of beats collapses
into one motif.

Each shot in script.json may carry:
    "shot": { "kind": "...", "scale": "...", "angle": "...", "motion": "..." }
      kind    set | section | detail | diagram | map | comparison | title
      scale   close | medium | wide          (verified against the real camera)
      angle   eye | low | high | top
      motion  orbit | dolly | pan | reveal | parts

Nothing is mandatory until one shot declares a `shot` block: then all must, and
the gates below run. `scale` is checked against the measured camera distance in
audit.json (close < 8 m, medium 8–25 m, wide > 25 m) so it cannot be wishful.
"""
import json
import math
import sys
from pathlib import Path

SCALES = {"close": (0, 8), "medium": (8, 25), "wide": (25, 1e9)}
KINDS = {"set", "section", "detail", "diagram", "map", "comparison", "title"}
ANGLES = {"eye", "low", "high", "top"}
MOTION = {"orbit", "dolly", "pan", "reveal", "parts"}


def band(d):
    for name, (lo, hi) in SCALES.items():
        if lo <= d < hi:
            return name
    return "wide"


def evaluate(script, timeline, audit=None, min_gap=0.0):
    """returns (rows, table) where rows are (gate_name, ok, detail)."""
    shots = script["shots"]
    declared = [s for s in shots if s.get("shot")]
    tl = {s["id"]: s for s in timeline["shots"]}
    cam = {}
    if audit:
        for s in audit.get("shots", []):
            if s.get("camDist") is not None:
                cam[s["id"]] = s["camDist"]

    if not declared:
        return [], [{"id": s["id"], "dur": s["dur"], "note": "no shot block declared"}]

    rows = []
    n = len(shots)
    missing = [s["id"] for s in shots if not s.get("shot")]
    rows.append(("every shot declares kind/scale/angle/motion", not missing,
                 "all %d declared" % n if not missing else "missing: " + ", ".join(missing)))

    bad = []
    for s in shots:
        sh = s.get("shot") or {}
        if sh.get("kind") not in KINDS:
            bad.append("%s kind=%r" % (s["id"], sh.get("kind")))
        if sh.get("scale") not in SCALES:
            bad.append("%s scale=%r" % (s["id"], sh.get("scale")))
        if sh.get("angle") not in ANGLES:
            bad.append("%s angle=%r" % (s["id"], sh.get("angle")))
        if sh.get("motion") not in MOTION:
            bad.append("%s motion=%r" % (s["id"], sh.get("motion")))
    rows.append(("shot vocabulary is known", not bad,
                 "all values in vocabulary" if not bad else "; ".join(bad)))

    # declared scale must match where the camera actually stands
    mism = []
    for s in shots:
        sh = s.get("shot") or {}
        d = cam.get(s["id"])
        if d is None or not sh.get("scale"):
            continue
        if band(d) != sh["scale"] and not sh.get("scale_override"):
            mism.append("%s says %s, camera at %.1f m (%s)" % (s["id"], sh["scale"], d, band(d)))
    rows.append(("declared scale matches the camera", not mism,
                 "all shots honest" if not mism else "; ".join(mism)))

    # no two neighbours share a motif
    rep = []
    for a, b in zip(shots, shots[1:]):
        sa, sb = a.get("shot") or {}, b.get("shot") or {}
        if sa.get("kind") == sb.get("kind") and sa.get("angle") == sb.get("angle") \
                and sa.get("scale") == sb.get("scale"):
            rep.append("%s→%s" % (a["id"], b["id"]))
    rows.append(("no two neighbouring shots share kind+scale+angle", not rep,
                 "all cuts change the motif" if not rep else "repeat: " + ", ".join(rep)))

    kinds = [s["shot"]["kind"] for s in shots]
    uniq = len(set(kinds))
    need = max(3, math.ceil(n * 0.4))
    rows.append(("at least %d distinct shot kinds in %d shots" % (need, n), uniq >= need,
                 "%d kinds: %s" % (uniq, ", ".join(sorted(set(kinds))))))

    from collections import Counter
    share = Counter(kinds).most_common(1)[0]
    rows.append(("no kind takes more than 40 % of the film", share[1] / n <= 0.4,
                 "%s is %d/%d" % (share[0], share[1], n)))

    scales = [s["shot"]["scale"] for s in shots]
    need_close = n >= 8
    rows.append(("at least two scales, and a close shot when n ≥ 8",
                 len(set(scales)) >= 2 and (not need_close or "close" in scales),
                 "scales: " + ", ".join(sorted(set(scales)))))

    angles = [s["shot"]["angle"] for s in shots]
    rows.append(("the first three shots use at least two angles", len(set(angles[:3])) >= 2,
                 "first three: " + ", ".join(angles[:3])))

    fast = [s["id"] for s in shots
            if (s.get("shot") or {}).get("motion") == "parts" and float(tl[s["id"]]["dur"]) > 4.0]
    rows.append(("a parts-only beat is under 4 s", not fast,
                 "ok" if not fast else "too long: " + ", ".join(fast)))

    table = [{
        "id": s["id"], "dur": tl[s["id"]]["dur"],
        "kind": s["shot"]["kind"], "scale": s["shot"]["scale"],
        "angle": s["shot"]["angle"], "motion": s["shot"]["motion"],
        "cam": ("%.1f m" % cam[s["id"]]) if s["id"] in cam else "",
    } for s in shots]
    return rows, table


def render_md(table, rows, total):
    out = ["# Shot plan", "",
           "Planned before any geometry is written. The gates below are run by `check.py`, so a",
           "plan that collapses into one motif fails the build instead of shipping.", "",
           "| # | id | dur | kind | scale | angle | motion | camera |",
           "|---|----|-----|------|-------|-------|--------|--------|"]
    for i, r in enumerate(table, 1):
        out.append("| %d | %s | %.2f s | %s | %s | %s | %s | %s |" % (
            i, r["id"], float(r["dur"]), r.get("kind", "—"), r.get("scale", "—"),
            r.get("angle", "—"), r.get("motion", "—"), r.get("cam", "")))
    out += ["", "Total %.2f s." % total, "", "## Variety gates", ""]
    for name, ok, detail in rows:
        out.append("- %s **%s** — %s" % ("✅" if ok else "❌", name, detail))
    return "\n".join(out) + "\n"


def main():
    here = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
    sc = json.loads((here / "script.json").read_text())
    tl = json.loads((here / "timeline.json").read_text())
    au = json.loads((here / "audit.json").read_text()) if (here / "audit.json").exists() else None
    rows, table = evaluate(sc, tl, au)
    print(render_md(table, rows, tl["total"]))
    ok = all(r[1] for r in rows)
    (here / "plan.md").write_text(render_md(table, rows, tl["total"]))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
