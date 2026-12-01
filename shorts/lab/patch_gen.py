#!/usr/bin/env python3
"""One-shot patch of the generator: compile.py, retime.py, check.py."""
import ast
from pathlib import Path

S = Path("/workspace/shorts/scripts")


def patch(name, pairs):
    p = S / name
    src = p.read_text()
    for old, new in pairs:
        n = src.count(old)
        assert n == 1, "%s: anchor count %d for %r" % (name, n, old[:60])
        src = src.replace(old, new, 1)
    ast.parse(src)
    p.write_text(src)
    print("patched " + name)


# ---------------- compile.py ----------------
patch("compile.py", [
    ('''        device = pick_device(s.get("device"), text, shot)
        beat = {"t0": round(t, 3), "t1": round(t + d, 3), "pivot": pr["pivot"],''',
     '''        device = pick_device(s.get("device"), text, shot)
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
        beat = {"t0": round(t, 3), "t1": round(t + d, 3), "pivot": pr["pivot"],'''),
    ('''        if raw_motion:
            beat["motion"] = raw_motion
        beats.append(beat)''',
     '''        if raw_motion:
            beat["motion"] = raw_motion
        if v2:
            beat["cam"] = cam2
            beat["annot"] = annot
        beats.append(beat)'''),
    ('''    look["lookHash"] = hashlib.sha256(''',
     '''    if v2:
        look["v2"] = True
        look["set"] = set_spec
        look["caption"] = dict(p.get("caption") or {})
        look["caption"].setdefault("size", 0.040)
        look["caption"].setdefault("y", 0.795)
        look["caption"].setdefault(
            "emphasis", [str(x).upper() for x in (p.get("emphasis") or [])])
    look["lookHash"] = hashlib.sha256('''),
])

# ---------------- retime.py ----------------
patch("retime.py", [
    ('''        overlay = c.get("overlay") or parent.get("overlay") or {''',
     '''        cam2 = c.get("cam") or parent.get("cam")
        annot = c.get("annot") or parent.get("annot") or []
        overlay = c.get("overlay") or parent.get("overlay") or {'''),
    ('''        for k in CAM:
            beat[k] = camera[k]
        beats.append(beat)''',
     '''        for k in CAM:
            beat[k] = camera[k]
        if cam2:
            beat["cam"] = cam2
        if annot:
            beat["annot"] = annot
        beats.append(beat)'''),
])

# ---------------- check.py ----------------
patch("check.py", [
    ('''def strict(story, look, proj, dur, size, mbps):''',
     '''def visual(proj, story, look):
    """Picture gate for v2 looks. Reads the frames, not the words.

    Three tests per beat: the frames must not be blank, they must move, and a
    beat that carries annotations must have them drawn on screen.
    """
    try:
        import numpy as np
        from PIL import Image
    except Exception:
        return []
    fdir = proj / "frames"
    files = sorted(fdir.glob("f_*.png"))
    if not files:
        return ["no frames to check"]
    fps = float((look.get("format") or {}).get("fps") or 30)
    bad = []

    def load(i):
        i = max(0, min(len(files) - 1, i))
        return np.asarray(Image.open(files[i]).convert("L"), dtype=np.float32)

    for sc in story.get("scenes") or []:
        t0 = float(sc.get("start", 0))
        dur = float(sc.get("dur", 0))
        i0 = int(round((t0 + dur * 0.25) * fps))
        i1 = int(round((t0 + dur * 0.70) * fps))
        a, b = load(i0), load(i1)
        if float(a.std()) < 3.0 and float(b.std()) < 3.0:
            bad.append("%s frames are blank" % sc.get("id"))
            continue
        if float(np.abs(a - b).mean()) < 0.25:
            bad.append("%s picture is frozen (%.2f)" % (sc.get("id"), float(np.abs(a - b).mean())))
        # annotation check: the bright accent colour must be on screen
        beats = look.get("beats") or []
        idx = [j for j, bt in enumerate(beats) if abs(float(bt.get("t0", -9)) - t0) < 0.2]
        if idx:
            ann = beats[idx[0]].get("annot") or []
            if ann:
                img = load(int(round((t0 + dur * 0.55) * fps)))
                hot = float((img > 170).mean())
                if hot < 0.0015:
                    bad.append("%s has %d annotations but no bright marks"
                               % (sc.get("id"), len(ann)))
    return bad


def strict(story, look, proj, dur, size, mbps):'''),
    ('''    if bad:
        die("; ".join(bad))
    # the seal must still match''',
     '''    if bad:
        die("; ".join(bad))
    if look.get("v2"):
        vp = visual(proj, story, look)
        if vp:
            die("picture: " + "; ".join(vp[:3]))
    # the seal must still match'''),
])
print("done")
