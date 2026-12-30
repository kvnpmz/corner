"""Failures must keep both the failing measurement and a usable log."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from common import TOOLS
from cornerctl.repository import git_command
from cornerctl.verifyrun import diagnose, look

sys.path.insert(0, str(TOOLS.parents[1] / "corner"))
from engine import check


class Diagnostics(unittest.TestCase):
    def test_ffmpeg_fields_are_required(self):
        summary = "  I:  -15.1 LUFS\n  Peak:  -1.5 dBFS\n"
        self.assertEqual(check.loudness_summary(summary), [-15.1, -1.5])
        for text in ("", summary.splitlines()[0], summary.replace("-1.5", "-inf"),
                     summary.replace("-15.1", "nan")):
            with self.assertRaisesRegex(ValueError, "loudness.txt"):
                check.loudness_summary(text)

    def test_loudness_sync_and_picture_fail_together(self):
        with tempfile.TemporaryDirectory() as folder:
            o = SimpleNamespace(movie="test", out=Path(folder), count=20, ep="part26", draft=False)
            values = dict(editorial={}, streams=dict(frames=1), review=None,
                          decode=([], dict(integrated_LUFS=-20, true_peak_dBTP=-0.5)),
                          sync=dict(sync_windows=[dict(delay_samples=2, correlation=0.8)],
                                    pcm_to_aac_delay_samples=[2]),
                          picture=dict(noncut_extrema_frame_value={}, near_freeze_ranges=[[2, 14]],
                                       large_changes=[], unexpected_duplicates=[], suspect_exposure=[]))
            for name, result in values.items():
                self.enterContext(patch.object(check, name, return_value=result))
            out = StringIO()
            with redirect_stdout(out), self.assertRaisesRegex(ValueError, "Inspect"):
                check.verify(o)
            report = json.loads((o.out / "checks.json").read_text())
            self.assertEqual(report["status"], "fail")
            self.assertEqual(len(report["failures"]), 3)
            for name in report["failures"]:
                self.assertIn("FAIL " + name, out.getvalue())
            self.assertIn("the picture never changes, frames 2 to 13. See corner review 26 --frames 2:14:1 --sheet",
                          out.getvalue())

    def test_a_failure_that_names_frames_comes_with_the_command_that_shows_them(self):
        text = ("FAIL clearance frames 12-40: G hand and mug overlap 4.2 mm, deepest at (0.1, 1.0, 0.2), worst at 27\n"
                "FAIL clearance frame 3 M shoes and floor: sole 9.0 mm below the floor\nPASS frame 99\n")
        self.assertEqual(look(text, 26, False), "corner direct 26 rehearse 3,12,27,40")
        self.assertEqual(look("ValueError: frames 100 to 163: the scene moves", 26, True),
                         "corner review 26 --frames 100,163 --sheet")
        for text in ("FAIL large_changes frames 9. See corner review 26 --frames 8,9 --sheet", "FAIL no numbers here"):
            self.assertIsNone(look(text, 26, True))
        pictures = check.pictured(SimpleNamespace(count=90, ep="part26", draft=False), "large_changes", [9, 40, 41])
        self.assertEqual(pictures, "the picture jumps inside a shot, frames 9, 40 to 41. "
                                   "See corner review 26 --frames 8,9,39,40,41 --sheet")

    def test_first_line_is_the_finding(self):
        for finding in ("FAIL production: sightline error 13.24 degrees",
                        "near_freeze_ranges [[1252, 1264]]", "AssertionError: rail 1.0"):
            text = "$ command\nPASS decoded speech\nverification_seconds 19\n" + finding
            if "freeze" in finding:
                text += "\nTraceback\nValueError: Inspect report"
            self.assertEqual(diagnose(text, Path.cwd(), 1)[0], [finding])

    def test_ownership_exception_is_scoped(self):
        with patch("os.geteuid", return_value=0):
            self.assertIn("safe.directory=/workspace", git_command("/workspace/archive/python-corner/corner", "status"))
            self.assertEqual(git_command("/tmp/corner", "status"), ["git", "--no-optional-locks", "status"])
