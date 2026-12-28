"""What corner help answers for words, names and headings."""
import shlex
import tempfile
import unittest
from pathlib import Path

from common import CornerTestCase, TOOLS, prior
from cornerctl import catalog
from cornerctl.cli import _extract_globals
from cornerctl.commands import COMMANDS

ROOT = TOOLS.parents[1] / 'corner'
FILES = {
    'corner/DIRECTING.md': '''# Directing

Read this first.

## Props

A tray needs two hands. Glasses slide when it tips.

| Piece | How to use it |
|---|---|
| **Trays** | `serving.tray` keeps its load level |

```sh
# not a heading
corner build N prep
```

## Sound

Doors creak.
''',
    'corner/engine/sound.py': '"""Sounds."""\n',
    'corner/engine/ensemble/__init__.py': '',
    'corner/engine/ensemble/hands.py': '"""Named hand poses."""\nSHAPES = {"flat": 1, "fist": 2}\n\n\n'
    'def touching(side, target):\n    """Aim a fingertip at a point."""\n    return side, target\n\n\n'
    'def _hidden(x):\n    return x\n\n\n'
    'class Grip:\n    """A closed hand."""\n\n    def hold(self, handle):\n        """Close around a handle."""\n        return handle\n\n\n'
    'def long(x):\n    """Many steps."""\n' + ''.join(f'    x += {i}\n' for i in range(60)) + '    return x\n',
    'corner/engine/serving.py': '"""Waiters at work."""\n\n\ndef tray(mesh, load):\n    """Carry a loaded tray level."""\n\n\n'
    'def hold(mesh):\n    """Hold a menu."""\n',
    'archive/corner/part27/props.py': '"""Silver plates and a tray."""\nfrom ensemble import hands\n\n\ndef silver_tray(m):\n    return hands.touching("L", m)\n',
    'archive/corner/part12/props.py': 'def old_tray(m):\n    pass\n',
}


class References(CornerTestCase):
    def test_multiple_designs_and_changed_master(self):
        for n, design in [(26, 'striped'), (28, 'plain')]:
            prior(self.project, n)
            (self.project / f'films/part{n}.md').write_text(f'“No plans today” in {design} shirts\n')
            (self.project.parent / f'archive/corner/part{n}/costumes.py').write_text(r'print("NO PLANS\nTODAY")')
        proc, data = self.run_json('reference', 'find', 'no plans today')
        self.assertIn('Multiple films match', proc.stdout)
        self.assertEqual([row['part'] for row in data['matches']], [28, 26])
        self.assertIn('part26/costumes.py:1', data['matches'][1]['sources'][0])
        (self.project/'films/part26.mp4').write_bytes(b'changed')
        proc = self.run_cli('reference', 'frames', 26, '1')
        self.assertEqual(proc.returncode, 3, proc.stdout)
        self.assertIn('does not match its approval', proc.stdout)
        self.assertEqual(self.run_cli('reference', 'accept', '--style', 26).returncode, 3)

    def test_a_piece_worth_copying_comes_first_with_its_place(self):
        for n, line in [(26, 'Worth copying • wanted poster, flyer (paper.py wanted); shooting range, grass (grounds.py outdoors)'),
                        (27, 'Story • Marv finds a wanted poster of himself at the range')]:
            prior(self.project, n)
            (self.project / f'films/part{n}.md').write_text(f'# Part {n} • The Corner • Test\n{line}\n')
        _, data = self.run_json('reference', 'find', 'wanted', 'poster')
        self.assertEqual([row['part'] for row in data['matches']], [26, 27])
        text = self.run_cli('reference', 'find', 'wanted', 'poster').stdout
        self.assertIn('films/part26.md • wanted poster, flyer • ../archive/corner/part26/paper.py wanted\n', text)
        self.assertNotIn('shooting', text)
        self.assertNotIn('Close matches', text)
        # A plural is the same word.
        text = self.run_cli('reference', 'find', 'flyers').stdout
        self.assertIn('paper.py wanted', text)
        self.assertNotIn('Close matches', text)
        # Another form of the word is offered when no card has the exact one, and says that it's only close.
        text = self.run_cli('reference', 'find', 'shooter').stdout
        self.assertIn('Close matches, no card has exactly those words.', text)
        self.assertIn('grounds.py outdoors', text)
        # Names in the code don't count, and words from two different things don't add up to a match.
        for words in ('outdoors', 'poster grass'):
            self.assertIn('no matching film card', self.run_cli('reference', 'find', words).stdout, words)


class CatalogTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix='corner-test-')
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / 'corner'
        for name, text in FILES.items():
            path = Path(folder.name) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)

    def ask(self, topic):
        return catalog.look_up(self.root, {}, topic)

    def test_words_find_guides_functions_and_earlier_films(self):
        text = '\n'.join(self.ask('carrying trays'))
        self.assertIn('serving.tray(mesh, load) • Carry a loaded tray level.', text)
        self.assertIn('DIRECTING.md "Props" • **Trays** | `serving.tray` keeps its load level', text)
        self.assertIn('../archive/corner/part27/props.py:5 silver_tray', text)
        props = '../archive/corner/part27/props.py'
        self.assertEqual(self.ask('silver plates')[-2:], [f'{props} • Silver plates and a tray.', f'{props}:5 silver_tray'])
        self.assertNotIn('old_tray', text)
        self.assertNotIn('Doors', text)
        self.assertEqual(self.ask('zeppelin'), [])
        self.assertEqual(self.ask('how do I'), [])

    def test_a_name_answers_with_that_thing(self):
        card = self.ask('hands')
        self.assertEqual(card, self.ask('engine/ensemble/hands.py'))
        self.assertEqual(card[:3], ['ensemble.hands is engine/ensemble/hands.py', 'Named hand poses.', 'SHAPES: flat fist'])
        self.assertIn('Grip.hold(handle) • Close around a handle.', card)
        self.assertNotIn('_hidden', '\n'.join(card))
        found = self.ask('hands.touching')
        self.assertEqual(found[0], 'ensemble.hands.touching is engine/ensemble/hands.py:5-7')
        self.assertIn('    return side, target', found)
        self.assertEqual(found[-1], 'Used in ../archive/corner/part27/props.py:6 return hands.touching("L", m)')
        self.assertIn('def _hidden(x):', self.ask('hands._hidden'))
        long = self.ask('hands.long')
        self.assertLess(len(long), 6)
        self.assertIn('corner inspect engine/ensemble/hands.py --symbol long', long[-1])

    def test_a_heading_prints_its_section(self):
        headings = ' '.join(self.ask('directing'))
        self.assertIn('Props', headings)
        self.assertNotIn('Doors creak', headings)
        section = self.ask('props')
        self.assertEqual(section[:2], ['DIRECTING.md "Props"', 'A tray needs two hands. Glasses slide when it tips.'])
        self.assertIn('# not a heading', section)
        self.assertNotIn('Doors creak.', section)
        self.assertEqual(self.ask('Sound')[-1], 'The shared module: corner help engine/sound.py')
        self.assertEqual(self.ask('sound.py')[0], 'sound is engine/sound.py')

    def test_forms_of_a_word_are_one_word(self):
        for group in ('walk walks walking walked walker', 'carry carries carried carrying', 'lens lenses', 'glass glasses',
                      'shoe shoes', 'rotate rotation rotating', 'sit sits sitting', 'face faces facing'):
            self.assertEqual(len({catalog.stem(w) for w in group.split()}), 1, group)
        self.assertEqual(len({catalog.stem(w) for w in 'car card shoe show phone phonon'.split()}), 6)


class LiveCatalogTest(unittest.TestCase):
    def test_holds_are_searchable_worked_examples(self):
        for query, cue in [('phone ear', 'b_phone'), ('two hands pistol', 'g_brace'), ('open a folder', 'g_lift'),
                           ('carry box', 'g_cake'), ('hand over dish', 'f_pull'), ('pocket phone', 'm_phone')]:
            found = catalog.look_up(ROOT, {}, query)
            self.assertTrue(any(cue in line and 'virtual_crew/' in line for line in found[:3]), query)

    def test_staging_page_uses_live_signatures_and_choices(self):
        lines = catalog.look_up(ROOT, {}, 'helpers')
        self.assertLess(len('\n'.join(lines)), 2500)
        for module, names in catalog.HELPERS.items():
            line = next(line for line in lines if line.startswith(module + ' • '))
            for name in names.split():
                self.assertIn(' • ' + name, line)
        self.assertIn('spec(wrist, guide, fwd, palm, shape=', '\n'.join(lines))
        self.assertIn('GRIPS: touch', '\n'.join(lines))

    def test_every_documented_question_has_an_answer(self):
        for command, _ in COMMANDS['help'].EXAMPLES:
            topic = ' '.join(w for w in shlex.split(command)[2:] if not w.startswith('-'))
            if topic and topic not in COMMANDS:
                with self.subTest(topic=topic):
                    self.assertGreater(len(catalog.look_up(ROOT, COMMANDS, topic)), 1)

    def test_a_card_costs_far_less_than_its_file(self):
        cards = files = 0
        for module, path, tree in catalog.modules(ROOT):
            size = len('\n'.join(catalog.card(ROOT, module, path, tree)))
            self.assertLess(size, 8000, module)
            cards, files = cards + size, files + path.stat().st_size
        self.assertLess(cards * 5, files)


class NegativeValueTest(unittest.TestCase):
    def test_a_point_may_start_with_a_minus(self):
        words, *_ = _extract_globals(['direct', '18', 'where', '14', '--at', '-0.5,1,2', '--on', 'M', '--json'])
        self.assertEqual(words, ['direct', '18', 'where', '14', '--at=-0.5,1,2', '--on', 'M'])


if __name__ == '__main__':
    unittest.main()
