"""Run with python3 -m unittest tools.test_video_check. Requires EGL and the project venv."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


TOOL = Path(__file__).with_name("video_check.py").resolve()

PLAY = """
from pathlib import Path
import json
import moderngl
from PIL import Image
from builder import level

print("renderer startup noise")
N = 64
shots = json.loads(Path("trial/shots.json").read_text())["shots"]

def setup(width, samples):
    global ctx, fb, vao
    assert (width, samples) == (180, 0)
    ctx = moderngl.create_standalone_context(backend="egl")
    fb = ctx.simple_framebuffer((width, 320))
    program = ctx.program(vertex_shader='''#version 330
        void main() {
            vec2 pos = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
            gl_Position = vec4(pos * 2.0 - 1.0, 0, 1);
        }''', fragment_shader=Path("shared/paint.frag").read_text())
    vao = ctx.vertex_array(program, [])

def data():
    global cut
    cut = [s for s in shots for _ in range(s["start"], s["end"])]

def render(f):
    fb.use()
    fb.clear()
    if f < level:
        vao.render(vertices=3)
    return Image.frombytes("RGB", fb.size, fb.read())
"""

FRAGMENT = """#version 330
out vec4 color;
void main() { color = vec4(gl_FragCoord.x / 180.0, 0, 0, 1); }
"""

RULES = """
def properties(play, st):
    def geometry(n):
        assert n < 17, "overlap"
    return {"geometry": (st.integers(0, 100), geometry)}

def frames(play):
    return [11]

def check_frame(play, f, image):
    assert image.getpixel((179, 0))[0] > 200
"""


class Preflight(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.env = dict(os.environ, XDG_CACHE_HOME=str(self.root / "cache"))
        self.ep = self.root / "trial"
        self.ep.mkdir()
        (self.root / "shared").mkdir()
        (self.ep / "run").write_text('export PYTHONPATH=shared:trial\nexec python3 "$@"\n')
        self.builder = self.ep / "builder.py"
        self.builder.write_text("level = 64\n")
        self.shader = self.root / "shared/paint.frag"
        self.shader.write_text(FRAGMENT)
        (self.ep / "play.py").write_text(PLAY)
        self.board = self.ep / "shots.json"
        self.board.write_text(
            json.dumps(
                {
                    "frames": 64,
                    "shots": [{"id": "a", "start": 0, "end": 27}, {"id": "b", "start": 27, "end": 64}],
                }
            )
        )

    def call(self, *args, fail=False):
        proc = subprocess.run(
            [sys.executable, TOOL, "trial", "--root", self.root, *args],
            env=self.env,
            capture_output=True,
            text=True,
            timeout=40,
        )
        self.assertEqual(proc.returncode, int(fail), proc.stdout + proc.stderr)
        self.assertEqual(proc.stderr, "")
        self.assertEqual(len(proc.stdout.splitlines()), 1, proc.stdout)
        self.assertTrue(proc.stdout.startswith("FAIL " if fail else "PASS "), proc.stdout)
        return proc.stdout

    def write_clock_case(self, fps, rate, events):
        board = {
            "frames": 64,
            "fps": fps,
            "rate": rate,
            "shots": [{"id": "a", "start": 0, "end": 27}, {"id": "b", "start": 27, "end": 64}],
        }
        self.board.write_text(json.dumps(board))
        (self.ep / "performance.json").write_text(json.dumps(events))
        (self.ep / "board.py").write_text(f"BOARD = {board!r}\n\ndef compose(events):\n    return BOARD\n")
        (self.ep / "play.py").write_text(
            PLAY + f"\nB={dict(frames=64, fps=fps, rate=rate)!r}\nevents={events!r}\n"
        )

    def test_cache_and_gpu(self):
        self.assertIn("frames=", self.call())
        self.assertIn("cached", self.call())
        self.assertNotIn("cached", self.call("--force"))
        stamp = self.builder.stat().st_mtime_ns
        self.builder.write_text("level = 27\n")
        os.utime(self.builder, ns=(stamp, stamp))
        self.assertIn("solid frame", self.call(fail=True))
        self.assertIn("solid frame", self.call("--replay", fail=True))
        self.builder.write_text("level = 64\n")
        self.assertIn("replay", self.call("--replay"))
        self.assertIn("frames=", self.call())
        self.shader.write_text(FRAGMENT + "\nbroken shader")
        self.assertIn("GLSL", self.call(fail=True))
        self.assertIn("GLSL", self.call(fail=True))
        self.shader.write_text(FRAGMENT)
        self.assertIn("frames=", self.call())
        self.assertNotIn("cached", self.call("--deep"))
        self.assertNotIn("cached", self.call("--frames", "3"))
        self.assertIn("invalid probe", self.call("--frames", "64", fail=True))

    def test_rules_shrink_and_replay(self):
        rules = self.ep / "preflight.py"
        rules.write_text(RULES)
        self.assertIn("property=geometry case=17", self.call(fail=True))
        self.assertIn("property=geometry case=17", self.call("--replay", fail=True))
        rules.write_text(RULES.replace("n < 17", "n <= 100"))
        self.assertIn("examples=1 frames=0", self.call("--replay"))
        self.assertIn("frames=", self.call())
        rules.write_text(
            RULES.replace("n < 17", "n <= 100").replace("assert image", "assert f != 11 and image")
        )
        self.assertIn("frame=11", self.call(fail=True))

    def test_gap_and_missing_episode(self):
        self.assertIn("no saved counterexamples", self.call("--replay", fail=True))
        self.board.write_text(self.board.read_text().replace('"start": 0', '"start": 1'))
        self.assertIn("expected_start=0 start=1", self.call(fail=True))
        (self.ep / "play.py").unlink()
        self.assertIn("missing", self.call(fail=True))

    def test_fractional_gap_clock(self):
        events = [
            dict(id="x", speaker="V", start=0, end=8, samples=14700, startSample=0, endSample=14700),
            dict(id="y", speaker="V", start=8, end=14, samples=11025, startSample=14700, endSample=25725),
        ]
        self.write_clock_case(24, 44100, events)
        self.assertIn("frames=", self.call("--force"))

        for event in events:
            event.pop("startSample", None)
            event.pop("endSample", None)
        self.write_clock_case(24, 44100, events)
        self.assertIn("frames=", self.call("--force"))

        events[1].update(startSample=14701, endSample=25725)
        self.write_clock_case(24, 44100, events)
        self.assertIn("sample clock", self.call("--force", fail=True))

    def test_integer_gap_clock(self):
        events = [
            dict(id="x", speaker="V", start=0, end=8, samples=12800, startSample=0, endSample=12800),
            dict(id="y", speaker="V", start=8, end=14, samples=9600, startSample=12800, endSample=22400),
        ]
        self.write_clock_case(30, 48000, events)
        self.assertIn("frames=", self.call("--force"))

    def test_discovered_dependencies(self):
        folder = self.root / "assets"
        folder.mkdir()
        (self.ep / "preflight.py").write_text(
            "from pathlib import Path\n"
            'def inputs():return Path("assets").glob("*.txt")\n'
            'def frames(play):return [66] if Path("assets/added.txt").exists() else []\n'
        )
        self.call()
        self.assertIn("cached", self.call())
        (folder / "added.txt").write_text("new")
        self.assertIn("invalid probe", self.call(fail=True))
        (folder / "added.txt").unlink()
        self.assertNotIn("cached", self.call())

    def test_renderer_agrees_with_edit(self):
        (self.ep / "play.py").write_text(PLAY + '\nshots[1]["id"]="stale"\n')
        self.assertIn("disagrees", self.call(fail=True))

    def test_all_cut_entries(self):
        (self.ep / "play.py").write_text(
            PLAY.replace("def render(f):", "    cut[13] = shots[1]\ndef render(f):")
        )
        self.assertIn("frame=13", self.call(fail=True))

    def test_one_line_compose(self):
        (self.ep / "performance.json").write_text(
            json.dumps([dict(id="x", speaker="V", start=1, end=2, samples=1600)])
        )
        (self.ep / "board.py").write_text("def compose(events):return {}\n")
        self.assertIn("stale shots", self.call(fail=True))

    def test_clock_with_duplicate_ids(self):
        (self.ep / "performance.json").write_text(
            json.dumps([dict(id="x", speaker="V", start=i, end=i + 1, samples=1600) for i in (1, 3)])
        )
        self.assertIn("duplicate performance", self.call(fail=True))

    def test_corrupt_cache(self):
        self.call()
        next((self.root / "cache").rglob("pass.json")).write_text("[]")
        self.assertNotIn("cached", self.call())

    def test_numpy_boolean(self):
        (self.ep / "preflight.py").write_text(
            "import numpy as np\ndef check_frame(play, f, image): return np.bool_(f != 63)\n"
        )
        self.assertIn("frame=63", self.call(fail=True))

    def test_bad_camera_vector(self):
        (self.ep / "play.py").write_text(PLAY + "\nlenses=[([1,0],[0,0],60)] * N\n")
        self.assertIn("camera", self.call(fail=True))

    def test_invalid_live_clock(self):
        (self.ep / "play.py").write_text(PLAY + "\nevents=[dict(id='line',start=8,end=11,samples=45)]\n")
        self.assertIn("sample clock", self.call(fail=True))

    def test_hook_cannot_be_shadowed(self):
        (self.root / "shared/preflight.py").write_text("def frames(play):return [0]\n")
        (self.ep / "preflight.py").write_text(
            "def frames(play):return [11]\n"
            "def check_frame(play, f, image):assert f != 11, 'actual episode hook'\n"
        )
        self.assertIn("actual episode hook", self.call(fail=True))

    def test_subframe_mismatch(self):
        event = dict(id="first", speaker="V", start=2, end=3, samples=400, startSample=3200)
        (self.ep / "performance.json").write_text(json.dumps([event]))
        event["startSample"] += 120
        (self.ep / "play.py").write_text(PLAY + f"\nevents=[{event!r}]\n")
        self.assertIn("disagrees", self.call(fail=True))

    def test_silent_clock(self):
        # A silent edit has neither a performance manifest nor play.events.
        original = json.loads(self.board.read_text())
        self.board.write_text(json.dumps(dict(original, fps=24, rate=44100)))
        live = {"frames": 64, "fps": 24, "rate": 44100}

        def render_clock(fields):
            (self.ep / "play.py").write_text(PLAY + f"\nB={fields!r}\n")

        render_clock(live)
        self.call()
        for key, value in [("fps", 30), ("rate", 48000), ("frames", 65)]:
            with self.subTest(key=key):
                render_clock(dict(live, **{key: value}))
                result = self.call("--force", fail=True)
                self.assertIn(key if key != "frames" else "totals", result)
        # Keep the live N and B consistent, but give the prepared edit
        # a different total. This exercises the independent span check.
        with self.subTest(key="prepared total"):
            render_clock(live)
            p = self.ep / "play.py"
            p.write_text(p.read_text() + "\nshots[-1]['end']=64\n")
            wrong = dict(original, frames=65, fps=24, rate=44100)
            wrong["shots"][-1]["end"] = 65
            self.board.write_text(json.dumps(wrong))
            self.assertIn("prepared edit", self.call("--force", fail=True))
            original["shots"][-1]["end"] = 64
        with self.subTest(key="implicit clock"):
            self.board.write_text(json.dumps(original))
            render_clock(live)
            self.assertIn("prepared", self.call("--force", fail=True))
            self.board.write_text(json.dumps(dict(original, fps=24, rate=44100)))
            render_clock({"frames": 64})
            self.assertIn("prepared", self.call("--force", fail=True))
        with self.subTest(key="zero"):
            render_clock(dict(live, fps=0))
            self.board.write_text(json.dumps(dict(original, fps=0, rate=44100)))
            self.assertIn("fps", self.call("--force", fail=True))

    def test_orphan_sample_boundaries(self):
        base = dict(id="tick", speaker="V", start=2, end=3)
        perf = self.ep / "performance.json"
        for fields in (dict(), dict(startSample=3200, samples=1600, endSample=4800)):
            perf.write_text(json.dumps([dict(base, **fields)]))
            self.call()
        for fields in (dict(endSample=4800), dict(startSample=3200), dict(startSample=3200, endSample=4800)):
            with self.subTest(fields=fields):
                perf.write_text(json.dumps([dict(base, **fields)]))
                self.assertIn("samples", self.call("--force", fail=True))
        perf.unlink()
        (self.ep / "play.py").write_text(PLAY + "\nevents=" + repr([dict(base, endSample=4800)]) + "\n")
        self.assertIn("samples", self.call(fail=True))
