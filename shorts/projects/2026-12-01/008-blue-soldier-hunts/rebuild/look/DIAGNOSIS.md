# t6 DIAGNOSIS — why the frozen v3 visual contract was missed

Evidence base: the single 14-frame generated still set in `look/stills_v3/`, the 14 comparison
sheets in `look/sheets/`, `look/overview.jpg`, `look/vision_inspection.json`,
`look/review_round_1.json`, `look/latest_metrics.json`, and the unmodified frozen
`measure.py` score (exit 2). No second pass was available; nothing below was fixed by
re-rendering or by editing targets/gates.

## 1. Dominant structural cause — camera framing looks away from the built set

The t5 cameras are explicitly a **framing seed**, not a validated solve: self-consistency
IoU 0.004, structural RMS mean 2104 px with two clamped shots, 28 mm/560 px disclosed prior,
and shot 6 `solve_failed`. The renderer consumed those cameras verbatim via the canonical
quaternion basis; it did not refit them to the scorer.

- Shot 1 camera position `[0.883, -2.716, 5.514]`; forward vector `[-0.388, +0.870, -0.305]`;
  `look_at ≈ [-3.773, +7.720, 1.852]`.
- The built courtyard spans `courtyard.y_range = [-6.077143, 0.0]`; stairs, cover, walls,
  alcove and parapet are inside that range. The camera therefore looks into open +Y space.
- Rendered pixels confirm it: shots 3/5/6/7/8/10–14 have mean RGB ≈ `[8, 14, 21]` with
  ~100% dark-blue fraction — this is the scene world background (`WLD_BunkerSky`,
  `(0.045, 0.062, 0.092)`), not a lighting-exposure tweak.
- Shots 1/2/4/9 show only faint bright wedges/patches at the frame edge after auto-level; no
  treads/nosing, cover face, doorway recess or parapet shadow is discernible.

**Classification: structural camera/layout failure.** It needs a new camera solve and layout
plan (or a new contract consistent with a re-planned camera), not a threshold change.

## 2. Staging geometry/framing exceptions disclosed before the pass

`look/preflight_zero_render.json` was produced before rendering:

- all 14 cameras present; every actor inside `blocking.json set_bounds_m`; zero cover/wall
  penetrations after applying overrides;
- shot 7 red actor projected outside frame (543 px tall) and shot 8 blue actor projected at
  1018 px (0.795 of frame height); shot 9 red at 827 px (whip/set shot);
- shot 6 has no visible actor by design: it is a doorway/laser composition and its t5 solve
  is marked `solve_failed`.

These numbers persisted in the rendered set: no coherent red figure in shot 7, no readable
blue silhouette in shot 8, no stair transition in shot 9. **Classification: structural staging
and camera framing**, requiring new staging/camera work.

## 3. Continuity exception caused by the mandatory override

All 15 t5 `blocking_overrides` were applied with SHA proof
(`86254e537ae570441e0df090ee655fa8db27e3474a156d158d8f6cb6174657c1`). `test_blocking.py`
then had one failure: `test_flash_and_whip_continuity`, shot-2 blue `position_mid`
`[-0.04, 2.50, 4.254]` to shot-3 red `position_mid` `[-1.10, -5.4889, 0]`, distance
**9.113 m > 6.0 m**. The shot-3 override was kept per adjudication; the reference is a 0.1 s
flash cut between different characters, so the original test premise was not valid for the
applied staging. This is recorded verbatim, not silently skipped. I did not undo the override
or move reference boxes. **Classification: staging-continuity exception.**

## 4. Material/lighting and actor silhouette are invisible, not merely weak

The set and production soldier GLB were built, but no shadowed concrete, tan/grey variation,
nosing detail or blue/red silhouette can be seen because the cameras miss the built geometry.
The frozen metrics therefore read `overall_edge = 0.0`, `overall_actor_iou = 0.0`,
`overall_thumbnail = 0.0871`, while the reference thumbnails have tan fractions 0.22–0.63 and
bright/lit pixels. This is a **consequence of causes 1–2**, not evidence that the set generator
or lighting module was never executed.

## 5. Harness/tooling observations (not target changes)

- The frozen `measure.py` has a pre-existing `NameError` at report time (`contract_path`
  undefined). `look/run_frozen_score.py` injects only that global so unmodified frozen code
  can finish; no metric value, mask, sample or target was altered.
- `measure.py guard` exits 4 on t1's `rebuild/scene/derive_layout.py`, which contains
  reference-tree provenance strings. That file was not edited; the guard result is recorded.
- Because only one still per shot was allowed, the manifest reuses each still for the frozen
  start/mid/end rows. The resulting `two_time = 1.0` is degenerate and is explicitly not
  motion validation.

## 6. What would be needed (outside t6's frozen scope)

A new plan must solve base cameras against the built courtyard coordinate range, validate actor
screen position/height in the real render, fix the shot 7/8 framing exceptions, re-stage the
shot 2→3 cut with an explicit continuity rule, and then freeze a **new** contract before any
new still pass. None of that was done here. No contract, target, gate, threshold, layout, set,
material, lighting or camera file was edited to force a pass.

## 7. Candidate remedy now available for t8 (not used in this pass)

The geometry rendered here is the **procedural** t4 bunker set generated from `layout.json`
(boxes/primitives with procedural materials). Root has confirmed that real source geometry is
now available under `/workspace/tools/polyfork` — specifically kit `world-war-ii-ba2289` plus
`concrete-pillbox-ea855a`, `sanctuary-stair-run-0a2120` and `ammo-crate-ee3ec0`. These are
candidate real-asset remedies for the weak procedural treads/landings, pillbox/doorway, cover
and material/edge detail that the frozen metrics could not see. They do **not** by themselves
fix cause 1: the base cameras still look toward +Y while the built courtyard is
`y = -6.077…0`, so any follow-up must combine real PolyFork geometry with a re-solved camera
and staging plan and a newly frozen contract before any further still/render pass. No PolyFork
asset was used as a render input, and no new render was made for t6.
