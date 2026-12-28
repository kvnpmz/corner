"""The automatic early checks use the screening geometry and rehearsal motion threshold."""
import contextlib
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

import numpy as np
from PIL import Image

from common import engine_context, TOOLS

sys.path.insert(0, str(TOOLS.parents[1] / "corner/engine"))
with engine_context():
    import cut_checks
    import render_cut
    import screening


class EarlyCut(unittest.TestCase):
    def setUp(self):
        self.shots = [dict(id="first", start=0, end=4, visible=["G"]),
                      dict(id="other", start=4, end=6, visible=["M"]),
                      dict(id="last", start=6, end=10, visible=["G", "M"]),
                      dict(id="insert", start=10, end=20, visible=["G"])]
        self.play = SimpleNamespace(shots=self.shots, N=20, lenses=[None]*20,
                                    cut=[s for s in self.shots for _ in range(s["start"], s["end"])],
                                    events=[dict(id="line", speaker="G", start=0, end=20),
                                            dict(id="away", speaker="X", start=0, end=20)])
        self.craft = SimpleNamespace(HIDDEN={"insert": "back to camera"})
        self.track = SimpleNamespace(covers=lambda f, box: False, cues=[],
                                     hidden=lambda f, h, w: np.zeros((h, w), bool))
        self.enterContext(patch.object(screening, "faces", return_value=lambda k, f: dict(mouth=f, talk=.3)))
        self.enterContext(patch.object(screening, "project", return_value=(100, 100)))

    def test_count_across_cuts_excludes_inserts_and_offscreen_speech(self):
        screening.check_mouths(self.play, self.craft, self.track)
        self.play.events[0]["end"] = 9
        with self.assertRaisesRegex(ValueError, "line: mouth in first, last visible for 7 frames, need 8"):
            screening.check_mouths(self.play, self.craft, self.track)
        self.craft.check_mouth = Mock()
        screening.check_mouths(self.play, self.craft, self.track)
        self.craft.check_mouth.assert_not_called()

    def test_caption_exclusion_agrees_with_screening(self):
        self.track.covers = lambda f, box: f == 6 and box == (38, 69, 162, 131)
        samples = screening.Mouths(self.play, self.craft, self.track)
        rows = [row for f in range(20) for row in samples.at(f)]
        self.assertEqual(len(rows), 7)
        self.assertEqual(samples.covered(), {"line"})
        self.assertEqual(samples.measured(), [])
        screening.check_mouths(self.play, self.craft, self.track)

    def test_changed_shot_and_shared_edit(self):
        data = dict(shots=dict(shots=self.shots), cameras=dict(frames=list(range(20))),
                    animation=dict(columns=["jaw"], actors={"M": [[0] for _ in range(20)]}, silent={}))
        receipt = dict(inputs={"staging.py": "old"}, tooling={})
        def key():
            return cut_checks.fingerprint(data, receipt, self.track)
        prior = key()
        self.assertEqual(cut_checks.changed(None, prior), [])
        self.assertEqual(cut_checks.changed(prior, key()), [])
        data["cameras"]["frames"][5] = 100
        self.assertEqual(cut_checks.changed(prior, key()), ["other"])
        data["beats"] = {"nod": dict(start=4, end=7)}
        self.assertEqual(cut_checks.changed(prior, key()), ["other", "last"])
        data["animation"]["actors"]["M"][9][0] = .2
        self.track.cues.append(dict(start=10, end=14, box=[1, 2, 3, 4]))
        self.assertEqual(cut_checks.changed(prior, key()), ["other", "last", "insert"])
        receipt["inputs"]["staging.py"] = "new"
        self.assertEqual(cut_checks.changed(prior, key()), ["other", "last", "insert", "first"])

    def test_motion_resets_at_cuts_and_handles_long_shots(self):
        self.shots[-1]["end"] = 300
        self.play.cut.extend([self.shots[-1]] * 280)
        colours = [0]*10 + [255]*290

        @contextlib.contextmanager
        def studio(play, frames, width, samples):
            self.assertEqual((width, samples), (360, 0))
            def image(f):
                im = Image.new("RGB", (180, 320), (colours[f],)*3)
                if f == 275:
                    im.paste("black", (0, 0, 90, 320))
                return im
            yield None, ((f, image(f)) for f in frames), {}

        self.track.hidden = lambda f, h, w: (np.indices((h, w))[1] < 90) & (f == 275)
        with patch.object(cut_checks.movie, "studio", studio):
            cut_checks.jumps(self.play, self.track, ["last", "insert"])
            colours[270] = 230
            cut_checks.jumps(self.play, self.track, ["insert"])
            colours[270] = 229
            with self.assertRaisesRegex(ValueError, "insert.*frames 270 to 271"):
                cut_checks.jumps(self.play, self.track, ["insert"])

    def test_only_passed_pictures_advance_the_comparison(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            path, last = dest / "candidate.mp4", dest / "last-picture.json"
            path.write_bytes(b"movie")
            record = dict(direction="new")
            sha = render_cut.sound.digest(path)
            render_cut.sound.dump(dest / "render.json", dict(movie=sha, direction="new"))
            with patch.object(cut_checks, "LAST", last):
                for status in ("fail", "pass"):
                    render_cut.sound.dump(dest / "checks.json", dict(status=status, full_decode="pass", sha256=sha))
                    cut_checks.remember(record, dest, path)
                    self.assertEqual(last.exists(), status == "pass")
                path.write_bytes(b"replaced")
                cut_checks.remember(dict(record, extra=True), dest, path)
                self.assertEqual(cut_checks.directed.read(last), record)

    def test_failure_ends_the_sibling_before_rendering(self):
        for failed in (0, 1):
            children = [Mock(pid=101), Mock(pid=102)]
            for i, child in enumerate(children):
                child.poll.return_value = child.returncode = 1 if failed == i else None
            with patch("subprocess.Popen", side_effect=children) as launch, patch("cornerctl.util.end_all") as end:
                with self.assertRaisesRegex(ValueError, "review failed"):
                    render_cut.run_checks(["verify"], {}, ["last"])
                self.assertEqual(launch.call_args_list[0].args[0][-2:], ["engine/cut_checks.py", "last"])
                end.assert_called_once_with(children[1-failed].pid)
                children[1-failed].wait.assert_called_once()
