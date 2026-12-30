"""The painted insert must play from the shared library, independent of an episode."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import wave

import numpy as np

PROJECT = Path(__file__).resolve().parents[3] / "corner"
sys.path[:0] = [str(PROJECT / "engine"), str(PROJECT)]
import marv_pistol as pistol
from model import Mesh


def frame(i, asset=pistol.TAKE):
    b = Mesh()
    pistol.draw(b, i, asset)
    return b.pack()


class Pistol(unittest.TestCase):
    def test_library_and_prop(self):
        for path in pistol.inputs():
            self.assertTrue((PROJECT / path).is_file())
        atlas = {}
        scope = type("Scope", (), {"map": staticmethod(atlas.__setitem__)})
        pistol.upload(scope)
        self.assertEqual(len(atlas), 6)
        self.assertEqual(set(frame(32)), set(atlas))
        prop = frame(0, pistol.PROP)[pistol.PREFIX + "blued_walnut"]
        self.assertEqual(prop.shape, (400 * 3, 12))
        np.testing.assert_allclose(np.ptp(prop[:, :3], axis=0), [.216, .139, .034], atol=1e-6)
        self.assertGreater(np.ptp(prop[:, 6:8], axis=0).min(), .9)

    def test_clock_and_visibility(self):
        with wave.open(str(PROJECT / pistol.SOUND)) as audio:
            self.assertEqual((audio.getframerate(), audio.getnchannels(), audio.getsampwidth()), (48000, 2, 2))
            self.assertEqual(audio.getnframes(), pistol.FRAMES * 1600)
            samples = np.frombuffer(audio.readframes(audio.getnframes()), "<i2")
            self.assertEqual(np.abs(samples).argmax() // 3200, pistol.PEAK)
        self.assertFalse(frame(-1))
        self.assertFalse(frame(pistol.FRAMES))
        for i in range(pistol.FRAMES):
            batch = frame(i)
            self.assertTrue(all(np.isfinite(v).all() for v in batch.values()))
            self.assertEqual(pistol.PREFIX + "burst" in batch, 31 <= i <= 35)
            self.assertEqual(pistol.PREFIX + "brass" in batch, 32 <= i <= 47)
        for i in range(-1, 7):
            self.assertEqual(bool(frame(i, pistol.FLASH)), 0 <= i < 5)

    def test_hand_and_random_access(self):
        hand = pistol.PREFIX + "marv_hand"
        peak = frame(31)
        rest = frame(0)
        np.testing.assert_array_equal(rest[hand][:, 6:8], peak[hand][:, 6:8])
        def extent(a):
            return np.linalg.norm(np.ptp(a[:, :3], axis=0))

        self.assertGreater(abs(extent(rest[hand]) - extent(peak[hand])), .002)
        with_offset = Mesh()
        with with_offset.at((.22, .45, -.31)):
            pistol.draw(with_offset, 31)
        for key, vertices in with_offset.pack().items():
            np.testing.assert_allclose(vertices[:, :3], peak[key][:, :3] + [.22, .45, -.31], atol=1e-6)
            np.testing.assert_array_equal(vertices[:, 3:], peak[key][:, 3:])

    def test_the_prop_flashes_at_each_shot(self):
        with patch.object(pistol, "when", {"moment.bang": 10}.__getitem__):
            show, counts = pistol.prop("moment.bang", 40), []
            for f in range(60):
                b = Mesh()
                show(b, f)
                counts.append(pistol.PREFIX + "burst" in b.pack())
        self.assertEqual([*range(10, 15), *range(40, 45)], [f for f, lit in enumerate(counts) if lit])
