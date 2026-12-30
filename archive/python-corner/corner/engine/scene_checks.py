"""Shared preflight for directed episodes, including silent scenes and custom rig columns."""
import os
from pathlib import Path

from hypothesis import strategies as st
import numpy as np
from scipy.io import wavfile

import directions
from film_length import FilmLengthError
from gestures import SPEECH, require
import scene_trials
import stillness

STRAY = 4


def exposure(track, f, image):
    """A solid scene cannot pass delivery. Other sampled risks may change at movie resolution."""
    y = stillness.luma(image.convert("RGB"))
    scene = y[~track.hidden(f, *y.shape)]
    require(scene.size, f, "subtitles leave no picture to measure")
    spread, black, white = stillness.exposure(scene)
    if stillness.suspect(spread, black, white):
        require(not all(lo == hi for lo, hi in image.getextrema()[:3]), f,
                "solid frame fails decoded exposure even with allow_solid, keep visible detail or cut earlier")
        return f"spread={spread:.1f} black={black:.1%} white={white:.1%}"


def check_mix(path, frames):
    rate, pcm = wavfile.read(path)
    require(rate == 48000 and pcm.shape == (frames * 1600, 2), path,
            f"expected 48 kHz stereo and {frames * 1600} samples per channel, got {rate} Hz {pcm.shape}")
    if pcm.dtype.kind == "f":
        bad = ~np.isfinite(pcm) | (np.abs(pcm) > 1)
    else:
        limits = np.iinfo(pcm.dtype)
        ceiling = 2**31 - 256 if pcm.dtype.itemsize == 4 else limits.max
        bad = (pcm >= ceiling) | (pcm == limits.min)
    if bad.any():
        i, channel = divmod(int(bad.argmax()), 2)
        raise ValueError(f"{path} invalid or saturated audio at sample {i} channel {channel}")


def check_mouth(actor, animation, art, speaking):
    rows = np.asarray(animation["actors"][actor])
    silent = np.asarray(animation["silent"][actor])
    columns = animation["columns"]
    require(rows.shape == (len(speaking), len(columns)) and np.isfinite(rows).all(),
            actor, "incomplete or nonfinite animation")
    require(silent.shape == speaking.shape and np.isfinite(silent).all(), actor, "invalid silent jaw")
    require(art.shape == (len(speaking), len(SPEECH)), actor, "incomplete recorded mouth shapes")
    require(not silent[speaking].any(), actor, "silent jaw during speech")
    require(not art[~speaking].any(), actor, "recorded mouth movement outside a take")
    require(np.array_equal(rows[:, [columns.index(c) for c in SPEECH]], art),
            actor, "gesture changed the recorded mouth shapes")
    if "blink" in columns:
        blink = rows[:, columns.index("blink")]
        require(np.all((0 <= blink) & (blink <= 1)), actor, "blink outside 0..1")


def geometry(play, f):
    layers = play.prepare(f)
    for layer in layers:
        for name, vertices in layer.get("mesh", {}).items():
            require(np.isfinite(vertices).all(), f, f"nonfinite geometry in {name}")
    return layers


def check_readback(play, scope, first):
    """Compare queued movie readbacks with independent single-frame draws in reverse order.

    Without smoothing, the card may give a pixel on an edge to either side of it. A few such pixels are
    no fault. A wrong or late frame changes many.
    """
    import movie

    require(0 <= first < play.N, first, "choose a frame in this cut")
    end = min(first + movie.READBACKS + 1, play.N)
    stats = dict(readbacks=min(movie.READBACKS, end-first))
    scenes = ((f, geometry(play, f)) for f in range(first, end))
    queued = list(movie._images(scope, scenes, play.draw, stats))
    require([f for f, _ in queued] == list(range(first, end)), first, "missing or reordered readbacks")
    for f, image in reversed(queued):
        original = play.render(f)
        require(image.size == original.size, f, "inconsistent render dimensions")
        a = np.frombuffer(image.tobytes(), np.uint8)
        b = np.asarray(original.convert("RGB")).ravel()
        error = np.abs(a.astype(np.int16) - b).reshape(-1, 3)
        stray = error.max(1) > 8
        require(stray.sum() <= STRAY and error[~stray].mean() <= .001, f,
                f"out-of-order RGB differences pixels={stray.sum()} max={error.max()} mean={error.mean():.5g}")
    require(scope.ctx.error == "GL_NO_ERROR", first, "graphics error during readback")


class Timeline:
    """Check edits on copies. Only the original performance uses custom staging and recordings."""

    def __init__(self, ep, validate):
        import blocking

        self.ep = Path(ep)
        self.validate = validate
        self.scene = directions.read(self.ep / "cues.json")
        self.events = directions.read(self.ep / "performance.json")
        self.columns = getattr(blocking, "COLUMNS", directions.COLUMNS)
        self.art = {k: np.asarray(track) for k, track in directions.read(self.ep / "articulation.json").items()}
        self.original = directions.resolve(self.scene, self.events, self.columns)
        self.actions = directions.action_rows(self.scene.get("actions", []))
        self.scenes = self.variations = self.unfit = self.readbacks = 0
        self.retimed = False

    def anchors(self, events, plan):
        """Check declared offsets against the resulting times without walking the cue graph."""
        board, beats, _ = plan

        def verify(key, value, actual):
            expected = directions.at(value, board, beats, events)
            require(actual == expected, key, f"{value} expected frame {expected}, got {actual}")

        verify("end", self.scene["end"], board["frames"])
        for shot, row in zip(self.scene["shots"], board["shots"], strict=True):
            require(shot["id"] == row["id"], shot["id"], "shot order changed")
            verify(shot["id"], shot["at"], row["start"])
        for cue in self.actions:
            verify(cue["id"], cue["at"], beats[cue["id"]]["peak"])

    def mouths(self, events, n):
        """Move the actual mouth samples with their take. Repeat the last row for added frames."""
        art = {k: np.zeros((n, 4)) for k in self.scene["actors"]}
        speaking = {k: np.zeros(n, bool) for k in art}
        for old, new in zip(self.events, events, strict=True):
            k, a, b = new["speaker"], new["start"], new["end"]
            require(old["id"] == new["id"] and old["speaker"] == k, new["id"], "take order changed")
            require(not speaking[k][a:b].any(), new["id"], "same-speaker overlap")
            speaking[k][a:b] = True
            rows = self.art[k][old["start"]:old["end"]]
            length = min(len(rows), b-a)
            art[k][a:a+length] = rows[:length]
            art[k][a+length:b] = rows[-1]
        return art, speaking

    def variation(self, events, board, plan=None):
        """Run gesture conflict, silent-mouth and speech checks on a hypothetical edit."""
        if plan is None:
            plan = directions.resolve(self.scene, events, self.columns)
        require(plan[0] == board, "shots", "retimed board disagrees with cues")
        self.anchors(events, plan)
        art, speaking = self.mouths(events, board["frames"])
        result = directions.animate(self.scene, events, plan, art, self.columns, arrays=True, aim=False)
        for k in art:
            check_mouth(k, result, art[k], speaking[k])
        self.variations += 1

    def gap(self, compose, shifted):
        """An invented delay can push a valid film past the last legal frame."""
        if self.retimed:
            return
        try:
            board = compose(shifted)
        except FilmLengthError:
            self.unfit += 1
            return
        self.validate(board, shifted)
        self.variation(shifted, board)

    def generated(self, checks, resize):
        if (os.getenv("CORNER_REUSE_TIMING") == "1" and not os.getenv("CORNER_FRESH")
                and not checks.saved and not checks.args.replay):
            self.retimed = True
            return
        self.scenes = scene_trials.generated(checks, self.validate)
        if not self.events:
            return
        indices = {e["id"]: i for i, e in enumerate(self.events)}
        cases = [dict(line=e["id"], delta=d) for e in self.events for d in (-2, -1, 1, 2, 3, 4)
                 if e["end"] + d > e["start"]]

        def duration(case):
            k, delta = case["line"], case["delta"]
            require(case in cases, k, "duration probe outside this cut")
            shifted = resize(self.events, indices[k], delta, 30, 48000)
            try:
                plan = directions.resolve(self.scene, shifted, self.columns)
            except directions.EditBoundsError:
                self.unfit += 1
                return
            self.validate(plan[0], shifted)
            self.variation(shifted, plan[0], plan)

        checks.property("direct.duration", st.sampled_from(cases), duration, budget=12,
                        required=[dict(line=k, delta=1) for k in indices])

    def playback(self, checks, play, scope):
        import blocking

        board, beats, _ = self.original
        self.anchors(self.events, self.original)
        require(play.B == board and play.events == self.events and play.beats == beats,
                "play", "stale shots, takes or gesture timing")
        require(set(self.art) == set(play.curves) == set(play.silent) == set(self.scene["actors"]),
                "play", "inconsistent cast")
        cameras = directions.camera_frames(self.scene, board, getattr(blocking, "camera", None))
        _, speaking = self.mouths(self.events, play.N)
        live = dict(columns=play.columns, silent=play.silent, actors=play.curves)
        for k in self.art:
            check_mouth(k, live, self.art[k], speaking[k])
        check_mix(self.ep / "audio/mix.wav", play.N)
        receipt = self.ep / "prepared.json"
        if receipt.is_file():
            require(directions.read(receipt) == play.directed.binding(), receipt,
                    "mix or direction changed, run corner build N prep")

        def frame(f):
            eye, aim, fov = play.lenses[f]
            require(cameras[f] == [play.cut[f]["id"], *eye, *aim, fov], f, "camera or shot drift")
            for k, track in play.curves.items():
                expected = track[f].copy()
                if play.silent[k][f]:
                    expected[play.columns.index("jaw")] = play.silent[k][f]
                require(np.array_equal(play.row(k, f), expected), k, f"wrong rig input at frame {f}")

        edges = {f for b in beats.values() for f in (b["start"], b["peak"], b["end"]-1)}
        edges.update(f for shot in play.shots for f in (shot["start"], shot["end"]-1))
        checks.property("direct.frame", st.integers(0, play.N-1), frame, required=sorted(edges))
        if checks.args.deep or "direct.readback" in checks.saved:
            before = checks.count
            checks.property("direct.readback", st.integers(0, max(0, play.N-4)),
                            lambda first: check_readback(play, scope, first), budget=1)
            self.readbacks = checks.count - before

    def summary(self):
        if self.retimed:
            return f" scenes=retained retimed=retained readback_runs={self.readbacks}"
        return (f" scenes={self.scenes} retimed={self.variations} unfit={self.unfit}"
                f" readback_runs={self.readbacks}")
