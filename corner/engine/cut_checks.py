"""Check mouth visibility and changes inside shots alongside the first build checks."""
import os
import sys
import time

from cornerctl.previews import motion_frames
import directed
import movie
import screening
import stillness
import subtitles

LAST = directed.HERE / "work/last-picture.json"


def fingerprint(data, receipt, track):
    """Compare absolute frames. Changed staging, sets or other shared inputs can affect every shot."""
    board, animation = data["shots"], data["animation"]
    local = {str(directed.HERE / name) for name in (
        "cues.json", "mix.py", "SCRIPT.md", "checks/night/options.json", "take-decisions.json")}
    inputs = {k: v for k, v in receipt["inputs"].items() if k not in local and not k.startswith("audio/music/")}
    common = directed.digest(directed.encode([inputs, receipt["tooling"], animation["columns"],
                                             board.get("stage"), board.get("moments")]))
    shots = {}
    for shot in board["shots"]:
        a, b = shot["start"], shot["end"]
        rows = [{k: v[a:b] for k, v in animation[field].items()} for field in ("actors", "silent")]
        masks = [(c["start"], c["end"], c["box"]) for c in track.cues if a < c["end"] and c["start"] < b]
        beats = {k: v for k, v in data.get("beats", {}).items() if a < v["end"] and v["start"] < b}
        shots[shot["id"]] = directed.digest(directed.encode([shot, data["cameras"]["frames"][a:b], rows, masks, beats]))
    return dict(common=common, shots=shots)


def changed(previous, now):
    """Scan visibly edited shots first when a change to shared code also calls for a wider scan."""
    if not previous:
        return []
    edits, others = [], []
    for key, value in now["shots"].items():
        (others if previous["shots"].get(key) == value else edits).append(key)
    return edits + (others if previous["common"] != now["common"] else [])


def plan(data):
    """The last passing picture survives a subsequent failed render, even in the same mode."""
    try:
        previous = directed.read(LAST)
        if not isinstance(previous["shots"], dict) or not previous["common"]:
            raise ValueError("invalid picture history")
    except (OSError, ValueError, KeyError, TypeError):
        previous = None
    receipt = directed.HERE / directed.RECEIPT
    direction = directed.sound.digest(receipt)
    if previous and previous.get("direction") == direction and not os.getenv("CORNER_FRESH"):
        return previous, None
    now = fingerprint(data, directed.read(receipt), subtitles.load(directed.HERE))
    now["direction"] = direction
    if previous is None:
        # A passing workprint from an older engine has no per-shot history.
        try:
            checks = directed.read(screening.EARLY / "checks/checks.json")
            if checks["status"] == checks["full_decode"] == "pass":
                return now, list(now["shots"])
        except (OSError, ValueError, KeyError, TypeError):
            pass
    return now, changed(previous, now)


def remember(now, dest, path):
    """Advance only after the exact new movie passed decoding, even if a later check failed."""
    try:
        render = directed.read(dest / "render.json")
        reports = dest if path.name == "candidate.mp4" else dest / "checks"
        checks = directed.read(reports / "checks.json")
        if (render["direction"] == now["direction"] and checks["status"] == checks["full_decode"] == "pass"
                and checks["sha256"] == render["movie"] == directed.sound.digest(path)):
            directed.publish(LAST.parent, {LAST.name: directed.encode(now)})
    except (OSError, ValueError, KeyError, TypeError):
        # No usable check report after an interrupted review.
        return


def jumps(play, track, shots):
    """One small stage for all changed shots, including shots longer than a rehearsal sheet."""
    by_id = {s["id"]: s for s in play.shots}
    frames = [f for key in shots for f in range(by_id[key]["start"], by_id[key]["end"])]
    if not frames:
        return
    cuts = {s["start"] for s in play.shots}
    with movie.studio(play, frames, 360, 0) as (_, images, _):
        pictures = ((f, movie.picture(im)) for f, im in images)
        jump = []
        for f, _, delta in motion_frames(pictures, track, cuts):
            if jump and (delta is None or delta <= stillness.JUMP):
                break
            if delta is not None and delta > stillness.JUMP:
                jump.append(f)
        if jump:
            key = play.cut[jump[0]]["id"]
            raise ValueError(f"large_changes {key}: the picture jumps inside the shot, "
                             f"frames {jump[0]} to {jump[-1]}. See corner direct "
                             f"{directed.HERE.name[4:]} rehearse {key} --motion")


def run(shots):
    import craft
    import play

    play.data()
    track = subtitles.load(directed.HERE)
    start = time.monotonic()
    screening.check_mouths(play, craft, track)
    print(f"PASS mouth counts {time.monotonic() - start:.2f}s", flush=True)
    if shots:
        start = time.monotonic()
        jumps(play, track, shots)
        print(f"PASS motion {len(shots)} shots {time.monotonic() - start:.2f}s", flush=True)


if __name__ == "__main__":
    try:
        run(sys.argv[1:])
    except (ValueError, OSError, KeyError) as exc:
        sys.exit(f"FAIL early cut: {exc}")
