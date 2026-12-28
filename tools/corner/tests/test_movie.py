"""Pipeline ordering, native/portable equivalence, cache safety and failure propagation."""
import contextlib
from contextlib import ExitStack, chdir
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from common import TOOLS

sys.path.insert(0, str(TOOLS.parents[1] / "corner/engine"))
import numpy as np
from common import engine_context
with engine_context():
    import castmaps
    import kept
    import movie
    import packed
from model import Mesh


def geometry(f, batch):
    a = np.full((2, 12), f, dtype=np.float32)
    return [dict(mesh={"skin": a, "coat": -a}, uniforms={"pid": os.getpid()}), dict(mesh={"tie": a + 1})]


def broken(f, batch):
    if f == 4:
        raise ValueError("rig failed")
    return geometry(f, batch)


class Movies(unittest.TestCase):
    def test_new_master_over_checked_picture_matches_full_encode(self):
        import encode
        from PIL import Image
        from scipy.io import wavfile

        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            folder = Path(tmp)
            first, updated, full = (folder / (name + ".mp4") for name in ("first", "updated", "full"))
            mix, frames = folder / "mix.wav", 32
            audio = np.zeros((frames * 1600, 2), dtype=np.int16)
            wavfile.write(mix, 48000, audio)

            def draw(f):
                return Image.new("RGB", (90, 160), (f * 5, 9, 20))

            encode.encode(draw, first, 90, 0, frames, mix)
            audio[1600:1900] = 1024
            wavfile.write(mix, 48000, audio)
            encode.remix(first, updated, frames, mix)
            encode.encode(draw, full, 90, 0, frames, mix)
            self.assertNotEqual(first.read_bytes(), updated.read_bytes())
            self.assertEqual(full.read_bytes(), updated.read_bytes())

    def test_production_cannot_silently_render_sequentially(self):
        play = SimpleNamespace(N=10, make_cast=lambda **kw: False, scope=None)
        with patch.object(packed, "mesh_type", return_value=Mesh), \
                patch.object(movie, "_fallback", return_value="multiple live threads"):
            with self.assertRaisesRegex(ValueError, "needs its subtitles"):
                movie.encode(play, "test", 720, 4, 0, 10, "mix", mode="candidate", production=True)
            plain = dict(mode="candidate", burn=lambda image, f: image, production=True)
            with self.assertRaisesRegex(ValueError, "multiple live threads"):
                movie.encode(play, "test", 720, 4, 0, 10, "mix", **plain)
            play.scope = object()
            with self.assertRaisesRegex(ValueError, "stage already open"):
                movie.encode(play, "test", 720, 4, 0, 10, "mix", **plain)
        for count in (1, 2, 3, 10):
            report = dict(renderer="engine/movie.py@1", encodedFrames=count,
                          meshWorkers=min(count, 3), readbacks=min(count, 3), encoderThread=True)
            movie.check_pipeline(report, count)
            with self.assertRaisesRegex(ValueError, "pipeline evidence"):
                movie.check_pipeline(dict(report, meshWorkers=0), count)

    def test_default_player_builds_only_visible_actors_with_requested_batch(self):
        source = TOOLS / "templates/directed-v1/play.py"
        spec = importlib.util.spec_from_file_location("episode_play", source)
        player = importlib.util.module_from_spec(spec)
        calls = []
        actor = SimpleNamespace(
            paint=lambda k: {"key": k}, cast=lambda k, m: SimpleNamespace(bind=m),
            pose=lambda row, f: (row[0], f),
            build=lambda b, man, p: calls.append((type(b), man.bind["key"], p)),
            dress=lambda b, man, p: calls.append("dress"))
        with patch.dict(sys.modules, roster=SimpleNamespace(order="MG"), staging=SimpleNamespace()), \
                patch.object(castmaps.registry, "lookup", return_value=actor), \
                patch.object(castmaps.directed, "__file__", str(source.parents[2] / "engine/directed.py")):
            spec.loader.exec_module(player)
            player.cut = [{"visible": ["G"]}, {"visible": []}]
            player.curves = {"G": np.array([[0.], [0.]])}
            player.columns, player.silent = ["jaw"], {"G": [1.25, 0.]}
            self.assertFalse(player.make_cast(reuse_maps=True))
            self.assertEqual(player.prepare(0, movie.NativeMesh)[0]["bind"], {"key": "G"})
            self.assertEqual(player.prepare(1), [])
            self.assertEqual(calls, [(movie.NativeMesh, "G", (1.25, 0)), "dress"])

    def test_order_and_slot_reuse(self):
        for workers in (0, 3):
            if workers and movie._fallback():
                continue
            stats = dict(peakVertices=0, sharedFrames=0, nativeBatches=0)
            with ExitStack() as stack:
                seq = movie._scenes(stack, geometry, Mesh, range(11, 33), workers, stats)
                for expected, (f, layers) in zip(range(11, 33), seq, strict=True):
                    self.assertEqual(f, expected)
                    self.assertEqual(layers[0]["uniforms"]["pid"] != os.getpid(), bool(workers))
                    np.testing.assert_array_equal(layers[0]["mesh"]["skin"], f)
                    np.testing.assert_array_equal(layers[0]["mesh"]["coat"], -f)
                    np.testing.assert_array_equal(layers[1]["mesh"]["tie"], f + 1)
            self.assertEqual(stats["sharedFrames"], 22 if workers else 0)
            self.assertEqual(stats["peakVertices"], 6)

    def test_mesh_failure_propagates(self):
        stats = dict(peakVertices=0, sharedFrames=0, nativeBatches=0)
        with ExitStack() as stack, self.assertRaisesRegex(ValueError, "rig failed"):
            list(movie._scenes(stack, broken, Mesh, range(1, 15), 0 if movie._fallback() else 3, stats))

    def test_oversize_or_nonstandard_mesh_keeps_precision(self):
        for count, dtype in ((6, "f"), (2, "d")):
            array = np.full((count, 12), np.pi, dtype=dtype)
            _, layers, n, shared, _ = movie._build(
                lambda *_: [dict(mesh=dict(t=array))], Mesh, 8, np.empty((5, 12), "f"))
            self.assertFalse(shared)
            self.assertEqual(n, count)
            self.assertIs(layers[0]["mesh"]["t"], array)

    def test_any_frames_in_any_order_through_one_stage(self):
        drawn = []
        class Buffer:
            def __init__(self, *, reserve):
                pass
            def read(self):
                return self.payload
            def release(self):
                pass
        scope = SimpleNamespace(small=None, final=[SimpleNamespace(size=(1, 1))], samples=0, w=360,
                                ctx=SimpleNamespace(buffer=Buffer, error="GL_NO_ERROR"))
        def draw(f, layers, *, readback):
            drawn.append((f, layers[0]["mesh"]["skin"][0, 0]))
            readback.payload = bytes([f, 0, 0, 0])
        play = SimpleNamespace(make_cast=lambda reuse_maps: reuse_maps, prepare=geometry, draw=draw,
                               stage=lambda width, samples: scope)
        frames = [40, 3, 3, 17, 0, 90, 41, 5]
        packed.mesh_type()
        with patch.object(packed, "reader", return_value=None), patch.object(movie.ctypes, "CDLL"):
            with movie.studio(play, frames, 360, 0) as (stage, images, stats):
                self.assertIs(stage, scope)
                shown = [(f, movie.picture(im).getpixel((0, 0))[0]) for f, im in images]
            with movie.studio(play, [], 360, 0) as (_, images, _):
                self.assertEqual(list(images), [])
            with self.assertRaisesRegex(RuntimeError, "changed requested"):
                with movie.studio(play, frames, 720, 0):
                    pass
        self.assertEqual(shown, [(f, f) for f in frames])
        self.assertEqual(drawn, [(f, f) for f in frames])
        self.assertTrue(stats["reusedMaps"])

    def test_apart_keeps_order_and_places_each_failure(self):
        def fails():
            raise ValueError("third call")
        calls = [lambda i=i: (i, os.getpid()) for i in range(3)]
        for reason in (None, "one live thread too many"):
            with patch.object(movie, "_fallback", return_value=reason):
                found = list(movie.apart(calls))
                self.assertEqual([i for i, _ in found], [0, 1, 2])
                self.assertEqual(all(pid == os.getpid() for _, pid in found), bool(reason))
                answers = movie.apart([*calls[:2], fails, calls[2]])
                self.assertEqual([next(answers)[0], next(answers)[0]], [0, 1])
                with self.assertRaisesRegex(ValueError, "third call"):
                    next(answers)

    def test_no_fork_with_live_threads(self):
        with patch.object(movie.os, "listdir", return_value=["101", "102"]):
            self.assertIn("multiple live threads (2", movie._fallback())
        # One that has just finished gets a moment to leave.
        with patch.object(movie.os, "listdir", side_effect=[["101", "102"], ["101", "102"], ["101"]]):
            self.assertIsNone(movie._fallback())
        with patch.object(movie.os, "listdir", side_effect=OSError):
            self.assertTrue(movie._fallback())

    def test_native_geometry_matches_numpy(self):
        if packed.mesh_type() is not packed.StreamMesh:
            self.skipTest("native accelerator unavailable or BLAS order differs")
        rng = np.random.default_rng(16)
        p = rng.random((300, 3))
        f = rng.integers(0, len(p), (500, 3))
        uv, rgb = rng.random((len(p), 2)), rng.random((len(p), 3))
        def prepare(frame, batch):
            b = batch()
            b.mesh(p, f, uv, rgb, soft=.6)
            return [dict(mesh=b.pack())]
        _, native, _, _, uses = movie._build(prepare, movie.NativeMesh, 0)
        self.assertEqual(uses, 1)
        np.testing.assert_array_equal(native[0]["mesh"]["grain"], prepare(0, Mesh)[0]["mesh"]["grain"])

    def test_encoder_order_and_failures(self):
        main = threading.get_ident()
        def supply():
            for f in range(7, 42):
                self.assertEqual(threading.get_ident(), main)
                yield f, f
        def consume(get):
            self.assertNotEqual(threading.get_ident(), main)
            for f in range(7, 42):
                self.assertEqual(get(f), f)
        movie._encode(supply(), consume, 7, 42)
        with self.assertRaisesRegex(RuntimeError, "expected"):
            movie._encode([(10, 10)], consume, 7, 42)
        with self.assertRaisesRegex(RuntimeError, "before the last"):
            movie._encode(supply(), lambda get: get(7), 7, 42)
        def fail(get):
            raise OSError("pipe failed")
        with self.assertRaisesRegex(OSError, "pipe failed"):
            movie._encode(supply(), fail, 7, 42)
        def bad_frames():
            yield 7, 7
            raise ValueError("bad frame")
        with self.assertRaisesRegex(ValueError, "bad frame"):
            movie._encode(bad_frames(), consume, 7, 42)

    def test_portable_readback_order_flip_and_cleanup(self):
        buffers = []
        class Buffer:
            def __init__(self, *, reserve):
                self.live = True
                buffers.append(self)
            def read(self):
                return self.payload
            def release(self):
                self.live = False
        scope = SimpleNamespace(small=None, final=[SimpleNamespace(size=(1, 2))],
                                ctx=SimpleNamespace(buffer=Buffer))
        def draw(f, layers, *, readback):
            readback.payload = bytes([f, 4, 5, 0, f + 1, 6, 7, 0])
        stats = dict(readbacks=3)
        with patch.object(packed, "reader", return_value=None), patch.object(movie.ctypes, "CDLL"):
            items = list(movie._images(scope, ((i, []) for i in range(8, 24)), draw, stats))
            with self.assertRaisesRegex(RuntimeError, "readback"):
                list(movie._images(scope, [(1, [])], lambda *a, **k: 1, stats))
        self.assertEqual(len(buffers), 6)
        self.assertTrue(all(not b.live for b in buffers))
        self.assertFalse(stats["nativeRGB"])
        self.assertEqual([f for f, _ in items], list(range(8, 24)))
        for f, image in items:
            self.assertEqual(image.tobytes(), bytes([f + 1, 6, 7, f, 4, 5]))


class PaintedMaps(unittest.TestCase):
    def test_cache_integrity_inputs_and_bypass(self):
        with tempfile.TemporaryDirectory() as folder, chdir(folder), ExitStack() as stack:
            from common import stamped
            stamped(Path.cwd(),18)
            stack.enter_context(patch.dict(os.environ,CORNER_SLOT="episodes/part18"))
            Path("episodes/part18/direction.json").write_text(json.dumps({"inputs": {"engine/art.py": "one"}}))
            Path("library/cast").mkdir(parents=True)
            asset = Path("library/cast/source.png")
            asset.write_bytes(b"paint")
            paints = []
            def paint(k):
                paints.append(k)
                palette.PLAIN[k] = np.full((2, 2, 3), 8, "B")
                return dict(key=k)
            def actors(**kwargs):
                palette.LIBRARY.clear()
                palette.PLAIN.clear()
                data, hit = castmaps.build("MG", palette, reuse_maps=True, **kwargs)
                self.assertEqual(data, {k: k for k in "MG"})
                self.assertEqual(set(palette.PLAIN), set("MG"))
                return hit
            palette = SimpleNamespace(SEED={"M": 16}, LIBRARY={}, PLAIN={},
                                      shared=lambda: palette.LIBRARY.update(base=np.ones((4, 4, 3))))
            actor = SimpleNamespace(paint=paint, cast=lambda k, m: m["key"])
            stack.enter_context(patch.object(castmaps.registry, "lookup", return_value=actor))
            stack.enter_context(patch.dict(os.environ, CORNER_REPAINT=""))
            self.assertFalse(actors())
            self.assertTrue(actors())
            self.assertEqual(len(paints), 2)
            receipt = Path("episodes/part18/direction.json")
            receipt.unlink()
            self.assertFalse(actors(inputs={"engine/art.py": "preview"}))
            self.assertFalse(receipt.exists())
            receipt.write_text(json.dumps({"inputs": {"engine/art.py": "one"}}))
            self.assertTrue(actors(inputs={"engine/art.py": "preview"}))
            self.assertFalse(actors())
            palette.SEED["M"] += 1
            self.assertFalse(actors())
            asset.write_bytes(b"new")
            self.assertFalse(actors())
            Path("episodes/part18/direction.json").write_text(json.dumps({"inputs": {"engine/art.py": "two"}}))
            self.assertFalse(actors())
            self.assertTrue(actors())
            path = castmaps.CACHE
            hidden = Path("library/secret.png")
            hidden.write_bytes(b"not declared")
            palette.shared = lambda: palette.LIBRARY.update(base=np.full((4, 4, 3), len(hidden.read_bytes())))
            palette.SEED["M"] += 1
            for _ in range(2):
                with contextlib.redirect_stdout(io.StringIO()) as said:
                    self.assertFalse(actors())
                self.assertIn("painting reads library/secret.png", said.getvalue())
            palette.shared = lambda: palette.LIBRARY.update(base=np.ones((4, 4, 3)))
            palette.SEED["M"] -= 1
            self.assertTrue(actors())
            with np.load(path, allow_pickle=False) as archive:
                arrays = dict(archive)
            arrays["plain_M"] *= 0
            np.savez(path, **arrays)
            self.assertFalse(actors())
            path.write_bytes(b"truncated")
            self.assertFalse(actors())
            for name in ("CORNER_REPAINT", "CORNER_FRESH"):
                with patch.dict(os.environ, {name: "1"}):
                    self.assertFalse(actors())
            self.assertTrue(actors())
            count = len(paints)
            self.assertTrue(castmaps.build("MG", palette, reuse_maps=True)[1])
            self.assertEqual(len(paints), count)
            palette.SEED["M"] += 1
            self.assertFalse(castmaps.build("MG", palette, reuse_maps=True)[1])
            self.assertEqual(len(paints), count + 2)
            palette.SEED["M"] -= 1
            path.rename("outside")
            path.symlink_to(Path("outside").resolve())
            with self.assertRaisesRegex(ValueError, "unlinked"):
                actors()


class KeptAnswers(unittest.TestCase):
    def setUp(self):
        self.asked = []
        self.enterContext(chdir(self.enterContext(tempfile.TemporaryDirectory())))
        self.enterContext(patch.object(kept, "FOLDER", Path("work/tmp/cache")))
        self.enterContext(patch.dict(os.environ, CORNER_FRESH=""))

    def heard(self, judge, *items):
        """How many of these items had to be asked. Every answer must fit its item."""
        def ask(new):
            self.asked.append([items[i] for i in new])
            return [dict(heard=items[i].upper()) for i in new]

        found, count = kept.answers("heard", judge, items, ask)
        self.assertEqual([row["heard"] for row in found], [item.upper() for item in items])
        return count

    def test_only_new_bytes_and_new_judges_are_asked(self):
        self.assertEqual(self.heard("one", "a", "b"), 2)
        self.assertEqual(self.heard("one", "b", "c", "a"), 1)
        self.assertEqual(self.asked, [["a", "b"], ["c"]])
        self.assertEqual(self.heard("two", "a"), 1)
        store = Path("work/tmp/cache/heard.json")
        data = json.loads(store.read_text())
        data["answers"][next(iter(data["answers"]))]["heard"] = "SOMETHING ELSE"
        store.write_text(json.dumps(data))
        self.assertEqual(self.heard("one", "a", "b"), 2)
        store.write_text("cut off")
        self.assertEqual(self.heard("one", "a"), 1)
        with self.assertRaisesRegex(ValueError, "zip"):
            kept.answers("heard", "one", ["x", "y"], lambda new: ["only one"])
        self.assertEqual(self.heard("one", "a", "x"), 1)

    def test_an_answer_still_in_use_is_never_dropped(self):
        with patch.object(kept, "MOST", 3):
            for item in "abcd":
                self.heard("one", item)
            self.assertEqual(self.heard("one", "a", "e", "a"), 1)
            self.assertEqual(self.heard("one", "f"), 1)
            self.assertEqual(self.heard("one", "a", "e", "d", "f"), 0)
            self.assertEqual(self.heard("one", "b"), 1)
            self.assertEqual(self.heard("one", *"mnopqr"), 6)
            self.assertEqual(self.heard("one", *"mnopqr"), 0)

    def test_a_fresh_check_asks_again_and_forgets_nothing_else(self):
        self.heard("one", "a", "b")
        with patch.dict(os.environ, CORNER_FRESH="1"):
            self.assertEqual(self.heard("one", "a"), 1)
        self.assertEqual(self.heard("one", "a", "b"), 0)

    def test_duplicate_misses_are_asked_once(self):
        self.assertEqual(self.heard("v1", "x", "y", "x", "y", "z"), 3)
        self.assertEqual(self.asked, [["x", "y", "z"]])
        self.assertEqual(self.heard("v1", "x", "w", "w"), 1)
        with patch.dict(os.environ, CORNER_FRESH="1"):
            self.assertEqual(self.heard("v1", "y", "y"), 1)
        self.assertEqual(self.heard("v2", "x", "x"), 1)
        self.assertEqual(kept.answers("blender", "v1", ["x", "x"], lambda new: list(new)), ([1, 1], 2))
