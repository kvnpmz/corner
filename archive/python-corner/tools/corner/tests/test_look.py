"""corner look with stand-ins for both viewers. Nothing here reaches a real service."""

import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

import episode
from common import TOOLS, CornerTestCase
from cornerctl import inputs, viewing
from cornerctl.util import alive, append

REPO = TOOLS.parents[1]
PLAN = r'''#!/usr/bin/env python3
"""Stands in for a viewer. plan.json beside it says what it answers, and calls.jsonl what it was given."""
import base64, json, os, subprocess, sys, time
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
if plan.get('hang'):
    child = subprocess.Popen(['sleep', '60'])
    (home / 'child').write_text(str(child.pid))
    child.wait()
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
CLAUDE, GPT = viewing.BY


class LookCase(CornerTestCase):
    @classmethod
    def setUpClass(cls):
        cls.stock = Path(tempfile.mkdtemp(prefix='corner-look-stock-'))
        cls.addClassCleanup(shutil.rmtree, cls.stock, True)
        for colour in ('red', 'blue'):
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=c={colour}:s=720x1280:r=30', '-frames:v', '80', '-preset', 'ultrafast',
                            str(cls.stock/f'{colour}.mp4')], check=True)

    def setUp(self):
        super().setUp()
        self.film, self.bin = self.project/'episodes/part54', self.tmp/'bin'
        self.record = self.film/'checks'/viewing.NAME
        for folder in (self.film/'checks', self.bin, self.project/'engine/fonts'):
            folder.mkdir(parents=True)
        shutil.copy2(sorted((REPO/'corner/engine/fonts').rglob('*.ttf'))[0], self.project/'engine/fonts')
        for name in ('claude', 'codex'):
            (self.bin/name).write_text(PLAN)
            (self.bin/name).chmod(0o755)
        (self.film/'shots.json').write_text(json.dumps(dict(shots=SHOTS)))
        self.path = f"{self.bin}:{os.environ['PATH']}"
        self.use('red')
        self.plan()

    def use(self, colour):
        shutil.copy2(self.stock/f'{colour}.mp4', self.film/'candidate.mp4')

    def plan(self, **viewers):
        (self.bin/'plan.json').write_text(json.dumps(viewers))

    def ask(self, *args, part=54):
        return self.run_cli('look', part, *args, env=dict(PATH=self.path, SECRET_KEY='never', CLAUDE_CODE_SESSION_ID='outer'))

    def look(self, *args, part=54, code=0):
        done = self.ask(*args, part=part)
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        self.assertRegex(done.stdout.splitlines()[-1], rf'^RESULT {("ok", "fail", "error", "refused", "error")[code]} cmd=look ep={part} ')
        return done.stdout

    def calls(self):
        log = self.bin/'calls.jsonl'
        return [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []

    def rows(self):
        return [json.loads(line) for line in self.record.read_text().splitlines()]


class Finding(LookCase):
    def test_a_broken_arm_is_named_shown_at_full_size_and_kept(self):
        self.plan(claude=dict(faults=[CUFF, ARM]))
        said = self.look(code=1)
        for piece in ('calls 1 thing in Part 54 broken', '1. Gus, right sleeve and hand.', 'The sleeve ends in a hollow ring.', '0:01, shot charge, frames 31 and 53, at full size: ',
                      'corner look 54 --fine 1 ', 'It also saw 1 rough place', 'broken=1 sent=4 tokens=99'):
            self.assertIn(piece, said)
        self.assertNotIn('narrow gap', said)
        row, = self.rows()
        self.assertEqual((row['by'], row['shown'], row['tokens'], row['missed']), (CLAUDE, 4, dict(read=92, wrote=7), []))
        self.assertEqual([f['level'] for f in row['faults']], ['broken', 'rough'], 'in the order of the film')
        picture = Image.open(self.film/row['faults'][0]['places'][0]['picture'])
        self.assertEqual((picture.size, picture.getpixel((300, 600))[0] > 200), ((720, 1280), True))
        again = self.look(code=1)
        self.assertEqual(again.splitlines()[:-1], said.splitlines()[:-1])
        self.assertIn('broken=1 sent=0 tokens=0', again)
        self.assertEqual(len(self.calls()), 1, 'a movie is never sent twice')

    def test_a_fault_that_passes_in_a_blink_needs_no_repair(self):
        self.plan(claude=dict(faults=[dict(ARM, pictures=[4], part='left foot'), dict(ARM, pictures=[1])], closer=[4, 5, 6, 7, 10]))
        said = self.look(code=1)
        self.assertIn('calls 1 thing in Part 54 broken', said)
        self.assertIn('1. Gus, right sleeve and hand.', said)
        self.assertIn('1 rough place, too small or too brief', said)
        self.assertEqual([(f['level'], f['lasts']) for f in self.rows()[0]['faults']], [('broken', 12), ('rough', 3)])
        first, second = self.calls()
        self.assertEqual((first['images'], second['images'], self.rows()[0]['tokens']), (4, 12, dict(read=184, wrote=14)))
        self.assertIn('Pictures 1 to 7: Gus, right sleeve and hand. The sleeve ends in a hollow ring.\nPictures 8 to 12: Gus, left foot.', second['text'])

    def test_a_closer_look_that_fails_leaves_the_fault_standing(self):
        self.plan(claude=dict(faults=[dict(ARM, pictures=[4])], closer=[]))
        self.look(code=1)
        fault, = self.rows()[0]['faults']
        self.assertEqual((fault['level'], 'lasts' in fault, len(self.calls())), ('broken', False, 2))

    def test_a_clean_film_needs_nothing(self):
        self.plan(claude=dict(faults=[CUFF]))
        self.assertIn('Nothing is broken in Part 54. A fresh viewer looked at 4 pictures', self.look())
        self.assertEqual(len(self.look('--repair').splitlines()), 1)
        self.assertIn('found none', self.look('--tell'))

    def test_a_reason_settles_a_finding_for_this_movie_only(self):
        self.plan(claude=dict(faults=[ARM]))
        self.assertIn('Nobody has checked this version', self.look('--tell'))
        self.look(code=1)
        self.assertIn('Still broken at 0:01: Gus, right sleeve and hand.', self.look('--tell'))
        self.assertIn('no finding 2', self.look('--fine', 2, 'It is a glove puppet.', code=2))
        self.assertIn('say in a sentence', self.look('--fine', 1, 'looks fine', code=2))
        self.assertIn('Nothing is left to repair', self.look('--fine', 1, 'It is an empty glove on the table.'))
        self.assertIn('Look at 0:01 yourself. A fresh viewer calls this broken: Gus, right sleeve and hand. '
                      'The filmmaking chat says it is fine: It is an empty glove on the table.', self.look('--tell'))
        self.assertEqual(len(self.look('--repair').splitlines()), 1)
        self.use('blue')
        self.look(code=1)
        self.assertEqual(len(self.calls()), 2)

    def test_the_message_for_a_repair_stands_on_its_own(self):
        self.plan(claude=dict(faults=[ARM, dict(ARM, pictures=[4], part='left foot')]))
        self.look(code=1)
        self.look('--fine', 1, 'It is an empty glove on the table.', code=1)
        text = self.look('--repair')
        for piece in ('2. Gus, left foot.', 'shot desk, frame 72', 'corner look 54 --fine 2 ', 'not in this chat', 'This is not an approval. Do not release.'):
            self.assertIn(piece, text)
        self.assertNotIn('right sleeve', text)
        proc, data = self.run_json('look', 54, '--repair')
        self.assertEqual((proc.returncode, data['notes']), (0, '\n'.join(text.splitlines()[:-1])))


class Asking(LookCase):
    def test_the_viewer_gets_the_page_the_pictures_and_nothing_else(self):
        self.plan(claude=dict(fail='signed out'))
        self.look()
        first, second = self.calls()
        for call in (first, second):
            self.assertEqual((call['text'], call['images']), (viewing.GUIDE.read_text(), 4))
            self.assertLessEqual({k for k in call['env'] if k != 'LC_CTYPE'}, {'PATH', 'HOME', 'LANG', 'CLAUDE_CODE_DISABLE_AUTO_MEMORY', 'CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC'})
            self.assertNotIn('54', ' '.join(a for a in call['argv'] if not a.startswith('/tmp/')))
        self.assertEqual((first['folder'], first['argv'][first['argv'].index('--tools') + 1]), ([], ''))
        self.assertEqual(second['folder'], ['001.jpg', '002.jpg', '003.jpg', '004.jpg', 'schema.json'])
        self.assertEqual(Image.open(io.BytesIO((self.bin/'claude.jpg').read_bytes())).size, (360, 684))

    def test_the_second_viewer_steps_in_and_a_failure_is_said_aloud(self):
        self.plan(claude=dict(fail='Please run /login'), codex=dict(faults=[ARM]))
        self.look(code=1)
        self.assertEqual((self.rows()[-1]['by'], self.rows()[-1]['missed']), (GPT, ['Claude: Please run /login']))
        self.use('blue')
        self.plan(claude=dict(fail='Please run /login'), codex=dict(fail='usage limit reached'))
        self.assertIn('Nobody could look at Part 54. Claude: Please run /login. GPT: usage limit reached.', self.look(code=4))
        self.assertIn('Nobody could check this version', self.look('--tell'))
        self.plan()
        self.assertIn('Nothing is broken', self.look())
        self.plan(claude=dict(fail='no'), codex=dict(fail='no'))
        self.assertIn('Nothing is broken', self.look(), 'a finished look is kept')

    def test_an_answer_that_skips_or_invents_pictures_does_not_count(self):
        self.plan(claude=dict(looked=2), codex=dict(faults=[dict(ARM, pictures=[9])]))
        said = self.look(code=4)
        self.assertIn('it only looked at 2 of 4 pictures', said)
        self.assertIn('it named pictures that were never sent', said)

    def test_a_viewer_that_takes_too_long_is_ended_and_the_next_one_asked(self):
        self.plan(claude=dict(hang=True), codex=dict(faults=[ARM]))
        with patch.object(viewing, 'SHARE', 2), patch.dict(os.environ, PATH=self.path), patch('sys.stderr', io.StringIO()):
            row, _ = viewing.study(self.project, self.film/'candidate.mp4', SHOTS)
        self.assertEqual((row['by'], row['missed']), (GPT, ['Claude: no answer within 2 seconds']))
        self.assertFalse(alive(int((self.bin/'child').read_text())), 'what it started is gone too')

    def test_each_sending_is_announced_and_a_kept_answer_sends_nothing(self):
        self.plan(claude=dict(fail='signed out'))
        self.assertEqual(self.ask().stderr, 'Sending 4 small pictures to Claude (claude-opus-5-6)\n'
                         'Sending 4 small pictures to GPT (gpt-6.3-astra)\n')
        self.assertEqual(self.ask().stderr, '')

    def test_only_pictures_corner_made_leave_this_computer(self):
        for name in ('project/reference/old.mp4', 'project/episodes/part54/media/clip.mp4', 'downloads/film.mp4', 'line.mp4'):
            path = self.tmp/name
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(self.stock/'red.mp4', path)
            self.assertIn('nothing shows that Corner made', self.look('--movie', path, code=3))
        self.assertEqual(self.calls(), [])

    def test_nothing_but_an_explicit_command_asks(self):
        callers = {path.name for folder in ('cornerctl', 'release/cornerrelease') for path in (TOOLS/folder).rglob('*.py')
                   if any(f'viewing.{name}(' in path.read_text() for name in ('look', 'elsewhere', 'study', 'ask'))}
        self.assertEqual(callers, {'look.py'})

    def test_another_cut_can_be_looked_at_without_a_record(self):
        self.plan(claude=dict(fail='not asked'), codex=dict(faults=[ARM]))
        said = self.look('--movie', 'episodes/part54/candidate.mp4', '--by', GPT, code=1)
        self.assertIn('broken 0:01 in charge: Gus, right sleeve and hand', said)
        self.assertIn('broken=1 sent=4 ', said)
        self.assertEqual([c['name'] for c in self.calls()], ['codex'])
        self.assertFalse(self.record.exists())
        self.assertIn('expected --by claude:', self.look('--movie', 'episodes/part54/candidate.mp4', '--by', 'somebody', code=2))
        self.assertIn('--by goes with --movie', self.look('--by', GPT, code=2))


class Keeping(LookCase):
    def test_an_approved_or_released_film_is_left_alone(self):
        self.plan(claude=dict(faults=[ARM]))
        self.look(code=1)
        (self.film/'checks/release').mkdir()
        (self.film/'checks/release/state.json').write_text('{}')
        self.assertIn('approved or released', self.look())
        self.assertIn('its record stays as it is', self.look('--fine', 1, 'It is an empty glove.', code=3))
        self.assertEqual((len(self.calls()), len(self.rows())), (1, 1))
        shutil.move(self.film/'candidate.mp4', self.project/'films/part54.mp4')
        self.assertIn('Still broken at 0:01', self.look('--tell'), 'while the release still moves the folder')
        (self.tmp/'archive/corner').mkdir(parents=True)
        shutil.move(self.film, self.tmp/'archive/corner/part54')
        self.assertIn('approved or released', self.look())
        self.assertIn('Still broken at 0:01', self.look('--tell'))
        self.assertEqual(len(self.calls()), 1)

    def test_a_movie_that_changes_meanwhile_is_not_judged(self):
        self.plan(claude=dict(swap=str(self.film/'candidate.mp4')))
        self.assertIn('was replaced while', self.look(code=4))
        self.assertFalse(self.record.exists())

    def test_a_film_without_a_movie_is_refused(self):
        self.assertIn('Part 55 has no review movie yet', self.look(part=55, code=3))

    def test_a_change_to_the_viewer_never_makes_a_film_out_of_date(self):
        counted = inputs.tooling()
        self.assertIn('corner/cornerctl/commands/gate.py', counted)
        for name in ('corner/cornerctl/commands/look.py', 'corner/cornerctl/viewing.py', 'corner/templates/viewer.md'):
            self.assertTrue((TOOLS.parent/name).is_file(), name)
            self.assertNotIn(name, counted)

    @unittest.skipIf(os.geteuid(), 'only root can give files away')
    def test_new_files_go_to_the_owner_of_the_film(self):
        for folder in (self.film, self.film/'checks'):
            os.chown(folder, 1000, 1000)
        self.plan(claude=dict(faults=[ARM]))
        self.look(code=1)
        for path in (self.record, *(self.film/'work').rglob('*')):
            self.assertEqual(path.stat().st_uid, 1000, path)

    def test_every_shot_gets_a_picture_and_no_message_gets_too_many(self):
        self.assertEqual(viewing.picks(SHOTS), [('wall', 10), ('charge', 31), ('charge', 53), ('desk', 72)])
        many = [dict(id=str(k), start=k * 40, end=k * 40 + 40) for k in range(45)]
        chosen = viewing.picks(many)
        self.assertEqual({shot for shot, _ in chosen}, {str(k) for k in range(45)})
        self.assertLessEqual(len(chosen), viewing.MOST)
        self.assertEqual(len(viewing.picks([dict(id=str(k), start=k * 9, end=k * 9 + 9) for k in range(200)])), 200)


class Gate(CornerTestCase):
    def test_the_gate_says_what_the_viewer_said_and_never_refuses_for_it(self):
        part = episode.make_episode(self.project, 14)
        sha = episode.sha(part/'candidate.mp4')
        fault = dict(ARM, places=[dict(shot='charge', frames=[31, 53])])
        for faults, words in ((None, 'Nobody has checked this version for broken bodies and clothes. corner look 14 '),
                              ([], 'A fresh viewer looked for broken bodies and clothes and found none.'),
                              ([fault], 'Still broken at 0:01: Gus, right sleeve and hand.')):
            if faults is not None:
                append(part/'checks'/viewing.NAME, dict(sha256=sha, by=CLAUDE, shown=4, missed=[], faults=faults))
            proc = self.run_cli('gate', 14, '--sha', sha)
            self.assertEqual(proc.returncode, 0, proc.stdout)
            self.assertIn(words, proc.stdout)


if __name__ == '__main__':
    unittest.main()
