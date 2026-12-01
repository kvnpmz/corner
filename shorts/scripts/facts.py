#!/usr/bin/env python3
"""story.json + look.json -> facts.json: what each scene can show.

One line out. Agent a reads facts.json and writes words inside these facts.
"""
import json
import sys
from pathlib import Path


def die(r):
    print("STEP fail facts " + r)
    sys.exit(1)


def main(proj: Path) -> int:
    sp, lp = proj / "story.json", proj / "look.json"
    if not sp.exists():
        die("no story.json")
    if not lp.exists():
        die("no look.json")
    story = json.loads(sp.read_text())
    look = json.loads(lp.read_text())
    scenes, beats = story.get("scenes") or [], look.get("beats") or []
    if not scenes:
        die("no scenes")
    if len(scenes) != len(beats):
        die("beats %d != scenes %d" % (len(beats), len(scenes)))

    span = []
    for a in look.get("actors") or []:
        speed = float(a.get("speed") or 0.08)
        loop = a.get("loop") is not False
        stop = 0.0 if loop else (1.0 / speed if speed > 0 else 0.0)
        span.append({"kind": a.get("kind"), "speed": speed, "loop": loop,
                     "stop_t": round(stop, 3)})
    move_end = round(max([s["stop_t"] for s in span] or [0.0]), 3)

    models = look.get("models") or {}
    actor_scene = not models.get("hero") and not models.get("support")
    out = []
    for sc, b in zip(scenes, beats):
        t0 = float(sc["start"])
        moving = any(s["loop"] or t0 < s["stop_t"] for s in span)
        can = []
        if moving:
            can += ["move", "follow", "pass", "near", "pull away"]
        else:
            can += ["stand", "wait", "hold"]
        if float(b.get("shake") or 0) > 0:
            can.append("shake")
        out.append({
            "id": sc["id"],
            "text": sc.get("text", ""),
            "visual_prompt": sc.get("visual_prompt") or b.get("visual_prompt"),
            "shot": sc["shot"],
            "t0": round(t0, 3),
            "t1": round(t0 + float(sc["dur"]), 3),
            "pivot": b.get("pivot"),
            "dist": [round(float(b["rad0"]), 2), round(float(b["rad1"]), 2)],
            "ease": b.get("ease"),
            "shake": round(float(b.get("shake") or 0), 2),
            "actors": [s["kind"] for s in span],
            "moving": moving,
            "can": can,
        })

    (proj / "facts.json").write_text(json.dumps({
        "id": story.get("id"), "dur": story.get("dur"),
        "actor_scene": actor_scene, "move_end": move_end,
        "actors": span, "scenes": out}, indent=1))
    print("STEP ok facts %d scenes, motion ends %.1f s" % (len(out), move_end))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(main(Path(a[a.index("--project") + 1]).resolve()))
