"""Speech flags are listening aids. Keep the decode, evidence and approvals independent."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import unittest
import wave

import numpy as np
from scipy.io import wavfile

from common import CornerTestCase, TOOLS, engine_context
from cornerctl import hearing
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
