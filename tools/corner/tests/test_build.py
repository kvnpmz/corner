"""Build and check runner tests (log capture, digest, detach, locks)."""

import fcntl
import json
import os
import subprocess
import time
import unittest

from common import CORNER, TOOLS, VENV_PY, CornerTestCase


class BuildRunnerTests(CornerTestCase):
    def setUp(self):
        super().setUp()
        self.wrapper = self.install_fake_build(12)

    def _log_from_result(self, text):
        for token in text.strip().splitlines()[-1].split():
            if token.startswith('log='):
                return token[4:]
        return None

    def test_build_pass_digest_and_events(self):
        proc = self.run_cli('build', '12', 'voices', '--wait', '10')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        lines = proc.stdout.strip().splitlines()
        self.assertLessEqual(len(lines), 15)
        self.assertIn('PASS preflight normal', proc.stdout)
        self.assertIn('Encoded candidate in 183.64', proc.stdout)
        self.assertTrue(lines[-1].startswith('RESULT ok cmd=build ep=12'))
        log = self._log_from_result(proc.stdout)
        self.assertTrue(log and os.path.isfile(log))
        events = self.project / 'episodes/part12' / 'checks/cli' / 'events.jsonl'
        self.assertTrue(events.is_file())
        payload = json.loads(events.read_text().splitlines()[0])
        self.assertEqual(payload['cmd'], 'build')
        self.assertEqual(payload['ep'], 12)
        self.assertEqual(payload['result'], 'ok')

    def test_build_fail_excerpt_and_json(self):
        proc, data = self.run_json('build', '12', 'models', '--wait', '10')
        self.assertEqual(proc.returncode, 1)
        self.assertFalse(data['ok'])
        self.assertEqual(data['result'], 'fail')
        self.assertEqual(data['cmd'], 'build')
        joined = '\n'.join(data['summary'])
        self.assertIn('AssertionError', joined)
        self.assertLessEqual(len(joined.encode()), 2300)
        self.assertLessEqual(len(data['summary']), 15)
        self.assertTrue(data['errors'])

    def test_wait_zero_detaches_then_attach_waits(self):
        # A detached command must return while its worker is still blocked.
        # Racing Python startup against the fake renderer's sleep is load dependent.
        production = self.project/'engine/production.py'
        hold = self.tmp/'hold'
        production.write_text('import fcntl\n'
                              f'with open({str(hold)!r}) as f: fcntl.flock(f, fcntl.LOCK_SH)\n'
                              + production.read_text())
        with hold.open('w') as barrier:
            fcntl.flock(barrier, fcntl.LOCK_EX)
            proc = self.run_cli('build', '12', 'review', '--detach', timeout=10)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            lines = proc.stdout.strip().splitlines()
            self.assertLessEqual(len(lines), 15)
            self.assertIn('state=running', lines[-1])
            self.assertIn('running', proc.stdout)
            other = self.run_cli('build', '12', 'voices', '--wait', '10')
            self.assertEqual(other.returncode,3,other.stdout)
        proc = self.run_cli('build', '12', 'review', '--wait', '10')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn('PASS slow build finished', proc.stdout)
        self.assertNotIn('PASS preflight normal', proc.stdout)
        self.assertIn('RESULT ok cmd=build ep=12', proc.stdout)

    def test_wait_cap_fits_five_minute_tool_timeout(self):
        proc = self.run_cli('build', '12', 'voices', '--wait', '999')
        self.assertEqual(proc.returncode, 2)
        self.assertIn('five minute', proc.stdout)
        self.assertIn('RESULT error', proc.stdout)

    def test_hard_wait_cap_ignores_higher_config(self):
        self.cfg.write_text(self.cfg.read_text().replace(
            'max_wait_seconds = 280', 'max_wait_seconds = 999'))
        proc = self.run_cli('build', '12', 'voices', '--wait', '281')
        self.assertEqual(proc.returncode, 2)
        self.assertIn('five minute', proc.stdout)

    def test_killed_waiting_cli_leaves_job_alive_and_result_collected_once(self):
        env = dict(os.environ)
        env['CORNER_CONFIG'] = str(self.cfg)
        env['PYTHONDONTWRITEBYTECODE'] = '1'
        proc = subprocess.Popen(
            [VENV_PY, '-B', str(CORNER), 'build', '12', 'review', '--wait', '10'],
            cwd=str(TOOLS), env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        lock = self.tmp / 'locks' / 'part12.lock'
        deadline = time.monotonic() + 5
        child_started = False
        while time.monotonic() < deadline:
            try:
                text = lock.read_text().strip()
            except OSError:
                text = ''
            if text.isdigit() and int(text) != proc.pid:
                child_started = True
                break
            time.sleep(0.02)
        proc.kill()
        proc.communicate(timeout=5)
        self.assertTrue(child_started, 'detached job did not take the lock')

        proc2 = self.run_cli('build', '12', 'review', '--wait', '10')
        self.assertEqual(proc2.returncode, 0, proc2.stdout + proc2.stderr)
        self.assertIn('PASS slow build finished', proc2.stdout)
        self.assertNotIn('PASS preflight normal', proc2.stdout)

        proc3 = self.run_cli('build', '12', 'voices', '--wait', '10')
        self.assertEqual(proc3.returncode, 0, proc3.stdout + proc3.stderr)
        self.assertIn('PASS preflight normal', proc3.stdout)

    def test_dry_run_has_no_side_effects_and_released_is_refused(self):
        proc = self.run_cli('build', '12', 'voices', '--dry-run')
        self.assertEqual(proc.returncode, 0)
        self.assertIn('dry-run', proc.stdout)
        self.assertIn('bash episodes/part12/build.sh voices', proc.stdout)
        self.assertFalse((self.project / 'episodes/part12' / 'checks/cli').exists())

        (self.project / 'films/part12.mp4').write_bytes(b'released')
        proc = self.run_cli('build', '12', 'voices')
        self.assertEqual(proc.returncode, 3)
        self.assertIn('RESULT refused', proc.stdout)
        proc = self.run_cli('check', '12')
        self.assertEqual(proc.returncode, 3)

    def test_check_normal_and_deep(self):
        proc = self.run_cli('check', '12', '--wait', '10')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn('PASS video_check normal', proc.stdout)
        self.assertIn('episodes/part12', proc.stdout)
        self.assertIn('--force', proc.stdout)
        self.assertLessEqual(len(proc.stdout.strip().splitlines()), 15)

        proc = self.run_cli('check', '12', '--deep', '--wait', '10')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn('PASS video_check deep', proc.stdout)
        self.assertIn('--deep', proc.stdout)

    def test_lock_refuses_when_another_holder_runs(self):
        lock_dir = self.tmp / 'locks'
        lock_dir.mkdir(parents=True, exist_ok=True)
        lock = lock_dir / 'part12.lock'
        holder = open(lock, 'w')
        fcntl.flock(holder, fcntl.LOCK_EX | fcntl.LOCK_NB)
        holder.write(str(os.getpid()))
        holder.flush()
        try:
            proc = self.run_cli('build', '12', 'voices', '--wait', '1')
            self.assertEqual(proc.returncode, 3)
            self.assertIn('RESULT refused', proc.stdout)
            self.assertIn('another corner job or release is running', proc.stdout)
        finally:
            holder.close()


if __name__ == '__main__':
    unittest.main()
