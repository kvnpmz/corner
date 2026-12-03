#!/usr/bin/env python3
"""Bounded, resumable chunk renderer for the rebuild film.

Renders f_%05d.png into a target dir through a .part.png + atomic rename,
checkpoints lookHash/engine settings hash/scene module sha/done list in
frames.json, skips complete frames, refuses a changed look hash, uses a
4-6 worker pool on a 12-core host, and honours --max-seconds (default 300).

No reference-image reads; no gate module imports.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[6]
PROJ = REPO / "shorts/projects/2026-12-01/008-blue-soldier-hunts"
BLENDER = Path("/usr/sbin/blender")
DEFAULT_LAYOUT = PROJ / "rebuild/scene/layout.json"
WORKERS = max(4, min(6, (os.cpu_count() or 12) // 2))


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def parse_frames(spec: str) -> list[int]:
    out = []
    for chunk in spec.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if "-" in chunk:
            a, b = (int(x) for x in chunk.split("-", 1))
            out.extend(range(a, b + 1))
        else:
            out.append(int(chunk))
    if len(set(out)) != len(out):
        raise ValueError("duplicate frame numbers")
    return out


def load_checkpoint(path: Path) -> dict:
    if path.exists():
        return json.loads(path.read_text())
    return {}


def save(path: Path, doc: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.part")
    tmp.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n")
    os.replace(tmp, path)


class Driver:
    def __init__(self, args):
        self.args = args
        self.target = Path(args.target_dir)
        self.target.mkdir(parents=True, exist_ok=True)
        self.checkpoint = Path(args.checkpoint) if args.checkpoint else self.target / "frames.json"
        self.frames = parse_frames(args.frames)
        self.engine_hash = hashlib.sha256(json.dumps(
            {"engine": args.engine, "settings": json.loads(args.engine_settings)}, sort_keys=True).encode()).hexdigest()
        self.doc = load_checkpoint(self.checkpoint)
        self._guard()
        self.doc.setdefault("lookHash", args.look_hash)
        self.doc.setdefault("engineHash", self.engine_hash)
        self.doc.setdefault("sceneModuleSha", sha(Path(args.scene_module)) if not args.fake else "fake-scene")
        self.doc.setdefault("done", [])
        self.doc.setdefault("frames", {})
        self.deadline = time.monotonic() + args.max_seconds
        self.stop = False

    def _guard(self):
        if not self.doc:
            return
        checks = [("lookHash", self.args.look_hash, "look hash changed; refusing to repaint frames"),
                  ("engineHash", self.engine_hash, "engine settings changed; refusing to repaint frames"),
                  ("sceneModuleSha", "fake-scene" if self.args.fake else sha(Path(self.args.scene_module)),
                   "scene module changed; refusing to repaint frames")]
        for key, expected, msg in checks:
            current = self.doc.get(key)
            if current and current != expected:
                print(f"CHECKPOINT GUARD: {msg} ({key}: {current} != {expected})", file=sys.stderr)
                raise SystemExit(2)

    def complete(self, frame: int) -> bool:
        rec = self.doc["frames"].get(str(frame))
        png = self.target / f"f_{frame:05d}.png"
        if not rec or not png.exists():
            return False
        return rec.get("pngSha256") == sha(png) and rec.get("exit_code") == 0

    def render_one(self, frame: int) -> dict:
        part = self.target / f"f_{frame:05d}.png.part.png"
        final = self.target / f"f_{frame:05d}.png"
        t0 = time.perf_counter()
        if self.args.fake:
            # Self-test renderer: deterministic tiny PNG, no Blender, no images read.
            time.sleep(0.8)
            w, h = 8, 8
            row = bytes([0, (frame * 17) % 256, (frame * 31) % 256]) * w
            data = (b"\x00" + row) * h
            part.write_bytes(_png(w, h, data))
            code = 0
        else:
            bootstrap = self.target / ".chunk_bootstrap.py"
            if not bootstrap.exists():
                bootstrap.write_text(BOOTSTRAP)
            settings = json.loads(self.args.engine_settings)
            cmd = [str(BLENDER), "-b", "--factory-startup", "-t", "2", "--python", str(bootstrap), "--",
                   str(Path(self.args.scene_module).resolve()), str(Path(self.args.layout).resolve()),
                   str(frame), str(part), self.args.engine, json.dumps(settings)]
            proc = subprocess.run(cmd, capture_output=True, text=True,
                                  timeout=max(30, min(300, self.args.max_seconds)))
            code = proc.returncode
        if code == 0 and part.exists():
            os.replace(part, final)
        elif part.exists():
            part.unlink()
        return {"exit_code": code, "seconds": round(time.perf_counter() - t0, 3),
                "pngSha256": sha(final) if code == 0 and final.exists() else None}

    def run(self) -> int:
        pending = [f for f in self.frames if not self.complete(f)]
        print(f"frames requested={len(self.frames)} pending={len(pending)} workers={max(4, min(6, self.args.workers))}", flush=True)
        if not pending:
            save(self.checkpoint, self.doc)
            return 0
        workers = max(4, min(6, self.args.workers))
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            future_map = {}
            for frame in pending:
                if self.stop or time.monotonic() >= self.deadline:
                    break
                future_map[pool.submit(self.render_one, frame)] = frame
            for fut in concurrent.futures.as_completed(future_map):
                frame = future_map[fut]
                try:
                    rec = fut.result()
                except Exception as exc:  # bounded: record, never crash the whole chunk
                    import traceback
                    print(f"frame {frame} worker error: {exc}\n{traceback.format_exc()}", file=sys.stderr, flush=True)
                    rec = {"exit_code": 124, "seconds": 0, "error": str(exc)[:200], "pngSha256": None}
                rec["frame"] = frame
                self.doc["frames"][str(frame)] = rec
                if rec["exit_code"] == 0 and self.complete(frame):
                    if frame not in self.doc["done"]:
                        self.doc["done"].append(frame)
                else:
                    self.doc["frames"][str(frame)] = rec
                self.doc["done"] = sorted(set(self.doc["done"]))
                save(self.checkpoint, self.doc)
                print(f"frame {frame}: exit={rec['exit_code']} {rec['seconds']}s done={len(self.doc['done'])}", flush=True)
        full = all(self.complete(f) for f in self.frames)
        if self.stop or time.monotonic() >= self.deadline:
            print(f"bounded stop after {self.args.max_seconds}s; checkpoint has {len(self.doc['done'])}/{len(self.frames)}")
            return 3
        return 0 if full else 1


BOOTSTRAP = '''\
import importlib.util, json, sys
from pathlib import Path
module_path, layout_path, frame, part, engine, settings = sys.argv[-6:]
frame, part, engine, settings = int(frame), Path(part), engine, json.loads(settings)
spec = importlib.util.spec_from_file_location("chunk_scene_module", module_path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
import bpy
scene = bpy.context.scene
scene.render.engine = engine
scene.render.resolution_x, scene.render.resolution_y = 720, 1280
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(part)
if engine == "CYCLES":
    scene.cycles.device = "CPU"
    scene.cycles.samples = settings.get("samples", 16)
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
else:
    scene.eevee.taa_render_samples = settings.get("samples", 16)
mod.build_scene(json.loads(Path(layout_path).read_text()), frame, settings)
bpy.ops.render.render(write_still=True)
'''


def _png(w: int, h: int, raw: bytes) -> bytes:
    import struct
    import zlib
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) +
            chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def self_test() -> int:
    """Kill a 10-frame run mid-chunk, resume, prove 10/10 and no repaint."""
    base = PROJ / "rebuild/render/self_test"
    if base.exists():
        shutil.rmtree(base)
    base.mkdir(parents=True)
    fake = base / "fake_scene.py"
    fake.write_text("def build_scene(layout, frame, settings):\n    return frame\n")
    target = base / "frames"
    log = base / "resume_evidence.json"
    common = [sys.executable, str(Path(__file__).resolve()),
              "--scene-module", str(fake), "--frames", "1-10", "--target-dir", str(target),
              "--look-hash", "selftest-look", "--engine", "FAKE", "--engine-settings", '{"samples":1}',
              "--fake", "--max-seconds", "20"]
    killed = subprocess.Popen(common, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    cp = target / "frames.json"
    deadline = time.monotonic() + 8
    while time.monotonic() < deadline:
        if cp.exists() and len(json.loads(cp.read_text()).get("done", [])) >= 3:
            break
        time.sleep(0.05)
    partial_ids = sorted(json.loads(cp.read_text())["done"]) if cp.exists() else []
    killed.terminate()
    try:
        out1, _ = killed.communicate(timeout=10)
    except subprocess.TimeoutExpired:
        killed.kill()
        out1, _ = killed.communicate()
    mtimes_before = {str(f): (target / f"f_{f:05d}.png").stat().st_mtime_ns
                     for f in partial_ids if (target / f"f_{f:05d}.png").exists()}
    resumed = subprocess.run(common, capture_output=True, text=True, timeout=60)
    final_doc = json.loads(cp.read_text())
    done = sorted(final_doc["done"])
    mtimes_after = {k: (target / f"f_{int(k):05d}.png").stat().st_mtime_ns
                    for k in mtimes_before if (target / f"f_{int(k):05d}.png").exists()}
    gaps = [f for f in range(1, 11) if f not in done or not (target / f"f_{f:05d}.png").exists()]
    repainted = [k for k in mtimes_before if mtimes_after.get(k) != mtimes_before[k]]
    evidence = {"killed_exit_code": killed.returncode, "resume_exit_code": resumed.returncode,
                "frames_done_at_kill": partial_ids, "frames_done_after_resume": done,
                "gaps": gaps, "repainted_frames": repainted,
                "killed_stdout_tail": out1[-1200:], "resume_stdout_tail": resumed.stdout[-1200:]}
    log.write_text(json.dumps(evidence, indent=2) + "\n")
    print(json.dumps(evidence, indent=2))
    return 0 if evidence["killed_exit_code"] != 0 and resumed.returncode == 0 and done == list(range(1, 11)) and not gaps and not repainted else 1


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--scene-module", default=str(PROJ / "rebuild/render/frame_scene.py"))
    p.add_argument("--layout", default=str(DEFAULT_LAYOUT))
    p.add_argument("--frames", default="1-1212")
    p.add_argument("--target-dir", required=False)
    p.add_argument("--checkpoint", default=None)
    p.add_argument("--look-hash", required=False)
    p.add_argument("--engine", default="CYCLES")
    p.add_argument("--engine-settings", default='{"samples":16}')
    p.add_argument("--workers", type=int, default=WORKERS, choices=range(4, 7))
    p.add_argument("--max-seconds", type=float, default=300)
    p.add_argument("--fake", action="store_true", help="self-test only")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args()
    if args.self_test:
        return self_test()
    if not args.target_dir or not args.look_hash:
        p.error("--target-dir and --look-hash are required unless --self-test")
    if args.look_hash.startswith("selftest") is False and len(args.look_hash) != 64:
        p.error("--look-hash must be a 64-char SHA-256 of the frozen look/visual contract")
    return Driver(args).run()


if __name__ == "__main__":
    sys.exit(main())
