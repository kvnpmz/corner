"""Broad phase and non-coplanar triangle crossings for the packaging checks."""

import pink_coupe as coupe
import numpy as np

CLOSED = coupe.Controls()


def triangles(name, controls=CLOSED, tex=None, tags=None):
    meta = coupe.RIG["parts"][name]
    data = coupe._load(meta["file"])[name]
    v = data[tex] if tex else np.vstack(list(data.values()))
    if tags is not None:
        v = v[np.isin(v[:, 11], tags)]
    return (v[:, :3] @ controls.rotation(meta["joint"]).T + meta["pivot"]).reshape(-1, 3, 3)


def crossings(a, b):
    """Keep the original coupe tolerance at the ends of each edge."""
    from mesh_checks import crossings as points

    return points(a, b, end_margin=1e-6)
