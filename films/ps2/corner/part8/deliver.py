"""Build exactly one verified release folder inside this project's out/part8/."""
from pathlib import Path as P
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, zipfile
from storage import ROOT, output, local


def sha(p):
    with p.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def assemble():
    if len(sys.argv) != 1:
        raise SystemExit("Usage: bash build_part8.sh deliver (fixed local destination)")
    os.chdir(ROOT)
    release = output("out/part8")
    dest = output("out/part8/delivery")
    if dest.exists() or dest.parent != release:
        raise FileExistsError("Preserve the current delivery and use a fresh release tree.")
    evidence = release / "verification"
    rep = json.loads((evidence/"reproduction.json").read_text())
    if rep["status"] != "identical" or rep["sha256"] != rep["isolated_sha256"]:
        raise ValueError("Finish the clean rebuild before delivery.")
    for name, h in rep["sha256"].items():
        if sha(local(name)) != h:
            raise ValueError(name)
    for name,h in json.loads((release/"source_hashes.json").read_text()).items():
        if sha(local(name)) != h:
            raise ValueError(name)
    archive = output(release/rep["archive"])
    if sha(archive) != rep["archive_sha256"]:
        raise ValueError("Changed archive")
    with zipfile.ZipFile(archive) as zipped:
        if zipped.testzip() is not None:
            raise ValueError("Damaged archive")
        for name in ["AGENTS.md","FILMMAKING.md","PLAN_NEXT.md","part8/SCRIPT.md","part8/README.md",
                     "part8/storyboard/Illustrated.pdf","out/part8/captions.srt"]:
            if zipped.read(name) != local(name).read_bytes():
                raise ValueError("Outdated package file " + name)
        (evidence/"input-manifest.json").write_bytes(zipped.read("input-manifest.json"))
    (release/(archive.name+".sha256")).write_text(rep["archive_sha256"]+"  "+archive.name+"\n")
    with tempfile.TemporaryDirectory(dir=release, prefix=".ship-") as job:
        folder = P(job)/"delivery"
        folder.mkdir()
        def give(src, name=None):
            p = local(src)
            dst = output(folder/(name or p.name))
            if not dst.is_relative_to(folder):
                raise ValueError(dst)
            dst.parent.mkdir(exist_ok=True, parents=True)
            if p.is_dir():
                shutil.copytree(p,dst,ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            else:
                shutil.copyfile(p,dst)
        for p in ["out/part8.mp4","part8/README.md","part8/INDEX.md","part8/SCRIPT.md",
                  "part8/storyboard","AGENTS.md","FILMMAKING.md","PLAN_NEXT.md"]:
            give(p)
        for k in ["captions.srt",archive.name,archive.name+".sha256","production_report.md",
                  "review.mp4","comparisons","verification","detail","contact_sheet.jpg",
                  "Picture-notes.pdf","source_hashes.json","mixcheck.json","blender_import.json"]:
            give(release/k)
        for k in ["approved","animation","articulation","cameras","performance","shots"]:
            give("part8/"+k+".json", "editorial/"+k+".json")
        for k in ["audition.json","audition.wav","audition-notes.txt","cab-trials.txt","cab-trials.wav",
                  "reads.txt","analysis.json","analysis.txt","trimmed.txt"]:
            give(release/k, "auditions/"+k)
        give("audio/part8","audio")
        give("media/cast_part8","models/cast_part8")
        give("media/part8","models/part8")
        give(release/"comparisons/clip.mp4","Opening.mp4")
        for p in (folder/"INDEX.md", folder/"production_report.md"):
            for url in re.findall(r'\]\(([^)]+)\)', p.read_text()):
                if url!="SHA256SUMS" and not (folder/url).is_file():
                    raise ValueError("Missing delivery link " + url)
        manifest={str(p.relative_to(folder)):sha(p) for p in sorted(folder.rglob("*")) if p.is_file()}
        (folder/"SHA256SUMS").write_text("".join(h+"  "+k+"\n" for k,h in manifest.items()))
        subprocess.run(["sha256sum","--check","--quiet","SHA256SUMS"],cwd=folder,check=True)
        folder.rename(dest)
    print(f"Verified {len(manifest)} files in {dest}")


if __name__ == "__main__":
    assemble()
