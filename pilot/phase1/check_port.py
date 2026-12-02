#!/usr/bin/env python3
"""Verify the t31 kit3d port against pilot/phase1/port_manifest.json.

Hard gate: shorts/kit3d/bunker.py must be the block-primitive build
(8841 B), never the old slab extrusion (6597 B).

Checks, for every manifest entry:
  * destination file exists and its byte size equals the manifest size
  * destination sha256 equals the manifest sha256
  * if the recorded source path still exists, sha256(source) == sha256(destination)

Exits non-zero on any mismatch. Prints the byte size of every file.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MANIFEST = HERE / "port_manifest.json"
EXPECTED_BUNKER_BYTES = 8841
FORBIDDEN_BUNKER_BYTES = 6597


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    errors: list[str] = []
    manifest = json.loads(MANIFEST.read_text())

    gate = manifest.get("gate", {})
    gate_path = ROOT / gate.get("path", "shorts/kit3d/bunker.py")
    expected = int(gate.get("expected_bytes", EXPECTED_BUNKER_BYTES))
    forbidden = int(gate.get("forbidden_bytes", FORBIDDEN_BUNKER_BYTES))

    print("kit3d port check")
    print("================")
    print(f"{'file':38s} {'bytes':>10s}  sha256")
    for entry in manifest["files"]:
        rel = entry["path"]
        dest = ROOT / rel
        want_size = int(entry["bytes"])
        want_sha = entry["sha256"]
        if not dest.is_file():
            errors.append(f"{rel}: missing destination {dest}")
            print(f"{rel:38s} {'MISSING':>10s}")
            continue
        got_size = dest.stat().st_size
        got_sha = sha256(dest)
        print(f"{rel:38s} {got_size:>10d}  {got_sha}")
        if got_size != want_size:
            errors.append(f"{rel}: size {got_size} != manifest {want_size}")
        if got_sha != want_sha:
            errors.append(f"{rel}: sha256 {got_sha} != manifest {want_sha}")
        src = Path(entry["source_path"]) if entry.get("source_path") else None
        if src is not None and src.is_file():
            src_sha = sha256(src)
            src_size = src.stat().st_size
            if src_sha != got_sha:
                errors.append(f"{rel}: sha256(source {src}) {src_sha} != destination {got_sha}")
            if src_size != got_size:
                errors.append(f"{rel}: size(source {src}) {src_size} != destination {got_size}")
            print(f"{'  source':38s} {src_size:>10d}  {src_sha}")
        elif src is not None:
            print(f"{'  source':38s} {'ABSENT':>10s}  (source worktree gone; manifest sha used)")

    # Hard bunker.py gate, independent of the manifest body.
    if not gate_path.is_file():
        errors.append(f"gate: {gate_path} is missing")
        bunker_bytes = -1
    else:
        bunker_bytes = gate_path.stat().st_size
    print()
    print(f"GATE {gate_path.relative_to(ROOT)}: {bunker_bytes} bytes "
          f"(expected {expected}, forbidden {forbidden})")
    if bunker_bytes != expected:
        errors.append(f"gate: bunker.py is {bunker_bytes} B, expected {expected} B")
    if bunker_bytes == forbidden:
        errors.append(f"gate: bunker.py is the forbidden {forbidden} B slab extrusion")

    if errors:
        print("\nFAIL")
        for err in errors:
            print(f"  - {err}")
        return 1
    print("\nPASS: all sha256 pairs match; bunker.py is the 8841 B block-primitive build")
    return 0


if __name__ == "__main__":
    sys.exit(main())
