#!/usr/bin/env python3
"""Apply t5's frozen blocking_overrides to t3 blocking, with SHA proof.

Deterministic, read-only on camera/shots.json and contract.  With --commit it
also writes the effective table back to scene/blocking.json (explicit t6 grant).
Always writes look/effective_blocking.json with the applied-change table.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

REBUILD = Path(__file__).resolve().parents[1]
SHOTS = REBUILD / "camera/shots.json"
BLOCKING = REBUILD / "scene/blocking.json"
OUT = REBUILD / "look/effective_blocking.json"


def canonical(obj: object) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()


def sha(obj: object) -> str:
    return hashlib.sha256(canonical(obj)).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--commit", action="store_true", help="write applied table to scene/blocking.json")
    args = ap.parse_args()
    cam = json.loads(SHOTS.read_text())
    doc = json.loads(BLOCKING.read_text())
    overrides = cam["blocking_overrides"]
    expected = cam["blocking_overrides_sha256"]
    actual = sha(overrides)
    assert actual == expected, (actual, expected)
    assert len(overrides) == len({(o["shot"], o["actor"], o["field"]) for o in overrides})

    applied = []
    for ov in overrides:
        shot = next(s for s in doc["shots"] if int(s["shot"]) == int(ov["shot"]))
        actor = next(a for a in shot["actors"] if a["id"] == ov["actor"])
        current = list(actor[ov["field"]])
        # Idempotent: a second run sees the already-applied override.
        assert current == list(ov["old"]) or current == list(ov["new"]), (current, ov)
        old = list(ov["old"])
        actor[ov["field"]] = list(ov["new"])
        if ov.get("pose") and actor.get("pose") != ov["pose"]:
            actor["pose"] = ov["pose"]
            if ov["field"] == "position_start":
                actor["pose_start"] = ov["pose"]
            elif ov["field"] == "position_mid":
                actor["pose_mid"] = ov["pose"]
            elif ov["field"] == "position_end":
                actor["pose_end"] = ov["pose"]
        if ov.get("yaw_deg") is not None:
            actor["yaw_deg"] = ov["yaw_deg"]
        applied.append({"shot": ov["shot"], "actor": ov["actor"], "field": ov["field"],
                        "old": old, "new": list(ov["new"]), "pose": actor.get("pose"),
                        "yaw_deg": actor.get("yaw_deg"),
                        "sha256_of_override": sha(ov)})

    # Keep the derived root-motion record consistent with applied positions.
    for shot in doc["shots"]:
        for actor in shot["actors"]:
            actor["root_motion_m"] = [round(actor["position_end"][i] - actor["position_start"][i], 6)
                                      for i in range(3)]

    assert len(applied) == len(overrides), (len(applied), len(overrides))
    assert {(a["shot"], a["actor"], a["field"]) for a in applied} == \
           {(o["shot"], o["actor"], o["field"]) for o in overrides}
    for ov in overrides:
        shot = next(s for s in doc["shots"] if int(s["shot"]) == int(ov["shot"]))
        actor = next(a for a in shot["actors"] if a["id"] == ov["actor"])
        assert list(actor[ov["field"]]) == list(ov["new"])

    doc["t5_overrides_applied"] = {
        "source": "camera/shots.json",
        "source_sha256": hashlib.sha256(SHOTS.read_bytes()).hexdigest(),
        "overrides_sha256": actual,
        "applied_count": len(applied),
        "override_set_equals_applied_set": True,
        "changes": applied,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n")
    if args.commit:
        BLOCKING.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"applied": len(applied), "override_count": len(overrides),
                      "overrides_sha256": actual, "expected_sha256": expected,
                      "sha_match": actual == expected,
                      "effective_sha256": hashlib.sha256(OUT.read_bytes()).hexdigest(),
                      "committed_to_blocking_json": bool(args.commit)}, indent=2))
    return 0 if actual == expected else 4


if __name__ == "__main__":
    raise SystemExit(main())
