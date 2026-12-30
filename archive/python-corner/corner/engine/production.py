"""Shared production stages run from the episode's own run script. Episode hooks can add checks."""

from cornerctl.slot_guard import current
from itertools import chain
import json
import os
from pathlib import Path
import re
import subprocess
import sys

import business
import directed
from directions import require
from film_length import check_length
import sound
import soundstage
import subtitles
import voicebank

HERE = current()
CHECKS = HERE / "checks"


def captions(events, frames):
    """candidate.srt must hold the approved words, each line at its own time, on whole frames."""
    path = HERE / "candidate.srt"
    cues = subtitles.read(path.read_text(encoding="utf-8"))
    left = {e["id"]: e["text"].split() for e in events}
    shown = {}
    for cue in cues:
        words = cue["text"].split()
        line = next((e for e in events if e["start"] <= cue["start"] < e["end"]
                     and left[e["id"]][: len(words)] == words), None)
        require(line, repr(cue["text"]), "this subtitle matches no approved line at its time, run corner build N prep")
        require(line["id"] in shown or cue["start"] == line["start"], line["id"], "the subtitle starts late, run corner build N prep")
        del left[line["id"]][: len(words)]
        shown[line["id"]] = cue["end"]
    for e in events:
        require(not left[e["id"]] and e["end"] - 1 <= shown[e["id"]] <= frames, e["id"],
                "incomplete subtitle, run corner build N prep")
    probe = ["ffprobe", "-v", "error", "-show_packets", "-show_entries", "packet=pts_time,duration_time", "-of", "json"]
    packets = json.loads(subprocess.check_output([*probe, path]))["packets"] if cues else []
    errors = [0]
    for cue, packet in zip(cues, packets, strict=True):
        start = float(packet["pts_time"])
        errors += [abs(start * 30 - cue["start"]), abs((start + float(packet["duration_time"])) * 30 - cue["end"])]
    require(max(errors) < 0.05, path, "a player would show these subtitles on other frames")
    return dict(sha256=sound.digest(path), cues=len(cues), maxErrorFrames=round(max(errors), 4))


def story(play):
    """What the film itself demands of its scene. It needs neither sound nor a movie."""
    import craft

    if hasattr(craft, "check"):
        craft.check(play)
    missed = business.check(play)
    require(not missed, "hands and feet", "; ".join(missed))


def gates(play):
    check_length(play.N)
    require(len(play.cut) == play.N, "edit", "cut count disagrees with the film length")
    require(play.events == voicebank.conform(), "events", "reconform locked takes")
    report = captions(play.events, play.N)
    soundstage.isolated(play.events, soundstage.verify(play.events, play.N * 1600))
    story(play)
    directed.publish(CHECKS, {"captions.json": directed.encode(report)})
    print("PASS subtitles, dialogue, float32 stems, exact premix and PCM24", report["cues"])


def unexplained(report, reasons):
    """People on screen whom nothing measured, unless craft.py says why or names a test that runs."""
    lines = []
    for who in sorted(report["visible"].keys() & report["skipped"].keys()):
        if who not in reasons:
            lines.append(f"{who} is on screen and nothing measures their feet and seams. Name the test that does in "
                         "craft.UNAUDITED, or say there why none is needed.")
        lines += [f"craft.UNAUDITED leaves {who} to {name}, and there is no {name}.py beside craft.py."
                  for name in re.findall(r"\btest_\w+", str(reasons.get(who, ""))) if not (HERE / f"{name}.py").is_file()]
    return lines


def survey(play, frames=None):
    """(report, warnings) for every visible figure on these frames, or on all, plus the crossings craft.py declares.

    craft.FLOOR or craft.floor(actor, frame, xyz) sets the ground, crossings(frame, people)
    yields (name, mesh, name, mesh) with an optional allowed grip depth, and UNAUDITED maps
    actors to the test covering them, or to the reason why none is needed.
    """
    import craft
    import mesh_checks

    play.make_cast(reuse_maps=True)
    hook, reasons = getattr(craft, "floor", None), getattr(craft, "UNAUDITED", None) or {}
    pairs = [found for found in (getattr(craft, "crossings", None), business.used(play) and business.crossings) if found]
    report = mesh_checks.sweep(play, frames, floor=hook if callable(hook) else getattr(craft, "FLOOR", 0.0),
                               crossings=(lambda f, people: chain.from_iterable(found(f, people) for found in pairs)) if pairs else None,
                               skip=reasons)
    return report, unexplained(report, reasons) + business.unchecked(play)


def clearance(play):
    """Audit the whole film and record what was found."""
    import mesh_checks

    prior = os.getenv("CORNER_REUSE_CLEARANCE")
    path = CHECKS / "clearance.json"
    if prior and not os.getenv("CORNER_FRESH") and sound.digest(path) == prior:
        import craft
        record = directed.read(path)
        warnings = unexplained(record, getattr(craft, "UNAUDITED", None) or {}) + business.unchecked(play)
        print("REUSE clearance", flush=True)
    else:
        report, warnings = survey(play)
        record = mesh_checks.summary(report)
    record["direction"] = directed.digest((HERE / directed.RECEIPT).read_bytes())
    directed.publish(CHECKS, {"clearance.json": directed.encode(record)})
    for line in warnings:
        print("WARN", line, flush=True)
    cases = record["cases"]
    if cases:
        for case in cases[:5]:
            print("FAIL clearance", case["text"], flush=True)
        more = f", {len(cases) - 5} more in checks/clearance.json" if len(cases) > 5 else ""
        count = f"{len(cases)} problem" + ("s" if len(cases) > 1 else "")
        raise ValueError(f"clearance found {count}{more}. Fix the meshes, or declare "
                         "FLOOR, floor, crossings or UNAUDITED in craft.py as DIRECTING.md describes")
    print("PASS clearance", record["headline"], flush=True)


def main(mode, *args):
    if mode in ("voices", "approve", "prep", "preview-prep", "sidecar"):
        from render_cut import writable

        writable()
    CHECKS.mkdir(exist_ok=True)
    if mode == "voices":
        import roster

        require(roster.order, "actors", "name the cast in cues.json")
        voicebank.audition()
        return
    if mode == "approve":
        voicebank.conform(True)
        return
    import play

    if mode in ("prep", "preview-prep"):
        import mix
        try:
            data = directed.prepared()
            require(directed.read(CHECKS / "captions.json")["sha256"] == sound.digest(HERE / "candidate.srt"),
                    "captions", "refresh caption evidence")
        except (ValueError, KeyError, TypeError, OSError):
            pass
        else:
            if mode == "prep":
                soundstage.precheck(data["performance"], data["shots"]["frames"])
            print("PASS current preparation")
            return
        directed.main("compile")
        play.data()
        soundstage.Session(play.events, play.N).render(mix)
        if mode == "prep":
            soundstage.precheck(play.events, play.N)
        gates(play)
        if (HERE / "gates.py").exists():
            subprocess.run(["sh", HERE / "run", HERE / "gates.py"], check=True)
        directed.verify()
        directed.main("mixed")
        return
    directed.prepared()
    play.data()
    if mode == "sidecar":
        movie = HERE / "candidate.mp4"
        directed.main("candidate", movie)
        sha = sound.digest(movie)
        for name in ("checks", "audio-review", "matched", "performance", "eyes", "sightlines", "subtitles"):
            require(directed.read(CHECKS / (name + ".json"))["sha256"] == sha, name, "stale review")
        writable()
        directed.publish(HERE, {"candidate.sha256": subprocess.check_output(["sha256sum", movie])})
        subprocess.run(["sha256sum", "-c", HERE / "candidate.sha256"], check=True)
    elif mode == "gates":
        clearance(play)
        gates(play)
    elif mode == "models":
        import pose_checks

        pose_checks.models(play)
    elif mode in ("listen", "dialogue"):
        movie = Path(args[0])
        dest = CHECKS if mode == "dialogue" else movie.parent / "checks"
        soundstage.listen(movie, play.events, play.N * 1600, dest)
    elif mode == "screen":
        import screening

        movie = Path(args[0])
        directed.main("candidate", movie)
        cmd = ["sh", HERE / "run", "engine/production.py", "dialogue", movie]
        with subprocess.Popen(cmd) as listener:
            screening.review(play, movie, soundstage.decode(movie, play.N * 1600))
        require(listener.returncode == 0, movie, "decoded speech review failed")
        directed.main("candidate", movie)
    else:
        raise ValueError(f"unknown production mode {mode}")


if __name__ == "__main__":
    try:
        main(*sys.argv[1:])
    except (ValueError, KeyError, OSError, ImportError, subprocess.CalledProcessError) as exc:
        sys.exit(f"FAIL production: {directed.explain(exc)}")
