"""Choosing frames, laying out sheets and measuring a scene. The scene here is a small stand-in, not a film."""
import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from PIL import Image
from scipy.io import wavfile

from common import CornerTestCase, TOOLS, engine_context
from cornerctl import looks, measure
from cornerctl.errors import UsageError

sys.path.insert(0, str(TOOLS.parents[1]/'corner/engine'))
with engine_context():
    import directed
    import mesh_checks
    import production
    import screening
    import soundstage


class SheetTests(unittest.TestCase):
    def test_frames_ranges_and_names_mix(self):
        shots = dict(hook=(0, 11), table=(11, 30))
        for spec, frames in (('4', [4]), ('9,2,2', [2, 9]), ('3:22:6', [3, 9, 15, 21]), ('table', [11, 20, 29]),
                             ('hook, 28:30,7', [0, 5, 7, 10, 28, 29])):
            self.assertEqual(looks.choose(spec, 30, shots), frames, spec)
        for spec in ('30', '-1', '3:0', '0:31', '0:5:0', '1:2:3:4', 'nobody', '', '1,,2'):
            with self.assertRaises(UsageError, msg=spec):
                looks.choose(spec, 30, shots)

    def test_every_sheet_fits_the_box_and_uses_it(self):
        for wide, box in ((False, looks.BOX), (True, looks.WIDE)):
            for shape in ((720, 1280), (360, 640), (240, 240), (400, 90)):
                for count in range(1, looks.MOST + 1):
                    columns, (width, height) = looks.layout(count, *shape, wide)
                    rows = -(-count // columns)
                    self.assertTrue(columns*width <= box[0] and rows*height <= box[1], (count, shape))
                    self.assertAlmostEqual(width/height, shape[0]/shape[1], delta=.05)
                    self.assertTrue(width == 2*shape[0] or shape == looks.BOX and width == 720
                                    or columns*width > .8*box[0] or rows*height > .8*box[1], (count, shape, width))
        self.assertEqual([looks.layout(n, 720, 1280)[0] for n in (1, 2, 4, 5, 9, 10, 16)], [1, 2, 2, 3, 3, 4, 4])

    def test_each_picture_lands_in_its_own_cell(self):
        asked = []

        def draw(frames, size):
            asked.append(size)
            return [Image.new('RGB', size, (f, 0, 200)) for f in frames]

        png, size = looks.sheet(draw, [10, 60, 110, 160, 210], ['a', 'b', 'c', 'd', 'e'], (720, 1280))
        sheet = Image.open(io.BytesIO(png))
        self.assertEqual((sheet.size, size, asked), ((724, 854), (724, 854), [(240, 426)]))
        self.assertEqual([sheet.getpixel((120 + 242*(i % 3), 300 + 428*(i//3)))[0] for i in range(5)], [10, 60, 110, 160, 210])
        self.assertEqual(looks.region('10,20,30,40', 720, 1280), (10, 20, 30, 40))
        for bad in ('1,2,3', 'a,b,c,d', '700,0,30,30', '-1,0,5,5', '0,0,0,9'):
            with self.assertRaises(UsageError, msg=bad):
                looks.region(bad, 720, 1280)


class SceneTests(unittest.TestCase):
    """G looks at M, M looks far past G, and G's mouth leaves the picture while speaking."""

    def setUp(self):
        shots = [dict(id='near', start=0, end=10, visible=['G', 'M']), dict(id='far', start=10, end=20, visible=['M'])]
        self.play = SimpleNamespace(N=20, shots=shots, cut=[s for s in shots for _ in range(10)], beats={},
                                    lenses=[(np.array([0., 1., 3.]), np.array([0., 1., 0.]), 40.)]*20,
                                    events=[dict(id='hook', speaker='G', start=2, end=8)],
                                    pose=lambda k, f: dict(k=k, gun=(np.array([.1, 1., 0.]), np.eye(3))))
        self.track = SimpleNamespace(cues=[])
        self.craft = SimpleNamespace(landmarks=self.face, SIGHTS=[('G', 'M', range(4), 10), ('M', 'G', [0, 5, 9], 20)])
        self.enterContext(patch.dict(sys.modules, craft=self.craft))
        self.enterContext(patch.object(measure, 'scene', lambda: (self.play, self.track, True)))

    def face(self, k, f, pose):
        x = -.3 if k == 'G' else .3
        out = 5. if k == 'G' and 4 <= f < 6 else 0.
        return dict(centre=np.array([x, 1., 0.]), ray=np.array([1., 0., 0.]), eyes=[np.array([x, 1.02, 0.])]*2,
                    mouth=np.array([x, .95 - out, 0.]), blink=0., talk=0.)

    def test_where_gives_metres_pixels_and_gaze(self):
        rows = measure.where('0,12', at=['0,1,0', '9,1,0'])['rows']
        self.assertEqual([(r['frame'], r.get('actor') or r['point']) for r in rows],
                         [(0, 'G'), (0, 'M'), (0, '@1'), (0, '@2'), (12, 'M'), (12, '@1'), (12, '@2')])
        g, m, middle, off = rows[:4]
        self.assertEqual((g['eyes'], g['looks']['M'], m['looks']['G']), ([-.3, 1., 0.], 0., 180.))
        self.assertEqual((middle['px'], off['px']), ([360, 640], None))
        self.assertLess(g['px'][0], 360)
        self.assertEqual(g['carries']['gun']['at'], [.1, 1., 0.])
        self.assertEqual([r['actor'] for r in measure.where('12', who=['G'])['rows']], ['G'])

    def test_a_trial_names_every_problem_and_only_on_the_frames_asked_for(self):
        hit = dict(kind='sole', frame=3, first='M', second='', value=-.02)
        surveyed = dict(problems=[hit], pairs=4, frames=20)
        asked = []

        def survey(play, frames=None):
            asked.append(frames)
            return surveyed, ['nobody measures F']

        self.craft.check = lambda play: (_ for _ in ()).throw(AssertionError('the cup floats'))
        with patch.object(production, 'survey', survey), redirect_stdout(io.StringIO()):
            answer = measure.trial()
            self.assertEqual(measure.trial('12:20')['failed'][1:], [f"clearance: {mesh_checks.cases(surveyed)[0]['text']}"])
        self.assertEqual(asked, [None, list(range(12, 20))])
        story, faces, sight, clearance = answer['failed']
        self.assertIn('the cup floats', story)
        self.assertEqual(faces, "faces: near: G's mouth in hook outside the picture on frames 4 to 5")
        self.assertEqual(sight, 'eyelines: M looks past G on frames 0 to 9, worst 180.0 degrees at 0, limit 20')
        self.assertIn('M shoes and floor', clearance)
        self.assertEqual(answer['advice'], ['nobody measures F'])
        self.assertIn('automatic gaze, reach and steady grips are sampled', answer['checked'])

    def test_levels_compare_speech_with_everything_under_it(self):
        folder = Path(self.enterContext(TemporaryDirectory()))
        tone = np.sin(np.arange(20*1600)/20)[:, None]*np.ones((1, 2))
        stems = dict(dialogue=.2*tone, atmosphere=0*tone, foley=0*tone, music=.02*tone, premix=.22*tone)
        for name, x in stems.items():
            wavfile.write(folder/f'{name}.wav', 48000, x.astype('f'))
        with patch.object(soundstage, 'AUDIO', folder), patch.object(directed, 'prepared', side_effect=ValueError('stale')):
            rows = measure.levels()['rows'] + measure.levels('near,3:9')['rows']
            with self.assertRaisesRegex(UsageError, 'START:END'):
                measure.levels('nobody')
        self.assertEqual([(r['name'], r['start'], r['end']) for r in rows], [('hook', 2, 8), ('near', 0, 10), ('3:9', 3, 9)])
        self.assertAlmostEqual(rows[0]['leads'], 20, delta=.2)
        self.assertAlmostEqual(rows[0]['peak'], -13.2, delta=.2)


class DirectViews(CornerTestCase):
    def test_flags_belong_to_their_verb(self):
        self.install_fake_build(14)
        for words in (('rehearse',), ('where',), ('where', '1', '--wide'), ('trial', '--on', 'M'), ('levels', '../x'),
                      ('check', '--crop', '0,0,9,9')):
            self.assertEqual(self.run_cli('direct', 14, *words).returncode, 2, words)


if __name__ == '__main__':
    unittest.main()
