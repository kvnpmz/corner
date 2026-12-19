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
