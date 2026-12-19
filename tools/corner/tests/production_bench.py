"""Offline Four Stars production rehearsal. Never invokes approval or shipping."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import numpy as np
from rehearsal import WORKSPACE, TOOLS, cli, configure, fresh, safe

SOURCE = WORKSPACE / "archive/corner/part17"
RELEASE = WORKSPACE / "corner/films/part17.mp4"
SHA = "269195cabdd03ee5f142dbde0fbca6a372daab1c1dff68b73d70ca1e379abfcf"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def compare(root):
    assert __debug__ and digest(RELEASE) == SHA
    ep = root/"next"
    dest = ep/"checks"
    movie = ep/"candidate.mp4"
    assert (ep/"EPISODE.md").read_text().startswith("# Part 917\n")
    assert not (dest/"release").exists() and not list((root/"films").iterdir())
    index = read(dest/"evidence-index.json")
    assert digest(movie) == index["sha256"]
    for key in ("approved", "performance", "cameras", "articulation"):
        assert read(SOURCE/(key+".json")) == read(ep/(key+".json")), key
    for name in ("dialogue","atmosphere","foley","music","premix","mix"):
        assert digest(ep/f"audio/{name}.wav") == digest(SOURCE/f"audio/{name}.wav"), name
    assert digest(ep/"candidate.srt") == digest(SOURCE/"candidate.srt")
    old, new = (read(d/"animation.json") for d in (SOURCE,ep))
    maximum = 0.
    for key in "MG":
        actual = np.array(new["actors"][key])
        j = new["columns"].index("step")
        assert not actual[:,j].any()
        actual[:,j] = new["silent"][key]
        maximum = max(maximum, float(abs(actual-np.array(old["actors"][key])).max()))
    assert maximum < 1e-12
    print("PASS locks, events, cameras, speech, captions, four stems, premix, master, max rig delta", maximum)
    assert read(dest/"captions.json")["maxErrorSamples"] <= 24
    assert len(read(dest/"performance.json")["lines"]) == 19
    for name in ("eyes","performance","sightlines","matched","audio-review"):
        assert read(dest/(name+".json"))["sha256"] == index["sha256"]
    assert set(read(SOURCE/"checks/matched.json")["frames"]) <= read(dest/"matched.json")["frames"].keys()
    assert read(SOURCE/"checks/eyes.json")["shots"].keys() == read(dest/"eyes.json")["shots"].keys()
    expected = {r["name"]: r for r in read(SOURCE/"checks/night/poses/source.json")}
    current = {r["name"]: r for r in read(dest/"poses/source.json")}
    for name, row in expected.items():
        assert row["triangles"] == current[name]["triangles"]
        np.testing.assert_allclose(row["bounds"], current[name]["bounds"], atol=1e-6)
    print("PASS all historical GLB counts and bounds", len(expected), "of", len(current))
    for directory in (dest, ep/"work/early/night"):
        pipe = read(directory/"render.json")["pipeline"]
        assert pipe["encodedFrames"] == 1577 and pipe["meshWorkers"] == pipe["readbacks"] == 3
        assert pipe["nativeBatches"] > 0 and not pipe["workerFallback"]
    ff = ["ffmpeg","-threads","2","-filter_threads","1","-nostdin","-v","error","-xerror"]
    def packets(path):
        return subprocess.check_output([*ff,"-i",path,"-map","0:a:0","-c","copy","-f","adts","-"])
    assert packets(movie) == packets(RELEASE)
    with tempfile.TemporaryDirectory(dir="/tmp") as tmp:
        stats = Path(tmp)/"comparison.txt"
        result = subprocess.run([*ff,"-v","info","-i",RELEASE,"-threads","2","-i",movie,
                                 "-filter_complex_threads","1","-filter_complex",f"psnr=stats_file={stats}",
                                 "-an","-f","null","-"], check=True, capture_output=True, text=True)
        rows = stats.read_text().splitlines()
        changes = [i for i,r in enumerate(rows) if "psnr_avg:inf" not in r]
        psnr = float(re.search(r"average:([0-9.]+|inf)", result.stderr)[1])
        assert len(rows) == 1577 and psnr > 50
        print("PASS AAC exact. Decoded frames", len(rows), "changed", len(changes),
              "ending changes",sum(i>=1530 for i in changes),"PSNR", psnr)
    print("PASS", len(index["passed"]), "steps, no approval", index["sha256"])


def faults(source):
    """Only change a disposable, unlinked copy. Never invoke the release driver."""
    with tempfile.TemporaryDirectory(dir="/tmp", prefix="corner-faults-") as folder:
        original = os.environ.copy()
        try:
            root = configure(Path(folder), "faults")
            shutil.copytree(safe(source), root, ignore=shutil.ignore_patterns(".git"))
            safe(root)
            ep = root / "next"
            sha = digest(ep / "candidate.mp4")
            def gate(expect, named=sha):
                p = subprocess.run([TOOLS/"corner","gate","917","--sha",named,"--json"],
                                   cwd=root, capture_output=True, text=True)
                assert p.returncode == expect, (p.stdout, p.stderr)
                return json.loads(p.stdout)
            gate(0)
            gate(3, "0"*64)
            e = read(ep/"performance.json")[0]
            model = read(ep/"checks/poses/source.json")[0]["name"]
            paths = [root/e["path"], ep/"audio/music.wav", ep/"media/coupe.py", ep/"voices.json",
                     ep/"checks/evidence-index.json", ep/"checks/poses"/model, ep/"checks/mouths.jpg",
                     ep/"checks/eyes.json", ep/"work/detail/full_0000.png", ep/"candidate.srt",
                     ep/"release.toml", ep/"candidate.mp4", ep/"candidate.sha256"]
            for path in paths:
                assert path.is_relative_to(root) and path.resolve() == path and ".." not in path.parts
                # A single corrupted byte must invalidate the full proof.
                data = path.read_bytes()
                path.write_bytes(bytes([data[0]^1])+data[1:])
                gate(3)
                path.write_bytes(data)
            extra = ep/"media/new.png"
            extra.touch(exist_ok=False)
            gate(3)
            extra.unlink()
            link = ep/"audio/foley.wav"
            link.rename(root/"copied.wav")
            link.symlink_to(root/"copied.wav")
            gate(3)
            link.unlink()
            (root/"copied.wav").rename(link)
            gate(0)
            assert not (ep/"checks/release").exists()
            print("PASS",len(paths)+3,"gate refusals and clean recovery")
        finally:
            os.environ.clear()
            os.environ.update(original)


def run():
    folder = Path(tempfile.mkdtemp(dir="/tmp", prefix="corner-production-"))
    print("Private project", folder, flush=True)
    fresh(folder, "full")
    cli("build", "917", "voices")
    cli("build", "917", "workprint")
    cli("build", "917", "candidate")
    cli("evidence", "917", "--check-audio")
    cli("release", "917", "--preflight")
    cli("gate", "917", "--sha", digest(Path("next/candidate.mp4")))
    return folder/"full"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", type=Path, help="check an existing private rehearsal instead")
    opts = parser.parse_args()
    if not __debug__:
        raise ValueError("enable Python assertions")
    root = opts.check or run()
    assert root.parent.parent == Path("/tmp") and root.parent.name.startswith("corner-")
    assert root.parent.stat().st_uid == os.getuid() and not root.parent.stat().st_mode & 0o077
    compare(safe(root))
    faults(root)
