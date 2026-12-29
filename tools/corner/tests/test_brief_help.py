"""corner status --brief, and corner help COMMAND examples for every command."""

import json
import sys
import unittest

from common import TOOLS, CornerTestCase
import episode

sys.path.insert(0, str(TOOLS))
from cornerctl.cli import make_parser  # noqa: E402
from cornerctl.commands import SPECS, get as get_command  # noqa: E402

NEW_COMMANDS = ('verify', 'explain', 'fork', 'look')
NEW_OPTIONS = {'release': ['--preflight'], 'status': ['--brief']}


def options_of(name):
    parser = make_parser(name)
    sub = parser._subparsers._group_actions[0].choices[name]
    found = []
    for action in sub._actions:
        found += [opt for opt in action.option_strings if opt not in ('-h', '--help')]
    return found


class StatusBriefTests(CornerTestCase):
    def setUp(self):
        super().setUp()
        self.part = episode.make_episode(self.project, 14)
        self.sha = episode.sha(self.project / 'episodes/part14/candidate.mp4')

    def test_candidate_digest_is_three_lines(self):
        proc = self.run_cli('status', '14', '--brief')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        lines = proc.stdout.strip().splitlines()
        self.assertLessEqual(len(lines), 4)
        self.assertEqual(lines[0], f'Part 14 • candidate-ready • candidate {self.sha[:12]} sidecar ok • directed-v1')
        self.assertTrue(lines[-2].startswith('NEXT '))
        self.assertTrue(lines[-1].startswith('RESULT ok cmd=status ep=14'))

    def test_resume_scopes_recent_notes_to_the_selected_episode(self):
        notes = self.project/'episodes/part14/checks/review-notes.txt'
        notes.write_text('old material' + 'x'*1500 + ' revisit the cut')
        other = self.project/'episodes/part15/checks'
        other.mkdir(parents=True)
        (other/'review-notes.txt').write_text('unrelated')
        proc, data = self.run_json('status', '14', '--resume')
        self.assertIn('revisit the cut', data['resume']['notes_tail'])
        self.assertNotIn('old material', proc.stdout)
        self.assertNotIn('unrelated', proc.stdout)
        self.assertIn('repo_map.py 14', proc.stdout)

    def test_brief_json_is_small(self):
        proc, data = self.run_json('status', '14', '--brief')
        self.assertEqual(proc.returncode, 0)
        self.assertLessEqual(len(proc.stdout.encode()), 1500)
        self.assertEqual(data['stage'], 'candidate-ready')
        self.assertEqual(data['candidate'], {'sha256': self.sha, 'sidecar_ok': True})
        self.assertTrue(data['next_hint'])

    def test_short_resume_keeps_long_requirements_and_references_without_timeline(self):
        fixed = 'One long line ' * 41 + 'and cut.'
        (self.part/'PROMPT.md').write_text(
            f'## This film\n### Fixed\n{fixed}\n### References\nPart 18 at 1 s\n## How to work\n')
        proc, data = self.run_json('status', 14, '--resume', '--brief')
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual(data['resume']['fixed'], [fixed])
        self.assertEqual(data['resume']['references'], ['Part 18 at 1 s'])
        self.assertNotIn('shots', data['resume'])
        self.assertNotIn('lines', data['resume'])
        self.assertIn(self.sha, '\n'.join(data['summary']))

        (self.part/'PROMPT.md').write_text('## This film\n### Fixed\n' + 'repeat\n'*70 +
                                           '### References\nPart 18 at 1 s\n## How to work\n')
        proc, data = self.run_json('status', 14, '--resume', '--brief')
        self.assertEqual(len(data['resume']['fixed']), 70)
        self.assertIn('all 70 lines', '\n'.join(data['summary']))
        self.assertIn('Part 18 at 1 s', data['summary'])
        self.assertTrue(data['summary'][-1].startswith('NEXT '))

    def test_stale_sidecar_and_no_candidate(self):
        (self.project / 'episodes/part14/candidate.mp4').write_bytes(b'rebuilt')
        proc = self.run_cli('status', '14', '--brief')
        self.assertIn('sidecar mismatch', proc.stdout.splitlines()[0])
        (self.project / 'episodes/part14/candidate.mp4').unlink()
        proc = self.run_cli('status', '14', '--brief')
        self.assertIn('Part 14 • in-production • no candidate', proc.stdout)
        self.assertIn('planned stop, waiting for the filmmaker', proc.stdout)
        self.assertIn('NEXT review the early cut episodes/part14/work/early/night/workprint.mp4', proc.stdout)
        self.assertIn('corner prepare 14 --candidate', proc.stdout)

    def test_failed_verify_shows_and_steers_next(self):
        (self.part / 'smoke.py').write_text(episode.FAILING_SMOKE)
        self.run_cli('verify', '14', '--only', 'standard', '--wait', '60', timeout=120)
        proc = self.run_cli('status', '14', '--brief')
        self.assertIn('verify fail at standard/smoke', proc.stdout)
        self.assertIn('NEXT fix the verify failure: corner verify 14', proc.stdout)
        data = json.loads(self.run_cli('--json', 'status', '14', '--brief').stdout)
        self.assertEqual(data['verify']['failed'], 'standard/smoke')

    def test_released_master_verified(self):
        episode.mark_released(self.project, 14, self.sha)
        proc = self.run_cli('status', '14', '--brief')
        self.assertIn(f'Part 14 • released • master {self.sha[:12]} verified', proc.stdout)
        self.assertIn('already released', proc.stdout)

    def test_next_names_the_running_job(self):
        import fcntl
        import os
        import time
        locks = self.tmp / 'locks'
        locks.mkdir(exist_ok=True)
        fd = os.open(locks / 'part14.lock', os.O_RDWR | os.O_CREAT, 0o644)
        self.addCleanup(os.close, fd)
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        os.write(fd, str(os.getpid()).encode())
        job_file = locks / 'part14.job.json'
        cases = [
            ({'kind': 'verify', 'mode': 'standard+episode'},
             'wait: rerun corner verify 14 --only standard,episode to attach'),
            ({'kind': 'verify', 'mode': 'standard+episode+release'},
             'wait: rerun corner verify 14 to attach'),
            ({'kind': 'build', 'mode': 'clip',
              'command': ['bash', 'episodes/part14/build.sh', 'clip', '1267', '1432']},
             'wait: rerun corner build 14 clip 1267 1432 to attach'),
            ({'kind': 'build', 'mode': 'look',
              'command': ['sh', 'episodes/part14/run', 'engine/render_cut.py', 'look']},
             'wait: rerun corner build 14 look to attach'),
            ({'kind': 'check', 'mode': 'deep'}, 'wait: rerun corner check 14 --deep to attach'),
            (None, 'wait: corner release 14 --status'),
        ]
        for job, hint in cases:
            with self.subTest(job=job):
                if job is None:
                    job_file.unlink()
                else:
                    job_file.write_text(json.dumps({'status': 'running', 'episode': 14,
                                                    'started': time.time(), **job}))
                brief = self.run_cli('status', '14', '--brief')
                self.assertIn('NEXT ' + hint, brief.stdout)
                self.assertNotIn('rerun the build command', brief.stdout)
                full = self.run_cli('status', '14')
                self.assertIn('NEXT ' + hint, full.stdout)

    def test_latest_episode_by_default(self):
        proc = self.run_cli('status', '--brief')
        self.assertIn('RESULT ok cmd=status ep=14', proc.stdout)


class HelpTopicTests(CornerTestCase):
    def test_card_help_names_the_live_card_and_no_shared_guide(self):
        card = episode.make_episode(self.project, 14)/'EPISODE.md'
        card.write_text(card.read_text().replace('Ending • a fact', 'Ending • TODO'))
        text = self.run_cli('explain', 'card-unfinished', '--episode', 14).stdout
        self.assertIn('live: ', text)
        self.assertIn('episodes/part14/EPISODE.md', text)
        for guide in ('PLAN_NEXT.md', 'FILMMAKING.md', 'guide-draft'):
            self.assertNotIn(guide, text)

    def test_review_paths_follow_the_episode_layout(self):
        for name in ('review', 'evidence'):
            usage = self.run_cli(name, '--help').stdout
            self.assertIn('episodes/partN/shots.json', usage)
            self.assertNotIn('next/', self.run_cli('help', name).stdout + usage)

    def test_every_command_has_usage_and_examples(self):
        for name in sorted(SPECS):
            with self.subTest(command=name):
                proc = self.run_cli('help', name)
                self.assertEqual(proc.returncode, 0, proc.stdout)
                lines = proc.stdout.strip().splitlines()
                self.assertLessEqual(len(lines), 15)
                self.assertTrue(lines[0].startswith(f'{name}: '))
                self.assertTrue(lines[1].startswith(f'usage: corner {name}'))
                self.assertEqual(SPECS[name], get_command(name).HELP)
                examples = get_command(name).EXAMPLES
                self.assertTrue(examples)
                for cmd, does in examples:
                    self.assertIn(f'corner {name}', cmd)
                    self.assertTrue(does)
                    self.assertIn(cmd, proc.stdout)

    def test_examples_cover_every_new_command_option(self):
        for name in NEW_COMMANDS:
            text = ' '.join(cmd for cmd, _ in get_command(name).EXAMPLES)
            for option in options_of(name):
                with self.subTest(command=name, option=option):
                    self.assertIn(option, text)
        for name, options in NEW_OPTIONS.items():
            text = ' '.join(cmd for cmd, _ in get_command(name).EXAMPLES)
            for option in options:
                with self.subTest(command=name, option=option):
                    self.assertIn(option, text)
        explain = ' '.join(cmd for cmd, _ in get_command('explain').EXAMPLES)
        self.assertIn('corner explain -', explain)

    def test_help_topic_json_and_unknown(self):
        proc, data = self.run_json('help', 'verify')
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(data['command'], 'verify')
        self.assertIn('--only', data['usage'])
        self.assertTrue(any(e['cmd'] == 'corner verify 14 --dry-run' for e in data['examples']))
        proc = self.run_cli('help', 'nosuch')
        self.assertEqual(proc.returncode, 2)
        self.assertIn("matches 'nosuch'", proc.stdout)

    def test_catalogue_lists_new_commands(self):
        proc = self.run_cli('help')
        for name in NEW_COMMANDS:
            self.assertIn(f'\n{name} ', proc.stdout)
        self.assertIn('corner help COMMAND for examples', proc.stdout)


if __name__ == '__main__':
    unittest.main()
