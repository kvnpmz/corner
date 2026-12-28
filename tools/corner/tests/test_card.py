"""Drafts and released cards share one reader. The filmmaker writes facts, Corner writes measurements."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from common import TOOLS  # noqa: F401
from cornerctl import card, contracts, worth
from cornerctl.errors import RefusedError

DRAFT = """# Part 26 • The Corner • Late Bus

Story • Two men, one bus stop: neither will sit first.
Cast • Marv (M), Gus (G)
Wardrobe • Tux • plum check
Ending • The bus passes them
Worth copying • bus stop, shelter (staging.py shelter); sideways look, side-eye (cues.json glance)
"""
OWN = dict(zip(card.GENERATED, ('films/part26.mp4', 'a'*64, 'b'*40, '../archive/corner/part26/SCRIPT.md',
                                '1530 at 30 fps', '0:51.000'), strict=True))


class CardTests(unittest.TestCase):
    def wrong(self, text):
        return card.read(text, 26)[2]

    def test_a_finished_draft_has_nothing_wrong(self):
        title, facts, wrong = card.read(DRAFT, 26)
        self.assertEqual(('Late Bus', []), (title, wrong))
        self.assertEqual(['Story', 'Cast', 'Wardrobe', 'Ending', 'Worth copying'], list(facts))
        self.assertEqual('Tux • plum check', facts['Wardrobe'])

    def test_continuity_is_welcome_but_never_required(self):
        self.assertEqual([], self.wrong(DRAFT))
        self.assertEqual([], self.wrong(DRAFT + 'Continuity • Standalone\n'))

    def test_a_new_production_starts_unfinished(self):
        for title in (None, 'Late Bus'):
            wrong = self.wrong(card.starter(26, title))
            self.assertEqual(title is None, 'the title is missing' in wrong)
            self.assertEqual(5, sum(s.endswith('is unfinished') for s in wrong))

    def test_every_mistake_is_named(self):
        cases = {
            'the first line must be': DRAFT.replace('Part 26', 'Part 25'),
            'the title is missing': DRAFT.replace(' • Late Bus', ''),
            'nothing says Cast': DRAFT.replace('Cast', 'Actors'),
            'Cast appears twice': DRAFT + 'cast • Marv\n',
            'Ending is unfinished': DRAFT.replace('The bus passes them', '{{ending}}'),
            'line 8 is not "Label • fact"': DRAFT + 'He laughs\n',
            'keep the 8 that matter': DRAFT + ''.join(f'Fact {i} • x\n' for i in range(4)),
        }
        for says, text in cases.items():
            with self.subTest(says):
                self.assertIn(says, '. '.join(self.wrong(text)))
                with self.assertRaisesRegex(RefusedError, 'is not finished'):
                    card.final(text, 26, OWN)
        self.assertEqual(['the first line must be "# Part 26 • The Corner • title"',
                          'nothing says Story, Cast, Wardrobe, Ending, Worth copying'], self.wrong(''))

    def test_finishing_twice_changes_nothing_and_corrects_copied_facts(self):
        text = card.final(DRAFT + 'Frames • 12\n', 26, OWN)
        self.assertEqual(text, card.final(text, 26, OWN))
        lines = text.splitlines()
        self.assertEqual('# Part 26 • The Corner • Late Bus', lines[0])
        self.assertEqual([f'{k} • {v}' for k, v in OWN.items()], lines[1:7])
        self.assertLessEqual(len(card.final(DRAFT + ''.join(f'Fact {i} • x\n' for i in range(3)), 26, OWN)
                             .splitlines()), card.LIMIT)


class WorthCopyingTests(unittest.TestCase):
    """The line has to name things in words people search for, and point at something the film really has."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix='corner-test-')
        self.addCleanup(folder.cleanup)
        self.archive = Path(folder.name)/'archive'
        self.slot = Path(folder.name)/'episodes/part26'
        for name in ('characters',):
            (self.slot/name).mkdir(parents=True)
        body = ''.join(f'    m.box([{i}, 0, 0], [1, 1, 1], "6d4630")\n' for i in range(12))
        (self.slot/'staging.py').write_text(f'LAMPS = [1, 2]\n\n\ndef shelter(m):\n{body}\n\ndef draw(f):\n{body}')
        (self.slot/'mix.py').write_text('def design(s):\n    def chime(t):\n        return t\n')
        (self.slot/'dusk.glsl').write_text('vec3 evening(vec3 c) { return c; }\n')
        (self.slot/'cues.json').write_text('{"cameras": {"bench": []}, "shots": [{"id": "wait"}], "actions": [["glance", "G", "look", 4]]}')
        (self.slot/'play.py').write_bytes(contracts.install('play.py', 26))
        self.layout = SimpleNamespace(card=self.slot/'EPISODE.md', next=self.slot, archive=self.archive)

    def problems(self, line):
        self.layout.card.write_text(DRAFT[:DRAFT.index('Worth copying')] + f'Worth copying • {line}\n')
        return card.problems(self.layout, 26)

    def test_a_clear_line_that_points_at_real_things_is_finished(self):
        for line in ('bus stop, shelter (staging.py shelter); sideways look, side-eye (cues.json glance)',
                     'street lamps, lanterns (staging.py LAMPS); door chime, bell (mix.py chime); dusk, evening light (dusk.glsl evening)',
                     'wide view, long shot (cues.json bench); waiting, killing time ( cues.json  wait )'):
            self.assertEqual([], self.problems(line), line)

    def test_a_vague_line_is_refused_and_shown_how(self):
        good = 'bus stop, shelter (staging.py shelter)'
        for says, line in {
            'has 1, list 2 to 5 things': good,
            'has 6, list 2 to 5 things': '; '.join([good]*6),
            'needs a place in brackets after "nice lighting"': f'{good}; nice lighting',
            'needs a second word for "bus stop, a bus stop"': f'{good}; bus stop, a bus stop (staging.py shelter)',
            'needs a second word for "bus stop"': f'{good}; bus stop (staging.py shelter)',
            'and staging.py has nothing by that name': f'{good}; bench, seat (staging.py bench)',
            'points at town.py, which is not one of the files this film wrote': f'{good}; town, street (town.py street)',
            'points at play.py, which is not one of the files this film wrote': f'{good}; player, wiring (play.py pose)',
            'points at ../part25/room.py, which cannot be read': f'{good}; bedroom, bed (../part25/room.py bedroom)',
        }.items():
            with self.subTest(says):
                wrong = self.problems(line)
                self.assertIn(says, '. '.join(wrong))
                self.assertIn(f'Write it like this: {worth.EXAMPLE}', wrong[-1])
        self.assertEqual([], worth.unclear(worth.EXAMPLE))

    def test_an_unfinished_line_offers_the_new_pieces_of_this_film(self):
        self.assertEqual(['Worth copying is unfinished', f'Write it like this: {worth.EXAMPLE}. '
                          'The biggest new pieces here are staging.py shelter'], self.problems('TODO'))
        # Once an earlier film has the same shelter it's no longer new.
        old = self.archive/'part25'
        old.mkdir(parents=True)
        (old/'staging.py').write_text((self.slot/'staging.py').read_text())
        self.assertEqual([], worth.biggest(self.slot, 26, self.archive))
        # Code that doesn't parse is somebody else's finding. The card still says what it can.
        (self.slot/'staging.py').write_text('def shelter(:\n')
        self.assertEqual(['Worth copying is unfinished', f'Write it like this: {worth.EXAMPLE}'], self.problems('TODO'))
        self.assertIn('staging.py, which cannot be read', '. '.join(self.problems(
            'bus stop, shelter (staging.py shelter); sideways look, side-eye (cues.json glance)')))


if __name__ == '__main__':
    unittest.main()
