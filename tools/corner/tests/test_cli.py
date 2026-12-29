"""CLI contract tests for help, prompt, gate, status, lint, doctor and release."""

import hashlib
import json
import os
import shutil
import subprocess
import unittest
import episode
from common import stamped
from pathlib import Path

from common import CornerTestCase, FIXTURES, TOOLS, VENV_PY


def sha_of(data):
    return hashlib.sha256(data).hexdigest()


class CoreCliTests(CornerTestCase):
    def test_help_default_and_json_contract(self):
        proc = self.run_cli('help')
        self.assertEqual(proc.returncode, 0)
        lines = proc.stdout.strip().splitlines()
        self.assertLessEqual(len(lines), 15)
        self.assertTrue(lines[-1].startswith('RESULT ok cmd=help'))
        self.assertIn('metrics', proc.stdout)

        proc = self.run_cli('help', '--json')
        self.assertEqual(proc.returncode, 0)
        raw = proc.stdout.strip()
        self.assertTrue(raw.startswith('{') and raw.endswith('}'))
        self.assertLessEqual(len(raw.encode()), 2048)
        data = json.loads(raw)
        self.assertTrue(data['ok'])
        self.assertEqual(data['result'], 'ok')
        self.assertEqual(data['cmd'], 'help')
        names = {c['name'] for c in data['commands']}
        self.assertIn('status', names)
        self.assertIn('metrics', names)

    def test_usage_error_exit_two(self):
        proc = self.run_cli('nosuch')
        self.assertEqual(proc.returncode, 2)
        self.assertIn('RESULT error', proc.stdout)
        proc = self.run_cli('build')
        self.assertEqual(proc.returncode, 2)
        self.assertIn('RESULT', proc.stdout)


class PromptTests(CornerTestCase):
    def test_plan_iterate_and_release_validation(self):
        proc = self.run_cli('prompt', 'plan', '12', '--decision', 'Choose option A.')
        self.assertEqual(proc.returncode, 0)
        self.assertIn(f'Plan The Corner Part 12, following {self.project}/PLAN_NEXT.md to the letter.', proc.stdout)
        self.assertIn('Choose option A.', proc.stdout)
        self.assertEqual(self.run_cli('prompt', 'iterate', '12', '--notes', 'Tighten it').returncode, 3)

        out=episode.make_episode(self.project,11)
        notes = self.tmp / 'notes.txt'
        notes.write_text('Tighten the {opening} in next/early.\n')
        proc, data = self.run_json('prompt', 'iterate', '11', '--notes', f'@{notes}')
        self.assertEqual(proc.returncode, 0)
        self.assertIn(notes.read_text(), data['prompt'])
        self.assertIn('Do not release it.', data['prompt'])

        sha=episode.sha(out/'candidate.mp4')
        self.assertIn(sha, data['prompt'])
        proc = self.run_cli('prompt', 'release', '11', '--sha', sha)
        self.assertEqual(proc.returncode, 0)
        self.assertTrue(proc.stdout.splitlines()[0].startswith(
            f'I approve The Corner Part 11 for release, SHA-256 {sha}.'))
        self.assertIn('Printing it approves nothing', proc.stdout)
        self.assertFalse((out/'checks/release').exists())
        for args in (('11', '--sha', 'c' * 64), ('11', '--sha', 'not-a-sha'), ('99', '--sha', sha)):
            self.assertEqual(self.run_cli('prompt', 'release', *args).returncode, 3)

    def test_iteration_is_scoped_to_the_live_cut_and_never_approves(self):
        part = episode.make_episode(self.project, 11)
        (part/'PROMPT.md').write_text('## This film\n### Story\nA missing bus.\n### Fixed\nKeep the ending.\n'
                                      '### References\nUse the blue sign.\n## How to work\n')
        sha = episode.sha(part/'candidate.mp4')
        (part/'checks/review-notes.txt').write_text('Private to this cut. Check the last word.')
        notes = "  Keep {N} and {SHA}.\nChange only the opening.  "
        proc, data = self.run_json('prompt', 'iterate', 11, '--notes', notes)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        for words in (notes, sha, 'Keep the ending.', 'A missing bus.', 'Use the blue sign.', 'Check the last word.',
                      'CONTRACT.md', 'Do not release it.', 'episodes/part11'):
            self.assertIn(words, data['prompt'])
        self.assertNotIn('shots', data['resume'])
        self.assertEqual(data['resume']['candidate_sha256'], sha)
        self.assertFalse((part/'checks/release').exists())
        (part/'checks/release').mkdir()
        (part/'checks/release/approval.json').write_text(json.dumps({'sha': sha}))
        self.assertEqual(self.run_cli('prompt', 'iterate', 11, '--notes', notes).returncode, 3)


class GateTests(CornerTestCase):
    def test_gate_pass_and_refusals(self):
        out=episode.make_episode(self.project,9)
        movie=out/'candidate.mp4'
        sidecar=out/'candidate.sha256'
        sha=episode.sha(movie)
        proc = self.run_cli('gate', '9', '--sha', sha)
        self.assertEqual(proc.returncode, 0)
        self.assertIn(f'PASS {sha}', proc.stdout)
        self.assertIn('RESULT ok cmd=gate ep=9', proc.stdout)

        proc = self.run_cli('gate', '9', '--sha', '0' * 64)
        self.assertEqual(proc.returncode, 3)
        self.assertIn('RESULT refused', proc.stdout)

        proc = self.run_cli('gate', '9', '--sha', 'short')
        self.assertEqual(proc.returncode, 3)

        movie.write_bytes(b'tampered')
        proc = self.run_cli('gate', '9', '--sha', sha)
        self.assertEqual(proc.returncode, 3)
        self.assertEqual(sidecar.read_text(), f'{sha}  episodes/part9/candidate.mp4\n')


class StatusTests(CornerTestCase):
    def test_released_stage_and_json(self):
        master = self.project / 'films/part7.mp4'
        master.write_bytes(b'master bytes')
        sha = sha_of(master.read_bytes())
        master.with_suffix('.md').write_text(f'# Part 7\nIts SHA-256 is `{sha}`.\n')

        from measurements import put
        put(self.project/'history/index.json',dict(parts=[dict(part=7,master=dict(sha256=sha),
            card=dict(sha256=episode.sha(master.with_suffix('.md'))),checks=None,layout='copied-core')]))
        proc = self.run_cli('status', '7')
        self.assertEqual(proc.returncode, 0)
        lines = proc.stdout.strip().splitlines()
        self.assertLessEqual(len(lines), 20)
        self.assertTrue(lines[0].startswith('Part 7'))
        self.assertIn('released', lines[0])
        self.assertIn('verified', proc.stdout)
        self.assertTrue(lines[-1].startswith('RESULT ok cmd=status ep=7'))

        proc, data = self.run_json('status', '7')
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(data['stage'], 'released')
        self.assertTrue(data['master']['verified'])
        self.assertFalse(data['checks']['present'])

    def test_candidate_ready_planned_and_not_started(self):
        out=episode.make_episode(self.project,8)
        movie=out/'candidate.mp4'
        sha=episode.sha(movie)
        proc = self.run_cli('status', '8')
        self.assertEqual(proc.returncode, 0)
        self.assertIn('candidate-ready', proc.stdout)
        self.assertIn(sha, proc.stdout)

        movie.unlink()
        (out / 'candidate.sha256').unlink()
        planning=self.project/'episodes/part9'
        planning.mkdir()
        (planning/'PROMPT.md').write_text('brief')
        proc = self.run_cli('status', '9')
        self.assertEqual(proc.returncode, 0)
        self.assertIn('planned', proc.stdout.splitlines()[0])

        proc = self.run_cli('status', '50')
        self.assertEqual(proc.returncode, 0)
        self.assertIn('not-started', proc.stdout.splitlines()[0])


class LintDoctorTests(CornerTestCase):
    def test_lint_report_and_doc_budgets(self):
        part=self.project/'episodes/part12'
        part.mkdir(parents=True)
        (part / 'PROMPT.md').write_text('short brief\n')
        (part / 'x.py').write_text("print('x')\n\n# line\n")
        (self.project / 'FILMMAKING.md').write_text('short\n')
        (self.project / 'PLAN_NEXT.md').write_text('short\n')
        (self.project / 'repo_map.py').write_text('import sys\nsys.exit(0)\n')
        proc = self.run_cli('lint', '12')
        self.assertEqual(proc.returncode, 0)
        lines = proc.stdout.strip().splitlines()
        self.assertLessEqual(len(lines), 15)
        self.assertIn('2 authored', proc.stdout)
        self.assertIn('F4 pass', proc.stdout)

        (part / 'big.py').write_text('\n'.join(f'x{i} = {i}' for i in range(1600)) + '\n')
        proc = self.run_cli('lint', '12')
        self.assertEqual(proc.returncode, 0)
        self.assertIn('F3 warning',proc.stdout)

    def test_doctor_rejects_missing_regular_and_linked_null_without_writes(self):
        import sys
        from common import TOOLS
        sys.path.insert(0, str(TOOLS))
        from cornerctl.commands.doctor import check_null, EnvError
        path = self.tmp/'null'
        with self.assertRaises(EnvError):
            check_null(path)
        self.assertFalse(path.exists())
        path.write_text('leave intact')
        with self.assertRaises(EnvError):
            check_null(path)
        self.assertEqual(path.read_text(), 'leave intact')
        link = self.tmp/'link'
        link.symlink_to('/dev/null')
        with self.assertRaises(EnvError):
            check_null(link)

    def test_doctor_read_only(self):
        proc = self.run_cli('doctor')
        self.assertEqual(proc.returncode, 0)
        lines = proc.stdout.strip().splitlines()
        self.assertLessEqual(len(lines), 15)
        for line in ('python ok • Python 3', 'render ok • ', 'movies ok • ffmpeg version', 'disk ok • ',
                     'commits no • git does not work here', 'voices no • ', 'listening no • needs the Codex CLI',
                     'jobs none running'):
            self.assertIn(line, proc.stdout)
        self.fake_codex()
        self.assertIn('listening ok • Logged in using ChatGPT', self.run_cli('doctor').stdout)
        self.assertTrue(lines[-1].startswith('RESULT ok cmd=doctor'))

    def test_doctor_names_the_chip_the_transcriber_really_loads_on(self):
        self.assertIn('transcripts no • no takes or movies can be checked. [Errno 2]', self.run_cli('doctor').stdout)
        hear = self.tmp/'missing-nano'
        hear.write_text('#!/bin/sh\n[ "$2" = "$(cat "$0.works")" ] && echo "Chip $*" && exit\ncat "$0.why" >&2\nexit 1\n')
        hear.chmod(0o755)
        works = Path(f'{hear}.works')
        why = "hear: Nano cannot run on the graphics chip, BackendError: loading model '/workspace/tools/nano/model/nano.gguf': status 8"
        Path(f'{hear}.why').write_text(why + '\n')
        works.write_text('vulkan')
        self.assertIn('transcripts ok • nano on the graphics chip, Chip --backend vulkan --chip\n', self.run_cli('doctor').stdout)
        works.write_text('cpu')
        self.assertIn(f'transcripts no • no takes or movies can be checked. {why}\n', self.run_cli('doctor').stdout,
                      'a processor that would work is not used unasked')
        self.cfg.write_text(self.cfg.read_text().replace('[limits]', '[limits]\ntranscribe_backend = "cpu"'))
        self.assertIn('transcripts ok • nano on the processor, Chip --backend cpu --chip, as corner.toml asks\n',
                      self.run_cli('doctor').stdout)
        self.cfg.write_text(self.cfg.read_text().replace('transcribe_backend = "cpu"', 'transcribe_backend = "cuda"'))
        self.assertIn('ERROR: transcribe_backend must be vulkan, the graphics chip, or cpu, the processor', self.run_cli('doctor').stdout)

    def test_doctor_fails_only_without_something_every_film_needs(self):
        self.cfg.write_text(self.cfg.read_text().replace(f'venv_python = "{VENV_PY}"', 'venv_python = "/missing/python3"'))
        proc, data = self.run_json('doctor')
        self.assertEqual(proc.returncode, 4)
        self.assertEqual({row['name'] for row in data['capabilities'] if row['needed'] and not row['ok']}, {'python', 'render'})
        self.assertEqual(len(data['errors']), 2, data['errors'])


class ReleasePassthroughTests(CornerTestCase):
    def test_release_dry_run_passthrough_to_corner_release(self):
        env = dict(os.environ)
        env['PYTHONDONTWRITEBYTECODE'] = '1'
        proc = subprocess.run(
            [VENV_PY, '-B', str(TOOLS / 'corner'), 'release', '10', '--sha',
             '95df0b345d82a5a6d42dc4ee152ba9c6a6c66299fc0c571b4ef33b92933f1dac',
             '--dry-run'],
            cwd=str(TOOLS), env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(proc.returncode, 3, proc.stdout + proc.stderr)
        self.assertIn('already released', proc.stdout)
        self.assertIn('RESULT refused', proc.stdout)

    def test_release_detach_and_status_flags_pass_through(self):
        slot=episode.make_episode(self.project,12)
        args_file = self.tmp / 'release-args.txt'
        tool = self.tmp / 'tools/corner/release/fake-release.sh'
        tool.write_text(
            '#!/bin/sh\n'
            f'printf "%s\\n" "$@" > "{args_file}"\n'
            'echo DETACHED\n')
        tool.chmod(0o755)
        self.cfg.write_text(self.cfg.read_text().replace(
            str(self.tmp/'tools/corner/release/corner-release'), str(tool)))
        proc = self.run_cli('release', '12', '--sha', episode.sha(slot/'candidate.mp4'),
                            '--from', 'verify', '--until', 'verify',
                            '--detach', '--json')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn('DETACHED', proc.stdout)
        captured = args_file.read_text().split()
        for flag in ('--sha', '--from', 'verify', '--until', '--detach',
                     '--json'):
            self.assertIn(flag, captured)

        proc = self.run_cli('release', '12', '--status', '--json')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        captured = args_file.read_text().split()
        self.assertIn('--status', captured)
        self.assertIn('--json', captured)


if __name__ == '__main__':
    unittest.main()
