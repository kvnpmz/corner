"""Shared preflight properties, independent of production assets and the active episode."""
from contextlib import chdir
from copy import deepcopy
import json
from pathlib import Path
import sys
import tempfile
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image
from scipy.io import wavfile

from common import TOOLS

sys.path[:0] = [str(TOOLS.parents[1] / "corner/engine"), str(TOOLS.parent)]
import directions
import movie
import scene_checks as sc
import scene_trials
import video_check as vc


class Scenes(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.ep = Path(tmp.name)
        self.path = self.ep / "failures.json"
        self.scene = dict(version=1, end=1500, actors={"A": {}, "B": {}},
                          cameras={"wide": [0, 1, 1, 0, 1, 0, 55]},
                          shots=[dict(id="open", at=0, camera="wide", visible=["A"])],
                          actions=[["answer", "A", "almost", "line.say.end+9"]])
        self.events = [dict(id="ask", speaker="B", start=0, end=10),
                       dict(id="say", speaker="A", start=20, end=41)]
        for row in self.events:
            row.update(startSample=row["start"]*1600+40, endSample=row["end"]*1600-180,
                       samples=(row["end"]-row["start"])*1600-220)
        self.mix = self.ep / "audio/mix.wav"
        self.mix.parent.mkdir()
        self.enterContext(patch.dict(sys.modules, blocking=ModuleType("blocking")))

    def checks(self, replay=False, deep=False):
        return vc.Checks(SimpleNamespace(replay=replay, deep=deep), self.path)

    def test_stale_saved_frames_move_only_for_the_new_cut(self):
        saved = {'render': 1552, 'render.frame': 1558, 'scene.frame': 90, 'direct.readback': 1553}
        vc.store(self.path, saved)
        checks = self.checks(replay=True)
        checks.fit_frames(1552)
        self.assertEqual(checks.boundary, {'render': 1551, 'render.frame': 1551, 'direct.readback': 1548})
        drawn = []
        play = SimpleNamespace(shots=[dict(id='tail', start=0, end=1552)],
                               render=lambda f: drawn.append(f) or Image.linear_gradient('L').resize(vc.SIZE).convert('RGB'))
        ctx = SimpleNamespace(error='GL_NO_ERROR')
        vc.render_probes(play, object(), checks, ctx, 1552)
        self.assertEqual(drawn, [1551])
        self.assertEqual(vc.read(self.path), saved)
        # A saved explicit frame can fail at its new boundary too.
        vc.store(self.path, {"render": 1552})
        again = self.checks(replay=True)
        again.fit_frames(1552)
        broken = SimpleNamespace(shots=play.shots, render=lambda f: Image.new("RGB", vc.SIZE))
        with self.assertRaisesRegex(ValueError, "solid frame"):
            vc.render_probes(broken, object(), again, ctx, 1552)
        self.assertEqual(vc.read(self.path), {"render": 1552})
        checks.args.replay = False
        checks.args.frames = [1552]
        with self.assertRaisesRegex(ValueError, 'invalid probe frame=1552'):
            vc.render_probes(play, object(), checks, ctx, 1552)

    def test_exposure_ignores_subtitles_and_rejects_a_solid_even_if_allowed(self):
        import subtitles
        track = subtitles.Track([], [])
        im = Image.new('RGB', vc.SIZE)
        with self.assertRaisesRegex(ValueError, 'solid frame fails decoded exposure'):
            sc.exposure(track, 9, im)
        im.paste('white', (0, 0, 180, 32))
        self.assertIn('black=90.0%', sc.exposure(track, 9, im))
        im.paste((113,)*3, (0, 32, 180, 320))
        self.assertIsNone(sc.exposure(track, 9, im))
        track.cues = [dict(start=9, end=10, box=(0, 0, 720, 128))]
        self.assertIn('spread=0.0', sc.exposure(track, 9, im))
        self.assertIsNone(sc.exposure(track, 10, im))

    def test_video_hook_inputs_preserve_external_assets(self):
        project = self.ep / "project"
        project.mkdir()
        external = self.ep / "external"
        external.write_bytes(b"geometry")
        with chdir(project):
            local = project / "foley.wav"
            local.write_bytes(b"foley")
            self.assertEqual(vc.declared_inputs(["foley.wav", local, external]),
                             {"foley.wav": vc.digest(local), str(external): vc.digest(external)})

    def fixture(self):
        plan = directions.resolve(self.scene, self.events)
        board, beats, _ = plan
        n = board["frames"]
        art = {k: np.zeros((n, 4)) for k in self.scene["actors"]}
        for e in self.events:
            art[e["speaker"]][e["start"]:e["end"]] = [.2, .4, .5, .1]
        anim = directions.animate(self.scene, self.events, plan, art)
        for name, value in [("performance", self.events), ("cues", self.scene), ("shots", board),
                            ("articulation", {k: v.tolist() for k, v in art.items()})]:
            (self.ep / f"{name}.json").write_text(json.dumps(value))
        wavfile.write(self.mix, 48000, np.zeros((n*1600, 2), np.float32))
        play = SimpleNamespace(B=board, N=n, shots=board["shots"], beats=beats, events=self.events,
                               silent=anim["silent"], curves={k: np.array(v) for k, v in anim["actors"].items()},
                               columns=anim["columns"], cut=[s for s in board["shots"] for _ in range(s["duration"])],
                               lenses=[(r[1:4], r[4:7], r[7]) for r in directions.camera_frames(self.scene, board)])

        def row(k, f):
            result = play.curves[k][f].copy()
            if play.silent[k][f]:
                result[play.columns.index("jaw")] = play.silent[k][f]
            return result
        play.row = row
        return sc.Timeline(self.ep, vc.validate_board), play

    def test_many_scenes_without_episode_or_gpu(self):
        seen = set()

        def validate(board, events):
            vc.validate_board(board, events)
            seen.add(len(events))

        checks = self.checks(deep=True)
        checks.property("direct.scene", scene_trials.scene_cases(),
                        lambda case: scene_trials.trial(case, validate), budget=64)
        self.assertEqual(seen, {0, 1, 2})
        self.assertEqual(checks.count, 256)

    def test_isolate_replay_between_episodes(self):
        with chdir(self.ep):
            ep = Path("next")
            ep.mkdir()
            card = ep / "EPISODE.md"
            card.write_text("# Part 18\n")
            key = vc.cache_key(ep)
            card.write_text("# Part 18 New title\n")
            self.assertEqual(vc.cache_key(ep), key)
            card.write_text("# Part 19\n")
            self.assertNotEqual(vc.cache_key(ep), key)

    def test_worker_generation_keeps_original_failure_and_replay(self):
        def cases(checks, run):
            with patch.object(scene_trials, "order", run):
                scene_trials.generated(checks, vc.validate_board)

        calls = []
        def once(case):
            calls.append(case)
            if len(calls) == 1:
                raise OSError("cannot fork")

        with self.assertRaisesRegex(vc.FailedCase, "direct.order.*cannot fork"):
            cases(self.checks(deep=True), once)
        self.assertEqual(len(calls), 1)
        cases(self.checks(replay=True), calls.append)
        self.assertEqual(calls, [calls[0]] * 2)
        run = []
        cases(self.checks(deep=True), run.append)
        self.assertIn(dict(first=1633, count=5), run)
        self.assertIn(dict(first=1598, count=2), run)
        self.assertIn(dict(first=11, count=17), run)
        self.assertGreaterEqual(len(run), 5)

    def test_wrong_anchor_and_stale_audio_binding(self):
        timeline, play = self.fixture()
        plan = deepcopy(timeline.original)
        plan[1]["answer"]["peak"] += 1
        with self.assertRaisesRegex(ValueError, "expected frame 50"):
            timeline.anchors(self.events, plan)
        (self.ep / "prepared.json").write_text('{"mix":"old"}')
        play.directed = SimpleNamespace(binding=lambda: {"mix": "new"})
        with self.assertRaisesRegex(ValueError, "run corner build N prep"):
            timeline.playback(self.checks(), play, None)

    def test_array_probe_matches_production_animation(self):
        timeline, play = self.fixture()
        probed = directions.animate(self.scene, self.events, timeline.original, timeline.art, arrays=True)
        for k in play.curves:
            np.testing.assert_array_equal(probed["actors"][k], play.curves[k])
            np.testing.assert_array_equal(probed["silent"][k], play.silent[k])

    def test_generated_scenes_detect_camera_drift(self):
        camera = directions.camera_frames

        def shifted(*args):
            frames = camera(*args)
            frames[-1][1] += 1
            return frames

        with patch.object(directions, "camera_frames", shifted), self.assertRaisesRegex(vc.FailedCase, "endpoints"):
            scene_trials.generated(self.checks(), vc.validate_board)
        replay = self.checks(replay=True)
        self.assertEqual(scene_trials.generated(replay, vc.validate_board), 1)

    def test_silent_custom_rig_and_one_frame_shot(self):
        self.events = []
        self.scene["actions"] = []
        self.scene["shots"].append(dict(id="rest", at=1, camera="wide", visible=[]))
        sys.modules["blocking"].COLUMNS = ["fric", "round", "wide", "jaw", "tail"]
        timeline, play = self.fixture()
        checks = self.checks()
        timeline.generated(checks, vc.resize_line)
        timeline.playback(checks, play, None)
        self.assertNotIn("direct.duration", checks.ran)
        self.assertNotIn("direct.readback", checks.ran)
        self.assertEqual(timeline.variations, 0)
        self.assertEqual(timeline.scenes, 64)

    def test_retained_trials_still_check_mix_and_replay_saved_cases(self):
        timeline, play = self.fixture()
        checks = self.checks()
        with patch.dict("os.environ", CORNER_REUSE_TIMING="1"):
            timeline.generated(checks, vc.resize_line)
            self.assertIn("retimed=retained", timeline.summary())
            timeline.gap(lambda events: self.fail("repeated timing trial"), self.events)
            wavfile.write(self.mix, 48000, np.ones((play.N * 1600, 2), np.int16) * 32767)
            with self.assertRaisesRegex(ValueError, "saturated audio"):
                timeline.playback(checks, play, None)
            vc.store(self.path, {"direct.duration": dict(line="say", delta=1)})
            fresh, play = self.fixture()
            fresh.generated(self.checks(replay=True), vc.resize_line)
            self.assertEqual(fresh.variations, 1)

    def test_all_takes_without_mutation_and_short_lines(self):
        self.events[0].update(end=1, samples=1200, endSample=1240)
        timeline, play = self.fixture()
        original = deepcopy(timeline.events)
        changed = set()

        def resize(events, i, *args):
            changed.add(i)
            return vc.resize_line(events, i, *args)

        checks = self.checks()
        timeline.generated(checks, resize)
        timeline.playback(checks, play, None)
        self.assertEqual(changed, {0, 1})
        self.assertEqual(timeline.events, original)
        self.assertEqual(timeline.unfit, 0)
        self.assertGreater(timeline.variations, 0)

    def test_fixed_end_and_unexpected_errors(self):
        self.scene["actions"] = []
        vc.retime(self.events[-1], 1500 - self.events[-1]["end"], 30, 48000)
        timeline, _ = self.fixture()
        timeline.generated(self.checks(), vc.resize_line)
        self.assertGreater(timeline.unfit, 0)
        self.assertGreater(timeline.variations, 0)
        with patch.object(scene_trials, "generated", return_value=0), \
                patch.object(directions, "resolve", side_effect=ValueError("broken resolver")), \
                self.assertRaisesRegex(vc.FailedCase, "broken resolver"):
            timeline.generated(self.checks(), vc.resize_line)

    def test_duration_probes_respect_both_limits(self):
        for n in (1500, 1800):
            with self.subTest(frames=n):
                self.scene["end"] = f"line.say.end+{n - self.events[-1]['end']}"
                timeline, _ = self.fixture()
                with patch.object(scene_trials, "generated", return_value=0):
                    timeline.generated(self.checks(), vc.resize_line)
                self.assertGreater(timeline.unfit, 0)
                self.assertGreater(timeline.variations, 0)
                self.assertEqual(timeline.original[0]["frames"], n)

    def test_only_a_hypothetical_delay_can_cross_the_upper_limit(self):
        self.scene["end"] = f"line.say.end+{1800 - self.events[-1]['end']}"
        timeline, _ = self.fixture()
        board = SimpleNamespace(compose=lambda events: directions.resolve(self.scene, events)[0])
        (self.ep / "board.py").touch()
        with patch.object(vc, "episode_module", return_value=board):
            vc.edit_properties(self.ep, self.checks(), timeline)
            self.assertGreater(timeline.unfit, 0)
            self.scene["end"] = 1801
            with self.assertRaisesRegex(directions.EditBoundsError, "1801"):
                vc.edit_properties(self.ep, self.checks(), timeline)

    def test_delay_exposes_silent_mouth_and_replays(self):
        self.scene["actions"][0][3] = 50
        timeline, _ = self.fixture()
        board = SimpleNamespace(compose=lambda events: directions.resolve(self.scene, events)[0])
        (self.ep / "board.py").touch()
        with patch.object(vc, "episode_module", return_value=board):
            for replay in (False, True):
                with self.assertRaisesRegex(vc.FailedCase, "silent mouth"):
                    vc.edit_properties(self.ep, self.checks(replay=replay), timeline)
            self.assertEqual(json.loads(self.path.read_text())["edit.gap"], {"index": 1, "delay": 1})
            self.scene["actions"][0][3] = "line.say.end+9"
            fixed, _ = self.fixture()
            vc.edit_properties(self.ep, self.checks(replay=True), fixed)
            self.assertEqual(fixed.variations, 1)

    def test_gesture_peak_is_mandatory(self):
        timeline, play = self.fixture()
        good = play.row
        play.row = lambda k, f: play.curves[k][f] if f == 50 else good(k, f)
        with self.assertRaisesRegex(vc.FailedCase, "wrong rig input at frame 50"):
            timeline.playback(self.checks(), play, None)
        self.assertEqual(json.loads(self.path.read_text()), {"direct.frame": 50})

    def test_detect_mouth_camera_and_mesh_damage(self):
        timeline, play = self.fixture()
        play.curves["B"][1, play.columns.index("fric")] += .2
        with self.assertRaisesRegex(ValueError, "recorded mouth"):
            timeline.playback(self.checks(), play, None)
        timeline, play = self.fixture()
        play.lenses[0] = ([0, 1, 2], [0, 1, 0], 33)
        with self.assertRaisesRegex(vc.FailedCase, "camera or shot"):
            timeline.playback(self.checks(), play, None)
        play.prepare = lambda f: [dict(mesh={"bad": np.array([np.nan])})]
        with self.assertRaisesRegex(ValueError, "nonfinite geometry"):
            sc.geometry(play, 0)

    def test_mix_duration_rate_channels_clipping_and_silence(self):
        for rate, shape in [(44100, (1600, 2)), (48000, (1599, 2)), (48000, (1600,))]:
            wavfile.write(self.mix, rate, np.zeros(shape, np.float32))
            with self.assertRaisesRegex(ValueError, "48 kHz stereo"):
                sc.check_mix(self.mix, 1)
        for dtype, value in [(np.float32, np.nan), (np.float32, 1.1), (np.int16, -32768),
                             (np.int32, 2**31-256)]:
            data = np.zeros((1600, 2), dtype)
            wavfile.write(self.mix, 48000, data)
            sc.check_mix(self.mix, 1)
            data[100, 1] = value
            wavfile.write(self.mix, 48000, data)
            with self.assertRaisesRegex(ValueError, "sample 100 channel 1"):
                sc.check_mix(self.mix, 1)

    def test_readback_rejects_reordering_and_pixel_drift(self):
        scope = SimpleNamespace(ctx=SimpleNamespace(error="GL_NO_ERROR"))
        play = SimpleNamespace(N=5, prepare=lambda f: [], draw=None,
                               render=lambda f: Image.new("RGB", (180, 320), (f, f, f)))
        images = [(f, play.render(f)) for f in range(1, 5)]
        with patch.object(movie, "_images", return_value=images):
            images[0][1].putpixel((1, 1), (6, 1, 1))
            sc.check_readback(play, scope, 1)
            images.reverse()
            with self.assertRaisesRegex(ValueError, "reordered"):
                sc.check_readback(play, scope, 1)
            images.reverse()
            for wrong in [(2, 2, 2), (64, 64, 64)]:
                images[0] = (1, Image.new("RGB", (180, 320), wrong))
                with self.assertRaisesRegex(ValueError, "out-of-order"):
                    sc.check_readback(play, scope, 1)
