#!/usr/bin/env python3
"""Hash + acceptance check for the t17 build-only audit evidence.

Writes rebuild3/audit/evidence/sha256_manifest.json (+ .sha256 sidecar) with
SHA-256 for every audited input and every output file, then re-verifies them.
Read-only with respect to all files except the two manifest files.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence"
MANIFEST = EVIDENCE / "sha256_manifest.json"
SIDECAR = EVIDENCE / "sha256_manifest.json.sha256"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    audit = json.loads((EVIDENCE / "build_audit.json").read_text())
    inputs = dict(audit["inputs_sha256"])
    inputs.pop("rebuild2/visual_contract.json:canonical_sha256", None)
    worktree = HERE.parents[5]
    files = dict(inputs)
    for p in sorted(HERE.rglob("*")):
        if not p.is_file() or p in (MANIFEST, SIDECAR):
            continue
        rel = str(p.relative_to(worktree))
        files[rel] = sha256(p)
    errors = []
    for name, digest in sorted(files.items()):
        path = worktree / name
        if not path.is_file():
            errors.append(f"missing: {name}")
        elif sha256(path) != digest:
            errors.append(f"hash mismatch: {name}")
    shots = audit["shots"]
    required = ("triangle_frustum", "screen_coverage", "depth", "normal_facing",
                "lights", "exposure", "occlusion_suspects", "camera", "material_slots")
    if len(shots) != 14:
        errors.append(f"expected 14 shots, got {len(shots)}")
    for s in shots:
        for key in required:
            if key not in s:
                errors.append(f"shot {s.get('shot')} missing {key}")
        if not s["triangle_frustum"]["triangles_in_frustum"]:
            errors.append(f"shot {s.get('shot')} has zero in-frustum triangles")
    for script in (HERE / "audit_build.py", HERE / "finalize_evidence.py"):
        if re.search(r"bpy\.ops\.render\.[A-Za-z_]+\(", script.read_text()):
            errors.append(f"render call found in {script.name}")
    if not audit.get("no_render_calls"):
        errors.append("audit does not assert no render calls")
    if audit["frozen_contract_check"]["canonical_sha256"] != \
            "7997a5eb2de42bd492ecc4d77ec2dca6d819491a617ea704b64893f0bf62a8cd":
        errors.append("frozen contract canonical hash is wrong")
    manifest = {
        "schema": "bunker-rebuild/g3-audit-sha256-manifest@1",
        "task": "t17",
        "note": ("Self hash is in the .sha256 sidecar; manifest.json and sidecar "
                 "are excluded from the files map to avoid a circular digest."),
        "json_parses": True,
        "shot_count": len(shots),
        "acceptance_errors": errors,
        "status": "PASS" if not errors else "FAIL",
        "files": dict(sorted(files.items())),
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    digest = sha256(MANIFEST)
    SIDECAR.write_text(f"{digest}  {MANIFEST.name}\n")
    print(json.dumps({"status": manifest["status"], "files": len(files),
                      "manifest_sha256": digest, "errors": errors}, sort_keys=True))
    return 0 if not errors else 2


if __name__ == "__main__":
    raise SystemExit(main())
