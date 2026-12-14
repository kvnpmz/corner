"""Audit the historic tree against a baseline and the edition manifests."""

from pathlib import Path as P
import hashlib, json, sys, zipfile

v = P("out/part9/verification")


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def files():
    for pattern in (
        "part[5678]",
        "shared",
        "media/cast_part[78]",
        "audio/part[678]",
        "out/part[5678]*",
        "out/legacy-deliveries",
        "build_part[5678].sh",
    ):
        for base in P(".").glob(pattern):
            for p in [base] if base.is_file() else base.rglob("*"):
                if p.is_file() and "__pycache__" not in p.parts:
                    yield p


paths = {str(p): sha(p) for p in files()}
base = v / "before.json"
if "--baseline" in sys.argv:
    with base.open("x") as f:
        json.dump(paths, f, indent=1, sort_keys=True)
assert paths == json.loads(base.read_text())
report = {}
for i in ("6", "7", "8", "8-knitter"):
    path = P("out/part" + i)
    m = json.loads((path / "source_hashes.json").read_text())
    delta = {}
    for k, h in m.items():
        p = P(k)
        if i == "8-knitter" and k == "out/part8.mp4":
            p = P("out/part8-knitter.mp4")
        if not p.exists() or (paths.get(str(p)) or sha(p)) != h:
            delta[k] = h
    if i.startswith("8"):
        with zipfile.ZipFile(next(path.glob("*.zip"))) as archive:
            for k, h in delta.items():
                assert hashlib.sha256(archive.read(k)).hexdigest() == h, k
    else:
        assert not delta, delta
    report[i] = dict(total=len(m), verified_from_archive_instead_of_live=list(delta))
print(report)
(v / "preservation.json").write_text(json.dumps(dict(baseline=len(paths), manifests=report), indent=1))
