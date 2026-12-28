"""Shared lettering: nothing is cut off, signs fill their space and a panel never shows its words backwards."""
from contextlib import chdir
import sys
import unittest
from unittest.mock import MagicMock, patch

import numpy as np

from common import TOOLS, engine_context

CORNER = TOOLS.parents[1]/'corner'
sys.path.insert(0, str(CORNER/'engine'))
import lettering


class Recorder:
    def quad(self, corners, color, name, spec=0):
        self.corners, self.name, self.spec = np.array(corners, float), name, spec


class LetteringTests(unittest.TestCase):
    def setUp(self):
        folder = chdir(CORNER)
        folder.__enter__()
        self.addCleanup(folder.__exit__, None, None, None)

    @staticmethod
    def inked(page, paper):
        """The box around everything that isn't paper."""
        rows, columns = np.nonzero(np.abs(np.asarray(page.image, int) - paper).max(2) > 40)
        return columns.min(), rows.min(), columns.max() + 1, rows.max() + 1

    def test_text_lands_where_its_box_says_and_shrinks_to_a_width(self):
        for words, anchor, serif in (('SIGN IN', 'mm', False), ('10:47', 'lm', True), ('now', 'rm', False),
                                     ('two\nshort lines', 'mm', False), ('one\ntwo', 'lt', True)):
            page = lettering.Page(600, 300, 'ffffff')
            box = page.text(words, 300, 150, '000000', 60, anchor=anchor, serif=serif)
            air = (np.array(self.inked(page, 255)) - box)*[1, 1, -1, -1]      # a font keeps a little beside its letters
            self.assertTrue((air > -2).all() and (air < 10).all(), (words, air))
            self.assertAlmostEqual(300, {'l': box[0], 'm': (box[0]+box[2])/2, 'r': box[2]}[anchor[0]], delta=6, msg=words)
        page = lettering.Page(600, 300, 'ffffff')
        left, _, right, _ = page.text('a fairly long sentence', 300, 150, '000000', 90, width=280)
        self.assertTrue(250 < right-left <= 280, right-left)

    def test_what_would_be_cut_off_or_missing_is_refused(self):
        page = lettering.Page(300, 80)
        blank = page.image.tobytes()
        for says, ask in (('pixels off the page', lambda: page.text('SPERM BANK', 150, 40, '102030', 90)),
                          ('off the page', lambda: page.text('low', 150, 75, '102030', 40)),
                          ("no '\U0001f364'", lambda: page.text('shrimp \U0001f364', 150, 40, '102030', 20)),
                          ('does not fit into 20 pixels', lambda: page.text('a whole sentence', 150, 40, '102030', 20, width=20)),
                          ('does not fit into its box', lambda: page.fit('a whole sentence', (0, 0, 30, 20), '102030'))):
            with self.assertRaisesRegex(ValueError, says):
                ask()
        self.assertEqual(blank, page.image.tobytes(), 'a refused text leaves no marks')

    def test_a_sign_fills_its_space_inside_the_border(self):
        for words, width, height, serif in (('POLICE', 372, 102, False), ('47', 128, 118, False), ('FIRST NATIONAL', 1056, 188, True)):
            page = lettering.sign(words, width, height, 'ffffff', '000000', serif=serif)
            a, b, c, d = self.inked(page, 255)
            self.assertAlmostEqual(width/2, (a+c)/2, delta=1.5, msg=words)
            self.assertAlmostEqual(height/2, (b+d)/2, delta=1.5, msg=words)
            tight = max((c-a)/(width-.52*height), (d-b)/(height*.66)) if width >= height else 1
            self.assertTrue(.93 < tight < 1.02, (words, tight))
        framed = np.asarray(lettering.sign('POLICE', 372, 102, '253145', 'fff5cf', border='e6bf80').image)
        self.assertEqual((0x25, 0x31, 0x45), tuple(framed[0, 0]))
        self.assertEqual((0xe6, 0xbf, 0x80), tuple(framed[3, 186]))

    def test_a_phone_row_keeps_its_place_on_any_screen(self):
        rows = []
        for width in (680, 340):
            page = lettering.Page(width, 2*width, '000000')
            page.status('ffffff', '10:47')
            rows.append(np.array(self.inked(page, 0))/width)
        np.testing.assert_allclose(rows[0], rows[1], atol=.012)
        self.assertGreater(rows[0][0], .05)
        self.assertLess(rows[0][2], .95)
        page = lettering.Page(1360, 700, '000000')     # its height is given in pixels, like every other place
        page.status('ffffff', '10:47', y=300)
        _, top, _, bottom = self.inked(page, 0)
        self.assertTrue(265 < top < 300 < bottom < 335, (top, bottom))

    def test_grain_is_repeatable_and_keeps_the_color(self):
        page = lettering.Page(300, 200, '336699')
        a, b, c = page.grain(4), page.grain(4), page.grain(5)
        np.testing.assert_array_equal(a, b)
        self.assertFalse(np.array_equal(a, c))
        self.assertTrue(a.shape == (200, 300, 3) and 0 <= a.min() and a.max() <= 1)
        np.testing.assert_allclose(a.mean((0, 1)), [.2, .4, .6], rtol=.03)

    def test_the_simple_stage_stores_the_pictures_before_the_set_that_shows_them(self):
        with engine_context():
            import look
            from ensemble import men, studio
            from model import Mesh
        scope, order = MagicMock(), []
        scope.maps.side_effect = lambda library: order.append(sorted(library))
        scope.upload.side_effect = lambda packed: order.append('set')
        def bus_stop():
            m = Mesh()
            lettering.hang(m, 'bank', 2.6, .5, [0, 2, 0])
            return m
        with (patch.object(look, 'Look', return_value=scope), patch.object(men, 'upload'),
              patch.dict(sys.modules, play=MagicMock())):
            stage, *_ = studio.scene(bus_stop, maps=lambda: {'bank': lettering.sign('BANK', 300, 100, '372331', 'ffda8a').grain(1)})
            self.assertIs(scope, stage(360, 0))
            studio.scene(bus_stop)[0](360, 0)
        self.assertEqual([['bank'], 'set', 'set'], order)

    def test_a_panel_reads_from_the_side_it_faces(self):
        for back, toward, right in ((False, 1, 1), (True, -1, -1)):
            m = Recorder()
            lettering.hang(m, 'bank', 2.6, .5, [1, 2, 3], back=back, spec=31)
            first, second, third, _ = m.corners
            self.assertEqual(toward, np.sign(np.cross(second-first, third-second)[2]))
            self.assertAlmostEqual(2.6*right, second[0]-first[0], msg='the words start at the left of whoever reads them')
            np.testing.assert_allclose(m.corners.mean(0), [1, 2, 3])
            self.assertEqual(('bank', 31), (m.name, m.spec))


if __name__ == '__main__':
    unittest.main()
