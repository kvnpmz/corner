#!/usr/bin/env python3
"""Measure blender_render's worker pool on a small frame subset.

Runs the same first N frames of a project's scene/blender.json with one worker
(serial baseline) and with N workers, interleaved and repeated, then re-runs the
parallel output with three frames deleted to time the checkpoint/resume path.
Prints wall time, speedup, worker peak RSS, CPU cores used, GPU clock and
whether serial/parallel frames are pixel-identical.  It never touches the
project itself: each run gets its own copy of the job in --out.

  /workspace/venv/bin/python shorts/scripts/bench_blender_parallel.py \
      --project tmp/t61/src --frames 12 --workers 4 --repeats 3
"""
import hashlib
import json
import os
import resource
import shutil
import statistics
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_render as br  # noqa: E402

SRC = Path(".")
GPU_CLOCK = Path("/sys/class/drm/card0/gt_cur_freq_mhz")


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def pixels_differ(a: Path, b: Path):
    """(differing pixels, max channel delta) or None when Pillow is absent."""
    try:
        from PIL import Image, ImageChops
    except ImportError:
        return None
    ia, ib = Image.open(a).convert("RGB"), Image.open(b).convert("RGB")
    if ia.size != ib.size:
        return (-1, 255)
    diff = ImageChops.difference(ia, ib)
    n = sum(1 for p in diff.get_flattened_data()
            if p != (0, 0, 0)) if hasattr(diff, "get_flattened_data") else \
        sum(1 for p in diff.getdata() if p != (0, 0, 0))
    return (n, max(c[1] for c in diff.getextrema()))


def ours() -> dict:
    """pid -> RSS kB for Blender processes started by this bench."""
    out = {}
    for d in os.listdir("/proc"):
        if not d.isdigit():
            continue
        try:
            cmd = Path("/proc/%s/cmdline" % d).read_bytes().replace(b"\0", b" ")
            if b"bunker_render_" not in cmd:
                continue
            for line in Path("/proc/%s/status" % d).read_text().splitlines():
                if line.startswith("VmRSS:"):
                    out[int(d)] = int(line.split()[1])
        except (OSError, ValueError):
            continue
    return out


class Sampler(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.stop = threading.Event()
        self.per_proc = {}
        self.peak_sum = 0
        self.gpu_peak = 0

    def run(self):
        while not self.stop.is_set():
            now = ours()
            self.peak_sum = max(self.peak_sum, sum(now.values()))
            for pid, kb in now.items():
                self.per_proc[pid] = max(self.per_proc.get(pid, 0), kb)
            try:
                self.gpu_peak = max(self.gpu_peak,
                                    int(GPU_CLOCK.read_text().strip()))
            except (OSError, ValueError):
                pass
            time.sleep(0.05)


def child_cpu() -> float:
    u = resource.getrusage(resource.RUSAGE_CHILDREN)
    return u.ru_utime + u.ru_stime


def run_once(run_dir: Path, frames: int, workers: int, look: str,
             threads: int = 0) -> dict:
    if run_dir.exists():
        shutil.rmtree(run_dir)
    (run_dir / "scene").mkdir(parents=True)
    shutil.copy2(SRC / "scene" / "blender.json",
                 run_dir / "scene" / "blender.json")
    os.environ["BLENDER_WORKERS"] = str(workers)
    sampler = Sampler()
    cpu0 = child_cpu()
    sampler.start()
    t0 = time.monotonic()
    rc = br.main(run_dir, {"lookHash": look}, stills=False, total=frames)
    elapsed = time.monotonic() - t0
    cpu = child_cpu() - cpu0
    sampler.stop.set()
    sampler.join()
    if rc != 0:
        raise SystemExit("render failed rc=%d in %s" % (rc, run_dir))
    pngs = sorted((run_dir / "frames").glob("f_*.png"))
    return {"seconds": elapsed, "workers": workers, "frames": len(pngs),
            "peak_total_mb": sampler.peak_sum / 1024.0,
            "peak_worker_mb": (max(sampler.per_proc.values()) / 1024.0
                               if sampler.per_proc else 0.0),
            "cpu_seconds": round(cpu, 1),
            "cpu_cores_avg": round(cpu / elapsed, 2) if elapsed else 0,
            "gpu_clock_peak_mhz": sampler.gpu_peak,
            "rc": rc, "dir": str(run_dir)}


def summarize(runs: list) -> dict:
    out = {"seconds": round(statistics.median(r["seconds"] for r in runs), 2),
           "seconds_runs": [round(r["seconds"], 2) for r in runs],
           "frames": runs[0]["frames"], "workers": runs[0]["workers"],
           "peak_total_mb": round(max(r["peak_total_mb"] for r in runs)),
           "peak_worker_mb": round(max(r["peak_worker_mb"] for r in runs)),
           "cpu_cores_avg": round(statistics.median(
               r["cpu_cores_avg"] for r in runs), 2),
           "gpu_clock_peak_mhz": max(r["gpu_clock_peak_mhz"] for r in runs)}
    return out


def main(argv):
    project = Path(argv[argv.index("--project") + 1]).resolve()
    frames = int(argv[argv.index("--frames") + 1]) if "--frames" in argv else 12
    workers = int(argv[argv.index("--workers") + 1]) if "--workers" in argv else 4
    repeats = int(argv[argv.index("--repeats") + 1]) if "--repeats" in argv else 3
    out = Path(argv[argv.index("--out") + 1]).resolve() if "--out" in argv else (
        Path(__file__).resolve().parents[2] / "tmp" / "t61" / "bench")
    global SRC
    SRC = project
    job = json.loads((project / "scene" / "blender.json").read_text())
    stamp = "%d" % int(time.time())
    serial_runs, parallel_runs = [], []
    for r in range(repeats):
        serial_runs.append(run_once(out / ("serial%d" % r), frames, 1,
                                    "t61-serial-%s-%d" % (stamp, r)))
        parallel_runs.append(run_once(out / ("parallel%d" % r), frames, workers,
                                      "t61-par-%s-%d" % (stamp, r)))
    serial, parallel = summarize(serial_runs), summarize(parallel_runs)

    a = sorted((out / "serial0" / "frames").glob("f_*.png"))
    b = sorted((out / "parallel0" / "frames").glob("f_*.png"))
    diffs = [pixels_differ(x, y) for x, y in zip(a, b)]
    pixel_same = sum(1 for d in diffs if d == (0, 0))
    byte_same = sum(1 for x, y in zip(a, b) if sha(x) == sha(y))
    digest = sha(a[0]) if a else ""

    # Checkpoint/resume: delete three frames, re-run, time the refill.
    keep = {p.name: p.stat().st_mtime_ns for p in b}
    for p in b[:3]:
        p.unlink()
    sampler = Sampler()
    sampler.start()
    t0 = time.monotonic()
    rc = br.main(out / "parallel0", {"lookHash": "t61-par-%s-0" % stamp},
                 stills=False, total=frames)
    resume_s = time.monotonic() - t0
    sampler.stop.set()
    sampler.join()
    after = {p.name: p.stat().st_mtime_ns for p in
             sorted((out / "parallel0" / "frames").glob("f_*.png"))}
    untouched = sum(1 for n, t in keep.items() if after.get(n) == t)

    report = {
        "project": str(project), "job_scenes": len(job.get("scenes") or []),
        "format": job.get("format"), "frames": frames, "repeats": repeats,
        "serial": serial, "parallel": parallel,
        "speedup": round(serial["seconds"] / parallel["seconds"], 2),
        "pixel_identical_frames": "%d/%d" % (pixel_same, len(a)),
        "byte_identical_frames": "%d/%d" % (byte_same, len(a)),
        "pixel_max_delta": max([d[1] for d in diffs if d]) if diffs else None,
        "first_frame_sha256": digest,
        "resume": {"deleted": 3, "seconds": round(resume_s, 2),
                   "complete": len(after) == frames and rc == 0,
                   "untouched": untouched,
                   "expected_untouched": frames - 3},
    }
    (out / "bench.json").write_text(json.dumps(report, indent=1))
    assert untouched == frames - 3, (untouched, frames - 3)
    print(json.dumps(report, indent=1))
    print("STEP ok bench blender parallel")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
