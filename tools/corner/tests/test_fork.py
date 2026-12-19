"""corner fork N --from M: wiring and identifiers only, never story or staging."""

import os
import tomllib
import unittest

from common import CornerTestCase, TOOLS
import episode

WRAPPER = '''#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
o=out/part13
run(){ sh part13/run "$@"; }
run -c 'import roster,registry;assert set(registry._registered)==set("YQ")'
case ${1:-candidate} in
candidate) run part13/cut.py; run part13/play.py "$o/candidate.mp4";;
*) echo "Part 13 wrapper: unknown mode";;
esac
'''

RUN = '''#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export PYTHONPATH="$PWD/engine:$PWD/part13"
exec /workspace/venv/bin/python3 -B "$@"
'''

RELEASE = '''[episode]
title = "Some Title"

[verify]
checker_shared = ""
video_check = ["sh", "part13/run", "{checker}", "part13", "--root", "{root}", "--force"]
frames = [12, 240]
engine_check = ["sh", "part13/run", "-c", """
assert True
""", "{master}"]

[[verify.reviews]]
name = "gates"
script = "part13/gates.py"
required = true
command = ["sh", "part13/run", "-c", "import json; assert json.load(open('x'))['takes'] == 25"]

[[verify.reviews]]
name = "opening"
script = "part13/opening.py"
required = true
command = ["sh", "part13/run", "part13/opening.py", "{master}"]

[pack]
extra_sources = ["out/part13/clip-0-180.mp4", "out/part13/compare.json"]
iterations = ["01", "02"]

[rebuild]
commands = [["bash", "build_part13.sh"], ["bash", "build_part13.sh", "deep"]]

[notes]
mood = "late"
'''

CONTENT = {
    'part13/SCRIPT.md': '# Corner\n## An episode\n',
    'part13/storyboard/STORYBOARD.md': 'board\n',
    'part13/blocking.json': '{}\n',
    'part13/cameras.json': '{}\n',
    'part13/choreography.py': 'MOVES = []\n',
    'part13/characters/cast.json': '{}\n',
    'part13/test_preflight.py': "print('PASS preflight')\n",
    'part13/gates.py': "print('gates')\n",
}


class ForkTests(CornerTestCase):
    def setUp(self):
        super().setUp()
        root = self.tmp / 'archive/corner/part13'
        self.original = root
        episode.write_script(root / 'part13/verify-inputs.toml', '')
        (self.project / 'films/part13.mp4').touch()
        episode.write_script(root / 'build_part13.sh', WRAPPER, 0o755)
        episode.write_script(root / 'part13/run', RUN, 0o755)
        episode.write_script(root / 'part13/storage.py', 'ROOT = "part13"\n')
        episode.write_script(root / 'part13/release.toml', RELEASE)
        for rel, text in CONTENT.items():
            episode.write_script(root / rel, text)

    def tree(self, rel):
        base = self.project / rel
        return sorted(p.relative_to(base).as_posix() for p in base.rglob('*')) if base.exists() else []

    def test_dry_run_writes_nothing(self):
        proc = self.run_cli('fork', '14', '--from', '13', '--dry-run')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        lines = proc.stdout.strip().splitlines()
        self.assertLessEqual(len(lines), 15)
        self.assertIn('fork 14 from 13 (dry-run)', lines[0])
        self.assertIn('NEXT corner fork 14 --from 13', proc.stdout)
        self.assertFalse((self.project / 'next').exists())
        self.assertFalse((self.project / 'next/build.sh').exists())

    def test_fork_copies_wiring_and_renumbers(self):
        proc = self.run_cli('fork', '14', '--from', '13')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertLessEqual(len(proc.stdout.strip().splitlines()), 15)
        self.assertIn('NEXT corner verify 14 --dry-run', proc.stdout)
        wrapper = (self.project / 'next/build.sh').read_text()
        self.assertIn('o=next', wrapper)
        self.assertIn('run(){ sh next/run "$@"; }', wrapper)
        self.assertIn('Part 14 wrapper', wrapper)
        self.assertNotIn('part13', wrapper)
        self.assertTrue(os.access(self.project / 'next/build.sh', os.X_OK))
        self.assertTrue(os.access(self.project / 'next/run', os.X_OK))
        self.assertIn('next/build.sh carries Part 13 cast IDs', proc.stdout)
        self.assertIn('Write 4 episode scripts', proc.stdout)
        self.assertEqual('# Part 14', (self.project / 'next/EPISODE.md').read_text().strip())

    def test_new_layout_uses_latest_archive(self):
        self.run_cli('fork', 14)
        src = self.tmp / 'archive/corner/part17'
        (self.project / 'next').rename(src)
        (self.project / 'films/part17.mp4').touch()
        (src / 'storage.py').write_text('TITLE = "Part 17"')
        proc = self.run_cli('fork', 18)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn('Part 18', (self.project / 'next/storage.py').read_text())
        self.assertIn('Part 17', (src / 'storage.py').read_text())
        self.assertEqual(self.run_cli('fork', 19).returncode, 3)

    def test_direct_runner_matches_preview_without_archived_runner(self):
        template = TOOLS / 'templates/direct/run'
        preview, plan = self.run_json('fork', 18, '--from', 13, '--dry-run')
        self.assertEqual(preview.returncode, 0, preview.stdout)
        runner = next(item for item in plan['plan'] if item['dst'] == 'next/run')
        self.assertEqual(runner['src'], str(template))
        self.assertIn('copy  next/run from templates/direct/run', plan['summary'])
        self.assertFalse((self.project / 'next').exists())
        (self.original / 'part13/run').unlink()
        proc, result = self.run_json('fork', 18, '--from', 13)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual(result['plan'], plan['plan'])
        installed = self.project / 'next/run'
        self.assertEqual(installed.read_bytes(), template.read_bytes())
        self.assertTrue(os.access(installed, os.X_OK))

    def test_missing_wiring_writes_nothing(self):
        (self.original / 'part13/run').unlink()
        self.assertEqual(self.run_cli('fork', 14).returncode, 4)
        self.assertFalse((self.project / 'next').exists())

    def test_never_copies_content(self):
        self.run_cli('fork', '14', '--from', '13')
        copied = set(self.tree('next'))
        self.assertEqual(copied, {'run', 'storage.py', 'release.toml', 'verify-inputs.toml', 'build.sh', 'EPISODE.md'})
        for rel in CONTENT:
            self.assertFalse((self.project / rel.replace('part13', 'next')).exists(), rel)
        self.assertEqual((self.original / 'part13/release.toml').read_text(), RELEASE)
        self.assertEqual((self.original / 'build_part13.sh').read_text(), WRAPPER)

    def test_release_toml_keeps_wiring_drops_assertions(self):
        proc = self.run_cli('fork', '14', '--from', '13')
        text = (self.project / 'next/release.toml').read_text()
        data = tomllib.loads(text)
        self.assertNotIn('episode', data)
        self.assertNotIn('notes', data)
        self.assertNotIn('frames', data['verify'])
        self.assertNotIn('engine_check', data['verify'])
        self.assertEqual(data['verify']['checker_shared'], '')
        self.assertEqual(data['verify']['video_check'],
                         ['sh', 'next/run', '{checker}', 'next', '--root', '{root}', '--force'])
        reviews = {r['name']: r for r in data['verify']['reviews']}
        self.assertEqual(reviews['gates']['command'], ['sh', 'next/run', 'next/gates.py'])
        self.assertEqual(reviews['opening']['command'],
                         ['sh', 'next/run', 'next/opening.py', '{master}'])
        self.assertNotIn('pack', data)
        self.assertNotIn('rebuild', data)
        self.assertNotIn('Some Title', text)
        self.assertNotIn("['takes'] == 25", text)

    def test_existing_files_are_kept(self):
        episode.write_script(self.project / 'next/run', 'mine\n', 0o755)
        proc = self.run_cli('fork', '14', '--from', '13')
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual((self.project / 'next/run').read_text(), 'mine\n')
        self.assertIn('kept  next/run', proc.stdout)
        self.assertIn('copy  next/build.sh', proc.stdout)
        again = self.run_cli('fork', '14', '--from', '13')
        self.assertEqual(again.returncode, 0)
        self.assertNotIn('copy  next/', again.stdout)

    def test_forked_episode_has_a_verify_plan(self):
        self.run_cli('fork', '14', '--from', '13')
        proc, data = self.run_json('verify', '14', '--dry-run')
        self.assertEqual(proc.returncode, 0, proc.stdout)
        absent = {s['name'] for s in data['plan'] if s['skip'] == 'absent'}
        self.assertIn('test_preflight', absent)

    def test_refuses_story_paths_in_config(self):
        self.cfg.write_text(self.cfg.read_text() + '\n[fork]\nfiles = ["next/storyboard/STORYBOARD.md"]\n')
        proc = self.run_cli('fork', '14', '--from', '13')
        self.assertEqual(proc.returncode, 3)
        self.assertIn('never forked', proc.stdout)
        self.assertFalse((self.project / 'next').exists())

    def test_usage_and_guards(self):
        same = self.run_cli('fork', '13', '--from', '13')
        self.assertEqual(same.returncode, 2)
        missing = self.run_cli('fork', '15', '--from', '9')
        self.assertEqual(missing.returncode, 4)
        self.assertIn('Part 9 not found', missing.stdout)
        episode.write_script(self.project / 'films/part14.mp4', 'master')
        released = self.run_cli('fork', '14', '--from', '13')
        self.assertEqual(released.returncode, 3)
        self.assertIn('part 14 is released', released.stdout)
        no_from = self.run_cli('fork', '14')
        self.assertEqual(no_from.returncode, 2)


if __name__ == '__main__':
    unittest.main()
