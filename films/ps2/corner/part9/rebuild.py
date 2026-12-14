"""Restore into a new directory, strip derived inputs and compare the actual rebuild."""

from pathlib import Path
import hashlib, json, subprocess as sp, sys, tempfile, zipfile, os, time


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def run():
    source = Path(__file__).resolve().parents[1]
    from storage import output

    arc = output(sys.argv[1])
    approved = sha(output("out/part9.mp4"))
    assert json.loads(output("out/part9/source_hashes.json").read_text())["out/part9.mp4"] == approved
    archive_sha = sha(arc)
    tempbase = output("out/part9")
    target = Path(tempfile.mkdtemp(prefix="corner-9-restore-", dir=tempbase))
    print(target, flush=True)
    keys = ["out/part9.mp4", "audio/part9/mix.wav"] + [
        "part9/" + k + ".json" for k in ["shots", "performance", "cameras", "animation", "articulation"]
    ]
    for folder in ["audio/part9", "media/cast_part9", "media/part9"]:
        keys.extend(
            str(f.relative_to(source))
            for f in sorted((source / folder).glob("*"))
            if f.suffix in (".wav", ".glb", ".json")
        )
    keys += ["part9/storyboard/STORYBOARD." + ext for ext in ["json", "md", "png"]]
    keys += [
        "out/part9/" + name
        for name in ["captions.srt", "mixcheck.json", "source_hashes.json", "blender_import.json"]
        if (source / "out/part9" / name).exists()
    ]
    keys = list(dict.fromkeys(keys))
    with zipfile.ZipFile(arc) as z:
        assert not any(Path(k).is_absolute() or ".." in Path(k).parts for k in z.namelist())
        assert len(set(z.namelist())) == len(z.namelist())
        assert not any((i.external_attr >> 16) & 0o170000 == 0o120000 for i in z.infolist())
        z.extractall(target)
    manifest = json.loads((target / "input-manifest.json").read_text())
    assert set(manifest) == {str(p.relative_to(target)) for p in target.rglob("*") if p.is_file()} - {
        "input-manifest.json"
    }
    for k, h in manifest.items():
        assert sha(target / k) == h, k
    assert not (target / "out/part9.mp4").exists()
    assert not (target / "out/part9/candidate.mp4").exists()
    for k in keys:
        (target / k).unlink(missing_ok=True)
    for k in [
        "out/part9/verification/checks.json",
        "out/part9/verification/reproduction.json",
        "out/part9/source_hashes.json",
        "out/part9/blender_import.json",
        "out/part9/mixcheck.json",
        "out/part9/contact_sheet.jpg",
        "part9/storyboard/STORYBOARD.md",
        "part9/storyboard/STORYBOARD.png",
        "part9/storyboard/STORYBOARD.json",
    ]:
        (target / k).unlink(missing_ok=True)
    env = {k: os.environ[k] for k in ["PATH", "HOME", "LANG", "XDG_RUNTIME_DIR"] if k in os.environ}
    env.update(PYTHONDONTWRITEBYTECODE="1", UV_OFFLINE="1", PYTHONNOUSERSITE="1")
    env.update(PATH="/workspace/venv/bin:" + env["PATH"])
    start = time.monotonic()
    with (target / "restore.log").open("w") as log:
        print("Cleared derived targets", keys, "environment", env, file=log, flush=True)
        sp.run(["bash", "build_part9.sh"], cwd=target, env=env, stdout=log, stderr=sp.STDOUT, check=True)
        rebuilt_candidate = sha(target / "out/part9/candidate.mp4")
        assert (target / "out/part9/candidate.sha256").read_text() == rebuilt_candidate + "  out/part9/candidate.mp4\n"
        print("Rebuilt movie", rebuilt_candidate, "approved", approved, file=log, flush=True)
        if rebuilt_candidate != approved:
            raise ValueError("Rebuilt candidate differs from the exact approved bytes.")
        sp.run(
            ["bash", "build_part9.sh", "promote"],
            cwd=target,
            env=env,
            stdout=log,
            stderr=sp.STDOUT,
            check=True,
        )
        sp.run(
            ["bash", "build_part9.sh", "verify"],
            cwd=target,
            env=env,
            stdout=log,
            stderr=sp.STDOUT,
            check=True,
        )
        proc = sp.run(
            [
                "python3",
                "out/part9/checker/tools/video_check.py",
                "part9",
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
        assert proc.returncode == 0 and "PASS part9" in proc.stdout
    (source / "out/part9/verification/restore.log").write_bytes((target / "restore.log").read_bytes())
    original = {k: sha(source / k) for k in keys}
    rebuilt = {k: sha(target / k) for k in keys}
    assert json.loads((target / "out/part9/verification/checks.json").read_text())["status"] == "pass"
    assert sha(arc) == archive_sha
    assert original["out/part9.mp4"] == rebuilt["out/part9.mp4"] == approved
    result = dict(
        approved_sha256=approved,
        input_manifest_sha256=sha(target/"input-manifest.json"),
        preflight=proc.stdout.strip(),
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
    (source / "out/part9/verification/reproduction.json").write_text(json.dumps(result, indent=2) + "\n")
    assert original == rebuilt


if __name__ == "__main__":
    run()
