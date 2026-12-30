"""repo_map.py lists the shared code, or one film's too on request, inside the budget, names the links an
import search misses, and writes the same bytes for the same tree."""

import importlib.util
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from common import TOOLS, VENV_PY, stamped

SCRIPT = TOOLS.parents[1] / 'corner' / 'repo_map.py'

ENGINE = {
    'rig.py': 'import sys\nsys.path.insert(0, "kit")\nimport glb\n\n\ndef rot(a):\n    return a\n',
    'paint.py': ('from rig import *\nfrom pathlib import Path\n\n\ndef control_texture():\n'
                 '    from runpy import run_path\n'
                 '    control = run_path(str(Path(__file__).resolve().parent / "control" / "paint.py"))\n'
                 '    return control["eyes"]("M")\n'),
    'control/paint.py': 'from rig import *\n\n\ndef eyes(k):\n    return k\n',
    'wardrobe.py': 'def hand():\n    return 1\n',
    'snapshot.py': 'from wardrobe import *\n\n\ndef export():\n    return hand()\n',
    'ensemble/__init__.py': ('from importlib import import_module\n\n\ndef register(k):\n'
                             '    return import_module(f"ensemble.{k}")\n'),
    'screening.py': ('import craft\n\n\ndef review(play):\n    if hasattr(craft, "check_eyes"):\n'
                     '        craft.check_eyes()\n'
                     '    return getattr(craft, "SIGHTS", ()), getattr(play, "scope", None)\n'),
    'directed.py': ('def dependencies():\n    import blocking\n    import readings\n'
                    '    for module in (blocking, readings):\n        if hasattr(module, "inputs"):\n'
                    '            module.inputs()\n'),
    'soundstage.py': 'def render(mix):\n    return getattr(mix, "GAIN", 0.0)\n',
}


def load(path):
    spec = importlib.util.spec_from_file_location('repo_map_under_test', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def prose(text):
    """The footer comments as one line of words, so assertions ignore wrapping."""
    foot = text.split('\n\n')[-1]
    return ' '.join(re.sub(r'^#( -)? *', '', line) for line in foot.splitlines())


class RepoMapTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='repo-map-test-'))
        self.root = self.tree(self.tmp)
        self.map = load(self.root / 'repo_map.py')

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def tree(self, base, order=sorted):
        root = base / 'corner'
        tools = base / 'tools/corner'
        shutil.copytree(TOOLS / 'templates', tools / 'templates')
        (tools / 'cornerctl').mkdir(parents=True)
        shutil.copy(TOOLS / 'cornerctl/contracts.py', tools / 'cornerctl/contracts.py')
        root.mkdir()
        shutil.copy(SCRIPT, root / 'repo_map.py')
        for name in order(ENGINE):
            self.write(root / 'engine' / name, ENGINE[name])
        self.write(root / 'kit/glb.py', 'def read(path):\n    return path\n')
        self.write(root / 'kit/old.py', 'def unused():\n    pass\n')
        for n in order([7, 8]):
            stamped(root, n)
        part = root / 'episodes/part8'
        self.write(part / 'staging.py', 'def stage(width, samples):\n    return width\n\n\ndef draw(f):\n    return f\n')
        self.write(part / 'proof.py', 'def sheet():\n    return 1\n')
        self.write(part / 'work/snap.py', 'def snapshot():\n    pass\n')
        self.write(part / 'checks/probe.py', 'def probe():\n    pass\n')
        self.write(root / 'episodes/part7/staging.py', 'def older():\n    pass\n')
        self.write(root / 'episodes/part9/PROMPT.md', 'planned\n')
        return root

    @staticmethod
    def write(path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def run_map(self, *args, root=None):
        return subprocess.run([VENV_PY, '-B', 'repo_map.py', *args], cwd=root or self.root,
                              capture_output=True, text=True, timeout=60)

    def test_the_shared_map_names_no_film_and_no_line(self):
        text, tokens, slot = self.map.build(self.root)
        self.assertIsNone(slot)
        body = text.split('\n\n')[1].splitlines()
        self.assertIn('engine/rig.py: rot(a)', body)
        self.assertIn('kit/glb.py: read(path)', body)
        self.assertNotIn('episodes/', text)
        self.assertNotRegex(text, r'\.py:\d')
        self.assertIn('For one film too: python3 -B repo_map.py N.', ' '.join(text.splitlines()))
        self.assertLessEqual(tokens, self.map.BUDGET)

    def test_a_films_map_adds_its_own_files_with_line_numbers(self):
        text, tokens, slot = self.map.build(self.root, 8)
        body = text.split('\n\n')[1].splitlines()
        heads = [line.split(':')[0] for line in body if not line.startswith(' ')]
        self.assertEqual(slot, 'episodes/part8/')
        self.assertIn('episodes/part8/', ' '.join(text.splitlines()[2:4]))
        self.assertIn('engine/rig.py: 6 rot(a)', body)
        self.assertIn('episodes/part8/staging.py: 1 stage(width, samples); 5 draw(f)', body)
        self.assertIn('episodes/part8/proof.py', heads)
        self.assertIn('kit/glb.py', heads)
        for left in ('episodes/part8/play.py', 'episodes/part8/storage.py', 'episodes/part8/work/snap.py',
                     'episodes/part8/checks/probe.py', 'episodes/part7/staging.py', 'kit/old.py'):
            self.assertNotIn(left, heads)
        words = prose(text)
        copies = re.search(r'Not listed, unchanged from \.\./tools/corner/templates/directed-v1/: (.+?\.py)\. ', words)
        self.assertTrue(copies, words)
        self.assertIn('play.py', copies[1])
        self.assertIn('storage.py', copies[1])
        self.assertNotIn('proof.py', copies[1])
        self.assertIn('Also forked, not listed: episodes/part7/.', words)
        self.assertIn('Other Python: kit/.', words)
        self.assertNotIn(str(self.tmp), text)
        self.assertLessEqual(tokens, self.map.BUDGET)

    def test_footer_names_links_an_import_search_misses(self):
        shared = prose(self.map.build(self.root)[0])
        self.assertIn('engine/paint.py control_texture runs engine/control/paint.py by path.', shared)
        self.assertIn('engine/rig.py puts kit on sys.path for import glb.', shared)
        words = prose(self.map.build(self.root, 8)[0])
        for sentence in (
                'engine/paint.py:7 control_texture runs engine/control/paint.py by path.',
                'Star imports: from rig into engine/control/paint.py and engine/paint.py;'
                ' from wardrobe into engine/snapshot.py.',
                "engine/ensemble/__init__.py:5 register imports from a string: import_module(f'ensemble.{k}').",
                'engine/rig.py:2 puts kit on sys.path for import glb.',
                "Engine imports of blocking, craft and readings load the episode's files.",
                'The fork\'s play.py passes any other name to staging (module __getattr__).',
                'corner inspect FILE.py --callers NAME.'):
            self.assertIn(sentence, words)
        hooks = re.search(r'Optional episode hooks, read with getattr or hasattr: ([^.]+)\.', words)
        self.assertTrue(hooks, words)
        pairs = set()
        for group in hooks[1].split('; '):
            module, *names = group.split()
            self.assertEqual(names, sorted(names))
            pairs |= {(module, name) for name in names}
        self.assertLessEqual({('blocking', 'inputs'), ('readings', 'inputs'), ('mix', 'GAIN'), ('play', 'scope'),
                              ('craft', 'SIGHTS'), ('craft', 'check_eyes'), ('craft', 'CAST'),
                              ('staging', 'pose')}, pairs)

    def test_same_tree_same_bytes_and_check(self):
        first = self.run_map()
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertIn('wrote REPO_MAP.txt: ', first.stdout)
        data = (self.root / 'REPO_MAP.txt').read_bytes()
        again = self.run_map()
        self.assertIn('unchanged REPO_MAP.txt', again.stdout)
        self.assertEqual(self.run_map('--check').returncode, 0)
        other = self.tree(self.tmp / 'other', order=lambda items: sorted(items, reverse=True))
        self.assertEqual(self.run_map(root=other).returncode, 0)
        self.assertEqual((other / 'REPO_MAP.txt').read_bytes(), data)
        self.write(self.root / 'episodes/part8/staging.py', 'def stage(width, samples):\n    return width\n')
        shutil.rmtree(self.root / 'episodes/part7')
        self.write(self.root / 'engine/soundstage.py', '\n\n' + ENGINE['soundstage.py'].replace('0.0', '1.0'))
        self.assertEqual(self.run_map('--check').returncode, 0)
        self.write(self.root / 'engine/soundstage.py', ENGINE['soundstage.py'].replace('render', 'mixdown'))
        stale = self.run_map('--check')
        self.assertEqual(stale.returncode, 1)
        self.assertIn('REPO_MAP.txt is out of date; run: python3 -B repo_map.py', stale.stderr)
        self.assertEqual(self.run_map().returncode, 0)
        self.assertEqual(self.run_map('--check').returncode, 0)
        self.assertEqual(sorted(p.name for p in self.root.glob('.REPO_MAP*')), [])

    def test_selected_map_never_walks_sibling_slots(self):
        from unittest.mock import patch
        walk = os.walk

        def guarded_walk(*args, **kwargs):
            for entry in walk(*args, **kwargs):
                top = Path(entry[0])
                self.assertFalse(top.is_relative_to(self.root/'episodes/part8'))
                self.assertFalse(top.is_relative_to(self.root/'episodes/part9'))
                yield entry

        with patch.object(os, 'walk', guarded_walk):
            text, _, _ = self.map.build(self.root, 7)
        self.assertIn('episodes/part7/staging.py', text)
        self.assertIn('Also forked, not listed: episodes/part8/.', prose(text))

    def test_concurrent_selected_maps_leave_default_alone(self):
        from concurrent.futures import ThreadPoolExecutor
        self.assertEqual(self.run_map().returncode, 0)
        path = self.root / 'REPO_MAP.txt'
        before = path.read_bytes()
        with ThreadPoolExecutor(3) as pool:
            old, new, check = pool.map(self.run_map, ['7', '8', '--check'])
        for result in (old, new, check):
            self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('episodes/part7/staging.py: 1 older', old.stdout)
        self.assertNotIn('part8/staging', old.stdout)
        self.assertIn('part8/staging', new.stdout)
        self.assertNotIn('part7/staging', new.stdout)
        self.assertIn('Optional episode hooks', prose(old.stdout))
        self.assertNotEqual(self.run_map('9').returncode, 0)
        self.assertEqual(path.read_bytes(), before)

    def test_starting_and_releasing_films_never_changes_the_shared_map(self):
        before = self.map.build(self.root)[0]
        shutil.rmtree(self.root / 'episodes')
        self.assertEqual(self.map.build(self.root)[0], before)
        self.assertIn('Optional episode hooks', prose(before))
        self.assertIn('Other Python: kit/.', prose(before))
        (self.root / 'kit/old.py').unlink()
        self.assertNotIn('Other Python', self.map.build(self.root)[0])

    def test_budget_drops_the_episode_entries_before_the_engine_names(self):
        self.write(self.root / 'episodes/part8/proof.py',
                   ''.join(f'def shot{i}(take, frame):\n    return take\n\n\n' for i in range(40)))
        info = self.map.scan(self.root, 8)
        sizes = {level: self.map.estimate_tokens(self.map.render(info, level)) for level in self.map.LEVELS}
        self.assertLess(sizes['names'], sizes['params'])
        self.assertLess(sizes['episode files'], sizes['names'])
        self.map.BUDGET = sizes['names'] - 1
        text = self.map.build(self.root, 8)[0]
        self.assertIn('Only file names are listed for episodes/part8/', text)
        self.assertIn('engine/rig.py: 6 rot', text)
        self.assertIn('\nepisodes/part8/staging.py\n', text)
        self.map.BUDGET = sizes['episode files'] - 1
        text = self.map.build(self.root, 8)[0]
        self.assertIn('Only filenames fit the budget', text)
        self.assertIn('\nengine/rig.py\n', text)

    @unittest.skipUnless(os.geteuid() == 0, 'ownership needs root')
    def test_rewrite_keeps_owner_and_mode(self):
        path = self.root / 'REPO_MAP.txt'
        path.write_text('old\n')
        os.chown(path, 1234, 1234)
        path.chmod(0o640)
        self.assertEqual(self.run_map().returncode, 0)
        info = path.stat()
        self.assertEqual((info.st_uid, info.st_gid, info.st_mode & 0o777), (1234, 1234, 0o640))
        path.unlink()
        os.chown(self.root, 4321, 4321)
        self.assertEqual(self.run_map().returncode, 0)
        info = path.stat()
        self.assertEqual((info.st_uid, info.st_gid, info.st_mode & 0o777), (4321, 4321, 0o644))

    def test_project_map_keeps_function_names_and_known_links(self):
        live = load(SCRIPT)
        text, tokens, _ = live.build(SCRIPT.parent)
        self.assertLessEqual(tokens, live.BUDGET)
        self.assertNotIn('Only filenames fit the budget', text)
        words = prose(text)
        self.assertIn('control_texture runs engine/control/paint.py by path.', words)
        self.assertIn('from wardrobe into engine/snapshot.py', words)
        self.assertIn('Optional episode hooks', words)


if __name__ == '__main__':
    unittest.main()
