"""Unaffected performances: render Part 14 frames through the live engine and record raw RGB hashes.

Run as `sh part15/run part15/legacy_frames.py LABEL`.  The tool re-enters itself with the Part 14
episode path so Part 14 modules resolve exactly as they did for its release, but with the live
`engine/` in place of the frozen copy.  It only reads Part 14 and only writes `out/part15`.
"""
import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRAMES = [0, 120, 265, 266, 420, 600, 900, 1150, 1323, 1500, 1698]

if os.environ.get("LEGACY_PART") != "14":
    engine = Path(os.environ["CORNER_ENGINE"]).resolve()
    assert engine == ROOT / "engine", engine
    path = [engine, ROOT / "part14", ROOT / "part5/lib", ROOT / "part14/runtime"]
    env = dict(os.environ, LEGACY_PART="14", PYTHONPATH=":".join(map(str, path)))
    os.execve(sys.executable, [sys.executable, "-B", "-S", "-P", __file__, *sys.argv[1:]], env)

label = sys.argv[1]
engine = Path(os.environ["CORNER_ENGINE"]).resolve()
import play as p  # noqa: E402

assert Path(p.__file__).resolve() == ROOT / "part14/play.py"
modules = {}
for file in sorted(engine.glob("*.py")):
    if file.stem in sys.modules:
        module = sys.modules[file.stem]
        assert Path(module.__file__).resolve() == file, (file.stem, module.__file__)
        modules[file.stem] = hashlib.sha256(file.read_bytes()).hexdigest()
assert not any(name.startswith("engine.") for name in sys.modules)
p.setup(720, 4)
p.data()
frames = {}
for f in FRAMES:
    raw = p.render(f).tobytes()
    assert len(raw) == 720 * 1280 * 3
    frames[str(f)] = hashlib.sha256(raw).hexdigest()
    print(f, frames[str(f)][:16], flush=True)
out = ROOT / "out/part15/verification" / f"legacy-{label}.json"
out.write_text(json.dumps(dict(
    episode="part14", width=720, samples=4, renderer=p.stage.ctx.info["GL_RENDERER"],
    engine=str(engine.relative_to(ROOT)), modules=modules, frames=frames), indent=1) + "\n")
print("RESULT legacy", label, len(frames), "frames", hashlib.sha256(json.dumps(frames, sort_keys=True).encode()).hexdigest()[:16])
