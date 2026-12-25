"""Real detached jobs on two private slots. No models or movies required."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
import signal
import time

from common import CornerTestCase, stamped
from cornerctl.resources import allocation


class Resources(CornerTestCase):
    def setUp(self):
        super().setUp()
        self.install_fake_build(12)
        stamped(self.project, 13)
        self.locks = self.tmp / 'locks'
        (self.project/'engine/production.py').write_text("""
import os, sys, time
from pathlib import Path
part = Path(os.environ['CORNER_SLOT'])
with (part/'began').open('a') as file:
    print(sys.argv[1], file=file)
deadline = time.monotonic() + 30
while not (part/'go').exists():
    if time.monotonic() > deadline:
        sys.exit('timeout')
    time.sleep(.02)
if (part/'fail').exists():
    sys.exit('FAIL audition')
options = part/'checks/night/options.json'
options.write_text('{"fresh":[]}')
print("PASS finished")
""")

    def tearDown(self):
        for n in (12, 13):
            self.part(n, 'go').touch()
            self.run_cli('stop', n)
        super().tearDown()

    def part(self, n, name):
        return self.project/f'episodes/part{n}'/name

    def job(self, n):
        return json.loads((self.locks/f'part{n}.job.json').read_bytes())

    def until(self, condition):
        deadline = time.monotonic() + 10
        while not condition():
            self.assertLess(time.monotonic(), deadline)
            time.sleep(.03)

    def start(self, n):
        proc = self.run_cli('build', n, 'voices', '--detach')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def queue(self):
        self.start(12)
        self.until(lambda: self.part(12, 'began').exists())
        self.start(13)
        self.until(lambda: self.job(13).get('waiting_for'))
        self.assertFalse(self.part(13, 'began').exists())

    def test_queue_rejoins_and_failure_frees_the_slot(self):
        self.queue()
        _, info = self.run_json('status', 13, '--brief')
        self.assertEqual(info['progress']['stage'], 'queued')
        self.assertIn('Part 12', info['progress']['doing'])
        self.assertEqual(self.run_cli('build', 13, 'prep').returncode, 3)
        self.part(13, 'SCRIPT.md').touch()
        self.part(12, 'fail').touch()
        self.part(12, 'go').touch()
        self.part(13, 'go').touch()
        self.assertEqual(self.run_cli('build', 12, 'voices').returncode, 1)
        done = self.run_cli('build', 13, 'voices')
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertNotIn('changed after this began', done.stdout)
        self.assertEqual(self.part(13, 'began').read_text(), 'voices\n')

    def test_two_render_slots_and_one_independent_voice(self):
        stamped(self.project, 14)
        stamped(self.project, 15)
        (self.project/'engine/render_cut.py').write_text((self.project/'engine/production.py').read_text())
        try:
            for n in (12, 13, 14):
                self.part(n, 'checks/night').mkdir(parents=True)
                proc = self.run_cli('build', n, 'look', '--detach')
                self.assertEqual(proc.returncode, 0, proc.stdout)
                if n != 14:
                    self.until(lambda: self.part(n, 'began').exists())
            self.until(lambda: self.job(14).get('waiting_for'))
            self.assertFalse(self.part(14, 'began').exists())
            self.part(15, 'go').touch()
            self.assertEqual(self.run_cli('build', 15, 'voices').returncode, 0)
            self.part(12, 'go').touch()
            self.part(14, 'go').touch()
            done = self.run_cli('build', 14, 'look')
            self.assertEqual(done.returncode, 0, done.stdout)
            self.assertEqual(self.part(14, 'began').read_text(), 'look\n')
        finally:
            for n in (14, 15):
                self.run_cli('stop', n)

    def test_queued_stop_never_launches_and_other_work_is_free(self):
        self.queue()
        self.assertEqual(self.run_cli('stop', 13).returncode, 0)
        self.assertTrue(self.job(13)['stopped'])
        self.part(13, 'go').touch()
        self.assertEqual(self.run_cli('build', 13, 'models').returncode, 0)
        self.assertEqual(self.part(13, 'began').read_text(), 'models\n')
        self.assertEqual(self.job(12)['status'], 'running')

    def test_deadline_is_pending_and_detach_is_explicit(self):
        self.cfg.write_text(self.cfg.read_text().replace('build_wait_seconds = 5', 'build_wait_seconds = 1'))
        pending = self.run_cli('build', 12, 'voices')
        self.assertEqual(pending.returncode, 5, pending.stdout)
        self.assertIn('RESULT running', pending.stdout)
        self.assertIn('state=running', pending.stdout)
        self.assertEqual(self.run_cli('build', 12, 'voices', '--wait', 0).returncode, 0)
        proc, data = self.run_json('build', 12, 'voices', '--until', 'movie')
        self.assertEqual((proc.returncode, data['result'], data['ok'], data['state']), (5, 'running', False, 'running'))
        self.part(12, 'go').touch()
        self.assertEqual(self.run_cli('build', 12, 'voices', '--wait', 10).returncode, 0)
        self.assertEqual(self.part(12, 'began').read_text(), 'voices\n')

    def test_take_reader_waits_without_starting_or_consuming_a_job(self):
        self.start(12)
        self.until(lambda: self.part(12, 'began').exists())
        self.part(12, 'checks/night/options.json').write_text('{"old":[]}')
        pending, data = self.run_json('direct', 12, 'takes', '--wait', 0)
        self.assertEqual(pending.returncode, 5)
        self.assertEqual(data['next'][0], 'corner direct 12 takes')
        with ThreadPoolExecutor(1) as pool:
            request = pool.submit(self.run_json, 'direct', 12, 'takes', '--wait', 10)
            time.sleep(.6)
            self.part(12, 'go').touch()
            proc, data = request.result()
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual(data['takes'], {'fresh': []})
        self.assertIn('(attached)', self.run_cli('build', 12, 'voices').stdout)
        self.part(12, 'fail').touch()
        self.assertEqual(self.run_cli('build', 12, 'voices').returncode, 1)
        self.assertEqual(self.run_cli('direct', 12, 'takes').returncode, 1)
        self.assertEqual(self.part(12, 'began').read_text(), 'voices\nvoices\n')

    def test_bounded_queue_and_invalid_config(self):
        self.cfg.write_text(self.cfg.read_text().replace('[limits]', '[limits]\nqueue_timeout_seconds = 1'))
        self.start(12)
        self.until(lambda: self.part(12, 'began').exists())
        expired = self.run_cli('build', 13, 'voices')
        self.assertEqual(expired.returncode, 1, expired.stdout)
        self.assertIn('queue timeout', expired.stdout)
        self.assertFalse(self.part(13, 'began').exists())
        for bad in ('voice_slots = -1', 'voice_slots = true', 'queue_timeout_seconds = 0'):
            self._write_config()
            self.cfg.write_text(self.cfg.read_text().replace('[limits]', '[limits]\n' + bad))
            self.assertEqual(self.run_cli('build', 13, 'voices').returncode, 2, bad)

    def test_interrupted_supervisor_does_not_free_a_live_command(self):
        self.queue()
        os.kill(int((self.locks/'part12.lock').read_text()), signal.SIGKILL)
        self.assertEqual(self.run_cli('build', 13, 'voices', '--wait', 1).returncode, 5)
        self.assertFalse(self.part(13, 'began').exists())
        for n in (12, 13):
            self.part(n, 'go').touch()
        self.assertEqual(self.run_cli('build', 13, 'voices').returncode, 0)
        self.assertEqual(self.run_json('status', 12, '--brief')[1]['job']['state'], 'cut off')

    def test_policy_only_limits_heavy_jobs(self):
        limits = dict(render_slots=2, voice_slots=1, queue_timeout_seconds=60)
        for kind, mode in [('prepare', '--candidate'), ('build', 'candidate'), ('build', 'workprint'), ('build', 'look')]:
            self.assertEqual(allocation(kind, mode, limits), ['--pool', 'render', '--slots', '2', '--queue-timeout', '60'])
            self.assertFalse(allocation(kind, mode, dict(limits, render_slots=0)))
        for kind, mode in [('prepare', ''), ('build', 'approve'), ('build', 'beat shot'), ('direct', 'preview shot')]:
            self.assertFalse(allocation(kind, mode, limits))
