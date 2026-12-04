#!/usr/bin/env python3
"""t19: assert g3 pre-still gates and freeze evidence, without rendering.

Writes rebuild3/diagnostics/evidence/pre_still_g3.json. Reads only frozen files.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
PROJECT = ROOT / "shorts/projects/2026-12-01/008-blue-soldier-hunts"
REBUILD3 = PROJECT / "rebuild3"
OUT = REBUILD3 / "diagnostics/evidence/pre_still_g3.json"
CONTRACT = PROJECT / "rebuild2/visual_contract.json"
BUDGET = REBUILD3 / "visual_budget.json"
BUDGET_SIDECAR = REBUILD3 / "visual_budget.json.sha256"
AUDIT = REBUILD3 / "audit/evidence/build_audit.json"
HARNESS = PROJECT / "rebuild2/look/render_stills.py"
EXPECTED_CANONICAL = "7997a5eb2de42bd492ecc4d77ec2dca6d819491a617ea704b64893f0bf62a8cd"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(cmd: list[str], cwd: Path) -> dict:
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=60)
    return {"command": " ".join(cmd), "cwd": str(cwd), "stdout": proc.stdout,
            "stderr": proc.stderr, "exit_code": proc.returncode,
            "seconds_cap": 330}


def main() -> int:
    check = run(["python3", "shorts/scripts/visual_contract.py", "check",
                 "--contract", "shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild2/visual_contract.json"], ROOT)
    budget_check = run(["sha256sum", "-c",
                        "shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild3/visual_budget.json.sha256"], ROOT)
    stdout = json.loads(check["stdout"])
    assert check["exit_code"] == 0
    assert stdout.get("ok") is True and stdout.get("status") == "OK"
    assert stdout.get("changed_paths") == [] and stdout.get("missing_paths") == []
    canonical = hashlib.sha256(json.dumps(json.loads(CONTRACT.read_text()),
                                          sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    assert canonical == EXPECTED_CANONICAL, (canonical, EXPECTED_CANONICAL)
    assert budget_check["exit_code"] == 0, budget_check

    audit = json.loads(AUDIT.read_text())
    ranked = audit["ranked_root_causes"]
    assert len(ranked) >= 6
    assert len(audit["shots"]) == 14
    assert {r["cause"]: r["supported"] for r in ranked}["SUN illumination inverted (light rays point away from set)"] is True

    stills = sorted(str(p.relative_to(ROOT)) for p in REBUILD3.rglob("*")
                    if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".exr"))
    doc = {
        "task": "t19 pre-still gates, g3 diagnostics",
        "schema": "g3_t19_pre_still_gates_v1",
        "root": str(ROOT),
        "contract_check": check,
        "contract_canonical_sha256": canonical,
        "contract_raw_sha256": sha256(CONTRACT),
        "budget_sha256_check": budget_check,
        "budget_raw_sha256": sha256(BUDGET),
        "budget_sidecar_sha256": sha256(BUDGET_SIDECAR),
        "audit_ranked_suspects_read": ranked,
        "audit_sha256": sha256(AUDIT),
        "audit_shots_measured": len(audit["shots"]),
        "harness": {"path": str(HARNESS.relative_to(ROOT)),
                    "sha256": sha256(HARNESS),
                    "extension": "none; existing render_stills.py used unchanged with --out/--checkpoint redirected into rebuild3/diagnostics"},
        "existing_g3_stills_before_first_still": stills,
        "shot_choice": {
            "diagnostic_void": 7,
            "diagnostic_void_why": "g2 corrected pass shot 7: median lum 13.00, p10 0.70, p90 14.00, edge 0, no actors/set read; T2 audit sees the largest in-frustum triangle count of the void shots (16404) with union coverage 0.372, so lit-capable geometry is in frame yet reads as world-colour void.",
            "control": 8,
            "control_why": "g2 corrected pass shot 8: median lum 36.18, actors/set/concrete/sun reads true, and a comparable 16054 in-frustum triangles with union coverage 0.978; a readable control with similar geometry isolates illumination/material/render-state from culling or missing assets.",
            "alternatives_not_chosen": "shot 12 is also void (median 13, p10 0.70) but has fewer in-frustum triangles (11741); shot 13 is not a readable control (median 13) despite a set read, so it cannot serve the control role within the two-still cap.",
            "total_diagnostic_stills_allowed": 2,
        },
        "no_first_still_yet": True,
        "verdict": "PASS: all g3 pre-still gates asserted; may render at most two bounded diagnostic stills now",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"pre_still_evidence": str(OUT.relative_to(ROOT)),
                      "sha256": sha256(OUT), "shots": [7, 8],
                      "contract_exit": check["exit_code"],
                      "budget_exit": budget_check["exit_code"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
