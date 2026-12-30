"""A film that draws its own stage is asked why, and nothing waits for the answer."""
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from common import TOOLS  # noqa: F401
from cornerctl import ownstage
from cornerctl.commands import direct

OWN = 'import look\n\n\ndef stage(width, samples):\n    return look.Look(width, samples=samples)\n'
READY = 'from ensemble import studio\n\nstage, prepare, draw = studio.scene(print)\n'


class OwnStage(unittest.TestCase):
    def setUp(self):
        held = tempfile.TemporaryDirectory()
        self.addCleanup(held.cleanup)
        self.film = Path(held.name)

    def asked(self, text):
        (self.film/'staging.py').write_text(text)
        return ownstage.question(self.film, 60)

    def test_only_a_stage_of_its_own_raises_the_question(self):
        self.assertIn('corner help "Drawing the scene"', ' '.join(self.asked(OWN)))
        self.assertEqual(self.asked(READY), [])
        self.assertEqual(self.asked(READY.replace('import studio', 'import studio as kit').replace('studio.scene', 'kit.scene')), [])
        (self.film/'world.py').write_text(READY)
        self.assertEqual(self.asked('from world import stage, prepare, draw\n'), [])

    def test_a_few_words_settle_it(self):
        for answer in ('""', '"yes"', 'None', '["the", "window", "moves"]'):
            self.assertTrue(self.asked(f'{OWN}\nOWN_STAGE = {answer}\n'), answer)
        self.assertEqual(self.asked(f'{OWN}\nOWN_STAGE = "the side window stands halfway down"\n'), [])

    def test_a_file_that_cannot_be_read_asks_nothing(self):
        self.assertEqual(self.asked('def stage(:\n'), [])

    def test_a_rehearsal_shows_the_question_and_still_succeeds(self):
        (self.film/'staging.py').write_text(OWN)
        sheet = dict(sheet=str(self.film/'sheet.png'), size=[540, 960], known=False, frames=[3], shots=['wide'], current=True)
        layout = SimpleNamespace(root=self.film, next=self.film)
        with patch.object(direct, 'beside', return_value=sheet), patch.object(direct, 'insist_unapproved'):
            shown = direct._stills(None, layout, Namespace(episode=60, dry_run=False), ['3'])
            self.assertEqual((shown.code, shown.summary[-2:]), (0, list(ownstage.QUESTION)))
            (self.film/'staging.py').write_text(READY)
            self.assertNotIn(ownstage.QUESTION[0], direct._stills(None, layout, Namespace(episode=60, dry_run=False), ['3']).summary)


if __name__ == '__main__':
    unittest.main()
