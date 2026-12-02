#!/usr/bin/env python3
"""project.yaml + shorts.yaml -> story.json + look.json"""
import hashlib, json, os, sys
from pathlib import Path
import yaml
import clauses as clause_mod

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "shorts.yaml").read_text())
PUBLISH = CFG.get("publish") or {}
NOUNS = ((CFG.get("words") or {}).get("actor_nouns") or {})
DURATIONS = CFG.get("durations") or {"full": {"min": 55, "max": 60, "words": 150}}
RESOLUTIONS = CFG.get("resolutions") or {
    "draft": {"width": 360, "height": 640, "fps": 15},
    "hd": {"width": 720, "height": 1280, "fps": 30},
    "fhd": {"width": 1080, "height": 1920, "fps": 30},
}
DRAFT_Q = {"shadows": False, "antialias": False, "crf": 28, "preset": "ultrafast"}
POSES = CFG.get("poses") or ["stand", "crouch", "aim_up", "shoot", "kneel"]
DEFAULT_PROPS = [{"kind": "cover", "at": [-2.0, 0.7], "size": [0.3, 0.9, 2.4]},
                 {"kind": "target", "at": [2.4, -1.4], "size": [0.09, 1.0, 0.09]}]
CUES = ("word", "pose", "action")
CAM_CUE = ("az1", "rad1", "dy1", "fov1")
DEVICES = ("count_up", "draw_path", "sweep_cone", "cut_reveal", "none")
DEVICE_WORDS = (
    ("count_up", ("count", "counts", "number", "numbers",
                  "step", "steps", "first", "second", "third", "percent")),
    ("draw_path", ("path", "paths", "route", "routes", "line", "lines",
                   "plan", "plans", "track")),
    ("sweep_cone", ("cone", "scan", "scans", "sweep", "sweeps", "field",
                    "radar", "beam")),
    ("cut_reveal", ("cut", "cuts", "reveal", "reveals", "show", "shows",
                    "open", "opens")),
)


V2_KINDS = ("sphere", "human", "bat", "arrow", "cone", "block", "glb",
            "tank", "car", "soldier")
CAM_TYPES = ("tactical", "three_quarter", "over_shoulder", "cut_in", "arc",
             "follow")
SHOT_TO_CAM = {"reveal": "three_quarter", "detail": "cut_in", "arc": "arc",
               "two": "three_quarter", "wide": "tactical", "chase": "follow",
               "track": "three_quarter", "aerial": "tactical"}
ANNOT_KINDS = ("cone", "ring", "arrow", "path", "label", "badge")
SET_PROPS = ("mound", "plate", "batter_box", "marker", "target", "cover",
             "barrier", "table")


def pick_device(raw, text, shot):
    """Beat device word. A scene key wins, else the beat words, else none."""
    if raw in DEVICES:
        return raw
    low = {w.strip(".,;:!?").lower() for w in str(text).lower().split()}
    for name, keys in DEVICE_WORDS:
        if low & set(keys):
            return name
    return "none"


def die(reason):
    print("STEP fail compile " + reason)
    sys.exit(1)


def main(proj: Path) -> int:
    pj = proj / "project.yaml"
    if not pj.exists():
        die("no project.yaml in " + str(proj))
    p = yaml.safe_load(pj.read_text()) or {}
    renderer = str(p.get("renderer") or "raea").strip().lower() or "raea"
    if renderer not in ("raea", "blender"):
        die("unknown renderer " + renderer + "; try raea, blender")
    fmt = dict(CFG["format"])
    presets, shots = CFG["presets"], CFG["shots"]
    scenes = p.get("scenes") or []
    if not scenes:
        die("no scenes")
    pid = str(p.get("id") or proj.name)
    force_draft = os.environ.get("DRAFT", "").strip().lower() in ("1", "true", "yes")
    if force_draft or p.get("draft") is True:
        profile_res = "draft"
    else:
        profile_res = str(PUBLISH.get("res") or p.get("res") or "hd")
    if profile_res not in RESOLUTIONS:
        die("unknown res " + profile_res + "; try: " + ", ".join(RESOLUTIONS))
    res = RESOLUTIONS[profile_res]
    for key in ("width", "height", "fps"):
        fmt[key] = int(res[key])
    is_draft = profile_res == "draft"
    quality = dict(DRAFT_Q) if is_draft else {"shadows": True, "antialias": True,
                                              "crf": float(CFG["export"]["crf"]),
                                              "preset": CFG["export"]["preset"]}
    dur = float(fmt["dur"])
    if "support" in p and p["support"] and p["support"] not in ("", "-"):
        if not (ROOT.parent / "assets" / p["support"]).exists():
            die("unknown support model " + str(p["support"]))
    hero = p.get("model") or ""
    if hero in ("none", "-"):
        hero = ""
    if hero and not (ROOT.parent / "assets" / hero).exists():
        die("unknown model " + str(hero) + "; try: " + ", ".join(
            d.name for d in (ROOT.parent / "assets").iterdir() if d.is_dir()))
    road = p.get("road")
    if road and float(road.get("width", 6.0)) <= 0:
        die("road width must be > 0")
    style = str(p.get("style") or "").lower()
    v2 = style == "diorama" or bool(p.get("set")) or bool(p.get("stage"))
    set_spec = dict(p.get("set") or p.get("stage") or {})

    actors = p.get("actors") or []
    seen_ids = set()
    for a in actors:
        k = a.get("kind")
        if v2:
            if k not in V2_KINDS:
                die("unknown v2 actor kind " + str(k) + "; try: "
                    + ", ".join(V2_KINDS))
            if len(a.get("path") or []) < 2 and not a.get("at"):
                die("v2 actor %s needs a path (2+ points) or an at point"
                    % str(a.get("id") or k))
            aid = str(a.get("id") or k)
            if aid in seen_ids:
                die("duplicate actor id " + aid)
            seen_ids.add(aid)
        else:
            if k not in ("tank", "car", "human", "glb"):
                die("unknown actor kind " + str(k)
                    + "; try: tank, car, human, glb")
            if len(a.get("path") or []) < 2:
                die("actor " + str(k) + " needs a path with 2+ points")
    for i, pr2 in enumerate(set_spec.get("props") or []):
        if pr2.get("kind") not in SET_PROPS:
            die("set.props[%d] kind %s not in %s"
                % (i, pr2.get("kind"), ", ".join(SET_PROPS)))
    if v2 and not set_spec and not actors:
        die("style diorama needs a set or actors")
    props = p.get("props")
    if props is None:
        props = [] if v2 else (list(DEFAULT_PROPS) if actors else [])
    if not isinstance(props, list):
        die("props must be a list")

    def beat_props(s):
        """Scene props first, then global props. Keep each (id, at) once."""
        out, seen = [], set()
        for e in (list(s.get("props") or []) + list(props or [])):
            key = (e.get("id") if isinstance(e, dict) else str(e),
                   tuple(e.get("at") or []) if isinstance(e, dict) else ())
            if key in seen:
                continue
            seen.add(key)
            out.append(e)
        return out

    for i, s in enumerate(scenes):
        pose = s.get("pose", "stand")
        if pose not in POSES:
            die("scene s%d pose %s not in %s" % (i + 1, pose, ", ".join(POSES)))
        for cue in (s.get("cues") or []):
            if not isinstance(cue, dict) or "word" not in cue:
                die("scene s%d cue needs a word index" % (i + 1))
            if int(cue.get("word", 0)) < 1:
                die("scene s%d cue word must be 1 or more" % (i + 1))
            if cue.get("pose") and cue["pose"] not in POSES:
                die("scene s%d cue pose %s not in %s"
                    % (i + 1, cue["pose"], ", ".join(POSES)))
        cc = s.get("camera_cue")
        if cc is not None:
            if not isinstance(cc, dict) or int(cc.get("word", 0)) < 1:
                die("scene s%d camera_cue needs a word index >= 1" % (i + 1))
    unknown = [s.get("shot") for s in scenes if s.get("shot") not in presets]
    if unknown:
        die("unknown shot " + str(unknown[0]) + "; try: " + ", ".join(presets))
    profile = str(p.get("runtime") or "full")
    if profile not in DURATIONS:
        die("unknown runtime " + profile + "; try: " + ", ".join(DURATIONS))
    bounds = dict(DURATIONS[profile])
    if profile == "reference" and p.get("duration"):
        ref_dur = float(p["duration"])
        bounds["min"] = round(ref_dur - 0.6, 3)
        bounds["max"] = round(ref_dur + 0.6, 3)
        bounds["words"] = int(bounds.get("words") or 150)
    target = (float(bounds["min"]) + float(bounds["max"])) / 2.0
    if profile == "reference" and p.get("duration"):
        target = float(p["duration"])
    max_dur = float(bounds["max"])

    for i, s in enumerate(scenes):
        s.setdefault("id", "s%d" % (i + 1))
    source = {str(s.get("id")): s for s in scenes}
    cs = clause_mod.split(scenes)
    n = len(cs)
    if not n:
        die("no clauses")
    story, beats, t = [], [], 0.0
    blender_scenes = []
    for i, c in enumerate(cs):
        s = source.get(c.get("scene", ""), {})
        shot = c.get("shot") or s.get("shot") or "wide"
        pr = presets[shot]
        words = str(c.get("text", "")).split()
        ref0, ref1 = c.get("ref_t0"), c.get("ref_t1")
        if ref0 is not None and ref1 is not None:
            start = float(ref0)
            d = max(0.05, float(ref1) - start)
        else:
            start = t
            d = max(2.0, min(3.0, len(words) / 2.65 + 0.18))
            if i == n - 1:
                d = max(2.0, target - t)
            d = min(d, max(0.5, max_dur - t))
        text = " ".join(words)
        cid = c.get("id") or "c%02d" % (i + 1)
        words_out = [{"word": w,
                      "start": round(start + d * j / max(len(words), 1), 3),
                      "end": round(start + d * (j + 1) / max(len(words), 1), 3)}
                     for j, w in enumerate(words)]
        camera = {k: float(s.get(k, pr[k])) for k in
                  ("az0", "az1", "rad0", "rad1", "dy0", "dy1", "fov0", "fov1")}
        camera["shake"] = float(s.get("shake", 0))
        raw_motion = s.get("motion") or {}
        actor = raw_motion.get("actor")
        if not actor:
            lw = {w.strip(".,;:!?").lower() for w in text.lower().split()}
            actor = next((k for k, names in NOUNS.items()
                          if any(str(x).lower() in lw for x in (names or []))), "scene")
        ease = s.get("ease", "smooth")
        subject = {"actor": actor,
                   "speed_curve": raw_motion.get("speed_curve") or [0.0, 0.35, 0.75, 1.0],
                   "ease": raw_motion.get("ease") or ease}
        overlay = s.get("overlay") or {"labels": [shot], "velocity_arrows": False,
                                       "caption": text}
        pose = s.get("pose") or "stand"
        cues = [{k: int(v) if k == "word" else str(v)
                 for k, v in cue.items() if k in CUES}
                for cue in (s.get("cues") or [])]
        cc_raw = s.get("camera_cue") or {}
        camera_cue = None
        if cc_raw:
            camera_cue = {"word": int(cc_raw["word"])}
            for k in CAM_CUE:
                if k in cc_raw:
                    camera_cue[k] = float(cc_raw[k])
        story.append({"id": cid, "start": round(start, 3), "dur": round(d, 3),
                      "ref_t0": None if ref0 is None else round(float(ref0), 3),
                      "ref_t1": None if ref1 is None else round(float(ref1), 3),
                      "shot": shot, "text": text,
                      "clause_start": round(start, 3),
                      "clause_end": round(start + d, 3),
                      "visual_prompt": s.get("visual_prompt") or text,
                      "pose": pose, "poses": [{"t": round(start, 3),
                                               "pose": pose, "action": None}],
                      "cues": cues, "camera_cue": camera_cue,
                      "props": beat_props(s), "marks": list(s.get("marks") or []),
                      "annot": list(s.get("annot") or []),
                      "cam": dict(s.get("cam") or {}),
                      "actor_states": dict(s.get("actor_states") or {}),
                      "words": words_out})
        device = pick_device(s.get("device"), text, shot)
        cam2, annot = None, list(s.get("annot") or [])
        if v2:
            cam2 = dict(s.get("cam") or {})
            cam2.setdefault("type", SHOT_TO_CAM.get(shot, "three_quarter"))
            if cam2["type"] not in CAM_TYPES:
                die("scene s%d cam type %s not in %s"
                    % (i + 1, cam2["type"], ", ".join(CAM_TYPES)))
            cam2.setdefault("target", "scene")
            for src_k, dst_k in (("az0", "az"), ("az1", "az1"), ("rad0", "rad"),
                                 ("rad1", "rad1"), ("dy0", "dy"), ("dy1", "dy1"),
                                 ("fov0", "fov"), ("fov1", "fov1")):
                cam2.setdefault(dst_k, camera[src_k])
            for it in annot:
                if not isinstance(it, dict) or it.get("kind") not in ANNOT_KINDS:
                    die("scene s%d annot kind %s not in %s"
                        % (i + 1, (it or {}).get("kind"), ", ".join(ANNOT_KINDS)))
        beat = {"t0": round(start, 3), "t1": round(start + d, 3),
                "ref_t0": None if ref0 is None else round(float(ref0), 3),
                "ref_t1": None if ref1 is None else round(float(ref1), 3),
                "pivot": pr["pivot"], "ease": ease, "shake": camera["shake"],
                "text": text, "device": device,
                "visual_prompt": s.get("visual_prompt") or text,
                "pose": pose, "poses": [{"t": round(start, 3),
                                        "pose": pose, "action": None}],
                "cues": cues, "camera_cue": camera_cue,
                "props": beat_props(s), "subject": subject, "camera": camera,
                "overlay": overlay, **camera}
        if raw_motion:
            beat["motion"] = raw_motion
        if v2:
            beat["cam"] = cam2
            beat["annot"] = annot
        beats.append(beat)
        if renderer == "blender":
            rt0 = None if ref0 is None else round(float(ref0), 3)
            rt1 = None if ref1 is None else round(float(ref1), 3)
            blender_scenes.append({
                "id": cid,
                "scene": str(s.get("id") or ""),
                "t0": round(start, 3), "t1": round(start + d, 3),
                "shot": shot, "text": text,
                "visual_prompt": s.get("visual_prompt") or text,
                "camera": dict((cam2 if v2 else s.get("cam")) or {}),
                "actor_states": dict(s.get("actor_states") or {}),
                "ref_t0": rt0, "ref_t1": rt1,
                "props": beat_props(s),
                "words": words_out,
            })
        t = start + d

    look = {
        "id": pid, "format": fmt, "runtime": {"name": profile, **bounds},
        "draft": is_draft, "quality": quality, "res": profile_res,
        "models": {"hero": hero, "support": p.get("support") or ""},
        "floor": CFG["floor_presets"].get(p.get("floor") or "studio_dark",
                                          CFG["floor_presets"]["studio_dark"]),
        "light": CFG["light_presets"].get(p.get("light") or "soft_key",
                                          CFG["light_presets"]["soft_key"]),
        "beats": beats, "actors": actors, "props": props,
        "road": road,
    }
    if v2:
        look["v2"] = True
        look["set"] = set_spec
        look["caption"] = dict(p.get("caption") or {})
        look["caption"].setdefault("size", 0.040)
        look["caption"].setdefault("y", 0.795)
        look["caption"].setdefault(
            "emphasis", [str(x).upper() for x in (p.get("emphasis") or [])])
    if str(p.get("renderer") or "").lower() in ("raea", "blender"):
        look["v2"] = True
    look["lookHash"] = hashlib.sha256(
        json.dumps(look, sort_keys=True).encode()).hexdigest()[:16]
    shelf_rows = {}
    shelf_index = ROOT.parent / "assets" / "shelf" / "index.json"
    if shelf_index.exists():
        try:
            for row in json.loads(shelf_index.read_text()):
                if row.get("ok", True):
                    shelf_rows[row["id"]] = row
                    for tag in row.get("tags") or []:
                        shelf_rows.setdefault("tag:" + tag, row)
        except Exception:
            shelf_rows = {}

    def resolve_prop(entry):
        """A project.yaml prop (id, tag or dict) -> a spec prop with real size."""
        if isinstance(entry, str):
            pid, at = entry, [0, 0]
        elif isinstance(entry, dict):
            pid = entry.get("id") or entry.get("tag") or entry.get("name")
            at = entry.get("at") or [0, 0]
        else:
            return None
        row = shelf_rows.get(pid) or shelf_rows.get("tag:" + str(pid).lower())
        if not row:
            return None
        return {"id": row["id"], "glb": row.get("glb") or row.get("gltf"),
                "size_m": row.get("size_m"), "tags": row.get("tags") or [],
                "licence": row.get("licence"), "at": at,
                "height": (entry or {}).get("height") if isinstance(entry, dict) else None,
                "yaw": (entry or {}).get("yaw") if isinstance(entry, dict) else None}

    def scene_props(sc):
        raw = sc.get("props") or p.get("props") or []
        out = []
        for e in raw:
            r = resolve_prop(e)
            if r:
                out.append(r)
            else:
                print("STEP warn compile prop not on the shelf: %s" % (e,))
        return out

    spec = {
        "id": pid,
        "renderer": renderer,
        "format": {"width": fmt["width"], "height": fmt["height"],
                   "fps": fmt["fps"], "dur": round(t, 3)},
        "look": {"runtime": profile, "res": profile_res},
        "actors": p.get("actors") or [],
        "rig": p.get("rig") or "studio",
        "kicker": p.get("kicker") or ("SHORT " + pid.split("-")[0]),
        "watermark": p.get("watermark") or "",
        "scenes": [
            {"id": sc["id"], "t0": sc["start"], "t1": round(sc["start"] + sc["dur"], 3),
             "ref_t0": sc.get("ref_t0"), "ref_t1": sc.get("ref_t1"),
             "shot": sc.get("shot"), "text": sc.get("text"),
             "visual_prompt": sc.get("visual_prompt"),
             "props": scene_props(sc), "marks": sc.get("marks") or [],
             "camera": sc.get("cam") or {},
             "actor_states": sc.get("actor_states") or {},
             "words": [{"word": w["word"], "start": w["start"], "end": w["end"]}
                       for w in sc.get("words") or []]}
            for sc in story],
    }
    (proj / "scene").mkdir(exist_ok=True)
    (proj / "scene" / "spec.json").write_text(json.dumps(spec, indent=1))
    (proj / "look.json").write_text(json.dumps(look, indent=1))
    (proj / "story.json").write_text(json.dumps({
        "id": pid, "voice": p.get("voice") or CFG["voice"]["id"],
        "speed": CFG["voice"]["speed"], "lang": CFG["voice"]["lang"],
        "fps": fmt["fps"], "size": [fmt["width"], fmt["height"]],
        "dur": round(t, 3), "min_dur": float(bounds["min"]),
        "max_dur": max_dur, "runtime": profile, "draft": is_draft,
        "res": profile_res, "scenes": story}, indent=1))
    if renderer == "blender":
        job = {
            "id": pid, "renderer": "blender", "res": profile_res,
            "format": dict(spec["format"]),
            "actors": actors, "set": set_spec, "rig": spec["rig"],
            "look": {"floor": look["floor"], "light": look["light"],
                     "quality": quality},
            "scenes": blender_scenes,
        }
        (proj / "scene" / "blender.json").write_text(json.dumps(job, indent=1))
        print("STEP ok compile blender job %d scenes %dx%d -> %s"
              % (len(blender_scenes), fmt["width"], fmt["height"],
                 proj / "scene" / "blender.json"))
    else:
        stale = proj / "scene" / "blender.json"
        if stale.exists():
            stale.unlink()
    print("STEP ok compile %d scenes %s %dx%d %s"
          % (len(story), look["lookHash"], fmt["width"], fmt["height"],
             "draft" if is_draft else profile_res))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(main(Path(a[a.index("--project") + 1]).resolve()))
