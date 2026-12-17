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
            # Two rows of RGBA in GL order. Verify both flip and alpha removal.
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
            # Exercise wraparound and the oversized-frame fallback in the same pool.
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
        # The near vertex is below the top, but behind the edge. The
        # far vertices are high enough. Both edges still cut the table.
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
