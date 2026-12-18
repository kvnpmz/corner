"""CLI contract tests for help, prompt, gate, status, lint, doctor and release."""

import hashlib
import json
import os
import shutil
import subprocess
import unittest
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
    def test_produce_exact_text_and_brief_missing(self):
        part = self.project / 'part11'
        part.mkdir()
        (part / 'PROMPT.md').write_text('brief\n')
        proc = self.run_cli('prompt', 'produce', '11')
        self.assertEqual(proc.returncode, 0)
        expected = (
            f'Make The Corner Part 11 by following {self.project}/part11/PROMPT.md '
            'to the letter, working autonomously until the checked full-resolution '
            'review candidate is ready, then stop for my explicit SHA-256 approval.')
        lines = proc.stdout.strip().splitlines()
        self.assertEqual(lines[0], expected)
        self.assertTrue(lines[-1].startswith('RESULT ok cmd=prompt ep=11'))
        self.assertNotIn('brief=missing', proc.stdout)

        proc = self.run_cli('prompt', 'produce', '13')
        self.assertEqual(proc.returncode, 0)
        self.assertIn('WARNING brief missing', proc.stdout)
        self.assertIn('brief=missing', proc.stdout.splitlines()[-1])

    def test_ratchet_in_production_and_iteration_only(self):
        current = self.project / 'production/CURRENT.md'
        current.parent.mkdir()
        current.write_text('Active production')
        self.assertNotIn('ratchet', self.run_cli('prompt', 'produce', 16).stdout)
        pin = self.project / 'benchmarks/part15.json'
        pin.parent.mkdir()
        pin.write_text('{}')
        for args in [('produce', 16), ('iterate', 16, '--notes', 'Review a grip')]:
            proc, data = self.run_json('prompt', *args)
            self.assertEqual(0, proc.returncode)
            self.assertIn(str(current), data['prompt'])
            self.assertIn('corner ratchet 16', data['prompt'])
            self.assertNotIn('--record', data['prompt'])
            self.assertIn('explicit approval of the exact SHA-256', data['prompt'])
        self.assertNotIn('CURRENT.md', self.run_cli('prompt', 'plan', 16).stdout)
        self.assertNotIn('ratchet', self.run_cli('prompt', 'produce', 15).stdout)

    def test_plan_iterate_and_release_validation(self):
        proc = self.run_cli('prompt', 'plan', '12', '--decision', 'Choose option A.')
        self.assertEqual(proc.returncode, 0)
        self.assertIn(f'Plan The Corner Part 12, following {self.project}/PLAN_NEXT.md to the letter.', proc.stdout)
        self.assertIn('Choose option A.', proc.stdout)

        notes = self.tmp / 'notes.txt'
        notes.write_text('Tighten the opening.\n')
        proc = self.run_cli('prompt', 'iterate', '12', '--notes', f'@{notes}')
        self.assertEqual(proc.returncode, 0)
        self.assertIn('Tighten the opening.', proc.stdout)
        self.assertIn('one more Tier 1 iteration only', proc.stdout)

        sha = 'b' * 64
        out = self.project / 'out' / 'part11'
        out.mkdir(parents=True)
        (out / 'candidate.sha256').write_text(f'{sha}  out/part11/candidate.mp4\n')
        proc = self.run_cli('prompt', 'release', '11', '--sha', sha)
        self.assertEqual(proc.returncode, 0)
        self.assertTrue(proc.stdout.splitlines()[0].startswith(
            f'I approve Part 11 for release, SHA-256 {sha}.'))
        proc = self.run_cli('prompt', 'release', '11', '--sha', 'c' * 64)
        self.assertEqual(proc.returncode, 3)
        proc = self.run_cli('prompt', 'release', '11', '--sha', 'not-a-sha')
        self.assertEqual(proc.returncode, 3)
        proc = self.run_cli('prompt', 'release', '99', '--sha', sha)
        self.assertEqual(proc.returncode, 3)


class GateTests(CornerTestCase):
    def test_gate_pass_and_refusals(self):
        out = self.project / 'out' / 'part9'
        out.mkdir(parents=True)
        movie = out / 'candidate.mp4'
        movie.write_bytes(b'candidate bytes for gate')
        sha = sha_of(movie.read_bytes())
        sidecar = out / 'candidate.sha256'
        sidecar.write_text(f'{sha}  out/part9/candidate.mp4\n')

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
        self.assertEqual(sidecar.read_text(), f'{sha}  out/part9/candidate.mp4\n')


class StatusTests(CornerTestCase):
    def test_released_stage_and_json(self):
        part = self.project / 'part7'
        part.mkdir()
        out = self.project / 'out' / 'part7'
        (out / 'delivery').mkdir(parents=True)
        (out / 'delivery' / 'SHA256SUMS').write_text('x\n')
        master = self.project / 'out' / 'part7.mp4'
        master.write_bytes(b'master bytes')
        sha = sha_of(master.read_bytes())
        (part / 'EPISODE.md').write_text(f'# Part 7\nIts SHA-256 is `{sha}`.\n')

        proc = self.run_cli('status', '7')
        self.assertEqual(proc.returncode, 0)
        lines = proc.stdout.strip().splitlines()
        self.assertLessEqual(len(lines), 20)
        self.assertTrue(lines[0].startswith('Part 7'))
        self.assertIn('released', lines[0])
        self.assertIn('verified', proc.stdout)
        self.assertIn('Delivery', proc.stdout)
        self.assertIn('present', proc.stdout)
        self.assertTrue(lines[-1].startswith('RESULT ok cmd=status ep=7'))

        proc, data = self.run_json('status', '7')
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(data['stage'], 'released')
        self.assertTrue(data['master']['verified'])
        self.assertTrue(data['delivery']['present'])

    def test_candidate_ready_planned_and_not_started(self):
        out = self.project / 'out' / 'part8'
        out.mkdir(parents=True)
        movie = out / 'candidate.mp4'
        movie.write_bytes(b'candidate 8')
        sha = sha_of(movie.read_bytes())
        (out / 'candidate.sha256').write_text(f'{sha}  out/part8/candidate.mp4\n')
        (self.project / 'part8').mkdir()
        (self.project / 'part8' / 'x.py').write_text('print(1)\n')
        proc = self.run_cli('status', '8')
        self.assertEqual(proc.returncode, 0)
        self.assertIn('candidate-ready', proc.stdout)
        self.assertIn(sha, proc.stdout)

        (self.project / 'part9').mkdir()
        (self.project / 'part9' / 'PROMPT.md').write_text('brief\n')
        proc = self.run_cli('status', '9')
        self.assertEqual(proc.returncode, 0)
        self.assertIn('planned', proc.stdout.splitlines()[0])

        proc = self.run_cli('status', '50')
        self.assertEqual(proc.returncode, 0)
        self.assertIn('not-started', proc.stdout.splitlines()[0])


class LintDoctorTests(CornerTestCase):
    def test_lint_report_and_doc_budgets(self):
        part = self.project / 'part12'
        part.mkdir()
        (part / 'PROMPT.md').write_text('short brief\n')
        (part / 'x.py').write_text("print('x')\n\n# line\n")
        (self.project / 'FILMMAKING.md').write_text('short\n')
        (self.project / 'PLAN_NEXT.md').write_text('short\n')
        (self.project / 'repo_map.py').write_text('import sys\nsys.exit(0)\n')
        proc = self.run_cli('lint', '12')
        self.assertEqual(proc.returncode, 0)
        lines = proc.stdout.strip().splitlines()
        self.assertLessEqual(len(lines), 15)
        self.assertIn('F3 episode-local Python OK: 2', proc.stdout)
        self.assertIn('F4 docs OK', proc.stdout)

        (part / 'big.py').write_text('\n'.join(f'x{i} = {i}' for i in range(1600)) + '\n')
        proc = self.run_cli('lint', '12')
        self.assertEqual(proc.returncode, 0)
        self.assertIn('WARN', proc.stdout)

    def test_doctor_read_only(self):
        proc = self.run_cli('doctor')
        self.assertEqual(proc.returncode, 0)
        lines = proc.stdout.strip().splitlines()
        self.assertLessEqual(len(lines), 15)
        self.assertIn('python', proc.stdout)
        self.assertIn('ffmpeg', proc.stdout)
        self.assertIn('egl', proc.stdout)
        self.assertIn('live guard', proc.stdout)
        self.assertTrue(lines[-1].startswith('RESULT ok cmd=doctor'))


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
        args_file = self.tmp / 'release-args.txt'
        tool = self.tmp / 'fake-release.sh'
        tool.write_text(
            '#!/bin/sh\n'
            f'printf "%s\\n" "$@" > "{args_file}"\n'
            'echo DETACHED\n')
        tool.chmod(0o755)
        self.cfg.write_text(self.cfg.read_text().replace(
            '/workspace/tools/corner/release/corner-release', str(tool)))
        proc = self.run_cli('release', '12', '--sha', 'a' * 64,
                            '--from', 'rebuild', '--until', 'rebuild',
                            '--detach', '--json')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn('DETACHED', proc.stdout)
        captured = args_file.read_text().split()
        for flag in ('--sha', '--from', 'rebuild', '--until', '--detach',
                     '--json'):
            self.assertIn(flag, captured)

        proc = self.run_cli('release', '12', '--status', '--json')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        captured = args_file.read_text().split()
        self.assertIn('--status', captured)
        self.assertIn('--json', captured)


if __name__ == '__main__':
    unittest.main()
