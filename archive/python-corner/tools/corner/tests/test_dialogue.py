"""Speech flags are listening aids. Keep the decode, evidence and approvals independent."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import wave

import numpy as np
from scipy.io import wavfile

from common import CornerTestCase, TOOLS, engine_context
from cornerctl import dialogue, hearing
import episode

ROOT = TOOLS.parents[1]
sys.path.insert(0, str(ROOT/'corner/engine'))
with engine_context():
    import sound
    import soundstage


class SpeechTests(unittest.TestCase):
    def test_quiet_edges_but_not_distant_noise_or_a_click(self):
        blocks = np.zeros((100, 480), dtype='f')
        blocks[30:50] = 1
        blocks[21:30] = .01
        blocks[62:65] = .008
        blocks[3:9] = blocks[72] = .025
        self.assertEqual(sound.trim_bounds(blocks.flatten()), (20*480, 66*480))
        with self.assertRaises(ValueError):
            sound.trim_bounds(np.zeros(480))

    def test_original_part24_consonants_if_cached(self):
        options = ROOT/'archive/corner/part24/checks/night/options.json'
        if not options.is_file():
            self.skipTest('archived auditions unavailable')
        bank = json.loads(options.read_bytes())
        for key, index, left, right in [('budget', 1, 60, 0), ('card', 1, 0, 100), ('what', 6, 0, 160)]:
            event = bank[key][index]['event']
            path = ROOT/'corner'/event['path']
            if not path.is_file():
                self.skipTest('voice cache unavailable')
            self.assertEqual(sound.digest(path), event['sha256'])
            x = sound.raw(path)
            rms = np.sqrt((x[:len(x)//480*480].reshape(-1,480)**2).mean(axis=1))
            old = np.flatnonzero(rms > rms.max()*.036)
            a, b = sound.trim_bounds(x)
            self.assertGreaterEqual(((old[0]-2)*480-a)/48, left)
            self.assertGreaterEqual((b-(old[-1]+5)*480)/48, right)

    def test_part22_daddy_pause_if_retained(self):
        for take, expected in [(5, True), (1, False)]:
            path = ROOT/f'archive/corner/part22/checks/night/{take}-daddy.wav'
            if not path.exists():
                self.skipTest('archived audition unavailable')
            rate, x = wavfile.read(path)
            self.assertEqual(rate, 48000)
            energy = (x[:len(x)//480*480].reshape(-1,480).astype(float)**2).mean(1)
            self.assertEqual(soundstage.internal_quiet_ms(energy) >= 350, expected)


class CarSounds(unittest.TestCase):
    """The radio, the engine and the named effects, without a film around them."""
    FRAMES = 300

    def session(self, *lines):
        events = [dict(id=f'line{a}', startSample=a*1600, endSample=b*1600) for a, b in lines]
        return soundstage.Session(events, self.FRAMES)

    def setUp(self):
        rng = np.random.default_rng(3)
        self.song = sound.air(rng, 40*48000, 40, 9000).astype('f')
        for patched in (patch.object(sound, 'raw', side_effect=lambda path: self.song),
                        patch('directions.when', side_effect={'moment.shut': 120, 'moment.go': 200, 'moment.key': 20}.__getitem__)):
            patched.start()
            self.addCleanup(patched.stop)

    @staticmethod
    def level(x, first, last):
        part = x[first*1600:last*1600].astype(float)
        return 20*np.log10(max(1e-9, np.sqrt((part*part).mean())))

    def test_named_effects_fit_any_length_and_repeat(self):
        for name, (make, stem, _, _) in sound.EFFECTS.items():
            for seconds in (.05, .3, 1.1):
                a, b = (make(sound.clock(seconds), np.random.default_rng(4)) for _ in range(2))
                self.assertEqual((len(a), True), (round(48000*seconds), bool(np.isfinite(a).all())), name)
                np.testing.assert_array_equal(a, b, name)
        one, other = self.session(), self.session()
        one.fx('traffic', 30, db=-40, until='moment.shut')
        other.fx('traffic', 30, db=-40, seconds=3.)
        np.testing.assert_array_equal(one.stems['atmosphere'], other.stems['atmosphere'])
        for wrong, says in ((dict(seconds=1, until=60), 'not both'), (dict(until=30), 'end after the start'),
                            (dict(until=301), 'inside the film')):
            with self.assertRaisesRegex(ValueError, says):
                one.fx('traffic', 30, db=-40, **wrong)

    def test_the_radio_steps_back_for_a_line_and_keeps_its_place_through_a_window(self):
        s = self.session((60, 90))
        s.radio('song.wav', 30, db=-30, under=.5, then=[('moment.shut', 'muffled', -38, 20)], pan=0)
        music = s.stems['music']
        self.assertFalse(music[:30*1600].any())
        self.assertAlmostEqual(-30, self.level(music, 32, 50), delta=.7)
        self.assertAlmostEqual(-36, self.level(music, 61, 89), delta=.7)
        self.assertAlmostEqual(-38, self.level(music, 145, 295), delta=.4)
        for a, b in ((35, 55), (150, 290)):
            piece, n = self.song[(a-30)*1600:(b-30)*1600], 2*(b-a)*1600
            match = np.fft.irfft(np.fft.rfft(music[a*1600:b*1600, 0], n)*np.conj(np.fft.rfft(piece, n)))
            late = (int(np.abs(match).argmax()) + n//2) % n - n//2
            self.assertLess(abs(late), 100, f'{late} samples off between frames {a} and {b}')
        treble = [self.level(sound.filt(music, 4000, 'highpass'), a, b) - self.level(music, a, b) for a, b in ((32, 50), (145, 295))]
        self.assertGreater(treble[0] - treble[1], 8, 'glass takes the brightness off')

    def test_the_radio_comes_in_where_it_is_told_and_says_when_the_song_is_too_short(self):
        s = self.session()
        s.radio('song.wav', 0, 90, start=12.5, heard='full', pan=0, db=-30)
        self.assertFalse(s.stems['music'][90*1600:].any())
        there = self.song[600000:600000+90*1600]
        np.testing.assert_allclose(sound.norm(there, 0)[2000:-2000], sound.norm(s.stems['music'][:90*1600, 0], 0)[2000:-2000], rtol=.02)
        with self.assertRaisesRegex(ValueError, 'the song is 8.0 seconds too short'):
            s.radio('song.wav', 0, start=38.)

    def test_an_engine_starts_idles_and_pulls_away(self):
        s = self.session()
        s.engine(50, key='moment.key', leave='moment.go', db=-27)
        foley = s.stems['foley'][:, 0]
        self.assertFalse(foley[:20*1600].any())
        self.assertAlmostEqual(-30, self.level(s.stems['foley'], 21, 49), delta=1.5)
        def pitch(first, last):
            part = foley[first*1600:last*1600]*np.hanning((last-first)*1600)
            spectrum = np.abs(np.fft.rfft(part, 2**18))
            at = np.fft.rfftfreq(2**18, 1/48000)
            low = (at > 40) & (at < 260)
            return at[low][spectrum[low].argmax()]
        self.assertAlmostEqual(53, pitch(150, 195), delta=6)
        self.assertGreater(pitch(270, 298), 150)
        again = self.session()
        again.engine(50, key='moment.key', leave='moment.go', db=-27)
        np.testing.assert_array_equal(s.stems['foley'], again.stems['foley'])

    def test_changes_are_checked(self):
        s = self.session()
        for then, says in (([('moment.go', 'muffled', -30), ('moment.shut', 'near', -30)], 'in order'),
                           ([('moment.shut', 'underwater', -30)], 'near, muffled, distant, full'),
                           ([('moment.shut', 'near')], 'time, heard, db'),
                           ([(290, 'near', -30, 40)], 'finished before the next')):
            with self.assertRaisesRegex(ValueError, says):
                s.radio('song.wav', 0, db=-30, then=then)
            self.assertFalse(s.stems['music'].any(), 'a refused radio leaves nothing behind')


class Timing(unittest.TestCase):
    """craft.py can promise silence, sound and hits on a frame. Every refusal says where to look."""

    def setUp(self):
        noise = np.random.default_rng(8).standard_normal((300*1600, 2)).astype('f')*.05
        hit = noise[:1600]*np.exp(-np.arange(1600)/300)[:, None]*4
        self.stems = {k: np.zeros_like(noise) for k in soundstage.STEMS}
        self.stems['music'][100*1600:] = noise[100*1600:]
        self.stems['foley'][150*1600:151*1600] = hit
        patched = patch('directions.when', side_effect={'moment.on': 100, 'moment.bang': 150, 'moment.off': 200}.__getitem__)
        patched.start()
        self.addCleanup(patched.stop)

    def said(self, **rules):
        try:
            soundstage.timing(SimpleNamespace(**rules), self.stems, 300*1600)
        except ValueError as exc:
            return str(exc)

    def test_what_is_true_passes(self):
        self.assertIsNone(self.said())
        self.assertIsNone(self.said(SILENCE=[('music', 0, 'moment.on'), ('foley', 'moment.off', None), ('dialogue', 0, 480000)],
                                    AUDIBLE=[('music', 'moment.on', None)], LANDS=[('foley', 'moment.bang')]))

    def test_each_refusal_names_the_stem_the_time_and_the_frame(self):
        for says, rules in {
            'music: expected silence from sample 0 to moment.bang (frame 150), but it sounds at frame 100':
                dict(SILENCE=[('music', 0, 'moment.bang')]),
            'music: expected to be heard from sample 0 to the end, but there is almost nothing at frame 0':
                dict(AUDIBLE=[('music', 0, None)]),
            'foley: expected a sound on moment.off (frame 200), but there is none within four frames':
                dict(LANDS=[('foley', 'moment.off')]),
            'SILENCE: music from moment.off (frame 200) to moment.on (frame 100) is not a stretch':
                dict(SILENCE=[('music', 'moment.off', 'moment.on')]),
            'LANDS: moment.bang (frame 150) in drums is not a place': dict(LANDS=[('drums', 'moment.bang')]),
        }.items():
            self.assertIn(says, self.said(**rules))
        music = self.stems['music']
        for gap in (131, 200, 247):
            self.stems['music'] = music.copy()
            self.stems['music'][gap*1600:(gap+30)*1600] = 0
            self.assertIn('almost nothing at frame', self.said(AUDIBLE=[('music', 'moment.on', None)]) or '', gap)

    def test_a_hit_has_to_start_on_its_frame_or_the_next(self):
        foley = self.stems['foley']
        for moved, says in ((-3, '3.0 frames early'), (-1, '1.0 frames early'), (0, None), (1, None), (2, '2.0 frames late'), (4, '4.0 frames late')):
            self.stems['foley'] = np.roll(foley, moved*1600, axis=0)
            answer = self.said(LANDS=[('foley', 'moment.bang')])
            self.assertEqual(says is None, answer is None, (moved, answer))
            if says:
                self.assertIn(says, answer)


class ListeningPage(CornerTestCase):
    def test_part24_flagged_lines_match_decoded_candidates_if_retained(self):
        archive = ROOT/'archive/corner/part24'
        part = episode.make_episode(self.project, 24)
        for label, flags in [('encore', ['card', 'what']), ('diction', ['budget'])]:
            before = archive/'checks'/label/'before'
            source = before/'checks/audio-review.json'
            if not source.exists():
                self.skipTest('archived speech checks unavailable')
            report = json.loads(source.read_text())
            movie = archive/'versions'/(report['sha256']+'.mp4')
            if not movie.exists():
                self.skipTest('archived cut unavailable')
            self.assertEqual(report['inspect'], flags)
            shutil.copyfile(movie, part/'candidate.mp4')
            for name in ('candidate.sha256', 'shots.json', 'checks/checks.json'):
                shutil.copyfile(before/name, part/name)
            events = {e['id']: e for e in json.loads((before/'performance.json').read_bytes())}
            for row in report['lines']:
                for key in ('text', 'direction', 'startSample', 'endSample'):
                    row[key] = events[row['id']][key]
            (part/'checks/audio-review.json').write_text(json.dumps(report))
            proc, data = self.run_json('review', 24, '--speech')
            self.assertEqual(proc.returncode, 0, proc.stdout)
            self.assertEqual([r['id'] for r in data['speech']], flags)
            decoded = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(movie),
                                               '-map', '0:a:0', '-f', 's16le', '-'])
            for row in data['speech']:
                event = events[row['id']]
                expected = decoded[event['startSample']*4:event['endSample']*4]
                with wave.open(str(self.project/row['line_clip'])) as audio:
                    self.assertTrue(audio.readframes(audio.getnframes()) == expected)

    def test_a_right_second_try_is_not_questioned_again(self):
        row = dict(id='a', text='Hello!', heard='Yellow.', startSample=0, endSample=1600, wordsMatch=False, correlation=.5)
        for again, reasons, asked in ((False, ['transcript differs', 'low take correlation'], True), (True, ['low take correlation'], False)):
            line, = dialogue.flagged(dict(lines=[dict(row, paddedMatch=again)], inspect=['a']), 30)
            self.assertEqual(line['reasons'], reasons)
            clip = SimpleNamespace(path='movie.mp4', out=Path('/nowhere'), root=Path('/nowhere'))
            with patch.object(dialogue.listening, 'Clip', return_value=SimpleNamespace(seconds=1, sha256='line')):
                self.assertEqual('wording' in dialogue._questions(clip, line, False), asked)
        old = dict(row, paddedMatch=True, correlation=1)
        self.assertEqual(dialogue.flagged(dict(lines=[old], inspect=['a']), 30)[0]['reasons'], ['inspect'], 'an earlier record keeps its flags')

    def advice(self, part, row, page):
        """Listening adds findings, and its absence changes neither the page nor the exit code."""
        plain = page.read_bytes()
        report = part/'checks/audio-review.json'
        original = report.read_bytes()
        data = json.loads(original)
        self.assertEqual(self.run_cli('review', 14, '--overview', '--listen').returncode, 2)
        proc = self.run_cli('review', 14, '--speech', '--listen')
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn('Listening unavailable', proc.stdout)
        self.assertIn('what-context.wav', proc.stdout)

        path = part/'performance.json'
        take = self.project/'library/vo/cache/take.wav'
        take.parent.mkdir(parents=True)
        wavfile.write(take, 48000, (np.sin(np.arange(24000)/20)*30000).astype('<i2'))
        event = dict(row, path='library/vo/cache/take.wav', sha256=episode.sha(take))
        path.write_text(json.dumps([event]))
        data['lines'][0]['heard'] = 'What <dread>?'
        report.write_text(json.dumps(data))
        self.fake_codex(follow='no')
        proc, result = self.run_json('review', 14, '--speech', '--listen')
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual(result['listening'], 'advice')
        what, daddy = result['speech']
        self.assertEqual(what['findings'], ['"drop" is clearer in the locked take, check the trim and mix'])
        self.assertEqual(daddy['findings'], ['pauses sound natural'])

        path.write_text(json.dumps([dict(event, startSample=1600)]))
        self.fake_codex(follow='dread')
        _, result = self.run_json('review', 14, '--speech', '--listen')
        self.assertEqual(result['speech'][0]['findings'], ['sounds like "dread"'])
        self.assertEqual(len(result['speech'][0]['listening']), 1, 'a take from another edit is not compared')
        self.fake_codex(follow='yes', text='A break after little.')
        proc = self.run_cli('review', 14, '--line', 'song', '--listen')
        self.assertIn('requested • A break after little. • pauses sound natural • episodes/part14', proc.stdout)
        self.assertIn('asked=2 reused=2', proc.stdout, 'the same words and samples already had a pause answer')
        self.assertLessEqual(len(proc.stdout.splitlines()), 15)

        data['lines'][0].update(heard='', endSample=14000)
        report.write_text(json.dumps(data))
        self.fake_codex(drop='thread')
        proc = self.run_cli('review', 14, '--speech', '--listen')
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn('Listening unavailable • Codex answered in an unexpected form', proc.stdout)
        self.fake_codex(follow='no')
        _, result = self.run_json('review', 14, '--speech', '--listen')
        self.assertEqual(result['speech'][0]['findings'], ['no glitch heard'], 'an empty transcript still gets a listen')
        report.write_bytes(original)
        self.assertEqual(page.read_bytes(), plain)

    def film(self):
        """A one second film with a misheard line, a line with a long pause and one the checks have no doubt about."""
        part = episode.make_episode(self.project)
        path = part/'candidate.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=s=64x64:r=30:d=1',
                        '-f', 'lavfi', '-i', 'sine=sample_rate=48000:duration=1', '-ac', '2',
                        '-threads', '1', '-y', str(path)], check=True)
        sha = episode.sha(path)
        (part/'candidate.sha256').write_text(sha + '  episodes/part14/candidate.mp4\n')
        (part/'shots.json').write_text(json.dumps(dict(frames=30, shots=[dict(id='s', start=0, end=30)])))
        (part/'checks/checks.json').write_text(json.dumps(dict(sha256=sha, frames=30, shots=1,
            status='pass', failures=[], full_decode='pass')))
        report = part/'checks/audio-review.json'
        row = dict(id='what', text='What <drop>?', startSample=0, endSample=12000, wordsMatch=False)
        lines = [row, dict(row, id='daddy', internalQuietMs=480, wordsMatch=True),
                 dict(row, id='song', wordsMatch=True)]
        data = dict(sha256=sha, lines=lines, inspect=['what'])
        report.write_text(json.dumps(data))
        return part, path, sha, report, row, data

    def test_any_line_can_be_asked_about_and_the_answers_are_kept(self):
        part, _, sha, *_ = self.film()
        self.fake_codex(trouble='usageLimitExceeded')
        self.assertEqual(self.run_cli('review', 14, '--line', 'song', '--listen').returncode, 0)
        found = hearing.about(part, sha, ['what', 'song'])
        self.assertIn('song: nobody could listen, the ChatGPT usage limit', hearing.describe(found['rows'][0], sha))
        self.assertEqual(found['never'], ['what', 'song'])

        self.fake_codex(text='It sinks at the end.')
        proc = self.run_cli('review', 14, '--line', 'song,what', '--ask', 'Does it drift?')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertRegex(proc.stderr, r'^Sending \S+ s of sound and \d questions? to OpenAI')
        self.assertIn('requested • It sinks at the end.', proc.stdout)
        self.assertEqual(sum('Does it drift?' in row['prompt'] for row in self.codex_log('start')), 1,
                         'both lines hold the same samples here, so they are sent once')
        found = hearing.about(part, sha, ['what', 'daddy', 'song'])
        self.assertEqual([hearing.describe(row, sha) for row in found['rows']],
                         [f'{name}: "Does it drift?" It sinks at the end (new answer).' for name in ('what', 'song')])
        self.assertEqual(found['never'], ['daddy'])

        self.fake_codex(follow='yes', text='A gap after what.')
        self.run_cli('review', 14, '--speech', '--listen')
        found = hearing.about(part, sha, ['what', 'daddy', 'song'])
        self.assertIn('daddy: "This is one line', hearing.describe(found['rows'][-1], sha))
        self.assertEqual(found['never'], [])
        for wrong in (('--speech', '--ask', 'What?'), ('--line', ' , ', '--listen'), ('--line', 'song', '--ask', ' '),
                      ('--overview', '--ask', 'What?')):
            self.assertEqual(self.run_cli('review', 14, *wrong).returncode, 2, wrong)

    def test_answers_stay_while_the_sound_is_exactly_the_same(self):
        part, movie, *_ = self.film()
        self.fake_codex(text='It sinks at the end.')
        self.assertEqual(self.run_cli('review', 14, '--line', 'song', '--ask', 'Does it drift?').returncode, 0)

        def cut(name, *audio):
            path = part/name
            subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=red:s=64x64:r=30:d=1', *audio,
                            '-map', '0:v', '-map', '1:a', '-threads', '1', '-y', str(path)], check=True)
            sha = episode.sha(path)
            found = hearing.about(part, sha, ['what', 'song'], hearing.sound(path))
            return [hearing.describe(row, sha) for row in found['rows']], found['never']

        self.assertEqual(cut('picture.mp4', '-i', str(movie), '-c:a', 'copy'), ([
            'song: "Does it drift?" It sinks at the end (new answer, about an earlier cut with exactly this sound).'], ['what']))
        other = ['-f', 'lavfi', '-i', 'sine=sample_rate=48000:frequency=500:duration=1', '-ac', '2']
        self.assertEqual(cut('sound.mp4', *other), ([], ['what', 'song']))
        self.assertIsNone(hearing.sound(part/'performance.json'))

    def test_checked_audio_clips_and_guards(self):
        part, path, sha, report, row, data = self.film()
        _, plan = self.run_json('review', 14, '--speech', '--dry-run')
        page = self.project / plan['artifacts']['listening_page']
        self.assertFalse(page.exists())
        for _ in range(2):
            proc, result = self.run_json('review', 14, '--speech')
            self.assertEqual(proc.returncode, 0, proc.stdout)
            self.assertEqual([r['id'] for r in result['speech']], ['what', 'daddy'])
            self.assertIn('What &lt;drop&gt;?', page.read_text())
            self.assertEqual(page.stat().st_mode & 0o777, report.stat().st_mode & 0o777)
            for key, count in [('line_clip', 12000), ('context_clip', 36000)]:
                with wave.open(str(self.project/result['speech'][0][key])) as audio:
                    self.assertEqual(audio.getnframes(), count)
                    self.assertEqual(audio.getnchannels(), 2)
        self.assertEqual(self.run_cli('review', 14, '--line', 'song').returncode, 0)
        self.advice(part, row, page)
        page.write_text('reviewer notes')
        self.assertEqual(self.run_cli('review', 14, '--speech').returncode, 3)
        self.assertEqual(page.read_text(), 'reviewer notes')
        self.assertEqual(self.run_cli('review', 14, '--line', 'missing').returncode, 2)
        report.write_text(json.dumps(dict(data, sha256='0'*64)))
        self.assertEqual(self.run_cli('review', 14, '--speech').returncode, 3)
        row['id'] = '../escape'
        report.write_text(json.dumps(data))
        self.assertEqual(self.run_cli('review', 14, '--speech').returncode, 3)
        self.assertEqual(episode.sha(path), sha)
