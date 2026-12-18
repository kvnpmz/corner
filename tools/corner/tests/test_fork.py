"""corner fork N --from M: wiring and identifiers only, never story or staging."""

import os
import tomllib
import unittest

from common import CornerTestCase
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
test -e part13/frozen && export CORNER_ENGINE="$PWD/part13/frozen/engine"
export PYTHONPATH="$PWD/engine:$PWD/part13:$PWD/part13/runtime"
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
        root = self.project
        episode.write_script(root / 'build_part13.sh', WRAPPER, 0o755)
        episode.write_script(root / 'part13/run', RUN, 0o755)
        episode.write_script(root / 'part13/storage.py', 'ROOT = "part13"\n')
        episode.write_script(root / 'part13/preserve.sh', 'cp -a out/part13 /tmp/keep\n', 0o755)
        episode.write_script(root / 'part13/requirements.txt', 'numpy==2.5.5\n')
        episode.write_script(root / 'part13/runtime/vendored/mod.py', 'X = 1\n')
        episode.write_script(root / 'part13/runtime/vendored/__pycache__/mod.cpython-314.pyc', 'x')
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
        self.assertIn('fork 14 from 13 (dry-run): would copy 7 of 7 wiring items', lines[0])
        self.assertIn('story, board, blocking, cameras and choreography stay in part13', lines[0])
        self.assertIn('NEXT corner fork 14 --from 13', proc.stdout)
        self.assertFalse((self.project / 'part14').exists())
        self.assertFalse((self.project / 'build_part14.sh').exists())

    def test_fork_copies_wiring_and_renumbers(self):
        proc = self.run_cli('fork', '14', '--from', '13')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertLessEqual(len(proc.stdout.strip().splitlines()), 15)
        self.assertIn('copied 7 of 7 wiring items', proc.stdout)
        self.assertIn('NEXT corner verify 14 --dry-run', proc.stdout)
        wrapper = (self.project / 'build_part14.sh').read_text()
        self.assertIn('o=out/part14', wrapper)
        self.assertIn('run(){ sh part14/run "$@"; }', wrapper)
        self.assertIn('Part 14 wrapper', wrapper)
        self.assertNotIn('part13', wrapper)
        self.assertTrue(os.access(self.project / 'build_part14.sh', os.X_OK))
        self.assertTrue(os.access(self.project / 'part14/run', os.X_OK))
        self.assertIn('part14/runtime', (self.project / 'part14/run').read_text())
        self.assertEqual((self.project / 'part14/requirements.txt').read_text(), 'numpy==2.5.5\n')
        self.assertEqual(self.tree('part14/runtime'), ['vendored', 'vendored/mod.py'])
        self.assertIn('edit   build_part14.sh:6 carries Part 13 cast registry IDs', proc.stdout)
        self.assertIn('todo   4 scripts the wiring runs are Part 14 work: cut.py, play.py, '
                      'gates.py, opening.py', proc.stdout)

    def test_never_copies_content(self):
        self.run_cli('fork', '14', '--from', '13')
        copied = set(self.tree('part14'))
        self.assertEqual(copied, {'run', 'storage.py', 'preserve.sh', 'requirements.txt',
                                  'release.toml', 'runtime', 'runtime/vendored',
                                  'runtime/vendored/mod.py'})
        for rel in CONTENT:
            self.assertFalse((self.project / rel.replace('part13', 'part14')).exists(), rel)
        self.assertEqual((self.project / 'part13/release.toml').read_text(), RELEASE)
        self.assertEqual((self.project / 'build_part13.sh').read_text(), WRAPPER)

    def test_release_toml_keeps_wiring_drops_assertions(self):
        proc = self.run_cli('fork', '14', '--from', '13')
        text = (self.project / 'part14/release.toml').read_text()
        data = tomllib.loads(text)
        self.assertNotIn('episode', data)
        self.assertNotIn('notes', data)
        self.assertNotIn('frames', data['verify'])
        self.assertNotIn('engine_check', data['verify'])
        self.assertEqual(data['verify']['checker_shared'], '')
        self.assertEqual(data['verify']['video_check'],
                         ['sh', 'part14/run', '{checker}', 'part14', '--root', '{root}', '--force'])
        reviews = {r['name']: r for r in data['verify']['reviews']}
        self.assertEqual(reviews['gates']['command'], ['sh', 'part14/run', 'part14/gates.py'])
        self.assertEqual(reviews['opening']['command'],
                         ['sh', 'part14/run', 'part14/opening.py', '{master}'])
        self.assertEqual(data['pack']['extra_sources'], ['out/part14/compare.json'])
        self.assertNotIn('iterations', data['pack'])
        self.assertEqual(data['rebuild']['commands'],
                         [['bash', 'build_part14.sh'], ['bash', 'build_part14.sh', 'deep']])
        self.assertNotIn('Some Title', text)
        self.assertNotIn("['takes'] == 25", text)
        self.assertIn('dropped: ', proc.stdout)

    def test_fork_leaves_prior_takes_behind_and_names_inherited_paths(self):
        source = self.project / 'part13/release.toml'
        original = RELEASE.replace('[verify]', '[verify]\nchecker = "out/part13/checker/check.py"')
        original = original.replace('extra_sources = [', 'extra_sources = ["audio/vo/cache/one.wav", '
                                    '"out/part13/old.srt", "audio/ambience.wav", ')
        source.write_text(original)
        runner = self.project / 'part13/run'
        runner.write_text(RUN + 'test -f part13/frozen/manifest.json\npython3 part13/storage.py\n')
        proc, preview = self.run_json('fork', 14, '--from', 13, '--dry-run')
        self.assertEqual(0, proc.returncode, proc.stdout)
        self.assertIn('1 prior voice WAV', proc.stdout)
        self.assertNotIn('part14/storage.py', preview['todo'])
        self.assertNotIn('part14/frozen/manifest.json', preview['todo'])
        self.assertIn('out/part14/old.srt', preview['edit_points'][-1])
        self.assertIn('out/part14/checker/check.py', preview['edit_points'][-1])
        self.assertFalse((self.project / 'part14').exists())
        self.assertEqual(0, self.run_cli('fork', 14, '--from', 13).returncode)
        new = tomllib.loads((self.project / 'part14/release.toml').read_text())
        self.assertEqual(['out/part14/old.srt', 'audio/ambience.wav', 'out/part14/compare.json'],
                         new['pack']['extra_sources'])
        self.assertEqual(original, source.read_text())

    def test_existing_files_are_kept(self):
        episode.write_script(self.project / 'part14/run', 'mine\n', 0o755)
        proc = self.run_cli('fork', '14', '--from', '13')
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual((self.project / 'part14/run').read_text(), 'mine\n')
        self.assertIn('kept   part14/run', proc.stdout)
        self.assertIn('copied 6 of 7', proc.stdout)
        again = self.run_cli('fork', '14', '--from', '13')
        self.assertEqual(again.returncode, 0)
        self.assertIn('copied 0 of 7', again.stdout)

    def test_forked_episode_has_a_verify_plan(self):
        self.run_cli('fork', '14', '--from', '13')
        proc, data = self.run_json('verify', '14', '--dry-run')
        self.assertEqual(proc.returncode, 0, proc.stdout)
        absent = {s['name'] for s in data['plan'] if s['skip'] == 'absent'}
        self.assertIn('test_preflight', absent)

    def test_refuses_story_paths_in_config(self):
        self.cfg.write_text(self.cfg.read_text() + '\n[fork]\nfiles = ["part{n}/storyboard/STORYBOARD.md"]\n')
        proc = self.run_cli('fork', '14', '--from', '13')
        self.assertEqual(proc.returncode, 3)
        self.assertIn('never forked', proc.stdout)
        self.assertFalse((self.project / 'part14').exists())

    def test_usage_and_guards(self):
        same = self.run_cli('fork', '13', '--from', '13')
        self.assertEqual(same.returncode, 2)
        missing = self.run_cli('fork', '15', '--from', '9')
        self.assertEqual(missing.returncode, 4)
        self.assertIn('part9/ not found', missing.stdout)
        episode.write_script(self.project / 'out/part14.mp4', 'master')
        released = self.run_cli('fork', '14', '--from', '13')
        self.assertEqual(released.returncode, 3)
        self.assertIn('part 14 is released', released.stdout)
        no_from = self.run_cli('fork', '14')
        self.assertEqual(no_from.returncode, 2)


if __name__ == '__main__':
    unittest.main()
