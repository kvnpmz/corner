"""Build exactly one verified release folder inside this project's out/part9/."""

from pathlib import Path as P
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, zipfile
from storage import ROOT, output, local


def sha(p):
    with p.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def assemble():
    if len(sys.argv) != 1:
        raise SystemExit("Usage: bash build_part9.sh deliver (fixed local destination)")
    os.chdir(ROOT)
    release = output("out/part9")
    dest = output("out/part9/delivery")
    if dest.exists() or dest.parent != release:
        raise FileExistsError("Preserve the current delivery and use a fresh release tree.")
    evidence = release / "verification"
    rep = json.loads((evidence / "reproduction.json").read_text())
    if rep["status"] != "identical" or rep["sha256"] != rep["isolated_sha256"]:
        raise ValueError("Finish the clean rebuild before delivery.")
    for name, h in rep["sha256"].items():
        if sha(local(name)) != h:
            raise ValueError(name)
    for name, h in json.loads((release / "source_hashes.json").read_text()).items():
        if sha(local(name)) != h:
            raise ValueError(name)
    archive = output(release / rep["archive"])
    if sha(archive) != rep["archive_sha256"]:
        raise ValueError("Changed archive")
    if sha(output("out/part9.mp4")) != rep["approved_sha256"]:
        raise ValueError("Reproduction record belongs to a different master")
    with zipfile.ZipFile(archive) as zipped:
        if zipped.testzip() is not None:
            raise ValueError("Damaged archive")
        for name in [
            "part9/INDEX.md",
            "AGENTS.md",
            "FILMMAKING.md",
            "PLAN_NEXT.md",
            "part9/SCRIPT.md",
            "part9/README.md",
            "part9/storyboard/Illustrated.pdf",
            "out/part9/captions.srt",
        ]:
            if zipped.read(name) != local(name).read_bytes():
                raise ValueError("Outdated package file " + name)
        data = zipped.read("input-manifest.json")
        inputs = json.loads(data)
        if (hashlib.sha256(data).hexdigest() != rep["input_manifest_sha256"]
            or len(inputs) != rep["inputs_verified"]
            or set(zipped.namelist()) != set(inputs) | {"input-manifest.json"}):
            raise ValueError("Rebuilt manifest differs from delivery archive")
        for name in ("out/part9/review.mp4", "out/part9/production_report.md", "out/part9/Picture-notes.pdf",
                     "out/part9/source_hashes.json", "out/part9/detail/frames.json"):
            if sha(local(name)) != inputs[name]:
                raise ValueError("Changed review or release evidence " + name)
        (evidence / "input-manifest.json").write_bytes(data)
    (release / (archive.name + ".sha256")).write_text(rep["archive_sha256"] + "  " + archive.name + "\n")
    with tempfile.TemporaryDirectory(dir=release, prefix=".ship-") as job:
        folder = P(job) / "delivery"
        folder.mkdir()

        def give(src, name=None):
            p = local(src)
            dst = output(folder / (name or p.name))
            if not dst.is_relative_to(folder):
                raise ValueError(dst)
            dst.parent.mkdir(exist_ok=True, parents=True)
            if p.is_dir():
                shutil.copytree(p, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            else:
                shutil.copyfile(p, dst)

        for p in [
            "out/part9.mp4",
            "part9/README.md",
            "part9/INDEX.md",
            "part9/SCRIPT.md",
            "part9/storyboard",
            "AGENTS.md",
            "FILMMAKING.md",
            "PLAN_NEXT.md",
        ]:
            give(p)
        for k in [
            "captions.srt",
            archive.name,
            archive.name + ".sha256",
            "production_report.md",
            "review.mp4",
            "comparisons",
            "verification",
            "detail",
            "contact_sheet.jpg",
            "Picture-notes.pdf",
            "source_hashes.json",
            "mixcheck.json",
            "blender_import.json",
        ]:
            give(release / k)
        for k in ["approved", "animation", "articulation", "cameras", "performance", "shots"]:
            give("part9/" + k + ".json", "editorial/" + k + ".json")
        for k in [
            "audition.json",
            "audition.wav",
            "audition-notes.txt",
            "reads.txt",
            "analysis2.txt",
            "isolated.txt",
        ]:
            give(release / k, "auditions/" + k)
        for row in json.loads((release / "audition.json").read_text()):
            give(row["path"], "auditions/takes/" + row["take"] + ".wav")
        give(release / "early", "early")
        give("audio/part9", "audio")
        give("media/cast_part9", "models/cast_part9")
        give("media/part9", "models/part9")
        for p in (folder / "INDEX.md", folder / "production_report.md", folder / "README.md",
                  folder / "FILMMAKING.md", folder / "PLAN_NEXT.md"):
            for url in re.findall(r"\]\(([^)]+)\)", p.read_text()):
                if url != "SHA256SUMS" and (not (folder / url).resolve().is_relative_to(folder) or not (folder / url).is_file()):
                    raise ValueError("Missing delivery link " + url)
        manifest = {str(p.relative_to(folder)): sha(p) for p in sorted(folder.rglob("*")) if p.is_file()}
        (folder / "SHA256SUMS").write_text("".join(h + "  " + k + "\n" for k, h in manifest.items()))
        subprocess.run(["sha256sum", "--check", "--quiet", "SHA256SUMS"], cwd=folder, check=True)
        folder.rename(dest)
    print(f"Verified {len(manifest)} files in {dest}")


if __name__ == "__main__":
    assemble()
