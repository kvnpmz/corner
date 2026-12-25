"""History keeps a film's record. Scratch waits in discard/, and nothing in production may lean on it."""
import json
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest

from common import TOOLS, stamped  # noqa: F401
from cornerctl import contracts, durable, fitness, inputs
from cornerctl.config import Layout
from cornerctl.errors import RefusedError


class DiscardTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()/'corner'
        contracts.select(self.root, 26)
        self.addCleanup(contracts.select, self.root, None)
        self.base = stamped(self.root, 26)
        self.layout = Layout(self.root)

    def fill(self, *names, inputs=()):
        for name in names:
            (self.base/name).parent.mkdir(parents=True, exist_ok=True)
            (self.base/name).write_text(name)
        used = {f'episodes/part26/{name}': '' for name in inputs}
        (self.base/'direction.json').write_text(json.dumps(dict(inputs=used)))

    def places(self, master=''):
        return {name: place for _, name, place in durable.sort_out(self.layout, master)}

    def test_an_input_is_archived_wherever_it_lies(self):
        self.fill('work/kept.wav', 'work/trial.wav', 'checks/poses/a.glb', 'checks/poses/validation.json',
                  'checks/direction-inputs/ab', 'versions/cut.mp4', 'play/__pycache__/a.pyc', 'mix.py',
                  inputs=['work/kept.wav'])
        places = self.places(contracts.sha(b'versions/cut.mp4'))
        self.assertEqual({name for name, place in places.items() if place == 'discarded'},
                         {'work/trial.wav', 'checks/poses/a.glb', 'versions/cut.mp4', 'play/__pycache__/a.pyc'})
        self.assertEqual(places['work/kept.wav'], 'archive')
        self.assertEqual(places['checks/direction-inputs/ab'], 'input-store')
        self.assertEqual(self.places('0'*64)['versions/cut.mp4'], 'archive')

    def test_the_records_of_a_release_are_not_sorted(self):
        self.fill('candidate.mp4', 'checks/delivery.json', 'checks/cli/job.json', 'checks/release/logs/a.log',
                  'checks/release/state.json', 'checks/release/approval.json')
        self.assertEqual({name for name in self.places() if name.startswith(('checks', 'cand'))},
                         {'checks/release/approval.json'})

    def test_both_folders_have_to_be_real_and_on_one_disk(self):
        self.assertIsNone(durable.homes(self.layout))
        for name in ('archive', 'discard'):
            place = self.root.parent/name
            place.symlink_to(self.root)
            self.assertIn(f'{name}/corner has to be a plain folder', durable.homes(self.layout))
            place.unlink()
            place.mkdir()
        self.assertIsNone(durable.homes(self.layout))
        disk = Path('/dev/shm')
        if disk.is_dir() and os.stat(disk).st_dev != os.stat(self.root).st_dev:
            with tempfile.TemporaryDirectory(dir=disk) as other:
                self.layout.discard = Path(other).resolve()/'corner'
                self.assertIn('on the same disk', durable.homes(self.layout))

    def test_production_never_takes_code_from_there(self):
        for name in ('archive', 'discard'):
            path = self.root.parent/name/'corner/part25/play.py'
            path.parent.mkdir(parents=True)
            path.touch()
            with self.assertRaisesRegex(RefusedError, 'archived module play'):
                inputs.check_imports(self.root, self.base, dict(play=SimpleNamespace(__file__=str(path))))
        (self.base/'props.py').write_text('from discard.corner import lamp\n')
        self.assertIn(('F1', 'failure', 'props.py imports discard.corner'),
                      fitness.static(self.root, 26)[0])

    def test_saved_sources_of_an_early_cut_are_not_the_films_own(self):
        before = fitness.static(self.root, 26)[1]['authored']
        for folder in ('night', 'night-previous-2'):
            saved = self.base/f'work/early/{folder}/inputs/episodes/part26/staging.py'
            saved.parent.mkdir(parents=True)
            saved.write_text('def draw():\n    pass\n')
        self.assertEqual(fitness.static(self.root, 26)[1]['authored'], before)


if __name__ == '__main__':
    unittest.main()
