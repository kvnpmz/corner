"""One coat of paint for each build, shared by the movie and every check. Never cache poses, meshes or frames.

Any changed input repaints the whole cast from the sources. CORNER_REPAINT or CORNER_FRESH always does.
"""
from cornerctl.slot_guard import current
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
from zipfile import BadZipFile

import numpy as np
import PIL
import scipy

import directed
import registry

CACHE = (current() / "work/tmp/cache/painted_maps.npz")
TREES = (Path("library/cast"), current() / "media", current() / "characters")
_opened = None
_worn = None, {}


def _notice(event, args):
    if event == "open" and _opened is not None and isinstance(args[0], (str, bytes, os.PathLike)):
        _opened.add(os.path.abspath(os.fsdecode(args[0])))


sys.addaudithook(_notice)


@contextmanager
def _watched():
    """Collect every file that Python opens while the cast is painted."""
    global _opened
    _opened = set()
    try:
        yield _opened
    finally:
        _opened = None


def undeclared(opened, inputs):
    """Project files a painter read that the signature does not cover, so a change to them would go unseen."""
    root, found = Path.cwd(), []
    for path in sorted(map(Path, opened)):
        if (path.is_relative_to(root) and path.is_file() and "__pycache__" not in path.parts
                and not path.is_relative_to(root / CACHE.parent)):
            name = path.relative_to(root)
            if str(name) not in inputs and not any(name.is_relative_to(tree) for tree in TREES):
                found.append(str(name))
    return found


@contextmanager
def _alone(path):
    """Checks that start together wait for one coat of paint instead of each painting their own."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path.with_suffix(".lock"), os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def signature(order, palette, inputs):
    versions = sys.version, np.__version__, scipy.__version__, PIL.__version__
    h = hashlib.sha256(directed.encode([versions, order, palette.SEED, sorted(inputs.items())]))
    for tree in TREES:
        for path in sorted(tree.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts and str(path) not in inputs:
                h.update(directed.encode([str(path), directed.sound.digest(directed.local(path))]))
    return h.hexdigest()


def _digest(key, materials, arrays):
    h = hashlib.sha256(directed.encode([key, materials]))
    for name, a in sorted(arrays.items()):
        if not name.startswith(("map_", "plain_")) or a.dtype.kind not in "fiu" or not a.size:
            raise ValueError(f"unsupported map {name}")
        h.update(directed.encode([name, a.shape, a.dtype.str]))
        h.update(np.ascontiguousarray(a))
    return h.hexdigest()


def _load(path, key, order, palette):
    try:
        with np.load(path, allow_pickle=False) as archive:
            if archive["signature"].item() != key:
                return None
            materials = json.loads(archive["materials"].item())
            if not isinstance(materials, dict) or set(materials) != set(order):
                return None
            arrays = {k: archive[k] for k in archive.files if k.startswith(("map_", "plain_"))}
            if not arrays or _digest(key, materials, arrays) != archive["checksum"].item():
                return None
    except (OSError, EOFError, BadZipFile, ValueError, TypeError, KeyError):
        return None
    palette.LIBRARY.update({k[4:]: v for k, v in arrays.items() if k.startswith("map_")})
    palette.PLAIN.update({k[6:]: v for k, v in arrays.items() if k.startswith("plain_")})
    return materials


def _save(path, key, materials, palette):
    try:
        encoded = json.dumps(materials, allow_nan=False)
        if json.loads(encoded) != materials:
            return
        arrays = {"map_" + k: np.asarray(v) for k, v in palette.LIBRARY.items()}
        arrays.update({"plain_" + k: np.asarray(v) for k, v in palette.PLAIN.items()})
        checksum = _digest(key, materials, arrays)
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            stage = Path(tmp) / path.name
            np.savez(stage, signature=key, materials=encoded, checksum=checksum, **arrays)
            stage.replace(path)
    except (OSError, TypeError, ValueError):
        return


def build(order, palette=None, *, reuse_maps=False, inputs=None):
    """Paint from one set of compiled inputs, either the rehearsal's or the prepared film's."""
    order = list(order)
    if palette is None or not reuse_maps:
        def actor(k):
            module = registry.lookup(k)
            return module.cast(k, module.paint(k))
        return {k: actor(k) for k in order}, False

    def paint(k):
        return registry.lookup(k).paint(k)

    def coat():
        palette.shared()
        with ThreadPoolExecutor(max_workers=min(4, len(order) or 1)) as workers:
            return dict(zip(order, workers.map(paint, order), strict=True))

    global _worn
    forced = any(map(os.getenv, ("CORNER_REPAINT", "CORNER_FRESH")))
    painted = bool(palette.LIBRARY or palette.PLAIN)
    if not forced and inputs is None:
        inputs = directed.read(directed.HERE / directed.RECEIPT)["inputs"]
    key = None if forced else signature(order, palette, inputs)
    if painted and key and key == _worn[0]:
        materials, reused = _worn[1], True
    elif forced or painted:
        materials, reused = coat(), False
    else:
        path = directed.local(CACHE)
        with _alone(path):
            materials = _load(path, key, order, palette)
            reused = materials is not None
            if not reused:
                with _watched() as opened:
                    materials = coat()
                missing = undeclared(opened, inputs)
                if missing:
                    print(f"WARN painting reads {', '.join(missing[:3])}, which no inputs() names, so every check "
                          "repaints the cast. Name it in inputs() in blocking.py or craft.py", flush=True)
                else:
                    _save(path, key, materials, palette)
        _worn = key, materials
    return {k: registry.lookup(k).cast(k, materials[k]) for k in order}, reused
