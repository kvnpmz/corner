"""Failures must keep both the failing measurement and a usable log."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
import numpy as np
from unittest.mock import patch

from common import TOOLS
from cornerctl.repository import git_command
from cornerctl.verifyrun import diagnose

sys.path.insert(0, str(TOOLS.parents[1] / "corner"))
from engine import check


class Diagnostics(unittest.TestCase):
    def test_workprint_advisory_distinguishes_holds_and_hard_failures(self):
        data = np.ones((36, 6))
        data[:, 3] = 0.12
        data[24:, 3] = 0.09
        o = SimpleNamespace(count=36, draft=True, cuts=[0, 12, 24],
                            board=dict(shots=[dict(start=12, end=24, hold=True)]))
        with redirect_stdout(StringIO()):
            result = check.picture(o, data, list(range(36)))
        self.assertEqual(result["low_motion_watch"], [[1, 12]])
        self.assertEqual(result["near_freeze_ranges"], [[25, 36]])

    def test_ffmpeg_fields_are_required(self):
        summary = "  I:  -15.1 LUFS\n  Peak:  -1.5 dBFS\n"
        self.assertEqual(check.loudness_summary(summary), [-15.1, -1.5])
        for text in ("", summary.splitlines()[0], summary.replace("-1.5", "-inf"),
                     summary.replace("-15.1", "nan")):
            with self.assertRaisesRegex(ValueError, "loudness.txt"):
                check.loudness_summary(text)

    def test_loudness_sync_and_picture_fail_together(self):
        with tempfile.TemporaryDirectory() as folder:
            o = SimpleNamespace(movie="test", out=Path(folder))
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

    def test_first_line_is_the_finding(self):
        for finding in ("FAIL production: sightline error 13.24 degrees",
                        "near_freeze_ranges [[1252, 1264]]", "AssertionError: rail 1.0"):
            text = "$ command\nPASS decoded speech\nverification_seconds 19\n" + finding
            if "freeze" in finding:
                text += "\nTraceback\nValueError: Inspect report"
            self.assertEqual(diagnose(text, Path.cwd(), 1)[0], [finding])

    def test_ownership_exception_is_scoped(self):
        with patch("os.geteuid", return_value=0):
            self.assertIn("safe.directory=/workspace", git_command("/workspace/corner", "status"))
            self.assertEqual(git_command("/tmp/corner", "status"), ["git", "status"])
