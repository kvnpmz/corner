"""corner verify: one batched job, plan, stop at the first failure, repair hints."""

import json
import time
import unittest

from common import CornerTestCase
import episode


def result_line(text):
    return text.strip().splitlines()[-1]


def field(text, name):
    for token in result_line(text).split():
        if token.startswith(name + '='):
            return token[len(name) + 1:]
    return None


class VerifyTests(CornerTestCase):
    def setUp(self):
        super().setUp()
        self.part = episode.make_episode(self.project, 14)
        self.sha = episode.sha(self.project / 'next/candidate.mp4')

    def report_for(self, proc):
        log = field(proc.stdout, 'log')
        self.assertTrue(log, proc.stdout)
        path = log[:-4] + '.json'
        with open(path) as handle:
            return json.load(handle)

    def test_dry_run_plan_runs_nothing(self):
        proc = self.run_cli('verify', '14', '--dry-run')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        lines = proc.stdout.strip().splitlines()
        self.assertLessEqual(len(lines), 15)
        self.assertIn('verify 14 plan: 8 checks to run, 2 skipped', lines[0])
        self.assertIn('standard: video-normal, video-deep, test_preflight, smoke, '
                      '[gates: absent], [exhaustive: absent]', proc.stdout)
        self.assertIn('episode: test_extra, review-opening', proc.stdout)
        self.assertIn('release: preflight, engine-check', proc.stdout)
        self.assertIn('review-gates runs the same command as standard/gates', proc.stdout)
        self.assertTrue(result_line(proc.stdout).startswith('RESULT ok cmd=verify ep=14'))
        self.assertFalse((self.project / 'next/checks/cli').exists())
        self.assertFalse((self.project / 'next/checks/extra-ran').exists())

    def test_dry_run_json_lists_argv(self):
        proc, data = self.run_json('verify', '14', '--dry-run')
        self.assertEqual(proc.returncode, 0)
        names = [(s['group'], s['name']) for s in data['plan']]
        self.assertEqual(names[:2], [('standard', 'video-normal'), ('standard', 'video-deep')])
        self.assertEqual(names[-2:], [('release', 'preflight'), ('release', 'engine-check')])
        deep = data['plan'][1]['argv']
        self.assertEqual(deep[:2], ['sh', 'next/run'])
        self.assertIn('next', deep)
        self.assertIn('--force', deep)
        self.assertIn('--deep', deep)
        engine = data['plan'][-1]['argv']
        self.assertEqual(engine, ['sh', 'next/run', 'engine/check.py', 'next',
                                  'next/candidate.mp4'])

    def test_only_selects_groups_in_order(self):
        proc, data = self.run_json('verify', '14', '--only', 'release,standard', '--dry-run')
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(data['groups'], ['standard', 'release'])
        self.assertNotIn('episode', {s['group'] for s in data['plan']})
        self.assertIn('corner verify 14 --only standard,release', data['next'])

    def test_only_rejects_unknown_group(self):
        proc = self.run_cli('verify', '14', '--only', 'standard,bogus')
        self.assertEqual(proc.returncode, 2)
        self.assertIn('not bogus', proc.stdout)
        self.assertIn('RESULT error cmd=verify', proc.stdout)

    def test_all_pass_one_job(self):
        proc = self.run_cli('verify', '14', '--wait', '60', timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        lines = proc.stdout.strip().splitlines()
        self.assertLessEqual(len(lines), 15)
        self.assertIn('verify 14 ok: 8 passed, 2 skipped', lines[0])
        self.assertIn('(standard 4/6, episode 2/2, release 2/2)', lines[0])
        self.assertIn('skipped: gates (absent), exhaustive (absent)', proc.stdout)
        self.assertIn(f'NEXT corner gate 14 --sha {self.sha}', proc.stdout)
        self.assertEqual(field(proc.stdout, 'passed'), '8')
        report = self.report_for(proc)
        self.assertEqual(report['result'], 'ok')
        self.assertEqual(report['sha'], self.sha)
        self.assertEqual([s['status'] for s in report['steps']].count('pass'), 8)
        self.assertTrue((self.project / 'next/checks/extra-ran').exists())
        again = self.run_cli('verify', '14', '--only', 'release', '--wait', '60', timeout=120)
        self.assertEqual(again.returncode, 0, again.stdout)
        self.assertIn('verify 14 ok: 2 passed, 0 skipped', again.stdout)

    def test_stops_at_first_failure_with_excerpt_and_location(self):
        (self.part / 'smoke.py').write_text(episode.FAILING_SMOKE)
        proc = self.run_cli('verify', '14', '--wait', '60', timeout=120)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        lines = proc.stdout.strip().splitlines()
        self.assertLessEqual(len(lines), 15)
        self.assertIn('verify 14 FAIL at standard/smoke (step 4/10, exit 1) after 3 passed',
                      lines[0])
        self.assertIn('cmd sh next/run next/smoke.py', proc.stdout)
        self.assertIn('at next/smoke.py:2 AssertionError: synthetic smoke failure', proc.stdout)
        self.assertIn('| AssertionError: synthetic smoke failure', proc.stdout)
        self.assertIn('log next/checks/cli/verify-', proc.stdout)
        self.assertIn('NEXT corner verify 14', proc.stdout)
        self.assertIn('RESULT fail cmd=verify ep=14', lines[-1])
        self.assertEqual(field(proc.stdout, 'failed'), 'standard/smoke')
        self.assertFalse((self.project / 'next/checks/extra-ran').exists())
        report = self.report_for(proc)
        statuses = [s['status'] for s in report['steps']]
        self.assertEqual(statuses[3], 'fail')
        self.assertEqual(set(statuses[4:]), {'pending'})
        self.assertNotIn('PASS preflight', proc.stdout)
        self.assertNotIn('video_check normal', proc.stdout)

    def test_missing_pass_line_is_a_failure_with_hint(self):
        (self.project / 'next/fake-check-mode').write_text('nopass')
        proc = self.run_cli('verify', '14', '--only', 'standard', '--wait', '60', timeout=120)
        self.assertEqual(proc.returncode, 1, proc.stdout)
        self.assertIn("FAIL at standard/video-normal (step 1/6, exit 0 without the PASS line "
                      "'PASS next' in its first 4 KB)", proc.stdout)
        self.assertIn('fix: ', proc.stdout)

    def test_release_preflight_failure_inside_verify(self):
        (self.project / 'engine/rig.py').write_text('SPINE = 4\n')
        proc = self.run_cli('verify', '14', '--only', 'release', '--wait', '60', timeout=120)
        self.assertEqual(proc.returncode, 1, proc.stdout)
        self.assertIn('verify 14 FAIL at release/preflight', proc.stdout)
        self.assertIn('FAIL engine-stale: 1 engine source files changed after the candidate',
                      proc.stdout)
        self.assertIn(f'fix: cd {self.project} && git status --short -- engine', proc.stdout)
        self.assertIn('NEXT corner explain engine-stale --episode 14', proc.stdout)
        self.assertLessEqual(len(proc.stdout.strip().splitlines()), 15)

    def test_engine_bytecode_warns_but_passes(self):
        episode.add_bytecode(self.project, record=True)
        proc = self.run_cli('verify', '14', '--only', 'release', '--wait', '60', timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn('verify 14 ok: 2 passed', proc.stdout)
        self.assertIn('WARN engine-cache', proc.stdout)
        self.assertIn("fix: cd " + str(self.project) + " && find engine -name '*.py[co]' -delete",
                      proc.stdout)

    def test_json_result_carries_report(self):
        (self.part / 'smoke.py').write_text(episode.FAILING_SMOKE)
        proc, data = self.run_json('verify', '14', '--only', 'standard', '--wait', '60',
                                   timeout=120)
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(data['result'], 'fail')
        self.assertEqual(data['verify']['failed']['name'], 'smoke')
        self.assertTrue(any('standard/smoke' in e for e in data['errors']))
        self.assertLessEqual(len(proc.stdout.encode()), 16000)

    def test_detach_then_attach(self):
        slow = ("import time\ntime.sleep(1.5)\nprint('PASS preflight')\n")
        (self.part / 'test_preflight.py').write_text(slow)
        started = time.monotonic()
        proc = self.run_cli('verify', '14', '--detach')
        self.assertLess(time.monotonic() - started, 5)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn('state=running', result_line(proc.stdout))
        brief = self.run_cli('status', '14', '--brief')
        self.assertIn('job verify', brief.stdout)
        self.assertIn('NEXT wait: rerun corner verify 14 to attach', brief.stdout)
        proc = self.run_cli('verify', '14', '--wait', '60', timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn('verify 14 ok: 8 passed', proc.stdout)
        self.assertIn('(attached)', proc.stdout)

    def test_refuses_released_episode(self):
        episode.mark_released(self.project, 14, self.sha)
        proc = self.run_cli('verify', '14')
        self.assertEqual(proc.returncode, 3)
        self.assertIn('part 14 is released', proc.stdout)
        self.assertIn('corner status 14', proc.stdout)

    def test_refuses_other_episode(self):
        proc = self.run_cli('verify', '15')
        self.assertEqual(proc.returncode, 2)
        self.assertIn('next/EPISODE.md is Part 14', proc.stdout)

    def test_missing_card_points_to_fork(self):
        (self.part / 'EPISODE.md').unlink()
        proc = self.run_cli('verify', '15')
        self.assertEqual(proc.returncode, 2)
        self.assertIn('corner fork 15', proc.stdout)


if __name__ == '__main__':
    unittest.main()
