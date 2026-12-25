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


class LiveScene(unittest.TestCase):
    def test_first_rehearsal_uses_one_compilation_for_paint_and_playback(self):
        from types import SimpleNamespace
        from unittest.mock import Mock, patch

        inputs = {"staging.py": "new"}
        bundle = {"direction.json": json.dumps(dict(inputs=inputs)), "candidate.srt": b""}
        directed = SimpleNamespace(compile_scene=lambda: (bundle, {}, {}))
        player = SimpleNamespace(data=Mock(side_effect=[ValueError('run corner build N prep'), None]), shots=[])
        painter = SimpleNamespace(build=lambda **kw: kw["inputs"])
        with patch.dict(sys.modules, directed=directed, play=player, castmaps=painter,
                        subtitles=SimpleNamespace(Track=lambda *a: [], read=lambda text: [])):
            self.assertFalse(previews.scene()[2])
            self.assertEqual(painter.build(), directed.load()["direction"]["inputs"])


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

    def test_failed_workprint_can_only_be_viewed_as_a_diagnostic(self):
        import shutil
        folder = self.part/'work/early/night'
        (folder/'checks').mkdir(parents=True, exist_ok=True)
        path = folder/'workprint.mp4'
        shutil.copy(self.movie, path)
        checks = self.part/'checks/checks.json'
        row = json.loads(checks.read_bytes())
        row.update(status='fail', failures=['suspect_exposure'])
        for target in (checks, folder/'checks/checks.json'):
            target.write_text(json.dumps(row))
        args = ['review', 14, '--frames', '12:13:1', '--sheet']
        proc, data = self.run_json(*args, '--movie', path)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertTrue(data['failed_preview'])
        self.assertNotIn('checks', data['artifacts'])
        self.assertEqual(self.run_cli(*args).returncode, 3)
        self.assertEqual(self.run_cli('review', 14, '--movie', path).returncode, 3)
        self.assertEqual(self.run_cli(*args, '--movie', path, '--checks', checks).returncode, 3)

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
        self.assertEqual(self.run_cli('direct', 14, 'eyes', 'a,b', '--dry-run').returncode, 0)
        self.assertEqual(self.run_cli('direct', 14, 'eyes', '--dry-run').returncode, 2)
        proc = self.run_cli('direct', 14, 'rehearse', '0,9,21', '--dry-run')
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn('sh episodes/part14/run -m cornerctl.previews 0,9,21', proc.stdout)
        self.assertEqual(self.run_cli('direct', 14, 'rehearse', '../bad').returncode, 2)

    def test_caption_samples_follow_continuations_and_neighbouring_cuts(self):
        from types import SimpleNamespace
        play = SimpleNamespace(N=40, shots=[dict(id='shot', start=9, end=27)])
        track = SimpleNamespace(cues=[dict(start=0, end=14), dict(start=19, end=35)])
        self.assertEqual(previews.caption_frames(play, track, 'shot'), [8, 9, 11, 13, 19, 23, 26, 27])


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
