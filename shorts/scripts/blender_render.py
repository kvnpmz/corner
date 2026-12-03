#!/usr/bin/env python3
"""Blender picture path for frames.py.

`renderer: blender` projects get scene/blender.json from compile.py.  This
module renders that job through a bounded pool of headless Blender processes
(`BLENDER_WORKERS`, default 4, clamped to 1..6).  The shot/frame list is split
into contiguous chunks, one per process, so each frame is rendered once by one
worker and output names stay the canonical frames/f_%05d.png (or the still
names).  It never reads or writes scene/EDIT.tsx; raea remains the default
renderer.

Stills are one PNG per scene at 720x1280 (the project `res`).  A full render
writes frames/f_%05d.png.  Each frame is written to a `.part.png` sibling and
atomically renamed, and frames/render.json records the look hash plus the
frames that are done; a re-run of the same look skips them and completed frames
are never deleted.  Assets are placeholders until the production soldier GLB
and bunker set land; both are looked up by path and the primitives remain the
fallback.
"""
import inspect
import json
import hashlib
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BLENDER_BIN = os.environ.get("BLENDER_BIN") or shutil.which("blender") or "/usr/sbin/blender"
ROOT = Path(__file__).resolve().parents[1]
GLB_PATHS = (
    os.environ.get("BLENDER_SOLDIER_GLB") or "",
    str(ROOT.parent / "assets" / "blender" / "soldier.glb"),
    "/workspace/tools/thirdparty/soldier_test.glb",
)

# Bounded worker pool: the box has 12 cores but one other Blender (the MCP
# bridge) and 25 GB free; a measured EEVEE worker peaks at 0.6-0.7 GB, so 4
# fits in ~2.2 GB and 6 is the ceiling.  The measured 12-frame run, including
# the GPU-bound finding, is in tmp/t61/REPORT.md.
DEFAULT_WORKERS = 4
MAX_WORKERS = 6


def worker_count() -> int:
    """BLENDER_WORKERS -> clamped worker count (default 4, range 1..6)."""
    raw = os.environ.get("BLENDER_WORKERS")
    try:
        n = int(str(raw).strip())
    except (TypeError, ValueError):
        n = DEFAULT_WORKERS
    return max(1, min(MAX_WORKERS, n))


def worker_threads(workers: int) -> int:
    """Threads per Blender process so the pool plus the MCP bridge fit the box.

    EEVEE happily takes every core per process; four such processes thrash.
    Leave one core to the resident MCP bridge and split the rest evenly.
    """
    cores = os.cpu_count() or 8
    usable = max(1, cores - 1)
    return max(1, min(cores, usable // max(1, int(workers))))


def plan_chunks(items: list, workers: int) -> list:
    """Split `items` into contiguous, disjoint chunks, one per worker.

    Deterministic: the first len(items) % workers chunks take one extra item.
    Order is preserved, so a chunk's frames stay consecutive and the union of
    all chunks is exactly `items` with no duplicates.
    """
    if not items:
        return []
    n = max(1, min(int(workers), len(items)))
    base, rem = divmod(len(items), n)
    chunks, start = [], 0
    for i in range(n):
        size = base + (1 if i < rem else 0)
        chunks.append(items[start:start + size])
        start += size
    return chunks


def die(reason):
    print("STEP fail blender " + reason)
    sys.exit(1)


def job_path(proj: Path) -> Path:
    return proj / "scene" / "blender.json"


def load_job(proj: Path) -> dict:
    p = job_path(proj)
    if not p.exists():
        die("no scene/blender.json; run compile.py first (" + str(p) + ")")
    try:
        return json.loads(p.read_text())
    except Exception as exc:
        die("cannot read scene/blender.json: %s" % exc)


def soldier_glb() -> str:
    for cand in GLB_PATHS:
        if cand and Path(cand).is_file():
            return cand
    return ""


def checkpoint_path(proj: Path) -> Path:
    return proj / "frames" / "render.json"


def read_checkpoint(proj: Path) -> dict:
    try:
        data = json.loads(checkpoint_path(proj).read_text())
    except Exception:
        return {}
    return data if isinstance(data, dict) else {}


def glb_identity() -> dict:
    """The soldier asset a run actually used: path, bytes and sha256.

    The checkpoint keys on the look hash, which does not encode the GLB, so a
    swapped asset would silently reuse frames.  Recording the sha here (and
    requiring it on resume) closes that hole: a different GLB invalidates the
    done list and every frame is re-rendered.
    """
    path = soldier_glb()
    if not path:
        return {"path": "", "bytes": 0, "sha256": ""}
    try:
        data = Path(path).read_bytes()
    except OSError:
        return {"path": str(path), "bytes": 0, "sha256": ""}
    return {"path": str(path), "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest()}


def write_checkpoint(proj: Path, look_hash: str, size, fps: int,
                     total: int, done, workers: int, glb=None) -> None:
    """Atomically record the build hash and the frames that are completed."""
    p = checkpoint_path(proj)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.parent / (p.name + ".tmp")
    tmp.write_text(json.dumps({
        "renderer": "blender", "lookHash": look_hash,
        "glb": glb if glb is not None else glb_identity(),
        "size": [int(size[0]), int(size[1])], "fps": int(fps),
        "count": int(total), "done": sorted(done),
        "doneCount": len(done), "workers": int(workers),
    }, indent=1))
    os.replace(tmp, p)


def complete(path: Path) -> bool:
    """A frame is done only once it has been renamed off its `.part.png`."""
    try:
        return path.is_file() and path.stat().st_size > 0
    except OSError:
        return False


def resume_done(proj: Path, shots: list, look_hash: str, size, fps: int,
                glb=None) -> list:
    """Output basenames a previous run of this exact build already finished.

    The checkpoint's look hash/size/fps and soldier GLB sha256 must all match;
    otherwise every frame is re-rendered (atomically overwritten, never
    deleted).  File existence is authoritative because frames are renamed into
    place only when complete, so a worker killed mid-frame loses just that
    frame, not the chunk.
    """
    cp = read_checkpoint(proj)
    want = glb if glb is not None else glb_identity()
    have = cp.get("glb") or {}
    if (not look_hash or cp.get("lookHash") != look_hash
            or cp.get("size") != [int(size[0]), int(size[1])]
            or int(cp.get("fps") or -1) != int(fps)
            or str((have or {}).get("sha256") or "") != str(want.get("sha256") or "")):
        return []
    return [Path(s["out"]).name for s in shots if complete(Path(s["out"]))]


def eval_actor_path(a: dict, now: float):
    """Sample an actor's existing polyline `path` at frame time `now`.

    Path points are [x, y, z] triples; an optional 4th value carries a yaw in
    radians for that waypoint.  `speed` is the fraction of the whole path
    travelled per second (the same meaning facts.py uses), starting at the
    actor's `t0`.  With `loop` the traversal wraps; otherwise the actor holds
    on the last point after one pass.  Interpolation between waypoints is
    linear.  Returns (x, y, z, yaw_or_None), or None when there is no usable
    path.  This is the only motion model: no new state format, no keyframes.
    """
    pts = a.get("path") or []
    if not isinstance(pts, (list, tuple)) or len(pts) < 2:
        return None
    clean = []
    for p in pts:
        try:
            q = [float(p[0]), float(p[1]), float(p[2])]
            if len(p) > 3:
                q.append(float(p[3]))
        except (TypeError, ValueError, IndexError):
            return None
        clean.append(q)
    lengths = []
    total = 0.0
    for i in range(len(clean) - 1):
        d = math.dist(clean[i][:3], clean[i + 1][:3])
        lengths.append(d)
        total += d
    if total <= 1e-9:
        p0 = clean[0]
        return (p0[0], p0[1], p0[2], p0[3] if len(p0) > 3 else None)
    speed = float(a.get("speed") or 0.08)
    t0 = float(a.get("t0") or 0.0)
    u = max(0.0, float(now) - t0) * speed
    if a.get("loop"):
        u = u % 1.0
    else:
        u = min(u, 1.0)
    target = u * total
    acc = 0.0
    seg = len(lengths) - 1
    for i, d in enumerate(lengths):
        if target <= acc + d or i == len(lengths) - 1:
            seg = i
            break
        acc += d
    d = lengths[seg]
    f = 0.0 if d <= 1e-9 else max(0.0, min(1.0, (target - acc) / d))
    p0, p1 = clean[seg], clean[seg + 1]
    yaw = None
    if len(p0) > 3 or len(p1) > 3:
        y0 = p0[3] if len(p0) > 3 else 0.0
        y1 = p1[3] if len(p1) > 3 else y0
        yaw = y0 + (y1 - y0) * f
    return (p0[0] + (p1[0] - p0[0]) * f,
            p0[1] + (p1[1] - p0[1]) * f,
            p0[2] + (p1[2] - p0[2]) * f, yaw)


def actor_pose(actor: dict, state: dict, now: float):
    """Merged actor + per-shot state -> (x, y, z, yaw, scale, visible) at `now`.

    A per-shot `at` is a deliberate blocking pose and wins; otherwise an actor
    with a path of two or more points moves along it.  Without either, the
    actor's static `at` is held for every frame.
    """
    st = dict(actor)
    st.update(state or {})
    at = st.get("at") or actor.get("at") or [0, 0, 0]
    yaw = float(st.get("yaw") or 0.0)
    traced = None if (state or {}).get("at") else eval_actor_path(st, now)
    if traced is not None:
        at = (traced[0], traced[1], traced[2])
        if traced[3] is not None:
            yaw = traced[3]
    return (float(at[0]), float(at[1]),
            float(at[2]) + float(st.get("z_off", 0) or 0), yaw,
            float(st.get("scale") or actor.get("scale") or 1.0),
            float(st.get("t0", 0) or 0) <= float(now) + 0.001)


def _injected() -> str:
    return (inspect.getsource(eval_actor_path).rstrip() + "\n\n\n"
            + inspect.getsource(actor_pose).rstrip() + "\n")


def _shots_stills(job: dict, proj: Path) -> list:
    fmt = job.get("format") or {}
    w, h = int(fmt.get("width") or 720), int(fmt.get("height") or 1280)
    out = proj / "frames" / "stills"
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("*.png"):
        f.unlink()
    shots = []
    for i, sc in enumerate(job.get("scenes") or []):
        t = (float(sc.get("t0") or 0) + float(sc.get("t1") or 0)) / 2.0
        shots.append({
            "out": str(out / ("%02d_%s.png" % (i, sc.get("id") or "s"))),
            "time": round(t, 3), "scene": sc, "w": w, "h": h,
        })
    return shots


def _shots_frames(job: dict, proj: Path, total: int = 0) -> list:
    fmt = job.get("format") or {}
    w, h = int(fmt.get("width") or 720), int(fmt.get("height") or 1280)
    fps = int(fmt.get("fps") or 30)
    dur = float(fmt.get("dur") or 0)
    total = int(total or round(dur * fps))
    scenes = sorted(job.get("scenes") or [], key=lambda s: float(s.get("t0") or 0))
    if not scenes or total <= 0:
        die("job has no scenes or duration")
    out = proj / "frames"
    out.mkdir(parents=True, exist_ok=True)
    # Completed frames are never deleted: the checkpoint decides what is done
    # and the renderer only fills (or atomically overwrites) the missing ones.
    shots = []
    si = 0
    for i in range(total):
        t = i / float(fps)
        while si + 1 < len(scenes) and t >= float(scenes[si + 1].get("t0") or 0):
            si += 1
        shots.append({
            "out": str(out / ("f_%05d.png" % i)),
            "time": round(t, 3), "scene": scenes[si], "w": w, "h": h,
        })
    return shots


def _payload(job: dict, shots: list, chunk=None) -> dict:
    payload = {
        "renderer": "blender",
        "palette": {
            "tan": "#C8A76A", "white": "#E8E2D2", "grey": "#77808A",
            "blue": "#2E6FA8", "cyan": "#7FD8FF",
        },
        "actors": job.get("actors") or [],
        "soldier_glb": soldier_glb(),
        "shots": shots,
    }
    if chunk:
        payload["chunk"] = chunk
    return payload


def _tail(text: str, lines: int = 6) -> str:
    return " | ".join([l.strip() for l in text.splitlines() if l.strip()][-lines:])


def render(proj: Path, job: dict, shots: list, look_hash: str = "",
           stills: bool = False, workers: int = 0, threads: int = 0) -> int:
    """Render `shots` in up to BLENDER_WORKERS headless Blender processes.

    Frames are partitioned into contiguous chunks (see plan_chunks), so every
    output path is produced by exactly one process.  Any worker failure fails
    the run and names the failing chunk; successful chunks are checkpointed so
    the next run resumes from them.
    """
    if not Path(BLENDER_BIN).exists() and not shutil.which(BLENDER_BIN):
        die("blender binary not found at " + BLENDER_BIN)
    fmt = job.get("format") or {}
    size = (int(shots[0]["w"]), int(shots[0]["h"]))
    fps = int(fmt.get("fps") or 30)
    glb = glb_identity()
    done = [] if stills else resume_done(proj, shots, look_hash, size, fps,
                                         glb)
    done_set = set(done)
    todo = [s for s in shots if Path(s["out"]).name not in done_set]
    n_workers = workers or worker_count()
    n_workers = max(1, min(n_workers, len(todo) or 1))
    chunks = plan_chunks(todo, n_workers)
    if done:
        print("STEP blender resume %d done, %d to render"
              % (len(done), len(todo)))
    if not todo:
        return 0
    # A hard-killed worker can leave a `.part.png` behind; it was never a
    # completed frame, so it is safe to drop before (re)trying that frame.
    for s in todo:
        try:
            Path(str(s["out"]) + ".part.png").unlink()
        except OSError:
            pass

    script_file = Path(tempfile.mkstemp(prefix="bunker_render_", suffix=".py")[1])
    script_file.write_text(RENDER_SCRIPT.replace("@@ACTOR_POSE@@", _injected()))
    try:
        n_threads = int(threads or os.environ.get("BLENDER_THREADS") or 0)
    except ValueError:
        n_threads = 0
    n_threads = max(1, min(os.cpu_count() or 8,
                           n_threads or worker_threads(n_workers)))
    if n_workers > 1:
        print("STEP blender pool %d workers x %d threads"
              % (n_workers, n_threads))
    procs, done_now = [], set(done)
    if not stills:
        # Record the build hash before the first frame so a run killed mid-pool
        # can still resume: matched hash + an on-disk complete frame means done.
        write_checkpoint(proj, look_hash, size, fps, len(shots), done_now,
                         len(chunks), glb)
    try:
        for i, chunk in enumerate(chunks):
            payload = _payload(job, chunk, {"index": i, "count": len(chunks),
                                            "total": len(shots)})
            job_file = Path(tempfile.mkstemp(prefix="bunker_job_%d_" % i,
                                             suffix=".json")[1])
            job_file.write_text(json.dumps(payload))
            log_file = Path(tempfile.mkstemp(prefix="bunker_log_%d_" % i,
                                             suffix=".log")[1])
            log = log_file.open("w")
            cmd = [BLENDER_BIN, "-b", "-t", str(n_threads), "--factory-startup",
                   "--python", str(script_file), "--", str(job_file)]
            p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT,
                                 text=True)
            log.close()
            procs.append({"i": i, "chunk": chunk, "job": job_file,
                          "log": log_file, "proc": p})
            print("STEP blender worker %d/%d frames %s..%s (%d frames)"
                  % (i + 1, len(chunks),
                     Path(chunk[0]["out"]).name,
                     Path(chunk[-1]["out"]).name, len(chunk)))

        failures = []
        for w in procs:
            rc = w["proc"].wait()
            text = ""
            try:
                text = w["log"].read_text()
            except OSError:
                pass
            missing = [s["out"] for s in w["chunk"]
                       if not complete(Path(s["out"]))]
            if rc != 0 or missing:
                failures.append((w["i"], len(chunks), rc, missing, text))
            else:
                done_now.update(Path(s["out"]).name for s in w["chunk"])
                print("STEP blender worker %d/%d done %d frames"
                      % (w["i"] + 1, len(chunks), len(w["chunk"])))
            if not stills:
                write_checkpoint(proj, look_hash, size, fps, len(shots),
                                 done_now, len(chunks), glb)
        if failures:
            for i, n, rc, missing, text in failures:
                why = ("exited %d" % rc if rc != 0
                       else "wrote %d of %d, missing %s"
                       % (len(chunks[i]) - len(missing), len(chunks[i]),
                          Path(missing[0]).name))
                print("STEP fail blender chunk %d/%d %s | %s"
                      % (i + 1, n, why, _tail(text, 4)))
            print("STEP fail blender %d of %d chunks failed: %s"
                  % (len(failures), len(chunks),
                     ",".join("%d/%d" % (i + 1, n)
                              for i, n, _, _, _ in failures)))
            return 1
        return 0
    finally:
        for w in procs:
            if w["proc"].poll() is None:
                w["proc"].kill()
                w["proc"].wait()
            for f in (w["job"], w["log"]):
                try:
                    f.unlink()
                except OSError:
                    pass
        try:
            script_file.unlink()
        except OSError:
            pass


def main(proj: Path, look: dict, stills: bool = False, total: int = 0) -> int:
    job = load_job(proj)
    look_hash = str(look.get("lookHash") or "")
    shots = (_shots_stills(job, proj) if stills
             else _shots_frames(job, proj, total))
    if not shots:
        die("no scenes to render")
    if not stills:
        pre = sum(1 for s in shots if complete(Path(s["out"])))
        if pre == len(shots) and resume_done(proj, shots, look_hash,
                                             (shots[0]["w"], shots[0]["h"]),
                                             int((job.get("format") or {})
                                                 .get("fps") or 30)):
            print("STEP ok frames skip %d (look unchanged)" % pre)
        rc = render(proj, job, shots, look_hash, stills=False)
    else:
        rc = render(proj, job, shots, look_hash, stills=True)
    if rc != 0:
        return rc
    if stills:
        out = proj / "frames" / "stills"
        pngs = sorted(out.glob("*.png"))
        n = len(pngs)
        fmt = job.get("format") or {}
        w, h = int(fmt.get("width") or 720), int(fmt.get("height") or 1280)
        prev = proj / "preview" / "stills"
        prev.mkdir(parents=True, exist_ok=True)
        for f in prev.glob("*.png"):
            f.unlink()
        for f in pngs:
            shutil.copy2(f, prev / f.name)
        (out / "stills.json").write_text(json.dumps(
            {"renderer": "blender", "lookHash": look_hash,
             "count": n, "size": [w, h]}, indent=1))
        print("STEP ok stills %d %s %dx%d" % (n, out, w, h))
        return 0 if n == len(job.get("scenes") or []) else 1
    fmt = job.get("format") or {}
    w, h = int(fmt.get("width") or 720), int(fmt.get("height") or 1280)
    fps = int(fmt.get("fps") or 30)
    missing = [s["out"] for s in shots if not complete(Path(s["out"]))]
    if missing:
        die("blender wrote %d of %d | missing %s"
            % (len(shots) - len(missing), len(shots), missing[0]))
    n = len(shots)
    (proj / "frames" / "frames.json").write_text(json.dumps(
        {"renderer": "blender", "lookHash": look_hash,
         "count": n, "fps": fps, "size": [w, h]}, indent=1))
    print("STEP ok frames %d png blender %dx%d %dfps" % (n, w, h, fps))
    return 0


RENDER_SCRIPT = r'''
import bpy
import json
import math
import os
import sys
from mathutils import Vector

JOB = json.load(open(sys.argv[-1]))


@@ACTOR_POSE@@


def srgb(hex_str):
    v = hex_str.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(v[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1.0)


def mat(name, colour, rough=0.55, metal=0.0, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = srgb(colour)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit:
        bsdf.inputs["Emission Color"].default_value = srgb(colour)
        bsdf.inputs["Emission Strength"].default_value = emit
    return m


# t70 content (ported from shorts/kit3d/short2p15.py): procedural grain and
# bump on the set materials.  Object-space noise, no image texture and no
# reference pixels, so it is reproducible frame to frame.
T70_GRAIN = float(os.environ.get("T70_GRAIN", "0.15"))
T70_GRAIN_SCALE = float(os.environ.get("T70_GRAIN_SCALE", "16.0"))
T70_GRAIN_BUMP = float(os.environ.get("T70_GRAIN_BUMP", "0.22"))
T70_WEAR = float(os.environ.get("T70_WEAR", "1.0"))
T70_ACTOR_M = float(os.environ.get("T70_ACTOR_M", "1.0"))


def weathered(name, colour, rough, grain=None, tex_scale=None, bump=None):
    grain = T70_GRAIN if grain is None else grain
    tex_scale = T70_GRAIN_SCALE if tex_scale is None else tex_scale
    bump = T70_GRAIN_BUMP if bump is None else bump
    if grain <= 0.0:
        return mat(name, colour, rough)
    m = mat(name, colour, rough)
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = tex_scale
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.62
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    base = bsdf.inputs["Base Color"].default_value[:3]
    lo = tuple(max(0.0, c * (1.0 - grain)) for c in base) + (1.0,)
    hi = tuple(min(1.0, c * (1.0 + grain * 1.4)) for c in base) + (1.0,)
    stops = ramp.color_ramp.elements
    stops[0].position, stops[0].color = 0.32, lo
    stops[1].position, stops[1].color = 0.78, hi
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump
    bmp.inputs["Distance"].default_value = 0.06
    nt.links.new(noise.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _rng(seed):
    """Deterministic 0..1 stream (LCG) so procedural wear is reproducible."""
    state = [int(seed) & 0xFFFFFFFF]

    def nxt():
        state[0] = (1103515245 * state[0] + 12345) & 0x7FFFFFFF
        return state[0] / float(0x7FFFFFFF)
    return nxt


def box(name, loc, size, material, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = (size[0], size[1], size[2])
    o.data.materials.append(material)
    if parent:
        o.parent = parent
    return o


def sphere(name, loc, radius, material, parent=None, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12,
                                         radius=radius, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    o.data.materials.append(material)
    if parent:
        o.parent = parent
    return o


def capsule(name, loc, radius, depth, material, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=radius,
                                        depth=depth, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(material)
    if parent:
        o.parent = parent
    return o


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
try:
    scene.render.engine = "BLENDER_EEVEE"
except Exception:
    scene.render.engine = "BLENDER_WORKBENCH"

fmt = JOB["shots"][0]
scene.render.resolution_x = int(fmt["w"])
scene.render.resolution_y = int(fmt["h"])
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
try:
    scene.eevee.taa_render_samples = 16
except Exception:
    pass

world = bpy.data.worlds.new("W")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (
    0.55, 0.56, 0.55, 1.0)
world.node_tree.nodes["Background"].inputs[1].default_value = 1.0

P = JOB["palette"]
m_tan = weathered("tan", P["tan"], 0.62)
m_white = weathered("white", P["white"], 0.58)
m_grey = weathered("grey", P["grey"], 0.5)
m_blue = mat("blue", P["blue"], 0.45)
m_cyan = mat("cyan", P["cyan"], 0.4, emit=2.0)
m_dark = weathered("dark", "#20262E", 0.45)
# Ground planes stay matte: the reference floor carries almost no edge
# energy, so grain there would only add unmatched gradients (t70).
m_tan_flat = mat("tan_flat", P["tan"], 0.62)
m_grey_flat = mat("grey_flat", P["grey"], 0.5)
m_skin = mat("skin", "#B98A6B", 0.6)

# bunker set built from geometry, never from reference image planes
box("floor", (0, 0, -0.15), (30, 30, 0.3), m_tan_flat)
box("back_wall", (0, 8.0, 2.6), (16, 0.4, 5.2), m_grey_flat)
box("left_wall", (-6.0, 2.0, 2.2), (0.4, 12, 4.4), m_grey)
set_right_wall = box("right_wall", (6.0, 2.0, 2.2), (0.4, 12, 4.4), m_grey)
box("parapet_l", (-2.2, 1.6, 0.7), (3.2, 0.5, 1.4), m_tan)
box("parapet_r", (2.4, 1.8, 0.6), (2.6, 0.5, 1.2), m_tan)
for i in range(4):
    box("step_%d" % i, (-1.3, 2.8 + i * 0.55, 0.18 + i * 0.34),
        (4.2, 0.55, 0.36 + i * 0.68), m_white)
box("cover_front", (1.9, -1.4, 0.45), (1.8, 0.6, 0.9), m_grey_flat)
box("cover_side", (-2.3, -1.2, 0.32), (1.0, 0.7, 0.64), m_grey_flat)
box("grid_bb", (0, 7.6, 2.6), (10, 0.12, 4.4), m_blue)
for i in range(9):
    x = -4.4 + i * 1.1
    box("grid_v_%d" % i, (x, 7.52, 2.6), (0.035, 0.04, 4.2), m_cyan)
for j in range(7):
    z = 0.55 + j * 0.65
    box("grid_h_%d" % j, (0, 7.52, z), (9.0, 0.04, 0.035), m_cyan)

# t85/t87: per-shot foreground set pieces (generated blocks only).  A scene
# may declare ``set.extra`` as a list of {name, loc, size, mat}; the blocks are
# built lazily from the scene the shot carries and shown only while that shot
# renders, so one shot can gain a foreground cover mass without touching the
# other thirteen.  (The render payload carries scenes per shot, not a
# top-level list, so this cannot be built at import time.)
EXTRA_BY_SCENE = {}


def scene_extras(sc):
    sid = str(sc.get("id") or "")
    if sid not in EXTRA_BY_SCENE:
        objs = []
        specs = (sc.get("set") or {}).get("extra") or []
        for k, b in enumerate(specs):
            m = m_white if str(b.get("mat") or "white") == "white" else m_grey
            o = box("set_%s_%d" % (sid, k), b["loc"], b["size"], m)
            o.hide_render = True
            objs.append(o)
        EXTRA_BY_SCENE[sid] = objs
    return EXTRA_BY_SCENE[sid]

# t70 content: procedural tread/riser wear.  Tread joints, chip shadows and
# riser streaks on the stair set, deterministic LCG scatter, generated
# geometry only.
if T70_WEAR > 0.0:
    _r = _rng(70)

    def chip(name, size, centre, material):
        box(name, centre, tuple(v * T70_WEAR for v in size), material)

    def wear_tread(tag, y0, z_top, depth, x0, width):
        ny = max(1, int(round(depth / 0.075)))
        for k in range(ny):
            gy = y0 - depth / 2.0 + (k + 0.5) * depth / ny
            chip("%s_joint_%d" % (tag, k), (width, 0.009, 0.006),
                 (x0, gy, z_top + 0.003), m_dark)
        for k in range(7):
            cx = x0 - width / 2.0 + 0.22 + (width - 0.44) * _r()
            cy = y0 - depth / 2.0 + depth * (0.12 + 0.76 * _r())
            chip("%s_chip_%d" % (tag, k),
                 (0.04 + 0.11 * _r(), 0.012 + 0.02 * _r(), 0.004),
                 (cx, cy, z_top + 0.004),
                 m_grey if _r() < 0.6 else m_dark)
        for k in range(3):
            sx = x0 - width / 2.0 + 0.3 + (width - 0.6) * _r()
            chip("%s_risk_%d" % (tag, k),
                 (0.007 + 0.006 * _r(), 0.006, max(0.05, z_top * 0.8)),
                 (sx, y0 - depth / 2.0 - 0.004, z_top * 0.5), m_grey)

    for i in range(4):
        wear_tread("step_wear_%d" % i, 2.8 + i * 0.55, 0.36 + 0.68 * i,
                   0.55, -1.3, 4.2)
    wear_tread("landing_wear", 4.45, 2.4, 0.55, -1.3, 4.2)


def clear_actor(root):
    for child in list(root.children):
        bpy.data.objects.remove(child, do_unlink=True)
    bpy.data.objects.remove(root, do_unlink=True)


def make_soldier(aid, colour, state):
    root = bpy.data.objects.new("actor_" + aid, None)
    scene.collection.objects.link(root)
    body = mat("body_" + aid, colour, 0.26)
    cap = mat("armour_" + aid, P["tan"], 0.26)
    helmet = mat("helmet_" + aid, P["grey"], 0.3)
    # 1.8 m placeholder: legs, torso, helmet, rifle
    for side in (-1, 1):
        capsule(aid + "_leg" + str(side), (side * 0.12, 0, 0.42),
                0.11, 0.8, body, root)
    capsule(aid + "_torso", (0, 0, 1.12), 0.24, 0.72, cap, root)
    sphere(aid + "_head", (0, 0, 1.62), 0.15, m_skin, root)
    sphere(aid + "_helmet", (0, 0, 1.7), 0.19, helmet, root,
           scale=(1, 1, 0.6))
    box(aid + "_rifle", (0.27, -0.35, 1.15), (0.06, 0.06, 0.9), m_dark, root)
    return root


def make_imported(aid, path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    roots = [o for o in bpy.data.objects
             if o not in before and o.parent is None]
    if not roots:
        return None
    root = bpy.data.objects.new("actor_" + aid, None)
    scene.collection.objects.link(root)
    for o in roots:
        o.parent = root
    # normalise height to 1.8 m and put the feet on z=0
    lo = [1e9, 1e9, 1e9]
    hi = [-1e9, -1e9, -1e9]
    for o in roots:
        for corner in o.bound_box:
            w = o.matrix_world @ Vector(corner)
            for k in range(3):
                lo[k] = min(lo[k], w[k])
                hi[k] = max(hi[k], w[k])
    height = max(hi[2] - lo[2], 0.01)
    s = 1.8 / height
    for o in roots:
        o.scale = tuple(v * s for v in o.scale)
        o.location = (o.location[0] * s, o.location[1] * s,
                      (o.location[2] - lo[2]) * s)
    return root


actors = []
for a in JOB.get("actors") or []:
    aid = str(a.get("id") or a.get("kind") or "actor")
    if str(a.get("kind")) == "soldier" and JOB.get("soldier_glb"):
        root = make_imported(aid, JOB["soldier_glb"])
    else:
        root = None
    if root is None:
        root = make_soldier(aid, str(a.get("colour") or "#2E6FA8"),
                            a.get("actor_states") or {})
    actors.append((aid, a, root))

cam_obj = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

sun_data = bpy.data.lights.new("sun", type="SUN")
sun_data.energy = 4.0
sun_data.angle = math.radians(2.0)
sun = bpy.data.objects.new("sun", sun_data)
scene.collection.objects.link(sun)
sun.rotation_euler = (math.radians(52), 0.0, math.radians(-38))

fill = bpy.data.lights.new("fill", type="AREA")
fill.energy = 220.0
fill.size = 6.0
fo = bpy.data.objects.new("fill", fill)
scene.collection.objects.link(fo)
fo.location = (-4, -3, 5)
look_at(fo, (0, 1, 1.2))


def lerp(a, b, u):
    return float(a) + (float(b) - float(a)) * u


# t70 content: the reference shot's energy centroid drifts through the shot,
# so each shot's camera carries a keyed start/mid/end offset on top of the
# authored look interpolant.  Offsets are zero at the shot's mid point, which
# keeps the merged grid-camera solve exact there.  Defaults are t70's tuned
# values; env-switchable like the still renderer.
def smoothstep(u):
    u = max(0.0, min(1.0, float(u)))
    return u * u * (3.0 - 2.0 * u)


def keyed(u, start, mid, end, anchors=(0.0, 0.5, 1.0)):
    """Piecewise smoothstep through (start, mid, end) at the given anchors.

    Anchors default to the shot boundaries/mid; a shot may declare its sample
    anchors ("u": [u_start, u_mid, u_end]) so a key is exact at the gate's
    sample time instead of being heavily diluted near the shot edge.
    """
    u0, um, u1 = (float(v) for v in triple(anchors, (0.0, 0.5, 1.0)))
    if u <= um:
        w = smoothstep((u - u0) / max(1e-6, um - u0))
        return float(start) + w * (float(mid) - float(start))
    w = smoothstep((u - um) / max(1e-6, u1 - um))
    return float(mid) + w * (float(end) - float(mid))


K_YAW_START = float(os.environ.get("T70_YAW_START", "7.0"))
K_YAW_END = float(os.environ.get("T70_YAW_END", "12.0"))
K_PITCH_START = float(os.environ.get("T70_PITCH_START", "0"))
K_PITCH_END = float(os.environ.get("T70_PITCH_END", "-6.0"))
K_RAD_START = float(os.environ.get("T70_RAD_START", "0"))
K_RAD_END = float(os.environ.get("T70_RAD_END", "0"))
K_LIFT_START = float(os.environ.get("T70_LIFT_START", "0"))
K_LIFT_END = float(os.environ.get("T70_LIFT_END", "0"))
# t70 actor keys, metres in set coordinates (x lateral, y depth, z up); the
# mid key is zero so the authored placement is exact at the shot's mid point.
CREEP_START = (0.0, 0.52, 0.05)
CREEP_END = (0.0, -0.78, -0.30)
# t82: per-shot tracks.  A scene's camera may carry
#   "keys": {"yaw": [s, m, e], "pitch": [...], "rad": [...], "lift": [...]}
# and an actor state may carry
#   "keys": {"move": [[sx, sy, sz], [mx, my, mz], [ex, ey, ez]]}
# (metres, set coordinates).  When present they replace the global t70
# profile above for that shot only, so one tuning profile is no longer forced
# on all 14 shots.  Missing keys fall back to the global values, which keeps
# an unkeyed job rendering exactly as before.
KEY_NAMES = ("yaw", "pitch", "rad", "lift")
GLOBAL_KEYS = {
    "yaw": (K_YAW_START, 0.0, K_YAW_END),
    "pitch": (K_PITCH_START, 0.0, K_PITCH_END),
    "rad": (K_RAD_START, 0.0, K_RAD_END),
    "lift": (K_LIFT_START, 0.0, K_LIFT_END),
}


def triple(value, default):
    try:
        if isinstance(value, (list, tuple)) and len(value) == 3:
            return tuple(float(v) for v in value)
    except (TypeError, ValueError):
        pass
    return tuple(float(v) for v in default)


def scene_keys(sc, name):
    keys = (sc.get("camera") or {}).get("keys") or {}
    return (triple(keys.get(name), GLOBAL_KEYS[name]),
            triple(keys.get("u"), (0.0, 0.5, 1.0)))


def actor_keys(state):
    keys = (state or {}).get("keys") or {}
    anchors = keys.get("u") or (0.0, 0.5, 1.0)
    move = keys.get("move")
    if isinstance(move, (list, tuple)) and len(move) == 3:
        try:
            return (tuple(tuple(float(v) for v in p) for p in move),
                    tuple(float(v) for v in anchors))
        except (TypeError, ValueError):
            pass
    return ((CREEP_START, (0.0, 0.0, 0.0), CREEP_END), (0.0, 0.5, 1.0))


def apply(sc):
    t0 = float(sc.get("t0") or 0)
    t1 = float(sc.get("t1") or t0 + 0.01)
    cam = sc.get("camera") or {}
    u = 0.0
    now = float(JOB["shots"][0]["time"])
    # caller passes the render time through the scene dict copy
    now = float(sc.get("_now", (t0 + t1) / 2.0))
    if t1 > t0:
        u = max(0.0, min(1.0, (now - t0) / (t1 - t0)))
    az = lerp(cam.get("az", 1.0), cam.get("az1", cam.get("az", 1.0)), u)
    rad = lerp(cam.get("rad", 4.0), cam.get("rad1", cam.get("rad", 4.0)), u)
    dy = lerp(cam.get("dy", 2.2), cam.get("dy1", cam.get("dy", 2.2)), u)
    fov = lerp(cam.get("fov", 39.0), cam.get("fov1", cam.get("fov", 39.0)), u)
    yaw_key, anchors = scene_keys(sc, "yaw")
    yaw_off = keyed(u, *yaw_key, anchors)
    pitch_off = keyed(u, *scene_keys(sc, "pitch")[0], anchors)
    rad_off = keyed(u, *scene_keys(sc, "rad")[0], anchors)
    lift_off = keyed(u, *scene_keys(sc, "lift")[0], anchors)
    az = az + math.radians(yaw_off)
    rad = rad * (1.0 + rad_off)
    dy = dy + lift_off
    target = cam.get("at") or [0, 0.8, 1.2]
    if not isinstance(target, (list, tuple)) or len(target) < 3:
        target = [0, 0.8, 1.2]
    cam_obj.location = (rad * math.sin(az), -rad * math.cos(az), dy)
    look_at(cam_obj, (target[0], target[1], target[2]))
    if abs(pitch_off) > 1e-9:
        cam_obj.rotation_euler.rotate_axis("X", math.radians(pitch_off))
    cam_obj.data.angle = math.radians(max(8.0, fov))
    # t85: per-shot set reshape.  A scene may move the right-hand wall outward
    # so a camera that the global wall would swallow sees the set instead.
    # Every other shot keeps the authored wall position.
    set_ov = sc.get("set") or {}
    try:
        wall_x = float(set_ov.get("right_wall_x", 6.0))
    except (TypeError, ValueError):
        wall_x = 6.0
    set_right_wall.location.x = wall_x
    _sid_now = str(sc.get("id") or "")
    scene_extras(sc)
    for _sid_ex, _objs in EXTRA_BY_SCENE.items():
        _show = _sid_ex == _sid_now
        for _o in _objs:
            _o.hide_render = not _show
    states = sc.get("actor_states") or {}
    for aid, a, root in actors:
        state = states.get(aid) or {}
        x, y, z, yaw, scale, visible = actor_pose(a, state, now)
        move, m_anchors = actor_keys(state)
        cx = keyed(u, move[0][0], move[1][0], move[2][0], m_anchors) * T70_ACTOR_M
        cy = keyed(u, move[0][1], move[1][1], move[2][1], m_anchors) * T70_ACTOR_M
        cz = keyed(u, move[0][2], move[1][2], move[2][2], m_anchors) * T70_ACTOR_M
        root.hide_render = not visible
        root.location = (x + cx * scale, y + cy * scale, z + cz * scale)
        root.scale = (scale, scale, scale)
        root.rotation_euler = (0.0, 0.0, yaw)


chunk = JOB.get("chunk") or {"index": 0, "count": 1, "total": len(JOB["shots"])}
rendered = 0
for shot in JOB["shots"]:
    sc = dict(shot["scene"])
    sc["_now"] = shot["time"]
    apply(sc)
    scene.render.resolution_x = int(shot["w"])
    scene.render.resolution_y = int(shot["h"])
    out = shot["out"]
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    part = out + ".part.png"
    scene.render.filepath = part
    bpy.ops.render.render(write_still=True)
    if not os.path.isfile(part) or os.path.getsize(part) == 0:
        print("BLENDER_MISSING %s" % out)
        sys.exit(3)
    os.replace(part, out)
    rendered += 1

print("BLENDER_DONE chunk=%d/%d rendered=%d total=%d"
      % (int(chunk["index"]) + 1, int(chunk["count"]), rendered,
         int(chunk["total"])))
'''
