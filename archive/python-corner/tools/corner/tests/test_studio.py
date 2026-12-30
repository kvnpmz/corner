"""The ready-made stage: what it hands to the renderer and what its pictures show. They are small, a second each."""
from contextlib import chdir
import sys
import types
import unittest
from unittest.mock import patch

import numpy as np

from common import TOOLS

CORNER = TOOLS.parents[1]/'corner'
sys.path[:0] = [str(CORNER/'engine'), str(CORNER)]
import business
import look
import pink_coupe as coupe
from ensemble import men, studio
from model import Mesh, ry

FRONT = [0, 1.3, 6.5], [0, .7, 0], 40
ABOVE = [0, 11, .01], [0, 0, 0], 50


def yard():
    """A grey floor and a wall behind it, both without a material number."""
    m = Mesh()
    m.quad([[-9, 0, 9], [9, 0, 9], [9, 0, -9], [-9, 0, -9]], '808080', 'flat')
    m.quad([[-9, 0, -9], [9, 0, -9], [9, 9, -9], [-9, 9, -9]], '808080', 'flat')
    return m


def film(*sets, people=(), camera=FRONT):
    """Just enough of a film: four frames in each set, with everybody a ball of the same white."""
    play = types.ModuleType('play')
    play.shots = [dict(id=name, set=name, visible=list(people)) for name in sets]
    play.cut = [shot for shot in play.shots for _ in range(4)]
    play.lenses, play.HERE = [camera]*len(play.cut), CORNER
    play.cast = {k: types.SimpleNamespace(bind={}) for k in ('R', *people)}
    points = 'foot.L', 'foot.R', 'root'

    def person(k, f, batch_type):
        m = batch_type()
        m.ball([0, 1, 0], .3, 'ffffff', 'flat')
        return dict(S=np.array([0, 1.4, 0]), talk=.5, sit=0, P=dict.fromkeys(points, np.zeros(3)), R=dict.fromkeys(points, np.eye(3))), m
    play.person = person
    return play


class StageTests(unittest.TestCase):
    def setUp(self):
        for part in (chdir(CORNER), patch.object(business, 'draw', lambda mesh, f: mesh)):
            part.__enter__()
            self.addCleanup(part.__exit__, None, None, None)

    def shoot(self, play, *frames, **scene):
        """Real pictures of these frames as numbers from 0 to 1."""
        with patch.dict(sys.modules, play=play):
            stage, prepare, draw = studio.scene(**scene)
            scope = stage(90, 4)
            self.addCleanup(scope.ctx.release)
            self.assertIs(scope, play.scope)
            return [draw(f, prepare(f))/255 for f in frames]

    def test_every_set_has_its_own_light_and_day_is_the_default(self):
        day, night = self.shoot(film('road', 'cellar'), 0, 4, sets=dict(road=yard, cellar=yard), light=dict(cellar='night'))
        floor = np.s_[130:, :]
        self.assertGreater(day[floor].mean(), 1.2*night[floor].mean())
        for picture, warm in ((day, True), (night, False)):
            red, _, blue = picture[floor].mean((0, 1))
            self.assertEqual(warm, red > blue)
        own, = self.shoot(film('road'), 0, sets=yard, light=dict(studio.LIGHTS['day'], cool=(0, 0, 0), warm=(0, 0, 0), haze=(0, 0, 0, 0)))
        self.assertLess(own[floor].mean(), .12, 'a changed copy of a light counts')

    def test_whatever_is_in_the_car_shows_through_its_windows(self):
        def ball(mesh, f):
            mesh.ball([0, 1.0, .1], .16, '00ff00', 'flat', spec=-1)
        def green(car):
            picture, = self.shoot(film('road'), 0, sets=yard, car=car, moving=ball)
            return int((picture[..., 1] > picture[..., 0] + .2).sum())
        clear, none, solid = green(True), green(dict(glass=False)), green(dict(glass=.01))
        self.assertGreater(clear, 20)
        self.assertGreater(none, 20)
        self.assertEqual(0, solid)

    def test_the_readback_goes_to_the_last_of_the_two_pictures(self):
        play = film('road')
        with patch.dict(sys.modules, play=play):
            stage, prepare, draw = studio.scene(yard, car=True)
            scope = stage(90, 4)
            self.addCleanup(scope.ctx.release)
            picture, buffer = draw(0, prepare(0)), scope.ctx.buffer(reserve=90*160*4)
            self.assertIsNone(draw(0, prepare(0), readback=buffer))
        np.testing.assert_array_equal(picture, np.frombuffer(buffer.read(), np.uint8).reshape(160, 90, 4)[::-1, :, :3])

    def test_the_windows_are_only_worked_out_while_the_car_can_be_in_the_picture(self):
        garage, rng, seen = types.SimpleNamespace(), np.random.default_rng(5), []
        for _ in range(300):
            controls = coupe.Controls(door_left=rng.uniform(0, 80), door_right=rng.uniform(0, 80), boot_angle=rng.uniform(0, 60))
            garage.pos = rng.uniform([-3, 0, -3], [3, .2, 3])
            points = np.concatenate([v[::50, :3] for v in coupe.make(controls).pack().values()]) + garage.pos
            eye, lens = rng.uniform([-9, .2, -9], [9, 4, 9]), rng.uniform(15, 80)
            aim = eye + rng.normal(size=3)*[1, .3, 1]
            matrix, _ = look.view(eye, aim, lens, 9/16)
            x, y, _, w = matrix @ np.c_[points, np.ones(len(points))].T
            inside = ((abs(x) < w) & (abs(y) < w)).any()
            near = studio.Garage.in_sight(garage, (eye, aim, lens))
            self.assertTrue(near or not inside, (eye, aim, lens, garage.pos))
            seen.append((inside, near))
        inside, near = np.array(seen).T
        self.assertGreater((~near).sum(), .7*(~inside).sum(), 'and it saves the work most of the time')

    def test_the_shadow_turns_and_moves_with_the_car(self):
        for pos, turn in (((0, 0, 0), 0), ((-.3, 0, -1.5), 90)):
            place = dict(pos=pos, rot=ry(turn), glass=False)
            soft, bare = (self.shoot(film('road', camera=ABOVE), 0, sets=yard, car=dict(place, shadow=s))[0].mean(2) for s in (.74, 0))
            rows, columns = np.nonzero(bare - soft > .04)
            tall, wide = np.ptp(rows), np.ptp(columns)
            self.assertTrue(tall > 1.25*wide if turn == 0 else wide > 1.25*tall, (turn, tall, wide))
            metre = 160/(2*11*np.tan(np.radians(25)))
            np.testing.assert_allclose([(columns.min()+columns.max())/2, (rows.min()+rows.max())/2],
                                       [45+metre*pos[0], 80+metre*pos[2]], atol=2.5)

    def test_the_car_goes_to_the_card_again_only_when_something_about_it_changes(self):
        places = [dict(pos=(0, 0, .1*max(0, f-1)), glass=False) for f in range(4)]
        with patch.object(coupe, 'layers', side_effect=coupe.layers) as built:
            self.shoot(film('road'), 0, 1, 2, 3, sets=yard, car=places.__getitem__)
        self.assertEqual(3, built.call_count)
        with patch.object(coupe, 'layers') as built:
            self.shoot(film('road', 'cellar'), 0, sets=dict(road=yard, cellar=yard), car=dict(cellar=True))
        built.assert_not_called()

    def test_the_films_own_paint_adds_to_the_ready_made_one(self):
        paint = '''uniform float glow;
            int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) {
                if(id==60) { c=vec3(glow,0.,0.); return -1; }
                return stagePaint(id,c,n,v,loc);
            }'''
        def sign(mesh, f):
            mesh.box([0, 1, 0], [1, 1, .1], 'ffffff', 'flat', spec=60)
        plain, = self.shoot(film('road'), 0, sets=yard)
        dark, lit = self.shoot(film('road'), 0, 1, sets=yard, moving=sign, paint=paint, values=lambda f: dict(glow=float(f)))
        middle = np.s_[70:76, 42:48]
        self.assertGreater(lit[middle][..., 0].mean(), dark[middle][..., 0].mean() + .4)
        np.testing.assert_allclose(plain[150:, :8], dark[150:, :8], atol=.03)

    def test_people_bring_their_light_and_shadows(self):
        play = film('road', people=('M', 'G', 'T'))
        with patch.dict(sys.modules, play=play):
            _, prepare, _ = studio.scene(yard, extra=lambda f: [studio.shadow([0, .7, 0], (.1, .1))])
            first, *people = prepare(0)
            _, prepare, _ = studio.scene(yard, shadows=False)
            bare, *_ = prepare(0)
        self.assertEqual([0, 1, 3], [layer['uniforms']['artist'] for layer in people], 'R is 2, also while he is out of the picture')
        self.assertEqual({(2, .5)}, {(layer['uniforms']['cabin'], layer['uniforms']['speech']) for layer in people})
        self.assertEqual((7, 0), (first['uniforms']['shadeCount'], bare['uniforms']['shadeCount']), 'two for the shoes of each and the one for the table')

    def test_surfaces_with_a_number_keep_it(self):
        m = yard()
        m.box([0, 1, 0], [1, 1, 1], 'ffffff', 'flat', spec=34)
        numbers = studio.plain(m, 30)['flat'][:, 11]
        self.assertEqual({30: 12, 34: 36}, {int(k): int(n) for k, n in zip(*np.unique(numbers, return_counts=True))})
        fixed = {'flat': yard().pack()['flat']}
        fixed['flat'].flags.writeable = False
        studio.plain(fixed, 30)
        self.assertEqual({0}, set(fixed['flat'][:, 11]), 'a set that is kept elsewhere stays as it was')

    def test_a_slip_says_what_to_do(self):
        for wrong, advice in (('noon', 'choose a light from day, street, evening, night, inside, not noon'), (dict(cellar='night'), 'no set for cellar')):
            with patch.dict(sys.modules, play=film('road')), self.assertRaisesRegex(ValueError, advice):
                studio.scene(dict(road=yard), light=wrong)
        with self.assertRaisesRegex(ValueError, 'cellar.*road'):
            self.shoot(film('road', 'cellar'), sets=dict(road=yard))
        with self.assertRaisesRegex(TypeError, 'position'):
            self.shoot(film('road'), 0, sets=yard, car=dict(position=(0, 0, 0)))


if __name__ == '__main__':
    unittest.main()
