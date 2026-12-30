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
        self.sha = episode.sha(self.project / 'episodes/part14/candidate.mp4')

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
        self.assertIn('verify 14 plan: 15 checks to run, 0 skipped', lines[0])
        self.assertIn('standard: direction-ready, video-normal, video-deep, test_preflight, smoke',proc.stdout)
        self.assertIn('episode: review-direction-verify, review-direction-candidate',proc.stdout)
        self.assertIn('review-production-models',proc.stdout)
        self.assertIn('release: engine-check, preflight',proc.stdout)
        self.assertTrue(result_line(proc.stdout).startswith('RESULT ok cmd=verify ep=14'))
        self.assertFalse((self.project / 'episodes/part14/checks/cli').exists())
        self.assertFalse((self.project / 'episodes/part14/checks/extra-ran').exists())

    def test_dry_run_json_lists_argv(self):
        proc, data = self.run_json('verify', '14', '--dry-run')
        self.assertEqual(proc.returncode, 0)
        names = [(s['group'], s['name']) for s in data['plan']]
        self.assertIn(('episode','review-opening'),names)
        self.assertEqual(names[:3], [('standard','direction-ready'),('episode','review-direction-verify'),
                                    ('episode','review-direction-candidate')])
        self.assertEqual(names[-1], ('release','preflight'))
        self.assertEqual(sum("candidate" in s["argv"] for s in data["plan"]), 1)
        deep = data['plan'][names.index(('standard','video-deep'))]['argv']
        self.assertEqual(deep[:2], ['sh', 'episodes/part14/run'])
        self.assertIn('episodes/part14', deep)
        self.assertIn('--force', deep)
        self.assertIn('--deep', deep)
        engine = data['plan'][names.index(('release','engine-check'))]['argv']
        self.assertEqual(engine, ['sh', 'episodes/part14/run', 'engine/check.py', 'episodes/part14',
                                  'episodes/part14/candidate.mp4'])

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
        proc = self.run_cli('verify', '14', '--full', '--wait', '60', timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        lines = proc.stdout.strip().splitlines()
        self.assertLessEqual(len(lines), 15)
        self.assertIn('verify 14 ok: 15 passed, 0 skipped', lines[0])
        self.assertIn('(standard 5/5, episode 8/8, release 2/2)', lines[0])
        self.assertNotIn('absent', proc.stdout)
        self.assertIn(f'NEXT corner gate 14 --sha {self.sha}', proc.stdout)
        self.assertEqual(field(proc.stdout, 'passed'), '15')
        report = self.report_for(proc)
        self.assertEqual(report['result'], 'ok')
        self.assertEqual(report['sha'], self.sha)
        self.assertEqual([s['status'] for s in report['steps']].count('pass'), 15)
        self.assertEqual(report['reused'], 0)
        self.assertTrue((self.project / 'episodes/part14/checks/extra-ran').exists())
        again = self.run_cli('verify', '14', '--only', 'release', '--wait', '60', timeout=120)
        self.assertEqual(again.returncode, 0, again.stdout)
        self.assertIn('verify 14 ok: 4 passed, 0 skipped', again.stdout)

    def test_reuses_prechecks_and_full_proof_but_never_skips_preflight(self):
        index = self.part/'checks/evidence-index.json'
        index.unlink()
        def verify(*args):
            proc = self.run_cli('verify', 14, *args, '--wait', 60, timeout=90)
            self.assertEqual(proc.returncode, 0, proc.stdout)
            return self.report_for(proc)
        pre = verify('--only', 'standard,episode')
        self.assertEqual(pre['reused'], 0)
        again = verify('--only', 'standard,episode')
        self.assertEqual(again['reused'], pre['passed'] - 1)
        full = verify()
        self.assertEqual(full['reused'], again['reused'])
        self.assertFalse(any(s.get('reused') for s in full['steps'] if 'candidate.mp4' in str(s['argv'])))
        recorded = index.stat().st_mtime_ns
        repeated = verify()
        self.assertEqual(index.stat().st_mtime_ns, recorded)
        self.assertEqual([s['name'] for s in repeated['steps'] if not s.get('reused')],
                         ['direction-ready','preflight'])
        (self.part/'checks/eyes.json').write_text('{}')
        failed = self.run_cli('verify', 14, '--wait', 60)
        self.assertEqual(failed.returncode, 1, failed.stdout)
        self.assertFalse(index.exists())
        self.assertFalse(next(s for s in self.report_for(failed)['steps']
                              if s['name']=='review-production-screen').get('reused'))

    def test_stale_before_probes(self):
        (self.part / 'smoke.py').write_text(episode.FAILING_SMOKE)
        proc = self.run_cli('verify', 14)
        self.assertIn('direction-stale', proc.stdout)
        self.assertIn('smoke.py', proc.stdout)
        self.assertEqual(self.report_for(proc)['passed'], 0)
        self.assertIn('corner prepare 14', self.run_cli('explain','direction-stale','--episode',14).stdout)

    def test_stops_at_first_failure_with_excerpt_and_location(self):
        (self.part / 'smoke.py').write_text(episode.FAILING_SMOKE)
        episode.bind_cli(self.project,14)
        proc = self.run_cli('verify', '14', '--full', '--wait', '60', timeout=120)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        lines = proc.stdout.strip().splitlines()
        self.assertLessEqual(len(lines), 15)
        self.assertIn('verify 14 FAIL at standard/smoke (step 7/15, exit 1) after 6 passed',
                      lines[0])
        self.assertIn('cmd sh episodes/part14/run episodes/part14/smoke.py', proc.stdout)
        self.assertIn('at episodes/part14/smoke.py:2 AssertionError: synthetic smoke failure', proc.stdout)
        self.assertIn('| AssertionError: synthetic smoke failure', proc.stdout)
        self.assertIn('log episodes/part14/checks/cli/verify-', proc.stdout)
        self.assertIn('NEXT corner verify 14', proc.stdout)
        self.assertIn('RESULT fail cmd=verify ep=14', lines[-1])
        self.assertEqual(field(proc.stdout, 'failed'), 'standard/smoke')
        self.assertFalse((self.project / 'episodes/part14/checks/extra-ran').exists())
        report = self.report_for(proc)
        statuses = [s['status'] for s in report['steps']]
        self.assertEqual(statuses[6], 'fail')
        self.assertEqual(set(statuses[7:]), {'pending'})
        self.assertNotIn('PASS preflight', proc.stdout)
        self.assertNotIn('video_check normal', proc.stdout)

    def test_an_earlier_failure_stays_on_record_and_mute_tests_are_named(self):
        (self.part/'smoke.py').write_text(episode.FAILING_SMOKE)
        episode.bind_cli(self.project, 14)
        self.run_cli('verify', '14', '--full', '--wait', '60', timeout=120)
        (self.part/'smoke.py').write_text(episode.SCRIPTS['smoke.py'])
        (self.part/'test_mute.py').write_text('assert 1\n')
        (self.part/'walk_test.py').write_text('print("PASS walk")\n')
        episode.bind_cli(self.project, 14)
        proc = self.run_cli('verify', '14', '--full', '--wait', '60', timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn('walk_test.py looks like a test and never runs', proc.stdout)
        self.assertIn('test_mute.py passed without a word', proc.stdout)
        page = (self.part/'checks/review-packet.md').read_text()
        self.assertIn('- test_mute: test_mute.py passed without a word', page)
        self.assertIn('This film adds its own tests test_extra, test_mute, test_preflight.', page)
        self.assertIn('On record: 2 rounds of checks.', page)
        self.assertRegex(page, 'Round 1, movie [0-9a-f]{12}: smoke: AssertionError: synthetic smoke failure. '
                               'That check passes now.')
        self.assertFalse(any(self.run_cli('verify', '14').returncode for _ in range(2)))
        proc, data = self.run_json('evidence', '14', '--history')
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual([row['result'] for row in data['rounds']], ['fail', 'ok'])
        self.assertIn('failed at smoke: AssertionError: synthetic smoke failure', '\n'.join(data['summary']))
        episode.mark_released(self.project, 14, episode.sha(self.part/'candidate.mp4'))
        self.assertEqual(self.run_json('evidence', '14', '--history')[1]['rounds'], data['rounds'])
        self.assertIn('part 14 is released', self.run_cli('evidence', '14', '--packet').stdout)

    def test_missing_pass_line_is_a_failure_with_hint(self):
        (self.project / 'episodes/part14/fake-check-mode').write_text('nopass')
        proc = self.run_cli('verify', '14', '--only', 'standard', '--wait', '60', timeout=120)
        self.assertEqual(proc.returncode, 1, proc.stdout)
        self.assertIn("FAIL at standard/video-normal (step 3/8, exit 0 without the PASS line "
                      "'PASS episodes/part14' in its first 4 KB)", proc.stdout)
        self.assertIn('fix: ', proc.stdout)

    def test_release_preflight_failure_inside_verify(self):
        (self.project / 'engine/rig.py').write_text('SPINE = 4\n')
        proc = self.run_cli('verify', '14', '--only', 'release', '--wait', '60', timeout=120)
        self.assertEqual(proc.returncode, 1, proc.stdout)
        self.assertIn('verify 14 FAIL at release/preflight', proc.stdout)
        self.assertIn('FAIL engine-stale: 1 engine source files changed after the candidate',
                      proc.stdout)
        self.assertIn(f'fix: git -C {self.project} status --short -- engine', proc.stdout)
        self.assertIn('NEXT corner explain direction-stale --episode 14', proc.stdout)
        self.assertLessEqual(len(proc.stdout.strip().splitlines()), 15)

    def test_engine_bytecode_passes_without_a_repair(self):
        episode.add_bytecode(self.project, record=True)
        proc = self.run_cli('verify', '14', '--only', 'release', '--wait', '60', timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn('verify 14 ok: 4 passed', proc.stdout)
        self.assertNotIn('WARN', proc.stdout)
        self.assertNotIn('fix: ', proc.stdout)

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
        episode.bind_cli(self.project,14)
        (self.part/'checks/evidence-index.json').unlink()
        started = time.monotonic()
        proc = self.run_cli('verify', '14', '--detach')
        self.assertLess(time.monotonic() - started, 5)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn('state=running', result_line(proc.stdout))
        brief = self.run_cli('status', '14', '--brief')
        self.assertIn('verify 14 is running', brief.stdout)
        self.assertIn('NEXT wait: rerun corner verify 14 to attach', brief.stdout)
        proc = self.run_cli('verify', '14', '--wait', '60', timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn('verify 14 ok: 15 passed', proc.stdout)
        self.assertIn('(attached)', proc.stdout)

    def test_refuses_released_episode(self):
        episode.mark_released(self.project, 14, self.sha)
        proc = self.run_cli('verify', '14')
        self.assertEqual(proc.returncode, 3)
        self.assertIn('part 14 is released', proc.stdout)
        self.assertIn('corner status 14', proc.stdout)

    def test_refuses_other_episode(self):
        proc = self.run_cli('verify', '15')
        self.assertEqual(proc.returncode, 3)
        self.assertIn('Part 15 is free', proc.stdout)
        self.assertFalse((self.project/'episodes/part15').exists())

    def test_missing_card_is_named(self):
        (self.part / 'EPISODE.md').unlink()
        proc = self.run_cli('verify', '14')
        self.assertEqual(proc.returncode, 3)
        self.assertIn('episodes/part14/EPISODE.md is missing', proc.stdout)


if __name__ == '__main__':
    unittest.main()
