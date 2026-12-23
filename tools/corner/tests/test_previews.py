"""Exercise preview, frame and motion tools without writing into a production."""
import json
import subprocess
import sys
import unittest

from PIL import Image
from common import CornerTestCase, TOOLS
import episode

sys.path.insert(0, str(TOOLS))
from cornerctl import motion, previews


class PreviewTests(CornerTestCase):
    def setUp(self):
        super().setUp()
        self.part = episode.make_episode(self.project)
        self.movie = self.part/'candidate.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=s=90x160:r=30:d=1',
                        '-threads', '1', '-y', str(self.movie)], check=True)
        sha = episode.sha(self.movie)
        (self.part/'candidate.sha256').write_text(sha + '  episodes/part14/candidate.mp4\n')
        (self.part/'shots.json').write_text(json.dumps(dict(frames=30, shots=[
            dict(id='a', start=0, end=17), dict(id='b', start=17, end=30)])))
        (self.part/'checks/checks.json').write_text(json.dumps(dict(sha256=sha, frames=30, shots=2,
            status='pass', failures=[], full_decode='pass')))

    def test_native_frame_and_range(self):
        proc, data = self.run_json('review', 14, '--frame', '18')
        self.assertEqual(proc.returncode, 0, proc.stdout)
        with Image.open(self.project/data['artifacts']['frame']) as image:
            self.assertEqual(image.size, (90, 160))
        _, data = self.run_json('review', 14, '--frames', '3:22:6', '--sheet')
        self.assertEqual(data['selected'], [3, 9, 15, 21])
        for arg in ('0:1:0', '0:31', '3:0'):
            self.assertEqual(self.run_cli('review', 14, '--frames', arg).returncode, 2)

    def test_preview_uses_absolute_numbers_and_resets_at_cuts(self):
        sheet, raw = previews.sidecars(self.movie, 90, 120, [
            dict(id='a', start=0, end=107), dict(id='b', start=107, end=160)])
        self.assertTrue(sheet.startswith(b'\x89PNG'))
        data = json.loads(raw)
        self.assertEqual(data['sha256'], episode.sha(self.movie))
        self.assertEqual(len(data['selected']), 12)
        self.assertEqual(data['selected'][::11], [90, 119])
        self.assertEqual([(r['start'], r['end']) for r in data['motion']], [(90,107), (107,120)])
        _, report = self.run_json('review', 14, '--jitter')
        self.assertEqual(len(report['jitter']), 2)

    def test_rehearsal_command(self):
        proc = self.run_cli('direct', 14, 'rehearse', '0,9,21', '--dry-run')
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn('sh episodes/part14/run -m cornerctl.previews 0,9,21', proc.stdout)
        self.assertEqual(self.run_cli('direct', 14, 'rehearse', '../bad').returncode, 2)


class MotionTests(unittest.TestCase):
    def test_reversals_and_smooth_drift(self):
        import numpy as np
        noise = np.random.default_rng(42).integers(0, 256, (240,270), dtype=np.uint8)
        def trend(offsets):
            frames = (np.roll(noise, shift, axis=1) for shift in offsets)
            return motion._shot(frames, 'test', 20, 20+len(offsets), 30)
        self.assertFalse(trend(range(30))['inspect'])
        self.assertFalse(trend([0]*30)['inspect'])
        self.assertTrue(trend([0,4]*15)['inspect'])

    def test_part25_opening_before_and_after_if_retained(self):
        root = TOOLS.parents[1]
        old = root/'archive/corner/part25/versions/user-notes-shake-song.mp4'
        new = root/'corner/films/part25.mp4'
        if not old.exists() or not new.exists():
            self.skipTest('archived cuts unavailable')
        shot = [dict(id='carpet', start=0, end=198)]
        self.assertTrue(motion.scan(old, shot, 0, 90)[0]['inspect'])
        self.assertFalse(motion.scan(new, shot, 0, 90)[0]['inspect'])
