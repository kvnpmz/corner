#!/usr/bin/env python3
"""Parallel blender_render: bounded chunks, unique outputs, resume, aggregate exit.

Uses a fake BLENDER_BIN so the pool logic is tested without a GPU/render: the
fake records every frame it is asked to write and can fail on one named frame.
Exits non-zero on failure.

  python3 shorts/scripts/test_blender_parallel.py
"""
import contextlib
import io
import json
import os
import stat
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_render as br  # noqa: E402

FAKE = r'''#!/usr/bin/env python3
import json, os, sys
job = json.load(open(sys.argv[-1]))
fail = os.environ.get("FAKE_FAIL_NAME", "")
log = os.environ.get("FAKE_LOG", "")
for shot in job["shots"]:
    name = os.path.basename(shot["out"])
    if log:
        fd = os.open(log, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
        os.write(fd, (name + "\n").encode())
        os.close(fd)
    if name == fail:
        sys.stderr.write("fake blender failed on " + name + "\n")
        sys.exit(3)
    os.makedirs(os.path.dirname(shot["out"]) or ".", exist_ok=True)
    with open(shot["out"], "wb") as f:
        f.write(b"PNG")
print("BLENDER_DONE")
'''


def shots_for(proj, n):
    out = proj / "frames"
    out.mkdir(parents=True, exist_ok=True)
    return [{"out": str(out / ("f_%05d.png" % i)), "time": round(i / 30.0, 3),
             "scene": {"t0": 0, "t1": 1}, "w": 8, "h": 8} for i in range(n)]


def job_for(n):
    return {"format": {"width": 8, "height": 8, "fps": 30,
                       "dur": round(n / 30.0, 3)},
            "actors": [], "scenes": [{"t0": 0, "t1": 1}]}


def log_lines(path):
    return path.read_text().split() if path.exists() else []


def run(proj, job, shots, workers, look="h1"):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = br.render(proj, job, shots, look, workers=workers)
    return rc, buf.getvalue()


def main():
    # Deterministic, contiguous, disjoint, covers every item exactly once.
    items = list(range(13))
    chunks = br.plan_chunks(items, 4)
    assert [len(c) for c in chunks] == [4, 3, 3, 3], chunks
    assert [x for c in chunks for x in c] == items
    assert sum(len(c) for c in chunks) == len(items)
    assert br.plan_chunks([], 4) == []
    assert br.plan_chunks([7], 6) == [[7]]
    assert br.plan_chunks(items, 99) and len(br.plan_chunks(items, 99)) == 13

    # BLENDER_WORKERS bounded to 1..6, default 4.
    old = os.environ.get("BLENDER_WORKERS")
    try:
        for raw, want in (("", 4), ("x", 4), ("0", 1), ("4", 4), ("12", 6),
                          ("-3", 1)):
            if raw:
                os.environ["BLENDER_WORKERS"] = raw
            else:
                os.environ.pop("BLENDER_WORKERS", None)
            assert br.worker_count() == want, (raw, br.worker_count())
    finally:
        if old is None:
            os.environ.pop("BLENDER_WORKERS", None)
        else:
            os.environ["BLENDER_WORKERS"] = old

    tmp = Path(tempfile.mkdtemp(prefix="t61_par_"))
    fake = tmp / "fake_blender.py"
    fake.write_text(FAKE)
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    log = tmp / "renders.log"
    os.environ["FAKE_LOG"] = str(log)
    os.environ.pop("FAKE_FAIL_NAME", None)
    real_bin, br.BLENDER_BIN = br.BLENDER_BIN, str(fake)
    try:
        proj = tmp / "proj"
        (proj / "frames").mkdir(parents=True)
        job, shots = job_for(8), shots_for(proj, 8)

        # Parallel run: one write per frame, both workers used.
        rc, out = run(proj, job, shots, 2)
        assert rc == 0, out
        assert all(Path(s["out"]).is_file() for s in shots)
        names = log_lines(log)
        assert sorted(names) == sorted(Path(s["out"]).name for s in shots), names
        assert len(names) == len(set(names)) == 8, "a frame was written twice"
        cp = json.loads((proj / "frames" / "render.json").read_text())
        assert cp["lookHash"] == "h1" and cp["doneCount"] == 8, cp
        assert "worker 2/2" in out, out

        # Resume: same look -> nothing re-rendered, files untouched.
        before = {s["out"]: Path(s["out"]).stat().st_mtime_ns for s in shots}
        rc, out2 = run(proj, job, shots, 2)
        assert rc == 0 and "resume 8 done, 0 to render" in out2, out2
        assert len(log_lines(log)) == 8, "resume re-rendered finished frames"
        assert all(Path(o).stat().st_mtime_ns == t for o, t in before.items())

        # A changed look re-renders everything but never deletes a frame.
        extra = proj / "frames" / "f_09999.png"
        extra.write_bytes(b"KEEP")
        rc, out3 = run(proj, job, shots, 3, look="h2")
        assert rc == 0 and "worker 3/3" in out3, out3
        assert len(log_lines(log)) == 16, log_lines(log)
        assert extra.read_bytes() == b"KEEP", "a completed frame was deleted"
        assert json.loads((proj / "frames" / "render.json").read_text())[
            "lookHash"] == "h2"

        # One failing chunk fails the run and names that chunk; the healthy
        # chunk is still checkpointed so the next run resumes from it.
        proj2 = tmp / "proj2"
        (proj2 / "frames").mkdir(parents=True)
        shots2 = shots_for(proj2, 8)
        log.write_text("")
        os.environ["FAKE_FAIL_NAME"] = "f_00006.png"
        rc, out4 = run(proj2, job, shots2, 2)
        assert rc == 1, (rc, out4)
        assert "chunk 2/2" in out4 and "chunks failed: 2/2" in out4, out4
        assert not Path(shots2[6]["out"]).exists()
        cp2 = json.loads((proj2 / "frames" / "render.json").read_text())
        assert cp2["doneCount"] == 4, cp2
        os.environ.pop("FAKE_FAIL_NAME", None)

        # Resume after the failure renders only the two missing frames: the
        # failed chunk's already-written frames survive and are trusted.
        log.write_text("")
        rc, out5 = run(proj2, job, shots2, 2)
        assert rc == 0, out5
        assert sorted(log_lines(log)) == ["f_00006.png", "f_00007.png"], \
            log_lines(log)
        assert json.loads((proj2 / "frames" / "render.json").read_text())[
            "doneCount"] == 8
    finally:
        br.BLENDER_BIN = real_bin
        os.environ.pop("FAKE_LOG", None)
        os.environ.pop("FAKE_FAIL_NAME", None)

    print("STEP ok blender parallel")
    return 0


if __name__ == "__main__":
    sys.exit(main())
