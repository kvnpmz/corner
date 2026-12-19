"""Movie-only reuse of deterministic character paint. Never cache poses, meshes or frames."""
from cornerctl.slot_guard import current
from concurrent.futures import ThreadPoolExecutor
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


def signature(order, palette):
    versions = sys.version, np.__version__, scipy.__version__, PIL.__version__
    inputs = directed.read(directed.HERE / directed.RECEIPT)["inputs"]
    # Include declared external inputs and code, even when paint uses a custom helper.
    h = hashlib.sha256(directed.encode([versions, order, palette.SEED, sorted(inputs.items())]))
    for tree in (Path("library/cast"), (current() / "media"), (current() / "characters")):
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
        # A non-serializable material or unwritable cache must not change the picture.
        return


def build(order, palette=None, *, reuse_maps=False):
    """A shared palette opts into independent per-key painters after shared() runs."""
    order = list(order)
    if palette is None or not reuse_maps:
        def actor(k):
            module = registry.lookup(k)
            return module.cast(k, module.paint(k))
        return {k: actor(k) for k in order}, False

    cacheable = not (os.getenv("CORNER_REPAINT") or palette.LIBRARY or palette.PLAIN)
    if cacheable:
        path = directed.local(CACHE)
        key = signature(order, palette)
        materials = _load(path, key, order, palette)
        if materials is not None:
            return {k: registry.lookup(k).cast(k, materials[k]) for k in order}, True
    palette.shared()

    def paint(k):
        return registry.lookup(k).paint(k)

    with ThreadPoolExecutor(max_workers=min(4, len(order) or 1)) as workers:
        materials = dict(zip(order, workers.map(paint, order), strict=True))
    if cacheable:
        _save(path, key, materials, palette)
    return {k: registry.lookup(k).cast(k, materials[k]) for k in order}, False
