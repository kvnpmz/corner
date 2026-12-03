#!/usr/bin/env python3
"""Map frozen 42 sample rows (plus their next-frame lookups) onto the ONE still per shot.

This is explicit about the budget limit: temporal-consistency values derived from
reusing one still are degenerate and must be reported as such, not as motion proof.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

REBUILD = Path(__file__).resolve().parents[1]
SPEC = REBUILD / "contract/visual_contract_spec.json"
STILLS = Path(__import__("sys").argv[1]).resolve()
OUT = REBUILD / "look/score_manifest.json"


def main() -> int:
    spec = json.loads(SPEC.read_text())
    rows = spec["sampling"]["sample_frames"]
    ends = {int(s["shot"]): float(s["ref_t1"])
            for s in json.loads((REBUILD / "scene/blocking.json").read_text())["shots"]}
    pre = json.loads((REBUILD / "look/preflight_zero_render.json").read_text())
    frames = {int(r["shot"]): int(r["render_frame"]) for r in pre["rows"]}
    entries = []
    seen = set()
    for row in rows:
        shot, frame = int(row["shot"]), int(row["frame"])
        nxt = min(frame + 1, math.ceil(ends[shot] * 30 - 1e-9) - 1)
        for f in {frame, nxt}:
            if (shot, f) in seen:
                continue
            seen.add((shot, f))
            entries.append({"shot": shot, "frame": f,
                            "path": str(STILLS / f"f_{frames[shot]:05d}.png")})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"frames": entries}, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"manifest_entries": len(entries), "unique_stills": len(frames),
                      "out": str(OUT)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
