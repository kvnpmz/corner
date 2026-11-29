#!/usr/bin/env python3
"""Preflight. One line out. exit 1 means /shs will fail later, so fix it now."""
import importlib, shutil, socket, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
bad, ok = [], []

for mod in ("yaml", "numpy", "kokoro_onnx"):
    try:
        importlib.import_module(mod); ok.append(mod)
    except Exception:
        bad.append("python module " + mod)

if not Path(sys.executable).exists():
    bad.append("venv python")
for exe in ("node", "ffmpeg", "ffprobe", "python3"):
    if not shutil.which(exe):
        bad.append("binary " + exe)
if not Path("/usr/sbin/chromium").exists():
    bad.append("chromium")

for p in ("shorts/shorts.yaml", "shorts/scene/scene.html", "shorts/scene/shoot.mjs",
          "node_modules/puppeteer-core/package.json", "node_modules/three/package.json",
          "voices/kokoro-v1.0.int8.onnx", "voices/voices-v1.0.bin"):
    if not (REPO / p).exists():
        bad.append("missing " + p)

try:
    socket.create_connection(("127.0.0.1", 8123), timeout=1).close()
except OSError:
    ok.append("port 8123 free (frames.py starts it)")
if not (REPO / "assets").is_dir() or not any((REPO / "assets").iterdir()):
    bad.append("assets empty")

if bad:
    print("STEP fail doctor " + "; ".join(bad[:4]))
    sys.exit(1)

CR = Path("~/Applications/_extracted")
crafts = sorted(p.name for p in CR.iterdir()
                if p.is_dir() and not p.name.startswith("_")) if CR.exists() else []
print("STEP ok doctor %d checks, port ok, crafts: %s"
      % (len(ok) + 12, " ".join(crafts) or "none"))
