"""Two review sizes. Keep engine and performance fingerprints with each movie."""

from collections import deque
from pathlib import Path
import shutil
from readings import OUT, HERE, sound
import encode, play
from preflight import inputs
from gates import verify

# Measured on the full 309-frame Iris Xe cut. Size each queue independently.
WORKERS = 3
READBACKS = 3
# Two costumes of about 7500 triangles each. Larger frames use ordinary process results.
SLOT_VERTICES = 48000


def sources():
    root = HERE.parent
    paths = [Path(p) for p in inputs()]
    for folder in (HERE, play.ENGINE):
        paths.extend(
            p
            for p in folder.rglob("*")
            if p.is_file()
            and "runtime" not in p.parts
            and (p.suffix in (".py", ".glsl", ".json", ".toml", ".txt") or p.name == "run")
        )
    paths.append(Path("build_part15.sh"))
    return {str(p.resolve().relative_to(root)): sound.digest(p) for p in paths}


def scene(frame):
    """Only ordinary arrays and uniforms cross the process boundary."""
    layers, common, _ = play.prepare(play.rows(frame), frame)
    return frame, layers, common


def _init_meshes(raw):
    """The fork pool shares vertex storage only. Bindings and uniforms travel with the result."""
    import numpy as np

    global _slots
    _slots = np.frombuffer(raw, np.float32).reshape(-1, SLOT_VERTICES, 12)


def _prepare(frame):
    _, layers, common = scene(frame)
    slot = _slots[frame % len(_slots)]
    if sum(len(v) for layer in layers for v in layer["mesh"].values()) <= len(slot):
        start = 0
        for layer in layers:
            for name, vertices in layer["mesh"].items():
                end = start + len(vertices)
                slot[start:end] = vertices
                layer["mesh"][name] = (start, end)
                start = end
    return frame, layers, common


def _scenes(stack, workers, count):
    """Start workers before EGL. Reuse a slot only after the parent has uploaded its frame."""
    from concurrent.futures import ProcessPoolExecutor
    from multiprocessing import get_context
    import numpy as np

    ctx = get_context("fork")
    capacity = 2 * workers
    raw = ctx.RawArray("f", capacity * SLOT_VERTICES * 12)
    slots = np.frombuffer(raw, np.float32).reshape(capacity, SLOT_VERTICES, 12)
    pool = stack.enter_context(ProcessPoolExecutor(
        workers, mp_context=ctx, initializer=_init_meshes, initargs=(raw,)
    ))
    # Submit here, outside the generator. Forking on the first next() would inherit EGL.
    jobs = deque(pool.submit(_prepare, i) for i in range(min(count, capacity)))

    def ordered():
        for i in range(count):
            frame, layers, common = jobs.popleft().result()
            assert frame == i
            slot = slots[i % capacity]
            for layer in layers:
                for name, span in layer["mesh"].items():
                    if isinstance(span, tuple):
                        layer["mesh"][name] = slot[slice(*span)]
            yield frame, layers, common
            if i + capacity < count:
                jobs.append(pool.submit(_prepare, i + capacity))

    return ordered()


def images(scope, scenes, depth):
    """Keep at most depth readbacks in flight. Each buffer is consumed before reuse."""
    import ctypes
    from PIL import Image

    flush = ctypes.CDLL("libGL.so.1").glFlush
    flush.argtypes = ()
    flush.restype = None
    target = scope.small or scope.final
    size = target[0].size
    buffers = [scope.ctx.buffer(reserve=4 * size[0] * size[1]) for _ in range(depth)]
    pending = deque()

    def receive():
        frame, buf = pending.popleft()
        image = Image.frombytes("RGB", size, buf.read(), "raw", "RGBX", 0, -1)
        return frame, image

    try:
        for expected, (frame, layers, common) in enumerate(scenes):
            assert frame == expected
            buf = buffers[frame % depth]
            # Both figures are opaque. Reject covered room samples in the depth test.
            layers.append(dict(draws=play.fixed))
            scope.render(layers, play.lenses[frame], common, readback=buf)
            flush()  # Let Mesa start the readback while the CPU handles the previous frame.
            pending.append((frame, buf))
            if len(pending) == depth:
                yield receive()
        while pending:
            yield receive()
    finally:
        for buf in buffers:
            buf.release()


def _encode(frames, encoder, movie, width, count):
    """Feed the original encoder in order on one thread. Keep all GL calls on the caller."""
    from concurrent.futures import ThreadPoolExecutor
    from queue import Queue, ShutDown
    from threading import Event

    queue = Queue(maxsize=3)
    ready = Event()
    minima = []
    received = 0

    def receive(f):
        nonlocal received
        if not received:
            ready.set()
        frame, image = queue.get()
        assert frame == f == received
        received += 1
        return image

    def consume():
        try:
            encoder(receive, movie, width, 0, count, "audio/part15/mix.wav")
            if received != count:
                raise RuntimeError("Encoder stopped before the last frame")
        finally:
            # Wake the producer on encoder startup failure or a broken pipe.
            queue.shutdown(immediate=True)
            ready.set()

    with ThreadPoolExecutor(1) as pool:
        result = pool.submit(consume)
        ready.wait()  # The benchmark clock and encoder must start before frame submission.
        try:
            for frame, image in frames:
                minima.append(image.convert("L").getextrema()[0])
                queue.put((frame, image))
        except ShutDown:
            result.result()
            raise RuntimeError("Encoder stopped before the last frame")
        finally:
            queue.shutdown()  # Drain on success, unblock receive() on a failed mesh or draw.
        result.result()
    return minima


def render_movie(
    movie, width, samples, workers=WORKERS, depth=READBACKS, *, encoder=encode.encode, observe=None
):
    """The parent owns the only EGL context. Submit CPU work before opening it."""
    from contextlib import ExitStack

    play.data()
    play.make_cast()
    with ExitStack() as stack:
        if workers and not hasattr(play, "scope") and len(list(Path("/proc/self/task").iterdir())) == 1:
            # This Linux runner is single threaded before Mesa starts. Fork only here,
            # so the workers inherit the painted cast but no GPU or encoder state.
            scenes = _scenes(stack, workers, play.N)
        else:
            workers = 0
            scenes = map(scene, range(play.N))
        scope = play.open_stage(width, samples)
        assert scope.samples == samples and scope.w == (width * 3 // 2 if samples else width)
        if observe:
            scenes = map(observe, scenes)
        frames = images(scope, scenes, depth)
        stack.callback(frames.close)

        minima = _encode(frames, encoder, movie, width, play.N)
        assert scope.ctx.error == "GL_NO_ERROR"
        assert len(minima) == play.N
        return scope, minima, workers


def main(mode):
    draft = mode == "workprint"
    assert draft or mode == "look"
    dest = OUT / ("early" if draft else "look")
    dest.mkdir(exist_ok=True)
    movie = dest / ("workprint.mp4" if draft else "table.mp4")
    assert not movie.exists()
    assert Path(encode.__file__).resolve() == HERE.parent / "engine/encode.py"
    verify()
    width, samples = (360, 0) if draft else (720, 4)
    original = sources()
    if draft:
        for p in original:
            target = dest / "inputs" / p
            target.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(p, target)
        shutil.copyfile(OUT / "look/table.srt", movie.with_suffix(".srt"))
    ctx, minima, workers = render_movie(movie, width, samples)
    device = ctx.ctx.info["GL_RENDERER"]
    assert original == sources()
    sound.dump(
        dest / "render.json",
        dict(
            renderer=device,
            meshWorkers=workers,
            readbacks=READBACKS,
            msaa=samples,
            internalWidth=ctx.w,
            perSampleShading=bool(samples),
            minimumLuma=minima,
            width=width,
            frames=play.N,
            movie=sound.digest(movie),
            sources=original,
        ),
    )
    print("PASS table render", device, samples, play.N, sound.digest(movie))


if __name__ == "__main__":
    main(sys.argv[1])
