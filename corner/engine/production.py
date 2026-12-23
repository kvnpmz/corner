"""Shared production stages invoked through next/run. Episode hooks can add checks."""

from cornerctl.slot_guard import current
import json
from pathlib import Path
import subprocess
import sys

import directed
from directions import require
import sound
import soundstage
import voicebank

HERE = current()
CHECKS = HERE / "checks"


def captions(events, frames):
    path = HERE / "candidate.srt"
    text = path.read_text(encoding="utf-8").strip()
    entries = text.split("\n\n") if text else []
    packets = []
    if events:
        packets = json.loads(
            subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_packets",
                    "-show_entries",
                    "packet=pts_time,duration_time",
                    "-of",
                    "json",
                    path,
                ]
            )
        )["packets"]
    errors = [0]
    previous = 0
    for i, (entry, e, packet) in enumerate(zip(entries, events, packets, strict=True), 1):
        number, _, words = entry.splitlines()
        require(int(number) == i and words == e["text"], e["id"], "caption mismatch")
        a = round(float(packet["pts_time"]) * 48000)
        b = a + round(float(packet["duration_time"]) * 48000)
        require(
            (previous <= a or e.get("overlap")) and 0 <= a < b <= frames * 1600 + 24,
            e["id"],
            "caption clock mismatch",
        )
        errors.extend([abs(a - e["startSample"]), abs(b - e["endSample"])])
        previous = b
    require(max(errors) <= 24, path, "caption packet drift")
    return dict(sha256=sound.digest(path), cues=len(entries), maxErrorSamples=max(errors))


def gates(play):
    import craft

    require(play.events == voicebank.conform(), "events", "reconform locked takes")
    require(len(play.cut) == play.N <= 1800, "edit", "duration or cut count")
    report = captions(play.events, play.N)
    soundstage.verify(play.events, play.N * 1600)
    if hasattr(craft, "check"):
        craft.check(play)
    directed.publish(CHECKS, {"captions.json": directed.encode(report)})
    print("PASS captions, dialogue, float32 stems, exact premix and PCM24", report["cues"])


def clearance(play):
    """Audit every visible figure on every frame, plus the crossings craft.py declares.

    craft.FLOOR or craft.floor(actor, frame, xyz) sets the ground, crossings(frame, people)
    yields (name, mesh, name, mesh) with an optional allowed grip depth, and UNAUDITED maps
    actors to the test covering them.
    """
    import craft
    import mesh_checks

    play.make_cast(reuse_maps=True)
    hook = getattr(craft, "floor", None)
    report = mesh_checks.sweep(play, floor=hook if callable(hook) else getattr(craft, "FLOOR", 0.0),
                               crossings=getattr(craft, "crossings", None),
                               skip=getattr(craft, "UNAUDITED", None))
    record = mesh_checks.summary(report)
    record["direction"] = directed.digest((HERE / directed.RECEIPT).read_bytes())
    directed.publish(CHECKS, {"clearance.json": directed.encode(record)})
    lines = record["findings"]
    if lines:
        for line in lines[:5]:
            print("FAIL clearance", line, flush=True)
        more = f", {len(lines) - 5} more in checks/clearance.json" if len(lines) > 5 else ""
        count = f"{len(lines)} problem" + ("s" if len(lines) > 1 else "")
        raise ValueError(f"clearance found {count}{more}. Fix the meshes, or declare "
                         "FLOOR, floor, crossings or UNAUDITED in craft.py as CONTRACT.md describes")
    print("PASS clearance", record["headline"], flush=True)


def main(mode, *args):
    if mode in ("voices", "approve", "prep", "sidecar"):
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

    if mode == "prep":
        import mix
        try:
            directed.prepared()
            require(directed.read(CHECKS / "captions.json")["sha256"] == sound.digest(HERE / "candidate.srt"),
                    "captions", "refresh caption evidence")
        except (ValueError, KeyError, TypeError, OSError):
            pass
        else:
            print("PASS current preparation")
            return
        directed.main("compile")
        play.data()
        soundstage.Session(play.events, play.N).render(mix)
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
        for name in ("checks", "audio-review", "matched", "performance", "eyes", "sightlines"):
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
        soundstage.listen(movie, play.events, play.N * 1600, dest, candidate=mode == "dialogue")
    elif mode == "screen":
        import screening

        movie = Path(args[0])
        directed.main("candidate", movie)
        # Keep recognition and episode hooks in a separate interpreter from the live EGL scene.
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
        sys.exit(f"FAIL production: {exc}")
