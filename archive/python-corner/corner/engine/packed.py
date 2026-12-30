"""Optional native triangle expansion and RGB readback for the movie pipeline.

Compile once before the mesh workers fork. The private library is unlinked as soon as
it is loaded. NumPy remains the implementation for other layouts and platforms.
"""
import ctypes as ct
from functools import lru_cache
import math
import os
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from model import Mesh


@lru_cache(maxsize=1)
def library():
    if os.environ.get("CORNER_NUMPY") or not hasattr(os, "uname") or os.uname().machine != "x86_64":
        return None
    ptr, size, number = ct.c_void_p, ct.c_size_t, ct.c_double
    try:
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "packed.so"
            subprocess.run(
                ["cc", "-O3", "-march=native", "-ffp-contract=off", "-fno-math-errno",
                 "-shared", "-fPIC", Path(__file__).with_suffix(".c"), "-lm", "-o", out],
                check=True, capture_output=True,
            )
            lib = ct.CDLL(str(out))
    except (OSError, subprocess.CalledProcessError):
        return None
    lib.triangles.argtypes = [size, size, ptr, ptr, ptr, ptr, ptr, number, ct.c_int, ct.c_int,
                              number, ptr, ptr, ptr, ptr]
    lib.rgb24.argtypes = [size, size, ptr, ptr]
    return lib


@lru_cache(maxsize=1)
def mesh_type():
    """Keep the NumPy path when the local BLAS uses another dot product order."""
    if library() is None or not hasattr(math, "fma"):
        return Mesh
    rng = np.random.default_rng(42)
    a, b = rng.normal(size=(192, 3)), rng.normal(size=(3, 3))
    expected = [[math.fma(z, w, math.fma(y, v, x * u)) for u, v, w in b] for x, y, z in a]
    return StreamMesh if np.array_equal(a @ b.T, expected) else Mesh


class RGBFrame:
    """The movie encoder uses just size and tobytes. Retain one immutable RGB copy."""

    def __init__(self, size, pixels, minimum):
        self.size = size
        self.pixels = pixels
        self.minimum = minimum

    def tobytes(self):
        return self.pixels


def reader(ctx, size):
    """Read an ordered PBO once, including flip, alpha removal and Pillow L minimum."""
    lib = library()
    if lib is None or ctx.version_code < 450:
        return None
    gl = ct.CDLL("libGL.so.1")
    acquire = gl.glMapNamedBufferRange
    acquire.argtypes = (ct.c_uint, ct.c_ssize_t, ct.c_ssize_t, ct.c_uint)
    acquire.restype = ct.c_void_p
    release = gl.glUnmapNamedBuffer
    release.argtypes = (ct.c_uint,)
    release.restype = ct.c_ubyte
    w, h = size

    def read(buffer):
        rgb = np.empty(w * h * 3, np.uint8)
        ptr = acquire(buffer.glo, 0, w * h * 4, 1)
        if not ptr:
            raise RuntimeError("Cannot map RGBA readback")
        try:
            minimum = lib.rgb24(w, h, ptr, rgb.ctypes.data)
        finally:
            if not release(buffer.glo):
                raise RuntimeError("Corrupt RGBA readback")
        return RGBFrame(size, rgb.tobytes(), minimum)

    return read


class StreamMesh(Mesh):
    """Expand large triangle lists in corner order, retaining the original double precision.

    The native dot products match the three-column BLAS contraction on the Iris Xe host.
    Cross products, normal accumulation and interpolation must not contract.
    """

    def mesh(self, p, f, uv, c, tex="grain", soft=0.0, spec=0.0, n=None):
        if (n is None and type(f) is np.ndarray and f.ndim == 2 and f.shape[1] == 3
                and len(f) >= 128 and f.dtype == np.int64 and type(soft) in (float, np.float64)
                and self._expand(p, f, uv, c, tex, soft, spec)):
            return
        super().mesh(p, f, uv, c, tex, soft, spec, n)

    def _expand(self, p, f, uv, c, tex, soft, spec):
        lib = library()
        if lib is None:
            return False
        count = len(f)
        if not all(type(a) is np.ndarray and a.dtype == np.float64
                   for a in (p, uv, c, self.rot, self.pos)):
            return False
        rows = len(p)
        if (rows < 2 or p.shape != (rows, 3) or self.rot.shape != (3, 3) or self.pos.shape != (3,)
                or uv.shape not in ((rows, 2), (count, 3, 2))
                or c.shape not in ((rows, 3), (count, 3, 3))):
            return False
        tags = None
        if not np.isscalar(spec):
            if type(spec) is not np.ndarray or spec.shape != (rows,) or spec.dtype != np.float64:
                return False
            tags = np.require(spec, requirements=["C", "A"])
            spec = 0.
        p, f, uv, c, rot, pos = [
            a if a.flags.c_contiguous and a.flags.aligned else np.require(a, requirements=["C", "A"])
            for a in (p, f, uv, c, self.rot, self.pos)
        ]
        scratch = np.empty((rows + count, 3), np.float64)
        dst = np.empty((count * 3, 12), np.float32)
        ok = lib.triangles(
            rows, count, p.ctypes.data, f.ctypes.data, uv.ctypes.data, c.ctypes.data,
            tags.ctypes.data if tags is not None else None, spec, uv.ndim == 3, c.ndim == 3,
            soft, rot.ctypes.data, pos.ctypes.data, scratch.ctypes.data, dst.ctypes.data,
        )
        if ok:
            self.batches[tex].append(dst)
        return ok
