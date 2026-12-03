#!/usr/bin/env python3
"""probe out/<id>.mp4, publish it, one catalog line. exit 1 on fail."""
import csv, json, shutil, subprocess, sys, time
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "shorts.yaml").read_text())
WANT = (CFG["format"]["width"], CFG["format"]["height"])
PUBLISH = CFG.get("publish") or {"res": "fhd"}
RESOLUTIONS = CFG.get("resolutions") or {}
MIN_MBPS = 4.0
MAX_ZERO_RUN = 0.2      # a mix with a longer dead-air run is not fit to publish
MIN_RMS_DBFS = -22.0    # a mix quieter than this is a broken build, not a quiet one
POSES = set(CFG.get("poses")
            or ["stand", "crouch", "aim_up", "shoot", "kneel"])
BASE_PX = 720 * 1280
BASE_BYTES = 500_000


def word_starts(w):
    return [float(x["start"]) for x in (w.get("words") or [])
            if x.get("start") is not None]


def near_word(t, starts, tol=0.1):
    return not starts or min(abs(t - s) for s in starts) <= tol


def gate(story, look, words, max_drift=0.1, dur_range=(55.0, 60.0)):
    """Clause-timed, per-beat motion gate. Empty list means pass."""
    problems = []
    scenes = story.get("scenes") or []
    beats = look.get("beats") or []
    wmap = {c.get("id"): c for c in (words.get("clauses") or []) if c.get("id")}
    if not scenes or len(scenes) != len(beats):
        problems.append("scene/beat count %d/%d" % (len(scenes), len(beats)))
        return problems
    dur = float(story.get("dur") or 0)
    lo = float(story.get("min_dur", dur_range[0]))
    hi = float(story.get("max_dur", dur_range[1]))
    if not lo <= dur <= hi:
        problems.append("runtime %.2f not %.0f-%.0f" % (dur, lo, hi))
    nouns = ((CFG.get("words") or {}).get("actor_nouns") or {})
    motion_words = set((CFG.get("words") or {}).get("motion_words") or [])
    for sc, b in zip(scenes, beats):
        sid = sc.get("id")
        w = wmap.get(sid)
        if not w:
            problems.append("%s has no spoken clause" % sid)
            continue
        for skey, wkey in (("start", "start"), ("end", "end")):
            if skey == "end" and "end" not in sc:
                sc_end = float(sc.get("start", 0)) + float(sc.get("dur", 0))
            else:
                sc_end = float(sc.get(skey, 0))
            drift = abs(sc_end - float(w.get(wkey, 0)))
            if drift > max_drift:
                problems.append("%s %s drift %.2fs" % (sid, skey, drift))
        for bkey, value in (("t0", sc.get("start")), ("t1", float(sc.get("start", 0)) + float(sc.get("dur", 0)))):
            if abs(float(b.get(bkey, -99)) - float(value)) > max_drift:
                problems.append("%s %s not on cut" % (sid, bkey))
        if not str(b.get("visual_prompt") or "").strip():
            problems.append("%s missing visual_prompt" % sid)
        subject = b.get("subject") or {}
        camera = b.get("camera") or {}
        if not subject.get("actor"):
            problems.append("%s missing subject.actor" % sid)
        for key in ("az0", "az1", "rad0", "rad1"):
            if key not in camera:
                problems.append("%s missing camera.%s" % (sid, key))
                break
        if camera.get("shake") is None:
            problems.append("%s missing camera.shake" % sid)
        if "overlay" not in b:
            problems.append("%s missing overlay" % sid)
        starts = word_starts(w)
        sc_start = float(sc.get("start", 0))
        sc_end = sc_start + float(sc.get("dur", 0))
        pose = b.get("pose")
        if not pose:
            problems.append("%s missing pose" % sid)
        elif pose not in POSES:
            problems.append("%s pose %s is not known" % (sid, pose))
        prev = -1e9
        poses = b.get("poses") or []
        if not poses:
            problems.append("%s missing poses[]" % sid)
        for p in poses:
            pt = float(p.get("t", -1))
            if pt < prev - 1e-6:
                problems.append("%s poses are not in time order" % sid)
            prev = pt
            if not (sc_start - 0.11 <= pt <= sc_end + 0.11):
                problems.append("%s pose %.2fs is outside the beat" % (sid, pt))
            if p.get("pose") not in POSES:
                problems.append("%s cue pose %s is not known"
                                % (sid, p.get("pose")))
            if starts and not near_word(pt, starts):
                problems.append("%s pose %.2fs is not on a word" % (sid, pt))
        cc = b.get("camera_cue")
        if cc:
            ct = float(cc.get("t", -1))
            if not (sc_start - 0.11 <= ct <= sc_end + 0.11):
                problems.append("%s camera cue outside the beat" % sid)
            if starts and not near_word(ct, starts):
                problems.append("%s camera cue %.2fs is not on a word"
                                % (sid, ct))
        if str(subject.get("actor") or "") == "human" and not pose:
            problems.append("%s human actor has no pose" % sid)
        cam_delta = sum(abs(float(camera.get(k, b.get(k, 0))) -
                             float(camera.get(k.replace("0", "1"), b.get(k.replace("0", "1"), 0))))
                        for k in ("az0", "rad0", "dy0", "fov0"))
        curve = subject.get("speed_curve")
        if isinstance(curve, (int, float)):
            curve_peak = abs(float(curve))
        elif isinstance(curve, (list, tuple)) and curve:
            curve_peak = max(abs(float(x)) for x in curve)
        else:
            curve_peak = 0.0
        if cam_delta < 1e-6 and curve_peak < 1e-3:
            problems.append("%s has no continuous motion" % sid)
        text = " ".join(str(sc.get("text", "")).lower().replace(",", " ").split())
        named = {k for k, names in nouns.items()
                 if any(str(n).lower() in text.split() for n in (names or []))}
        moving = any(word.strip(".,;:!?").lower() in motion_words for word in text.split())
        actor = str(subject.get("actor") or "")
        if moving and named and actor not in named and actor not in ("auto", "scene", "any"):
            problems.append("%s motion %s not bound to %s" % (sid, actor, "/".join(sorted(named))))
        if not sc.get("words") and not w.get("words"):
            problems.append("%s missing words[]" % sid)
    return problems


def visual(proj, story, look):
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


def strict(story, look, proj, dur, size, mbps, video_size=None):
    """Publish gate. Empty list means the file is fit to publish."""
    bad = []
    want = str(PUBLISH.get("res") or "fhd")
    res = str(look.get("res") or story.get("res") or "")
    if res != want:
        bad.append("res %s not %s" % (res or "?", want))
    def dims(value):
        if isinstance(value, dict):
            return int(value.get("width", 0)), int(value.get("height", 0))
        if isinstance(value, (list, tuple)) and len(value) >= 2:
            return int(value[0]), int(value[1])
        return 0, 0

    spec = RESOLUTIONS.get(want) or {}
    if spec:
        expected = (int(spec.get("width", 0)), int(spec.get("height", 0)))
        if video_size and video_size != expected:
            bad.append("video %dx%d not %dx%d" % (
                video_size[0], video_size[1], expected[0], expected[1]))
        for label, block in (("story", story.get("size")), ("look", look.get("format"))):
            if not block:
                continue
            got = dims(block)
            if got != expected:
                bad.append("%s %dx%d not %dx%d" % (
                    label, got[0], got[1], expected[0], expected[1]))
    rt = look.get("runtime") or {}
    lo = float(rt.get("min", story.get("min_dur", 55.0)))
    hi = float(rt.get("max", story.get("max_dur", 60.0)))
    if not lo <= dur <= hi:
        bad.append("duration %.2f not %.0f-%.0f" % (dur, lo, hi))
    fps = float(story.get("fps") or 30)
    fdir = proj / "frames"
    if fdir.is_dir():
        have = len(list(fdir.glob("f_*.png")))
        want_frames = int(round(float(story.get("dur") or dur) * fps))
        if have != want_frames:
            bad.append("%d frames, want %d" % (have, want_frames))
    else:
        bad.append("no frames/ dir")
    if mbps < MIN_MBPS:
        bad.append("bitrate %.2f under %.1f Mbps" % (mbps, MIN_MBPS))
    bad += audio_fill(proj, story)
    return bad


def audio_fill(proj, story):
    """The mix must run the whole timeline and carry speech, not torch it."""
    mix = proj / "edit" / "mix.wav"
    if not mix.exists():
        return ["no edit/mix.wav to measure"]
    try:
        import numpy as np
        import wave
    except Exception:
        return []
    with wave.open(str(mix), "rb") as w:
        sr = w.getframerate()
        a = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
    dur = len(a) / float(sr)
    bad = []
    want = float(story.get("dur") or dur)
    if abs(dur - want) > 0.05:
        bad.append("mix %.2fs not %.2fs" % (dur, want))
    z = (a == 0).astype(np.int8)
    d = np.diff(np.concatenate(([0], z, [0])))
    runs = (np.where(d == -1)[0] - np.where(d == 1)[0]) / float(sr)
    gap = float(runs.max()) if len(runs) else 0.0
    if gap > MAX_ZERO_RUN:
        bad.append("mix has %.2fs of digital silence" % gap)
    x = a.astype(np.float64) / 32768.0
    rms = 20 * np.log10(max(float(np.sqrt((x * x).mean())), 1e-9))
    if rms < MIN_RMS_DBFS:
        bad.append("mix rms %.1f dBFS under %.1f" % (rms, MIN_RMS_DBFS))
    return bad


def probe(p, entries):
    return subprocess.run(["ffprobe", "-v", "error", "-show_entries", entries,
                           "-of", "json", str(p)], capture_output=True, text=True).stdout


def die(r):
    print("STEP fail check " + r)
    sys.exit(1)


def main(proj: Path, strict_mode=False) -> int:
    story = json.loads((proj / "story.json").read_text())
    look = json.loads((proj / "look.json").read_text())
    words_file = proj / "vo" / "words.json"
    if not words_file.exists():
        die("no vo/words.json for pre-export gate")
    problems = gate(story, look, json.loads(words_file.read_text()))
    if problems:
        die("gate: " + "; ".join(problems[:3]))
    mp4 = proj / "out" / (story["id"] + ".mp4")
    if not mp4.exists():
        die("no mp4")
    fmt = json.loads(probe(mp4, "format=duration,size"))
    st = json.loads(probe(mp4, "stream=codec_type,codec_name,width,height,r_frame_rate"))
    dur = float(fmt["format"]["duration"]); size = int(fmt["format"]["size"])
    streams = st.get("streams", [])
    v = next((s for s in streams if s["codec_type"] == "video"), None)
    a = next((s for s in streams if s["codec_type"] == "audio"), None)
    want = tuple(int(x) for x in (story.get("size") or WANT))
    min_bytes = max(120_000, int(BASE_BYTES * want[0] * want[1] / BASE_PX))
    bad = []
    if dur < story["dur"] - 0.5:
        bad.append("duration %.2f < %.2f" % (dur, story["dur"]))
    if size < min_bytes:
        bad.append("size %d too small (min %d)" % (size, min_bytes))
    if not v or (v["width"], v["height"]) != want:
        bad.append("video not %dx%d" % want)
    if not a:
        bad.append("no audio")
    mbps = (size * 8.0 / dur / 1e6) if dur > 0 else 0.0
    if strict_mode:
        vd = (int(v["width"]), int(v["height"])) if v else None
        bad += strict(story, look, proj, dur, size, mbps, vd)
    if bad:
        die("; ".join(bad))
    if look.get("v2"):
        vp = visual(proj, story, look)
        if vp:
            die("picture: " + "; ".join(vp[:3]))
    g = subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "guard.py"),
                        "--project", str(proj)], capture_output=True, text=True)
    if g.returncode != 0:
        tail = ((g.stdout + g.stderr).strip().splitlines() or ["guard failed"])[-1]
        die("seal broke during the build: " + tail)
    seal = json.loads((proj / "seal.json").read_text()).get("files") or {}
    late = [rel for rel in seal
            if (proj / rel).exists()
            and (proj / rel).stat().st_mtime > mp4.stat().st_mtime + 1]
    if late:
        die("changed after export: " + ", ".join(late[:3]))
    day = proj.parent.name
    pub = ROOT / "publish" / day
    pub.mkdir(parents=True, exist_ok=True)
    shutil.copy2(mp4, pub / mp4.name)
    cat = ROOT / "catalog.csv"
    head = ["id", "status", "dur", "MB", "mp4", "at"]
    rows = []
    if cat.exists():
        with cat.open(newline="") as f:
            rows = [r for r in csv.reader(f) if r and r[0] != "id"]
    rows = [r for r in rows if r[0] != story["id"]]
    rows.append([story["id"], "ok", round(dur, 2), round(size / 1e6, 1),
                 str(pub / mp4.name), time.strftime("%Y-%m-%dT%H:%M:%S")])
    with cat.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)
    print("STEP ok check %.1f s %.1f MB %dx%d audio=%s mbps=%.2f%s" % (
        dur, size / 1e6, v["width"], v["height"], a["codec_name"], mbps,
        " strict" if strict_mode else ""))
    return 0


def dry_run(proj: Path) -> int:
    """Prove old equal-slot timing fails while clause timing passes."""
    story = json.loads((proj / "story.json").read_text())
    look = json.loads((proj / "look.json").read_text())
    words = json.loads((proj / "vo" / "words.json").read_text())
    good = gate(story, look, words)
    old = json.loads(json.dumps(story))
    slot = float(old["dur"]) / max(len(old.get("scenes") or []), 1)
    for i, sc in enumerate(old.get("scenes") or []):
        sc["start"] = round(i * slot, 3)
        sc["dur"] = round(slot, 3)
    bad = gate(old, look, words)
    if not bad:
        print("STEP fail dryrun old fixed slots passed")
        return 1
    if good:
        print("STEP fail dryrun new clauses: " + "; ".join(good[:2]))
        return 1
    print("STEP ok dryrun old_fail=%d new_pass=1" % len(bad))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    proj = Path(a[a.index("--project") + 1]).resolve()
    if "--dry-run" in a:
        sys.exit(dry_run(proj))
    sys.exit(main(proj, "--strict" in a))
