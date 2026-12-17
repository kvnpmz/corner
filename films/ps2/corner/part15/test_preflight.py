"""Failure cases for the live registry and join/contact checks."""
import unittest
from unittest.mock import patch
from types import SimpleNamespace
import numpy as np
from exhaustive import hits,paired,clipped_y
import play,registry
from table_render import images


class Readback(unittest.TestCase):
    def test_buffer_order_and_cleanup(self):
        buffers = []

        def allocate(reserve):
            self.assertEqual(reserve, 8)
            buf = SimpleNamespace(released=False)
            buf.read = lambda: buf.value
            buf.release = lambda: setattr(buf, "released", True)
            buffers.append(buf)
            return buf

        def render(layers, f, common, readback):
            readback.value = bytes((255, 0, 0, 42, f, 1, 2, 99))

        scope = SimpleNamespace(ctx=SimpleNamespace(buffer=allocate), small=None,
                                final=(SimpleNamespace(size=(1, 2)),), render=render)
        with patch.object(play, "fixed", [], create=True), patch.object(play, "lenses", range(5), create=True):
            for count in (1, 2, 5):
                scenes = ((i, [], {}) for i in range(count))
                frames = [(i, im.tobytes()) for i, im in images(scope, scenes, 2)]
                self.assertEqual(frames, [(i, bytes((i, 1, 2, 255, 0, 0))) for i in range(count)])

            def failure():
                yield 0, [], {}
                raise ValueError("mesh failure")

            with self.assertRaisesRegex(ValueError, "mesh failure"):
                list(images(scope, failure(), 2))
        self.assertTrue(all(buf.released for buf in buffers))


class Pipeline(unittest.TestCase):
    def test_worker_slots(self):
        from contextlib import ExitStack
        import table_render as table

        def fake(f):
            v = np.full((1 if f % 3 else 7, 12), f, np.float32)
            return f, [dict(mesh={"x": v, "y": v + 1})], {"f": f}

        with patch.object(table, "scene", fake), patch.object(table, "SLOT_VERTICES", 4), ExitStack() as stack:
            for f, (actual, layers, common) in enumerate(table._scenes(stack, 2, 15)):
                self.assertEqual((actual, common), (f, {"f": f}))
                expected = fake(f)[1][0]["mesh"]
                for k, v in layers[0]["mesh"].items():
                    np.testing.assert_array_equal(v, expected[k])

    def test_encoder_order_and_failures(self):
        from PIL import Image
        from table_render import _encode

        def frames(fail=None):
            for f in range(10):
                if f == fail:
                    raise ValueError("draw failed")
                yield f, Image.new("RGB", (1, 1), (f, f, f))

        def consume(receive, movie, width, start, end, mix):
            for f in range(start, end):
                self.assertEqual(receive(f).getpixel((0, 0)), (f, f, f))

        def broken(receive, *args):
            receive(0)
            raise BrokenPipeError("pipe failed")

        def failed(*args):
            raise OSError("startup failed")

        self.assertEqual(_encode(frames(), consume, None, 1, 10), list(range(10)))
        with self.assertRaisesRegex(ValueError, "draw failed"):
            _encode(frames(2), consume, None, 1, 10)
        with self.assertRaisesRegex(BrokenPipeError, "pipe failed"):
            _encode(frames(), broken, None, 1, 10)
        with self.assertRaisesRegex(RuntimeError, "stopped before"):
            _encode(frames(), lambda *args: None, None, 1, 10)
        with self.assertRaisesRegex(OSError, "startup failed"):
            _encode(frames(), failed, None, 1, 10)


class Acceleration(unittest.TestCase):
    def test_triangle_layouts(self):
        import model, packed

        if packed.mesh_type() is model.Mesh:
            self.skipTest("Native packer unavailable")
        rng = np.random.default_rng(42)
        p = rng.normal(size=(192, 3))
        f = rng.integers(len(p), size=(3, 257)).T
        f[1] = f[0, 0]
        for uv_rows, color_rows in ((p.shape[:1], f.shape), (f.shape, p.shape[:1])):
            uv = rng.random((*uv_rows, 2))
            c = rng.normal(size=(*color_rows, 3))
            tags = rng.normal(size=(len(p), 2))[:, 0]
            expected, actual = model.Mesh(), packed.StreamMesh()
            expected.rot = actual.rot = model.ry(22.5)
            expected.pos = actual.pos = p[3]
            expected.mesh(p, f, uv, c, "test", .85, tags)
            self.assertTrue(actual._expand(p, f, uv, c, "test", .85, tags))
            self.assertEqual(expected.pack()["test"].tobytes(), actual.pack()["test"].tobytes())
        f[0, 0] = len(p)
        with self.assertRaises(IndexError):
            packed.StreamMesh().mesh(p, f, uv, c)

    def test_readback(self):
        import packed
        from PIL import Image

        lib = packed.library()
        if lib is None:
            self.skipTest("Native RGB conversion unavailable")
        rng = np.random.default_rng(309)
        for w in (1, 359, 360, 720, 721):
            rgba = rng.integers(0, 256, (9, w, 4), dtype=np.uint8)
            image = Image.frombytes("RGB", (w, 9), rgba.tobytes(), "raw", "RGBX", 0, -1)
            rgb = np.empty((9, w, 3), np.uint8)
            minimum = lib.rgb24(w, 9, rgba.ctypes.data, rgb.ctypes.data)
            self.assertEqual(image.tobytes(), rgb.tobytes())
            self.assertEqual(image.convert("L").getextrema()[0], minimum)

    def test_map_cache(self):
        import tempfile
        from pathlib import Path
        from characters import men, map_cache

        with tempfile.TemporaryDirectory(dir="out/part15/tmp") as tmp:
            path = Path(tmp).resolve() / "maps.npz"
            maps = {"test": np.eye(3)}
            with (patch.object(map_cache, "CACHE", path),
                  patch.object(men, "LIBRARY", maps), patch.object(men, "PLAIN", {})):
                map_cache.save("first", {"M": SimpleNamespace(materials={"eye": "eyeM"})})
                maps.clear()
                self.assertIsNone(map_cache.load("second"))
                self.assertFalse(maps)
                self.assertEqual(map_cache.load("first"), {"M": {"eye": "eyeM"}})
                np.testing.assert_array_equal(maps["test"], np.eye(3))
                path.write_bytes(b"truncated")
                self.assertIsNone(map_cache.load("first"))


class Rules(unittest.TestCase):
    def test_cast(self):
        self.assertEqual(set(registry._registered),set("MG"))
        self.assertIsNone(registry.lookup("H"))
        with self.assertRaises(ValueError):
            registry.register("M",registry.lookup("M"))
        with self.assertRaisesRegex(TypeError,"dress/3"):
            registry.register("?",SimpleNamespace(__name__="broken",dress=lambda:None))
        self.assertIsNone(registry.lookup("?"))

    def test_table_edge(self):
        tri=np.array([[[0.,-.04,-.01],[1.,.002,.03],[0.,.002,.03]]])
        self.assertAlmostEqual(clipped_y(tri,0).min(),-.0295)
        self.assertTrue(np.all(clipped_y(tri,.04).size==0))

    def test_intersection(self):
        p=np.array([[[0.,0,0],[1,0,0],[0,1,0]]])
        q=np.array([[[.2,.2,-1],[.2,.2,1],[0,2,1]]])
        self.assertTrue(hits(p,q))
        self.assertFalse(hits(p,q+3))
        self.assertEqual(paired(p[0],p[0,::-1]),0)
        self.assertGreater(paired(p[0],p[0]+.001),1e-9)

if __name__=="__main__":
    unittest.main()
