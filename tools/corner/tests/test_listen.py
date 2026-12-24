"""corner listen against an app-server double. Nothing here reaches Codex, the login or the network."""

import json
import os
import re
import signal
import subprocess
import time
import unittest

import numpy as np
from scipy.io import wavfile

from common import CORNER, CornerTestCase, TOOLS, VENV_PY
from cornerctl.dialogue import differing
from cornerctl.listening import Clip, RATE

WHICH = 'Which is louder?'


class ListenCase(CornerTestCase):
    def setUp(self):
        super().setUp()
        self.scratch = self.tmp/'scratch'
        self.scratch.mkdir()
        self.fake_codex()
        self.quiet, self.loud = self.tone('quiet', .2), self.tone('loud', .8)

    def tone(self, name, level, seconds=.5):
        path = self.project/f'{name}.wav'
        t = np.arange(int(48000*seconds))/48000
        wavfile.write(path, 48000, (np.sin(t*2765)*level*32767).astype('<i2'))
        return path

    def listen(self, *args, code=0, **env):
        env = dict(TMPDIR=str(self.scratch), **env)
        proc = self.run_cli('--json', 'listen', *args, env=env)
        self.assertEqual(proc.returncode, code, proc.stdout + proc.stderr)
        self.assertEqual(list(self.scratch.iterdir()), [])
        return json.loads(proc.stdout)


class ComparisonTests(ListenCase):
    def test_the_verdict_follows_the_audio_through_every_order(self):
        proc = self.run_cli('listen', self.quiet, self.loud, '--ask', WHICH)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        lines = proc.stdout.splitlines()
        self.assertLessEqual(len(lines), 15)
        self.assertIn('Verdict B • same answer every time', lines)
        self.assertRegex(lines[-1], r'^RESULT ok cmd=listen ep=- secs=\S+ verdict=B asked=2 reused=0 tokens=240 week=24%$')
        self.assertNotIn('Audio #', proc.stdout)
        middle = self.tone('middle', .5)
        report = self.listen(self.quiet, self.loud, middle, '--ask', 'which is loudest')
        self.assertEqual((report['verdict'], report['tally']), ('B', {'B': 3}))
        orders = [a['order'] for a in report['answers']]
        for position in zip(*orders):
            self.assertEqual(sorted(position), ['A', 'B', 'C'])

    def test_position_or_disagreement_never_becomes_a_verdict(self):
        self.fake_codex(follow='position')
        report = self.listen(self.quiet, self.loud, '--ask', WHICH)
        self.assertIsNone(report['verdict'])
        self.assertEqual(report['tally'], {'A': 1, 'B': 1})
        proc = self.run_cli('listen', self.quiet, self.loud, '--ask', WHICH)
        self.assertIn('verdict=inconclusive', proc.stdout)
        self.fake_codex(follow='no audible difference')
        report = self.listen(self.quiet, self.loud, '--ask', WHICH, '--fresh')
        self.assertEqual(report['verdict'], 'no audible difference')

    def test_identical_samples_need_no_question(self):
        copy = self.project/'renamed.flac'
        subprocess.run(['ffmpeg', '-v', 'error', '-i', str(self.loud), str(copy)], check=True)
        report = self.listen(self.loud, copy, '--ask', WHICH)
        self.assertEqual((report['verdict'], report['answers']), ('identical samples', []))
        self.assertEqual(self.codex_log('boot'), [])
        self.listen(self.loud, copy, self.quiet, '--ask', WHICH, code=2)

    def test_other_questions_get_a_description_without_a_verdict(self):
        report = self.listen(self.quiet, self.loud, '--ask', 'How do they differ?')
        self.assertEqual((report['verdict'], report['tally'], len(report['answers'])), (None, {}, 2))
        report = self.listen(self.loud, '--ask', 'What is this?')
        self.assertEqual((report['verdict'], len(report['answers'])), (None, 1))

    def test_takes_can_be_named_by_letter_or_place(self):
        ask = 'Is the second take louder than A? One says "the first take", not the first one.'
        self.fake_codex(text='Audio #1 (take A) and Audio #2')
        report = self.listen(self.quiet, self.loud, '--ask', ask)
        self.assertEqual({a['order']: a['heard'] for a in report['answers']}, dict(AB='A and B', BA='B (take A) and A'))
        samples = {t['id']: t['sha256'] for t in report['takes']}
        for path in (self.tmp/'listening').iterdir():
            record = json.loads(path.read_text())
            told = re.findall(r'Audio #\d is take (\w)\.', record['prompt'])
            self.assertEqual([samples[name] for name in told], [c['sha256'] for c in record['clips']])
            self.assertTrue(record['prompt'].endswith(' Is take B louder than A? One says "the first take", not the first one.'))
        self.listen(self.quiet, self.loud, '--ask', WHICH)
        self.assertNotIn('is take', self.codex_log('start')[-1]['prompt'])

    def test_choices_are_asked_both_ways_round(self):
        report = self.listen(self.loud, '--ask', 'Sung?', '--choices', 'sung,spoken')
        self.assertEqual((report['verdict'], report['tally']), ('spoken', {'spoken': 2}))
        prompts = sorted(row['prompt'] for row in self.codex_log('start'))
        self.assertEqual(prompts, ['Sung? Choose from "spoken" or "sung".', 'Sung? Choose from "sung" or "spoken".'])
        self.fake_codex(follow='position')
        self.assertEqual(self.listen(self.quiet, '--ask', 'Sung?', '--choices', 'sung,spoken')['verdict'], 'cannot tell')
        for bad in ([self.loud, self.quiet, '--choices', 'a,b'], [self.loud, '--choices', 'a'], [self.loud, '--choices', '']):
            self.listen(*bad, '--ask', 'Sung?', code=2)


class ReuseTests(ListenCase):
    def test_unchanged_questions_reuse_answers_whatever_the_names_or_order(self):
        self.listen(self.quiet, self.loud, '--ask', WHICH)
        copy = self.tmp/'copy.wav'
        copy.write_bytes(self.loud.read_bytes())
        report = self.listen(copy, self.quiet, '--ask', f'  {WHICH} ')
        self.assertEqual(report['verdict'], 'A')
        self.assertTrue(all(a['reused'] for a in report['answers']))
        self.assertEqual(len(self.codex_log('boot')), 1)
        for change in (['--ask', 'Which is louder overall?'], ['--ask', WHICH, '--effort', 'high'],
                       ['--ask', WHICH, '--fresh']):
            report = self.listen(self.quiet, self.loud, *change)
            self.assertFalse(any(a['reused'] for a in report['answers']))
        self.tone('loud', .9)
        self.assertFalse(self.listen(self.quiet, self.loud, '--ask', WHICH)['answers'][0]['reused'])

    def test_damaged_or_unwritable_store_only_costs_a_question(self):
        self.listen(self.loud, '--ask', 'What?')
        for path in (self.tmp/'listening').iterdir():
            record = json.loads(path.read_text())
            for damaged in ('{', json.dumps(dict(record, answer=dict(arrived=True)))):
                path.write_text(damaged)
                self.assertFalse(self.listen(self.loud, '--ask', 'What?')['answers'][0]['reused'])
        self.cfg.write_text(self.cfg.read_text().replace(str(self.tmp/'listening'), '/dev/null/store'))
        self.assertEqual(len(self.listen(self.loud, '--ask', 'What?')['answers']), 1)


class RecordingTests(ListenCase):
    def test_windows_movies_and_project_paths(self):
        movie = self.project/'cut.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=s=64x64:r=30:d=2', '-f', 'lavfi', '-i',
                        'sine=duration=2', str(movie)], check=True)
        report = self.listen('cut.mp4@0.5:1.25', 'quiet.wav', '--ask', WHICH)
        self.assertEqual([t['seconds'] for t in report['takes']], [.75, .5])

    def test_room_softens_the_cut_but_never_the_first_word(self):
        path = self.tone('steady', .5, 2)
        whole = np.frombuffer(Clip(str(path)).pcm, '<i2').astype(float)
        tenth = RATE//10
        middle = np.frombuffer(Clip(f'{path}@0.5:1', room=.25).pcm, '<i2').astype(float)
        opening = np.frombuffer(Clip(f'{path}@0:0.5', room=.25).pcm, '<i2').astype(float)
        self.assertEqual((len(middle), len(opening)), (RATE, RATE*3//4))
        np.testing.assert_allclose(middle[tenth:-tenth], whole[RATE//4 + tenth:RATE*5//4 - tenth], atol=2)
        np.testing.assert_allclose(opening[:-tenth], whole[:len(opening) - tenth], atol=2)
        for edge in (middle[:tenth//4], middle[-tenth//4:], opening[-tenth//4:]):
            self.assertLess(abs(edge).max(), whole.max()*.3)

    def test_unusable_recordings_are_usage_errors(self):
        silent = self.project/'silent.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=s=64x64:r=30:d=1', str(silent)], check=True)
        text = self.project/'text.wav'
        text.write_text('not audio')
        long = self.tone('long', .1, 181)
        for name in ('missing.wav', silent, text, long, f'{self.loud}@0.4:0.2', f'{self.loud}@7:8', self.project):
            self.listen(name, '--ask', 'What?', code=2)
        self.listen(f'{long}@1:100', f'{long}@50:150', '--ask', WHICH, code=2)
        self.listen(self.loud, '--ask', ' ', code=2)
        self.listen(self.loud, '--ask', 'What?', '--wait', 900, code=2)
        self.assertEqual(self.codex_log('boot'), [])


class SignInTests(ListenCase):
    def test_the_login_is_linked_and_no_key_or_name_leaks(self):
        login = self.tmp/'login/auth.json'
        before = login.read_bytes(), login.stat()
        report = self.listen(self.quiet, self.loud, '--ask', WHICH, OPENAI_API_KEY='key', CODEX_API_KEY='key')
        after = login.stat()
        self.assertEqual((login.read_bytes(), after.st_ino, after.st_mtime_ns, after.st_mode),
                         (before[0], before[1].st_ino, before[1].st_mtime_ns, before[1].st_mode))
        boot = self.codex_log('boot')[0]
        self.assertTrue(boot['linked'])
        self.assertEqual(boot['target'], str(login))
        self.assertEqual(boot['files'], ['auth.json', 'config.toml'])
        self.assertLessEqual(set(boot['env']), {'CODEX_HOME', 'HOME', 'LANG', 'LC_CTYPE', 'PATH'})
        kept = ''.join(p.read_text() for p in (self.tmp/'listening').iterdir())
        for secret in ('test-secret', 'private@'):
            self.assertNotIn(secret, json.dumps(report) + kept)
        for row in self.codex_log('start'):
            self.assertFalse([p for p in row['paths'] if 'loud' in p or 'quiet' in p])
        for row in self.codex_log('thread'):
            self.assertEqual({k: row['params'][k] for k in ('ephemeral', 'isolatedDynamicTools', 'dynamicTools',
                                                            'environments')},
                             dict(ephemeral=True, isolatedDynamicTools=True, dynamicTools=[], environments=[]))

    def test_api_key_sign_in_is_refused_before_any_audio_is_sent(self):
        self.fake_codex(account='apiKey')
        self.assertIn('ChatGPT sign-in only', self.listen(self.loud, '--ask', 'What?', code=4)['errors'][0])
        self.assertEqual(self.codex_log('thread'), [])
        self.assertTrue((self.tmp/'login/auth.json').is_file())


class TroubleTests(ListenCase):
    def test_unavailable_backends_explain_themselves_and_save_nothing(self):
        for plan, words in ((dict(trouble='usageLimitExceeded'), 'usage limit'), (dict(trouble='unauthorized'), 'sign-in'),
                            (dict(trouble='serverOverloaded'), 'could not answer'), (dict(trouble='crash'), 'stopped'),
                            (dict(modalities=['text']), 'does not offer'), (dict(arrived=False), 'did not reach'),
                            (dict(refuse='account/read'), 'made up refusal'), (dict(mute=True), 'in time')):
            with self.subTest(plan):
                self.fake_codex(**plan)
                data = self.listen(self.loud, '--ask', 'What?', '--wait', 1 if 'mute' in plan else 30, code=4)
                self.assertIn(words, data['errors'][0])
                self.assertTrue(data['next'] or 'offer' in words)
                self.assertFalse((self.tmp/'listening').exists())
        (self.tmp/'login/auth.json').unlink()
        self.assertEqual(self.listen(self.loud, '--ask', 'What?', code=4)['next'], ['codex login'])
        (self.tmp/'codex/codex').unlink()
        self.assertIn('Codex CLI', self.listen(self.loud, '--ask', 'What?', code=4)['errors'][0])

    def test_a_changed_reply_shape_fails_quickly_unless_only_the_figures_are_missing(self):
        for name, words in (('thread', 'unexpected form'), ('status', 'unexpected form'), ('heard', 'unreadable')):
            with self.subTest(name):
                self.fake_codex(drop=name)
                data = self.listen(self.loud, '--ask', 'What?', code=4)
                self.assertIn(words, data['errors'][0])
                self.assertLess(data['secs'], 10)
                self.assertFalse((self.tmp/'listening').exists())
        for name in ('usedPercent', 'total'):
            self.fake_codex(drop=name)
            self.assertEqual(len(self.listen(self.loud, '--ask', 'What?', '--fresh')['answers']), 1)

    def test_rate_limit_waits_and_startup_retries_still_answer(self):
        self.fake_codex(trouble='busy', first_thread_fails=True)
        report = self.listen(self.loud, '--ask', 'What?')
        self.assertEqual(report['answers'][0]['waits'], 1)
        self.assertEqual(len(self.codex_log('thread')), 2)

    def test_a_deadline_keeps_the_answers_that_arrived(self):
        self.fake_codex(answers=1)
        self.assertIn('in time', self.listen(self.quiet, self.loud, '--ask', WHICH, '--wait', 2, code=4)['errors'][0])
        self.fake_codex()
        report = self.listen(self.quiet, self.loud, '--ask', WHICH)
        self.assertEqual((report['verdict'], sum(a['reused'] for a in report['answers'])), ('B', 1))

    def test_interruption_stops_even_a_stubborn_server(self):
        self.fake_codex(trouble='hang', stubborn=True)
        env = dict(os.environ, CORNER_CONFIG=str(self.cfg), TMPDIR=str(self.scratch))
        proc = subprocess.Popen([VENV_PY, '-B', str(CORNER), 'listen', str(self.loud), '--ask', 'What?'], cwd=TOOLS,
                                env=env, stdout=subprocess.PIPE, text=True)
        deadline = time.monotonic() + 20
        while not self.codex_log('start') and time.monotonic() < deadline:
            time.sleep(.05)
        proc.send_signal(signal.SIGTERM)
        out, _ = proc.communicate(timeout=20)
        self.assertEqual(proc.returncode, 4, out)
        self.assertIn('interrupted', out)
        self.assertEqual(list(self.scratch.iterdir()), [])
        with self.assertRaises(ProcessLookupError):
            os.kill(self.codex_log('boot')[0]['pid'], 0)

    def test_places_are_shared_between_commands(self):
        self.fake_codex(seconds=.25)
        env = dict(os.environ, CORNER_CONFIG=str(self.cfg), TMPDIR=str(self.scratch))
        ends = [self.tone(f'take{i}', .1 + i/10) for i in range(4)]
        procs = [subprocess.Popen([VENV_PY, '-B', str(CORNER), 'listen', *map(str, ends), '--ask', f'which {i}'],
                                  cwd=TOOLS, env=env, stdout=subprocess.PIPE, text=True) for i in range(3)]
        for proc in procs:
            self.assertIn('verdict=D', proc.communicate(timeout=60)[0])
        moments = sorted([(r['at'], 1) for r in self.codex_log('start')] + [(r['at'], -1) for r in self.codex_log('end')])
        self.assertEqual(len(moments), 24)
        self.assertEqual(max(np.cumsum([step for _, step in moments])), 3)

    def test_old_leftovers_are_swept_and_recent_ones_kept(self):
        old, recent = (self.scratch/f'corner-listen-{name}' for name in ('old', 'recent'))
        for folder in (old, recent):
            folder.mkdir()
        os.utime(old, (1, 1))
        proc = self.run_cli('listen', self.loud, '--ask', 'What?', env=dict(TMPDIR=str(self.scratch)))
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual(list(self.scratch.iterdir()), [recent])


class DifferingTests(unittest.TestCase):
    def test_smallest_phrase_that_differs(self):
        for caption, heard, expected in (
                ('Key card. Under my drink.', 'Key card. Under my dream.', ('drink', 'dream')),
                ('What drop?', 'What D R O', ('drop', 'D R O')),
                ('She\u2019s doing a great job.', "He's doing a great job.", ("She's", "He's")),
                ('Never seen him before.', 'Never seen before.', ('seen him', 'seen')),
                ('Him first.', 'First.', ('Him first', 'First')),
                ('Same words!', 'same words', None), ('Ooh!', '', None)):
            self.assertEqual(differing(caption, heard), expected)


if __name__ == '__main__':
    unittest.main()
