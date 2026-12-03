# t4 — Real bunker set evidence (Juniper, 7882 rebuild)

All geometry, materials and lighting are generated from code and layout anchors.
No reference pixels, extracted frames or image textures are used anywhere in
`bunker_set.py`, `materials.py`, `lighting.py` or `bunker_set.test.py`.

## Contract / preflight gate

| check | command | exit | result |
| --- | --- | --- | --- |
| Active freeze, before first still | `python3 shorts/scripts/visual_contract.py check --contract .../rebuild/visual_contract.v3.json` | **0** | status OK, `changed_paths []`, `checked_paths 22`, no writes; helper SHA `0616597e73add4f5d60418efe38f007ca1a8b1a573e1c9bc037e45e47b2499ce` |
| t4-brief default path (retired v1), pre-render | `python3 shorts/scripts/visual_contract.py check --contract .../rebuild/visual_contract.json` | **4** | BLOCKED: retired v1 freeze + external keep-warm preset drift; Root denied this path. Not used as authority. |
| Active freeze, post-render audit (first attempt) | same v3 `check` | **4** | transient external drift: `/workspace/shorts/scripts/blender_render.py` held older t78 content (`9d4dc3f5…`) outside my worktree; my worktree copy always matched frozen `55323d0b...`. Root restored the frozen HEAD blob on main and preserved the older content in `stash@{0}`. |
| Active freeze, post-render audit (after Root's restore) | same v3 `check` | **0** | status OK, `changed_paths []`, `checked_paths 22`, no writes, SHA `0616597e73add4f5d60418efe38f007ca1a8b1a573e1c9bc037e45e47b2499ce`. No new still render was made for this re-check; no t4 source was edited after the accepted stills except this report. |

No `init`, `--force`, contract edit, threshold edit, publish or network action.
The active contract is `rebuild/CONTRACT_CURRENT.txt` → `visual_contract.v3.json`.

## Layout dimension table (tolerance 1 cm; all values from `layout.json` SHA `e88b7cc918d2a519cac9383cd37018691d7fd347ee7ca7fc9aa0668ac39faab6`)

| structure | measured anchor (m unless noted) | generated value | pass |
| --- | --- | --- | --- |
| Stair treads | count 5, rise 0.8508, going 0.5672, width 1.418 | 5 tread slabs; top z=(i+1)×rise; front y=i×going−0.03 | yes |
| Nosing / risers | overhang 0.030000, step face 0.506429 | 0.030 overhang strips; 5 full risers + inset panels | yes |
| Stringer / soffit | thickness 0.120000, run 2.836000, total rise 4.254000 | 2 sloped stringers 0.12 thick, soffit slab + 3 ribs | yes |
| Lower landing | depth 0.810286, width 5.672000, floor z 0 | slab top z=0, y=−0.810286…0, width 5.672 | yes |
| Upper landing | depth 0.607714, width 5.672000, floor z 4.254000, y_start 2.836000 | slab z=4.254, y=2.836…3.443714 | yes |
| Roof / parapet | roof top 4.861714, thickness 0.607714, parapet 0.506429, coping 0.121200 | roof slab top 4.861714, 4 parapet walls, 4 copings, pilasters, drip edge | yes |
| Doorway | opening 1.134000 × 1.925000, recess 0.608000, sill 0.202600, lintel 0.506429 | dark recess volume, back wall, metal jambs/lintel/sill, leaf + slit + 3 hinges | yes |
| Cover blocks | shot 6/8/10/12 widths 2.9864/2.9964/2.9864/2.9864 m; heights 1.7538/1.5934/1.7538/1.7538 | 4 chamfered blocks with the anchored widths/heights, plinths, chips, ties | yes |
| Courtyard | width 5.672000, depth 6.077143, x −2.836…2.836, y −6.077143…0 | floor slab, 6 expansion joints, drain channel + 12 grate bars, 8 stains | yes |
| Walls | height 5.266857, thickness 2.000000, length 5.672000 | left/right walls + stair cheek, 12 board lines/side, damp band, tie holes | yes |
| Sun | azimuth 161.277907°, elevation 46.5178°, hard | `LGT_Sun_HardUpperRight` angle 0.8°, energy 3.45, shadows on | yes |

World bboxes `[xmin,ymin,zmin,xmax,ymax,zmax]` for the camera solve:

- stairs `[-0.8338, -0.072, -0.46, 0.8338, 2.836, 4.304]`
- parapet `[-2.966, 2.716, 4.164, 2.966, 4.698114, 5.489343]`
- doorway `[2.61104, -3.665572, 0.1426, 3.574, -2.411572, 2.350814]`
- covers `[-2.876, -5.418896, 0.0, 0.3204, -0.324611, 1.8038]`

## Counts and determinism

- Objects **323** (stairs 59, walls 134, cover 52, courtyard 30, parapet 20, doorway 14, landings 14).
- Vertices **3884**, faces **2590**, materials **12**.
- Scene digest **fc25073e54e8f3e55f1c149c47f35315fa56c6a8f06e48b7b66b9e7863a1ed16**: identical in two pure `scene_spec()` runs and in the Blender `build_scene()` probe (323 objects / 3884 verts). Material spec digest `2bda3ab5244c4a85cddbabc23bc07dc3be255e92639312c8b3183c4208a19e66`.
- Every major group has ≥10 distinct detailing tags; no single-box stand-ins (stair treads: 5; parapet parts: >5; doorway parts: 14).
- Tests: `bunker_set.test.py` **7/7 OK**; `test_layout_contract.py` **8/8 OK**.

## Materials (procedural nodes only)

| material | family / source hex | procedural texture nodes |
| --- | --- | --- |
| MAT_Tan_Concrete | tan `#C8A76A` | 4 |
| MAT_White_Concrete | white concrete `#E8E2D2` | 4 |
| MAT_Grey_Concrete | grey `#77808A` | 4 |
| MAT_Concrete_ShadowSide | grey family / darker `#5C646C` | 4 |
| MAT_Courtyard_Asphalt | asphalt/dirt `#3C3B37` | 4 |
| MAT_Damp_Band | damp stain `#363B3B` | 2 |
| MAT_Joint_Dark | joints/tie holes `#24272A` | 2 |
| MAT_Stain_Dust | translucent dust `#6B6458` | 3 |
| MAT_Contact_Shadow | contact darkness `#121518` | 2 |
| MAT_Metal_Painted | painted metal `#4B5155` | 3 |
| MAT_Rust_Metal | rust `#7C4526` | 3 |
| MAT_Door_Interior | near-black recess `#101317` | 2 |

Concrete families each have 4 procedural texture nodes (broad Noise, musgrave-style FBM/ridged Noise — Blender 5 removed the Musgrave node — Voronoi grain, fine Noise), plus albedo ramp, roughness ramp, world-Z dust gradient and damp-band mixing, and micro bump/normal. Every material has ≥1 procedural texture node and zero image-texture nodes (bpy audit in `verify_created_materials`).

## Lighting / shadows

Sun direction from the layout anchors is approximately `(-0.651, +0.221, +0.726)` (toward the sun); the cast shadow direction on the ground is approximately `(+0.947, -0.321, 0)`, i.e. shadows fall to camera-right/away from the sun. One 0.8° hard sun (energy 3.45), one cool low sky fill (72), one dim warm courtyard bounce near the doorway (55), world background strength 0.20. Junction darkness is additionally built as contact-shadow geometry at each step, under all four cover blocks and along wall bases. No flat ambient-only lighting.

## Still renders and honest visual read

Final accepted set: `shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/stills/t4_v3/`

| frame | shots | path | SHA-256 | size |
| --- | --- | --- | --- | --- |
| 1 | wide 1/3 | `.../t4_v3/f_00001.png` | `e6ffa0c42591b43a578d6eb70d59bb065ec85c839c41304ece1d1433f420c761` | 720×1280 |
| 2 | stair close-up 4/5 | `.../t4_v3/f_00002.png` | `2485ec0fd31c2460fb369837c18698c92929a7ee2b8268c3ff28205f5639d6ae` | 720×1280 |
| 3 | doorway 6/10 | `.../t4_v3/f_00003.png` | `c072dd49aa622041d1dc43093f16319f14400798a8cd2a0d7f6b9cbf92acddd1` | 720×1280 |

Driver exit **0** for the accepted pass; per-frame times 8.38 / 8.13 / 8.46 s (real-set EEVEE re-measure; ~5.8× slower than the t1 primitive spike's 1.461 s/frame). All frames are 720×1280 PNG with checkpoint SHAs verified.

Visual read from downsampled luma contact inspection of the accepted PNGs (not a full-colour vision pass — t6 owns that):
- **Frame 1 (wide):** layered tan wall planes on the left, a bright white staircase climbing diagonally to the roof/parapet on the right, and distinct dark shadow bands under the tread edges and beside the cheek wall. The bunker reads as built geometry, not flat boxes.
- **Frame 2 (stair close-up):** repeated bright horizontal nosing/tread edges with darker riser faces beneath, a shadowed stringer/soffit along the right side, and contact darkness at the step junctions — tread edges are legible at thumbnail scale.
- **Frame 3 (doorway):** board-lined grey wall across the upper frame, with a dark rectangular recess below it; the jamb edges, lintel/sill strips and a faint door leaf/slit are visible inside the recess after the dim bounce fill. Before that fill the same camera was almost entirely black, which is why the t4_final2 set was superseded.

Known weaknesses for t6 to judge: the doorway still is dark and the recess detail is low-contrast; the wide still is heavily shadowed with a black sky; no actors/per-shot solved cameras are in these set-only stills; concrete noise is subtle at thumbnail scale. These are honest visual limitations, not numeric passes.

### Still-render budget accounting (required by Root)

Exactly **4 of 5** look/still RENDER invocations were used by t4: `t4` (failed at import, no PNG), `t4_final` (failed at node creation, no PNG), `t4_final2` (3 PNGs, superseded — doorway too dark), `t4_v3` (3 PNGs, accepted). Three additional Blender *build-only* probes were run without `bpy.ops.render` and produced no PNGs. Zero still renders remain for t4; the 5th invocation is reserved for t6. No further Blender still render was launched after Root's budget stop. Critic rounds used by t4: 0 (luma-only inspection; real vision review delegated to t6).

## Guard / grep proof

- `git diff --stat main --` on `blender_render.py`, `picture_gate.py`, `stylegate.py`, `rebuild_preflight.py`, `visual_contract.py`, `layout.json`, `visual_contract.v3.json`, `render_chunks.py`, `HARNESS.md` → **exit 0, empty output**.
- Worktree `blender_render.py` SHA `55323d0b42046b3d7fed2915ff82276d7f7835ae15f1069b48765febac90bb94` (matches t1 freeze).
- `grep -R -n -E 'bpy.data.images|load_image|image.load|video.mp4|ref/fs-ytP2dzZs|ShaderNodeTexImage' <four t4 source files>` → **exit 1, no matches**.
- All renders and files are inside worktree `/root/.agentcraft/bunker-rebuild/worktrees/workspace/juniper-t4`; no publish, push or deploy.

## Interfaces for downstream tasks

- `bunker_set.build_set(layout, settings=None)` returns counts, per-material procedural node counts, detail tags and world bboxes; `bunker_set.build_scene(layout, frame, settings)` is the chunk-driver entry point with provisional set-still cameras.
- `bunker_set.cover_world_specs(layout)` exposes anchored cover block centres/sizes for t5; the four covers sit inside the courtyard (y < 0) so actor/camera staging should use these rather than `set_consumer.cover_boxes`, whose y mapping places blocks past the stair foot.
- `renderer.json` remains PROVISIONAL because t4 is not allowed to edit it; the real-set EEVEE measurement above should be propagated by its owner (Kit/Wren) before the 1212-frame render.
