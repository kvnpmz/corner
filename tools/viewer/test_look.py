"""The look at a finished movie, with stand-ins for both viewers. Nothing here reaches a real service."""
import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from PIL import Image

import look

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PLAN = r'''#!/usr/bin/env python3
"""Stands in for a viewer. plan.json beside it says what it answers, and calls.jsonl what it was given."""
import base64, json, os, sys, time
from pathlib import Path
home, name, argv = Path(__file__).resolve().parent, Path(__file__).name, sys.argv[1:]
plan = json.loads((home / 'plan.json').read_text()).get(name, {})
sent = sys.stdin.read()
if name == 'claude':
    text, *images = json.loads(sent)['message']['content']
    text, images = text['text'], [base64.b64decode(i['source']['data']) for i in images]
else:
    text, images = sent, [Path(argv[k + 1]).read_bytes() for k, a in enumerate(argv) if a == '-i']
(home / f'{name}.jpg').write_bytes(images[0])
with (home / 'calls.jsonl').open('a') as log:
    log.write(json.dumps(dict(name=name, argv=argv, env=sorted(os.environ), folder=sorted(p.name for p in Path.cwd().iterdir()), text=text, images=len(images))) + '\n')
if plan.get('swap'):
    Path(plan['swap']).write_bytes(b'another movie')
answer = dict(pictures=[dict(picture=k + 1, seen='two hands') for k in range(plan.get('looked', len(images)))], faults=plan.get('faults', []))
if 'a tenth of a second apart' in text:
    shows = plan.get('closer', range(1, 100))
    answer = dict(pictures=[dict(picture=k + 1, seen='a sleeve', fault=k + 1 in shows) for k in range(len(images))])
    if not shows:
        plan['fail'] = 'signed out'
if name == 'claude':
    print(json.dumps(dict(type='system')))
    print(json.dumps(dict(type='result', is_error=True, result=plan['fail']) if 'fail' in plan else
                     dict(type='result', is_error=False, structured_output=answer, usage=dict(input_tokens=2, cache_creation_input_tokens=90, output_tokens=7))))
elif 'fail' in plan:
    print(json.dumps(dict(type='error', message=plan['fail'])))
    sys.exit(1)
else:
    Path(argv[argv.index('-o') + 1]).write_text(json.dumps(answer))
    print(json.dumps(dict(type='turn.completed', usage=dict(input_tokens=80, output_tokens=5))))
'''
ARM = dict(pictures=[2, 3], who='Gus', part='right sleeve and hand', wrong='The sleeve ends in a hollow ring.', should='The hand comes out of the sleeve.', level='broken')
CUFF = dict(ARM, pictures=[4], part='left cuff', wrong='A narrow gap.', level='rough')
SHOTS = [dict(id='wall', start=0, end=20), dict(id='charge', start=20, end=65), dict(id='desk', start=65, end=80)]


def movie(path, colour):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=c={colour}:s=720x1280:r=30', '-frames:v', '80', '-preset', 'ultrafast', str(path)], check=True)


class Case(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock = Path(tempfile.mkdtemp(prefix='viewer-stock-'))
        cls.addClassCleanup(shutil.rmtree, cls.stock, True)
        for colour in ('red', 'blue'):
            movie(cls.stock / f'{colour}.mp4', colour)

    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix='viewer-test-')).resolve()
        self.addCleanup(shutil.rmtree, self.root, True)
        self.film, self.bin = self.root / 'corner/episodes/part54', self.root / 'bin'
        for folder in (self.film / 'checks', self.bin, self.root / 'corner/engine/fonts', self.root / 'corner/films'):
            folder.mkdir(parents=True)
        shutil.copy2(sorted((REPO / 'corner/engine/fonts').rglob('*.ttf'))[0], self.root / 'corner/engine/fonts')
        for name in ('claude', 'codex'):
            (self.bin / name).write_text(PLAN)
            (self.bin / name).chmod(0o755)
        (self.film / 'shots.json').write_text(json.dumps(dict(shots=SHOTS)))
        self.use('red')
        self.plan()

    def use(self, colour):
        shutil.copy2(self.stock / f'{colour}.mp4', self.film / 'candidate.mp4')

    def plan(self, **viewers):
        (self.bin / 'plan.json').write_text(json.dumps(viewers))

    def run_look(self, *args, part=54, code=0):
        done = subprocess.run([str(HERE / 'look'), *([str(part)] if part else []), *map(str, args)], capture_output=True, text=True, timeout=50, env=dict(
            os.environ, VIEWER_ROOT=str(self.root), PATH=f"{self.bin}:{os.environ['PATH']}", SECRET_KEY='never', CLAUDE_CODE_SESSION_ID='outer'))
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        return done.stdout + done.stderr

    def calls(self):
        log = self.bin / 'calls.jsonl'
        return [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []

    def rows(self):
        return [json.loads(line) for line in (self.film / look.RECORD).read_text().splitlines()]


class Finding(Case):
    def test_a_broken_arm_is_named_shown_at_full_size_and_kept(self):
        self.plan(claude=dict(faults=[CUFF, ARM]))
        said = self.run_look(code=look.BROKEN)
        for piece in ('calls 1 thing in Part 54 broken', '1. Gus, right sleeve and hand.', 'The sleeve ends in a hollow ring.', '0:01, shot charge, frames 31 and 53, at full size: ',
                      f'{HERE}/look 54 --fine 1 ', 'It also saw 1 rough place'):
            self.assertIn(piece, said)
        self.assertNotIn('narrow gap', said)
        row, = self.rows()
        self.assertEqual((row['by'], row['shown'], row['tokens'], row['missed']), (look.BY[0], 4, dict(read=92, wrote=7), []))
        self.assertEqual([f['level'] for f in row['faults']], ['broken', 'rough'], 'in the order of the film')
        picture = Image.open(self.film / row['faults'][0]['places'][0]['picture'])
        self.assertEqual((picture.size, picture.getpixel((300, 600))[0] > 200), ((720, 1280), True))
        self.assertEqual(self.run_look(code=look.BROKEN), said)
        self.assertEqual(len(self.calls()), 1, 'a movie is never sent twice')

    def test_a_fault_that_passes_in_a_blink_needs_no_repair(self):
        self.plan(claude=dict(faults=[dict(ARM, pictures=[4], part='left foot'), dict(ARM, pictures=[1])], closer=[4, 5, 6, 7, 10]))
        said = self.run_look(code=look.BROKEN)
        self.assertIn('calls 1 thing in Part 54 broken', said)
        self.assertIn('1. Gus, right sleeve and hand.', said)
        self.assertIn('1 rough place, too small or too brief', said)
        self.assertEqual([(f['level'], f['lasts']) for f in self.rows()[0]['faults']], [('broken', 12), ('rough', 3)])
        first, second = self.calls()
        self.assertEqual((first['images'], second['images'], self.rows()[0]['tokens']), (4, 12, dict(read=184, wrote=14)))
        self.assertIn('Pictures 1 to 7: Gus, right sleeve and hand. The sleeve ends in a hollow ring.\nPictures 8 to 12: Gus, left foot.', second['text'])

    def test_a_closer_look_that_fails_leaves_the_fault_standing(self):
        self.plan(claude=dict(faults=[dict(ARM, pictures=[4])], closer=[]))
        self.run_look(code=look.BROKEN)
        fault, = self.rows()[0]['faults']
        self.assertEqual((fault['level'], 'lasts' in fault, len(self.calls())), ('broken', False, 2))

    def test_a_clean_film_needs_nothing(self):
        self.plan(claude=dict(faults=[CUFF]))
        self.assertIn('Nothing is broken in Part 54. A fresh viewer looked at 4 pictures', self.run_look())
        self.assertEqual(self.run_look('--notes').strip(), '')
        self.assertIn('found none', self.run_look('--tell'))

    def test_a_reason_settles_a_finding_for_this_movie_only(self):
        self.plan(claude=dict(faults=[ARM]))
        self.assertIn('Nobody has checked this version', self.run_look('--tell'))
        self.run_look(code=look.BROKEN)
        self.assertIn('Still broken at 0:01: Gus, right sleeve and hand.', self.run_look('--tell'))
        self.assertIn('no finding 2', self.run_look('--fine', 2, 'It is a glove puppet.', code=look.WRONG_CALL))
        self.assertIn('Say in a sentence', self.run_look('--fine', 1, 'looks fine', code=look.WRONG_CALL))
        self.assertIn('Nothing is left to repair', self.run_look('--fine', 1, 'It is an empty glove on the table.'))
        self.assertIn('Look at 0:01 yourself. A fresh viewer calls this broken: Gus, right sleeve and hand. '
                      'The filmmaking chat says it is fine: It is an empty glove on the table.', self.run_look('--tell'))
        self.assertEqual(self.run_look('--notes').strip(), '')
        self.use('blue')
        self.run_look(code=look.BROKEN)
        self.assertEqual(len(self.calls()), 2)

    def test_the_message_for_a_repair_stands_on_its_own(self):
        self.plan(claude=dict(faults=[ARM, dict(ARM, pictures=[4], part='left foot')]))
        self.run_look(code=look.BROKEN)
        self.run_look('--fine', 1, 'It is an empty glove on the table.', code=look.BROKEN)
        text = self.run_look('--notes')
        for piece in ('2. Gus, left foot.', 'shot desk, frame 72', '--fine 2 ', 'not in this chat', 'This is not an approval. Do not release.'):
            self.assertIn(piece, text)
        self.assertNotIn('right sleeve', text)


class Asking(Case):
    def test_the_viewer_gets_the_page_the_pictures_and_nothing_else(self):
        self.plan(claude=dict(fail='signed out'))
        self.run_look()
        first, second = self.calls()
        for call in (first, second):
            self.assertEqual((call['text'], call['images']), (look.GUIDE.read_text(), 4))
            self.assertLessEqual({k for k in call['env'] if k != 'LC_CTYPE'}, {'PATH', 'HOME', 'LANG', 'CLAUDE_CODE_DISABLE_AUTO_MEMORY', 'CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC'})
            self.assertNotIn('54', ' '.join(a for a in call['argv'] if not a.startswith('/tmp/')))
        self.assertEqual((first['folder'], first['argv'][first['argv'].index('--tools') + 1]), ([], ''))
        self.assertEqual(second['folder'], ['001.jpg', '002.jpg', '003.jpg', '004.jpg', 'schema.json'])
        self.assertEqual(Image.open(io.BytesIO((self.bin / 'claude.jpg').read_bytes())).size, (360, 684))

    def test_the_second_viewer_steps_in_and_a_failure_is_said_aloud(self):
        self.plan(claude=dict(fail='Please run /login'), codex=dict(faults=[ARM]))
        self.run_look(code=look.BROKEN)
        self.assertEqual((self.rows()[-1]['by'], self.rows()[-1]['missed']), (look.BY[1], ['Claude: Please run /login']))
        self.use('blue')
        self.plan(claude=dict(fail='Please run /login'), codex=dict(fail='usage limit reached'))
        said = self.run_look(code=look.NOBODY)
        self.assertIn('Nobody could look at Part 54. Claude: Please run /login. GPT: usage limit reached.', said)
        self.assertIn('Nobody could check this version', self.run_look('--tell'))
        self.plan()
        self.assertIn('Nothing is broken', self.run_look())
        self.plan(claude=dict(fail='no'), codex=dict(fail='no'))
        self.assertIn('Nothing is broken', self.run_look(), 'a finished look is kept')

    def test_an_answer_that_skips_or_invents_pictures_does_not_count(self):
        self.plan(claude=dict(looked=2), codex=dict(faults=[dict(ARM, pictures=[9])]))
        said = self.run_look(code=look.NOBODY)
        self.assertIn('it only looked at 2 of 4 pictures', said)
        self.assertIn('it named pictures that were never sent', said)

    def test_any_other_movie_can_be_looked_at_without_a_record(self):
        self.plan(claude=dict(fail='not asked'), codex=dict(faults=[ARM]))
        said = self.run_look('--movie', self.film / 'candidate.mp4', '--shots', self.film / 'shots.json', '--by', look.BY[1], part=None)
        self.assertIn('broken 0:01 in charge: Gus, right sleeve and hand', said)
        self.assertEqual([c['name'] for c in self.calls()], ['codex'])
        self.assertFalse((self.film / look.RECORD).exists())


class Keeping(Case):
    def test_an_approved_or_released_film_is_left_alone(self):
        self.plan(claude=dict(faults=[ARM]))
        self.run_look(code=look.BROKEN)
        (self.film / 'checks/release').mkdir()
        (self.film / 'checks/release/state.json').write_text('{}')
        self.assertIn('approved or released', self.run_look())
        self.assertIn('its record stays as it is', self.run_look('--fine', 1, 'It is an empty glove.', code=look.WRONG_CALL))
        self.assertEqual((len(self.calls()), len(self.rows())), (1, 1))
        (self.root / 'archive/corner').mkdir(parents=True)
        shutil.move(self.film / 'candidate.mp4', self.root / 'corner/films/part54.mp4')
        shutil.move(self.film, self.root / 'archive/corner/part54')
        self.assertIn('approved or released', self.run_look())
        self.assertIn('Still broken at 0:01', self.run_look('--tell'))
        self.assertEqual(len(self.calls()), 1)

    def test_a_movie_that_changes_meanwhile_is_not_judged(self):
        self.plan(claude=dict(swap=str(self.film / 'candidate.mp4')))
        self.assertIn('was replaced while', self.run_look(code=look.WRONG_CALL))
        self.assertFalse((self.film / look.RECORD).exists())

    def test_a_film_without_a_movie_is_refused(self):
        self.assertIn('Part 55 has no review movie yet', self.run_look(part=55, code=look.WRONG_CALL))

    @unittest.skipIf(os.geteuid(), 'only root can give files away')
    def test_new_files_go_to_the_owner_of_the_film(self):
        for folder in (self.film, self.film / 'checks'):
            os.chown(folder, 1000, 1000)
        self.plan(claude=dict(faults=[ARM]))
        self.run_look(code=look.BROKEN)
        for path in (self.film / look.RECORD, *(self.film / 'work').rglob('*')):
            self.assertEqual(path.stat().st_uid, 1000, path)

    def test_every_shot_gets_a_picture_and_no_message_gets_too_many(self):
        self.assertEqual(look.picks(SHOTS), [('wall', 10), ('charge', 31), ('charge', 53), ('desk', 72)])
        many = [dict(id=str(k), start=k * 40, end=k * 40 + 40) for k in range(45)]
        chosen = look.picks(many)
        self.assertEqual({shot for shot, _ in chosen}, {str(k) for k in range(45)})
        self.assertLessEqual(len(chosen), look.MOST)
        self.assertEqual(len(look.picks([dict(id=str(k), start=k * 9, end=k * 9 + 9) for k in range(200)])), 200)


if __name__ == '__main__':
    unittest.main()
