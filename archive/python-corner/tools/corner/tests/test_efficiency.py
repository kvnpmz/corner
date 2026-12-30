"""Development speedups must never turn a stale development result into a gate."""

import json
import shutil
import subprocess
import unittest

from common import CornerTestCase, TOOLS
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


CALLS = {
    'engine/ledger.py': ('def tally(k):\n    return k\n\n\nclass Book:\n    def page(self):\n'
                         '        return self.tip()\n\n    def tip(self):\n        return 1\n\n\nTOTAL = tally(0)\n'),
    'engine/stage.py': 'import ledger\nledger.tally(1)\nledger.Book().tip()\n',
    'engine/alias.py': 'import ledger as books\n\n\ndef count():\n    return books.tally(2)\n',
    'engine/direct.py': 'from ledger import tally as total\ntotal(3)\n',
    'engine/hub.py': 'from ledger import *\n',
    'engine/leaf.py': 'from hub import *\ntally(4)\n',
    'engine/dyn.py': 'import ledger\ngetattr(ledger, "tally")(5)\n',
    'engine/other.py': 'import ledger\n\n\ndef tally(k):\n    return k\n\n\ntally(9)\n',
    'engine/third.py': 'import other\nother.tally(9)\nother.Book().tip()\n',
    'engine/sound.py': 'def render(mix):\n    return mix.balance(1)\n',
    'episodes/part18/staging.py': 'import ledger\nledger.tally(6)\n',
    'episodes/part18/work/snap.py': 'import ledger\nledger.tally(0)\n',
    'episodes/part18/mix.py': 'def balance(session):\n    return session\n',
    'episodes/part18/play.py': 'import mix\nmix.balance(2)\n',
    'episodes/part19/mix.py': 'def balance(session):\n    return session\n',
    'episodes/part19/play.py': 'import mix\nmix.balance(3)\n',
}
TALLY = [
    '8 calls in 8 files: 6 engine, 1 episodes/part18, 1 tools/corner',
    'engine/ledger.py:13 <module>: TOTAL = tally(0)',
    '../tools/corner/tests/test_probe.py:2 <module>: ledger.tally(7)',
    'engine/alias.py:5 count: return books.tally(2)',
    'engine/direct.py:2 <module>: total(3)',
    'engine/dyn.py:2 <module>: getattr(ledger, "tally")(5)',
    'engine/leaf.py:2 <module>: tally(4)',
    'engine/stage.py:2 <module>: ledger.tally(1)',
    'episodes/part18/staging.py:2 <module>: ledger.tally(6)',
]
GUESS = '~ marks a call matched by name alone, its receiver unresolved'


class CallerTests(CornerTestCase):
    def setUp(self):
        super().setUp()
        tools = self.tmp / 'tools/corner'
        shutil.copytree(TOOLS / 'cornerctl', tools / 'cornerctl', ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copy(TOOLS / 'corner', tools / 'corner')
        (tools / 'tests').mkdir()
        (tools / 'tests/test_probe.py').write_text('import ledger\nledger.tally(7)\n')
        for name, text in CALLS.items():
            (self.project / name).parent.mkdir(parents=True, exist_ok=True)
            (self.project / name).write_text(text)

    def callers(self, file, name):
        proc, data = self.run_json('inspect', file, '--callers', name, '--budget', '4000')
        self.assertEqual(proc.returncode, 0, data)
        return data['content'].splitlines()

    def test_calls_resolve_on_the_runner_path(self):
        self.assertEqual(self.callers('engine/ledger.py', 'tally'), TALLY)
        self.assertEqual(self.callers('engine/other.py', 'tally'), [
            '2 calls in 2 files: 2 engine', 'engine/other.py:8 <module>: tally(9)',
            'engine/third.py:2 <module>: other.tally(9)'])
        self.assertEqual(self.callers('engine/ledger.py', 'Book.tip'), [
            '2 calls in 2 files: 2 engine', GUESS, 'engine/ledger.py:7 Book.page: return self.tip()',
            '~engine/stage.py:3 <module>: ledger.Book().tip()'])

    def test_episode_definitions_search_their_own_episode(self):
        self.assertEqual(self.callers('episodes/part18/mix.py', 'balance'), [
            '2 calls in 2 files: 1 engine, 1 episodes/part18', GUESS,
            '~engine/sound.py:2 render: return mix.balance(1)', 'episodes/part18/play.py:2 <module>: mix.balance(2)'])

    def test_imported_names_point_at_their_definition(self):
        for file, name, note in [
                ('engine/direct.py', 'total', 'total is imported here from engine/ledger.py, where it is named tally'),
                ('engine/leaf.py', 'tally', 'tally is imported here from engine/ledger.py')]:
            with self.subTest(file=file):
                self.assertEqual(self.callers(file, name), [note] + TALLY)
        self.assertEqual(self.callers('engine/stage.py', 'missing'), [
            'missing is not defined in engine/stage.py; call sites in this file only', 'No matches'])


class ReuseTests(CornerTestCase):
    def setUp(self):
        super().setUp()
        self.part = episode.make_episode(self.project)
        self.input = self.project / 'cast.asset'
        self.input.write_text('first')
        self.output = self.project / 'episodes/part14/checks/extra-ran'
        self.rule = self.part / 'verify-inputs.toml'
        self.rule.write_text('[checks."episode/test_extra"]\ninputs = ["cast.asset"]\n'
                             'outputs = ["episodes/part14/checks/extra-ran"]\ngpu = false\n')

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
        failure=self.run_cli('verify',14,'--only','episode','--changed')
        self.assertEqual(failure.returncode,3,failure.stdout)
        self.assertIn('wiring',failure.stdout)

    def test_failed_attempt_clears_previous_pass(self):
        script = self.part / 'test_extra.py'
        original = script.read_bytes()
        self._verify('--changed')
        script.write_text('raise RuntimeError("deliberate failure")')
        proc = self.run_cli('verify', 14, '--only', 'episode', '--changed')
        self.assertEqual(proc.returncode, 1)
        script.write_bytes(original)
        self.assertEqual(self._verify('--changed')['reused'], 0)

    def test_release_guards(self):
        for flags in [('--changed', '--only', 'release'), ('--changed', '--full'),
                      ('--full', '--only', 'standard')]:
            self.assertEqual(self.run_cli('verify', 14, *flags).returncode, 2)
        proc, data = self.run_json('verify', 14, '--full', '--dry-run')
        self.assertEqual(data['groups'], ['standard', 'episode', 'release'])
        probes = [s for s in data['plan'] if s['name'].startswith('video-')]
        self.assertEqual(len(probes), 2)
        self.assertTrue(all('--force' in s['argv'] for s in probes))
        episode.write_script(self.project / 'episodes/part14/checks/release/state.json', '{}')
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
        (self.part/'smoke.py').write_text("import os\nassert os.getenv('CORNER_FRESH'), 'kept answers'\nprint('smoke ok')\n")
        episode.bind_cli(self.project,14)
        proc = self.run_cli('verify', 14, '--only', 'standard', '--wait', 60, timeout=90)
        self.assertIn('kept answers', proc.stdout)
        self._verify('--changed')
        proc, result = self.run_json('verify', 14, '--full', '--wait', 60, timeout=90)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual(result['verify']['reused'], 0)
        self.assertIn('preflight', [s['name'] for s in result['verify']['steps']])


class MovieTests(CornerTestCase):
    def setUp(self):
        super().setUp()
        self.part = episode.make_episode(self.project)
        self.out = self.project / 'episodes/part14'
        self.video = self.out / 'candidate.mp4'
        self.board = self.part / 'shots.json'
        self.board.write_text(json.dumps(dict(frames=6, shots=[
            dict(id='arrival', start=0, end=2), dict(id='turn', start=2, end=6)])))
        self.checks = self.out / 'checks/checks.json'
        self.checks.parent.mkdir(exist_ok=True)
        self.info = dict(shots=2, frames=6, status='pass', failures=[], full_decode='pass',
                         integrated_LUFS=-15, true_peak_dBTP=-3,
                         sync_windows=[dict(delay_samples=1, correlation=.99)] * 3,
                         noncut_extrema_frame_value=dict(motion=[[0, 0], [4, 20]]))
        self._bind()

    def _bind(self):
        self.info['sha256'] = episode.sha(self.video)
        (self.out / 'candidate.sha256').write_text(self.info['sha256'] + '  episodes/part14/candidate.mp4\n')
        self.checks.write_text(json.dumps(self.info))

    def test_selection_uses_episode_data(self):
        (self.part / 'events.json').write_text('{"events":[{"frame":1},{"frame":4}]}')
        for flags, expected in [(('--shot', 'turn'), [2, 4, 5]), (('--overview',), [1, 4]),
                                (('--motion',), [0, 1, 3, 4, 5]), (('--frames', '2,5,0'), [0, 2, 5]),
                                (('--frames', '0,turn'), [0, 2, 4, 5]), (('--frames', '1:5:2', '--wide'), [1, 3]),
                                (('--contacts', '--events', 'episodes/part14/events.json'), [1, 4])]:
            with self.subTest(flags=flags):
                proc, data = self.run_json('review', 14, *flags, '--sheet', '--dry-run')
                self.assertEqual(proc.returncode, 0, proc.stdout)
                self.assertEqual(data['selected'], expected)
                self.assertFalse((self.project / data['artifacts']['sheet']).exists())
        self.assertEqual(self.run_cli('review', 14, '--frames', '6').returncode, 2)
        self.assertEqual(self.run_cli('review', 14, '--shot', 'unknown').returncode, 2)

    def test_evidence_stale_or_failed(self):
        self.assertEqual(self.run_cli('evidence', 14, '--check-audio').returncode, 3)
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
        self.assertFalse((self.out / 'checks/evidence').exists())

    def test_archives_and_guards(self):
        proc = self.run_cli('evidence', 14, '--archive-iteration', 'A')
        self.assertEqual(proc.returncode, 0, proc.stdout)
        dest = self.out / 'versions/A.mp4'
        self.assertEqual(dest.read_bytes(), self.video.read_bytes())
        self.assertEqual(list(dest.parent.iterdir()), [dest])
        self.assertEqual(self.run_cli('evidence', 14, '--archive-iteration', 'A').returncode, 3)
        episode.bind_cli(self.project,14)
        self.assertEqual(self.run_cli('evidence', 14, '--snapshot', '../bad').returncode, 2)
        self.assertEqual(self.run_cli('evidence', 14, '--snapshot', 'first').returncode, 0)
        self.assertTrue((self.out / 'checks/evidence/first/report.json').is_file())
        archived = self.run_cli('review', 14, '--movie', 'episodes/part14/versions/A.mp4')
        self.assertEqual(archived.returncode, 0, archived.stdout)
        (self.out / 'work').mkdir(exist_ok=True)
        (self.out / 'work/comparisons').symlink_to(self.tmp, target_is_directory=True)
        self.assertEqual(self.run_cli('review', 14, '--sheet', '--dry-run').returncode, 3)
        (self.project / 'films/part14.mp4').write_bytes(self.video.read_bytes())
        self.assertEqual(self.run_cli('evidence', 14, '--snapshot', 'post').returncode, 3)
        self.assertEqual(self.run_cli('evidence', 14, '--report').returncode, 3)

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
        other = self.out / 'versions/initial.mp4'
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
