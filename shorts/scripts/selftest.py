#!/usr/bin/env python3
"""Offline proof of the narration-driven build. No kokoro, no render.

Agent a. This is the CHECK command. See CONTRACT.md for the interfaces.
"""
import contextlib
import copy
import io
import json
import os
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import clauses          # noqa: E402
import retime           # noqa: E402
import compile as comp  # noqa: E402
import check            # noqa: E402
import facts            # noqa: E402
import textcheck        # noqa: E402

PROJ = Path("/workspace/shorts/projects/2026-11-29/006-bullet-moving-train")
fails = []
n = 0


def expect(cond, msg):
    global n
    n += 1
    if not cond:
        fails.append(msg)


def main():
    story0 = json.loads((PROJ / "story.json").read_text())
    look0 = json.loads((PROJ / "look.json").read_text())

    cl = clauses.split(story0["scenes"])
    expect(18 <= len(cl) <= 24, "clause count %d not 18-24" % len(cl))
    for c in cl:
        w = len(c["text"].split())
        expect(8 <= w <= 12, "clause %s has %d words" % (c["id"], w))

    t = 0.0
    wc = []
    for c in cl:
        d = 3.1
        wc.append({"id": c["id"], "scene": c["scene"], "text": c["text"],
                   "file": "vo/%s.wav" % c["id"], "start": round(t, 3),
                   "dur": d, "end": round(t + d, 3)})
        t += d
    words = {"voice": "am_michael", "speed": 1.0, "lang": "en-us",
             "clauses": wc, "total": round(t, 3)}

    story, look = retime.rebuild(cl, words, look0)
    expect(len(look["beats"]) == len(cl), "beat count != clause count")
    expect(55.0 <= story["dur"] <= 60.0, "dur %.2f not 55-60" % story["dur"])
    for b, w in zip(look["beats"], wc):
        expect(abs(b["t0"] - w["start"]) < 1e-6, "beat %s start drift" % w["id"])
        expect(abs(b["t1"] - w["end"]) < 1e-6, "beat %s end drift" % w["id"])
        expect("visual_prompt" in b, "beat missing visual_prompt")

    problems = check.gate(story, look, words)
    expect(problems == [], "gate failed aligned fixture: %s" % problems[:2])

    bad_story = json.loads(json.dumps(story))
    bad_look = json.loads(json.dumps(look))
    bad_story["scenes"][1]["start"] += 0.5
    bad_look["beats"][1]["t0"] += 0.5
    problems = check.gate(bad_story, bad_look, words)
    expect(len(problems) > 0, "gate missed a 0.5 s drift")

    with tempfile.TemporaryDirectory() as td:
        p = Path(td)
        (p / "project.yaml").write_text(
            'id: t\nmodel: ""\nsupport: ""\nscenes:\n'
            '  - shot: wide\n    visual_prompt: "a test beat"\n'
            '    motion: {actor: bullet}\n    text: "one two three four five six seven eight"\n')
        rc = comp.main(p)
        expect(rc == 0, "compile.main returned %s" % rc)
        lk = json.loads((p / "look.json").read_text())
        expect(lk["beats"][0].get("visual_prompt") == "a test beat",
               "compile dropped visual_prompt")
        expect(lk["beats"][0].get("motion") == {"actor": "bullet"},
               "compile dropped motion")

    payload = clauses.split([{"id": "s1", "shot": "wide",
                              "text": "one two three four five six seven eight",
                              "visual_prompt": "a test road",
                              "motion": {"actor": "car", "speed": 0.016}}])[0]
    expect(payload.get("visual_prompt") == "a test road", "clauses dropped visual_prompt")
    expect(payload.get("motion", {}).get("actor") == "car", "clauses dropped motion")
    with tempfile.TemporaryDirectory() as td:
        p = Path(td)
        sc = {"id": "c01", "start": 0.0, "dur": 3.0, "shot": "wide",
              "text": "The red car moves along the quiet road today.",
              "visual_prompt": "a test road"}
        beat = {"t0": 0.0, "t1": 3.0, "rad0": 5.0, "rad1": 5.0}
        lk = {"beats": [beat], "actors": [{"kind": "car", "speed": 0.016,
                                           "loop": True, "path": [[0, 0, 0], [1, 0, 0]]}]}
        (p / "story.json").write_text(json.dumps({"scenes": [sc]}))
        (p / "look.json").write_text(json.dumps(lk))
        with contextlib.redirect_stdout(io.StringIO()):
            expect(facts.main(p) == 0, "facts.main failed")
            expect(textcheck.main(p) == 0, "textcheck rejected a named moving actor")
            row = json.loads((p / "facts.json").read_text())["scenes"][0]
            expect(row.get("visual_prompt") == "a test road", "facts dropped visual_prompt")
            sc["text"] = "The air moves through the quiet room today."
            (p / "story.json").write_text(json.dumps({"scenes": [sc]}))
            expect(textcheck.main(p) == 1, "textcheck allowed an unbound motion word")

    with tempfile.TemporaryDirectory() as td:
        p = Path(td)
        (p / "project.yaml").write_text(
            'id: d\nmodel: ""\nsupport: ""\nscenes:\n'
            '  - shot: wide\n    text: "one two three four five six seven eight"\n')
        old = os.environ.get("DRAFT")
        os.environ["DRAFT"] = "true"
        with contextlib.redirect_stdout(io.StringIO()):
            rc = comp.main(p)
        if old is None:
            os.environ.pop("DRAFT", None)
        else:
            os.environ["DRAFT"] = old
        expect(rc == 0, "draft compile returned %s" % rc)
        lk = json.loads((p / "look.json").read_text())
        st = json.loads((p / "story.json").read_text())
        expect(lk["format"]["width"] == 360 and lk["format"]["height"] == 640,
               "draft size is not 360x640")
        expect(lk["format"]["fps"] == 15, "draft fps is not 15")
        expect(lk.get("draft") is True and lk["quality"]["shadows"] is False,
               "draft flag or fast quality is missing")
        expect(st["size"] == [360, 640] and st.get("draft") is True,
               "story did not carry the draft size")

    cl2 = [{"id": "c01", "scene": "s1", "shot": "wide",
            "text": "one two three four five six seven eight",
            "pose": "crouch", "cues": [{"word": 4, "pose": "shoot",
                                        "action": "shoot"}],
            "camera_cue": {"word": 6, "fov1": 30.0}}]
    wt = [{"word": w, "start": 0.4 * i, "end": 0.4 * (i + 1)}
          for i, w in enumerate(["one", "two", "three", "four", "five",
                                 "six", "seven", "eight"])]
    words2 = {"clauses": [{"id": "c01", "start": 0.0, "end": 3.2, "dur": 3.2,
                           "words": wt}], "total": 3.2}
    parent = {"t0": 0.0, "t1": 3.2, "pivot": "mid", "ease": "smooth",
              "shake": 0, "pose": "crouch", "props": [], "subject": {},
              "camera": {"az0": 1, "az1": 1.2, "rad0": 5, "rad1": 4.8,
                         "dy0": 0.5, "dy1": 0.5, "fov0": 36, "fov1": 36,
                         "shake": 0}}
    lk2 = {"format": {"width": 360, "height": 640, "fps": 15}, "draft": True,
           "runtime": {"name": "fast", "min": 0, "max": 60},
           "props": [], "beats": [parent], "actors": []}
    story2, look2 = retime.rebuild(cl2, words2, lk2)
    b2 = look2["beats"][0]
    expect(b2["pose"] == "crouch", "retime dropped the beat pose")
    expect(len(b2.get("poses") or []) == 2, "retime did not add the pose cue")
    expect(abs(b2["poses"][1]["t"] - 1.2) < 1e-6,
           "pose cue is not on the audio word time")
    expect(abs(b2["camera_cue"]["t"] - 2.0) < 1e-6,
           "camera cue is not on the audio word time")

    problems = check.gate(story2, look2, words2)
    expect(problems == [], "gate failed a valid pose cue: %s" % problems[:2])
    bad_look2 = copy.deepcopy(look2)
    bad_look2["beats"][0]["poses"][1]["t"] += 0.25
    problems = check.gate(story2, bad_look2, words2)
    expect(len(problems) > 0, "gate missed a pose cue off the audio word")

    if fails:
        print("STEP fail selftest " + "; ".join(fails[:3]))
        return 1
    print("STEP ok selftest %d checks" % n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
