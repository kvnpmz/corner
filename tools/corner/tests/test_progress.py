"""What a long job says about itself, waiting for one of its stages, and stopping it."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest

from common import CORNER, TOOLS, VENV_PY, CornerTestCase, stamped

sys.path.insert(0, str(TOOLS))
from cornerctl import progress  # noqa: E402
from cornerctl.util import alive  # noqa: E402

CANDIDATE = ['PASS sources 0 changes at 1', 'PASS conform 0 changes at 1', 'Verifying standard,episode',
             'RUN  1/6 standard direction-ready', 'VERIFY ok passed=6', 'PASS clearance 12 figure frames', '0 0.22', '100 1.73',
             'PASS pipeline workers=3', 'PASS candidate episodes/part12/candidate.mp4 1510', 'Verifying all',
             'VERIFY ok passed=12', 'PASS clearance 12 figure frames']


class StageTests(unittest.TestCase):
    def follow(self, lines):
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder)/'job.log'
            stages, seen = progress.Stages(log), []
            self.assertFalse(stages.update())
            with log.open('a') as handle:
                for line in lines:
                    handle.write(line[:4])
                    handle.flush()
                    stages.update()
                    handle.write(line[4:] + '\n')
                    handle.flush()
                    if stages.update():
                        seen.append((line, next(reversed(stages.began))))
            return seen

    def test_each_stage_begins_once_and_never_goes_back(self):
        self.assertEqual(self.follow(CANDIDATE), [(CANDIDATE[2], 'scene'), (CANDIDATE[5], 'drawing'), (CANDIDATE[9], 'movie')])
        again = ['PASS reuse pre-render checks', 'PASS clearance 12', 'PASS reuse candidate episodes/part12/candidate.mp4', 'Verifying all']
        self.assertEqual([stage for _, stage in self.follow(again)], ['drawing', 'movie'])
        self.assertEqual(self.follow(['PASS workprint review', 'Encoded candidate in 183.64', 'verifying']), [])

    def test_the_rest_is_judged_by_the_last_good_run(self):
        before = dict(secs=130, stages=dict(scene=10, drawing=55, movie=95))
        for stage, elapsed, inside, left in ((None, 4, 4, 126), (None, 30, 30, 120), ('scene', 20, 10, 110),
                                             ('drawing', 90, 5, 70), ('movie', 200, 90, 0)):
            self.assertEqual(progress._left(before, stage, elapsed, inside), left, stage)
        self.assertIsNone(progress._left(dict(before, stages=dict(drawing=5)), 'scene', 10, 5))
        seen = dict(doing='drawing the movie', detail='frame 900 of 1510', elapsed=70, left=60)
        self.assertEqual(progress.describe(seen), 'drawing the movie, frame 900 of 1510, 70 s so far, about 60 s left')
        self.assertEqual(progress.describe(dict(doing=None, detail=None, elapsed=3, left=None)), 'working, 3 s so far')


class WaitingTests(CornerTestCase):
    def setUp(self):
        super().setUp()
        self.install_fake_build(12)
        self.gate = self.tmp/'gate'
        self.slot = self.project/'episodes/part12'
        (self.slot/'shots.json').write_text(json.dumps(dict(frames=1510)))

    def tearDown(self):
        self.run_cli('stop', 12)
        super().tearDown()

    def production(self, text):
        head = ('import sys, time, subprocess\nfrom pathlib import Path\n'
                'def say(*lines):\n    for line in lines:\n        print(line, flush=True)\n'
                f'def wait(name):\n    until = time.monotonic() + 30\n    while not Path({str(self.gate)!r} + name).exists():\n'
                '        time.sleep(.02 if time.monotonic() < until else sys.exit("nobody opened " + name))\n')
        (self.project/'engine/production.py').write_text(head + text)

    def open(self, name):
        Path(str(self.gate) + name).touch()

    def test_eye_rechecks_are_grouped_before_the_warning_list_is_shortened(self):
        self.production('for i in range(26): say(f"WARN M\'s eyes in s{i}: encoded risk, iris")\n'
                        'say("WARN sampled exposure • tail frame=1605 spread=11.4", "PASS clearance 12"); wait("go")')
        before = self.run_cli('build', 12, 'models', '--until', 'drawing', '--wait', 20)
        self.assertIn('corner direct 12 eyes s0,s1', before.stdout)
        self.assertIn('tail frame=1605', before.stdout)
        self.open('go')
        proc = self.run_cli('build', 12, 'models', '--wait', 20)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn('corner direct 12 eyes ' + ','.join(f's{i}' for i in range(26)), proc.stdout)
        self.assertEqual(proc.stdout.count('tail frame=1605'), 1)
        self.assertLessEqual(len(proc.stdout.splitlines()), 15)

    def movie(self):
        self.production('\n'.join([
            'say("Verifying standard,episode"); wait("scene")', 'say("PASS clearance 12", "0 0.1", "100 2.5"); wait("drawing")',
            'say("PASS candidate episodes/part12/candidate.mp4 1510"); wait("movie")', 'say("PASS clearance 12")']))

    def test_a_wait_tells_each_stage_once_and_may_end_when_the_movie_is_written(self):
        self.movie()
        self.open('scene')
        self.open('drawing')
        proc = self.run_cli('build', 12, 'models', '--until', 'movie', '--wait', 20)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn('state=running stage=movie', proc.stdout.splitlines()[-1])
        self.assertIn('corner stop 12', proc.stdout)
        told = proc.stderr.strip().splitlines()
        self.assertLessEqual(len(told), 3, told)
        self.assertRegex(told[-1], '^checking the finished movie, .* so far$')
        brief, data = self.run_cli('status', 12, '--brief').stdout, self.run_json('status', 12, '--brief')[1]
        self.assertIn('build 12 models is running: checking the finished movie', brief)
        self.assertEqual(data['progress']['stage'], 'movie')
        self.open('movie')
        proc = self.run_cli('build', 12, 'models', '--wait', 20)
        self.assertIn('RESULT ok', proc.stdout)
        event = json.loads((self.slot/'checks/cli/events.jsonl').read_text().splitlines()[-1])
        self.assertEqual(list(event['stages']), ['scene', 'drawing', 'movie'])
        Path(str(self.gate) + 'drawing').unlink()
        proc = self.run_cli('build', 12, 'models', '--until', 'drawing', '--wait', 20)
        self.assertIn('stage=drawing', proc.stdout.splitlines()[-1])
        seen = self.run_json('status', 12, '--brief')[1]['progress']
        self.assertEqual(seen['detail'], 'frame 100 of 1510')
        self.assertIsNotNone(seen['left'])
        self.open('drawing')
        quiet = self.run_cli('--json', 'build', 12, 'models', '--wait', 20)
        self.assertEqual((quiet.returncode, quiet.stderr), (0, ''))

    def test_a_result_says_when_the_film_moved_on_while_it_ran(self):
        self.production('say("PASS clearance 12"); wait("go")')
        for touched in (None, 'cues.json'):
            self.assertIn('stage=drawing', self.run_cli('build', 12, 'models', '--until', 'drawing', '--wait', 20).stdout)
            if touched:
                (self.slot/touched).write_text('{}')
            self.open('go')
            proc, data = self.run_json('build', 12, 'models', '--wait', 20)
            self.assertEqual(proc.returncode, 0, data)
            self.assertEqual(data.get('overtaken'), touched and [touched])
            self.assertEqual('run it again for the new version' in data['summary'][0], bool(touched))
            Path(str(self.gate) + 'go').unlink()

    def test_status_never_calls_the_checks_of_a_running_build_cut_off(self):
        folder = self.slot/'checks/cli'
        folder.mkdir(parents=True)
        report = dict(state='running', result=None, total=12, steps=[
            dict(status='pass', group='standard', name='video-normal'), dict(status='running', group='episode', name='gates')])
        old = folder/'verify-old.json'
        old.write_text(json.dumps(dict(report, state='done', result='ok', passed=12)))
        os.utime(old, (time.time() - 60,) * 2)
        self.movie()
        self.run_cli('build', 12, 'models', '--until', 'drawing', '--wait', 0)
        self.assertNotIn('verify ok', self.run_cli('status', 12, '--brief').stdout)
        (folder/'verify-new.json').write_text(json.dumps(report))
        for _ in range(100):
            brief = self.run_cli('status', 12, '--brief').stdout
            if 'checking the scene' in brief:
                break
        self.assertIn('checking the scene, 1 of 12 passed, now gates', brief)
        self.assertNotIn('cut off', brief)
        for name in ('scene', 'drawing', 'movie'):
            self.open(name)
        self.run_cli('build', 12, 'models', '--wait', 20)

    def test_stop_ends_the_job_with_everything_it_started(self):
        self.assertIn('Nothing is running', self.run_cli('stop', 12).stdout)
        pids = self.tmp/'pids'
        self.production('say("Verifying standard,episode")\n'
                        'one = subprocess.Popen(["sleep", "60"], start_new_session=True)\n'
                        f'Path({str(pids)!r}).write_text(str(one.pid))\nwait("scene")\nsay("PASS second try")\n')
        env = dict(os.environ, CORNER_CONFIG=str(self.cfg), PYTHONDONTWRITEBYTECODE='1')
        waiting = subprocess.Popen([VENV_PY, '-B', str(CORNER), 'build', '12', 'models', '--wait', '30'], cwd=TOOLS, env=env,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        deadline = time.monotonic() + 10
        while not pids.exists() or not pids.read_text():
            self.assertLess(time.monotonic(), deadline)
            time.sleep(.02)
        child = int(pids.read_text())
        self.assertTrue(alive(child))
        proc = self.run_cli('stop', 12)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn('Stopped build 12 models', proc.stdout)
        self.assertFalse(alive(child))
        said, _ = waiting.communicate(timeout=10)
        self.assertEqual(waiting.returncode, 1)
        self.assertIn('was stopped after', said)
        self.assertEqual(self.run_json('status', 12)[1]['job']['state'], 'stopped')
        self.open('scene')
        proc = self.run_cli('build', 12, 'models', '--wait', 20)
        self.assertIn('PASS second try', proc.stdout)
        os.kill(int(pids.read_text()), 9)
        self.assertEqual([json.loads(row)['result'] for row in (self.slot/'checks/cli/events.jsonl').read_text().splitlines()],
                         ['stopped', 'ok'])


if __name__ == '__main__':
    unittest.main()
