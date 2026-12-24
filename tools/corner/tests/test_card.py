"""Drafts and released cards share one reader. The filmmaker writes facts, Corner writes measurements."""
import unittest

from common import TOOLS  # noqa: F401
from cornerctl import card
from cornerctl.errors import RefusedError

DRAFT = """# Part 26 • The Corner • Late Bus

Story • Two men, one bus stop: neither will sit first.
Cast • Marv (M), Gus (G)
Wardrobe • Tux • plum check
Ending • The bus passes them
"""
OWN = dict(zip(card.GENERATED, ('films/part26.mp4', 'a'*64, 'b'*40, '../archive/corner/part26/SCRIPT.md',
                                '1530 at 30 fps', '0:51.000'), strict=True))


class CardTests(unittest.TestCase):
    def wrong(self, text):
        return card.read(text, 26)[2]

    def test_a_finished_draft_has_nothing_wrong(self):
        title, facts, wrong = card.read(DRAFT, 26)
        self.assertEqual(('Late Bus', []), (title, wrong))
        self.assertEqual(['Story', 'Cast', 'Wardrobe', 'Ending'], list(facts))
        self.assertEqual('Tux • plum check', facts['Wardrobe'])

    def test_continuity_is_welcome_but_never_required(self):
        self.assertEqual([], self.wrong(DRAFT))
        self.assertEqual([], self.wrong(DRAFT + 'Continuity • Standalone\n'))

    def test_a_new_production_starts_unfinished(self):
        for title in (None, 'Late Bus'):
            wrong = self.wrong(card.starter(26, title))
            self.assertEqual(title is None, 'the title is missing' in wrong)
            self.assertEqual(4, sum(s.endswith('is unfinished') for s in wrong))

    def test_every_mistake_is_named(self):
        cases = {
            'the first line must be': DRAFT.replace('Part 26', 'Part 25'),
            'the title is missing': DRAFT.replace(' • Late Bus', ''),
            'nothing says Cast': DRAFT.replace('Cast', 'Actors'),
            'Cast appears twice': DRAFT + 'cast • Marv\n',
            'Ending is unfinished': DRAFT.replace('The bus passes them', '{{ending}}'),
            'line 7 is not "Label • fact"': DRAFT + 'He laughs\n',
            'keep the 8 that matter': DRAFT + ''.join(f'Fact {i} • x\n' for i in range(5)),
        }
        for says, text in cases.items():
            with self.subTest(says):
                self.assertIn(says, '. '.join(self.wrong(text)))
                with self.assertRaisesRegex(RefusedError, 'is not finished'):
                    card.final(text, 26, OWN)
        self.assertEqual(['the first line must be "# Part 26 • The Corner • title"',
                          'nothing says Story, Cast, Wardrobe, Ending'], self.wrong(''))

    def test_finishing_twice_changes_nothing_and_corrects_copied_facts(self):
        text = card.final(DRAFT + 'Frames • 12\n', 26, OWN)
        self.assertEqual(text, card.final(text, 26, OWN))
        lines = text.splitlines()
        self.assertEqual('# Part 26 • The Corner • Late Bus', lines[0])
        self.assertEqual([f'{k} • {v}' for k, v in OWN.items()], lines[1:7])
        self.assertLessEqual(len(card.final(DRAFT + ''.join(f'Fact {i} • x\n' for i in range(4)), 26, OWN)
                             .splitlines()), card.LIMIT)


if __name__ == '__main__':
    unittest.main()
