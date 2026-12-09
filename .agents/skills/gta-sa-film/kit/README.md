# kit — the reusable generators

Copy this folder into a new film and edit it. It has craft, no room: nothing here describes a
place, a shot or a story. The numbers it uses live in `../STYLE_CARD.md`.

| file | what it is |
|---|---|
| `textures.py` | 26 painted surfaces, each periodic and seam-tested; writes `tex/*.png` + manifest |
| `street.py` | the set as a component library + scene description; writes `*.forma` + lint |
| `cast.py` | the parametric actor: head loft, body lofts, hair shell, atlas, skeleton |
| `cast_export.py` | actor -> rigged GLB: skin, inverse bind matrices, five clips |
| `glb.py` | a small glTF 2.0 binary writer/reader (no Blender, no external tool) |
| `uvbake.py` | world-scale (metre) UVs + faceted normals on a forma GLB |
| `preview.py` | flat software renderer for iterating on the cast without a raea render |
| `probe.py` | three frames through the real chain, measured — the iteration loop |
| `metrics.py` | the metric vector, measured one way only |
| `palette.py` | per-region ΔE against the reference |
| `composition.py` | subject height and skyline, from the cast's own declared colours |

The gates themselves are `../scripts/gates.py`, not a fourth copy in here — one entry point, so
there is only one place for them to drift.

## The two contracts

**1. Material name == texture name.** `street.py` emits one forma part per material and names it
after the surface. `textures.tsx` binds a `base_color_texture` per material name. `uvbake.py`
gives every triangle metre UVs. Nothing else connects them — no manifest lookup at render time,
no per-object material list.

**2. Every map declares its own real-world size.** `MANIFEST[name] = (fn, metres, kind)`.
`uv_transform` divides by `metres`. This is why a 2.4 m stucco tile is 2.4 m on a wall facing the
camera and on one facing down the street, and it is the only defence against a surface whose
scale is right in one shot and wrong in the next.

## Adding a surface

1. Write the generator in `textures.py`. It must be **periodic by construction** (FFT noise,
   grid-snapped patterns) or passed through `wrap_smooth`.
2. Add it to `MANIFEST` with its real size in metres.
3. Run `python3 kit/textures.py`. It fails on a seam ratio above 1.6 and prints the ratio.
4. Add the name to `SET_MATERIALS` in `edit.tsx`.
5. Look at it. A surface that passes the seam test can still be the wrong colour — the seam test
   only says the tile joins.

## Adding a prop

`box()`, `cyl()`, `cone()`, `tube()` and `sheet()` compose with forma's `|` pipe. **Rotate before
you translate.** Then append to `B[material]`, and register the prop in `PLACED` if it has a
footprint worth linting. Run `street.py`; the lint must report 0 floating and 0 overlapping.

Place props **relative to the kerb**, not to absolute x. When the road width changes, everything
at the old kerb ends up standing in the traffic lane.

## Adding an actor

`kit/cast.py` already parameterises height, build and five garment colours. To add a sixth
variant, add a dict to `actors` in `cast_export.py`. Every actor shares the same 20-bone skeleton,
so any clip plays on any of them — that is the reason to keep the rig in one place.

Do not add a new rig. Do not import a downloaded model: a Polyfork-style GLB at 3.2k tris reads as
a mannequin in a close-up and its UVs will not survive this pipeline.
