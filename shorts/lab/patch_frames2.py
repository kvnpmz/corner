import ast
from pathlib import Path

p = Path("/workspace/shorts/scripts/frames.py")
s = p.read_text()

# --- the raea branch now also: writes the entry, links media, and can do stills ---
old = '''    kit_src = Path("/workspace/shorts/kit")
    kit_dst = proj / "scene" / "kit"
    if kit_src.exists():
        shutil.rmtree(kit_dst, ignore_errors=True)
        shutil.copytree(kit_src, kit_dst)
'''

new = '''    kit_src = Path("/workspace/shorts/kit")
    kit_dst = proj / "scene" / "kit"
    if kit_src.exists():
        shutil.rmtree(kit_dst, ignore_errors=True)
        shutil.copytree(kit_src, kit_dst)
    # the entry point is generated from the template, never hand-written
    spec_p = proj / "scene" / "spec.json"
    entry_src = kit_src / "entry.tsx"
    if spec_p.exists() and entry_src.exists():
        (proj / "scene" / "EDIT.tsx").write_text(entry_src.read_text())
    link_media(proj, spec_p)
'''
assert s.count(old) == 1
s = s.replace(old, new, 1)

# media linking + stills helpers, placed before render_raea
helper = '''

SHELF = Path("/workspace/assets/shelf")


def link_media(proj: Path, spec_p: Path) -> None:
    """Hard-link every prop the spec asks for into <project>/media/<id>/."""
    if not spec_p.exists():
        return
    try:
        spec = json.loads(spec_p.read_text())
    except Exception:
        return
    media = proj / "media"
    for scene in spec.get("scenes") or []:
        for prop in scene.get("props") or []:
            pid = prop.get("id")
            src = SHELF / str(pid)
            if not pid or not src.is_dir():
                continue
            dst = media / str(pid)
            dst.mkdir(parents=True, exist_ok=True)
            for f in src.glob("*.glb"):
                target = dst / f.name
                if target.exists():
                    continue
                try:
                    target.hardlink_to(f)
                except Exception:
                    shutil.copy2(f, target)


def stills(proj: Path, look: dict, comp: Path) -> int:
    """One frame per beat, for looking at the film before paying for the render."""
    fmt = look.get("format") or {}
    fps = int(fmt.get("fps", 30))
    spec_p = proj / "scene" / "spec.json"
    out = proj / "frames" / "stills"
    out.mkdir(parents=True, exist_ok=True)
    times = []
    if spec_p.exists():
        for sc in json.loads(spec_p.read_text()).get("scenes") or []:
            times.append((float(sc["t0"]) + float(sc["t1"])) / 2)
    else:
        for b in look.get("beats") or []:
            times.append((float(b["t0"]) + float(b["t1"])) / 2)
    if not times:
        die("no beats for stills")
    env = dict(os.environ)
    if not env.get(RAA_ENV) and Path(RAA_ICD).exists():
        env[RAA_ENV] = RAA_ICD
    cmd = [RAA_BIN, "render", str(comp), "-o", str(out),
           "--w", str(fmt.get("width", 720)), "--h", str(fmt.get("height", 1280)),
           "--fps", str(fps), "--at", ",".join("%.2f" % t for t in times)]
    r = subprocess.run(cmd, cwd=str(proj), capture_output=True, text=True, env=env)
    pngs = sorted(out.glob("*.png"))
    print("STEP ok stills %d %s" % (len(pngs), out))
    return 0 if pngs else 1
'''
anchor = "def render_raea(proj: Path, look: dict, comp: Path) -> int:"
assert s.count(anchor) == 1
s = s.replace(anchor, helper.strip("\n") + "\n\n\n" + anchor, 1)

# --- main(): stills flag, and generate the entry when only spec.json exists ---
old2 = '''    comp = proj / "scene" / "EDIT.tsx"
    if comp.exists():
        return render_raea(proj, look, comp)'''
new2 = '''    spec_p = proj / "scene" / "spec.json"
    entry_src = Path("/workspace/shorts/kit/entry.tsx")
    if spec_p.exists() and entry_src.exists():
        (proj / "scene").mkdir(parents=True, exist_ok=True)
        (proj / "scene" / "EDIT.tsx").write_text(entry_src.read_text())
    comp = proj / "scene" / "EDIT.tsx"
    if comp.exists():
        if "--stills" in sys.argv:
            if not (proj / "scene" / "kit").exists():
                shutil.copytree(Path("/workspace/shorts/kit"), proj / "scene" / "kit")
            link_media(proj, spec_p)
            return stills(proj, look, comp)
        return render_raea(proj, look, comp)'''
assert s.count(old2) == 1
s = s.replace(old2, new2, 1)

ast.parse(s)
p.write_text(s)
print("frames.py: entry + media + stills")
