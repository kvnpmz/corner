"""Production invariants without rendering a film or touching a live project."""

import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

import numpy as np
from scipy.io import wavfile

from common import TOOLS

ENGINE = TOOLS.parents[1] / "corner/engine"
sys.path.insert(0, str(ENGINE))
import pose_checks
import screening
import sound
import soundstage
import voicebank


class Cast(unittest.TestCase):
    def test_all_default_dressed_rigs(self):
        # Run the real adapters with their paintings, outside any episode registry.
        check = """
import sys
sys.path.insert(0, 'engine')
import ensemble, model, registry, numpy as np
from ensemble import perform
keys = "MGCF"
assert ensemble.register(dict.fromkeys(keys), {}) == list(keys)
for k in keys:
    a = registry.lookup(k)
    c = a.cast(k, a.paint(k))
    row = perform.row(y=.45, lx=.25, ly=.7, lz=.35, rx=-.25, ry=.7, rz=.35)
    m = model.Mesh()
    p = a.pose(row, 0)
    a.build(m, c, p)
    a.dress(m, c, p)
    triangles = [v for batch in m.batches.values() for v in batch]
    assert triangles and all(np.isfinite(v).all() for v in triangles)
    assert sum(v.size for v in triangles) // 36 > 7000
"""
        subprocess.run([sys.executable, "-B", "-P", "-c", check], cwd=ENGINE.parent, check=True)


class Studio(unittest.TestCase):
    def setUp(self):
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
        stack.enter_context(contextlib.chdir(stack.enter_context(tempfile.TemporaryDirectory())))
        self.craft = types.SimpleNamespace()
        stack.enter_context(patch.dict(sys.modules, craft=self.craft))
        Path("next").mkdir()
        self.script = Path("next/SCRIPT.md")
        self.script.write_text("**G / hello** Hello!\n")
        Path("next/cues.json").write_text('{"actors":{"G":{},"X":{}}}')
        self.row = dict(direction="bright", pick=1, why="soft tail", sample=31, reads=["Hello.", "Hello!"])
        self.spec()
        self.tones = []
        for i, text in enumerate(self.row["reads"]):
            p = sound.takepath("javert", text, f"hello-{i}")
            p.parent.mkdir(parents=True, exist_ok=True)
            wavfile.write(p, 48000, (np.sin(np.arange(8000) * 0.03) * 0.3).astype("f"))
            self.tones.append(p)

    def spec(self):
        voicebank.SPEC.write_text(json.dumps(dict(lines=dict(hello=self.row))))

    def test_measure_reuse_and_hash_lock(self):
        with patch.object(sound, "hear", return_value=["hello", "hello"]) as hear:
            voicebank.audition()
            voicebank.audition()
            hear.assert_called_once()
        self.assertFalse(voicebank.LOCK.exists())
        (e,) = voicebank.conform(True)
        self.assertEqual(e["startSample"], 31)
        self.assertEqual(e["endSample"], 8031)
        self.assertEqual(e["end"], 6)
        self.row["sample"] = 4000
        self.spec()
        self.assertEqual(voicebank.conform()[0]["startSample"], 4000)
        self.row["pick"] = 0
        self.spec()
        with self.assertRaisesRegex(ValueError, "stale lock"):
            voicebank.conform()
        self.tones[0].write_bytes(self.tones[0].read_bytes() + b" ")
        with self.assertRaisesRegex(ValueError, "rerun voices"):
            voicebank.conform(True)
        with patch.object(sound, "hear", return_value=["hello"]) as hear:
            voicebank.audition()
            self.assertEqual(len(hear.call_args.args), 1)

    def test_bad_voice_script_and_silent_take(self):
        self.script.write_text("**X / hello** Hello!\n")
        with self.assertRaisesRegex(ValueError, "Phonon"):
            voicebank.lines()
        self.script.write_text("**G / hello** Hello!\n**G / hello** Bye!\n")
        with self.assertRaisesRegex(ValueError, "unique"):
            voicebank.lines()
        self.script.write_text("**G / hello** Hello!\n")
        voicebank.SPEC.write_text('{"voices":{"G":"jean"},"lines":{"hello":{}}}')
        with self.assertRaisesRegex(ValueError, "other cast"):
            voicebank.lines()
        self.spec()
        wavfile.write(self.tones[0], 48000, np.zeros(8000, "f"))
        with self.assertRaisesRegex(ValueError, "silent recording"):
            voicebank.audition()

    def test_speaker_routing_and_custom_alternate(self):
        self.script.write_text("**X / hello** Hello!\n")
        self.row["reads"][1] = dict(voice="Zoey")
        voicebank.SPEC.write_text(json.dumps(dict(voices=dict(X="Harper"), lines=dict(hello=self.row))))
        with patch.object(voicebank.subprocess, "check_output", return_value="Harper\ten\nZoey\ten"):
            self.assertEqual([r["voice"] for r in voicebank.lines()["hello"][1]], ["Harper", "Zoey"])

    def test_session_clock_stems_and_guard(self):
        with patch.object(sound, "hear", return_value=["hello", "hello"]):
            voicebank.audition()
        events = voicebank.conform(True)
        s = soundstage.Session(events, 30)
        s.render(types.SimpleNamespace(design=lambda session: None))
        self.assertEqual(s.stems["dialogue"][:31].max(), 0)
        self.assertTrue(s.stems["dialogue"][32:8030].any())
        self.craft.SILENCE = [("dialogue", 0, 8000)]
        with self.assertRaisesRegex(ValueError, "silence"):
            soundstage.verify(events, s.samples)
        self.craft.SILENCE = []
        s.stems["music"][0, 0] = 0.001
        wavfile.write("next/audio/music.wav", 48000, s.stems["music"])
        with self.assertRaisesRegex(ValueError, "sum differs"):
            soundstage.verify(events, s.samples)
        wavfile.write("next/audio/music.wav", 44100, s.stems["music"])
        with self.assertRaisesRegex(ValueError, "invalid rate"):
            soundstage.verify(events, s.samples)
        with self.assertRaisesRegex(ValueError, "one word"):
            soundstage.boundary([dict(id="bad", text="Two words"), {}], None, 96000)

    def test_seek_requires_exact_repeat_and_input_stability(self):
        a = np.zeros((2, 3, 3), "u1")
        b = a.copy()
        b[0,0,1] = 1
        def seek(images, layers):
            scene = types.SimpleNamespace(N=20, cut=[{}], lenses=[{}],
                   render=lambda f: next(images) if not f else None, prepare=lambda f: next(layers))
            return pose_checks.random_access(scene)
        self.assertEqual(seek(iter([a,b,b]),iter([1,1,1]))["retryPixels"],[1])
        with self.assertRaisesRegex(ValueError,"never repeated"):
            seek(iter([a,b]*4),iter([1]*8))
        with self.assertRaisesRegex(ValueError,"changed the geometry"):
            seek(iter([a,a]),iter([1,2]))
        with self.assertRaisesRegex(ValueError,"changed the image"):
            seek(iter([a,b*2]),iter([1,1]))
        with self.assertRaisesRegex(ValueError,"changed the image"):
            seek(iter([a,a+1]),iter([1,1]))

    def test_eye_and_pose_coverage(self):
        good = [[f, 0, 110, 10, 24, 20, 20] for f in range(8)]
        self.assertEqual(screening.eye_stats({"close": good}, self.craft)["close"]["openFrames"], 8)
        with self.assertRaisesRegex(ValueError, "each eye"):
            screening.eye_stats({"close": [row[:-1] + [0] for row in good]}, self.craft)
        scene = types.SimpleNamespace(
            curves={"X": [], "Y": []},
            N=10,
            beats={"a": dict(actor="X", peak=4)},
            shots=[dict(start=0, end=10, visible=["X"])],
        )
        self.assertEqual(pose_checks.samples(scene, {"X": [3]}), {"X": {0, 3, 4, 9}, "Y": {0}})
        with self.assertRaisesRegex(ValueError, "out of range"):
            pose_checks.samples(scene, {"X": [10]})
