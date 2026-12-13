"""Restore into a new directory, strip derived inputs and compare the actual rebuild."""

from pathlib import Path
import hashlib, json, subprocess as sp, sys, tempfile, zipfile, os, time


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def run():
    source = Path(__file__).resolve().parents[1]
    arc = Path(sys.argv[1]).resolve()
    from storage import local
    tempbase = Path(tempfile.gettempdir()).resolve()
    if tempbase.is_relative_to("/mnt"):
        tempbase = local("out")
    target = Path(tempfile.mkdtemp(prefix="corner-8-restore-", dir=tempbase))
    print(target, flush=True)
    keys = ["out/part8.mp4", "audio/part8/mix.wav"] + [
        "part8/" + k + ".json" for k in ["shots", "performance", "cameras", "animation", "articulation"]
    ]
    for folder in ["audio/part8", "media/cast_part8", "media/part8"]:
        keys.extend(
            str(f.relative_to(source))
            for f in sorted((source / folder).glob("*"))
            if f.suffix in (".wav", ".glb", ".json")
        )
    keys += ["part8/storyboard/STORYBOARD." + ext for ext in ["json", "md", "png"]]
    keys += [
        "out/part8/" + name
        for name in ["captions.srt", "mixcheck.json", "source_hashes.json", "blender_import.json"]
        if (source / "out/part8" / name).exists()
    ]
    keys = list(dict.fromkeys(keys))
    with zipfile.ZipFile(arc) as z:
        assert not any(Path(k).is_absolute() or ".." in Path(k).parts for k in z.namelist())
        z.extractall(target)
    manifest = json.loads((target / "input-manifest.json").read_text())
    assert set(manifest) == {str(p.relative_to(target)) for p in target.rglob("*") if p.is_file()} - {
        "input-manifest.json"
    }
    for k, h in manifest.items():
        assert sha(target / k) == h, k
    for k in keys:
        (target / k).unlink(missing_ok=True)
    for k in [
        "out/part8/verification/checks.json",
        "out/part8/verification/reproduction.json",
        "out/part8/source_hashes.json",
        "out/part8/blender_import.json",
        "out/part8/mixcheck.json",
        "out/part8/contact_sheet.jpg",
        "part8/storyboard/STORYBOARD.md",
        "part8/storyboard/STORYBOARD.png",
        "part8/storyboard/STORYBOARD.json",
    ]:
        (target / k).unlink(missing_ok=True)
    env = {k: os.environ[k] for k in ["PATH", "HOME", "LANG", "XDG_RUNTIME_DIR"] if k in os.environ}
    env.update(PATH="/workspace/venv/bin:" + env["PATH"])
    start = time.monotonic()
    with (target / "restore.log").open("w") as log:
        print("Cleared derived targets", keys, "environment", env, file=log, flush=True)
        sp.run(["bash", "build_part8.sh"], cwd=target, env=env, stdout=log, stderr=sp.STDOUT, check=True)
        sp.run(["bash", "build_part8.sh", "promote"], cwd=target, env=env, stdout=log, stderr=sp.STDOUT, check=True)
        sp.run(
            ["bash", "build_part8.sh", "verify"],
            cwd=target,
            env=env,
            stdout=log,
            stderr=sp.STDOUT,
            check=True,
        )
        proc = sp.run(
            [
                "python3",
                "out/part8/checker/tools/video_check.py",
                "part8",
                "--root",
                str(target),
                "--force",
            ],
            cwd=target,
            env=env,
            capture_output=True,
            text=True,
        )
        print(proc.stdout, proc.stderr, file=log)
        assert proc.returncode == 0 and "PASS part8" in proc.stdout
    (source / "out/part8/verification/restore.log").write_bytes((target / "restore.log").read_bytes())
    original = {k: sha(source / k) for k in keys}
    rebuilt = {k: sha(target / k) for k in keys}
    assert json.loads((target / "out/part8/verification/checks.json").read_text())["status"] == "pass"
    result = dict(
        status="identical" if original == rebuilt else "differs",
        archive=arc.name,
        archive_sha256=sha(arc),
        checker=proc.stdout.strip(),
        environment=env,
        inputs_verified=len(manifest),
        workdir=str(target),
        rebuilt_seconds=round(time.monotonic() - start, 2),
        sha256=original,
        isolated_sha256=rebuilt,
    )
    print(json.dumps(result, indent=1))
    (source / "out/part8/verification/reproduction.json").write_text(json.dumps(result, indent=2) + "\n")
    assert original == rebuilt


if __name__ == "__main__":
    run()
