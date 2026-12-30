"""Subtitles come from the approved script, sit in the picture, and never fool the other checks."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image, ImageFilter
from scipy.io import wavfile

from common import TOOLS, engine_context

sys.path[:0] = [str(TOOLS.parents[1] / "corner"), str(TOOLS.parents[1] / "corner/engine")]
import directions
from engine import check, review
import presets
import stillness
import subtitles
with engine_context():
    import production
    import screening

RATE = 48000


def speech(*marks):
    """A recording that alternates sound and silence. marks are seconds, starting with sound."""
    wave, on = [], True
    for seconds in marks:
        t = np.arange(round(seconds * RATE)) / RATE
        wave.append(0.3 * np.sin(2 * np.pi * 180 * t) if on else np.zeros_like(t))
        on = not on
    return np.concatenate(wave)


def event(key, text, start, end, speaker="M", **extra):
    return dict(id=key, speaker=speaker, text=text, path=f"{key}.wav", start=start, end=end,
                startSample=start * 1600, endSample=end * 1600, **extra)


def shots(*bounds, **extra):
    return [dict(id=f"s{i}", start=a, end=b, **extra) for i, (a, b) in enumerate(zip(bounds, bounds[1:]))]


def compose(events, board, recordings=None, chosen=None):
    return subtitles.compose(events, board, board[-1]["end"], chosen or {}, (recordings or {}).__getitem__)


class Words(unittest.TestCase):
    LONG = "You two are the only guys in a strip club looking at me."

    def test_lines_fit_and_keep_every_word(self):
        for text in (self.LONG, "How much to take my old sofa downstairs?", "No.", "Respectfully, bullshit."):
            parts = subtitles.pieces(text)
            self.assertEqual(" ".join(parts), text)
            for part in parts:
                rows = subtitles.lines(part.split())
                self.assertLessEqual(len(rows), 2)
                self.assertEqual(" ".join(rows), part)
                self.assertTrue(all(subtitles.width(row) <= subtitles.MEASURE for row in rows))
        self.assertEqual(subtitles.lines(["Done.", "Five", "thousand", "dollars."]), ["Done.", "Five thousand dollars."])
        with self.assertRaisesRegex(ValueError, "too long for one subtitle line"):
            subtitles.pieces("A" * 40)

    def test_a_punchline_waits_for_its_pause(self):
        text = "I was only joking. I wasn't."
        for gap, expected in ((0.6, [(0, "I was only joking."), (48, "I wasn't.")]), (0.1, [(0, text)])):
            wave = speech(1.0, gap, 0.6)
            line = event("joke", text, 0, round(len(wave) / 1600))
            cues = compose([line], shots(0, 120), {"joke.wav": wave})
            self.assertEqual([(c["start"], c["text"].replace("\n", " ")) for c in cues], expected)
        self.assertLess(subtitles.PAUSE, 0.6)

    def test_a_short_first_sound_belongs_to_the_words_after_it(self):
        spoken = speech(0.9, 0.4, 0.03, 0.1, 0.4)
        self.assertAlmostEqual(subtitles.starts(spoken, ["We're secret agents, Gus.", "It's a cover."])[1][0], 1.3, 2)
        breath = speech(0.9, 0.2, 0.03, 0.2, 0.5)
        self.assertAlmostEqual(subtitles.starts(breath, ["We're secret agents, Gus.", "It's a cover."])[1][0], 1.33, 2)

    def test_a_long_word_does_not_shift_the_rest(self):
        spoken = speech(0.9, 0.35, 0.3, 0.25, 0.9)
        found = subtitles.starts(spoken, ["Marv.", "Tip her.", "That drop just got us the key card."])
        self.assertEqual([round(at, 2) for at, _ in found], [0, 1.25, 1.8])

    def test_the_filmmaker_can_split_a_line(self):
        wave = speech(1.0, 0.1, 1.0)
        line = event("ask", "We follow him. Keep your distance.", 10, 73)
        cues = compose([line], shots(0, 120), {"ask.wav": wave}, {"ask": ["We follow him.", "Keep your distance."]})
        self.assertEqual([c["text"] for c in cues], ["We follow him.", "Keep your distance."])
        for own, problem in ((["We follow him."], "together they must read"), ([], "list the texts"), ("We", "list the texts"),
                             (["We follow him. Keep your distance."], None)):
            if problem:
                with self.assertRaisesRegex(ValueError, problem):
                    compose([line], shots(0, 120), {"ask.wav": wave}, {"ask": own})
            else:
                self.assertEqual(len(compose([line], shots(0, 120), {"ask.wav": wave}, {"ask": own})), 1)
        with self.assertRaisesRegex(ValueError, "no spoken line is called asks"):
            compose([line], shots(0, 120), {}, {"asks": []})

    def test_a_missing_letter_is_refused_and_accents_are_not(self):
        compose([event("a", "¿Dónde está “Chloë”? Ça va…", 0, 60)], shots(0, 90), {"a.wav": speech(0.7, 0.4, 0.7)})
        with self.assertRaisesRegex(ValueError, "font cannot draw 🐈"):
            compose([event("a", "Meatball 🐈", 0, 30)], shots(0, 90))

    def test_a_dash_is_refused_and_a_hyphen_is_not(self):
        compose([event("a", "Ten push-ups.", 0, 30)], shots(0, 90))
        for text in ("No plans — today.", "No plans - today.", "I was go-"):
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, "subtitles a: take out the dash"):
                compose([event("a", text, 0, 30)], shots(0, 90))


class Timing(unittest.TestCase):
    def last(self, events, board):
        return compose(events, board)[-1]["end"]

    def test_text_stays_long_enough_to_read(self):
        self.assertEqual(self.last([event("a", "Duck!", 0, 9)], shots(0, 300)), 24)
        self.assertEqual(self.last([event("a", "Can you still see him?", 0, 20)], shots(0, 300)), 37)
        self.assertEqual(self.last([event("a", "Can you still see him?", 0, 60)], shots(0, 300)), 68)

    def test_text_leaves_on_a_cut_or_well_after_it(self):
        line = [event("a", "Can you still see him?", 0, 60)]
        for cut, end in ((60, 60), (66, 66), (70, 70), (71, 68), (55, 68), (59, 71)):
            self.assertEqual(self.last(line, shots(0, cut, 300)), end, cut)

    def test_the_next_line_and_the_end_of_the_film_come_first(self):
        pair = [event("a", "Can you still see him?", 0, 60), event("b", "No.", 62, 80, "G")]
        self.assertEqual([c["end"] for c in compose(pair, shots(0, 82))], [62, 82])
        pair[1].update(start=66, startSample=66 * 1600)
        self.assertEqual(compose(pair, shots(0, 82))[0]["end"], 66)

    def test_lines_that_meet_inside_one_frame_take_turns(self):
        pair = [event("a", "Five thousand dollars.", 0, 41), event("b", "Done.", 40, 60, "G")]
        pair[0]["endSample"] = pair[1]["startSample"] = 40 * 1600 + 700
        self.assertEqual([(c["start"], c["end"]) for c in compose(pair, shots(0, 200))], [(0, 40), (40, 68)])

    def test_overlapping_speakers_are_both_readable(self):
        pair = [event("a", "Can you still see him?", 0, 60), event("b", "He's following us.", 40, 90, "G", overlap=True)]
        board = shots(0, 200)
        track = subtitles.Track(compose(pair, board), board)
        first, second = track.cues
        self.assertGreater(first["end"], second["start"])
        self.assertFalse(subtitles.touches(first["box"], second["box"]))
        self.assertEqual((first["box"][3], second["box"][3]), (1000, first["box"][1]))
        self.assertEqual(len(track.at(50)), 2)


class File(unittest.TestCase):
    def test_the_file_holds_exactly_what_is_drawn(self):
        cues = compose([event("a", "How much to take my old sofa downstairs?", 7, 60), event("b", "Done.", 1790, 1800, "G")],
                       shots(0, 1800))
        text = subtitles.write(cues)
        self.assertTrue(text.startswith("1\n00:00:00,233 --> "))
        self.assertIn("--> 00:01:00,000\nDone.\n", text)
        self.assertEqual(subtitles.read(text), [{k: c[k] for k in ("start", "end", "text")} for c in cues])
        self.assertEqual((subtitles.read(""), subtitles.write([])), ([], ""))
        for old, new in (("1\n00", "7\n00"), (",233", ",234"), (" --> ", " to "), ("Done.", "")):
            with self.assertRaisesRegex(ValueError, "run corner build N prep"):
                subtitles.read(text.replace(old, new, 1))

    def test_the_gate_reads_it_against_the_approved_lines(self):
        events = [event("a", "I was only joking. I wasn't.", 0, 66), event("b", "Okay.", 40, 80, "G", overlap=True)]
        cues = [dict(start=0, end=48, text="I was only joking."), dict(start=40, end=88, text="Okay."),
                dict(start=48, end=74, text="I wasn't.")]
        with tempfile.TemporaryDirectory() as tmp, patch.object(production, "HERE", Path(tmp)):
            path = Path(tmp) / "candidate.srt"

            def gate(rows, frames=100):
                path.write_text(subtitles.write(rows), encoding="utf-8")
                return production.captions(events, frames)

            report = gate(cues)
            self.assertEqual(report["cues"], 3)
            self.assertLess(report["maxErrorFrames"], .05)
            changed = [dict(cues[0], text="I was joking."), *cues[1:]]
            late = [dict(cues[0], start=3), *cues[1:]]
            for rows, problem in ((changed, "matches no approved line"), (late, "starts late"), (cues[:2], "incomplete"),
                                  ([cues[0], cues[1], dict(cues[2], end=60)], "incomplete")):
                with self.assertRaisesRegex(ValueError, problem):
                    gate(rows)
            with self.assertRaisesRegex(ValueError, "incomplete"):
                gate(cues, 80)
            path.write_text("")
            self.assertEqual(production.captions([], 90)["cues"], 0)


class Place(unittest.TestCase):
    def track(self, text="Can you still see him?", **shot):
        board = shots(0, 100, **shot)
        return subtitles.Track([dict(start=10, end=40, text=text)], board)

    def test_names_and_numbers_stay_inside_the_safe_area(self):
        self.assertEqual([subtitles.place(v, "shot") for v in ("low", "high", 240, 1040)], [1000, 330, 240, 1040])
        for value in ("middle", 239, 1041, 500.0, True, None, [900]):
            with self.assertRaisesRegex(ValueError, 'shot: use "low", "high" or the bottom edge'):
                subtitles.place(value, "shot")
        for value in ("low", 330):
            box = self.track("How much to take\nmy old sofa?", subtitles=subtitles.place(value, "shot")).cues[0]["box"]
            self.assertGreaterEqual(box[0], 110)
            self.assertLessEqual(box[2], 610)
            self.assertEqual(box[3] - box[1], 2 * subtitles.LEADING)

    def test_drawing_leaves_the_scene_and_the_original_alone(self):
        picture = Image.new("RGB", (720, 1280), (120, 90, 60))
        track = self.track()
        drawn = track.burn(picture, 10)
        self.assertEqual(picture.getextrema(), ((120, 120), (90, 90), (60, 60)))
        for f in (9, 40):
            self.assertIs(track.burn(picture, f), picture)
        x0, y0, x1, y1 = track.cues[0]["box"]
        changed = np.any(np.asarray(drawn) != np.asarray(picture), axis=2)
        rows, columns = np.flatnonzero(changed.any(1)), np.flatnonzero(changed.any(0))
        edge = subtitles.MARGIN
        self.assertTrue(y0 - edge <= rows[0] and rows[-1] < y1 + edge and x0 - edge <= columns[0]
                        and columns[-1] <= x1 + edge)
        self.assertFalse((changed & ~np.kron(track.hidden(10, 320, 180), np.ones((4, 4), bool))).any())
        self.assertGreater(track.contrast(drawn, track.cues[0]), 220)
        self.assertLess(abs(track.contrast(picture, track.cues[0])), 1)

    def test_previews_show_the_same_layout(self):
        picture = Image.new("RGB", (720, 1280), (120, 90, 60))
        track = self.track("How much to take\nmy old sofa?")
        full = np.asarray(track.burn(picture, 20), float).reshape(640, 2, 360, 2, 3).mean((1, 3))
        half = np.asarray(track.burn(picture.resize((360, 640)), 20), float)
        self.assertLess(np.abs(full - half).max(), 40)
        self.assertLess(np.abs(full - half).mean(), 0.3)
        raw = SimpleNamespace(size=(720, 1280), tobytes=picture.tobytes)
        self.assertEqual(track.burn(raw, 20).tobytes(), track.burn(picture, 20).tobytes())
        with self.assertRaisesRegex(ValueError, "divides 720"):
            track.burn(picture.resize((270, 480)), 20)

    def test_the_shot_list_carries_the_place(self):
        scene = dict(version=1, end=40, actors={"M": {}}, cameras={"wide": [0, 1.2, 4, 0, 1, 0, 34]}, actions=[],
                     shots=[dict(id="a", at=0, visible=["M"], camera="wide", subtitles="high"),
                            dict(id="b", at=20, visible=["M"], camera="wide")], subtitles={})
        board = directions.resolve_scene(scene, [])[0]["shots"]
        self.assertEqual((board[0]["subtitles"], "subtitles" in board[1]), (330, False))
        scene["shots"][1]["subtitles"] = "top"
        with self.assertRaisesRegex(ValueError, "b subtitles"):
            directions.resolve_scene(scene, [])


class Faces(unittest.TestCase):
    """A close face can sit exactly where the text goes. The filmmaker hears about it before rendering."""

    LENS = np.array([0, 1.5, 1.2]), np.array([0, 1.5, 0]), 34

    def face(self, k, f):
        y = 1.34 if k == "M" else 1.62
        return dict(eyes=[np.array([s * 0.033, y + 0.07, 0.1]) for s in (-1, 1)], mouth=np.array([0, y, 0.1]))

    def rows(self, visible, hidden=(), **shot):
        board = shots(0, 60, visible=visible, **shot)
        play = SimpleNamespace(shots=board, cut=[board[0]] * 60, lenses=[self.LENS] * 60)
        track = subtitles.Track([dict(start=10, end=40, text="I don't think\nhe can hear me.")], board)
        return screening.covered(play, track, self.face, set(hidden))

    def test_a_covered_mouth_names_a_free_place(self):
        found = self.rows(["M"])
        self.assertEqual([(r["shot"], r["actor"], r["frame"], r["place"]) for r in found], [("s0", "M", 10, '"high"')])
        self.assertEqual(self.rows(["M"], subtitles=330), [])
        both = self.rows(["M", "G"])[0]["place"]
        self.assertTrue(both.isdigit())
        self.assertEqual(self.rows(["M", "G"], subtitles=int(both)), [])

    def test_a_small_step_beats_a_jump_to_the_top(self):
        for y, place in ((1.34, '"high"'), (1.37, "1020")):
            face = dict(eyes=[np.array([s * 0.033, y + 0.07, 0.1]) for s in (-1, 1)], mouth=np.array([0, y, 0.1]))
            with patch.object(self, "face", return_value=face):
                self.assertEqual([r["place"] for r in self.rows(["M"])], [place], y)

    def test_hidden_faces_and_creatures_without_landmarks_are_left_out(self):
        self.assertEqual(self.rows(["M"], hidden=["s0"]), [])
        with patch.object(self, "face", side_effect=ValueError("supply craft.landmarks for custom faces")):
            self.assertEqual(self.rows(["M"]), [])


def scenery(seed, size):
    noise = np.random.default_rng(seed).integers(0, 255, (size[1], size[0], 3), dtype=np.uint8)
    return Image.fromarray(noise).filter(ImageFilter.GaussianBlur(5)).point(lambda v: min(255, max(0, (v - 110) * 6)))


class Movie(unittest.TestCase):
    """The same questions asked of an encoded movie with text in it."""

    COUNT = 72

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.folder = Path(cls.tmp.name)
        tone = (np.random.default_rng(1).normal(0, .05, (cls.COUNT * 1600, 2)) * 2**31).astype(np.int32)
        wavfile.write(cls.folder / "mix.wav", RATE, tone)
        cls.board = dict(frames=cls.COUNT, shots=shots(0, 36, cls.COUNT, lines=[], speakers=[], visible=[]))
        cls.cues = [dict(start=4, end=20, text="Can you still see him?"), dict(start=20, end=32, text="No."),
                    dict(start=40, end=64, text="He's right\nbehind you, Marv.")]
        (cls.folder / "shots.json").write_text(json.dumps(cls.board))
        (cls.folder / "candidate.srt").write_text(subtitles.write(cls.cues))
        cls.track = subtitles.load(cls.folder)
        cls.pictures = [scenery(3, (720, 1280))] * 36 + [Image.new("RGB", (720, 1280), (3, 3, 3))] * 36
        cls.movie = cls.folder / "candidate.mp4"
        presets.encode(lambda f: cls.track.burn(cls.pictures[f], f), cls.movie, 720, 0, cls.COUNT,
                       cls.folder / "mix.wav", mode="benchmark")
        cls.decoded = [image for _, image in screening.decode(cls.movie, 720, cls.COUNT)]

    def scanned(self):
        o = SimpleNamespace(count=self.COUNT, draft=False, cuts=[0, 36], board=self.board, movie=self.movie,
                            out=self.folder, episode=self.folder, ep="part26", root=self.folder, track=self.track)
        rows = [["s0", 0, 1.2, 4 - .02 * f, 0, 1, 0, 34] for f in range(36)] + [["s1", 0, 1.2, 4, 0, 1, 0, 34]] * 36
        (self.folder / "cameras.json").write_text(json.dumps(dict(frames=rows)))
        images, data, still = review.scan(o)
        with redirect_stdout(StringIO()):
            return check.picture(o, (data, still, images), list(range(self.COUNT))), data

    def test_text_hides_neither_a_frozen_nor_a_black_picture(self):
        result, data = self.scanned()
        self.assertEqual(result["still_ranges"], [[0, 36], [36, self.COUNT]])
        self.assertEqual(result["near_freeze_ranges"], [[0, 36]])
        self.assertEqual(result["suspect_exposure"], list(range(36, self.COUNT)))
        self.assertEqual(result["large_changes"], [])
        self.assertLess(data[1:36, 3].max(), 0.5)

    def test_text_alone_never_looks_like_a_missed_camera_move(self):
        y = stillness.luma(self.decoded[10])
        lens = [0, 1.2, 4, 0, 1, 0, 34], [0, 1.2, 3.2, 0, 1, 0, 34]
        flat = Image.new("RGB", (720, 1280), (90, 90, 90))
        wall = stillness.luma(self.track.burn(flat, 10))
        text = self.track.hidden(10, *y.shape)
        self.assertGreater(stillness.camera_change(wall, *lens), check.FROZEN)
        self.assertLess(stillness.camera_change(wall, *lens, text), 1)

    def test_every_frame_of_every_subtitle_is_read_back(self):
        report = {}
        for f, image in enumerate(self.decoded):
            screening.lettering(self.track, f, image, report)
        self.assertEqual(report.keys(), {0, 1, 2})
        self.assertGreater(min(report.values()), screening.WRITTEN + 60)

    def test_missing_wrong_and_lingering_text_is_refused(self):
        with self.assertRaisesRegex(ValueError, "does not show the subtitle 'Can you still see him"):
            screening.lettering(self.track, 10, self.pictures[10], {})
        with self.assertRaisesRegex(ValueError, "does not show"):
            screening.lettering(self.track, 25, self.decoded[10], {})
        with self.assertRaisesRegex(ValueError, "is still in the movie"):
            screening.lettering(self.track, 32, self.decoded[31], {})

    def test_a_mark_that_nobody_drew_is_refused(self):
        for f in (10, 25, 50):
            live = self.track.burn(self.pictures[f], f)
            healthy = screening.drawn(f, self.decoded[f], live)
            self.assertLess(healthy, screening.STRANGE / 4)
            marked = self.decoded[f].copy()
            marked.paste((235, 235, 235) if f == 50 else (0, 0, 0), (600, 40, 680, 80))
            with self.assertRaisesRegex(ValueError, f"frame {f}: the movie shows something near x 6"):
                screening.drawn(f, marked, live)
        with self.assertRaisesRegex(ValueError, "does not draw"):
            screening.drawn(10, self.decoded[10], self.pictures[10])


if __name__ == "__main__":
    unittest.main()
