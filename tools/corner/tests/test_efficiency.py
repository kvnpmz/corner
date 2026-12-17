"""Development speedups must never turn a stale development result into a gate."""

import json
import shutil
import subprocess
import unittest

from common import CornerTestCase
import episode


class InspectTests(CornerTestCase):
    def setUp(self):
        super().setUp()
        self.src = self.project / 'scene.py'
        self.src.write_text('"""An example."""\nimport math\nclass Rig:\n'
                            '    @staticmethod\n    def pose(value):\n'
                            '        return math.floor(value)\nraise Exception("do not import")\n')

    def test_static_inspection(self):
        for option, expected in [(('--summary',), 'An example.'), (('--outline',), 'Rig.pose(value)'),
                                 (('--imports',), 'import math'), (('--callers', 'floor'), '6 Rig.pose'),
                                 (('--symbol', 'Rig.pose'), '4     @staticmethod')]:
            with self.subTest(option=option):
                proc = self.run_cli('inspect', 'scene.py', *option)
                self.assertEqual(proc.returncode, 0, proc.stdout)
                self.assertIn(expected, proc.stdout)
        _, data = self.run_json('inspect', 'scene.py', '--if-sha', episode.sha(self.src)[:12])
        self.assertTrue(data['unchanged'])
        self.assertNotIn('Rig.pose', str(data))

    def test_bounded_pages_and_diffs(self):
        (self.project / 'old.py').write_bytes(self.src.read_bytes())
        self.src.write_text('def new():\n' + '    pass\n' * 24)
        proc = self.run_cli('inspect', 'scene.py', '--changed', '--base', 'old.py')
        self.assertIn('+def new()', proc.stdout)
        proc, page = self.run_json('inspect', 'scene.py', '--symbol', 'new', '--budget', '64', '--page', '2')
        self.assertEqual(page['page'], 2)
        self.assertLessEqual(len(page['content']), 192)
        self.assertIn('25     pass', page['content'])
        proc = self.run_cli('inspect', 'scene.py', '--symbol', 'new', '--page', '2')
        self.assertIn('13     pass', proc.stdout)
        self.assertLessEqual(len(page['summary']), 14)
        self.assertEqual(self.run_cli('inspect', 'scene.py', '--budget', '0').returncode, 2)
        self.assertEqual(self.run_cli('inspect', '../fake_check.py').returncode, 3)


class ReuseTests(CornerTestCase):
    def setUp(self):
        super().setUp()
        self.part = episode.make_episode(self.project)
        self.input = self.project / 'cast.asset'
        self.input.write_text('first')
        self.output = self.project / 'out/part14/extra-ran'
        self.rule = self.part / 'verify-inputs.toml'
        self.rule.write_text('[checks."episode/test_extra"]\ninputs = ["cast.asset"]\n'
                             'outputs = ["out/part{n}/extra-ran"]\ngpu = false\n')

    def _verify(self, *args):
        p, data = self.run_json('verify', 14, '--only', 'episode', *args)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        return data['verify']

    def test_only_declared_steps_and_unchanged_inputs_reuse(self):
        proc, plan = self.run_json('verify', 14, '--changed', '--dry-run')
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual(plan['groups'], ['standard', 'episode'])
        self.assertFalse(self.output.exists())
        self.assertEqual(self._verify('--changed')['reused'], 0)
        second = self._verify('--changed')
        self.assertEqual([s['name'] for s in second['steps'] if s.get('reused')], ['test_extra'])
        self.input.write_text('second')
        self.assertEqual(self._verify('--changed')['reused'], 0)
        self.output.write_text('tampered')
        self.assertEqual(self._verify('--changed')['reused'], 0)
        self.output.unlink()
        self.assertEqual(self._verify('--changed')['reused'], 0)
        (self.project / 'engine/rig.py').write_text('SPINE = 99')
        self.assertEqual(self._verify('--changed')['reused'], 0)
        self.assertEqual(self._verify('--changed')['reused'], 1)
        self.assertEqual(self._verify()['reused'], 0)
        self.assertFalse(self._verify()['changed'])

    def test_bad_or_missing_declarations_run_fresh(self):
        self._verify('--changed')
        self.input.unlink()
        self.assertEqual(self._verify('--changed')['reused'], 0)
        self.rule.write_text('not a toml document')
        report = self._verify('--changed')
        self.assertEqual(report['reused'], 0)
        self.assertIn('invalid verify-inputs', str(report['notes']))

    def test_failed_attempt_clears_previous_pass(self):
        script = self.part / 'test_extra.py'
        original = script.read_bytes()
        self._verify('--changed')
        script.write_text('raise RuntimeError("deliberate failure")')
        proc = self.run_cli('verify', 14, '--only', 'episode', '--changed')
        self.assertEqual(proc.returncode, 1)
        script.write_bytes(original)
        self.assertEqual(self._verify('--changed')['reused'], 0)

    def test_release_and_frozen_guards(self):
        for flags in [('--changed', '--only', 'release'), ('--changed', '--full'),
                      ('--full', '--only', 'standard')]:
            self.assertEqual(self.run_cli('verify', 14, *flags).returncode, 2)
        proc, data = self.run_json('verify', 14, '--full', '--dry-run')
        self.assertEqual(data['groups'], ['standard', 'episode', 'release'])
        self.assertIn('--force', data['plan'][0]['argv'])
        (self.part / 'frozen').mkdir()
        self.assertEqual(self.run_cli('verify', 14, '--changed').returncode, 3)

    def test_development_job_cannot_satisfy_fresh_request(self):
        test = self.part / 'test_extra.py'
        test.write_text('import time\ntime.sleep(1.0)\n' + test.read_text())
        args = ('verify', 14, '--only', 'episode', '--changed')
        proc = self.run_cli(*args, '--detach')
        self.assertIn('state=running', proc.stdout)
        try:
            fresh = self.run_cli('verify', 14, '--only', 'episode')
            self.assertEqual(fresh.returncode, 3, fresh.stdout)
            self.assertIn('--changed --only episode', self.run_cli('status', 14, '--brief').stdout)
        finally:
            result = self.run_cli(*args)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn('(attached)', result.stdout)
        brief = self.run_cli('status', 14, '--brief').stdout
        self.assertIn('development', brief)
        self.assertIn('run fresh candidate checks: corner verify 14', brief)
        self.assertIn('run fresh candidate checks: corner verify 14', self.run_cli('status', 14).stdout)

    def test_fresh_results_have_no_reuse(self):
        self._verify('--changed')
        proc, result = self.run_json('verify', 14, '--full')
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual(result['verify']['reused'], 0)
        self.assertIn('preflight', [s['name'] for s in result['verify']['steps']])


class MovieTests(CornerTestCase):
    def setUp(self):
        super().setUp()
        self.part = episode.make_episode(self.project)
        self.out = self.project / 'out/part14'
        self.video = self.out / 'candidate.mp4'
        self.board = self.part / 'shots.json'
        self.board.write_text(json.dumps(dict(frames=6, shots=[
            dict(id='arrival', start=0, end=2), dict(id='turn', start=2, end=6)])))
        self.checks = self.out / 'candidate/checks.json'
        self.checks.parent.mkdir()
        self.info = dict(shots=2, frames=6, status='pass', failures=[], full_decode='pass',
                         integrated_LUFS=-15, true_peak_dBTP=-3,
                         sync_windows=[dict(delay_samples=1, correlation=.99)] * 3,
                         noncut_extrema_frame_value=dict(motion=[[0, 0], [4, 20]]))
        self._bind()

    def _bind(self):
        self.info['sha256'] = episode.sha(self.video)
        (self.out / 'candidate.sha256').write_text(self.info['sha256'] + '  out/part14/candidate.mp4\n')
        self.checks.write_text(json.dumps(self.info))

    def test_selection_uses_episode_data(self):
        (self.part / 'events.json').write_text('{"events":[{"frame":1},{"frame":4}]}')
        for flags, expected in [(('--shot', 'turn'), [2, 4, 5]), (('--overview',), [1, 4]),
                                (('--motion',), [0, 1, 3, 4, 5]), (('--frames', '2,5,0'), [0, 2, 5]),
                                (('--contacts', '--events', 'part14/events.json'), [1, 4])]:
            with self.subTest(flags=flags):
                proc, data = self.run_json('review', 14, *flags, '--sheet', '--dry-run')
                self.assertEqual(proc.returncode, 0, proc.stdout)
                self.assertEqual(data['selected'], expected)
                self.assertFalse((self.project / data['artifacts']['sheet']).exists())
        self.assertEqual(self.run_cli('review', 14, '--frames', '6').returncode, 2)
        self.assertEqual(self.run_cli('review', 14, '--shot', 'unknown').returncode, 2)

    def test_evidence_stale_or_failed(self):
        self.assertEqual(self.run_cli('evidence', 14, '--check-audio').returncode, 0)
        self.info['sync_windows'][0]['correlation'] = .6
        self._bind()
        self.assertEqual(self.run_cli('evidence', 14, '--check-audio').returncode, 1)
        self.video.write_bytes(b'changed')
        self.assertEqual(self.run_cli('review', 14).returncode, 3)
        (self.out / 'candidate.sha256').write_text(episode.sha(self.video))
        self.assertEqual(self.run_cli('evidence', 14, '--snapshot', 'bad').returncode, 3)
        self.info['status'] = 'fail'
        self._bind()
        self.assertEqual(self.run_cli('evidence', 14).returncode, 3)
        self.assertFalse((self.out / 'verification/evidence').exists())

    def test_archives_and_guards(self):
        proc = self.run_cli('evidence', 14, '--archive-iteration', 'A')
        self.assertEqual(proc.returncode, 0, proc.stdout)
        dest = self.out / 'iterations/A'
        self.assertEqual((dest / 'candidate.mp4').read_bytes(), self.video.read_bytes())
        self.assertEqual((dest / 'checks.json').read_bytes(), self.checks.read_bytes())
        self.assertEqual(self.run_cli('evidence', 14, '--archive-iteration', 'A').returncode, 3)
        self.assertEqual(self.run_cli('evidence', 14, '--snapshot', '../bad').returncode, 2)
        self.assertEqual(self.run_cli('evidence', 14, '--snapshot', 'first').returncode, 0)
        self.assertTrue((self.out / 'verification/evidence/first/report.json').is_file())
        saved = self.board.read_bytes()
        self.board.write_text('{}')
        archived = self.run_cli('review', 14, '--movie', 'out/part14/iterations/A/candidate.mp4')
        self.assertEqual(archived.returncode, 0, archived.stdout)
        self.board.write_bytes(saved)
        (self.out / 'comparisons').symlink_to(self.tmp, target_is_directory=True)
        self.assertEqual(self.run_cli('review', 14, '--sheet', '--dry-run').returncode, 3)
        (self.project / 'out/part14.mp4').write_bytes(self.video.read_bytes())
        self.assertEqual(self.run_cli('evidence', 14, '--snapshot', 'post').returncode, 3)
        self.assertEqual(self.run_cli('evidence', 14, '--report').returncode, 0)

    def test_delivery_matches_the_checked_candidate(self):
        delivery = self.out / 'delivery'
        delivery.mkdir()
        (self.out / 'release').mkdir()
        approved = dict(status='ok', approved_sha256=episode.sha(self.video))
        steps = dict(approve=approved, deliver=dict(status='ok'))
        (self.out / 'release/state.json').write_text(json.dumps(dict(episode=14, steps=steps)))
        master = self.out.with_suffix('.mp4')
        master.write_bytes(self.video.read_bytes())
        copy = delivery / master.name
        copy.write_bytes(self.video.read_bytes())
        (delivery / 'SHA256SUMS').write_text(episode.sha(copy) + '  part14.mp4\n')
        args = ('evidence', 14, '--check-delivery')
        self.assertEqual(self.run_cli(*args).returncode, 0)
        copy.write_bytes(b'changed')
        self.assertEqual(self.run_cli(*args).returncode, 1)
        master.write_bytes(b'changed')
        self.assertEqual(self.run_cli(*args).returncode, 3)

    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'needs ffmpeg and ffprobe')
    def test_decode_compare_and_crop(self):
        def generate(color):
            subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=blue:s=64x64:r=6:d=1',
                            '-vf', f"drawbox=color={color}:t=fill:enable='gte(n,2)'",
                            '-threads', '1', '-c:v', 'libx264', '-qp', '0', '-y', str(self.video)],
                           check=True)
            self._bind()

        generate('blue')
        self.assertEqual(self.run_cli('evidence', 14, '--archive-iteration', 'initial').returncode, 0)
        generate('red')
        proc, report = self.run_json('review', 14, '--changes', '--crop', '0,0,48,48')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(report['comparison']['ranges'], [[2, 6]])
        self.assertEqual(report['comparison']['changed_shots'], ['turn'])
        self.assertFalse(report['comparison']['audio_changed'])
        self.assertTrue((self.project / report['artifacts']['sheet']).read_bytes().startswith(b'\x89PNG'))
        self.assertEqual(report['comparison']['hash_lists_reused'], 0)
        _, again = self.run_json('review', 14, '--changes')
        self.assertEqual(again['comparison']['hash_lists_reused'], 2)
        generate('yellow')
        _, changed = self.run_json('review', 14, '--changes')
        self.assertEqual(changed['comparison']['hash_lists_reused'], 1)
        other = self.out / 'iterations/initial/candidate.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=green:s=64x64:r=6:d=1',
                        '-threads', '1', '-y', str(other)], check=True)
        _, changed = self.run_json('review', 14, '--changes')
        self.assertEqual(changed['comparison']['hash_lists_reused'], 1)
        self.assertEqual(changed['comparison']['ranges'], [[0, 6]])
        for path in (self.tmp / 'cache/review').glob('*.hashes'):
            path.write_bytes(b'broken cache')
        _, changed = self.run_json('review', 14, '--changes')
        self.assertEqual(changed['comparison']['hash_lists_reused'], 0)
        self.assertEqual(self.run_cli('review', 14, '--crop', '1,0,64,64').returncode, 2)
