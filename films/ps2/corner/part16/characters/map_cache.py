"""Reuse deterministic painted maps across movie builds. Poses and frames are always live."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from zipfile import BadZipFile

import numpy as np
import PIL
import scipy

from characters import men
from characters.bones import CAST
from storage import output

HERE = Path(__file__).resolve().parent
CACHE = "out/part16/tmp/cache/painted_maps.npz"


def signature(engine, order):
    versions = sys.version, np.__version__, scipy.__version__, PIL.__version__
    h = hashlib.sha256(repr((versions, order, men.SEED)).encode())
    sources = [*HERE.glob("*.py"), HERE.parent / "roster.py",
               *(engine / name for name in ("art.py", "model.py", "paint.py", "control/paint.py", "rig.py")),
               *(p for p in CAST.rglob("*") if p.is_file())]
    for path in sorted(sources):
        h.update(str(path).encode())
        h.update(hashlib.sha256(path.read_bytes()).digest())
    return h.hexdigest()


def load(key):
    try:
        with np.load(output(CACHE), allow_pickle=False) as archive:
            if archive["signature"].item() != key:
                return None
            materials = json.loads(archive["materials"].item())
            maps = {k[4:]: archive[k] for k in archive.files if k.startswith("map_")}
            plain = {k[6:]: archive[k] for k in archive.files if k.startswith("plain_")}
    except (OSError, EOFError, BadZipFile, ValueError, KeyError):
        return None
    men.LIBRARY.update(maps)
    men.PLAIN.update(plain)
    return materials


def save(key, cast):
    arrays = {"map_" + k: v for k, v in men.LIBRARY.items()}
    arrays.update({"plain_" + k: v for k, v in men.PLAIN.items()})
    path = output(CACHE)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=path.parent) as folder:
            target = Path(folder) / path.name
            materials = json.dumps({k: man.materials for k, man in cast.items()})
            np.savez(target, signature=key, materials=materials, **arrays)
            target.replace(path)
    except (OSError, TypeError):
        pass
