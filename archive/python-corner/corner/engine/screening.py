"""One full RGB pass for edit, performance, eye, live-reference and workprint evidence."""

from cornerctl.slot_guard import current
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache, partial
from itertools import chain, groupby
from pathlib import Path
import subprocess as sp
import tempfile

import numpy as np
from PIL import Image

from acting import sights
import business
import directed
import encode
from directions import read, require
import movie as films
import sound
import stillness
import subtitles

CHECKS = (current() / "checks")
EARLY = (current() / "work/early/night")
WRITTEN, CLEAR, STRANGE = 120, 60, 12
SMALL = 5
WRITERS = 4


def decode(movie, width, count):
    height = width * 16 // 9
    size = width * height * 3
    args = [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-threads",
        "3",
        "-filter_threads",
        "2",
        "-i",
        movie,
        "-map",
        "0:v:0",
        "-vf",
        f"scale={width}:{height}",
        "-fps_mode",
        "passthrough",
        "-pix_fmt",
        "rgb24",
        "-threads",
        "1",
        "-f",
        "rawvideo",
        "-",
    ]
    with sp.Popen(args, stdout=sp.PIPE) as proc:
        try:
            for f in range(count):
                data = proc.stdout.read(size)
                require(len(data) == size, f, "short RGB decode")
                yield f, Image.frombytes("RGB", (width, height), data)
            require(not proc.stdout.read(1) and proc.wait() == 0, movie, "extra frames or decode error")
        finally:
            if proc.poll() is None:
                proc.kill()


def project(lens, point):
    import look

    x, y, z, w = look.view(*lens, 9 / 16)[0] @ np.r_[point, 1.0]
    require(w > 0 and abs(z / w) < 1 and abs(x / w) < 1 and abs(y / w) < 1, point, "face outside view")
    return np.rint([(1 + x / w) * 360, (1 - y / w) * 640]).astype(int)


@lru_cache
def eye(key):
    import registry
    from ensemble.bones import CAST

    head = getattr(registry.lookup(key), "DESIGN", {}).get("head")
    require(head, key, "supply craft.landmarks for custom faces")
    with np.load(CAST / head) as rig:
        return rig["eye"]


def landmarks(k, f, pose):
    """Where one actor's eyes, gaze, mouth and blink are in the world, for the checks of shot k."""
    from model import rx, ry

    e = eye(k)
    head = pose["R"]["head"]
    centre = pose["H"] + head @ (1.055 * (e * [0, 1, 1] + [0, -0.0014, 0.0001]))
    return dict(
        centre=centre,
        ray=head @ ry(pose["gaze"]) @ rx(-pose["look"])[:, 2],
        eyes=[centre + head @ [s * 1.052 * e[0] * 1.055, 0, 0.015] for s in (-1, 1)],
        mouth=pose["H"] + head @ [0, -0.076, 0.101],
        talk=pose["talk"],
        blink=pose["blink"],
    )


def sightline(face, target):
    v = target - face["centre"]
    ray = face["ray"]
    cosine = ray @ v / (np.linalg.norm(v) * np.linalg.norm(ray))
    require(np.isfinite(cosine), "sightline", "invalid target or ray")
    return float(np.degrees(np.arccos(np.clip(cosine, -1, 1))))


def sockets(lens, face):
    """The box around each eye in the full picture."""
    spots = (project(lens, point) for point in face["eyes"])
    return [(int(x) - 40, int(y) - 22, int(x) + 40, int(y) + 22) for x, y in spots]


def eyes(im, lens, face):
    patch = Image.new("RGB", (160, 44))
    for i, box in enumerate(sockets(lens, face)):
        patch.paste(im.crop(box), (80 * i, 0))
    r, g, b = np.asarray(patch, float).transpose(2, 0, 1)
    red = (r > 120) & (r - g > 65) & (b > g - 14) & (b > 55)
    vivid = red & (r - np.maximum(g, b) > 90)
    blue = (b > 85) & (b > r + 12) & (b > g + 5)
    return patch, [
        face["blink"],
        int(red.sum()),
        int(blue.sum()),
        float(np.std(g)),
        *(int(side.sum()) for side in np.hsplit(vivid, 2)),
    ]


def eye_stats(samples, craft, *, complete=True):
    summary = {}
    for key, rows in samples.items():
        opened = np.array([r[2:] for r in rows if r[1] < 0.15])
        minimum = 1 if hasattr(craft, "check_eyes") else 6
        require(len(opened) >= minimum and np.isfinite(opened).all(), key, "insufficient open-eye coverage")
        red, blue, contrast, left, right = np.median(opened, axis=0).tolist()
        if key in getattr(craft, "CONTRAST", ()):
            require(contrast > 20 and np.percentile(opened[:, 2], 10) > 16, key, "low eye contrast")
        if key in getattr(craft, "BLUE", ()):
            require(blue > 4, key, "lost iris colour")
        if hasattr(craft, "check_eyes"):
            craft.check_eyes(key, opened)
        else:
            require(red > 2 and min(left, right) > 15, key, "check series colour in each eye")
        summary[key] = dict(
            openFrames=len(opened),
            redMedian=red,
            blueMedian=blue,
            greenContrast=contrast,
            redPerEye=[left, right],
        )
    require(
        not complete or set(getattr(craft, "CONTRAST", ())) | set(getattr(craft, "BLUE", ())) <= summary.keys(),
        "eyes",
        "missing required shots",
    )
    return summary


def panel(images, path, width, height, cols=10):
    if images:
        grid = Image.new("RGB", (cols * width, height * ((len(images) + cols - 1) // cols)))
        for i, im in enumerate(images):
            grid.paste(im, (i % cols * width, i // cols * height))
        grid.save(path, quality=96)


def workprint(play):
    """The checked early cut, its length, and the moments to set beside the finished movie."""
    path = EARLY / "workprint.mp4"
    data = read(EARLY / "checks/checks.json")
    require(
        data["sha256"] == sound.digest(path) and data["status"] == "pass" and data["full_decode"] == "pass",
        path,
        "restore checked early cut",
    )
    n = min(play.N, data["frames"])
    return path, data["frames"], {int(i) for i in np.linspace(0, n - 1, 8)}


def beside(im):
    return im.resize((270, 480))


def aimed(play, face, target, f):
    """The point someone looks at: another actor's eyes, a prop, a mark, a part of any of them, or a point in space."""
    if not isinstance(target, str):
        return np.asarray(target)
    stage = getattr(play, "B", {}).get("stage", {})
    if "." in target or target in stage.get("props", ()) or target in stage.get("marks", ()):
        return business.crew().spot(target, f)[0]
    return face(target, f)["centre"]


def aims(play, craft, face):
    """Measure each declared eyeline frame and sampled, visible frames of eligible looks."""
    hidden = getattr(craft, "HIDDEN", {})
    looks = ((actor, to, [f for f in frames if play.cut[f]["id"] not in hidden and shown(play.lenses[f], face(actor, f)["centre"])], limit)
             for actor, to, frames, limit in sights(play))
    for actor, target, frames, limit in chain(getattr(craft, "SIGHTS", ()), (row for row in looks if row[2])):
        require(len(frames), actor, "missing gaze frames")
        for f in frames:
            require(0 <= f < play.N, f, "sightline outside film")
            a = face(actor, f)
            b = aimed(play, face, target, f)
            yield dict(frame=f, actor=actor, at=target if isinstance(target, str) else "a fixed point", limit=limit,
                       angle=sightline(a, b), eye=a["centre"].tolist(), target=b.tolist())


def sightlines(play, craft, face):
    sights = []
    for sight in aims(play, craft, face):
        require(sight["angle"] < sight["limit"], f"frame {sight['frame']}",
                f"{sight['actor']} looks past {sight['at']}, sightline error {sight['angle']:.2f} degrees, "
                f"limit {sight['limit']}")
        sights.append(sight)
    return sights


def acting(lens, face):
    """The box of a face from the eyes to the lips, or None when that part is out of the picture."""
    try:
        points = np.array([project(lens, point) for point in (*face["eyes"], face["mouth"])])
    except ValueError:
        return None
    edge = 0.15 * np.linalg.norm(points[:2].mean(0) - points[2])
    return *(points.min(0) - edge), *(points.max(0) + edge)


def covered(play, track, face, hidden):
    """Subtitles over a visible face, with a place in the same shot that keeps every face free."""
    rows = []
    low, high = (subtitles.PLACES[name] for name in ("low", "high"))
    names = {high: '"high"', low: '"low"'}
    for shot in play.shots:
        texts = [c for c in track.cues if c["shot"] == shot["id"]]
        seen = []
        for cue in texts:
            for f in sorted({*range(cue["start"], cue["end"], 6), cue["end"] - 1}):
                for k in [] if play.cut[f]["id"] in hidden else play.cut[f]["visible"]:
                    try:
                        box = acting(play.lenses[f], face(k, f))
                    except (ValueError, KeyError):
                        continue
                    if box:
                        seen.append((cue, f, k, box))
        hits = [(cue, f, k) for cue, f, k, box in seen if subtitles.touches(cue["box"], box)]
        if not hits:
            continue
        now = shot.get("subtitles", low)
        free = [bottom for bottom in {high, *range(subtitles.SAFE[0] + 2 * subtitles.LEADING, subtitles.SAFE[1] + 1, 20)}
                if not any(subtitles.touches(subtitles.settled(cue["text"], bottom), box) for cue, _, _, box in seen)]
        best = min(free, key=lambda b: (abs(b - now) > 40, b != high, abs(b - now), b), default=None)
        rows.append(dict(shot=shot["id"], actor=hits[0][2], line=" ".join(hits[0][0]["text"].split()),
                         frame=hits[0][1], place=best and names.get(best, str(best))))
    return rows


def faces(play, craft):
    """The face of an actor on a frame, from the episode's own landmarks when it has them."""
    @lru_cache(24)
    def face(k, f):
        return getattr(craft, "landmarks", landmarks)(k, f, play.pose(k, f))

    return face


def shown(lens, *points):
    """Whether the picture shows all of these points."""
    try:
        for point in points:
            project(lens, point)
    except ValueError:
        return False
    return True


def opened(play, craft, shot):
    """Frames of a shot that show its main actor's open eyes. Every eye and speaking mouth must be in view."""
    face = faces(play, craft)
    key, cast = shot["id"], shot["visible"]
    principal = getattr(craft, "PRINCIPAL", {}).get(key, cast[0] if len(cast) == 1 else None)
    if principal:
        require(principal in cast, key, "principal not visible")
    found, lost = [], {}
    for f in range(shot["start"], shot["end"]):
        lens = play.lenses[f]
        if principal:
            a = face(principal, f)
            if not shown(lens, *a["eyes"]):
                lost.setdefault(f"{principal}'s eyes", []).append(f)
            elif a["blink"] < 0.15:
                found.append(f)
        for event in play.events:
            k = event["speaker"]
            if k in cast and event["start"] <= f < event["end"] and not shown(lens, face(k, f)["mouth"]):
                lost.setdefault(f"{k}'s mouth in {event['id']}", []).append(f)
    require(not lost, key, "; ".join(f"{what} outside the picture on frames {on[0]} to {on[-1]}" for what, on in lost.items()))
    if principal:
        require(len(found) >= (1 if hasattr(craft, "check_eyes") else 6), key, "insufficient open-eye coverage")
        found = [found[i] for i in np.linspace(0, len(found) - 1, min(9, len(found)), dtype=int)]
    return principal, found


def eye_samples(play, craft, track, owner, draw, *, flagged_only=False):
    """Check selected open eyes through the delivery codec. Hold one shot, never a whole reel.

    The automatic check uses the pictures already drawn by models. Rehearsals can request
    an encode even after the live colour has improved. Neither replaces the full screen.
    """
    face = faces(play, craft)
    results, frames = {}, []

    def problem(key, rows):
        try:
            eye_stats({key: rows}, craft, complete=False)
        except (ValueError, AssertionError) as exc:
            return str(exc).removeprefix(f"{key}: ") or "check eye colour"

    def ordered():
        for expected, (f, image) in zip(owner, draw(list(owner)), strict=True):
            require(f == expected, "eyes", f"received frame {f}, expected {expected}")
            yield f, image

    def pictures():
        for (key, who), group in groupby(ordered(), lambda pair: owner[pair[0]]):
            images = [(f, films.picture(image)) for f, image in group]
            raw = [[f, *eyes(im, play.lenses[f], face(who, f))[1]] for f, im in images]
            reason = problem(key, raw)
            if flagged_only and not reason:
                continue
            results[key] = dict(shot=key, actor=who, raw=reason, frames=[], covered=[])
            for f, image in images:
                frames.append(f)
                yield track.burn(image, f)

    images = pictures()
    first = next(images, None)
    if first is None:
        return []
    rows = {key: [] for key, _ in owner.values()}
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "eyes.mp4"
        encode.sample(chain([first], images), path)
        for i, image in decode(path, 720, len(frames)):
            f = frames[i]
            key, who = owner[f]
            lens, actor = play.lenses[f], face(who, f)
            if any(track.covers(f, box) for box in sockets(lens, actor)):
                results[key]["covered"].append(f)
                continue
            results[key]["frames"].append(f)
            rows[key].append([f, *eyes(image, lens, actor)[1]])
    for key, result in results.items():
        sample = rows[key]
        result["warning"] = problem(key, sample)
        if result["covered"] and len(sample) < 6 and not result["warning"]:
            result["warning"] = "fewer than six sampled frames clear of subtitles"
        result["redPerEye"] = np.median([row[-2:] for row in sample], axis=0).tolist() if sample else None
    return list(results.values())


def early(play, craft, track, draw):
    """Exact geometry, plus a small advisory sample at delivery resolution.

    draw(frames) yields (frame, picture) for the sample. It runs last, and also when nothing is sampled.
    """
    hidden = getattr(craft, "HIDDEN", {})
    stills = f"See corner direct {CHECKS.parent.name.removeprefix('part')} rehearse"
    shots = [s for s in play.shots if s["id"] not in hidden]
    answers = films.apart([partial(sightlines, play, craft, faces(play, craft)),
                           partial(covered, play, track, faces(play, craft), hidden),
                           *(partial(opened, play, craft, s) for s in shots)])
    next(answers)
    warnings = []

    def warn(message):
        print("WARN", message, flush=True)
        warnings.append(message)

    for row in next(answers):
        cure = (f'Put "subtitles": {row["place"]} on that shot in cues.json.' if row["place"]
                else "No height is free of faces in that shot.")
        warn(f"a subtitle covers {row['actor']}'s face in {row['shot']}. {cure} {stills} {row['frame']}")
    owner = {f: (shot["id"], who) for shot, (who, frames) in zip(shots, answers) if who for f in frames}
    samples = eye_samples(play, craft, track, owner, draw, flagged_only=True)
    for row in sorted(samples, key=lambda r: not r["warning"]):
        frames = sorted(row["frames"] + row["covered"])
        some = ",".join(str(frames[i]) for i in sorted({0, len(frames) // 2, len(frames) - 1}))
        who, key = row["actor"], row["shot"]
        reason = f'encoded risk, {row["warning"]}' if row["warning"] else f'live only ({row["raw"]}), encoded sample clear'
        warn(f"{who}'s eyes in {key}: {reason}, red L/R {row['redPerEye']}. {stills} {some}")
    return warnings


def repeated(checks, most=24):
    """Exact repeats outside the still runs, thinned evenly when there are many."""
    loose = [f for f in checks["duplicate_frames"] if not any(a < f < b for a, b in checks["still_ranges"])]
    return loose if len(loose) <= most else [loose[int(i)] for i in np.linspace(0, len(loose) - 1, most)]


def moving(play, track, still, seen, fresh):
    """Fail where fresh renders move and the finished movie does not. A declared hold excuses nothing here."""
    rows = []
    for a, b in still:
        frames = stillness.moments(a, b)
        text = {f: track.hidden(a, *fresh[a].shape) | track.hidden(f, *fresh[a].shape) for f in frames}
        for f in frames[1:]:
            missed = stillness.lost((fresh[a], fresh[f]), (seen[a], seen[f]), text[f])
            require(missed is None, f"frames {a} to {f}",
                    f"the scene moves in shot {play.cut[a]['id']} and the movie stands still, render it again")
        scene = max(float(stillness.change(fresh[a], fresh[f], text[f]).max()) for f in frames)
        rows.append(dict(shot=play.cut[a]["id"], start=a, end=b, compared=frames, sceneChange=round(scene, 2)))
    return rows


def lettering(track, f, image, report):
    """Every subtitle must be readable on each of its frames, and gone on the frames beside them."""
    active = track.at(f)
    for i, cue in enumerate(track.cues):
        if not cue["start"] - 1 <= f <= cue["end"]:
            continue
        contrast = track.contrast(image, cue)
        if cue in active:
            require(contrast >= WRITTEN, f"frame {f}", f"the movie does not show the subtitle {cue['text']!r}")
            report[i] = min(contrast, report.get(i, 255.0))
        elif not any(subtitles.touches(cue["box"], other["box"]) for other in active):
            require(contrast <= CLEAR, f"frame {f}", f"the subtitle {cue['text']!r} is still in the movie")


def drawn(f, image, live):
    """Refuse a mark that the scene and its subtitles do not draw, however small it is."""
    delta = stillness.change(stillness.luma(image), stillness.luma(live))
    worst = float(delta.max())
    if worst >= STRANGE:
        row, column = np.unravel_index(int(delta.argmax()), delta.shape)
        raise ValueError(f"frame {f}: the movie shows something near x {column * 40 + 20}, y {row * 40 + 20} "
                         "that the scene does not draw")
    return worst


MOUTH_MIN = 8


class Mouths:
    """The same visible samples before drawing and on the decoded movie."""

    def __init__(self, play, craft, track):
        self.play, self.track = play, track
        self.face = faces(play, craft)
        hidden = getattr(craft, "HIDDEN", {})
        self.shots, self.obscured = {}, set()
        self.lines = {}
        self.frames = [[] for _ in range(play.N)]
        self.count = {e["id"]: 0 for e in play.events}
        for e in play.events:
            key, actor = e["id"], e["speaker"]
            for f in range(e["start"], e["end"]):
                shot = play.cut[f]
                if shot["id"] not in hidden and actor in shot["visible"]:
                    self.shots.setdefault(key, set()).add(shot["id"])
                    self.lines.setdefault(key, []).append((f, actor))
                    self.frames[f].append((key, actor))

    def sample(self, key, actor, f):
        a = self.face(actor, f)
        try:
            x, y = project(self.play.lenses[f], a["mouth"])
        except ValueError as exc:
            raise ValueError(f"{key}: mouth in {self.play.cut[f]['id']} at frame {f}: {exc}") from exc
        w = 62 if len(self.play.cut[f]["visible"]) == 2 else 66
        box = int(x) - w, int(y) - w // 2, int(x) + w, int(y) + w // 2
        if self.track.covers(f, box):
            self.obscured.add(key)
            return None
        self.count[key] += 1
        return key, box, a["talk"]

    def at(self, f):
        for key, actor in self.frames[f]:
            if row := self.sample(key, actor, f):
                yield row

    def covered(self):
        return {key for key in self.obscured if self.count[key] < MOUTH_MIN}

    def measured(self):
        return sorted(self.shots.keys() - self.covered())

    def check_length(self, key):
        shots = ", ".join(sorted(self.shots[key]))
        n = self.count[key]
        require(n >= MOUTH_MIN, key, f"mouth in {shots} visible for {n} frame{'s' if n != 1 else ''}, need {MOUTH_MIN}")


def check_mouths(play, craft, track):
    """Stop counting each line once it qualifies. Check the shortest appearances first."""
    if hasattr(craft, "check_mouth"):
        return
    samples = Mouths(play, craft, track)
    for key, frames in sorted(samples.lines.items(), key=lambda item: len(item[1])):
        for f, actor in frames:
            samples.sample(key, actor, f)
            if samples.count[key] >= MOUTH_MIN:
                break
        if key not in samples.covered():
            samples.check_length(key)


def review(play, movie, audio):
    import craft

    sha = sound.digest(movie)
    render, checks = (read(CHECKS / name) for name in ("render.json", "checks.json"))
    require(
        sha == render["movie"] == checks["sha256"]
        and checks["status"] == "pass"
        and checks["full_decode"] == "pass"
        and checks["frames"] == play.N
        and render["msaa"] == 4
        and render["width"] == render["internalWidth"] == 720
        and render["preset"] == "fast",
        movie,
        "restore a checked full-size render",
    )
    draft, length, compared = workprint(play)
    fast = checks["noncut_extrema_frame_value"]["motion"][1][0]
    edges = {f for s in play.shots for f in (s["start"], s["end"] - 1)}
    still = [*checks["still_ranges"], *([f - 1, f + 1] for f in repeated(checks))]
    probes = {f for a, b in still for f in stillness.moments(a, b)}
    refs = {0, play.N - 1, fast, *(s["start"] for s in play.shots), *getattr(craft, "MATCH", ()), *probes}
    hidden = getattr(craft, "HIDDEN", {})
    principals = getattr(craft, "PRINCIPAL", {})
    ids = {s["id"] for s in play.shots}
    require(
        hidden.keys() | principals.keys() <= ids and all(str(v).strip() for v in hidden.values()),
        "shots",
        "identify hidden faces and give reasons",
    )
    traces = {e["id"]: [] for e in play.events}
    track, letters, behind = subtitles.load(current()), {}, set()
    matched, samples, seen, fresh, watched = {}, {}, {}, {}, {}
    mouths, pairs, comparison = [], [], []
    rms = np.sqrt((audio.mean(1).astype(float).reshape(-1, 1600) ** 2).mean(1))
    detail = (current() / "work/detail")
    detail.mkdir(parents=True, exist_ok=True)
    play.make_cast(reuse_maps=True)
    play.stage(720, 4)
    speech = Mouths(play, craft, track)
    face = speech.face
    sights = sightlines(play, craft, face)
    writers = ThreadPoolExecutor(WRITERS)
    before = writers.submit(lambda: [beside(im) for f, im in decode(draft, 360, length) if f in compared])
    written = []
    for f, im in decode(movie, 720, play.N):
        s, lens = play.cut[f], play.lenses[f]
        key = s["id"]
        if f == s["start"]:
            sequence = []
        sequence.append(im.reduce(SMALL))
        if f == s["end"] - 1:
            written.append(writers.submit(panel, sequence, CHECKS / f"sequence-{key}.jpg", 144, 256))
        if f in compared:
            comparison.append(beside(im))
        if f in refs or f in edges or abs(f - fast) <= 1:
            written.append(writers.submit(im.save, detail / f"full_{f:04}.png", compress_level=1))
        lettering(track, f, im, letters)
        if f in refs:
            live = play.render(f)
            if f in probes:
                seen[f], fresh[f] = stillness.luma(im), stillness.luma(live)
            live = track.burn(live, f)
            delta = np.abs(np.asarray(im, float) - np.asarray(live))
            matched[f] = dict(meanRGB=float(delta.mean()), p99=float(np.percentile(delta, 99)),
                              local=round(drawn(f, im, live), 2))
            require(delta.mean() < 5, f, "live reference differs from encode")
        if key in hidden:
            continue
        cast = s["visible"]
        k = principals.get(key, cast[0] if len(cast) == 1 else None)
        if k:
            require(k in cast, key, "principal not visible")
            watched[key] = k
            if any(track.covers(f, box) for box in sockets(lens, face(k, f))):
                behind.add(key)
            else:
                patch, row = eyes(im, lens, face(k, f))
                samples.setdefault(key, []).append([f, *row])
                if f % 4 == 0 or f in refs:
                    pairs.append(patch)
        for line, box, talk in speech.at(f):
            crop = im.crop(box)
            mouths.append(crop)
            dark = int(np.sum(np.asarray(crop.convert("L")) < 39))
            traces[line].append([f, talk, float(rms[f]), dark])
    require(matched.keys() == refs, "matched", "missing reference frames")
    require(letters.keys() == set(range(len(track.cues))), "subtitles", "missing in the movie")
    stood = moving(play, track, still, seen, fresh)
    pictures = [im for pair in zip(before.result(), comparison, strict=True) for im in pair]
    panel(pictures, CHECKS / "workprint-look.jpg", 270, 480, 4)
    panel(mouths, CHECKS / "mouths.jpg", 132, 68)
    panel(pairs, CHECKS / "eye-pairs.png", 160, 46, 6)
    for job in written:
        job.result()
    writers.shutdown()

    def correlation(a, b):
        if len(a) < 2 or not np.ptp(a) or not np.ptp(b):
            return None
        return float(np.corrcoef(a, b)[0, 1])

    stats = {}
    behind = {key for key in behind if sum(row[1] < 0.15 for row in samples.get(key, [])) < 6}
    for key in speech.measured():
        frames, opening, volume, area = np.array(traces[key]).T
        if hasattr(craft, "check_mouth"):
            craft.check_mouth(key, frames, opening, volume, area)
        else:
            speech.check_length(key)
            require(
                np.ptp(opening) > 0.1 and np.ptp(area) > 5,
                key,
                "check visible jaw and mouth pixels",
            )
        stats[key] = dict(
            samples=len(frames),
            jawVsDarkPixels=correlation(opening, area),
            jawVsAudio=correlation(opening, volume),
        )
    reports = dict(
        performance=dict(
            lines=stats,
            measurements=traces,
            hidden=hidden,
            covered=sorted(speech.covered()),
            columns=["frame", "talk", "decodedRMS", "darkPixels"],
        ),
        eyes=dict(shots=eye_stats({k: v for k, v in samples.items() if k not in behind}, craft),
                  measurements=samples, covered=sorted(behind), watched=watched,
                  unwatched={s["id"]: list(s["visible"]) for s in play.shots
                             if s["visible"] and s["id"] not in hidden and s["id"] not in watched}),
        subtitles=dict(cues=[dict(start=c["start"], end=c["end"], text=c["text"], box=c["box"],
                                  contrast=round(letters[i], 1)) for i, c in enumerate(track.cues)]),
        matched=dict(frames=matched, fastest=fast, edges=sorted(edges), still=stood),
        sightlines=dict(samples=sights, unit="degrees"),
    )
    if hasattr(craft, "review"):
        craft.review(play, movie, reports)
    require(sound.digest(movie) == sha, movie, "movie changed during review")
    directed.publish(
        CHECKS, {k + ".json": directed.encode(dict(v, sha256=sha)) for k, v in reports.items()}
    )
    print(
        "PASS screening",
        len(stats),
        "lines",
        len(samples),
        "eye shots",
        len(sights),
        "sights",
        len(matched),
        "live matches",
        len(track.cues),
        "subtitles",
    )
