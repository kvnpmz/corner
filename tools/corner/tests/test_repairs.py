"""Repair advice follows the state a film is in. It never rebuilds an approved film and never touches its record."""
import json
import os
import signal
import subprocess
import sys
import time
import unittest

from common import CornerTestCase, VENV_PY
from cornerctl import recovery, repairs
import episode

OLD, NEW = 'a'*64, 'b'*64
RELEASE = f'corner release 14 --sha {OLD}'
WITHDRAW = f'corner release 14 --withdraw --sha {OLD}'
READS = ('corner status 14', 'corner release 14 --status', 'corner release 14 --preflight', 'corner prompt check 14',
         'corner doctor', 'corner verify 14 --dry-run --json')


def film(**facts):
    return dict(dict(episode=14, state='production', why='', next='corner status 14 --resume', contract='directed-v1',
                     known=True, wiring=None, candidate=OLD, approved=None, delivery=None, job=None), **facts)


class Advice(unittest.TestCase):
    """Every known failure in every state, without a film."""

    def each(self, now, live=False):
        return [(entry, *recovery.advise(entry, now, '/w', live=live)) for entry in repairs.CATALOGUE]

    def test_every_failure_has_a_cause_and_a_way_out(self):
        self.assertEqual(len(repairs.BY_KEY), len(repairs.CATALOGUE))
        for entry, commands, note, stop in self.each(film()):
            self.assertTrue(entry.title and entry.cause and (commands or note or stop), entry.key)
            self.assertNotRegex(' '.join([note, stop, *commands]), r'\{(n|slot|root)\}')
            self.assertTrue(all(c.startswith(('corner ', 'git -C /w status ', 'git -C /w diff ')) for c in commands), commands)

    def test_an_approved_film_is_only_released_or_looked_at(self):
        for live in (False, True):
            for entry, commands, note, stop in self.each(film(state='releasing', approved=OLD), live):
                for command in commands:
                    self.assertTrue(command == RELEASE or command in READS or command.startswith('git -C /w status '), command)
                if not entry.anytime:
                    self.assertTrue(bool(commands) != bool(stop), entry.key)
                    self.assertEqual(WITHDRAW in stop, bool(stop), entry.key)
                if live and not entry.anytime and entry.key != 'card-unfinished':
                    self.assertTrue(stop.startswith('tell the owner'), (entry.key, stop))

    def test_an_approval_of_other_bytes_is_for_the_owner(self):
        for candidate, there in ((NEW, NEW[:12]), (None, 'it is gone')):
            for entry, commands, _, stop in self.each(film(state='releasing', approved=OLD, candidate=candidate)):
                if not entry.anytime:
                    self.assertEqual(commands, [], entry.key)
                    self.assertIn(OLD[:12], stop)
                    self.assertIn(there, stop)
                    self.assertIn('Only the owner can take an approval back', stop)

    def test_an_interrupted_delivery_goes_on_with_the_movie_in_its_journal(self):
        now = film(state='releasing', approved=OLD, candidate=None, delivery=dict(step='commit', sha=OLD))
        for entry, commands, note, stop in self.each(now):
            if not entry.anytime and not entry.stop or entry.key in recovery.RESUMES:
                self.assertEqual((commands, stop), ([RELEASE], ''), entry.key)
                self.assertIn('stopped after "commit"', note)
            self.assertNotIn('--withdraw', stop)

    def test_other_states_have_their_own_next_step(self):
        for state, following in (('released', 'corner status 14'), ('free', 'corner prompt plan 14'),
                                 ('planned', 'corner prompt produce 14'), ('interrupted', 'corner fork 14')):
            for entry, commands, _, stop in self.each(film(state=state, next=following)):
                if not entry.anytime:
                    self.assertEqual((commands, stop), ([following], ''), entry.key)

    def test_other_production_rules_are_left_alone(self):
        for entry, commands, _, stop in self.each(film(contract='directed-v0', known=False)):
            if not entry.anytime:
                self.assertEqual(commands, [], entry.key)
                self.assertIn('Never edit contract.toml', stop)

    def test_a_running_job_is_joined_and_nothing_else_is_started(self):
        job = dict(state='running', kind='prepare', secs=42, command='corner prepare 14 --candidate')
        for entry, commands, note, _ in self.each(film(job=job)):
            if not entry.anytime or entry.key == 'job-running':
                self.assertEqual(commands, [job['command']], entry.key)
                self.assertIn('running for 42s', note)

    def test_error_text_of_any_layout_and_episode_finds_its_cause(self):
        for text, key in (('missing next/candidate.sha256', 'sidecar-missing'),
                          ('missing episodes/part31/candidate.sha256', 'sidecar-missing'),
                          ('ERROR engine sources changed after the candidate', 'engine-stale'),
                          ('stale lock, audition and approve again', 'takes-unlocked'),
                          ('ValueError: stale performance, run corner build N prep', 'direction-stale'),
                          ('run corner prepare 31, which commits episodes/part31/a.py', 'uncommitted-own'),
                          ('changed since the approval: engine/a.py', 'changed-after-approval'),
                          ('hear: Nano cannot run on the graphics chip, BackendError: status 8', 'transcriber'),
                          ('OSError: [Errno 28] No space left on device', 'disk')):
            self.assertEqual(repairs.match(text)[0].key, key, text)
        self.assertEqual(repairs.match('the quick brown fox'), [])
        self.assertEqual(repairs.infer_episode('RESULT fail cmd=verify ep=31 secs=2'), 31)
        self.assertEqual(repairs.infer_sha(f'candidate {NEW.upper()} x'), NEW)


class Films(CornerTestCase):
    """The same advice from the commands, on a small film in Git."""

    def test_a_refusal_nobody_knows_still_names_a_next_step(self):
        for _ in range(2):
            proc = self.run_cli('evidence', 14, '--snapshot', 'first')
        self.assertEqual(proc.returncode, 3, proc.stdout)
        self.assertIn('preserving existing iteration', proc.stdout)
        self.assertIn('NEXT corner status 14', proc.stdout)

    def setUp(self):
        super().setUp()
        self.part = episode.make_episode(self.project, 14)
        self.sha = episode.sha(self.part/'candidate.mp4')
        self.release = f'corner release 14 --sha {self.sha}'

    def explain(self, text):
        proc, data = self.run_json('explain', text, '--episode', 14)
        self.assertEqual(proc.returncode, 0, data)
        return data

    def record(self):
        return {p.name: p.read_bytes() for p in (self.part/'checks/release').glob('*.json')}

    def test_an_approved_film_from_first_step_to_withdrawal(self):
        proc = self.run_cli('release', 14, '--sha', self.sha, '--until', 'promote')
        self.assertEqual(proc.returncode, 0, proc.stdout)
        before = self.record()
        self.assertEqual(self.run_json('status', 14)[1]['next'][0].split(' • ')[0], self.release)
        self.assertEqual(self.run_json('release', 14, '--preflight')[1]['next'], [self.release])
        self.assertIn(f'Approved by the owner • {self.sha}', self.run_cli('status', 14, '--resume').stdout)
        self.assertIn(f'WAITING at verify\nNEXT {self.release}\n', self.run_cli('release', 14, '--status').stdout)
        for command in (('build', 14, 'prep'), ('prepare', 14), ('prepare', 14, '--candidate'), ('verify', 14),
                        ('check', 14), ('direct', 14, 'compile')):
            proc = self.run_cli(*command)
            self.assertEqual(proc.returncode, 3, command)
            self.assertIn('release already started for Part 14', proc.stdout)
            self.assertIn('NEXT corner release 14 --status', proc.stdout)
        (self.project/'engine/rig.py').write_text('SPINE = 4\n')
        said = self.explain('the live engine changed after the candidate was reviewed')
        self.assertEqual((said['live']['true'], said['fixes']), (True, []))
        self.assertIn(f'corner release 14 --withdraw --sha {self.sha}', said['stop'])
        proc, data = self.run_json('release', 14, '--preflight')
        self.assertEqual((proc.returncode, data['next']), (1, []))
        self.assertIn('NEXT stop, tell the owner what changed', data['summary'][-1])
        (self.project/'engine/rig.py').write_text('SPINE = 3\n')
        movie = (self.part/'candidate.mp4').read_bytes()
        (self.part/'candidate.mp4').write_bytes(b'another cut')
        brief = self.run_cli('status', 14, '--brief').stdout
        self.assertIn('stopped, the owner has to decide\nNEXT stop, tell the owner that they approved '
                      + self.sha[:12], brief)
        said = self.explain('candidate-missing')
        self.assertEqual((said['live']['instead'], said['fixes']), ('sidecar-stale', []))
        self.assertEqual(before, self.record())
        (self.part/'candidate.mp4').write_bytes(movie)
        self.assertEqual(self.run_cli('release', 14, '--withdraw', '--sha', self.sha).returncode, 0)
        proc, data = self.run_json('status', 14)
        self.assertEqual((data['stage'], data['waiting']), ('candidate-ready', 'owner'))
        self.assertTrue(data['next'][0].startswith(f'corner gate 14 --sha {self.sha}'))

    def test_an_interrupted_delivery_says_the_same_everywhere(self):
        self.assertEqual(self.run_cli('release', 14, '--sha', self.sha, '--until', 'card').returncode, 0)
        tool = self.tmp/'tools/corner'
        code = ('import sys\nfrom cornerrelease import cli, selection\nold = selection.boundary\n'
                'def cut(project, step, record):\n    old(project, step, record)\n'
                '    if step == "commit":\n        raise SystemExit(77)\n'
                'selection.boundary = cut\nraise SystemExit(cli.main())\n')
        env = dict(os.environ, CORNER_CONFIG=str(self.cfg), PYTHONPATH=os.pathsep.join([str(tool), str(tool/'release')]))
        cut = subprocess.run([VENV_PY, '-B', '-P', '-c', code, '14', '--sha', self.sha], cwd=self.project, env=env,
                             capture_output=True, text=True)
        self.assertEqual(cut.returncode, 77, cut.stdout + cut.stderr)
        self.assertEqual(self.explain('delivery incomplete')['fixes'], [self.release])
        self.assertEqual(self.explain('engine-stale')['fixes'], [self.release])
        self.assertTrue(self.run_json('status', 14)[1]['next'][0].startswith(self.release))
        self.assertEqual(self.run_json('release', 14, '--preflight')[1]['next'], [self.release])
        self.assertIn('NEXT corner release 14 --preflight', self.run_cli('release', 14, '--status').stdout)
        proc = self.run_cli('prepare', 14)
        self.assertEqual(proc.returncode, 3)
        self.assertIn('NEXT corner release 14 --status', proc.stdout)
        done = self.run_cli('release', 14, '--sha', self.sha)
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertEqual(self.explain('engine-stale')['fixes'], ['corner status 14'])
        self.assertIn('already released', self.run_cli('status', 14, '--brief').stdout)

    def test_uncommitted_files_stop_the_gate_and_the_approval(self):
        script = 'episodes/part14/SCRIPT.md'
        subprocess.run(['git', 'rm', '-q', '--cached', script], cwd=self.project, check=True)
        subprocess.run(['git', 'commit', '-qm', 'forgotten'], cwd=self.project, check=True)
        gate = self.run_cli('gate', 14, '--sha', self.sha)
        self.assertEqual(gate.returncode, 3)
        self.assertIn(f'uncommitted-own: run corner prepare 14, which commits {script}', gate.stdout)
        self.assertIn('NEXT corner prepare 14 --candidate', gate.stdout)
        refused = self.run_cli('release', 14, '--sha', self.sha)
        self.assertEqual(refused.returncode, 3)
        self.assertIn(f'run corner prepare 14, which commits {script}', refused.stdout)
        self.assertEqual(self.record(), {})
        episode.commit(self.project, 'the script')
        self.assertEqual(self.run_cli('gate', 14, '--sha', self.sha).returncode, 0)

    def test_resume_shows_the_notes_on_this_movie_and_says_when_there_are_none(self):
        notes = self.part/'checks/review-notes.txt'
        notes.write_text(f'## Candidate {OLD}\nThe old cut dragged.\n\n## Candidate {self.sha}\nThe turn lands now.\n')
        shown = self.run_cli('status', 14, '--resume').stdout
        self.assertIn('Notes on this movie • The turn lands now.', shown)
        self.assertNotIn('dragged', shown)
        notes.write_text(f'## Candidate {OLD}\nThe old cut dragged.\n\n## Candidate {self.sha}\n')
        shown = self.run_cli('status', 14, '--resume').stdout
        self.assertIn(f'No notes on this movie yet. The latest are about {OLD[:12]} • The old cut dragged.', shown)

    def test_resume_names_what_changed_since_the_newest_movie(self):
        def git(*args):
            return subprocess.run(['git', *args], cwd=self.project, check=True, capture_output=True, text=True).stdout.strip()

        def since():
            return next((line for line in self.run_cli('status', 14, '--resume').stdout.splitlines()
                         if line.startswith('Changed since')), None)

        self.assertIsNone(since())
        git('update-ref', 'refs/corner/part14/workprint', 'HEAD')
        self.assertEqual(since(), 'Changed since the last workprint • nothing')
        (self.part/'staging.py').write_text('LIGHT = 1\n')
        (self.part/'lamp.py').write_text('LAMP = 1\n')
        self.assertEqual(since(), 'Changed since the last workprint • lamp.py, staging.py')
        episode.commit(self.project, 'sources of the review movie')
        (self.part/'checks/attempts.jsonl').write_text(json.dumps(dict(
            round=1, ended='2099-01-01T00:00:00Z', movie=self.sha, commit=git('rev-parse', 'HEAD'))) + '\n')
        self.assertEqual(since(), 'Changed since the last candidate • nothing')
        (self.part/'lamp.py').write_text('LAMP = 2\n')
        self.assertEqual(since(), 'Changed since the last candidate • lamp.py')

    def test_files_that_corner_refuses_are_told_the_same_way_everywhere(self):
        kept = {name: (self.part/name).read_bytes() for name in ('play.py', 'run', 'staging.py', 'release.toml', 'contract.toml',
                                                                 'EPISODE.md')}
        def put(name, data):
            (self.part/name).write_bytes(data)
        def link():
            (self.part/'other.py').symlink_to('staging.py')
        for key, harm, says, way in (
                ('managed-changed', lambda: put('play.py', b'print(1)\n'), 'play.py', 'corner fork 14'),
                ('starter-missing', (self.part/'run').unlink, 'part14/run is missing', 'corner fork 14'),
                ('source-refused', lambda: put('staging.py', b'def ('), 'staging.py, line 1', 'corner lint 14'),
                ('wiring-changed', (self.part/'release.toml').unlink, 'release.toml is missing', f'git -C {self.project} diff -- '),
                ('wiring-changed', (self.part/'contract.toml').unlink, 'contract.toml is missing', f'git -C {self.project} diff -- '),
                ('wiring-changed', (self.part/'EPISODE.md').unlink, 'EPISODE.md is missing', f'git -C {self.project} diff -- '),
                ('linked-file', link, 'other.py is a link', None)):
            harm()
            look = f'corner explain {key} --episode 14'
            proc, now = self.run_json('status', 14)
            self.assertEqual((proc.returncode, now['next'][0].split(' • ')[0]), (0, look), now)
            self.assertIn(says, now['next'][0])
            for command in (('prepare', 14), ('build', 14, 'prep'), ('verify', 14), ('direct', 14, 'takes'),
                            ('gate', 14, '--sha', self.sha)):
                proc, said = self.run_json(*command)
                self.assertEqual((proc.returncode, said['next']), (3, [look]), (key, command, said))
                self.assertIn(says, said['errors'][0])
            proc, said = self.run_json('release', 14, '--sha', self.sha)
            self.assertEqual((proc.returncode, said['next']), (3, ['corner release 14 --preflight']), said)
            proc, said = self.run_json('release', 14, '--preflight')
            self.assertEqual((proc.returncode, [f.split(':')[0] for f in said['errors']]), (1, [key]), said)
            for asked in (key, 'engine-stale'):
                said = self.explain(asked)
                self.assertEqual((said['live']['true'], said['live']['instead']),
                                 (True, None) if asked == key else (False, key), said)
                self.assertTrue(said['fixes'][0].startswith(way) if way else said['note'], said)
            (self.part/'other.py').unlink(missing_ok=True)
            if key == 'managed-changed':
                proc = self.run_cli('fork', 14)
                self.assertEqual(proc.returncode, 3)
                self.assertIn('Move your changed copy out of episodes/part14', proc.stdout)
                (self.part/'play.py').unlink()
            if way == 'corner fork 14':
                self.assertIn('Restored', self.run_cli('fork', 14).stdout)
            for name, data in kept.items():
                if way == 'corner fork 14':
                    self.assertEqual((self.part/name).read_bytes(), data, name)
                put(name, data)
        self.assertEqual(self.run_cli('gate', 14, '--sha', self.sha).returncode, 0)
        self.assertEqual(self.explain('managed-changed')['live']['true'], False)

    def test_other_rules_and_free_numbers(self):
        stamp = self.part/'contract.toml'
        stamp.write_text(stamp.read_text().replace('directed-v1', 'directed-v0'))
        said = self.explain('engine-stale')
        self.assertEqual(said['fixes'], [])
        self.assertIn('Never edit contract.toml', said['stop'])
        self.assertIn('stopped, the owner has to decide\nNEXT stop, tell the owner. Never edit contract.toml',
                      self.run_cli('status', 14, '--brief').stdout)
        proc, data = self.run_json('release', 14, '--preflight')
        self.assertEqual((proc.returncode, data['next']), (1, []))
        self.assertIn('NEXT stop, tell the owner', data['summary'][-1])
        proc, data = self.run_json('explain', 'engine-stale', '--episode', 15)
        self.assertEqual(data['fixes'], ['corner prompt plan 15'])
        (self.project/'episodes/part16').mkdir()
        (self.project/'episodes/part16/notes.txt').write_text('not from corner')
        for n, why, following in ((15, 'Part 15 is free', 'corner prompt plan 15'), (16, 'did not create notes.txt', 'corner status 16')):
            for command in (('prepare', n), ('save', n, 'prep'), ('build', n, 'prep'), ('verify', n)):
                proc, data = self.run_json(*command)
                self.assertEqual((proc.returncode, data['next']), (3, [following]), (command, data))
                self.assertIn(why, data['errors'][0])
        self.assertIn('NEXT stop, Part 16 is already taken', self.run_cli('status', 16).stdout)


class Jobs(CornerTestCase):
    """What the last job came to, told from its record and the lock."""

    def setUp(self):
        super().setUp()
        self.install_fake_build(12)
        self.slot = self.project/'episodes/part12'

    def production(self, code):
        (self.project/'engine/production.py').write_text(code)

    def test_a_failed_build_names_the_repair_and_then_itself(self):
        for text, following in (
                ('stale lock, audition and approve again', 'corner build 12 voices, then corner build 12 models'),
                ('No space left on device', 'corner doctor, then corner build 12 models'),
                ('something new', 'inspect ')):
            with self.subTest(text):
                self.production(f'import sys\nsys.exit("ValueError: {text}")\n')
                proc, data = self.run_json('build', 12, 'models', '--wait', 20)
                self.assertEqual(proc.returncode, 1, data)
                self.assertTrue(data['summary'][-1].startswith('NEXT ' + following), data['summary'])
                self.assertEqual(data['next'][-1], 'corner build 12 models')
        proc, data = self.run_json('status', 12)
        self.assertEqual(data['job']['state'], 'failed')
        self.assertIn('Last job • build 12 models failed', '\n'.join(data['summary']))
        self.production('print("PASS")\n')
        self.assertEqual(self.run_cli('build', 12, 'models', '--wait', 20).returncode, 0)
        self.assertEqual(self.run_json('status', 12)[1]['job']['state'], 'finished')

    def test_a_killed_job_is_told_apart_from_a_running_one_even_after_a_restart(self):
        self.production('import time\nprint("started", flush=True)\ntime.sleep(60)\n')
        self.assertEqual(self.run_cli('build', 12, 'models', '--detach').returncode, 0)
        lock = self.tmp/'locks/part12.lock'
        wanted = 'corner build 12 models'
        for _ in range(100):
            job = self.run_json('status', 12)[1]['job']
            if job['pid'] and (self.slot/'checks/cli/job.json').is_file():
                break
            time.sleep(.05)
        self.assertEqual((job['state'], job['command']), ('running', wanted))
        self.assertIn(wanted, self.run_json('explain', 'scene-check', '--episode', 12)[1]['fixes'])
        self.assertIn('build 12 models has been running for', self.run_cli('doctor').stdout)
        os.killpg(int(lock.read_text()), signal.SIGKILL)
        for restarted in (False, True):
            with self.subTest(restarted=restarted):
                if restarted:
                    for path in (self.tmp/'locks').iterdir():
                        path.unlink()
                proc, data = self.run_json('status', 12)
                self.assertEqual((data['job']['state'], data['job']['command']), ('cut off', wanted), data)
                self.assertEqual(data['next'], [f'{wanted} • it was cut off, the same command carries on'])
                self.assertIn('build 12 models was cut off', self.run_cli('doctor').stdout)

    @unittest.skipUnless(os.geteuid() == 0, 'ownership needs root')
    def test_a_root_job_hands_its_files_to_the_folders_owner(self):
        outside = self.tmp/'outside'
        outside.write_text('mine')
        for top, dirs, files in os.walk(self.project):
            for name in ('.', *dirs, *files):
                os.lchown(os.path.join(top, name), 1234, 1234)
        self.production('from pathlib import Path\np = Path("episodes/part12/work/deep")\np.mkdir(parents=True)\n'
                        '(p/"frame.png").write_text("x")\nPath("library/vo").mkdir(parents=True)\n'
                        'Path("library/vo/take.wav").write_text("x")\nprint("PASS")\n')
        self.assertEqual(self.run_cli('build', 12, 'models', '--wait', 20).returncode, 0)
        wrong = [str(p) for p in self.slot.rglob('*') if (p.lstat().st_uid, p.lstat().st_gid) != (1234, 1234)]
        self.assertEqual(wrong, [])
        self.assertTrue((self.slot/'work/deep/frame.png').is_file() and (self.slot/'checks/cli/job.json').is_file())
        from cornerctl.util import hand_back
        (self.slot/'link').symlink_to(outside)
        hand_back(self.slot, self.project/'missing')
        self.assertEqual((os.lstat(self.slot/'link').st_uid, outside.stat().st_uid), (1234, 0))
        root_owned = self.tmp/'rooted'
        root_owned.mkdir()
        (root_owned/'a').touch()
        hand_back(root_owned)
        self.assertEqual((root_owned/'a').stat().st_uid, 0)


if __name__ == '__main__':
    unittest.main()
