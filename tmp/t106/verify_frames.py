#!/usr/bin/env python3
"""t106 read-only check of the handoff frames against the t100 manifest.

Writes tmp/t106/frames_verify.json. Never writes to the project or /workspace.
"""
import hashlib
import json
from pathlib import Path

FD = Path("/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts/frames")
OUT = Path(__file__).resolve().parent / "frames_verify.json"

man = json.loads((FD / "t100_manifest.json").read_text())
files = [e["name"] for e in man["files"]]
expected = ["f_%05d.png" % i for i in range(man["count"])]
missing = [n for n in expected if not (FD / n).is_file()]
extra = sorted(p.name for p in FD.glob("*.png") if p.name not in set(expected))
size_mismatch = [(e["name"], e["bytes"], (FD / e["name"]).stat().st_size)
                 for e in man["files"]
                 if (FD / e["name"]).stat().st_size != e["bytes"]]
spot_bad = []
for e in man["spot_sha"]:
    got = hashlib.sha256((FD / e["name"]).read_bytes()).hexdigest()
    if got != e["sha256"]:
        spot_bad.append(e["name"])
disk_total = sum((FD / n).stat().st_size for n in expected)
frames_json = json.loads((FD / "frames.json").read_text())
render = json.loads((FD / "render.json").read_text())

res = {
    "frame_dir": str(FD),
    "manifest": str(FD / "t100_manifest.json"),
    "count_disk": len(list(FD.glob("*.png"))),
    "count_manifest": man["count"],
    "names_expected": len(expected),
    "missing": missing,
    "extra": extra,
    "size_mismatch": size_mismatch,
    "total_bytes_disk": disk_total,
    "total_bytes_manifest": man["total_bytes"],
    "canvas_check": man["canvas_check"],
    "fps_manifest": man["fps"],
    "size_manifest": man["size"],
    "spot_sha_checked": len(man["spot_sha"]),
    "spot_sha_bad": spot_bad,
    "frames_json": frames_json,
    "render_json": {k: v for k, v in render.items() if k != "done"},
    "ok": not (missing or extra or size_mismatch or spot_bad)
          and disk_total == man["total_bytes"],
}
OUT.write_text(json.dumps(res, indent=1) + "\n")
print("VERIFY ok" if res["ok"] else "VERIFY fail")
print(json.dumps({k: res[k] for k in ("count_disk", "total_bytes_disk",
                                      "spot_sha_checked", "spot_sha_bad",
                                      "missing", "extra", "size_mismatch")}))
