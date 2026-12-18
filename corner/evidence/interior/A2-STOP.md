# A2 STOP — the carve could not be made watertight (PLAN-interior.md §4)

The carve is the second stop condition in the plan: "The carve cannot be made watertight after
two attempts at the tub. `WT=ok` is not negotiable."

## Attempt 1 — interior cavity boolean (the plan's "inner tub")

An interior cutter subtracted from `car_body` with `| cut(_cav)`. Every placement tried either
(a) returns non-manifold, rolled back by sculta's own strict invariant, or
(b) that one placement that *did* return WT=ok also did nothing (volume unchanged 6.572 m³,
    2 vertical crossings, i.e. the shell is still solid — a silent no-op, which is a failure).

Cutter shapes tried, all `| cut()` into the flipped `car_body`:

| cutter                                            | result |
|---------------------------------------------------|--------|
| `box(1.56,3.30,1.20)` at (0,0.06,0.80)            | NM=57, B=169, non-manifold |
| `box(1.0,1.0,0.6)` at (0,1.0,0.0)                 | NM=56, B=135, non-manifold |
| `cyl(0.4,4.0,axis=z)` at (0,0.9,0)                | NM=13-ish, non-manifold |
| `sphere` scaled (0.72,0.60,0.68) at (0,0.82,0.175)| NM=27, B=74, non-manifold |
| `sphere` scaled (0.62,0.53,0.55) at (0,0.85,0.15) | NM=14, B=80, non-manifold |
| `sphere` scaled (0.58,0.45,0.46) at (0,0.90,-0.30)| **WT=ok BUT vol 6.572 unchanged → silent no-op** |
| `sphere` scaled (0.55..0.48, z -0.25..-0.35)      | non-manifold |

The tool reports the failure point on the SEAM rings, e.g.
`at (0.180,1.174,0.163) ... 115 bad edges` and `at (0.322,1.157,0.163)`.

## Attempt 2 — clean the mesh first (`remesh`), then cut

`| remesh(voxel_size=...)` then `| cut()`:

- `remesh` ALONE on `car_body` already fails strict: `NM=28, B=0` at `(0.623,-0.691,0.153)`.
  So sculta's own voxel remesh cannot heal this body either.
- `remesh(0.02/0.03/0.04/0.05/0.06) | cut(box)` — every voxel size: non-manifold (NM 26-49).

## Why (measured, not guessed)

The body is a 96-segment loft with 226 stations, several of them DUPLICATED coordinates
(`y039` twice, `y091` twice, `y097` twice in the source) — 22,656 unique vertices but 67× vertex
multiplicity where consecutive rings share a station. The boolean's seam intersection lands on
those coincident rings and produces T-junction / coincident-edge artifacts that sculta will not
pass as manifold. `shell()` is also ruled out: `solidify` fails at every thickness
(0.015..0.06: "inverts offset faces / self-intersects").

This is a topology property of `car_v3.sculta`'s loft, not a cutter-placement bug. A repair that
would work — rebuilding the body from a cleaned, non-duplicated ring set — is a re-authoring of
the car's silhouette, which is out of scope for a "carve" step and would move R1's landmarks.
Reported, not attempted past the two allowed tries.

## What DID pass at A2's front door

`apertures.py` on the flipped body reproduces R4's windscreen count EXACTLY: 935 tris
(`z -0.80..-0.30, y>1.05`). The roof-keep zone is 94 tris, also exact. So the spec's windscreen
and roof zone bounds re-derive cleanly in the flipped frame; it is the CUT that sculta rejects,
not the zone definition.
