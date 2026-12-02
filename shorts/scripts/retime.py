#!/usr/bin/env python3
"""clauses.json + vo/words.json + look.json -> retimed story.json + look.json.

Agent a. See CONTRACT.md. One beat per clause; beat window = spoken window.
"""
import hashlib
import json
import sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "shorts.yaml").read_text())
CAM = ("az0", "az1", "rad0", "rad1", "dy0", "dy1", "fov0", "fov1")
NOUNS = ((CFG.get("words") or {}).get("actor_nouns") or {})
MOTION = set((CFG.get("words") or {}).get("motion_words") or [])


def pick_actor(text, parent):
    old = ((parent.get("subject") or {}).get("actor")
           if isinstance(parent, dict) else None)
    if old and old not in ("auto", "scene", "any"):
        return old
    words = {w.strip(".,;:!?").lower() for w in str(text or "").lower().split()}
    for kind, names in NOUNS.items():
        if any(str(n).lower() in words for n in (names or [])):
            return kind
    return "scene"


def word_times(clause):
    out = clause.get("words")
    if isinstance(out, list) and out:
        return out
    words = str(clause.get("text", "")).split()
    t0, t1 = float(clause.get("start", 0)), float(clause.get("end", 0))
    span = max(t1 - t0, 0.001)
    return [{"word": w, "start": round(t0 + span * i / max(len(words), 1), 3),
             "end": round(t0 + span * (i + 1) / max(len(words), 1), 3)}
            for i, w in enumerate(words)]


def cue_time(word_list, idx, t0, t1):
    """Audio time of a 1-based word index inside one clause."""
    if word_list:
        i = max(1, min(int(idx), len(word_list))) - 1
        return float(word_list[i]["start"])
    return float(t0)


def rebuild(clauses, words, look):
    wmap = {c["id"]: c for c in words.get("clauses") or []}
    orig = look.get("beats") or []
    scene_order = list(dict.fromkeys(c.get("scene", "") for c in clauses))
    sidx = {s: i for i, s in enumerate(scene_order)}
    fmt = look["format"]
    beats, scenes = [], []
    for i, c in enumerate(clauses):
        w = wmap.get(c["id"])
        if not w:
            raise ValueError("no timing for clause " + c["id"])
        t0, t1 = float(w["start"]), float(w["end"])
        pi = sidx.get(c.get("scene", ""), 0)
        parent = orig[pi] if orig and pi < len(orig) else {}
        vp = c.get("visual_prompt") or c["text"]
        actor = pick_actor(c.get("text", ""), parent)
        word_list = word_times(w)
        pose = c.get("pose") or parent.get("pose") or "stand"
        cues = c.get("cues") or parent.get("cues") or []
        poses = [{"t": round(t0, 3), "pose": pose, "action": None}]
        for cue in cues:
            ct = cue_time(word_list, cue.get("word", 1), t0, t1)
            poses.append({"t": round(ct, 3),
                          "pose": cue.get("pose") or pose,
                          "action": cue.get("action")})
        poses.sort(key=lambda p: p["t"])
        clean = []
        for p in poses:
            if clean and abs(p["t"] - clean[-1]["t"]) < 1e-3:
                clean[-1] = p
            else:
                clean.append(p)
        poses = clean
        raw_cc = c.get("camera_cue") or parent.get("camera_cue") or None
        camera_cue = None
        if raw_cc:
            camera_cue = {"t": round(cue_time(word_list, raw_cc.get("word", 1),
                                             t0, t1), 3)}
            for key in ("az1", "rad1", "dy1", "fov1"):
                if key in raw_cc:
                    camera_cue[key] = float(raw_cc[key])
        props = c.get("props") or parent.get("props") or look.get("props") or []
        ease = parent.get("ease", "smooth")
        curve = ((parent.get("subject") or {}).get("speed_curve")
                 or [0.0, 0.35, 0.75, 1.0])
        oldcam = parent.get("camera") or parent
        camera = {k: float(oldcam.get(k, 0)) for k in CAM}
        camera["shake"] = float(oldcam.get("shake", 0))
        cam2 = c.get("cam") or parent.get("cam")
        annot = c.get("annot") or parent.get("annot") or []
        overlay = c.get("overlay") or parent.get("overlay") or {
            "labels": [c.get("shot", "")] if c.get("shot") else [],
            "velocity_arrows": any(w.strip(".,;:!?").lower() in MOTION
                                   for w in c.get("text", "").lower().split()),
            "caption": c.get("text", ""),
        }
        subject = {"actor": actor, "speed_curve": list(curve), "ease": ease}
        beat = {"t0": round(t0, 3), "t1": round(t1, 3),
                "ref_t0": c.get("ref_t0"), "ref_t1": c.get("ref_t1"),
                "pivot": parent.get("pivot", "mid"), "ease": ease,
                "shake": camera["shake"], "visual_prompt": vp,
                "pose": pose, "poses": poses, "cues": cues,
                "text": c["text"], "words": word_list,
                "camera_cue": camera_cue, "props": props,
                "subject": subject, "camera": camera, "overlay": overlay,
                "motion": {"actor": actor, "speed_curve": list(curve)}}
        for k in CAM:
            beat[k] = camera[k]
        if cam2:
            beat["cam"] = cam2
        if annot:
            beat["annot"] = annot
        beats.append(beat)
        scenes.append({"id": c["id"], "start": round(t0, 3),
                       "dur": round(t1 - t0, 3),
                       "ref_t0": c.get("ref_t0"), "ref_t1": c.get("ref_t1"),
                       "shot": c.get("shot", ""),
                       "text": c["text"], "clause_start": round(t0, 3),
                       "clause_end": round(t1, 3), "visual_prompt": vp,
                       "pose": pose, "poses": poses, "words": word_list})
    total = float(words.get("total") or (beats[-1]["t1"] if beats else 0))
    runtime = look.get("runtime") or {"name": "full", "min": 55, "max": 60}
    lo, hi = float(runtime["min"]), float(runtime["max"])
    if total > hi:
        raise ValueError("narration %.2f s exceeds %.0f s" % (total, hi))
    if total < lo:
        raise ValueError("narration %.2f s is below %.0f s; add words" % (total, lo))
    story = {"id": look.get("id", ""), "voice": words.get("voice", "am_michael"),
             "speed": words.get("speed", 1.0), "lang": words.get("lang", "en-us"),
             "fps": fmt["fps"], "size": [fmt["width"], fmt["height"]],
             "dur": round(total, 3), "min_dur": lo, "max_dur": hi,
             "runtime": runtime.get("name", "full"),
             "draft": bool(look.get("draft")),
             "res": look.get("res", "hd"), "scenes": scenes}
    newlook = dict(look)
    newlook["beats"] = beats
    newlook["lookHash"] = hashlib.sha256(
        json.dumps(newlook, sort_keys=True).encode()).hexdigest()[:16]
    return story, newlook


def write_spec(proj: Path, story: dict, look: dict) -> None:
    """Keep the render spec in step with the retimed story."""
    path = proj / "scene" / "spec.json"
    old = json.loads(path.read_text()) if path.exists() else {}
    old_scenes = {s.get("id"): s for s in old.get("scenes") or [] if isinstance(s, dict)}
    fmt = look.get("format") or {}
    scenes = []
    for sc in story.get("scenes") or []:
        base = dict(old_scenes.get(sc.get("id")) or {})
        t0 = float(sc.get("start", 0))
        t1 = t0 + float(sc.get("dur", 0))
        base.update({
            "id": sc.get("id"), "t0": round(t0, 3), "t1": round(t1, 3),
            "ref_t0": sc.get("ref_t0"), "ref_t1": sc.get("ref_t1"),
            "shot": sc.get("shot") or base.get("shot"),
            "text": sc.get("text"),
            "visual_prompt": sc.get("visual_prompt") or base.get("visual_prompt"),
            "words": [{"word": w.get("word"), "start": w.get("start"),
                       "end": w.get("end")} for w in sc.get("words") or []],
        })
        scenes.append(base)
    spec = {
        "id": story.get("id") or old.get("id"),
        "format": {"width": int(fmt.get("width", 720)),
                   "height": int(fmt.get("height", 1280)),
                   "fps": int(fmt.get("fps", 30)),
                   "dur": round(float(story.get("dur", 0)), 3)},
        "look": old.get("look") or {
            "runtime": (look.get("runtime") or {}).get("name"),
            "res": look.get("res", "hd"),
        },
        "rig": old.get("rig") or "studio",
        "kicker": old.get("kicker") or "",
        "watermark": old.get("watermark") or "",
        "actors": old.get("actors") or look.get("actors") or [],
        "scenes": scenes,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(spec, indent=1))


def main(proj: Path) -> int:
    clauses = json.loads((proj / "clauses.json").read_text())["clauses"]
    words = json.loads((proj / "vo" / "words.json").read_text())
    look = json.loads((proj / "look.json").read_text())
    try:
        story, newlook = rebuild(clauses, words, look)
    except ValueError as e:
        print("STEP fail retime " + str(e))
        return 1
    (proj / "story.json").write_text(json.dumps(story, indent=1))
    (proj / "look.json").write_text(json.dumps(newlook, indent=1))
    write_spec(proj, story, newlook)
    print("STEP ok retime %d beats %.2f s" % (len(story["scenes"]), story["dur"]))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(main(Path(a[a.index("--project") + 1]).resolve()))
