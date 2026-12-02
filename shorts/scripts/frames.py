#!/usr/bin/env python3
"""look.json -> frames/f_%05d.png (portrait, skips when lookHash matches)"""
import json, os, shutil, subprocess, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
URL_BASE = "http://127.0.0.1:8123"


def die(r):
    print("STEP fail frames " + r)
    sys.exit(1)


RAA_ENV = "VK_ICD_FILENAMES"
RAA_ICD = "/usr/share/vulkan/icd.d/intel_icd.x86_64.json"
RAA_BIN = os.environ.get("RAEA_BIN", "/workspace/tools/raea-dist/raea/bin/raea")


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


def gate_acceptance() -> str:
    """--gate-two-time / PICTURE_ACCEPTANCE -> acceptance mode (default strict).

    Explicit flags win over the environment; ``--acceptance`` is the most
    specific, then ``--gate-two-time`` / ``--gate-strict``.
    """
    import picture_gate as pg

    mode = os.environ.get("PICTURE_ACCEPTANCE", "")
    if "--acceptance" in sys.argv:
        i = sys.argv.index("--acceptance")
        if i + 1 < len(sys.argv):
            mode = sys.argv[i + 1]
    elif "--gate-two-time" in sys.argv:
        mode = pg.ACCEPTANCE_TWO_TIME
    elif "--gate-strict" in sys.argv:
        mode = pg.ACCEPTANCE_STRICT
    return mode or pg.ACCEPTANCE_STRICT


def picture_gate_strict(proj: Path, acceptance: str | None = None) -> int:
    """--gate-strict: block a render when any reference metric misses.

    With ``acceptance="two_time"`` (``--gate-two-time``) the per-shot two-time
    track is the bar; SSIM/edge are printed as non-gating diagnostics.

    Runs before any renderer starts.  On failure every f_*.png is removed so
    a failed run leaves 0 frames, and the missing sample/metric is printed.
    """
    import picture_gate as pg

    acceptance = acceptance or gate_acceptance()
    manifest = str(proj / "preview" / "gate" / "samples.json")
    if not Path(manifest).exists():
        manifest = None
    report = pg.gate_project(proj, manifest, acceptance=acceptance)
    pg.print_result(report)
    if report["ok"]:
        print("STEP ok picture gate %s" % acceptance)
        return 0
    removed = 0
    for f in (proj / "frames").glob("f_*.png"):
        f.unlink()
        removed += 1
    print("STEP fail picture gate %s; removed %d f_*.png" % (acceptance, removed))
    return 1


def project_renderer(proj: Path) -> str:
    """project.yaml renderer -> "raea" (default) or "blender"."""
    pj = proj / "project.yaml"
    if not pj.exists():
        return "raea"
    for line in pj.read_text(errors="replace").splitlines():
        if line[:1].isspace():
            continue
        key, sep, val = line.partition(":")
        if sep and key.strip() == "renderer":
            name = val.split("#", 1)[0].strip().strip("'\"").lower()
            return name or "raea"
    return "raea"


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
           "--fps", str(fps), "--at", ",".join(str(int(round(t * fps))) for t in times)]
    r = subprocess.run(cmd, cwd=str(proj), capture_output=True, text=True, env=env)
    pngs = sorted(out.glob("*.png"))
    print("STEP ok stills %d %s" % (len(pngs), out))
    return 0 if pngs else 1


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
    if not env.get(RAA_ENV) and Path(RAA_ICD).exists():
        env[RAA_ENV] = RAA_ICD
    kit_src = Path("/workspace/shorts/kit")
    kit_dst = proj / "scene" / "kit"
    if kit_src.exists():
        shutil.rmtree(kit_dst, ignore_errors=True)
        shutil.copytree(kit_src, kit_dst)
    spec_p = proj / "scene" / "spec.json"
    entry_src = kit_src / "entry.tsx"
    if spec_p.exists() and entry_src.exists():
        (proj / "scene" / "EDIT.tsx").write_text(entry_src.read_text())
    link_media(proj, spec_p)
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


RAA_ENV = "VK_ICD_FILENAMES"
RAA_ICD = "/usr/share/vulkan/icd.d/intel_icd.x86_64.json"
RAA_BIN = os.environ.get("RAEA_BIN", "/workspace/tools/raea-dist/raea/bin/raea")


def server_up():
    try:
        urllib.request.urlopen(URL_BASE + "/shorts/scene/scene.html", timeout=2)
        return True
    except Exception:
        return False


def main(proj: Path) -> int:
    if ("--gate-strict" in sys.argv or "--gate-two-time" in sys.argv
            or os.environ.get("PICTURE_GATE_STRICT") == "1"):
        rc = picture_gate_strict(proj)
        if rc != 0:
            return rc
    look = json.loads((proj / "look.json").read_text())
    if project_renderer(proj) == "blender":
        import blender_render
        return blender_render.main(proj, look, stills=("--stills" in sys.argv))
    spec_p = proj / "scene" / "spec.json"
    entry_src = Path("/workspace/shorts/kit/entry.tsx")
    if spec_p.exists() and entry_src.exists():
        (proj / "scene").mkdir(parents=True, exist_ok=True)
        (proj / "scene" / "EDIT.tsx").write_text(entry_src.read_text())
    comp = proj / "scene" / "EDIT.tsx"
    if comp.exists():
        if "--stills" in sys.argv:
            shutil.rmtree(proj / "scene" / "kit", ignore_errors=True)
            shutil.copytree(Path("/workspace/shorts/kit"), proj / "scene" / "kit")
            link_media(proj, spec_p)
            return stills(proj, look, comp)
        return render_raea(proj, look, comp)
    fmt = look["format"]
    total = int(round((look["beats"][-1]["t1"]) * fmt["fps"]))
    out = proj / "frames"
    stamp = out / "frames.json"
    if stamp.exists():
        old = json.loads(stamp.read_text())
        n = len(list(out.glob("f_*.png")))
        same_size = old.get("size") == [fmt["width"], fmt["height"]]
        same_fps = old.get("fps") == fmt["fps"]
        if old.get("lookHash") == look["lookHash"] and same_size and same_fps and n == total:
            print("STEP ok frames skip %d (look unchanged)" % n)
            return 0
    if not server_up():
        subprocess.Popen(["python3", "-m", "http.server", "8123", "--bind",
                          "127.0.0.1"], cwd=str(REPO),
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(40):
            if server_up():
                break
            time.sleep(0.25)
        else:
            die("http server did not start")
    rel = proj.relative_to(REPO).as_posix()
    look_url = "/" + rel + "/look.json"
    url = URL_BASE + "/shorts/scene/scene.html?look=" + look_url
    for f in out.glob("f_*.png"):
        f.unlink()
    out.mkdir(exist_ok=True)
    r = subprocess.run(["node", "shorts/scene/shoot.mjs", url, str(out),
                        str(total), str(fmt["fps"]), "0",
                        str(fmt["width"]), str(fmt["height"])],
                       cwd=str(REPO), capture_output=True, text=True)
    tail = [l for l in (r.stdout + r.stderr).splitlines() if l.strip()][-3:]
    errl = [l for l in (r.stdout + r.stderr).splitlines()
            if l.startswith("pageerror") or "Error" in l][:2]
    tail = errl + tail
    n = len(list(out.glob("f_*.png")))
    if n != total:
        die("got %d of %d frames | %s" % (n, total, " | ".join(tail)))
    stamp.write_text(json.dumps({"lookHash": look["lookHash"], "count": n,
                                 "fps": fmt["fps"], "size": [fmt["width"], fmt["height"]]}))
    print("STEP ok frames %d png %s" % (n, tail[-1] if tail else ""))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(main(Path(a[a.index("--project") + 1]).resolve()))
