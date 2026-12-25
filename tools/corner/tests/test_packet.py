"""The review packet states facts about one movie. Opinions stay in the notes, and warnings are never lost."""
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest

from common import TOOLS, stamped  # noqa: F401
from cornerctl import contracts, hearing, packet, verifyrun
from cornerctl.config import Layout

SHA, OLD = 'a'*64, 'b'*64
DATA = dict(
    packet=1, episode=26, title='Late Bus',
    candidate=dict(path='episodes/part26/candidate.mp4', sha256=SHA, bytes=9, frames=1530, seconds=51.0, shots=18, lines=14),
    evidence=dict(path='episodes/part26/checks/evidence-index.json', sha256='c'*64, verified='2026-12-24T09:00:00Z',
                  passed=['engine-check', 'test_cat'], skipped={'smoke': 'absent'},
                  own=dict(tests=['test_bus', 'test_cat'], rules=['preflight.py'], hooks=['crossings'])),
    measurements=dict(LUFS=-15.6, dBTP=-2.0, max_lag_samples=0, min_correlation=.9999),
    warnings=[dict(check='engine-check', message='shot wide holds still for 40 frames')],
    speech=[dict(id='burn', text='Feel the burn!', heard='Feel the bird.', reasons=['transcript differs'])],
    listening=dict(answers=['burn: sounds like "burn" (new answer).'], never=['okay', 'song']),
    comparison=dict(part=24, why='the nearest earlier release', passed_over=[],
                    difference=dict(LUFS=-.7, dBTP=0, max_lag_samples=0, min_correlation=.0001)),
    previous=dict(path='episodes/part26/versions/x.mp4', sha256=OLD, changed_frames=12, changed_shots=['wide'],
                  removed_tail=0, ranges=[[3, 15]], previous_frames=1530, audio_changed=True),
    coverage=dict(matched=[0, 15, 1529], held=[dict(shot='wide', start=40, end=90, why='nobody answers.')],
                  still=[dict(shot='wide', start=42, end=88, compared=[42, 87], sceneChange=.2)], subtitles=16, poses=8,
                  eyes=[dict(shot='wide', who='M', frames=40)], unwatched_eyes={'home': ['M', 'G']},
                  lips={'burn': 9}, unseen_faces={'street': 'Too far.'}, covered_lips=['okay'],
                  covered_eyes=['vent'], offscreen_lines=['ooh'],
                  sights=[dict(actor='G', at='M', frames=[12, 20], worst=5.2, limit=8)],
                  clearance=dict(frames=1530, floor='function', figures={'M': [[0, 1400], [1430, 1529]]},
                                 pairs=[dict(first='G hand', second='mug', on=[[12, 40]], allow=[.004, .004])],
                                 not_measured={'cat': 'see test_cat.py', 'dog': 'test_dog covers it.'})),
    history=dict(rounds=3, settled=[
        dict(first=1, last=2, cut='e'*64, commit='f'*40, movie=None, how='The pair is still checked and clear now.',
             what='frames 12-40: G hand and mug overlap 9.0 mm, worst at 27'),
        dict(first=3, last=3, cut='e'*64, commit='f'*40, movie=OLD, how='That check passes now.',
             what='engine-check: large_changes')]))


class PageTests(unittest.TestCase):
    def test_page_separates_facts_gaps_and_open_points(self):
        page = packet.render(DATA)
        parts = dict(part.split('\n', 1) for part in page.split('\n## ')[1:])
        self.assertIn(SHA, parts['The movie'])
        self.assertIn('1530 frames, 51.000 seconds', parts['The movie'])
        self.assertIn('Not run: smoke (absent)', parts['Checks'])
        self.assertIn('This film adds its own tests test_bus, test_cat, rule files preflight.py, '
                      'hooks in craft.py crossings.', parts['Checks'])
        self.assertIn('Beside Part 24, the nearest earlier release: loudness -0.7.', parts['Beside other cuts'])
        self.assertIn('12 frames differ in shots wide, the sound changed', parts['Beside other cuts'])
        self.assertIn('engine-check: shot wide holds still', parts['Still open'])
        self.assertIn('heard as "Feel the bird." (transcript differs)', parts['Lines to listen to'])
        self.assertIn('- burn: sounds like "burn" (new answer).\n', parts['What the listener said'])
        self.assertIn('Never asked about by name: okay, song.', parts['What the listener said'])
        self.assertIn('cannot judge stereo, acting or taste', parts['What the listener said'])
        looked = parts['What the checks looked at']
        self.assertIn('wide holds still on purpose from frame 40 to 90: nobody answers.\n', looked)
        self.assertIn('Still stretches compared with fresh renders, which are just as still: wide 42 to 88.', looked)
        self.assertIn('All 16 subtitles were read back from the movie on every one of their frames.', looked)
        self.assertIn('Eyes were measured in wide (M, 40 frames).', looked)
        self.assertIn('G looks at M, at most 5.2 degrees off with 8 allowed, on frames 12, 20.', looked)
        self.assertIn('ground from craft.floor: M (frames 0 to 1400, 1430 to 1529).', looked)
        self.assertIn('G hand and mug (frames 12 to 40, up to 4 mm allowed).', looked)
        gaps = parts['What they did not']
        for says in ('street: Too far.', 'Lips behind a subtitle, so not compared: okay.',
                     'Eyes behind a subtitle, so not measured: vent.', 'Spoken off screen, so no lips to compare: ooh.',
                     'cat was left out of the check of feet and seams: see test_cat.py. test_cat passed on this movie.',
                     'dog was left out of the check of feet and seams: test_dog covers it. test_dog did not run.',
                     'Nobody\'s eyes were measured in home, which shows M and G.',
                     'judgments. No check makes them', 'gaze and reach checks sample visible frames',
                     'A steady grip is sampled every 15 frames'):
            self.assertIn(says, gaps)
        earlier = parts['Found earlier and settled since']
        self.assertIn('On record: 3 rounds of checks.', earlier)
        self.assertIn('Rounds 1 to 2, commit fffffff: frames 12-40: G hand and mug overlap 9.0 mm, worst at 27. '
                      'The pair is still checked and clear now.', earlier)
        self.assertIn('Round 3, movie bbbbbbbbbbbb: engine-check: large_changes. That check passes now.', earlier)

    def test_page_says_so_when_there_is_nothing_to_compare(self):
        bare = dict(DATA['coverage'], sights=[], clearance=dict(DATA['coverage']['clearance'], pairs=[], floor=0.0))
        page = packet.render(DATA | dict(previous=None, warnings=[], speech=[], coverage=bare,
                                         listening=dict(answers=[], never=[]), comparison=dict(
            part=None, why='no released film has comparable measurements', passed_over=[]),
            history=dict(rounds=1, settled=[]), evidence=dict(DATA['evidence'], own=dict(tests=[], rules=[], hooks=[]))))
        for says in ('No released film to compare with', 'No earlier candidate was kept', 'left no warnings',
                     'nothing to question', 'No gaze samples were recorded', 'No pairs were checked',
                     'Nobody asked it about this movie.',
                     'ground at 0 m', 'adds no checks of its own', 'found anything that is gone now'):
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


class ListenerTests(NotesTests):
    test_notes_belong_to_the_movie_named_above_them = None

    def test_answers_reach_a_finished_packet_until_a_release_starts(self):
        movie = self.layout.candidate
        movie.write_bytes(b'movie')
        sha = contracts.sha(b'movie')
        lines = dict(sha256=sha, inspect=[], lines=[dict(id='hook'), dict(id='song')])
        (self.layout.checks/'audio-review.json').write_text(json.dumps(lines))
        packet.refresh(self.layout)
        self.assertFalse((self.layout.checks/packet.PAGE).exists(), 'no packet is invented before the checks have passed')
        (self.layout.checks/'evidence-index.json').write_text('{}')
        kept = DATA | dict(candidate=dict(DATA['candidate'], sha256=sha),
                           evidence=dict(DATA['evidence'], sha256=contracts.sha(b'{}')))
        for name, text in ((packet.DATA, json.dumps(kept)), (packet.PAGE, packet.render(kept))):
            (self.layout.checks/name).write_text(text)
        clip = SimpleNamespace(path=movie, start=1.5, end=3.0, sha256='d'*64)
        hearing.note(self.layout.next, [clip], line='song', error='no network')
        packet.refresh(self.layout)
        self.assertIn('- song: nobody could listen, no network.\nNever asked about by name: hook, song.', self.page())
        report = dict(question='Does it drift?', verdict='no', tally=dict(no=2),
                      answers=[dict(heard='no', order='A', reused=False, at='2026-12-24T09:00:00Z')])
        hearing.note(self.layout.next, [clip], [report], ['steady'], 'song')
        packet.refresh(self.layout)
        self.assertIn('- song: "Does it drift?" steady (new answer).\nNever asked about by name: hook.', self.page())
        unsure = dict(report, verdict='cannot tell', tally={'cannot tell': 2})
        hearing.note(self.layout.next, [clip], [report, unsure], ['steady', 'unsure'], 'hook')
        packet.refresh(self.layout)
        self.assertIn('- hook: steady, unsure (new answer, it left part of this open).\n\n## ', self.page())
        now = packet.saved(self.layout, sha)
        self.assertEqual({**now, 'listening': None}, {**json.loads(json.dumps(kept)), 'listening': None})
        (self.layout.checks/'release').mkdir()
        (self.layout.checks/'release/state.json').write_text('{}')
        before = self.page()
        self.assertFalse(hearing.note(self.layout.next, [clip], [report], ['changed'], 'song'))
        packet.refresh(self.layout)
        self.assertEqual(self.page(), before)

    def page(self):
        return (self.layout.checks/packet.PAGE).read_text()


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
