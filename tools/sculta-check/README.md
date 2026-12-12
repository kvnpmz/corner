# sculta-check

Numeric geometry gate for `.sculta` files. Port of the behaviour of
`blender-modeler/scripts/check_geometry.py` to Sculta 0.4.5, without Blender.

**Rule:** findings are numbers with tolerances, never "looks wrong". Every
finding has a machine-readable `code`, a `severity`, and printed `measured`,
`expected`, `delta`, `tolerance` values.

## Run

```bash
python3 /workspace/tools/sculta-check/sculta_check.py <file.sculta> [--spec spec.json] \
  [--json] [--verbose] [--baseline prev.json] \
  [--expect-change volume|bbox|size|components|tags| \
                 part:<name>[:volume|bbox|size|components|tags]] \
  [--tol 1e-4] [--up z|y] [--depth-pairs N] [--out report.json]
```

**Where the report goes.** `--json` prints the report to stdout. `--out PATH`
writes it as a file. To do both, pass `--json --out report.json`. `--json
report.json` (a path straight after `--json`) is also accepted and means the
same as `--json --out report.json`, because that spelling is the most common
mis-call; a second bare path is rejected with a message saying to use `--out`.

The Sculta binary is found via `SCULTA_BIN`, then
`/workspace/tools/sculta/target/release/sculta`, then `PATH`. No network calls.
Python 3 + numpy, scipy and trimesh (no Blender, no network, no BVH of our
own); `bpy`/Blender are not used. A nonexistent input file
is a usage error (exit 2), as are bad flags or `--expect-change` without a
baseline.

One `sculta eval --scene --critique --strict --json --out <tmp.glb>` call gives
per-part mesh health, dimensions, tags, and Sculta's own contact list. Per-part
world-space meshes and vertices for contact proximity come from that **scene
GLB node graph**, not from `sculta inspect --json`: `inspect` on a scene GLB reports only
aggregate geometry, so it cannot answer per-part questions. GLB positions are
deduplicated before loose-vertex / face-area counts, because Sculta splits GLB
positions per face/normal.

## Checks and codes

| check | code(s) | severity | what the numbers mean |
|---|---|---|---|
| mesh health | `NON_MANIFOLD`, `NON_MANIFOLD_VERTEX`, `ZERO_AREA_FACE`, `NAN_VERTEX`, `STRICT_MANIFOLD_FAIL` | error | direct Sculta `eval --json` counters (`nm`, `degenerate_faces`, `nan_verts`) and `--strict` exit 3; measured count vs expected 0 |
| open shells | `OPEN_BOUNDARY` | warning | `boundary_edges` vs expected 0; fine for planes, bad for solids |
| inverted winding | `INVERTED_NORMALS` | error | signed volume < −tol vs expected 0 |
| loose geometry | `LOOSE_VERTICES` | warning | unique GLB positions unreferenced by any triangle vs expected 0 |
| triangulation slivers | `DEGENERATE_FACE` | warning | near-zero-area GLB triangles vs Sculta's reported `degenerate_faces` |
| disconnected shells | `MULTI_SHELL` | warning / error | measured `components` vs 1 (or the declared `solids` count). Declared one solid with N shells is an **error** |
| dimensions | `DIM_MISMATCH`, `BBOX_MIN_MISMATCH`, `BBOX_MAX_MISMATCH` | error | measured bbox / size per axis vs spec, delta and tolerance always printed |
| missing parts | `MISSING_PART` | error | parts in spec absent from the scene (0 vs 1) |
| contact & penetration | `CONTACT_FLUSH`, `CONTACT_EMBEDDED` | info | each touching pair classified `flush` or `embedded`, with bbox gap, min distance and estimated penetration depth; `basis` is `sculta_critique`, `trimesh_proximity` (exact vertex-to-surface distance) or `vertex_sample` (vertex-pair short-circuit / tri-less fallback); `min_distance_basis` is `sculta` (Sculta's `min_distance`, preferred when present) or `vertex` (the script's measured distance). AABB overlap is only a prefilter and never a contact by itself |
| embedded-pair contract | `EMBEDDED_PAIR_MISSING` | error | an `expect_embedded` pair (wildcards allowed) that has no measured contact |
| floating parts | `FLOATING_PART` | error | parts not connected to the grounded group (lowest part along `--up`, same DSU rule as the source), with the measured gap to the nearest grounded part |
| ground | `OFF_GROUND` | error | only when `"ground": true` is in the spec: lowest coordinate along `--up` vs 0 |
| depth cap | `PENETRATION_DEPTH_CAPPED` | info | one finding when `--depth-pairs` truncates penetration estimates; reports how many embedded pairs stayed at depth 0 |
| attachments | `NOT_ATTACHED` | error | spec `attached_to` pair not touching; reports the bbox gap |
| regression gate | `EXPECTED_CHANGE_DETECTED`, `EXPECTED_CHANGE_NOT_DETECTED`, `BASELINE_PART_MISSING` | info / error | baseline metric vs current metric; `part:<name>[:<prop>]` selects one part (default `volume`), `tags` compares key/value identity, not just the summed values; a zero delta inside tolerance fails with code 4 |
| strict manifold | `STRICT_MANIFOLD_FAIL` | error | Sculta `--strict` returned 3; hard failure, exits 5 even if a no-op gate also failed |

Penetration depth uses the source's idea (sample vertices, ray-parity inside
test with three rays, distance to the destination surface) but approximates the
BVH nearest-surface distance with distance to the nearest destination vertex.
It is therefore conservative (can overstate depth) and is computed only for
pairs Sculta classifies as Intersecting. Only the first `--depth-pairs` such
pairs are measured (default 60); the rest are still reported with depth 0 and
`basis`, plus one `PENETRATION_DEPTH_CAPPED` info finding stating how many were
left unestimated.

`--up z|y` (default `z`) selects the axis used only for grounding: which part
is the root of the grounded group in `FLOATING_PART`, and which bbox-min
coordinate the optional `ground` spec check compares to 0. It does not rotate
or convert scene coordinates; Sculta still sees the file as authored.

Contact distance no longer relies on sampled vertex-to-vertex proximity. Each
part becomes one `trimesh.Trimesh(vertices, faces, process=False)` (cached per
part); for a candidate pair every vertex of A is queried against B's surface
and vice versa, via `trimesh.proximity.closest_point` (or trimesh's own exact
point-to-triangle kernel when the optional `rtree` package is absent, with a
vectorised per-triangle AABB filter as broad phase). A vertex pair already
within tolerance short-circuits the query. This detects flat faces touching
edge-to-edge or a small part resting on a large face even
when no vertex is near a vertex. AABB overlap only skips pairs whose bbox gap
exceeds tolerance; a pair with a measured surface distance above tolerance is
never a flush contact and never contributes to the grounded-part adjacency.

Limitation: this is vertex-to-surface distance in both directions, a cheap
proxy for true mesh-to-mesh distance, not a full triangle-triangle search. Two
thin triangles crossing only in their interiors, far from every vertex of both
parts, can still be missed; Sculta's critique remains the authority for those
intersections. Penetration depth estimation is a separate, coarser calculation
described above.

### Spec JSON (all keys optional)

```json
{
  "units": "m",
  "tol": 0.0001,
  "overall": {"dims": [3.0, 4.65, 1.54], "tol": 0.01},
  "parts": {
    "car_body": {"dims": [1.90, 4.50, 1.36], "solids": 1,
                 "attached_to": ["car_glass", "car_wing"]}
  },
  "contact_tolerance": 0.0001,
  "expect_embedded": [["car_body", "car_wing"], ["car_hubs", "car_tyres"]],
  "single_solid": ["car_body"],
  "ground": false
}
```

`--tol` overrides the spec tolerance; per-axis/part `tol` wins over both.
`--depth-pairs N` must be non-negative; 0 disables depth estimates and reports
the truncation. `min_distance_basis` tells whether `min_distance` came from
Sculta's mesh measurement or from the script's proximity measurement.
`expect_embedded` pairs accept `fnmatch` wildcards, are marked `expected` when
found, and produce an error (`EMBEDDED_PAIR_MISSING`) when declared but absent.
`ground` is opt-in (the source defaults it on); scenes with sky/prop parts
usually want it off.

## Exit codes

| code | meaning |
|---|---|
| 0 | clean: no error-severity findings and no failed expected-change gate |
| 1 | tool / IO error: Sculta failed, bad JSON/spec/baseline, unreadable GLB |
| 2 | usage error: bad flags, missing file, `--expect-change` without `--baseline` |
| 3 | geometry findings present (error-severity finding) |
| 4 | expected change not detected (silent no-op) |
| 5 | strict / invariant failure (Sculta `--strict` returned 3) |

Precedence: **5 > 1 > 4 > 3 > 0**. Tool/IO errors (1) return before a report
exists; otherwise a hard strict failure wins over a silent no-op, which wins
over ordinary geometry findings. Exit 3 is reserved for this tool own
findings; Sculta 3 is carried in `sculta.strict_returncode` and surfaced as
exit 5 (`EXIT_STRICT`) here. Warnings and info findings do not change the exit
code, but they are always in the JSON report.

## Worked example (author's hero coupe)

```bash
python3 /workspace/tools/sculta-check/sculta_check.py \
  /workspace/work/2026-12-06-gta-sa-corner/car_v3.sculta \
  --out /tmp/car_report.json
# exit 0: GEOMETRY CHECK: 0 errors, 5 warnings, 18 info
#   overall size [3.0034515, 4.65, 1.54]  volume 9.1036098  parts 13  tol 0.0001
```

Real findings on that file (all warnings, so the gate passes):

- `car_grille`: 3 shells. `car_hubs`: 4 shells. `car_taillights`: 2 shells.
- `car_trim`: 5 shells. `car_tyres`: 4 shells.
- `car_glass`, `car_grille`, `car_trim`: 0 loose vertices and 0 near-zero-area
  GLB triangles. The old 8/5, 15/4 and 23/2 warnings were an index-offset bug.
- 16 embedded contacts (only Sculta critique pairs; 0 AABB-only flush rows);
  estimated penetration depths: `car_trim<->car_tyres` 0.5230535,
  `car_body<->car_hubs` 0.3249657, `car_body<->car_tyres` 0.2678438,
  `car_hubs<->car_tyres` 0.1222758, `car_body<->car_glass` 0.0675165.

The still-life `/workspace/work/2026-12-05-gta-sa-still/set.sculta` exits 3 with a
genuine `FLOATING_PART`: `b_r2`, nearest `shopglass`, gap 0.575 m (expected 0,
tol 0.0001); its bbox is `[7.4, 15.0, −0.1]..[12.4, 24.0, 4.4]`.

### Silent-no-op gate, demonstrated on a copy of `car_v3.sculta`

```bash
cp /workspace/work/2026-12-06-gta-sa-corner/car_v3.sculta /tmp/before.sculta
python3 sculta_check.py /tmp/before.sculta --out /tmp/before.json
cp /tmp/before.sculta /tmp/cosmetic.sculta      # edit a_paint colour only
python3 sculta_check.py /tmp/cosmetic.sculta --baseline /tmp/before.json --expect-change volume
# exit 4: EXPECTED_CHANGE_NOT_DETECTED overall.volume:
#   measured 9.10361, expected 9.10361, delta 0, tol 0.0001
cp /tmp/before.sculta /tmp/real.sculta          # car_bumper_nose box 1.40 -> 1.44
python3 sculta_check.py /tmp/real.sculta --baseline /tmp/before.json --expect-change volume
# exit 0: EXPECTED_CHANGE_DETECTED overall.volume:
#   measured 9.10577, expected 9.10361, delta 0.00216, tol 0.0001
```

This is the gate for the 6.922-volume bug: a claimed arch edit that leaves the
volume unchanged now fails explicitly instead of being accepted because the
render looked plausible.

## Tests

```bash
cd /workspace/tools/sculta-check && python3 tests/run_tests.py
# 16/16 passed
```

`tests/test_sculta_check.py` is pytest-compatible (passing case, failing dim
assertion, floating part, shell-count contract, silent-no-op pair, JSON/usage
errors, multi-primitive GLB indices, AABB-only contact rejection, declared
embedded-pair absence, strict/no-op precedence, part selector + tag identity). This sandbox has no pytest and no network, so `tests/run_tests.py`
runs the same test functions with the tiny bundled `tests/pytest_shim.py`.
All fixtures are created in temp dirs; nothing under `/workspace/work/` is
written.

## Deliberately not ported

- BVH kernels: Sculta already answers watertight/manifold/degenerate counters and
  contact kind. We only add ray-parity + nearest-vertex sampling where Sculta
  exposes no penetration depth, and document the approximation.
- Blender-only concepts: object scale checks, modifier/curve evaluation,
  inverted object transforms, hidden-object filtering, `max_verts` scan-host
  skipping and `collection` scoping. Sculta has no object-level transform data
  in `eval --json`.
- `n-gons`, `loose_edges` and scan/voxel clearance checks (not exposed by Sculta).
- Ray-parity inside test is capped at chunked direct ray/triangle intersections,
  not 256 recursive BVH bounces.
