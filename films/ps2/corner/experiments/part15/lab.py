"""Shared render helpers for the Part 15 parallel asset scratch test.

Everything here reads the live engine and Part 15 look code. Nothing writes
outside experiments/part15. Run lanes through `LANE=<lane> sh experiments/part15/run`.

A lane can use the shared Part 15 episode shader as it is, or copy
part15/characters/episode.glsl into its own folder, add materials inside
`int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc)`, and pass the
copy to `open_look(episode="lane/episode_lane.glsl")`.
"""

from pathlib import Path

import numpy as np
from PIL import Image

SCRATCH = Path(__file__).resolve().parent
ROOT = SCRATCH.parent.parent
PART15 = ROOT / "part15"
ENGINE = ROOT / "engine"


def episode_text(path=None):
    """The Part 15 episode shader with the room defines, or a lane's own copy."""
    import room

    source = Path(path) if path else PART15 / "characters/episode.glsl"
    if not source.is_absolute():
        source = SCRATCH / source
    return room.DEFINES + source.read_text()


def open_look(width=1080, deliver=720, samples=4, episode=None, samplers=None):
    """Open the live V4 look and upload the study map library.

    width 1080 with deliver 720 and samples 4 is the Part 15 still setting.
    samplers defaults to the Part 15 sampler list ('key'); pass extra names
    when your own episode code declares more `uniform sampler2D` values.
    """
    import look
    from characters import men

    if samplers is None:
        samplers = men.SAMPLERS
    scope = look.Look(
        width,
        deliver=deliver,
        samples=samples,
        episode=episode_text(episode),
        samplers=samplers,
    )
    men.shared()
    scope.maps(men.LIBRARY)
    return scope


def render(scope, mesh, camera, path, *, common=None, clear=(0.21, 0.24, 0.35), layer=None):
    """Draw one still and save it at the delivered size (720 x 1280 by default).

    mesh is a model.Mesh or its packed dict. camera is (eye, aim, fov_degrees).
    layer may hold `uniforms` or `bind` for this layer.
    """
    packed = mesh.pack() if hasattr(mesh, "pack") else mesh
    item = dict(mesh=packed)
    if layer:
        item.update(layer)
    values = dict(time=0.0, mode=0, cabin=0)
    if common:
        values.update(common)
    frame = scope.render([item], camera, values, clear=clear)
    save(frame, path)
    return frame


def save(frame, path):
    path = Path(path)
    if not path.is_absolute():
        path = SCRATCH / path
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.asarray(frame)).save(path)
    print("SAVED", path)
    return path


def triangles(mesh):
    """Triangle count of a model.Mesh or packed dict."""
    packed = mesh.pack() if hasattr(mesh, "pack") else mesh
    return sum(len(v) // 3 for v in packed.values())


def bounds(mesh):
    """Axis aligned min and max of the packed vertices in metres."""
    packed = packet = mesh.pack() if hasattr(mesh, "pack") else mesh
    v = np.concatenate([np.asarray(b)[:, :3] for b in packed.values()])
    return v.min(axis=0), v.max(axis=0)


def smoke():
    """Small proof that the scratch look path works."""
    import model

    scope = open_look()
    m = model.Mesh()
    m.box([0, 0.5, 0], [1, 1, 1], "b03020", "paint", scale=1.3, spec=0)
    m.box([0, -0.05, 0], [8, 0.1, 8], "6f665c", "plaster", scale=2.0, spec=0)
    render(scope, m, ([0.0, 1.2, 3.4], [0, 0.5, 0], 37), "out/smoke.png")
    print("triangles", triangles(m), "renderer", scope.ctx.info.get("GL_RENDERER"))
    print("samples", scope.samples, scope.w, scope.h)


if __name__ == "__main__":
    smoke()
