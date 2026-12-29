import json
import math
import os
import re
import subprocess
import tempfile
import unittest
import wave
from array import array
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ENGINE = TOOLS.parent / "corner" / "engine"
PYTHON = "/workspace/venv/bin/python3"
SCENE = """
import json, sys
sys.path.insert(0, sys.argv[1])
import sound
lines = [("look", "M", "Gus, don't look now.", ""), ("hear", "C", "You know I can hear you, right?", "")]
bank = dict(sound.cast, C=("claire", "Harper"))
# A beat after the name distinguishes "Gus" from "guys" for the transcriber.
delivery = {"look": "Gus. Don't look now."}
first = sound.schedule("t", lines, {"look": 0, "hear": 10}, None, True, voices=bank, deliveries=delivery)
again = sound.schedule("t", lines, {"look": 0, "hear": 10}, None, False, voices=bank, deliveries=delivery)
print(json.dumps(dict(first=first, again=again, heard=sound.hear(*[e["path"] for e in first]))))
"""
OFFLINE = dict(os.environ, HF_HUB_OFFLINE="1", HF_ENDPOINT="http://127.0.0.1:9", HTTPS_PROXY="http://127.0.0.1:9",
               HTTP_PROXY="http://127.0.0.1:9", ALL_PROXY="http://127.0.0.1:9", https_proxy="http://127.0.0.1:9",
               http_proxy="http://127.0.0.1:9", all_proxy="http://127.0.0.1:9")
LINES = [
    ("pocket-tts", "marv", "Gus. Don't look now."),
    ("pocket-tts", "javert", "Marv, you've carried her half a mile."),
    ("phonon", "Harper", "You know I can hear you, right?"),
]


def words(text):
    return re.sub(r"[^a-z ]", "", text.lower()).split()


def run(*args):
    return subprocess.run([str(a) for a in args], env=OFFLINE, capture_output=True, text=True, timeout=600)


class VoiceToolTest(unittest.TestCase):
    def test_marv_timing(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp) / "raw.wav", Path(tmp) / "out.wav"
            cycle = array("h", (round(8000 * math.sin(i * math.tau / 240)) for i in range(240)))
            with wave.open(str(src), "wb") as w:
                w.setparams((1, 2, 24000, 0, "NONE", ""))
                w.writeframes(bytes(24000) + cycle.tobytes() * 200 + bytes(24000))
            for count, seconds in [(4, 0.60 + 2.06 / 1.07), (11, 2.60), (12, 2.66)]:
                with self.subTest(count=count):
                    text = " ".join(["don't", "thirty-five"] + ["word"] * (count - 2))
                    result = run(PYTHON, "-IB", TOOLS / "pocket-tts/marv.py", src, dst, text)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    with wave.open(str(dst), "rb") as w:
                        self.assertAlmostEqual(w.getnframes() / w.getframerate(), seconds, delta=.002)
                        w.setpos(18000)
                        tone = array("h", w.readframes(24000))
                        self.assertAlmostEqual(sum(a <= 0 < b for a, b in zip(tone, tone[1:])), 92, delta=1)

    def test_versions(self):
        expected = {"pocket-tts/say": "pocket-tts 3.3.0", "phonon/say": "ptts 0.9.0",
                    "nano/hear": "cohere-transcribe-2.0-nano q8_0, transcribe.cpp 0.6.0",
                    "parakeet/hear": "parakeet v0.12.0 tdt-0.6b-v3 int8"}
        for tool, version in expected.items():
            result = run(TOOLS / tool, "--version")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), version)

    def test_say_offline_then_hear_each_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            files = []
            for n, (tool, voice, text) in enumerate(LINES):
                out = Path(tmp) / f"{n}.wav"
                result = run(TOOLS / tool / "say", voice, text, out, 7)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertGreater(out.stat().st_size, 20000)
                files.append(out)
            for tool in ("nano", "parakeet"):
                result = run(TOOLS / tool / "hear", *files)
                self.assertEqual(result.returncode, 0, result.stderr)
                heard = [json.loads(line) for line in result.stdout.splitlines()]
                self.assertEqual([h["file"] for h in heard], [str(f) for f in files])
                for h, (_, _, text) in zip(heard, LINES):
                    self.assertEqual(words(h["text"]), words(text))
                    if tool == "nano":
                        self.assertEqual(result.stderr, "")
                        self.assertEqual(" ".join(word for word, _ in h["words"]), h["text"])
                        times = [at for _, at in h["words"]]
                        self.assertEqual(times, sorted(set(times)))
                        with wave.open(h["file"], "rb") as w:
                            self.assertTrue(0 <= times[0] < times[-1] < w.getnframes() / w.getframerate())

    def test_nano_never_moves_to_the_processor_by_itself(self):
        software = [str(p) for p in Path("/usr/share/vulkan/icd.d").glob("lvp_icd*.json")]
        for drivers, forced in (([], {}), (software, {}), (software, {"GGML_VK_VISIBLE_DEVICES": "0", "TRANSCRIBE_BACKEND": "cpu"})):
            env = dict(OFFLINE, VK_DRIVER_FILES=":".join(drivers) or "/missing.json", **forced)
            with self.subTest(drivers=drivers, forced=forced):
                result = subprocess.run([TOOLS / "nano/hear", "--chip"], env=env, capture_output=True, text=True, timeout=60)
                self.assertEqual((result.returncode, result.stdout), (1, ""))
                self.assertTrue(result.stderr.startswith("hear: Nano cannot run on the graphics chip, "), result.stderr)
        asked = run(TOOLS / "nano/hear", "--backend", "cpu", "--chip")
        self.assertEqual(asked.returncode, 0, asked.stderr)
        self.assertNotEqual(asked.stdout, run(TOOLS / "nano/hear", "--chip").stdout)

    def test_refusals(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "x.wav"
            self.assertNotEqual(run(TOOLS / "pocket-tts/say", "cosette", "Hello.", out).returncode, 0)
            self.assertNotEqual(run(TOOLS / "phonon/say", "Nobody", "Hello.", out).returncode, 0)
            self.assertFalse(out.exists())
            for tool in ("nano", "parakeet"):
                self.assertEqual(run(TOOLS / tool / "hear", out).returncode, 2)
                self.assertEqual(run(TOOLS / tool / "hear").returncode, 2)


class EngineVoiceTest(unittest.TestCase):
    def test_engine_routes_caches_and_hears(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run([PYTHON, "-B", "-c", SCENE, str(ENGINE)], cwd=tmp, env=OFFLINE,
                                    capture_output=True, text=True, timeout=600)
            self.assertEqual(result.returncode, 0, result.stderr)
            out = json.loads(result.stdout.splitlines()[-1])
            first, again = out["first"], out["again"]
            self.assertEqual(first[0]["text"], "Gus, don't look now.")
            self.assertEqual(first[0]["delivery"], "Gus. Don't look now.")
            self.assertTrue(first[0]["path"].startswith("library/vo/cache/pocket-marv-atlanta-clear-v1-"))
            self.assertTrue(first[1]["path"].startswith("library/vo/cache/phonon-harper-"))
            self.assertEqual([e["engine"] for e in first], ["pocket-tts 3.3.0", "ptts 0.9.0"])
            self.assertEqual([e["sha256"] for e in again], [e["sha256"] for e in first])
            self.assertEqual([words(text) for text, _ in out["heard"]], [words(e["text"]) for e in first])
            self.assertEqual([len(spoken) for _, spoken in out["heard"]], [len(e["text"].split()) for e in first])
            made = sorted(p.relative_to(tmp).as_posix() for p in Path(tmp).rglob("*") if p.is_file())
            self.assertEqual(made, sorted(e["path"] for e in first))


if __name__ == "__main__":
    unittest.main()
