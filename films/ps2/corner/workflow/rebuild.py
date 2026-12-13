"""Restore into a new directory, strip derived inputs and compare the actual rebuild."""

from pathlib import Path
import hashlib, json, subprocess as sp, sys, tempfile, zipfile, os, time


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def run():
    source = Path(__file__).resolve().parents[1]
    arc = Path(sys.argv[1]).resolve()
    target = Path(tempfile.mkdtemp(prefix="corner-restore-"))
    print(target, flush=True)
    keys = ["out/part6.mp4", "audio/part6/mix.wav"] + [
        "part6/" + k + ".json" for k in ["shots", "performance", "cameras", "animation", "articulation"]
    ]
    with zipfile.ZipFile(arc) as z:
        assert not any(Path(k).is_absolute() or ".." in Path(k).parts for k in z.namelist())
        z.extractall(target)
    manifest = json.loads((target / "input-manifest.json").read_text())
    for k, h in manifest.items():
        assert sha(target / k) == h, k
    for k in keys:
        (target / k).unlink(missing_ok=True)
    for k in [
        "out/part6/verification/checks.json",
        "out/part6/verification/reproduction.json",
        "out/part6/source_hashes.json",
        "part6/storyboard/STORYBOARD.json",
    ]:
        (target / k).unlink(missing_ok=True)
    env = {k: os.environ[k] for k in ["PATH", "HOME", "LANG", "XDG_RUNTIME_DIR"] if k in os.environ}
    start = time.monotonic()
    with (target / "restore.log").open("w") as log:
        sp.run(["bash", "build_part6.sh"], cwd=target, env=env, stdout=log, stderr=sp.STDOUT, check=True)
    original = {k: sha(source / k) for k in keys}
    rebuilt = {k: sha(target / k) for k in keys}
    assert json.loads((target / "out/part6/verification/checks.json").read_text())["status"] == "pass"
    result = dict(
        status="identical" if original == rebuilt else "differs",
        archive=arc.name,
        archive_sha256=sha(arc),
        inputs_verified=len(manifest),
        workdir=str(target),
        rebuilt_seconds=round(time.monotonic() - start, 2),
        sha256=original,
        isolated_sha256=rebuilt,
    )
    print(json.dumps(result, indent=1))
    (source / "out/part6/verification/reproduction.json").write_text(json.dumps(result, indent=2) + "\n")
    assert original == rebuilt


if __name__ == "__main__":
    run()
