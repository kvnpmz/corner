"""The virtual crew: looks, moods, idles, hands, props, walks and word times, on small scenes played without a GPU."""
import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

PROJECT = Path(__file__).resolve().parents[3] / "corner"
sys.path[:0] = [str(PROJECT / "engine"), str(PROJECT), str(PROJECT.parent / "tools/corner")]
from common import CornerTestCase, engine_context
from cornerctl import measure, previews
from cornerctl.commands import direct

with engine_context():
    import acting
    import business
    import directed
    import directions
    import ensemble
    import footsteps
    import footwork
    import gestures
    import mesh_checks
    import model
    import registry
    import screening
    import sound
    import voicebank
    import words
from directions import COLUMNS, animate, resolve_scene
from ensemble import gus, hands, marv, women
from model import Mesh

MODULES = dict(M=marv, G=gus, C=women, F=women)
TABLE = {"table": [0, 0, 1.4, 0.9, 0.75]}
CUP = {"at": [0, 0.75, -0.1], "solid": {"cylinder": [0.04, 0.1]}, "spots": {"rim": [0, 0.1, 0]}}
SEATED = {"M": {"sit": [0, -0.75, 0]}, "C": {"sit": [0, 0.75, 180]}}
STANDING = {"M": {"stand": [0, 0, 0]}}


def scene(actors, actions=(), end=150, **more):
    shots = [dict(id="all", at=0, camera="one", visible=list(actors))]
    return dict(dict(version=1, end=end, actors=actors, cameras={"one": [0, 1.4, 3, 0, 1, 0, 40]}, shots=shots,
                     actions=list(actions)), **more)


class Film(SimpleNamespace):
    """What an episode's play module offers, compiled from a scene."""

    def __init__(self, cues, events=(), voices=None, base=None, prop=None):
        events = [dict(text="", startSample=e["start"] * 1600, **e) for e in events]
        plan = resolve_scene(cues, events)
        board, beats, _ = plan
        art = {k: np.zeros((board["frames"], 4)) for k in cues["actors"]}
        for k, voice in (voices or {}).items():
            art[k][:, 0] = voice
        tracks = animate(cues, events, plan, art, base=base, prop=prop, arrays=True)["actors"]
        lens = {k: (np.array(v[:3]), np.array(v[3:6]), v[6]) for k, v in cues["cameras"].items()}
        super().__init__(B=board, N=board["frames"], beats=beats, events=events, shots=board["shots"], tracks=tracks,
                         lenses=[lens[s["camera"]] for s in board["shots"] for _ in range(s["duration"])],
                         cut=[s for s in board["shots"] for _ in range(s["duration"])],
                         blocking=SimpleNamespace(**(dict(prop=prop) if prop else {})), staging=SimpleNamespace())

    def row(self, k, f):
        return self.tracks[k][f]

    def column(self, k, name):
        return self.tracks[k][:, COLUMNS.index(name)]

    def pose(self, k, f):
        return registry.lookup(k).pose(self.row(k, f), f)

    def person(self, k, f):
        pose, mesh, module = self.pose(k, f), Mesh(), registry.lookup(k)
        module.build(mesh, self.cast[k], pose)
        module.dress(mesh, self.cast[k], pose)
        return pose, mesh


class CrewTests(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(registry._registered, {k: ensemble.Staged(k, m) for k, m in MODULES.items()}, clear=True))

    def play(self, cues, **more):
        film = Film(cues, **more)
        self.enterContext(patch.dict(sys.modules, play=film, blocking=film.blocking, staging=film.staging))
        return film

    def refuse(self, pattern, cues, **more):
        with self.assertRaisesRegex(ValueError, pattern):
            Film(cues, **more)

    def misses(self, film, actor, target, frames):
        """Degrees between where the drawn eyes point and their target."""
        out = []
        for f in frames:
            p = film.pose(actor, f)
            if isinstance(target, str):
                q = film.pose(target, f)
                goal = q["H"] + q["R"]["head"] @ acting.EYES
            else:
                goal = target
            way = goal - p["H"] - p["R"]["head"] @ acting.EYES
            ray = p["R"]["head"] @ acting.direction(np.array([p["gaze"]]), np.array([p["look"]]))[0]
            out.append(np.degrees(np.arccos(np.clip(ray @ way / np.linalg.norm(way), -1, 1))))
        return np.array(out)


class Looks(CrewTests):
    def test_eyes_reach_the_target_first_and_stay_on_it_through_a_nod(self):
        cues = [["see", "M", "look", 20, {"to": "C"}], ["yes", "M", "nod", 60, {"strength": 2}],
                ["cup", "C", "look", 40, {"to": "cup.rim"}], ["back", "C", "look", 90, {"to": "M"}]]
        film = self.play(scene(SEATED, cues, surfaces=TABLE, props={"cup": CUP}))
        self.assertLess(self.misses(film, "M", "C", range(22, 150, 8)).max(), 0.6)
        self.assertLess(self.misses(film, "C", np.array([0, 0.85, -0.1]), range(60, 84, 6)).max(), 0.6)
        self.assertLess(self.misses(film, "C", "M", range(94, 150, 8)).max(), 0.6)
        turned = scene({"M": {"stand": [0, 0, 0]}}, [["side", "M", "look", 40, {"to": [3, 1.6, 3]}]])
        film = self.play(turned)
        eyes, head = film.column("M", "gazeX"), film.column("M", "yaw")
        self.assertGreater(eyes[40], 15)
        self.assertLess(head[40], 5)
        self.assertGreater(head[70], 25)
        self.assertLess(eyes[70], 20)

    def test_the_eyeline_check_measures_every_look(self):
        cues = [["see", "M", "look", 10, {"to": "C"}], ["cup", "C", "look", 10, {"to": "cup.rim"}],
                ["sign", "M", "look", 80, {"to": "sign"}], ["off", "C", "look", 80, {"to": "M", "miss": [30, 0]}]]
        film = self.play(scene(SEATED, cues, surfaces=TABLE, props={"cup": CUP}, marks={"sign": [1, 1.5, 1]}))

        def landmarks(k, f, p):
            ray = p["R"]["head"] @ acting.direction(np.array([p["gaze"]]), np.array([p["look"]]))[0]
            return dict(centre=p["H"] + p["R"]["head"] @ acting.EYES, ray=ray)
        craft = SimpleNamespace(landmarks=landmarks, SIGHTS=[("M", [0, 0, -9], [5], 1)])
        rows = list(screening.aims(film, craft, screening.faces(film, craft)))
        self.assertEqual({(r["actor"], str(r["at"])) for r in rows}, {("M", "C"), ("C", "cup.rim"), ("M", "sign"), ("M", "a fixed point")})
        self.assertGreater(rows[0]["angle"], 90)
        self.assertLess(max(r["angle"] for r in rows[1:]), 1)
        craft.HIDDEN = {"all": "Seen through her own eyes"}
        self.assertEqual([r["at"] for r in screening.aims(film, craft, screening.faces(film, craft))], ["a fixed point"])
        del craft.HIDDEN
        film.lenses = [(np.array([0, 1, 1.5]), np.array([0, 0.4, 0]), 30)] * film.N
        self.assertEqual([r["at"] for r in screening.aims(film, craft, screening.faces(film, craft))], ["a fixed point"])

    def test_a_miss_a_cheat_and_the_way_back_are_kept(self):
        target = [2, 1.55, 2]
        film = self.play(scene(STANDING, [["see", "M", "look", 10, {"to": target, "miss": [12, 0], "until": 80}]]))
        self.assertAlmostEqual(self.misses(film, "M", np.array(target), [60])[0], 12, delta=0.6)
        self.assertLess(abs(film.column("M", "gazeX")[130]) + abs(film.column("M", "yaw")[130]), 1e-6)
        film = self.play(scene(STANDING, [["see", "M", "look", 10, {"to": target, "cheat": 20}]]))
        self.assertAlmostEqual(self.misses(film, "M", np.array(target), [60])[0], 20, delta=0.6)
        self.assertEqual([(a, to, limit) for a, to, _, limit in acting.sights(film)], [("M", target, 28.0)])

    def test_a_look_that_ends_gives_back_the_one_before_as_it_was(self):
        film = Film(scene(STANDING, [["aside", "M", "look", 20, {"to": [3, 1.6, 3], "manner": "sidelong"}],
                                     ["door", "M", "look", 70, {"to": [-3, 1.6, 3], "until": 100}]]))
        for name in ("yaw", "by", "gazeX"):
            column = film.column("M", name)
            self.assertAlmostEqual(column[149], column[60], delta=0.01, msg=name)

    def test_a_person_is_left_alone_before_the_first_look_and_after_the_last(self):
        def base(k, f, events, speech):
            return {"yaw": 7.3 * np.sin(f / 9), "gazeX": 3.1 * np.cos(f / 7)}
        actors, cue = {"M": STANDING["M"]}, ["see", "M", "look", 60, {"to": [3, 1.6, 3], "until": 90}]
        film, plain = Film(scene(actors, [cue], end=200), base=base), Film(scene(actors, end=200), base=base)
        for part in (slice(0, 56), slice(120, 200)):
            np.testing.assert_array_equal(film.tracks["M"][part], plain.tracks["M"][part])
        self.assertGreater(abs(film.column("M", "yaw")[112] - plain.column("M", "yaw")[112]), 0)

    def test_moving_one_cue_moves_that_cue_alone(self):
        def rows(at):
            return Film(scene(SEATED, [["see", "M", "look", at, {"to": [1, 1, 0]}], ["warm", "M", "feel", 30, {"mood": "warm"}],
                                       ["cold", "C", "feel", 30, {"mood": "cold"}]], surfaces=TABLE)).tracks
        a, b = rows(40), rows(46)
        yaw = COLUMNS.index("yaw")
        np.testing.assert_allclose(a["M"][30:100, yaw], b["M"][36:106, yaw], atol=1e-9)
        np.testing.assert_array_equal(a["M"][:, COLUMNS.index("smile")], b["M"][:, COLUMNS.index("smile")])
        np.testing.assert_array_equal(a["C"], b["C"])

    def test_a_manner_can_be_chosen_changed_or_added(self):
        def head(**settings):
            film = Film(scene(STANDING, [["see", "M", "look", 40, {"to": [3, 1.6, 3], **settings}]],
                              manners={"stare": {"eyes": 2, "share": 1, "free": 0}}))
            return film.column("M", "yaw")
        self.assertTrue((head(manner="eyes") == 0).all())
        self.assertGreater(head(manner="snap")[50], head()[50])
        self.assertGreater(head()[50], head(manner="slow")[50])
        self.assertGreater(head(manner="stare")[90], head()[90])
        self.assertGreater(head(share=0.95)[90], head()[90])
        self.assertAlmostEqual(head(already=True)[40], head()[90], delta=0.01)


class Moods(CrewTests):
    def test_a_mood_lasts_until_the_next_one_or_hands_back(self):
        smile = Film(scene(STANDING, [["warm", "M", "feel", 20, {"mood": "warm", "over": 10}],
                                      ["hurt", "M", "feel", 60, {"mood": "hurt", "over": 10, "until": 90}]])).column("M", "smile")
        warm, hurt = acting.MOODS["warm"]["smile"], acting.MOODS["hurt"]["smile"]
        self.assertEqual([round(smile[f], 6) for f in (9, 20, 50, 60, 90, 101, 149)], [0, warm, warm, hurt, hurt, warm, warm])

    def test_strength_own_moods_and_loose_numbers(self):
        film = Film(scene(STANDING, [["smug", "M", "feel", 20, {"mood": "smug", "strength": 0.5, "values": {"pitch": 7}}]],
                          moods={"smug": {"smile": 0.4, "brow": -0.2}}))
        self.assertEqual([round(film.column("M", c)[60] - film.column("M", c)[0], 6) for c in ("smile", "brow", "pitch")], [0.2, -0.1, 7])

    def test_a_tilt_leans_the_head_to_one_side_at_any_heading(self):
        for heading in (0, 90, 200):
            film = self.play(scene({"M": {"stand": [0, 0, heading]}}, [["odd", "M", "feel", 20, {"values": {"tilt": 10}}]]))
            before, after = (film.pose("M", f)["R"]["head"] for f in (0, 60))
            self.assertAlmostEqual(np.degrees(np.arccos((np.trace(before.T @ after) - 1) / 2)), 10, places=3)
            self.assertAlmostEqual(float(before[:, 2] @ after[:, 2]), 1, places=6)


class Idles(CrewTests):
    def test_life_is_repeatable_quiet_in_a_hold_and_clear_of_cuts(self):
        actors = {"M": {"stand": [0, 0, 0], "idle": "lively"}}
        cues = scene(actors, [["lid", "M", "blink", 100]], end=600)
        cues["shots"] = [dict(id="one", at=0, camera="one", visible=["M"]),
                         dict(id="two", at=300, camera="one", visible=["M"], hold={"why": "a held breath", "from": 400, "to": 500})]
        film, again = Film(cues), Film(cues)
        np.testing.assert_array_equal(film.tracks["M"], again.tracks["M"])
        lids, yaw = film.column("M", "blink"), film.column("M", "yaw")
        self.assertTrue(4 <= ((lids[1:-1] > 0.5) & (lids[1:-1] >= lids[:-2]) & (lids[1:-1] > lids[2:])).sum() <= 12)
        self.assertLess(lids[[0, 1, 2, 298, 299, 300, 301, 302]].max(), 0.1)
        self.assertLess(lids[404:496].max(), 0.1)
        for name in ("bx", "bz", "yaw", "pitch"):
            self.assertEqual(np.ptp(film.column("M", name)[408:492]), 0, name)
        self.assertGreater(np.ptp(yaw[:300]), 1)

    def test_a_hold_goes_on_over_a_cut(self):
        actors = {"M": {"stand": [0, 0, 0], "idle": "lively"}}
        cues = scene(actors, end=300)
        cues["shots"] = [dict(id="one", at=0, camera="one", visible=["M"], hold={"why": "he waits", "from": 100, "to": 200}),
                         dict(id="two", at=200, camera="one", visible=["M"], hold="he still waits")]
        film = Film(cues)
        for name in ("bx", "yaw", "blink"):
            self.assertLess(np.ptp(film.column("M", name)[108:292]), 1e-9, name)

    def test_a_mood_can_freeze_one_person_and_leave_the_other_alone(self):
        actors = {k: row | {"idle": "lively"} for k, row in SEATED.items()}
        cues = [["stiff", "M", "feel", 60, {"mood": "neutral", "life": 0, "until": 240}]]
        film, plain = Film(scene(actors, cues, end=300, surfaces=TABLE)), Film(scene(actors, end=300, surfaces=TABLE))
        for name in ("bx", "yaw", "blink"):
            m, c = film.column("M", name), film.column("C", name)
            self.assertLess(np.ptp(m[62:238]), 1e-9, name)
            np.testing.assert_array_equal(c, plain.column("C", name))
        np.testing.assert_allclose(film.column("M", "bx")[260:], plain.column("M", "bx")[260:], atol=1e-9)
        self.refuse("stiff.*life", scene(actors, [["stiff", "M", "feel", 60, {"life": 2}]], surfaces=TABLE))

    def test_nods_land_on_loud_syllables(self):
        voice = np.zeros(150)
        voice[70:77] = [0.3, 0.6, 0.9, 1, 0.9, 0.6, 0.3]
        line = [dict(id="hey", speaker="M", start=40, end=100)]
        actors = {"M": {"stand": [0, 0, 0], "idle": "lively"}}
        loud = Film(scene(actors), events=line, voices={"M": voice}).column("M", "pitch")
        flat = Film(scene(actors), events=line).column("M", "pitch")
        self.assertEqual(int(np.argmax(loud - flat)), 73)
        self.assertGreater((loud - flat).max(), 3)


class HandsAndProps(CrewTests):
    def tip(self, film, actor, side, f, fingers=(2, 3, 4)):
        return hands.grip(film.pose(actor, f), side, fingers)

    def test_a_hand_lands_on_a_moving_thing_and_does_not_slide(self):
        cues = [["take", "M", "hand", 30, {"side": "R", "to": "cup", "grip": "rim", "until": 100}],
                ["push", "cup", "move", 80, {"to": [0.05, 0.75, 0.05], "over": 30}]]
        film = self.play(scene(SEATED, cues, surfaces=TABLE, props={"cup": CUP}))
        crew = business.crew()
        local = np.array([(self.tip(film, "M", "R", f, [3]) - crew.prop("cup", f)[0]) @ crew.prop("cup", f)[1] for f in range(30, 101, 5)])
        self.assertLess(np.ptp(local, axis=0).max(), 0.001)
        self.assertAlmostEqual(local[0][1], 0.1, delta=0.001)
        self.assertAlmostEqual(np.hypot(local[0][0], local[0][2]), 0.04, delta=0.001)
        rest = film.pose("M", 0)["P"]["wrist.R"]
        self.assertLess(np.linalg.norm(film.pose("M", 140)["P"]["wrist.R"] - rest), 0.01)
        self.assertEqual(business.check(film), [])

    def test_the_body_leans_only_as_far_as_the_hand_needs(self):
        far = dict(CUP, at=[0, 0.75, 0.2])
        cues = [["take", "M", "hand", 40, {"side": "R", "to": "cup", "grip": "rim", "until": 90}]]
        film = self.play(scene(SEATED, cues, surfaces=TABLE, props={"cup": far}))
        lean = film.column("M", "bx")
        self.assertGreater(lean[60], lean[0] + 5)
        self.assertAlmostEqual(lean[149], lean[0], delta=0.01)
        self.assertEqual(business.check(film, near=0.001), [])
        cues[0][4]["lean"] = False
        film = self.play(scene(SEATED, cues, surfaces=TABLE, props={"cup": dict(far, at=[0, 0.75, 0.42])}))
        self.assertEqual(np.ptp(film.column("M", "bx")), 0)
        self.assertRegex(business.check(film)[0], "take: M's right hand stops .* mm short of cup")

    def test_a_prop_goes_with_the_hand_that_took_it_and_into_a_pocket(self):
        phone = {"at": "M.pocket.R", "solid": {"box": [0.07, 0.14, 0.01]}}
        cues = [["grab", "M", "hand", 30, {"side": "R", "to": "phone", "grip": "card"}],
                ["mine", "phone", "move", 30, {"with": "M.R"}],
                ["show", "M", "hand", 70, {"side": "R", "pose": "show"}]]
        film = self.play(scene(STANDING, cues, props={"phone": phone}))
        crew = business.crew()
        self.assertEqual([crew.stowed("phone", f) for f in (0, 29, 31, 80)], [True, True, False, False])
        grips = []
        for f in range(31, 150, 7):
            p, (at, spin) = film.pose("M", f), crew.prop("phone", f)
            grips.append(np.r_[(p["P"]["wrist.R"] - at) @ spin, (spin.T @ p["R"]["wrist.R"]).ravel()])
        self.assertLess(np.ptp(np.array(grips), axis=0).max(), 0.002)
        self.assertGreater(crew.prop("phone", 80)[0][1], 1.2)

    def test_two_hands_carry_one_thing_from_both_sides(self):
        box = {"at": "M.front", "solid": {"box": [0.3, 0.12, 0.3]}}
        cues = [["hold", "M", "hand", 0, {"side": "both", "to": "box", "grip": "tray", "rise": 0}],
                ["go", "M", "walk", 100, {"to": [0, 1.2]}]]
        film = self.play(scene(STANDING, cues, props={"box": box}))
        crew = business.crew()
        for f in (0, 60, 90, 120):
            at, spin = crew.prop("box", f)
            p = film.pose("M", f)
            self.assertAlmostEqual((p["C"].T @ (at - p["S"]))[2] - 0.15, 0.17, places=6)
            palms = [(p["P"]["wrist." + side] - at) @ spin for side in "LR"]
            self.assertGreater(palms[0][0], 0.05)
            self.assertLess(palms[1][0], -0.05)
            self.assertLess(max(p[1] for p in palms), 0.03)
        self.assertEqual(business.check(film), [])

    def test_a_hinged_thing_can_turn_in_the_fingers(self):
        lid = {"at": [0, 0.9, 0.35], "solid": {"box": [0.3, 0.01, 0.2]}, "spots": {"edge": [0, 0, -0.1]}}

        def turned(pivot):
            cues = [["lift", "M", "hand", 20, {"side": "R", "to": "lid.edge", "grip": "pinch", "pivot": pivot}],
                    ["open", "lid", "move", 70, {"turn": [60, 0, 0], "over": 40}]]
            film = self.play(scene(STANDING, cues, props={"lid": lid}))
            crew = business.crew()
            slip = [np.linalg.norm(self.tip(film, "M", "R", f, [1, 2, 3]) - crew.spot("lid.edge", f)[0]) for f in range(20, 100, 8)]
            a, b = (film.pose("M", f)["R"]["wrist.R"] for f in (20, 90))
            return np.degrees(np.arccos(np.clip((np.trace(a.T @ b) - 1) / 2, -1, 1))), np.ptp(slip)
        self.assertGreater(turned(0)[0], 45)
        angle, slip = turned(1)
        self.assertLess(angle, 5)
        self.assertLess(slip, 0.004)

    def studied(self, cues, frame, **more):
        """The pairs the clearance check gets on a frame, with how deep each one crosses in millimetres."""
        film = self.play(scene(SEATED, cues, surfaces=TABLE, props={"cup": CUP}), **more)
        film.cast = {k: MODULES[k].cast(k, {"eye": "eye" + k, "bind": {}}) for k in "MC"}
        film.staging.PROPS = {"cup": lambda m, f: m.lathe([0, 0, 0], [(0, 0), (0, 0.04), (0.1, 0.04), (0.1, 0)], "ffffff", "grain", 24)}
        found = {}
        for a, one, b, two, *allow in business.crossings(frame, {k: film.person(k, frame) for k in "MC"}):
            hit = mesh_checks.penetration(one, two)
            found[a, b] = 1000 * hit["depth"] if hit and hit["depth"] > sum(allow) else 0
        return film, found

    def test_checks_find_a_hand_through_what_it_holds_or_through_a_face(self):
        take = ["take", "M", "hand", 20, {"side": "R", "to": "cup", "grip": "rim"}]
        film, found = self.studied([take], 60)
        self.assertEqual(found, {("M.R", "C's head"): 0, ("M.R", "M's head"): 0, ("M.R", "cup"): 0, ("cup", "M's head"): 0,
                                 ("cup", "M's clothes"): 0})
        film.staging.PROPS["cup"] = lambda m, f: m.ball([0, 0.1, 0], 0.08, "ffffff", "grain")
        through = [mesh_checks.penetration(a, b) for one, a, two, b, *_ in business.crossings(60, {"M": film.person("M", 60)}) if two == "cup"]
        self.assertGreater(through[0]["depth"], 0.01)
        with patch.dict(sys.modules, craft=SimpleNamespace()):
            rows = previews.contacts(film, 61)
        self.assertGreater(next(row["mm"] for row in rows if row["pair"] == "M.R / cup"), 10)
        inside = film.pose("M", 60)["H"].tolist()
        _, found = self.studied([["poke", "M", "hand", 20, {"side": "R", "to": inside, "grip": "tap"}]], 60)
        self.assertGreater(found["M.R", "M's head"], 10)

    def test_checks_name_what_they_leave_out(self):
        film, _ = self.studied([["take", "M", "hand", 20, {"side": "R", "to": "cup", "grip": "rim"}]], 60)
        self.assertEqual(business.unchecked(film), [])
        film.staging.PROPS = {}
        self.assertRegex(business.unchecked(film)[0], "nothing checks hands against cup")
        self.assertEqual(business.unchecked(SimpleNamespace(B={}, beats={})), [])

    def test_a_held_prop_leaves_the_picture_with_its_holder(self):
        props = {"gun": {"at": "M.R", "grip": "pistol"}, "dot": {"at": "gun", "solid": {"box": [0.1, 0.1, 0.1]}}, "cup": CUP}
        cues = scene(SEATED, [["give", "gun", "move", 60, {"to": [0, 0.8, 0], "over": 10}]], surfaces=TABLE, props=props)
        cues["shots"] = [dict(id="her", at=0, camera="one", visible=["C"]), dict(id="him", at=30, camera="one", visible=["M"]),
                         dict(id="again", at=70, camera="one", visible=["C"])]
        film = self.play(cues)
        self.assertEqual([list(business.places(film, f)) for f in (10, 40, 90)], [["cup"], ["gun", "dot", "cup"], ["gun", "dot", "cup"]])
        self.assertEqual(list(business.places(film, 10, ["gun"])), ["gun"])
        self.assertEqual(business.places(SimpleNamespace(), 10), {})

    def test_props_can_stay_in_python(self):
        def prop(name, f):
            return [0, 0.85 + 0.001 * f, 0.4], np.eye(3)
        cues = [["take", "M", "hand", 20, {"side": "R", "to": "kite", "grip": "touch"}]]
        film = self.play(scene(STANDING, cues, props={"kite": "python"}), prop=prop)
        for f in (20, 80, 140):
            self.assertLess(np.linalg.norm(self.tip(film, "M", "R", f) - prop("kite", f)[0]), 0.005)

    def test_grip_offset_follows_the_moving_prop_on_a_custom_base(self):
        def prop(name, f):
            return [0., 1.1, .4], model.ry(f)
        def base(k, f, events, speech):
            return dict(y=.96, z=.001*f)
        source = scene({"M": {}}, [["take", "M", "hand", 0, {"side": "R", "to": "box", "grip": "under"}]],
                       props={"box": "python"})
        self.play(source, base=base, prop=prop)
        old = business.crew()
        other = previews.variant(source, 'take={"offset":[0.02,0,-0.04]}')
        self.play(other, base=base, prop=prop)
        for f in (0, 60, 90):
            before, after = (c.arm("M", "R", f) for c in (old, business.crew()))
            np.testing.assert_allclose(after["wrist"] - before["wrist"], prop("box", f)[1] @ [.02, 0, -.04])
            np.testing.assert_allclose(after["palm"], before["palm"])
        self.assertNotIn("offset", source["actions"][0][4])


class Walks(CrewTests):
    def test_last_and_first_step_meet_the_seat_change(self):
        moves = [["arrive", "M", "walk", 70, {"to": [0, 2], "over": 50}],
                 ["down", "M", "place", 100, {"sit": True, "over": 30}],
                 ["up", "M", "place", 140, {"stand": True, "over": 30}],
                 ["leave", "M", "walk", 190, {"to": [0, 4], "over": 50}]]
        film = self.play(scene(STANDING, moves, end=200))
        self.assertEqual(business.check(film), [])
        for side in ("L", "R"):
            for join in (70, 140):
                feet = [film.pose("M", f)["P"]["foot." + side] for f in range(join-1, join+2)]
                self.assertLess(np.max(np.abs(np.diff(feet, axis=0))), .04)
                self.assertAlmostEqual(feet[1][1], .092, places=3)

    def test_rise_plant_settle_and_walk(self):
        from ensemble import studio
        start = {"M": {"sit": [1, 2, 90]}}
        moves = [["up", "M", "place", "moment.bell", {"stand": True, "over": 30}],
                 ["down", "M", "place", 80, {"sit": True, "over": 30}],
                 ["again", "M", "place", 110, {"stand": [1.38, 2, 90], "over": 25}],
                 ["go", "M", "walk", 155, {"to": [2, 2], "over": 39}]]
        film = self.play(scene(start, moves, moments={"bell": 40}, end=170))
        self.assertEqual(film.beats["up"]["start"], 10)
        self.assertGreater(film.column("M", "bx")[19], 20)
        self.assertAlmostEqual(film.column("M", "y")[19], .554)
        np.testing.assert_allclose(film.column("M", "x")[[0, 40, 80, 160]], [1, 1.38, 1, 2])
        self.assertEqual(business.check(film), [])
        for bone in ("foot.L", "foot.R"):
            planted = [film.pose("M", f)["P"][bone] for f in range(20, 70)]
            self.assertLess(np.ptp(planted, axis=0).max(), .001)
        self.assertIn("seat_key", film.pose("M", 18))
        self.assertNotIn("seat_key", film.pose("M", 41))
        for f, count in ((0, 3), (40, 2), (80, 3)):
            uniforms = studio.shades(studio.under(film.pose("M", f)))
            self.assertEqual(uniforms["shadeCount"], count)
            self.assertAlmostEqual(uniforms["shadeAt"][0][1], 0, places=3)
        self.refuse("finish", scene(start, [moves[0], ["early", "M", "place", 54, {"sit": True, "over": 22}]],
                                    moments={"bell": 40}))
        self.refuse("heading", scene(start, [["wrong", "M", "place", 40, {"stand": [0, 1, 180], "over": 20}]]))

    def test_place_needs_an_initial_pose_and_a_heading(self):
        seat = ["chair", "M", "place", 50, {"sit": [1, -0.75, 0]}]
        self.refuse("chair.*M.*initial.*sit.*stand", scene({"M": {}}, [seat]))
        self.refuse("M.*seat.*sit", scene({"M": {"seat": 0.4}}))
        self.refuse("chair.*heading", scene(STANDING, [[*seat[:4], {"sit": "door"}]], marks={"door": [1, 0, 2]}))
        self.refuse("M.*heading", scene({"M": {"stand": "door"}}, marks={"door": [1, 0, 2]}))
        film = Film(scene(STANDING, [seat]))
        self.assertEqual([film.column("M", c)[60] for c in ("x", "z", "seat")], [1, -0.75, 1])

    def test_feet_stay_where_they_land_and_the_body_arrives_on_its_frame(self):
        for gait in footwork.GAITS:
            cues = scene(STANDING, [["go", "M", "walk", 130, {"to": [1.2, 1.6], "via": [[0, 1.0]], "face": 90, "gait": gait}]], end=170)
            film = self.play(cues)
            self.assertAlmostEqual(film.column("M", "x")[130], 1.2, delta=0.02)
            self.assertAlmostEqual(film.column("M", "z")[130], 1.6, delta=0.02)
            walk = business.crew().ground.spans["M"][1][2]
            for s, side in ((1, "L"), (-1, "R")):
                for (up, down, _), after in zip(walk.prints[s], [*walk.prints[s][1:], (1e9, 0, 0)]):
                    planted = [f for f in range(max(0, int(np.ceil(walk.begin + max(down, 0))) + 5),
                                                min(170, int(walk.begin + min(after[0], 1e4)) - 7))]
                    if len(planted) > 1:
                        ankles = np.array([film.pose("M", f)["P"]["foot." + side] for f in planted])
                        self.assertLess(np.ptp(ankles, axis=0).max(), 0.002, (gait, side, planted[0]))
            self.assertEqual(business.check(film), [])

    def test_the_walk_gives_the_footfalls(self):
        film = Film(scene(STANDING, [["go", "M", "walk", 110, {"to": [0, 2]}]]))
        walk = footwork.Ground(film.B["stage"]["starts"], film.beats, film.N).spans["M"][1][2]
        heard = [(round(f), side) for f, _, side in footsteps.contacts({"M": film.column("M", "walk")})]
        landed = sorted((round(walk.begin + down), "L" if s > 0 else "R") for s in walk.prints for _, down, _ in walk.prints[s][1:])
        self.assertEqual([s for _, s in heard], [s for _, s in landed])
        self.assertLessEqual(max(abs(a - b) for (a, _), (b, _) in zip(heard, landed)), 1)

    def test_a_walk_can_be_under_way_when_the_film_begins(self):
        film = Film(scene(STANDING, [["go", "M", "walk", 20, {"to": [0, 2]}]]))
        z = film.column("M", "z")
        self.assertTrue(1 < z[0] < z[10] < z[20] and abs(z[20] - 2) < 0.02)
        self.refuse("M.*let one walk finish", scene(STANDING, [["go", "M", "walk", 90, {"to": [0, 2]}], ["on", "M", "walk", 100, {"to": [2, 2]}]]))

    def test_one_place_can_follow_another(self):
        cues = [["go", "M", "walk", 60, {"to": "door"}], ["seat", "M", "place", 100, {"sit": [0, -0.75, 0]}]]
        film = Film(scene(STANDING, cues, marks={"door": [1, 0, 1]}))
        self.assertAlmostEqual(film.column("M", "x")[80], 1, delta=0.02)
        self.assertEqual([film.column("M", c)[100] for c in ("x", "z", "seat")], [0, -0.75, 1])


class Cameras(CrewTests):
    """A camera fixed to a thing, or one that follows it."""

    def rows(self, film, cues):
        return np.array([r[1:] for r in directions.camera_frames(cues, film.B)])

    def filmed(self, camera, actors=None, actions=(), prop=None, **more):
        cues = scene(actors or STANDING, actions, **more)
        film = self.play(cues, prop=prop)
        return film, self.rows(film, dict(cues, cameras={"one": camera}))

    def test_with_a_thing_the_camera_turns_as_it_turns(self):
        def prop(name, f):
            return np.array([0.3, 1.1 + 0.002 * f, 0.2]), model.ry(f) @ model.rx(20)
        camera = {"with": "phone", "from": [0.02, 0.01, 0.24, 0, 0, 0, 42], "to": [0.02, 0.01, 0.12, 0, 0, 0, 34], "at": 50, "until": 100}
        cues = scene(STANDING, props={"phone": "python"})
        cues["cameras"]["one"] = camera
        film = self.play(dict(cues, cameras={"one": camera["from"]}), prop=prop)
        rows = np.array([r[1:] for r in directions.camera_frames(cues, resolve_scene(cues, [])[0])])
        for f, near, lens in ((0, 0.24, 42), (75, 0.18, 38), (149, 0.12, 34)):
            at, turn = prop("phone", f)
            np.testing.assert_allclose((rows[f, :3] - at) @ turn, [0.02, 0.01, near], atol=1e-9)
            np.testing.assert_allclose(rows[f, 3:], [*at, lens], atol=1e-9)
        self.assertEqual(film.N, len(rows))

    def test_with_a_hand_or_a_head_it_moves_as_they_do(self):
        actions = [["nod", "M", "turn", 40, {"values": {"yaw": 30}, "hold": 60}]]
        film, rows = self.filmed({"with": "M.brow", "from": [0, 0, 0.02, 0, 0, 1, 60]}, actions=actions)
        before, after = (r[3:6] - r[:3] for r in rows[[0, 60]])
        turned = np.degrees(np.arctan2(after[0], after[2]) - np.arctan2(before[0], before[2]))
        self.assertAlmostEqual(turned, 30, delta=3)
        np.testing.assert_allclose(rows[60, :3], business.crew().spot("M.brow", 60)[0] + 0.02 * after / np.linalg.norm(after), atol=1e-6)

    def test_following_starts_from_the_numbers_given_and_can_fall_behind(self):
        def car(name, f):
            return [0, 0, 0.001 * f * f], model.ry(f)
        numbers = [0.4, 1.4, 6, 0, 1, 0, 34]
        for share in (1, 0.3, 0):
            _, rows = self.filmed({"follow": "car", "from": numbers, "share": share, "steady": 0}, props={"car": "python"}, prop=car)
            np.testing.assert_allclose(rows[0], numbers)
            np.testing.assert_allclose(rows[-1], [0.4, 1.4, 6 + share * 22.201, 0, 1, 22.201, 34])

    def test_following_a_walker_leaves_out_the_bob_of_the_steps(self):
        actions = [["go", "M", "walk", 130, {"to": [0, 4], "gait": "stroll"}]]
        shaken, calm = (self.filmed(dict({"follow": "M", "from": [3, 1.4, 0, 0, 1.2, 0, 40]}, **more), actions=actions)[1]
                        for more in ({"steady": 0}, {}))
        middle = slice(40, 110)
        def bumps(rows):
            return np.abs(np.diff(rows[middle, 4], 2)).max()
        self.assertGreater(bumps(shaken), 5 * bumps(calm))
        np.testing.assert_allclose(shaken[[0, -1]], calm[[0, -1]], atol=1e-9)
        self.assertLess(np.abs(shaken - calm)[:, :6].max(), 0.06)

    def test_the_compiled_film_and_the_running_one_agree(self):
        def prop(name, f):
            return business.crew().spot("M.R", f)[:2]
        actions = [["up", "M", "hand", 40, {"side": "R", "pose": "show"}], ["go", "M", "walk", 120, {"to": [0, 2]}]]
        cues = scene(STANDING, actions, props={"card": "python"})
        for camera in ({"with": "card", "from": [0, 0.1, 0.3, 0, 0, 0, 40]}, {"follow": "M", "share": 0.5, "from": [2, 1.4, 1, 0, 1, 0, 40]}, "python"):
            def own(f, shot):
                at, _ = business.crew().prop("card", f)
                return at + [0, 0, 0.5], at, 40
            cues["cameras"]["one"] = camera
            hooks = SimpleNamespace(prop=prop, camera=own)
            with (patch.dict(sys.modules, blocking=hooks, roster=SimpleNamespace(order=["M"])), patch("cornerctl.inputs.check_imports"),
                  patch.dict(registry._registered, {"M": registry._registered["M"]}, clear=True)):
                parts, _ = directed.performance(cues, [], resolve_scene)
                curves = {k: np.array(v) for k, v in parts["animation"]["actors"].items()}
                film = SimpleNamespace(B=parts["shots"], beats=parts["beats"], row=lambda k, f: curves[k][f])
                with patch.dict(sys.modules, play=film):
                    self.assertEqual(parts["cameras"]["frames"], directions.camera_frames(cues, film.B, own))

    def test_mistakes_with_attached_cameras_are_explained(self):
        numbers = [0, 1, 3, 0, 1, 0, 40]
        for pattern, camera in [("choose with", {"with": "M", "follow": "M"}), ("name one of M", {"follow": "car"}),
                                ("name of a prop", {"with": [0, 1, 0]}), ("belong to follow", {"with": "M", "share": 0.5}),
                                ("share runs from 0", {"follow": "M", "share": 2}), ("whole frames", {"follow": "M", "steady": 2.5})]:
            with self.subTest(pattern=pattern), self.assertRaisesRegex(ValueError, f"camera one.*{pattern}"):
                resolve_scene(dict(scene(STANDING), cameras={"one": dict(camera, **{"from": numbers})}), [])
        with self.assertRaisesRegex(ValueError, "name a part of M: mouth"):
            self.filmed({"follow": "M.knee", "from": numbers})


class Words(CrewTests):
    TEXT = "Well, that is all that I did."

    def test_a_cue_can_land_on_a_word(self):
        spoken = [0.0, 0.5, 0.7, 0.8, 1.0, 1.2, 1.4]
        line = dict(id="all", speaker="M", start=20, end=80, startSample=32000, text=self.TEXT, words=spoken)

        def peak(at):
            return resolve_scene(scene(STANDING, [["yes", "M", "nod", at]]), [line])[1]["yes"]["peak"]
        self.assertEqual(words.names(self.TEXT), ["well", "that.1", "is", "all", "that.2", "i", "did"])
        self.assertEqual((peak("word.all.that.2-3"), peak("word.all.well")), (47, 20))
        for name, said in (("that", "that.1 or that.2"), ("nope", "use a word of the line")):
            with self.assertRaisesRegex(ValueError, said):
                peak(f"word.all.{name}")

    def test_without_measured_times_the_pauses_place_the_words(self):
        rng = np.random.default_rng(1)
        x = np.concatenate([rng.normal(0, 0.1, 24000), np.zeros(19200), rng.normal(0, 0.1, 72000)]).astype("f")
        times = words.estimate(x, self.TEXT)
        self.assertEqual(len(times), 7)
        self.assertTrue(all(a < b for a, b in zip(times, times[1:])))
        self.assertAlmostEqual(times[1], 0.9, delta=0.05)

    def test_heard_words_are_matched_and_moved_out_of_silence(self):
        heard = [["Well", 0.0], ["that", 0.62], ["is", 1.1], ["oil", 1.42], ["that", 1.5], ["I", 1.7], ["did", 1.9]]
        times = words.align(self.TEXT, heard)
        self.assertEqual(times, [0, 0.62, 1.1, 1.42, 1.5, 1.7, 1.9], "a word misheard for one other starts where that was heard")
        times = words.align(self.TEXT, heard[:3] + heard[4:])
        self.assertEqual([times[i] for i in (0, 1, 2, 4, 6)], [0, 0.62, 1.1, 1.5, 1.9])
        self.assertTrue(1.1 < times[3] < 1.5, "a word that was skipped sits between its neighbours")
        self.assertIsNone(words.align(self.TEXT, [["Nothing", 0.0], ["fits", 0.4]]))
        self.assertIsNone(words.align(self.TEXT, []))
        x = np.concatenate([np.full(24000, 0.2), np.zeros(19200), np.full(96000, 0.2)]).astype("f")
        x *= np.sign(np.sin(np.arange(len(x)) / 20))
        self.assertAlmostEqual(words.settle(x, self.TEXT, times)[1], 0.9, delta=0.03)
        self.assertEqual(words.measure(x, self.TEXT, heard[:3] + heard[4:]), words.settle(x, self.TEXT, times))
        self.assertIsNone(words.measure(x, self.TEXT, [["Nothing", 0.0]]))

    def test_a_figure_lands_where_its_number_is_said(self):
        heard = [["You", 0.0], ["owe", 0.17], ["me", 0.4], ["forty", 0.72], ["prayers,", 1.15], ["one", 2.83], ["per", 3.0], ["goon.", 3.2]]
        times = words.align("You owe me 40 prayers. 1 per goon.", heard)
        self.assertEqual(times, [at for _, at in heard])


class Scenes(CrewTests):
    def test_cue_edges_agree_in_the_graph_hooks_and_saved_edit(self):
        from scene_checks import Timeline

        for peak, start, end in [(0, 0, 19), (2, 0, 21), (15, 11, 34), (149, 145, 150)]:
            with self.subTest(peak=peak):
                ref = "cue.face.end-30" if peak == 149 else "cue.face.start+30"
                expected = end - 30 if peak == 149 else start + 30
                cues = scene(STANDING, [["yes", "M", "nod", ref], ["face", "M", "look", peak, {"to": [1, 1, 2]}]],
                             moments={"cut": ref})
                cues["shots"].append(dict(id="next", at="moment.cut+1", camera="one", visible=["M"]))
                board, beats, specs = resolve_scene(cues, [])
                self.assertEqual((beats["face"]["start"], beats["face"]["end"]), (start, end))
                self.assertEqual((specs["face"]["begin"], specs["face"]["finish"]), (-4, 19))
                self.assertEqual(beats["yes"]["peak"], expected)
                self.assertEqual(board["shots"][1]["start"], expected + 1)
                self.assertEqual(directions.showing((board, beats, []), directions.when, ref), expected)
                saved, rows = directions.readback([board, beats])
                timeline = SimpleNamespace(scene=cues, actions=directions.action_rows(cues["actions"]))
                Timeline.anchors(timeline, [], (saved, rows, specs))
                with patch.dict(sys.modules, play=SimpleNamespace(B=saved, beats=rows, events=[])):
                    self.assertEqual(directions.when(ref), expected)

    def test_a_cue_can_still_determine_the_film_end(self):
        cues = scene(STANDING, [["face", "M", "look", 131, {"to": [1, 1, 2]}]], end="cue.face.end+2")
        self.assertEqual(resolve_scene(cues, [])[0]["frames"], 152)
        self.refuse("fit", dict(cues, end="cue.face.end-1"))
        self.refuse("fit", scene(STANDING, [["yes", "M", "nod", 2]]))

    def test_a_film_that_uses_none_of_this_is_untouched(self):
        cues = scene({"M": {"rest": {"y": 0.94}}, "C": {}}, [["yes", "M", "nod", 40]])
        film = self.play(cues)
        self.assertEqual(set(film.B) & {"stage", "moments"}, set())
        self.assertEqual(set(film.beats["yes"]), {"actor", "action", "start", "peak", "end", "controls"})
        expected = np.zeros((150, len(COLUMNS)))
        expected[:, COLUMNS.index("y")] = 0.94
        spec = gestures.timing(dict(id="yes", actor="M", do="nod", at=40), {}, COLUMNS)
        for f, _, v in gestures.samples(spec, 35, 40, 49):
            expected[f, COLUMNS.index("pitch")] = v
        np.testing.assert_array_equal(film.tracks["M"], expected)
        plain, posed = marv.pose(film.row("M", 40), 40), film.pose("M", 40)
        self.assertEqual(plain.keys(), posed.keys())
        for name in plain["P"]:
            np.testing.assert_array_equal(plain["P"][name], posed["P"][name])

    def test_a_saved_scene_reads_back_exactly_as_it_was_planned(self):
        """The scene check rebuilds the plan and calls the film stale unless it equals the saved one."""
        cues = [["take", "M", "hand", 20, {"side": "R", "to": "cup", "grip": "wrap"}], ["lift", "cup", "move", 40, {"to": "M.R"}],
                ["open", "M", "hand", 40, {"side": "L", "pose": "open", "until": 60}], ["see", "M", "look", 30, {"to": [10, 5]}],
                ["glad", "M", "feel", 30, {"mood": "warm"}], ["over", "G", "walk", 90, {"to": [1, 0.5]}], ["turn", "G", "place", 120, {"stand": [1, 0.5, 90]}]]
        board, beats, _ = resolve_scene(scene({"M": {"sit": [0, -0.75, 0], "idle": "calm"}, "G": {"stand": [2, 0.5, -90]}}, cues,
                                              surfaces=TABLE, props={"cup": CUP, "phone": {"at": "G.R", "grip": "handset"}}, moments={"noon": 30}), [])
        self.assertEqual(json.loads(json.dumps([board, beats])), [board, beats])

    def test_a_prop_moved_by_python_can_ride_on_one_from_the_scene(self):
        def prop(name, f):
            at, spin = business.crew().prop("case", f)
            return at + spin @ [0, 0.1, 0.02], spin
        cues = scene(STANDING, [["lift", "case", "move", 60, {"to": [0, 1.2, 0.4], "over": 20}],
                                ["turn", "M", "hand", 30, {"side": "R", "to": "dial", "grip": "tap"}]],
                     props={"case": {"at": [0, 1, 0.4]}, "dial": "python"})
        film = self.play(cues, prop=prop)
        self.assertEqual([round(business.crew().prop("dial", f)[0][1], 6) for f in (30, 100)], [1.1, 1.3])
        self.assertEqual(business.check(film), [])

    def test_the_crew_says_when_it_is_asked_too_early(self):
        empty = SimpleNamespace()
        with patch.dict(sys.modules, play=empty, blocking=empty), self.assertRaisesRegex(ValueError, "still being put together"):
            business.crew()

    def test_moments_and_when_share_the_timing_with_python(self):
        def prop(name, f):
            return [0, 1 + 0.01 * max(0, f - directions.when("moment.pop+5")), 0.4], np.eye(3)

        def base(k, f, events, speech):
            return {"bz": 5.0} if f >= directions.when("cue.see.peak") else None
        cues = scene(STANDING, [["see", "M", "look", "moment.pop", {"to": "lid"}]], moments={"pop": 50}, props={"lid": "python"})
        film = self.play(cues, prop=prop, base=base)
        self.assertEqual([film.column("M", "bz")[f] for f in (49, 50)], [0, 5])
        self.assertEqual((directions.when("moment.pop"), directions.when("shot.all.end-2")), (50, 148))
        self.assertGreater(film.column("M", "gazeY")[149] - film.column("M", "pitch")[149], 10)

    def test_a_base_may_add_columns_give_a_row_or_leave_it(self):
        def base(k, f, events, speech):
            return None if f < 50 else {"bx": 3.0} if f < 100 else np.arange(len(COLUMNS), dtype=float)
        film = Film(scene(STANDING), base=base)
        lean = film.column("M", "bx")
        self.assertEqual([lean[f] for f in (0, 60, 120)], [1, 4, COLUMNS.index("bx")])

    def test_the_catalogue_names_every_cue_and_its_choices(self):
        found = directions.catalog()
        self.assertEqual(found.keys() - {"idle", "gestures"}, directions.VERBS.keys())
        self.assertEqual(found["gestures"].keys(), gestures.ACTIONS.keys())
        actors = {"M": {"stand": [0, 0, 0]}, "C": {"sit": [0, 1.5, 180]}}
        cues = [[f"l{i}", "M", "look", 2 + 3 * i, {"to": "C", "manner": name}] for i, name in enumerate(found["look"]["manner"])]
        cues += [[f"f{i}", "M", "feel", 2 + 3 * i, {"mood": name}] for i, name in enumerate(found["feel"]["mood"])]
        cues += [[f"g{i}", "M", "hand", 2 + 3 * i, {"side": "L", "to": "cup", "grip": name}] for i, name in enumerate(found["hand"]["grip"])]
        cues += [[f"p{i}", "M", "hand", 2 + 3 * i, {"side": "R", "pose": name, **({"to": "C"} if name == "point" else {})}]
                 for i, name in enumerate(found["hand"]["pose"])]
        cues += [[f"b{i}", "C", "look", 2 + 3 * i, {"to": f"M.{name}"}] for i, name in enumerate(business.BODY)]
        film = Film(scene(actors, cues, props={"cup": dict(CUP, at=[0.1, 1, 0.4])}))
        self.assertEqual(len(film.beats), len(cues))

    def test_the_example_in_the_guide_works_as_written(self):
        guide = (PROJECT / "DIRECTING.md").read_text().split("## Looks, hands, props and walks")[1]
        cues = json.loads(guide.split("```jsonc\n")[1].split("```")[0])
        line = [dict(id="offer", speaker="C", start=30, end=90)]
        film = self.play(scene(cues.pop("actors"), cues.pop("actions"), end=240, **cues), events=line)
        self.assertEqual(business.check(film), [])
        for verb in directions.VERBS:
            self.assertIn(f"| `{verb}` |", guide)

    def test_mistakes_are_explained(self):
        cup = dict(surfaces=TABLE, props={"cup": CUP})
        for pattern, cues in [
            ("see.*name one of C, M", scene(SEATED, [["see", "M", "look", 9, {"to": "X"}]])),
            ("see.*look at someone else", scene(SEATED, [["see", "M", "look", 9, {"to": "M"}]])),
            ("see.*choose a manner from eyes, sidelong", scene(SEATED, [["see", "M", "look", 9, {"to": "C", "manner": "odd"}]])),
            ("sad.*choose a mood from affront", scene(SEATED, [["sad", "M", "feel", 9, {"mood": "blue"}]])),
            ("take.*name the hand", scene(SEATED, [["take", "M", "hand", 9, {"to": "cup"}]], **cup)),
            ("take.*choose a grip from brace", scene(SEATED, [["take", "M", "hand", 9, {"side": "R", "to": "cup", "grip": "odd"}]], **cup)),
            ("take.*say what the hand goes", scene(SEATED, [["take", "M", "hand", 9, {"side": "R"}]], **cup)),
            ("push.*move one of the scene's props", scene(SEATED, [["push", "M", "move", 30, {"to": [0, 1, 0]}]], **cup)),
            ("push.*say where it goes", scene(SEATED, [["push", "cup", "move", 30]], **cup)),
            ("go.*give M a place to walk from", scene({"M": {}}, [["go", "M", "walk", 60, {"to": [1, 1]}]])),
            ("go.*choose a gait from creep", scene(STANDING, [["go", "M", "walk", 60, {"to": [1, 1], "gait": "odd"}]])),
            ("cup.*say where it starts", scene(SEATED, props={"cup": {"solid": CUP["solid"]}})),
            ("box.*give it a solid", scene(STANDING, props={"box": {"at": "M.front"}})),
            ("M.*seat is the height of a chair", scene({"M": {"stand": [0, 0, 0], "seat": 0.4}})),
            ("see.*fix missing target moment.pop", scene(SEATED, [["see", "M", "look", "moment.pop", {"to": "C"}]])),
        ]:
            with self.subTest(pattern=pattern):
                self.refuse(pattern, cues)


class Commands(CornerTestCase):
    def test_action_catalogue_json_names_fields_and_choices(self):
        proc, data = self.run_json("direct", "actions")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual((data["ok"], data["cmd"], data["result"]), (True, "direct", "ok"))
        self.assertEqual(set(data["cues"]), {"look", "feel", "hand", "move", "walk", "place", "idle"})
        self.assertEqual(data["cues"]["place"]["settings"], ["sit", "stand", "seat", "over"])
        self.assertIn("snap", data["cues"]["look"]["manner"])
        self.assertIn("calm", data["cues"]["idle"]["style"])
        self.assertEqual(data["actions"].keys(), gestures.ACTIONS.keys())
        for name, (controls, rise, fall, _) in gestures.ACTIONS.items():
            self.assertEqual(data["actions"][name], dict(controls=controls, rise=rise, fall=fall))
        self.assertEqual(data["custom"], "phrase")
        self.assertEqual(data["camera"], ["cut", "ease", "linear", "python", "with", "follow"])

    def test_the_list_of_cues_names_every_choice(self):
        proc = self.run_cli("direct", "actions")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        rows = {line.split(": ")[0]: line for line in proc.stdout.splitlines()}
        self.assertLessEqual({*directions.VERBS, *gestures.ACTIONS, "idle", "phrase", "camera"}, rows.keys())
        for verb, (settings, tables) in directions.CHOICES.items():
            for name in (*settings.split(), *(choice for table in tables.values() for choice in table)):
                self.assertIn(name, rows[verb])

    def test_where_tells_the_props_that_are_in_view_or_asked_for(self):
        props = {"cup": CUP, "phone": {"at": "M.pocket.R"}}
        film = Film(scene(SEATED, [["push", "cup", "move", 40, {"to": [0.1, 0.75, 0]}]], surfaces=TABLE, props=props))
        film.lenses = [(np.array([0, 1.4, 3.0]), np.array([0, 1.0, 0]), 40.0)] * film.N
        craft = SimpleNamespace(landmarks=lambda k, f, p: dict(centre=p["H"], ray=[0, 0, 1.0], eyes=[p["H"]] * 2, mouth=p["H"], blink=0, talk=0))
        cast = patch.dict(registry._registered, {k: ensemble.Staged(k, m) for k, m in MODULES.items()}, clear=True)
        modules = patch.dict(sys.modules, play=film, blocking=film.blocking, staging=film.staging, craft=craft)
        with cast, modules, patch.object(measure, "scene", lambda: (film, None, True)):
            both, cup, phone, him = (measure.where("0,60", who=who) for who in (None, ["cup"], ["M", "phone"], ["M"]))
        self.assertEqual([row["props"]["cup"]["at"] for row in both["rows"] if "props" in row], [[0, 0.75, -0.1], [0.1, 0.75, 0]])
        self.assertEqual([[row.get("actor") or list(row["props"]) for row in found["rows"]] for found in (both, cup, phone, him)],
                         [["M", "C", ["cup"]] * 2, [["cup"]] * 2, ["M", ["phone"]] * 2, ["M"] * 2])
        with patch.object(direct, "beside", return_value=cup):
            said = direct._where(None, None, SimpleNamespace(episode=14), []).summary
        self.assertRegex(said[1], r"^0 all • cup 0 0.75 -0.1 at \d+,\d+$")

    def test_a_take_reports_the_words_it_was_cut_by(self):
        event = dict(path="hook.wav", text="Well, that is all.")
        bank = self.tmp / "options.json"
        bank.write_text(json.dumps(dict(hook=[dict(event=event, words=[0.0, 0.5, 0.7, 0.8]), dict(event=event)])))
        speech = np.random.default_rng(1).normal(0, 0.1, 96000).astype("f")
        with patch.object(voicebank, "OPTIONS", bank), patch.object(sound, "wav", lambda path: speech):
            measured, estimated = measure.take("hook")["rows"]
        self.assertEqual(measured["words"], [[0, "Well,"], [15, "that"], [21, "is"], [24, "all."]])
        self.assertEqual([word for _, word in estimated["words"]], ["Well,", "that", "is", "all."])
        self.assertEqual([measured["word_source"], estimated["word_source"]], ["measured", "estimated"])
        self.assertNotIn("placed", measured)

    def test_rehearse_before_the_lock_uses_the_audition_and_labels_stand_ins(self):
        import directed
        spec, bank = self.tmp / "voices.json", self.tmp / "options.json"
        (self.tmp/"SCRIPT.md").write_text("**M / hello** Hello\n")
        spec.write_text(json.dumps(dict(lines=dict(hello=dict(sample=2401)))))
        clip = self.tmp/"chosen.wav"
        clip.write_bytes(b"selected")
        event = dict(id="hello", text="Hello", speaker="M", samples=16000, path=str(clip), sha256=sound.digest(clip))
        bank.write_text(json.dumps(dict(hello=[dict(event=event, words=[.1])])))
        with patch.multiple(voicebank, SPEC=spec, HERE=self.tmp, OPTIONS=bank), patch.object(directed, "local", Path):
            events, assumed = previews.audition()
            self.assertEqual(assumed, ["hello"])
            self.assertEqual(events[0]["words"], [.1])
            self.assertEqual(events[0]["startSample"], 2401)
            self.assertFalse((self.tmp/"approved.json").exists())
            clip.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "changed"):
                previews.audition()

    def test_word_inspection_and_cues_share_the_sample_clock(self):
        text = Words.TEXT
        event = dict(id="all", speaker="M", path="clip", text=text, start=0, end=60, samples=96000)
        times = [0, 0.5, 0.7, 0.8, 1.001, 1.22, 2.0]
        bank, spec = self.tmp / "options.json", self.tmp / "voices.json"
        bank.write_text(json.dumps(dict(all=[dict(event=event, words=times), dict(event=event)])))
        (self.tmp / "SCRIPT.md").write_text(f"**M / all** {text}\n")
        speech = np.random.default_rng(1).normal(0, 0.1, 96000).astype("f")
        self.enterContext(patch.multiple(voicebank, OPTIONS=bank, SPEC=spec, HERE=self.tmp))
        self.enterContext(patch.object(sound, "wav", return_value=speech))
        spec.write_text(json.dumps(dict(lines=dict(all=dict(pick=0, sample=33599)))))
        measured, estimated = measure.take("all")["rows"]
        self.assertEqual([f for f, _ in measured["words"]], [0, 15, 21, 24, 30, 36, 59])
        self.assertEqual([f for f, _ in estimated["words"]], [0, 8, 17, 25, 34, 42, 51])
        self.assertNotIn("placed", estimated)
        self.assertEqual(measured["placed"]["that.2"], 51)
        self.assertEqual(measured["placed"]["did"], 80)
        line = dict(event, start=20, startSample=33599, end=81)
        cues = scene(STANDING, [["yes", "M", "nod", "word.all.that.2"]])
        self.assertEqual(resolve_scene(cues, [dict(line, words=times)])[1]["yes"]["peak"], measured["placed"]["that.2"])
        speech[24000:43200] = 0
        spec.write_text(json.dumps(dict(lines=dict(all=dict(pick=1, sample=33599)))))
        measured, estimated = measure.take("all")["rows"]
        self.assertNotIn("placed", measured)
        self.assertEqual(estimated["silent"], [[15, 27]])
        self.assertEqual(estimated["placed"]["that.1"], 47)
        self.assertEqual(resolve_scene(cues, [line])[1]["yes"]["peak"], estimated["placed"]["that.2"])


if __name__ == "__main__":
    unittest.main()
