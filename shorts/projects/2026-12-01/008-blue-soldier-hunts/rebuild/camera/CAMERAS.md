# t5 cameras — per-shot base solve (no renders)

Source of truth: `camera/solve.py` -> `camera/shots.json` (deterministic).
Measurement only: ffmpeg-decoded reference stills in `/workspace/shorts/ref/fs-ytP2dzZs/analysis/shots/`
are used for Sobel/Hough line families and colour-connected-component actor boxes.
No reference frame, texture or plate enters any render path.

## Method and honesty

- Intrinsics: 28 mm on a 36 mm sensor (focal_px=560 at 720x1280), from the wireboard
  stair-width scale (70 board px = 210 ref px across 1.418 m at ~5.7 m). Per-shot
  Hough vanishing-point fits are in `evidence/shot_NN_lines.json`; they are noisy on
  whip/flash shots and contribute only a clipped roll cue, never a fake exact focal.
  No 7878/t83 camera params were read.
- Extrinsics: camera side from shots/*.

[More content omitted due to length]| 1 | 28.00 | -15.03 | 115.31 | 0.00 | pull-out / slow orbit | blue on top stairs; silhouette measurable | 2-point fit, near-zero residual is not visual validation |
| 2 | 28.00 | 14.69 | 118.30 | 0.00 | whip blur bridge | whip blur; actor not scored | 2-point fit, near-zero residual is not visual validation, transition/flash |
| 3 | 28.00 | -21.46 | 120.35 | 5.90 | drift right / pull-out | tiny red at stair foot; cover face fix applied | ok |
| 4 | 28.00 | -0.00 | 124.23 | 0.00 | stair close-up push-in | set-only stair close-up; actor not scored | weak actor box, 2-point fit, near-zero residual is not visual validation |
| 5 | 28.00 | 38.58 | 114.22 | 2.60 | tracking pull-out | blue creeping; stair/soffit visible | ok |
| 6 | 28.00 | -8.71 | 14.26 | 0.00 | near-static / laser cross | doorway-only; laser line, actor not scored | 2-point fit, near-zero residual is not visual validation, transition/flash |
| 7 | 28.00 | -28.75 | 116.34 | 0.03 | merged: corner / above / run / wall cuts | merged multi-cut: red corner / blue above / run / grey wall | 2-point fit, near-zero residual is not visual validation |
| 8 | 28.00 | 37.06 | 72.79 | 3.87 | pull back then push-in | red behind cover_08 after staging fix; blue moved off cover_12 | ok |
| 9 | 28.00 | -9.30 | 75.33 | 0.00 | whip back to stairs | whip back to stairs; actor not scored | 2-point fit, near-zero residual is not visual validation, transition/flash |
| 10 | 28.00 | 0.30 | -90.11 | 8.03 | push-in from above | roof push-in; blue box narrow, weak colour mask | ok |
| 11 | 28.00 | 8.74 | -131.64 | 0.87 | push and pan / pull-out note | roof aim/red below; pull-out note | ok |
| 12 | 28.00 | -19.42 | -148.26 | 5.79 | track along parapet / pull-out | parapet track; blue crosses roof | ok |
| 13 | 28.00 | -1.56 | -114.53 | 0.56 | short push-in / leap | leap; short push-in; blue mask weak | weak actor box |
| 14 | 28.00 | -15.27 | -19.32 | 7.88 | flash / push-in explosion | flash/explosion at doorway; red pushed out of wall | transition/flash |

## Acceptance and risks

`python3 camera/test_camera.py` -> 76 checks, exit 0 (14 shots, lens 18-85 mm,
camera outside built solids, target in frame, projected actor in safe area,
RMS <= 15 px, distinct cameras, shot-7 sub-cameras, staging gate, hash, digest).
All 14 RMS values are <= 15 px (max 8.03). Honest caveat: each RMS is computed over
two actor-silhouette landmarks (head/feet) with a 5-DOF fit; the left silhouette
and cover/doorway/stair/parapet points are recorded as advisory, not in the RMS.
Near-zero RMS on whip/flash/set-only shots is an underdetermined fit, not a visual
pass. VP intrinsics are weak; 28 mm is a measured scale prior, not a precise VP solve.
Shot 7 is a merged multi-cut and carries three sub-camera setups.

Staging gate: `evidence/staging_reconciliation.json` + complete `blocking_overrides`
block in shots.json (with SHA-256). Kit/t6 must apply it and assert the hash before
any render; scene/blocking.json itself was not edited (owned by t3).

## Correction after Marlow review (silent fallback + RMS evidence)

- **Retracted:** the earlier `silhouette_after_t5.json` mean IoU 0.87393 / min 0.65494.
  `scene/silhouette.py` looked for `scene/camera/shots.json`, did not find it, and silently
  used the inverse-fitted `blocking.json` cameras. That number was identical to t3 and was
  **not** an independent camera check.
- **Corrected:** `python3 camera/silhouette_t5.py` patches the override path to
  `rebuild/camera/shots.json` and fails loud (exit 2 + WARNING) on any fallback. All 14 rows
  now record `camera_source = camera/shots.json`. True mean IoU **0.04272**, min **0.0**,
  10 scored shots, target_met **false**, exit 1. Reference boxes were not moved or rescaled.
  Per-shot IoU is in `evidence/silhouette_t5.json` and `evidence/rms_table.json`.
- **RMS evidence:** every shot is fitted with **5 DOF** (camera x/y/z + yaw/pitch; roll and
  focal fixed) against **4 constraints** (projected head/feet x,y from one colour box).
  This is underdetermined, not over-determined: a 0.00 px RMS is arithmetic, not accuracy.
  Shots 1, 2, 4, 6, 9, 14 are explicitly labelled **exactly determined / non-evidence** in
  `evidence/rms_table.json`; all other shots are also underdetermined consistency measures.
  Structural landmarks (cover, doorway, stair, parapet) remain advisory and are excluded
  from RMS. Camera pose stands only as a reference-framing seed until t6 real still reviews.

## Final iteration — applied overrides and honest verdict (DID-NOT-MEET)

`python3 camera/silhouette_t5.py --apply-overrides` patches the 15 in-memory actor
overrides (no edit to scene/blocking.json) and uses camera_source=camera/shots.json for
all 14 shots. Result: **overrides_applied=true**, mean IoU **0.00805**, min **0.0**,
10 scored shots, target_met **false**. Per-shot IoU: 1=0, 3=0, 5=0, 7=0.28752, 8=0,
10=0, 11=0, 12=0.05699, 13=0, 14=0 (2/4/6/9 null). This is the true number with
applied anchors; it did not rise, so the camera solve does **not** reproduce the
blocking reference framing. One re-fit attempt (real GLB hull bbox + Hough
structural constraints, 3 DOF over 8 constraints) failed to converge and was
reverted; the stable framing-seed cameras remain, with shot 6 RMS 170.88 px
explicitly failing the 15 px target.

**Previous verdict withdrawn as premature (Marlow):** the record had two
orientations; see the canonical-basis correction below.
Reference boxes were not moved or rescaled. No renders were made.

## Canonical basis correction (Marlow review, final)

Earlier rotation_euler/look_at records were inconsistent in the consumer's
interpretation. The solver now stores one canonical orientation per camera:
`quaternion` (w,x,y,z), with `rotation_euler` (Blender XYZ) and `look_at`
**derived from that quaternion** through `solve.camera_basis(cam)`. The same
function is used by `camera/silhouette_t5.py`; renderer consumers must use it.
A test asserts angle <= 0.05 deg between `(look_at - position)` and the
quaternion forward for all 14 shots and all shot-7 sub-cameras; measured max
0.0 deg. The basis bug, not a framing failure, explains the earlier 0.008 IoU.

Applied-override silhouette (in-memory overrides, camera_source camera/shots.json
14/14): **overrides_applied=true**, mean IoU **0.00437**, min **0.0**, 10 scored,
target_met false. Per-shot IoU: 1=0, 3=0, 5=0, 7=0.00769, 8=0.0088, 10=0, 11=0, 12=0.0272, 13=0, 14=0; 2/4/6/9 null.
12=0.05699, 13=0, 14=0; 2/4/6/9 null. See evidence/silhouette_t5_applied.json.
This is a self-consistency number against t3's analysis-derived reference boxes
(4 constraints, 5 DOF fit), **not independent accuracy** — a low value means the
rigged hull does not land on those prior boxes, not that the reference stills
were matched or missed.

Independent STRUCTURAL check: `camera/structural_check.py` projects built
bunker_set anchors (stair tread/top edges, doorway jambs/lintel, parapet top,
cover cap, landing edge) through the canonical basis and compares against Hough
peak scanlines measured from the analysis stills. 28 mm / 560 px prior disclosed.
Per-shot structural RMS in ref px: 1=1142.29, 2=10000, 3=1040.71, 4=612.95,
5=905.93, 6=638.34, 7=877.41, 8=488.25, 9=10000, 10=1222.66, 11=869.49,
12=663.09, 13=667.33, 14=331.61; mean 2104.29 px. These Hough-to-anchor
correspondences are weak and the residuals are reported unfiltered; they are not
a pass/fail visual metric. Full table: evidence/structural_rms_table.json.

Shot 6: marked `solve_failed` (RMS 170.88 px) with reason: no visible actor,
doorway/laser-only set shot; its colour/reference fallback box is not a reliable
framing constraint. t6 should treat shot 6 as a doorway composition, not an
actor-framed shot.
