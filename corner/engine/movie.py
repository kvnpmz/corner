"""Ordered movie pipeline. Workers only build geometry. The caller owns EGL."""
from collections import deque
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from contextlib import ExitStack, contextmanager
import ctypes
import multiprocessing
import os
from queue import Queue, ShutDown
from threading import current_thread, main_thread
import time

import numpy as np
from PIL import Image

import mesh_checks
from model import Mesh
import packed
import presets

WORKERS = 3
READBACKS = 3
SLOT_VERTICES = 120_000
_calls = ()


class NativeMesh(packed.StreamMesh):
    """Count successful C expansions, including mixed native/NumPy frames."""
    batches_expanded = 0

    def _expand(self, *args):
        used = super()._expand(*args)
        if used:
            NativeMesh.batches_expanded += 1
        return used


def _init_worker(prepare, batch, raw, capacity):
    global _prepare, _batch, _slots
    _prepare, _batch = prepare, batch
    _slots = np.frombuffer(raw, np.float32).reshape(capacity, SLOT_VERTICES, 12)


def _build(prepare, batch, frame, slot=None):
    NativeMesh.batches_expanded = 0
    layers = prepare(frame, batch)
    meshes = [layer["mesh"] for layer in layers if "mesh" in layer]
    blocks = [v for mesh in meshes for v in mesh.values()]
    count = sum(map(len, blocks))
    shared = (slot is not None and count <= len(slot) and
              all(v.dtype == np.float32 and v.shape == (len(v), 12) for v in blocks))
    if shared:
        start = 0
        layers = [dict(layer) for layer in layers]
        for layer in layers:
            if "mesh" not in layer:
                continue
            spans = {}
            for name, vertices in layer["mesh"].items():
                end = start + len(vertices)
                slot[start:end] = vertices
                spans[name] = (start, end)
                start = end
            layer["mesh"] = spans
    return frame, layers, count, shared, NativeMesh.batches_expanded


def _worker(slot, frame):
    return _build(_prepare, _batch, frame, _slots[slot])


def _fallback():
    if "fork" not in multiprocessing.get_all_start_methods():
        return "fork unavailable"
    if current_thread() is not main_thread():
        return "outside main thread"
    try:
        # A thread that has just finished takes a moment to leave, longer on a busy computer.
        patience = time.monotonic() + 1
        while len(tasks := os.listdir("/proc/self/task")) != 1:
            if time.monotonic() > patience:
                return f"multiple live threads ({len(tasks)}, task IDs {', '.join(tasks[:8])})"
            time.sleep(.002)
    except OSError:
        return "cannot check process threads"
    return None


def _call(i):
    return _calls[i]()


def apart(calls):
    """Give the answer of each call in order, worked out by forked processes where that is safe.

    Nothing may have opened a GPU stage yet. A failure is raised at its own place in the order.
    """
    global _calls
    calls = list(calls)
    count = min(mesh_checks.workers(), len(calls))
    if count < 2 or _fallback():
        yield from (call() for call in calls)
        return
    _calls = calls
    try:
        with multiprocessing.get_context("fork").Pool(count) as pool:
            yield from pool.imap(_call, range(len(calls)))
    finally:
        _calls = ()


def _scenes(stack, prepare, batch, frames, workers, stats):
    """Build these frames in this order. Start the pool before creating the first EGL context, even for a clip."""
    capacity = min(2 * workers, len(frames))
    if workers:
        ctx = multiprocessing.get_context("fork")
        raw = ctx.RawArray("f", capacity * SLOT_VERTICES * 12)
        slots = np.frombuffer(raw, np.float32).reshape(capacity, SLOT_VERTICES, 12)
        pool = stack.enter_context(ProcessPoolExecutor(
            workers, mp_context=ctx, initializer=_init_worker,
            initargs=(prepare, batch, raw, capacity)))
        jobs = deque(pool.submit(_worker, i, f) for i, f in enumerate(frames[:capacity]))

    def ordered():
        for i, f in enumerate(frames):
            result = jobs.popleft().result() if workers else _build(prepare, batch, f)
            frame, layers, count, shared, expanded = result
            if frame != f:
                raise RuntimeError(f"geometry out of order at {f}")
            stats["peakVertices"] = max(stats["peakVertices"], count)
            stats["nativeBatches"] += expanded
            if shared:
                stats["sharedFrames"] += 1
                slot = slots[i % capacity]
                for layer in layers:
                    for name, span in layer.get("mesh", {}).items():
                        layer["mesh"][name] = slot[slice(*span)]
            yield frame, layers
            if workers and i + capacity < len(frames):
                jobs.append(pool.submit(_worker, i % capacity, frames[i + capacity]))

    return ordered()


def _images(scope, scenes, draw, stats):
    """Queue RGBA downloads and consume each buffer before reusing it."""
    target = scope.small or scope.final
    w, h = size = target[0].size
    read = packed.reader(scope.ctx, size)
    stats["nativeRGB"] = read is not None
    flush = ctypes.CDLL("libGL.so.1").glFlush
    flush.argtypes, flush.restype = (), None
    pending = deque()

    def receive():
        f, buf = pending.popleft()
        image = read(buf) if read else Image.frombytes("RGB", size, buf.read(), "raw", "RGBX", 0, -1)
        return f, image

    with ExitStack() as stack:
        buffers = []
        for _ in range(stats["readbacks"]):
            buf = scope.ctx.buffer(reserve=4*w*h)
            stack.callback(buf.release)
            buffers.append(buf)
        for i, (f, layers) in enumerate(scenes):
            buf = buffers[i % len(buffers)]
            if draw(f, layers, readback=buf) is not None:
                raise RuntimeError("staging.draw must pass readback to the final Look.render call")
            flush()
            pending.append((f, buf))
            if len(pending) == len(buffers):
                yield receive()
        while pending:
            yield receive()


def picture(image):
    """A frame of the studio as an ordinary image. The encoder takes the raw pixels as they come."""
    return Image.frombytes("RGB", image.size, image.tobytes())


def _encode(frames, encoder, first, end):
    """Bound memory and wake the opposite side on either producer or encoder failure."""
    queue = Queue(maxsize=3)
    received = first

    def take(expected):
        nonlocal received
        frame, image = queue.get()
        if frame != expected or frame != received:
            raise RuntimeError(f"encoder expected {received}, got {frame} for {expected}")
        received += 1
        return image

    def consume():
        try:
            encoder(take)
            if received != end:
                raise RuntimeError("encoder stopped before the last frame")
        finally:
            queue.shutdown(immediate=True)

    with ThreadPoolExecutor(1, thread_name_prefix="corner-encode") as pool:
        future = pool.submit(consume)
        try:
            for item in frames:
                queue.put(item)
        except ShutDown:
            future.result()
            raise RuntimeError("encoder stopped early")
        finally:
            queue.shutdown()
        future.result()


def check_pipeline(stats, count):
    """Production movies must actually have run the ordered worker pipeline."""
    if (not isinstance(stats, dict) or stats.get("renderer") != "engine/movie.py@1"
            or stats.get("meshWorkers") != min(WORKERS, count)
            or stats.get("readbacks") != min(READBACKS, count)
            or stats.get("encoderThread") is not True or stats.get("workerFallback") is not None
            or stats.get("encodedFrames") != count):
        raise ValueError("missing or incomplete movie pipeline evidence, rebuild through corner build")


@contextmanager
def studio(play, frames, width, samples, *, strict=False):
    """Open the stage and draw these frames in this order, whatever they are.

    Yields (scope, images, stats), and images yields (frame, picture). Forked workers build the geometry
    ahead. They must exist before the first EGL context does, or else strict refuses and the caller builds it.
    """
    batch = NativeMesh if packed.mesh_type() is packed.StreamMesh else Mesh
    reused = play.make_cast(reuse_maps=True)
    reason = "stage already open" if getattr(play, "scope", None) is not None else _fallback()
    if strict and reason:
        raise ValueError(f"cannot start movie workers ({reason}). Open GL only in staging.stage, "
                         "leave imports single-threaded and use the forked runner")
    workers = 0 if reason else min(WORKERS, len(frames))
    stats = dict(renderer="engine/movie.py@1", meshWorkers=workers, readbacks=min(READBACKS, len(frames)),
                 nativeMesh=batch is NativeMesh, nativeBatches=0, sharedFrames=0, peakVertices=0,
                 encoderThread=False, reusedMaps=bool(reused), workerFallback=reason)
    with ExitStack() as stack:
        scenes = _scenes(stack, play.prepare, batch, frames, workers, stats)
        scope = play.stage(width, samples)
        if scope.samples != samples or scope.w != width:
            raise RuntimeError("stage changed requested width or MSAA")
        images = _images(scope, scenes, play.draw, stats)
        stack.callback(images.close)
        yield scope, images, stats


def encode(play, path, width, samples, first, end, mix, *, mode, observe=None, burn=None, production=False):
    """Use loaded play data and absolute frame numbers. Keep the existing encoder and presets.

    burn(image, frame) returns the picture with its subtitles. A movie for people always has it.
    """
    if not 0 <= first < end <= play.N:
        raise ValueError(f"invalid movie range [{first},{end})")
    if production and burn is None:
        raise ValueError("a production movie needs its subtitles, pass subtitles.load(folder).burn")
    started = time.monotonic()
    with studio(play, range(first, end), width, samples, strict=production) as (scope, frames, stats):
        stats.update(encoderThread=True, setupSeconds=time.monotonic() - started)

        def checked():
            for f, image in frames:
                if observe is not None:
                    observe(f, image)
                if f == end - 1 and scope.ctx.error != "GL_NO_ERROR":
                    raise RuntimeError("graphics error during movie render")
                yield f, image if burn is None else burn(image, f)

        def run(take):
            presets.encode(take, path, width, first, end, mix, mode=mode)

        _encode(checked(), run, first, end)
    stats["encodedFrames"] = end - first
    if production:
        check_pipeline(stats, end - first)
    stats["movieSeconds"] = time.monotonic() - started
    print(f"PASS pipeline workers={stats['meshWorkers']} readbacks={stats['readbacks']} "
          f"nativeBatches={stats['nativeBatches']} nativeRGB={stats['nativeRGB']} "
          f"reusedMaps={stats['reusedMaps']} seconds={stats['movieSeconds']:.2f}"
          + (f" serialGeometry={stats['workerFallback']}" if stats["workerFallback"] else ""), flush=True)
    return scope, stats
