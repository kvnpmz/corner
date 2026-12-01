import ast
from pathlib import Path

p = Path("/workspace/shorts/scripts/frames.py")
s = p.read_text()

# 1. add the raea renderer: a project may ship a raea composition instead of a three.js look
helper = '''

RAA_ENV = "VK_ICD_FILENAMES"
RAA_ICD = "/usr/share/vulkan/icd.d/intel_icd.x86_64.json"
RAA_BIN = os.environ.get("RAEA_BIN", "/workspace/tools/raea-dist/raea/bin/raea")


def render_raea(proj: Path, look: dict, comp: Path) -> int:
    """scene/EDIT.tsx -> frames/f_%05d.png through the raea engine."""
    fmt = look.get("format") or {}
    w, h, fps = int(fmt.get("width", 1080)), int(fmt.get("height", 1920)), int(fmt.get("fps", 30))
    dur = float(fmt.get("dur") or look.get("dur") or 0)
    total = int(round(dur * fps))
    if not (Path(RAA_BIN).exists()):
        die("raea binary not found at " + RAA_BIN)
    out = proj / "frames"
    raw = proj / "frames_raea"
    for d in (out, raw):
        d.mkdir(parents=True, exist_ok=True)
    for f in raw.glob("*.png"):
        f.unlink()
    env = dict(os.environ)
    # the virtio vulkan driver rejects raea's textures; the Intel one works
    if not env.get(RAA_ENV) and Path(RAA_ICD).exists():
        env[RAA_ENV] = RAA_ICD
    cmd = [RAA_BIN, "render", str(comp), "-o", str(raw),
           "--w", str(w), "--h", str(h), "--fps", str(fps)]
    r = subprocess.run(cmd, cwd=str(proj), capture_output=True, text=True, env=env)
    text = (r.stdout + r.stderr).strip()
    pngs = sorted(raw.glob("frame-*.png"))
    if not pngs:
        tail = [l for l in text.splitlines() if l.strip()][-3:]
        die("raea wrote no frames | " + " | ".join(tail))
    for f in out.glob("f_*.png"):
        f.unlink()
    for i, src in enumerate(pngs[:total]):
        src.replace(out / ("f_%05d.png" % i))
    n = len(list(out.glob("f_*.png")))
    (out / "frames.json").write_text(json.dumps(
        {"lookHash": look.get("lookHash", ""), "count": n, "fps": fps, "size": [w, h]}))
    print("STEP ok frames %d png raea %dx%d %dfps" % (n, w, h, fps))
    return 0
'''

anchor = '''def die(r):
    print("STEP fail frames " + r)
    sys.exit(1)
'''
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + helper, 1)

# 2. dispatch before the three.js path
anchor2 = '''def main(proj: Path) -> int:
    look = json.loads((proj / "look.json").read_text())'''
assert s.count(anchor2) == 1
s = s.replace(anchor2, '''def main(proj: Path) -> int:
    look = json.loads((proj / "look.json").read_text())
    comp = proj / "scene" / "EDIT.tsx"
    if comp.exists():
        return render_raea(proj, look, comp)''', 1)

ast.parse(s)
p.write_text(s)
print("frames.py patched")
