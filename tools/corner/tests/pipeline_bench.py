"""Opt-in paired serial and concurrent Four Stars renders. Run from the full rehearsal via next/run."""
from contextlib import ExitStack
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time
import tomllib

import numpy as np
import castmaps
import directed
from model import Mesh
import movie
import packed
import play
import presets

FULL = "--full" in sys.argv[1:]
FIRST, END = (0 if FULL else 1457), 1577
COUNT = END - FIRST
WORK = Path("next/work")


def check():
    root = Path.cwd()
    cfg = tomllib.loads(Path(os.environ["CORNER_CONFIG"]).read_text())
    if (not __debug__ or root.name != "full" or root.parent.parent != Path("/tmp")
            or not root.parent.name.startswith("corner-") or root.parent.stat().st_mode & 0o077
            or Path(cfg["project"]["root"]).resolve() != root
            or WORK.resolve() != root / WORK or any(p.is_symlink() for p in WORK.rglob("*"))):
        raise ValueError("use a private full rehearsal with its matching config")
    directed.prepared()
    play.data()
    assert play.N == END and play.cut[1530]["id"] == "peace"


def compare_inputs():
    """Compare fresh paint and serial geometry with real movie inputs before invoking GL."""
    assert packed.mesh_type() is packed.StreamMesh
    play.make_cast()
    palette = play.palette
    maps = {"map_" + k: v for k, v in palette.LIBRARY.items()}
    maps.update({"plain_" + k: v for k, v in palette.PLAIN.items()})
    with np.load(castmaps.CACHE, allow_pickle=False) as archive:
        assert archive["signature"].item() == castmaps.signature(list(play.cast), palette)
        assert json.loads(archive["materials"].item()) == {k: m.materials for k, m in play.cast.items()}
        assert set(archive.files) == set(maps) | {"signature", "materials", "checksum"}
        for key, array in maps.items():
            np.testing.assert_array_equal(array, archive[key], strict=True)
    stats = dict(peakVertices=0, sharedFrames=0, nativeBatches=0)
    assert movie._fallback() is None
    with ExitStack() as stack:
        layers = movie._scenes(stack, play.prepare, movie.NativeMesh, 0, END, 3, stats)
        for f, incoming in layers:
            for a, b in zip(play.prepare(f, Mesh), incoming, strict=True):
                assert a.keys() == b.keys() and a["bind"] == b["bind"], f
                for group in ("uniforms", "mesh"):
                    assert list(a[group]) == list(b[group]), f
                    for name, value in a[group].items():
                        other = b[group][name]
                        assert np.array_equal(value, other), (f, group, name)
    assert stats["sharedFrames"] == END and stats["nativeBatches"] > 0
    print("PASS identical serial and accelerated input arrays", len(maps), "maps", stats)


def trial(kind, folder):
    assert folder.parent.parent == WORK and folder.parent.name.startswith("benchmark-")
    folder.mkdir()
    path = folder / "test.mp4"
    mix = Path("next/audio/mix.wav")
    images = []

    def collect(f, frame):
        assert f == FIRST + len(images)
        images.append(frame)

    def single(f):
        frame = play.render(f)
        collect(f, frame)
        return frame

    start = time.monotonic()
    if kind == "serial":
        scope = play.setup(720, 4)
        setup = time.monotonic() - start
        presets.encode(single, path, 720, FIRST, END, mix, mode="benchmark")
        stats = dict(movieSeconds=time.monotonic()-start, setupSeconds=setup)
    else:
        assert kind == "pipeline"
        scope, stats = movie.encode(play, path, 720, 4, FIRST, END, mix, mode="benchmark", observe=collect)
        assert stats["meshWorkers"] == stats["readbacks"] == 3 and stats["encoderThread"], stats
        assert stats["nativeRGB"] and stats["nativeMesh"] and stats["nativeBatches"] > 0, stats
        assert stats["sharedFrames"] == COUNT, stats
    stats["gpu"] = scope.ctx.info["GL_RENDERER"]
    stats["frameMs"] = (stats["movieSeconds"] - stats["setupSeconds"]) * 1000 / COUNT
    assert len(images) == COUNT and scope.samples == 4 and scope.w == 720
    presets.delivery(path)
    stats["audio"] = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", path, "-map", "0:a", "-c", "copy", "-f", "hash", "-"], text=True).strip()
    # Keep disk I/O and pixel comparisons outside the timed interval.
    with (folder / "frames.rgb").open("xb") as stream:
        for image in images:
            stream.write(image.tobytes())
    (folder / "metrics.json").write_text(json.dumps(stats))
    print(kind, stats, flush=True)


def compare(a, b):
    assert a["gpu"] == b["gpu"] and a["audio"] == b["audio"]
    def pixels(row):
        return np.memmap(row["folder"] / "frames.rgb", mode="r", dtype="uint8",
                         shape=(COUNT, 1280, 720, 3))
    changed = []
    for f, (x, y) in enumerate(zip(pixels(a), pixels(b), strict=True), FIRST):
        if not np.array_equal(x, y):
            mask = np.any(x != y, axis=2)
            delta = np.abs(x[mask].astype(int) - y[mask])
            changed.append((f, int(mask.sum()), int(delta.max())))
    print(a["folder"].name, "vs", b["folder"].name, COUNT, "frames,", len(changed), "changed,",
          sum(n for f, n, level in changed), "pixels, max level",
          max((v for f, n, v in changed), default=0), "worst frames",
          sorted(changed, key=lambda x: -x[1])[:5], flush=True)
    return changed


def pairs(folder):
    print(folder, flush=True)
    groups = {"serial": [], "pipeline": []}
    orders = [("serial", "pipeline")]
    if not FULL:
        orders.append(("pipeline", "serial"))
    for i, order in enumerate(orders):
        for kind in order:
            dest = folder / f"{kind}-{i}"
            subprocess.run(["sh", "next/run", __file__, kind, dest, *sys.argv[1:]], check=True)
            stats = json.loads((dest / "metrics.json").read_text())
            groups[kind].append(dict(stats, folder=dest))
    if not FULL:
        for runs in groups.values():
            compare(*runs)
    diffs = [compare(a, b) for a, b in zip(groups["serial"], groups["pipeline"], strict=True)]
    for changed in diffs:
        # Keep match.py's per-picture limits on its reference set. The longer
        # run includes moving foliage where repeat serial passes also vary.
        assert all(level <= 1 for _, _, level in changed)
        assert all(n <= 10 for f, n, _ in changed if f == 801 or f >= 1528)
        assert sum(n for _, n, _ in changed) <= 10 * COUNT
    for field in ("frameMs", "movieSeconds"):
        a, b = [statistics.mean(r[field] for r in runs) for runs in groups.values()]
        print(f"PASS {field} serial={a:.3f} pipeline={b:.3f} saving={1-b/a:.1%}")


if __name__ == "__main__":
    check()
    if sys.argv[1:] == ["--inputs"]:
        compare_inputs()
    elif sys.argv[1:] in ([], ["--full"]):
        with tempfile.TemporaryDirectory(dir=WORK, prefix="benchmark-") as tmp:
            pairs(Path(tmp).relative_to(Path.cwd()))
    else:
        assert sys.argv[1] in ("serial", "pipeline") and len(sys.argv) == 3 + int(FULL)
        trial(sys.argv[1], directed.local(sys.argv[2]))
