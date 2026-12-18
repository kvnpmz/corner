"""A diagnostic can never satisfy a normal or deep job."""

import fcntl
import json
import os

from common import CornerTestCase


class CheckReplay(CornerTestCase):
    def setUp(self):
        super().setUp()
        self.install_fake_build()

    def test_explicit_replay_only(self):
        plan = self.run_cli('check', 12, '--replay', '--dry-run')
        self.assertEqual(plan.returncode, 0)
        self.assertIn('--replay', plan.stdout)
        self.assertNotIn('--force', plan.stdout)
        self.assertFalse((self.tmp / 'locks').exists())
        self.assertEqual(self.run_cli('check', 12, '--deep', '--replay').returncode, 2)
        result = self.run_cli('check', 12, '--replay')
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn('check 12 replay ok', result.stdout)
        self.assertIn('--replay', result.stdout)
        (self.project / 'films/part12.mp4').touch()
        self.assertEqual(self.run_cli('check', 12, '--replay').returncode, 3)

    def test_replay_does_not_attach_to_a_gate_or_vice_versa(self):
        locks = self.tmp / 'locks'
        locks.mkdir()
        with (locks / 'part12.lock').open('w') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            lock.write(str(os.getpid()))
            lock.flush()
            for running, flags in [('normal', ['--replay']), ('replay', []), ('replay', ['--deep'])]:
                job = {'status': 'running', 'kind': 'check', 'episode': 12, 'mode': running, 'command': [running]}
                (locks / 'part12.job.json').write_text(json.dumps(job))
                result = self.run_cli('check', 12, '--wait', '0', *flags)
                self.assertEqual(result.returncode, 3, result.stdout)
                self.assertIn('diagnostic replay', result.stdout)
            self.assertIn('corner check 12 --replay', self.run_cli('status', 12, '--brief').stdout)
