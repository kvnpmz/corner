"""Copy the finished V4 pipeline out of the production tree into this lab, read-only on the source.

Creates v4/ (pristine control) and v5/ (the experiment starts as the same bytes).  Every file is
checked twice: against the file list and hashes of the C optimization snapshot, and, for the 99
renderer and input sources, against the fingerprints the C session recorded with its last
benchmark run.  Nothing is written outside this folder.
"""

import hashlib
import json
import shutil
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
PROJECT = Path("/workspace/films/ps2/corner")
LISTING = Path("/root/zig-render-lab/results/c_inputs.sha256")
RECORDS = [PROJECT / "out/part15/verification/speed3" / k / "result.json" for k in ("real1", "real2", "real3", "repaint")]
EXTRA = ["out/part15/verification/speed3/live.py"]
DOCS = {"part15/README.md"}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    assert not LAB.is_relative_to(PROJECT) and not LAB.is_relative_to("/mnt")
    if any((LAB / k).exists() for k in ("v4", "v5")):
        raise SystemExit("v4/ or v5/ already exists; refusing to overwrite")
    listed = {}
    for line in LISTING.read_text().splitlines():
        digest, rel = line.split("  ", 1)
        rel = Path(rel)
        assert not rel.is_absolute() and ".." not in rel.parts
        listed[str(rel)] = digest
    recorded = {}
    for record in RECORDS:
        for rel, digest in json.loads(record.read_text())["sources"].items():
            assert recorded.setdefault(rel, digest) == digest, rel
    assert set(recorded) <= set(listed), sorted(set(recorded) - set(listed))
    staging = LAB / "v4.partial"
    staging.mkdir()
    manifest = {}
    for rel in [*listed, *EXTRA]:
        source = PROJECT / rel
        assert source.is_file() and not source.is_symlink(), source
        dest = staging / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, dest)
        digest = sha(dest)
        assert digest == sha(source), f"{rel} changed while it was being copied"
        if rel in listed and rel not in DOCS:
            assert digest == listed[rel], f"{rel} differs from the C snapshot listing"
        if rel in recorded:
            assert digest == recorded[rel], f"{rel} differs from the C session's last benchmark"
        manifest[rel] = digest
    text = "".join(f"{digest}  {rel}\n" for rel, digest in sorted(manifest.items()))
    (LAB / "manifest/v4_inputs.sha256").write_text(text)
    staging.rename(LAB / "v4")
    shutil.copytree(LAB / "v4", LAB / "v5", symlinks=False)
    print("Copied", len(manifest), "files;", len(recorded), "match the C session's benchmark fingerprints")
    print("Manifest", sha(LAB / "manifest/v4_inputs.sha256"))


if __name__ == "__main__":
    sys.exit(main())
