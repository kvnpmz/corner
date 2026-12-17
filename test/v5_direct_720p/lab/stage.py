"""Make stage/, a fresh copy of the live pipeline's inputs, to rehearse wiring V6 into the live tree.

Copies the files of manifest/v4_inputs.sha256 from v4/ and checks each against the manifest and
against the live tree as it stands now, so the rehearsal starts from the bytes the live change
will be applied to.  Read-only on the live tree.
"""
import hashlib
import shutil
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
PROJECT = Path("/workspace/films/ps2/corner")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    stage = LAB / "stage"
    if stage.exists():
        raise SystemExit("stage/ already exists; refusing to overwrite")
    partial = LAB / "stage.partial"
    partial.mkdir()
    differs, missing, count = [], [], 0
    for line in (LAB / "manifest/v4_inputs.sha256").read_text().splitlines():
        digest, rel = line.split("  ", 1)
        source = LAB / "v4" / rel
        assert sha(source) == digest, f"{rel} changed in v4/"
        live = PROJECT / rel
        if not live.is_file():
            missing.append(rel)
        elif sha(live) != digest:
            differs.append(rel)
        dest = partial / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, dest)
        count += 1
    partial.rename(stage)
    print("Copied", count, "files")
    print("Live differs:", differs)
    print("Live missing:", missing)


if __name__ == "__main__":
    sys.exit(main())
