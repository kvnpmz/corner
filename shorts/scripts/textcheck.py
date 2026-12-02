#!/usr/bin/env python3
"""story.json + look.json + shorts.yaml -> gate: the words must match the frame.

Reads the word rules from shorts.yaml under `words:`. One line out.
Exit 1 means the text says something the renderer cannot show.
"""
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "shorts.yaml").read_text())
W = CFG.get("words") or {}


def die(r):
    print("STEP fail textcheck " + r)
    sys.exit(1)


def toks(text):
    return re.findall(r"[a-z']+", str(text).lower())


def phrases(rule):
    return [w.lower() for w in (rule.get("words") or [])]


def main(proj: Path) -> int:
    sp, lp = proj / "story.json", proj / "look.json"
    if not sp.exists():
        die("no story.json")
    if not lp.exists():
        die("no look.json")
    story = json.loads(sp.read_text())
    look = json.loads(lp.read_text())
    scenes, beats = story.get("scenes") or [], look.get("beats") or []
    if len(scenes) != len(beats):
        die("beats %d != scenes %d" % (len(beats), len(scenes)))

    models = look.get("models") or {}
    v2 = bool(look.get("v2"))
    actor_scene = not models.get("hero") and not models.get("support")
    actor_shots = W.get("actor_shots") or []
    min_w, max_w = int(W.get("min_words", 8)), int(W.get("max_words", 24))
    if str(story.get("runtime") or "") == "test":
        min_w = 3      # 3 short beats, 6-9 s total
    if str(story.get("runtime") or "") == "reference":
        min_w = 1
        max_w = 24
    nouns = W.get("actor_nouns") or {}
    motion = [w.lower() for w in (W.get("motion_words") or [])]
    no_shake = [w.lower() for w in (W.get("forbid_without_shake") or [])]

    span = []
    for a in look.get("actors") or []:
        names = set(nouns.get(a.get("kind")) or [])
        for key in ("id", "kind", "name", "model"):
            if a.get(key):
                names.add(str(a[key]).lower())
        span.append({"kind": a.get("kind"), "loop": a.get("loop") is not False,
                     "names": {w.lower() for w in names}, "actor": a})
    kinds = [s["kind"] for s in span]

    def selected(b):
        motion = b.get("motion") or {}
        target = motion.get("actor")
        if not target or target == "auto":
            return span
        targets = target if isinstance(target, list) else [target]
        return [s for s in span if s["kind"] in targets
                or any(s["actor"].get(k) in targets for k in ("id", "name", "model"))]

    bad = []
    for sc, b in zip(scenes, beats):
        sid = sc["id"]
        t = toks(sc.get("text"))
        words = set(t)
        if t and (len(t) < min_w or len(t) > max_w):
            bad.append("%s has %d words; keep %d to %d" % (sid, len(t), min_w, max_w))
        if actor_scene and actor_shots and not v2 and sc["shot"] not in actor_shots:
            bad.append("%s shot %s is not an actor shot; use %s"
                       % (sid, sc["shot"], ", ".join(actor_shots)))
        for rule in (W.get("forbid_always") or []):
            hit = [w for w in phrases(rule) if w in words]
            if hit:
                bad.append("%s says %r; %s" % (sid, hit[0], rule.get("why", "not shown")))
        if float(b.get("shake") or 0) <= 0:
            hit = [w for w in no_shake if w in words]
            if hit:
                bad.append("%s says %r but this shot has no shake" % (sid, hit[0]))
        t0 = float(sc["start"])
        active = selected(b)
        moving = []
        for s in active:
            m = b.get("motion") or {}
            a = s["actor"]
            speed = float(m.get("speed", a.get("speed") or 0.08))
            if speed > 0 and (s["loop"] or t0 < 1.0 / speed):
                moving.append(s)
        hit = [w for w in motion if w in words]
        if hit:
            named = [s for s in moving if s["names"] & words]
            if not named:
                bad.append("%s says %r but no named actor moves here" % (sid, hit[0]))
        for kind, words_for in nouns.items():
            if kind in kinds:
                continue
            hit = [w for w in words_for if w.lower() in words]
            if hit:
                bad.append("%s names %r but no %s is in the scene" % (sid, hit[0], kind))

    if bad:
        print("STEP fail textcheck " + "; ".join(bad[:3]))
        return 1
    print("STEP ok textcheck %d scenes" % len(scenes))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(main(Path(a[a.index("--project") + 1]).resolve()))
