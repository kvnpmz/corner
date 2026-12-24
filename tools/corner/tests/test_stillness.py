"""A held picture is allowed. A movie that stopped drawing is not."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest

import numpy as np
from PIL import Image, ImageFilter
from scipy.io import wavfile

from common import TOOLS, engine_context

sys.path[:0] = [str(TOOLS.parents[1] / "corner"), str(TOOLS.parents[1] / "corner/engine")]
import directions
from engine import check, review
import presets
import stillness
import subtitles
with engine_context():
    import screening

HELD, LIVE = 60, 40
PLAIN = subtitles.Track([], [])
COUNT = HELD + LIVE
CAMERA = [0, 1.2, 4, 0, 1, 0, 34]
PUSHED = [0, 1.2, 3.2, 0, 1, 0, 34]


def scenery(seed=7):
    noise = np.random.default_rng(seed).integers(0, 255, (640, 360, 3), dtype=np.uint8)
    return Image.fromarray(noise).filter(ImageFilter.GaussianBlur(5)).point(lambda v: min(255, max(0, (v - 110) * 6)))


def blinking(picture, f):
    """Two eye-sized patches close for six frames. Everything else keeps still."""
    image = picture.copy()
    if 14 <= f < 20:
        for x in (150, 190):
            image.paste((12, 12, 14), (x, 200, x + 18, 210))
    return image


class Stillness(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.folder = Path(cls.tmp.name)
        cls.movie = cls.folder / "workprint.mp4"
        cls.pictures = [scenery()] * HELD + [blinking(scenery(8), f) for f in range(LIVE)]
        tone = (np.random.default_rng(1).normal(0, .05, (COUNT * 1600, 2)) * 2**31).astype(np.int32)
        wavfile.write(cls.folder / "mix.wav", 48000, tone)
        presets.encode(cls.pictures.__getitem__, cls.movie, 360, 0, COUNT, cls.folder / "mix.wav", mode="workprint")

    def options(self, first=CAMERA, last=CAMERA, **shot):
        board = dict(frames=COUNT, shots=[dict(id="wait", start=0, end=HELD, **shot),
                                          dict(id="blink", start=HELD, end=COUNT)])
        moved = np.linspace(first, last, HELD).tolist()
        rows = [["wait", *row] for row in moved] + [["blink", *CAMERA]] * LIVE
        (self.folder / "cameras.json").write_text(json.dumps(dict(frames=rows)))
        return SimpleNamespace(count=COUNT, draft=True, cuts=[0, HELD], board=board, movie=self.movie, out=self.folder,
                               episode=self.folder, ep="part26", root=self.folder, track=PLAIN)

    def picture(self, *args, **shot):
        o = self.options(*args, **shot)
        images, data, still = review.scan(o)
        text = StringIO()
        with redirect_stdout(text):
            result = check.picture(o, (data, still, images), list(range(COUNT)))
        return result, text.getvalue()

    def test_the_encoder_does_not_hide_a_frozen_stretch(self):
        result, _ = self.picture()
        self.assertEqual(result["still_ranges"][0], [0, HELD])
        images, _, _ = review.scan(self.options())
        first = stillness.luma(images[0])
        noise = max(stillness.change(first, stillness.luma(images[f])).max() for f in range(HELD))
        self.assertLess(noise, stillness.VISIBLE / 2)

    def test_an_undeclared_still_is_shown_and_never_fails(self):
        result, text = self.picture()
        self.assertEqual(result["undeclared_stills"], [dict(shot="wait", start=0, end=HELD)])
        self.assertEqual((result["near_freeze_ranges"], result["unexpected_duplicates"]), ([], []))
        self.assertIn('WARN wait stands still for 2.0 s, frames 0 to 60. If that is meant, give the shot a "hold" reason.',
                      text)
        self.assertIn("corner review 26 --frames 0:60:5 --sheet --movie workprint.mp4\n", text)

    def test_one_blink_keeps_a_locked_shot_alive(self):
        result, text = self.picture()
        steps = [np.abs(stillness.luma(a) - stillness.luma(b)).mean()
                 for a, b in zip(self.pictures[HELD:], self.pictures[HELD + 1:])]
        self.assertLess(np.median(steps), 0.1)
        self.assertNotIn("blink", text)
        self.assertNotIn([HELD, COUNT], result["still_ranges"])

    def test_a_declared_hold_covers_only_what_it_names(self):
        result, text = self.picture(hold=dict(start=0, end=HELD, why="he has no answer"))
        self.assertEqual((result["undeclared_stills"], text), ([], ""))
        self.assertEqual(result["intentional_holds"], [dict(start=0, end=HELD, why="he has no answer", shot="wait")])
        result, _ = self.picture(hold=dict(start=0, end=20, why="he has no answer"))
        self.assertEqual(result["undeclared_stills"], [dict(shot="wait", start=20, end=HELD)])

    def test_a_directed_camera_move_must_show(self):
        result, _ = self.picture(CAMERA, PUSHED)
        self.assertEqual(result["near_freeze_ranges"], [[0, HELD]])
        self.assertEqual(result["undeclared_stills"], [])
        o = self.options(CAMERA, PUSHED)
        images, data, still = review.scan(o)
        same = [0] * HELD + list(range(HELD, COUNT))
        slow = check.picture(o, (data, still, images), same)
        self.assertEqual(slow["unexpected_duplicates"], [])
        rows = json.loads((self.folder / "cameras.json").read_text())
        rows["frames"][30:HELD] = [["wait", *PUSHED]] * (HELD - 30)
        rows["frames"][:30] = [["wait", *CAMERA]] * 30
        (self.folder / "cameras.json").write_text(json.dumps(rows))
        self.assertEqual(check.picture(o, (data, still, images), same)["unexpected_duplicates"], [30])

    def test_the_predicted_change_follows_the_lens(self):
        y = stillness.luma(self.pictures[0])
        self.assertEqual(stillness.camera_change(y, CAMERA, CAMERA), 0)
        nudge, push = ([*CAMERA[:2], z, *CAMERA[3:]] for z in (3.99, 3.6))
        self.assertLess(stillness.camera_change(y, CAMERA, nudge), check.FROZEN)
        self.assertGreater(stillness.camera_change(y, CAMERA, push), check.FROZEN)
        self.assertEqual(stillness.camera_change(np.full_like(y, 90), CAMERA, push), 0)
        size = tuple(round(v * 1.01) for v in stillness.SIZE)
        zoomed = self.pictures[0].resize(stillness.SIZE).resize(size, Image.Resampling.BICUBIC)
        left, top = ((a - b) // 2 for a, b in zip(size, stillness.SIZE))
        seen = stillness.change(y, stillness.luma(zoomed.crop((left, top, left + 180, top + 320)))).max()
        lens = [*CAMERA[:6], float(np.degrees(2 * np.arctan(np.tan(np.radians(17)) / 1.01)))]
        self.assertLess(abs(np.log2(stillness.camera_change(y, CAMERA, lens) / seen)), 1)


class LiveComparison(unittest.TestCase):
    """The finished movie against fresh renders of the same scene."""

    def setUp(self):
        self.play = SimpleNamespace(cut=[dict(id="wait")] * COUNT)
        still, moved = scenery(), scenery()
        moved.paste((250, 240, 230), (100, 300, 130, 330))
        self.still, self.moved = stillness.luma(still), stillness.luma(moved)
        self.frames = stillness.moments(0, HELD)

    def compare(self, movie, scene):
        return screening.moving(self.play, PLAIN, [[0, HELD]], movie, scene)

    def test_a_held_scene_passes_and_is_recorded(self):
        same = dict.fromkeys(self.frames, self.still)
        self.assertEqual(self.compare(same, same),
                         [dict(shot="wait", start=0, end=HELD, compared=self.frames, sceneChange=0.0)])

    def test_a_movie_that_stopped_fails_even_inside_a_declared_hold(self):
        frozen = dict.fromkeys(self.frames, self.still)
        scene = frozen | {self.frames[-1]: self.moved}
        self.play.cut[0]["hold"] = dict(start=0, end=HELD, why="claimed")
        with self.assertRaisesRegex(ValueError, "frames 0 to 59: the scene moves in shot wait"):
            self.compare(frozen, scene)
        self.assertGreater(self.compare(scene, scene)[0]["sceneChange"], stillness.VISIBLE)

    def test_repeats_are_sampled_outside_the_still_runs(self):
        checks = dict(still_ranges=[[10, 40]], duplicate_frames=[5, *range(11, 40), 50])
        self.assertEqual(screening.repeated(checks), [5, 50])
        many = dict(still_ranges=[], duplicate_frames=list(range(1, 400, 2)))
        chosen = screening.repeated(many)
        self.assertEqual((len(chosen), chosen[0], chosen[-1]), (24, 1, 399))


class Holds(unittest.TestCase):
    """The reason lives on the shot in cues.json and reaches both cuts through shots.json."""

    def board(self, **hold):
        scene = dict(version=1, end=90, actors={"A": {}}, cameras={"wide": CAMERA},
                     shots=[dict(id="ask", at=0, camera="wide", visible=["A"]),
                            dict(id="wait", at="line.say.end+5", camera="wide", visible=["A"], **hold)])
        events = [dict(id="say", speaker="A", start=0, end=20, startSample=0, endSample=32000, samples=32000)]
        return directions.resolve_scene(scene, events)[0]["shots"]

    def test_a_reason_is_enough(self):
        self.assertNotIn("hold", self.board()[1])
        self.assertEqual(self.board(hold="nobody dares to speak")[1]["hold"],
                         dict(start=25, end=90, why="nobody dares to speak"))

    def test_a_named_part_follows_the_edit(self):
        hold = {"why": "the look lands", "from": "line.say.end+30", "to": "shot.wait.end-10"}
        self.assertEqual(self.board(hold=hold)[1]["hold"], dict(start=50, end=80, why="the look lands"))

    def test_a_hold_needs_a_reason_and_stays_in_its_shot(self):
        for hold, message in (("  ", "say why"), (True, "use an object"), ({"from": 30}, "say why"),
                              ({"why": "x", "for": 3}, "unknown fields"),
                              ({"why": "x", "from": 3}, "inside its shot")):
            with self.subTest(hold=hold), self.assertRaisesRegex(ValueError, message):
                self.board(hold=hold)


if __name__ == "__main__":
    unittest.main()
