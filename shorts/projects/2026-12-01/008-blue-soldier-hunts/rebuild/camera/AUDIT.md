# t8 — independent failure attribution audit after t6 HOLD

**Scope:** no renders, no fixes, no copied/extracted frames, no threshold/target/contract edits,
no package installs. This audit reads the committed t6 evidence and runs a **build-only** Blender
probe. It never calls `bpy.ops.render` and writes no image files.

**Evidence base**
- `look/stills_v3/frames.json` (the one 14-frame still pass; scene-module SHA `88b82fc9…e95`),
  `look/evaluate_metrics.json`, `look/vision_inspection.json`, `look/DIAGNOSIS.md`, `look/VERDICT.md`.
- `camera/shots.json` SHA `42e53c7af77ffb4312a70b9fc2179325a6a35094a9dd2fb2de633242fe39c6f0`.
- `camera/audit_probe.py` → `camera/audit_evidence/build_probe.json` (new, build-only):
  Blender **5.0.0**, `look_scene.build_scene()` replayed at the exact 14 still frames
  (`6,130,174,230,293,362,521,708,762,803,882,1013,1104,1161`), with
  `bpy.context.view_layer.update()` before reading camera matrices. No image input or output.
- Frozen-state check: `metrics/measure.py` SHA-256
  `2e7dfb2af38654b1834de404ac94a9f25632fe49d86d18f106542cd9b7ff351c`, identical to
  `HEAD`; `git diff` over `measure.py`, `visual_contract.py`, `blender_render.py`,
  `render_chunks.py`, `layout.json`, `shots.json`, `visual_contract.v3.json` and its sidecar is
  **empty (exit 0)**. Only this audit's new files are untracked.

## Verified observation being explained

All 14 stills are effectively the dim blue world background: mean RGB ≈ `[6.4–22.1, 9.6–22.4, 12.6–23.8]`,
median luma 13.2/255 for 12/14 shots (shots 2 and 9 have small non-background tails),
`overall_ssim = 0.21794` vs `0.55`, `overall_edge = 0.0` vs `0.8`,
`overall_actor_iou = 0.0` vs `0.45`, `overall_thumbnail = 0.08713` vs `0.6`;
frozen `measure.py` exit **2 (HOLD)**. Direction alone cannot explain this: shots 1/2/4/9
point toward built stairs/landings/parapet/cover in the solver's convention.

---

## PART 1 — A/B/C/D resolution, per shot

### A — Camera pose and landmark projection

Two different projections were measured. **Solver convention** uses `solve.camera_basis()` on
`shots.json` quaternion (+Z column treated as forward), focal 560 px at 720×1280, exactly as t5
scored landmarks. **Actual Blender convention** uses the camera object built by
`look/look_scene.py` and `world_to_camera_view()` after depsgraph update; Blender cameras look
down local **−Z**. Counts are vertices of the **323 built set objects** (3,884 vertices) inside
the 720×1280 frame with positive depth and within clip 0.1–1000 m.

| shot | frame | solver in-frame vertices | actual: in front of camera | actual: in frame | selected built landmarks in frame under actual camera (depth m, px) |
|---:|---:|---:|---:|---:|---|
| 1 | 6 | 1143 | 880 | 54 | none of the tracked stair/parapet/doorway/cover landmarks |
| 2 | 130 | 552 | 2193 | 744 | `door_frame_jamb_south` 24/24 @2.8–3.6, px[277,1162]; `door_frame_jamb_north` 6/24 @1.9, px[38,1124]; `door_frame_lintel` 17/24 @1.8–3.1, px[238,951] |
| 3 | 174 | 1538 | 0 | 0 | none |
| 4 | 230 | 1639 | 425 | 130 | none of the tracked landmarks |
| 5 | 293 | 1377 | 474 | 10 | none |
| 6 | 362 | 2327 | 6 | 0 | none (`solve_failed` doorway composition in t5) |
| 7 | 521 | 1331 | 634 | 90 | none of the tracked landmarks |
| 8 | 708 | 1924 | 26 | 0 | none |
| 9 | 762 | 482 | 2800 | 1076 | all four `cover_NN_cap` sets (6–12/24 each @1.6–4.8) and all three doorway jamb/lintel sets (18–24/24 @2.7–4.7), e.g. `cover_08_cap` px[577,886] @1.7–2.7 |
| 10 | 803 | 2629 | 0 | 0 | none |
| 11 | 882 | 3024 | 0 | 0 | none |
| 12 | 1013 | 3293 | 0 | 0 | none |
| 13 | 1104 | 3826 | 0 | 0 | none |
| 14 | 1161 | 1093 | 429 | 0 | none |

**Decisive A finding:** for **all 14 shots**, `dot(solver_forward_from_shots_json_quaternion,
actual_Blender_camera_forward) = -1.0`. `look_scene.py` converts `solve.mat_to_euler_xyz()` of a
matrix whose **+Z column is the solved forward** directly into `bpy.Object.rotation_euler`. A
Blender camera looks along local **−Z**, so the rendered camera points **180° opposite** to the
direction t5 solved and scored. This is a camera-pose/axis-convention failure, not merely a
“+Y versus −Y” layout error.

This distinguishes the shots:
- **Shots 3, 6, 8, 10–14:** after the inversion the set is outside the frustum (0 in-frame;
  0 vertices even in front for 3/10–13, and only 6/26 for 6/8). Camera framing **fully explains** the void pixels.
- **Shots 1, 4, 5, 7, 14:** only 10–130 set vertices remain in frame; no tracked tread/jamb/cap/
  coping vertex is visible. Framing is **dominant**, though residual wall slivers exist.
- **Shots 2 and 9:** 744 and 1076 built vertices, including door jambs and cover caps, are
  genuinely in front of the actual camera at 1.8–4.8 m and inside the frame; their stills are
  still near-background (shot 2 mean `[8.4,10.1,12.6]`, shot 9 `[22.1,22.4,23.8]`, edge 0.0).
  **A does not explain these two shots.** Their darkness must come from a non-camera cause
  (surface/backface/shading/occlusion or an unresolved render-state issue); see unresolved list.

### B — Scene assembly (build-only)

Every replayed shot built exactly **323 tagged set objects** (`bunker_set_digest`
`fc25073e54e8f3e55f1c149c47f35315fa56c6a8f06e48b7b66b9e7863a1ed16`, 3,884 vertices):
stairs 59, cover 52, walls 134, courtyard 30, parapet 20, landings 14, doorway 14.
Prefix counts: `stair_` 59, `lower_landing_` 7, `upper_landing_` 7, `cover_` 52, `door_` 14,
`parapet_` 14 + `roof_` 6, `wall_` 6, `courtyard_` 30. Seven `COL_Set_*` collections plus
`COL_Lights` are all linked to the scene collection **and** to the view layer, with
`hide_viewport = hide_render = false`. Zero objects have `hide_render`, `hide_viewport` or
`hide_get()` set; every object in the scene (`object_total` 327/335/343 depending on GLB
imports retained in that replay) reports `visible_get() == True`. Cameras have
`clip_start = 0.1 m`, `clip_end = 1000.0 m`, 28 mm lens, 36 mm horizontal sensor; all
landmark depths above are well inside the clip range.

**Verdict B: the set was in the t6 scene.** The “set was never assembled” hypothesis is refuted.
(The varying object_total is an artifact of repeated GLB imports in the multi-shot probe, not of
the single-frame render process; the 323 set objects are invariant.)

### C — Light / world / exposure (build-only)

In every shot, three light objects are present and enabled: `LGT_Sun_HardUpperRight` (SUN,
energy **3.45**, angle **0.8°**, colour `[1.0,0.945,0.86]`, shadows on),
`LGT_Fill_LowSky` (AREA, 72.0, `[0.46,0.60,0.92]`) and `LGT_Bounce_Doorway` (AREA, 55.0,
`[0.95,0.82,0.66]`). All are in `COL_Lights`, in the view layer, `hide_render = false`,
`visible_get() = true`. World `WLD_BunkerSky` uses nodes, Background colour
`[0.045,0.062,0.092,1]`, strength **0.20**. View transform `AgX`, look `AgX - Medium High
Contrast`, exposure **0.0**, gamma **1.0**, `film_transparent = false`. The measured
`[8,14,21]` mean RGB of the empty shots is consistent with that world, so the world value
explains the *colour of the void*, but not absence of geometry. No light/world/exposure
hypothesis explains the two shots with in-frame geometry.

### D — Materials (build-only)

All `MAT_*` materials have `use_nodes = True` and a Principled BSDF connected to a Material
Output. Base colour is linked through procedural noise/voronoi ramps, not left black:
`MAT_White_Concrete` albedo ramp `[0.5487,0.5172,0.4382]`→`[0.9238,0.8718,0.7418]`;
`MAT_Tan_Concrete` `[0.3928,0.2628,0.0980]`→`[0.6669,0.4528,0.1814]`;
`MAT_Grey_Concrete` `[0.1254,0.1468,0.1728]`→`[0.2266,0.2618,0.3047]`;
`MAT_Joint_Dark` `[0.0120,0.0138,0.0157]`→`[0.0398,0.0427,0.0459]`;
`MAT_Contact_Shadow` `[0.0041,0.0051,0.0062]`→`[0.0268,0.0284,0.0302]`.
Each has 2–4 texture nodes and bump/roughness chains; no image texture is used. The default
BSDF Base Color socket value (0.8) is irrelevant because it is linked. **D is refuted as
“materials were black/unbuilt.”** The intentionally dark joint/contact materials can make
fine procedural detail read as black at thumbnail scale, but they are not the cause of a
uniform world-blue frame.

### Combination that explains the pixels

1. **Primary camera failure (axis inversion):** all 14 cameras are 180° reversed relative to
   t5's solved forward. For 8/14 shots no set vertex is in frame; for 5 more only 10–130
   vertices are. The world `(0.045,0.062,0.092)` at strength 0.20 under AgX yields the observed
   `[8,14,21]` void. Camera framing is therefore a dominant, measurable cause.
2. **Procedural/primitive set:** even where the inverted camera retains geometry (shots 2/9),
   the built environment is 323 code-generated boxes/prisms/shadow patches with procedural
   noise, not authored architectural assets. It supplies no readable treads, nosings, jambs,
   cover faces or material variation that survive the wrong view: `overall_edge = 0.0`,
   `overall_actor_iou = 0.0`. This is a dominant cause of *visual* failure and cannot be fixed
   by camera correction alone.
3. **Residual render/shading state (unresolved):** shots 2 and 9 have in-frame lit-capable
   geometry and non-black albedo, yet remain near-void. A render-state/backface/occlusion/
   surface-response cause is indicated but **cannot be isolated under the no-render rule**.
   It is not evidence that lights, world or materials were missing.

---

## PART 2 — claim-by-claim reconciliation with `look/DIAGNOSIS.md`

| § | t6 claim | verdict | camera cause over/under-stated? |
|---|---|---|---|
| 1 | “Dominant structural cause — camera framing looks away from built set”; shot 1 forward `[-0.388,+0.870,-0.305]`; courtyard `y=-6.077…0`; “most cameras … only world background” | **CORRECTED**. The quoted vector is t5's *solver* forward; the actual Blender camera forward is its negation (dot −1.0). The set also spans `y=+4.698` at the parapet, so “look toward +Y” is not equivalent to “miss the set”. 8/14 shots truly have 0 in-frame vertices, but shots 1/2/4/9 have solver-side stairs/landings/parapet/cover in frame. | **Over-states** the simple direction story; **under-states** the quaternion/+Z→Blender/−Z inversion. |
| 1 | Rendered `[8,14,21]` is world background, not exposure | **CONFIRMED** for the void shots; world colour/strength and AgX exposure 0 match. Not confirmed for shots 2/9, where geometry was in frame. | Correct for 12 shots; over-generalised to 2. |
| 2 | Staging/framing exceptions: shot 7 red out of frame, shot 8 blue 1018 px, shot 9 red 827 px, shot 6 solve_failed; these persisted | **CONFIRMED** as prior records (`look/preflight_zero_render.json`) and consistent with 0.0 actor IoU. Not re-measured here without renders. | Correct as secondary staging issues; they do not explain world-void frames. |
| 3 | Mandatory shot-3 override creates 9.113 m > 6 m whip discontinuity | **CONFIRMED as a record / UNRESOLVED as a pixel cause**. Semantics of a 0.1 s flash cut cannot be adjudicated from stills. | Neither; independent. |
| 4 | “No shadowed concrete … because the cameras miss the built geometry”; consequence of causes 1–2, not missing generator | **CORRECTED**. Lights, materials, collections and 323 set objects are all present and enabled. Cameras miss the set in 8/14 shots, but shots 2/9 have 744/1076 in-frame set vertices and still no readable edge. | **Over-states** camera as sole cause for shots 2/9; under-states procedural geometry/shading limitations. |
| 5 | `measure.py` `NameError`, guard exit 4 on `derive_layout.py`, degenerate `two_time = 1.0` | **CONFIRMED/unresolved** as tool observations; frozen bytes unchanged here (SHA above); degenerate two-time explicitly not motion evidence. | Neither. |
| 6 | Need new base cameras, staging, shot 2→3 rule, new contract | **CONFIRMED**, with one correction: the new camera solve must fix the −Z convention, otherwise re-solved cameras will be inverted again. | Under-states the axis bug. |
| 7 | PolyFork real assets are remedy candidates; “they do not by themselves fix cause 1” | **CONFIRMED** as candidate remedy; **CORRECTED** in detail: assets alone cannot fix either the 180° camera inversion or the staging solve. Real geometry must be combined with a corrected camera/layout pass and a newly frozen contract. | Correct in substance, but the named cause is mis-characterised. |

**Net:** t6's HOLD is correct and its honesty is upheld; its camera attribution is directionally
right but mechanically wrong and over-broad. It understates the axis inversion and overstates
“camera missed everything” for the two shots where geometry demonstrably entered the frame.

---

## ROOT-REQUIRED ROOT-CAUSE + REMEDY-CANDIDATE RECORD

For the record, the dominant root causes of the t6 HOLD were:

1. **the PROCEDURAL/PRIMITIVE set** — 323 code-generated boxes/prisms with procedural noise;
   weak authored silhouettes, construction detail and material read, giving 0.0 edge and 0.0
   actor IoU even when vertices are in frame;
2. **CAMERA FRAMING** — concretely, t5's solved +Z forward was written into a Blender camera
   that looks down −Z, giving dot −1.0 for every shot; 8/14 shots have zero set geometry in
   frame under the rendered camera.

**REAL AUTHORED ASSETS are the remedy candidate**, to be composed in the parallel rebuild:
kit `world-war-ii-ba2289` (60 parts, one palette/scale), plus `concrete-pillbox-ea855a`,
`sanctuary-stair-run-0a2120` (20 steps, 3 m rise, 8 m run) and `ammo-crate-ee3ec0`. This audit
does **not** ingest, copy, edit or duplicate those assets; the parallel ingestion task (t9, Kit)
owns that work. **No PolyFork manifest was present in this worktree at audit time**, so no
asset SHA, licence, part scale or compatibility claim is made here; cite t9's manifest when it
becomes available. Real geometry alone is not sufficient: t12 must re-solve all 14 cameras with
the corrected Blender forward convention and re-stage actors before any new still pass.

## Finish — ranked causes, cheapest change, unresolved

**Ranked top-3 causes across the film**
1. 180° camera forward inversion / bad base framing (dot −1.0 ×14; 0 in-frame set vertices ×8).
2. Procedural/primitive set without authored depth/material/edge structure (SSIM 0.218, edge 0.0, IoU 0.0).
3. Residual in-frame darkness of shots 2/9 and unreadable staging (shot 7 out of frame, shot 8 oversized) — partially diagnosed, not fixable or separable without a permitted test render.

**Single cheapest change with the largest expected gain**
Write the solved direction into the Blender camera with the correct axis:
`cam.rotation_euler = Vector(solved_forward).to_track_quat('-Z','Y').to_euler()` (preserving
t5's roll separately), then verify `dot(camera_forward, solved_forward) ≈ +1` before any
render. This is a one-line convention fix in the next camera consumer; it does not touch any
frozen contract, gate or threshold and would return stairs/parapet/cover/doorway to 14/14
frames. Pair it with authored assets, not primitives, for the visual rebuild.

**Explicitly not diagnosable from available evidence (no renders permitted here)**
- Why shots 2 and 9 remain near-world-colour despite 744/1076 in-frame set vertices at 1.8–4.8 m
  and non-black albedo: cannot separate backface culling/shading, occluding wall interiors,
  EEVEE render-state timing, or shader darkness.
- Whether actors would be visible, correctly scaled or occluded after the camera correction;
  t5's own self-consistency IoU was 0.004 and shot 7/8 exceptions remain.
- Per-shot pixel-area coverage and true occlusion of individual treads/jambs/caps; only vertex
  projections were counted, not rasterised triangles.
- Motion/two-time quality: only one still per shot exists and `two_time = 1.0` is degenerate.
- Exact reference camera intrinsics/extrinsics; t5 fits used two actor landmarks with 5 DOF and
  shot 6 `solve_failed`.
- PolyFork asset scale, licence, SHA, installation state and manifest — t9 had not published one
  in this worktree; no duplication or claim is made.
- Whether the shot-2→shot-3 9.113 m jump is a defect or an intentional flash-cut continuity rule.
