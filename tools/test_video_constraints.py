"""Contract, mutation and real-worker tests for the opt-in episode constraints."""

import copy
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from tools import test_video_check as fixtures

spec = importlib.util.spec_from_file_location("video_check", fixtures.TOOL)
vc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vc)


def compose(events, fps=30, rate=48000):
    a, b = events
    n = b["end"] + 3
    return {
        "frames": n,
        "fps": fps,
        "rate": rate,
        "shots": [
            {"id": "one", "start": 0, "end": b["start"], "lines": [a["id"]]},
            {"id": "two", "start": b["start"], "end": n, "lines": [b["id"]]},
        ],
    }


class Contracts(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "failures.json"
        self.events = [
            {"id": "a", "start": 0, "end": 4, "startSample": 21, "endSample": 6360, "samples": 6339},
            {"id": "b", "start": 6, "end": 10, "startSample": 9600, "endSample": 15999, "samples": 6399},
        ]
        self.clock = compose(self.events)
        self.play = SimpleNamespace(shots=self.clock["shots"], events=self.events)

    def rules(self, *, replay=False, deep=False):
        args = SimpleNamespace(replay=replay, deep=deep)
        return vc.Constraints(vc.Checks(args, self.path), self.play, self.clock)

    def defect(self, name, run, expected):
        for replay in (False, True):
            with self.assertRaises(vc.FailedCase) as error:
                run(self.rules(replay=replay))
            self.assertIn(f"property={name} ", str(error.exception))
            self.assertIn(expected, str(error.exception))
            self.assertEqual(json.loads(self.path.read_text())[name], error.exception.value)

    def test_contact_shrinks_then_replays_only_the_saved_frame(self):
        seen = []

        def run(c):
            def points(f):
                seen.append(f)
                return (0, 0, 0), (0, 0, 0.011 if f >= 7 else 0.01)

            c.contact("grip", (0, 13), points, tolerance=0.01)

        self.defect("contact.grip", run, "frame=7 distance=0.011")
        self.assertEqual(json.loads(self.path.read_text()), {"contact.grip": 7})
        seen.clear()
        with self.assertRaises(vc.FailedCase):
            run(self.rules(replay=True))
        self.assertEqual(seen, [7])

    def test_signed_clearance_and_invalid_landmarks(self):
        self.rules().clearance("knee", (0, 5), lambda f: 0.01, minimum=0.01)
        self.defect(
            "clearance.knee",
            lambda c: c.clearance("knee", (0, 5), lambda f: -0.001 if f == 4 else 0.01, minimum=0),
            "clearance=-0.001",
        )
        self.defect(
            "contact.nan",
            lambda c: c.contact("nan", (0, 1), lambda f: ((0, 0, 0), (0, float("nan"), 0)), tolerance=1),
            "coordinate",
        )

    def test_foley_fractional_clock_offset_and_missing_sound(self):
        """1837.5 rounds forward to the first sample in frame 1."""
        self.clock.update(fps=24, rate=44100)

        def cue(c, sample):
            c.foley("tap", 1, lambda: sample, tolerance_samples=10, offset_samples=-15)

        cue(self.rules(), 1813)
        cue(self.rules(), 1833)
        self.defect("foley.tap", lambda c: cue(c, 1834), "delta=11")
        self.defect("foley.tap", lambda c: cue(c, 1812), "delta=-11")
        self.defect("foley.tap", lambda c: cue(c, None), "invalid onset")

    def test_ownership_handoff_and_missing_or_multiple_owners(self):
        spans = [(1, 7, "table"), (7, 11, "M")]
        self.rules().ownership("mug", spans, lambda f: "table" if f < 7 else "M")
        for wrong in ("table", ["M", "G"], None):
            self.defect(
                "ownership.mug",
                lambda c, wrong=wrong: c.ownership(
                    "mug", spans, lambda f: wrong if f == 7 else "table" if f < 7 else "M"
                ),
                "frame=7",
            )
        for start in (6, 8):
            with self.assertRaisesRegex(ValueError, "gap or overlap"):
                self.rules().ownership("mug", [(0, 7, "A"), (start, 10, "B")], lambda f: "A")

    def test_eyeline_angles_and_degeneracy(self):
        def look(c, ray):
            c.eyeline("listener", (3, 5), lambda f: ((1, 2, 3), ray, (1, 2, 8)), degrees=10)

        look(self.rules(), (0, 0, 2))
        self.defect("eyeline.listener", lambda c: look(c, (0, 0, -2)), "angle=180")
        self.defect("eyeline.listener", lambda c: look(c, (0, 0, 0)), "degenerate")
        self.defect("eyeline.listener", lambda c: look(c, (0, 1)), "XYZ")

    def test_continuity_compares_last_and_first_and_supports_intended_changes(self):
        self.play.shots = [{"id": str(f), "start": f, "end": f + 1} for f in range(13)]

        def owner(f):
            return "pocket" if f >= 6 else "hand"

        self.rules().continuity("print", owner, cuts=[2, 5, 7])
        self.defect("continuity.print", lambda c: c.continuity("print", owner), "cut=6 frames=5,6")
        self.defect(
            "continuity.hand",
            lambda c: c.continuity("hand", lambda f: (0, 0, f), max_jump=0.5, cuts=[8]),
            "frames=7,8 jump=1",
        )
        with self.assertRaisesRegex(ValueError, "cut starts"):
            self.rules().continuity("bad", owner, cuts=[0])

    def test_dialogue_copies_events_and_recomputes_sample_windows(self):
        self.events[0]["meta"] = {"x": 1}
        original = copy.deepcopy(self.events)
        seen = set()

        def board(events):
            events[0]["meta"]["x"] = 0
            return compose(events)

        def timing(edit, events):
            a, b = events
            self.assertEqual(a["meta"]["x"], 1)
            self.assertEqual(a["startSample"], 21)
            self.assertEqual(a["endSample"], a["end"] * 1600 - 40)
            self.assertEqual(b["startSample"] - a["endSample"], 3240)
            self.assertEqual(b["endSample"], b["end"] * 1600 - 1)
            self.assertEqual(edit["frames"], b["end"] + 3)
            seen.add((a["end"], b["end"]))

        self.rules().dialogue("takes", board, duration_frames=(-2, 3), check=timing)
        self.assertTrue({(2, 8), (7, 13), (4, 8), (4, 13)} <= seen)
        self.assertEqual(self.events, original)

    def test_retime_disproves_fixed_tail_and_stale_line_associations(self):
        def stale(events):
            board = compose(events)
            board["frames"] = board["shots"][-1]["end"] = 13
            return board

        self.defect(
            "dialogue.tail",
            lambda c: c.dialogue("tail", stale, duration_frames=(0, 2), lines=["b"]),
            "retimed frames=13 expected=14",
        )
        self.defect(
            "dialogue.lines",
            lambda c: c.dialogue("lines", lambda e: self.clock, duration_frames=(-2, 0), lines=["a"]),
            "stale lines",
        )
        self.defect(
            "dialogue.extra",
            lambda c: c.dialogue("extra", compose, duration_frames=(1, 1), check=lambda b, e: False),
            "returned False",
        )

    def test_fractional_retiming_with_and_without_explicit_samples(self):
        self.clock.update(fps=24, rate=44100)
        self.events[0].update(startSample=1, endSample=7350, samples=7349)
        self.events[1].update(startSample=11025, endSample=18375, samples=7350)
        for event in self.events:
            self.rules().dialogue("fraction", lambda e: compose(e, 24, 44100), duration_frames=(-3, 3))
            event.pop("startSample")
            event.pop("endSample")
        self.rules().dialogue("implicit", lambda e: compose(e, 24, 44100), duration_frames=(-3, 3))

    def test_validation_duplicate_names_and_required_cases(self):
        c = self.rules()
        for span in ((1, 1), (0, 14), (-1, 1), (0, True)):
            with self.assertRaisesRegex(ValueError, "invalid span"):
                c.contact("left", span, None, tolerance=0)
        with self.assertRaisesRegex(ValueError, "invalid minimum"):
            c.clearance("cup", (1, 2), None, minimum=float("nan"))
        c.foley("tap", 1, lambda: 1600, tolerance_samples=0)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            c.foley("tap", 1, lambda: 1600, tolerance_samples=0)
        self.clock["frames"] = 2000
        for deep in (False, True):
            samples = []

            def gap(f, samples=samples):
                samples.append(f)
                return 0

            self.rules(deep=deep).clearance("floor", (0, 2000), gap, minimum=0)
            self.assertTrue({0, 5, 6, 1000, 1999} <= set(samples))
            budget = 128 if deep else 32
            self.assertTrue(budget <= len(samples) <= budget + 5)
        self.defect(
            "clearance.needle",
            lambda r: r.clearance(
                "needle", (0, 2000), lambda f: -1 if f == 1135 else 0, minimum=0, every=True
            ),
            "frame=1135",
        )


HOOK = """
def properties(play, st):
    return {"old": (st.just(0), lambda _: True)}

def constraints(play, c):
    def compose(events):
        n = events[0]['end'] + 54
        return dict(frames=n, shots=[dict(id='a',start=0,end=27), dict(id='b',start=27,end=n)])
    c.contact("grip", (0,64), lambda f: ((0,0,0), (0,0,0)), tolerance=0)
    c.foley("bell", 3, lambda: 4800, tolerance_samples=0)
    c.ownership("cup", [(0,64,"M")], lambda f: "M")
    c.clearance("cup", (0,64), lambda f: .2, minimum=.1)
    c.dialogue("edit", compose, duration_frames=(-2,2))
    c.eyeline("to_M", (0,64), lambda f: ((0,0,0),(1,0,0),(2,0,0)), degrees=5)
    c.continuity("costume", lambda f: "blue")
"""


class Worker(unittest.TestCase):
    setUp = fixtures.Preflight.setUp
    call = fixtures.Preflight.call

    def test_all_rules_cache_replay_and_original_hooks(self):
        events = [{"id": "line", "start": 1, "end": 10, "samples": 14400}]
        (self.ep / "play.py").write_text(fixtures.PLAY + f"\nevents = {events!r}\n")
        rules = self.ep / "preflight.py"
        rules.write_text(HOOK)
        self.assertIn("constraints=7", self.call())
        self.assertIn("cached", self.call())
        self.assertIn("constraints=7", self.call("--deep"))
        rules.write_text(HOOK.replace("4800", "4900"))
        self.assertIn("property=foley.bell case=3", self.call(fail=True))
        self.assertFalse(list(self.root.rglob("pass.json")))
        self.assertIn("delta=100", self.call("--replay", fail=True))
        rules.write_text(HOOK)
        self.assertIn("examples=1 frames=0", self.call("--replay"))
        self.assertFalse(list(self.root.rglob("pass.json")))
        self.assertNotIn("cached", self.call())
        rules.write_text(HOOK.replace("_: True", "_: False"))
        self.assertIn("property=old", self.call(fail=True))
        rules.write_text(HOOK.split("def constraints")[0])
        self.assertIn("unknown replay properties", self.call("--replay", fail=True))

    def test_existing_render_and_property_cases_do_not_change(self):
        rules = self.ep / "preflight.py"
        observed = self.root / "trace.txt"
        original = """
import hashlib

def record(row):
    with open("trace.txt", "a") as out:
        print(row, file=out)

def properties(play, st):
    return {"sample": (st.integers(0, 100000), record)}

def frames(play):
    return [12, 31]

def check_frame(play, f, image):
    record([f, hashlib.sha256(image.tobytes()).hexdigest()])
"""
        extra = """
def constraints(play, c):
    c.clearance("rail", (0, 64), lambda f: 1.0, minimum=.1)
"""
        for args in ([], ["--deep"]):
            observed.write_text("")
            rules.write_text(original)
            self.assertNotIn("constraints=", self.call(*args, "--force"))
            baseline = observed.read_bytes()
            self.assertIn(b"[31, ", baseline)
            observed.write_text("")
            rules.write_text(original + extra)
            self.assertIn("constraints=1", self.call(*args, "--force"))
            self.assertEqual(observed.read_bytes(), baseline)

    def test_bad_optional_hook_and_name_collision_fail_closed(self):
        path = self.ep / "preflight.py"
        path.write_text("def constraints(play, c): return False\n")
        self.assertIn("return None", self.call(fail=True))
        path.write_text(HOOK.replace('"old"', '"contact.grip"'))
        self.assertIn("duplicate or reserved property=contact.grip", self.call(fail=True))

    def test_legacy_renderer_still_needs_no_data_or_rules(self):
        play = fixtures.PLAY.replace("def data():", "def unused():")
        play = play.replace("    fb.use()", "    Image.new('RGB', (1,1)).save('preview.png')\n    fb.use()")
        (self.ep / "play.py").write_text(play)
        self.assertIn("data", self.call(fail=True))
        result = self.call("--legacy", "--frames", "30")
        self.assertNotIn("constraints=", result)
        self.assertFalse((self.root / "preview.png").exists())

    def test_external_foley_input_invalidates_pass(self):
        cue = self.root / "onset.txt"
        cue.write_text("3200")
        (self.ep / "preflight.py").write_text("""
from pathlib import Path

def inputs():
    return ["onset.txt"]

def constraints(play, c):
    c.foley("tap", 2, lambda: int(Path("onset.txt").read_text()), tolerance_samples=50)
""")
        self.assertIn("constraints=1", self.call())
        self.assertIn("cached", self.call())
        cue.write_text("3251")
        self.assertIn("delta=51", self.call(fail=True))
