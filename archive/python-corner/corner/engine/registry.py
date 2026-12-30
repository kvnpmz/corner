"""One module per new character. Legacy ids resolve to None.

paint(id) installs named textures and returns a material dictionary.
cast(id, materials) returns a rig adapter with head and texture handles.
pose(row, frame) reads one world-space animation row, returns pose data.
build(batch, adapter, pose) appends posed body geometry in metres.
dress(batch, adapter, pose) appends clothing/accessories in the same space.
Rows begin with anchor xyz, body and head XYZ Euler degrees and face channels.
Modules own adapter, material and pose representations. The player supplies a model.Mesh or subclass.
"""
from inspect import signature
operations = dict(paint=1, cast=2, pose=2, build=3, dress=3)
_registered = {}

def register(key, module):
    label = f"{key} ({module.__name__})"
    if key in _registered:
        raise ValueError(f"Duplicate character {label}")
    bad = []
    for name, count in operations.items():
        try:
            fn = getattr(module, name)
            if not callable(fn): raise TypeError
            signature(fn).bind(*([None]*count))
        except (AttributeError,TypeError,ValueError):
            bad.append(f"{name}/{count}")
    if bad:
        raise TypeError(f"Character {label} must implement callable operations (name/arity) {', '.join(bad)}")
    _registered[key] = module

def lookup(key):
    return _registered.get(key)
