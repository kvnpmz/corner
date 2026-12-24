"""The review packet states facts about one movie. Opinions stay in the notes, and warnings are never lost."""
from pathlib import Path
import tempfile
import unittest

from common import TOOLS, stamped  # noqa: F401
from cornerctl import contracts, packet, verifyrun
from cornerctl.config import Layout

SHA, OLD = 'a'*64, 'b'*64
DATA = dict(
    packet=1, episode=26, title='Late Bus',
    candidate=dict(path='episodes/part26/candidate.mp4', sha256=SHA, bytes=9, frames=1530, seconds=51.0, shots=18, lines=14),
    evidence=dict(path='episodes/part26/checks/evidence-index.json', sha256='c'*64, verified='2026-12-24T09:00:00Z',
                  passed=['engine-check'], skipped={'smoke': 'absent'}, own=['test_bus']),
    measurements=dict(LUFS=-15.6, dBTP=-2.0, max_lag_samples=0, min_correlation=.9999),
    warnings=[dict(check='engine-check', message='shot wide holds still for 40 frames')],
    speech=[dict(id='burn', text='Feel the burn!', heard='Feel the bird.', reasons=['transcript differs'])],
    comparison=dict(part=24, why='the nearest earlier release', passed_over=[],
                    difference=dict(LUFS=-.7, dBTP=0, max_lag_samples=0, min_correlation=.0001)),
    previous=dict(path='episodes/part26/versions/x.mp4', sha256=OLD, changed_frames=12, changed_shots=['wide'],
                  removed_tail=0, ranges=[[3, 15]], previous_frames=1530, audio_changed=True),
    coverage=dict(matched=[0, 15, 1529], held=[dict(shot='wide', start=40, end=90, why='nobody answers.')],
                  still=[dict(shot='wide', start=42, end=88, compared=[42, 87], sceneChange=.2)], subtitles=16, poses=8,
                  eyes={'wide': 40}, lips={'burn': 9}, unseen_faces={'street': 'Too far.'}, covered_lips=['okay'],
                  covered_eyes=['vent'], offscreen_lines=['ooh'], sight_targets=0,
                  clearance=dict(frames=1530, pairs=60, figures={'M': 1500}, not_measured={'cat': 'test_cat.py'})))


class PageTests(unittest.TestCase):
    def test_page_separates_facts_gaps_and_open_points(self):
        page = packet.render(DATA)
        parts = dict(part.split('\n', 1) for part in page.split('\n## ')[1:])
        self.assertIn(SHA, parts['The movie'])
        self.assertIn('1530 frames, 51.000 seconds', parts['The movie'])
        self.assertIn('Not run: smoke (absent)', parts['Checks'])
        self.assertIn('own tests: test_bus', parts['Checks'])
        self.assertIn('Beside Part 24, the nearest earlier release: loudness -0.7.', parts['Beside other cuts'])
        self.assertIn('12 frames differ in shots wide, the sound changed', parts['Beside other cuts'])
        self.assertIn('engine-check: shot wide holds still', parts['Still open'])
        self.assertIn('heard as "Feel the bird." (transcript differs)', parts['Lines to listen to'])
        looked = parts['What the checks looked at']
        self.assertIn('wide holds still on purpose from frame 40 to 90: nobody answers.\n', looked)
        self.assertIn('Still stretches compared with fresh renders, which are just as still: wide 42 to 88.', looked)
        self.assertIn('All 16 subtitles were read back from the movie on every one of their frames.', looked)
        gaps = parts['What they did not']
        for says in ('street: Too far.', 'Lips behind a subtitle, so not compared: okay.',
                     'Eyes behind a subtitle, so not measured: vent.', 'Spoken off screen, so no lips to compare: ooh.',
 'cat was left out of the clipping check: test_cat.py', 'No sight targets',
                     'judgments. No check makes them'):
            self.assertIn(says, gaps)

    def test_page_says_so_when_there_is_nothing_to_compare(self):
        page = packet.render(DATA | dict(previous=None, warnings=[], speech=[], comparison=dict(
            part=None, why='no released film has comparable measurements', passed_over=[])))
        for says in ('No released film to compare with', 'No earlier candidate was kept', 'left no warnings',
                     'nothing to question'):
            self.assertIn(says, page)


class NotesTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        contracts.select(root, 26)
        self.addCleanup(contracts.select, root, None)
        stamped(root, 26)
        self.layout = Layout(root)
        self.layout.checks.mkdir()
        self.path = self.layout.checks/packet.NOTES

    def test_notes_belong_to_the_movie_named_above_them(self):
        self.path.write_text('Loose thoughts from the workprint')
        packet.open_notes(self.layout, OLD)
        with self.path.open('a') as out:
            out.write('Too slow in the middle.\n')
        packet.open_notes(self.layout, SHA)
        packet.open_notes(self.layout, SHA)
        self.assertEqual(1, self.path.read_text().count(packet.HEADING + SHA))
        self.assertEqual('Too slow in the middle.', packet.notes(self.layout, OLD))
        self.assertEqual('', packet.notes(self.layout, SHA))
        with self.path.open('a') as out:
            out.write('Better.\n')
        self.assertEqual('Better.', packet.notes(self.layout, SHA))
        self.assertTrue(self.path.read_text().startswith('Loose thoughts from the workprint\n\n## Candidate '))


class WarningTests(unittest.TestCase):
    def test_a_reused_check_keeps_the_warning_it_gave_when_it_ran(self):
        said = [dict(level='warn', message='new'), dict(level='fail', message='broken')]
        report = dict(steps=[dict(name='engine-check', reused=True), dict(name='preflight', findings=said), dict(name='x')])
        prior = dict(warnings=[dict(check='engine-check', message='old'), dict(check='preflight', message='stale')])
        self.assertEqual([dict(check='engine-check', message='old'), dict(check='preflight', message='new')],
                         verifyrun.concerns(report, prior))
        self.assertEqual([dict(check='preflight', message='new')], verifyrun.concerns(report, None))


if __name__ == '__main__':
    unittest.main()
