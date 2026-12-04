# g3 T4 evidence: scene-side fix + pre-render gates (no render by t20)

## Exit codes and SHAs

| check | command | exit | SHA-256 of output |
|---|---|---:|---|
| pre-render gate | `python3 rebuild3/gates/pre_render_gate.py` | 0 | `f287451aa32361dff49aa6f56110dfdb9045ad8d031f1e6f3f0fadc442140764` (gate JSON) |
| gate sidecar | sidecar written by gate | 0 | `be57168d9a384272011d889cc733a52f90bb39451ccfc90ca615f54f6ff67cc8` |
| gate report | gate-generated MD | 0 | `027dd823cdb38f5e758be884e5abdef80aaf044c268199b6b43f88741ebb407a` |
| derived re-audit | `python3 rebuild3/gates/audit_rerun.py` | 0 | `54ce9b6b4a1779b083f09f98610ee96436d5cfd0b136652e155acc6a81deda68` |
| frozen contract check | `python3 shorts/scripts/visual_contract.py check --contract …/rebuild2/visual_contract.json` | 0 | `f0cac23c1ae0ea260b9dd191bc2bee211a5fe242f7ebc3100088597935a8cd12` |
| g3 budget verify | `sha256sum -c rebuild3/visual_budget.json.sha256` | 0 | `91e2435aa5aa8bcd44ae002e6d926e4ec6e84381859cb2838750419eefaa1b0a` |

Frozen contract canonical SHA-256 (unchanged): `7997a5eb2de42bd492ecc4d77ec2dca6d819491a617ea704b64893f0bf62a8cd`.
Budget raw SHA-256 (unchanged since t18 freeze): `f509f4753e4fa3a5a12519c037984a6786efc128e8839296dde496a8a7ef6a79`.

New t20 source files:

| file | SHA-256 |
|---|---|
| `rebuild3/scene/g3_scene_overlay.py` | `b7f71dc614d9d5ae8b0f8a371f2eb72ab7ee10de38399c44ea26293e3a9f8e87` |
| `rebuild3/scene/render_g3.py` | `d8e2ad36de5c12989da64c5399a83805f4de282f732782d45ce50f5cd4860dfc` |
| `rebuild3/gates/pre_render_gate.py` | `a09a3e730e88ec578ab9b546d482d5eae0268d1b72a3987a4d6848aa17af2e96` |
| `rebuild3/gates/audit_rerun.py` | `3897b099d102beeeea853e872bc1bda88f50d0900b918da2963d64889fd4eae8` |

The gate JSON's `frozen_files` map lists the raw SHA-256 and unchanged flag for
every frozen file; all are `unchanged: true` and `errors: []`.

## Change diff and rationale

- `rebuild3/scene/g3_scene_overlay.py` (new): flips the SUN aim to emit along
  `-layout.sun_direction` (t17: rays upward in 14/14; t19: identical pixels prove
  this is the dominant failure), raises world strength 0.20 -> 1.00 and exposure
  0 -> +1.5 EV.  World-colour pixels are 58.82% of shot 7 and are the median in
  12/14 shots, so flipping the sun alone cannot lift the median above the observed
  13.0 floor.  AgX / AgX - Medium High Contrast / gamma 1.0, cameras, staging,
  mesh visibility/scale/normals/materials and actors are unchanged.
- `rebuild3/scene/render_g3.py` (new): thin wrapper that imports the byte-identical
  `rebuild2/look/render_stills.py` harness and patches only `build_world` (apply
  scene overlay after build) and `make_camera` (apply exposure after the harness
  sets view state).  No duplicate chunk driver, no reference frame input.  The ONE
  final pass in t21 should invoke this entry point, not the g2 harness directly.
- `rebuild3/gates/pre_render_gate.py` (new): pure Python, no bpy import, no render
  call.  Per shot it checks camera dot, staged actor projection, triangle coverage,
  edge/detail proxies and a stated calibrated luminance prediction.  Exit 0 for
  all 14 with explicit thresholds recorded in the gate JSON/MD.
- `rebuild3/gates/audit_rerun.py` (new): build-only derived re-audit.  Blender `-b`
  startup hangs in this worker shell (repeated bounded attempts produced no Blender
  output), so the t17 bpy audit script could not be re-invoked here.  The overlay
  changes no mesh/camera data, so the t17 triangle and coverage numbers remain
  exact; this script re-evaluates the *lit front-facing* term from those audited
  values.  Mean lit-front fraction improved 0.091171 -> 0.180502 (10 shots gain
  direct sun, 4 lose it and are covered by the ambient lift); triangle counts and
  screen coverage are unchanged by design.

## No renders or reference inputs from t20

No `bpy.ops.render` call, still, contact sheet, reference-frame copy or network
action was made in t20.  The two diagnostic stills under `rebuild3/diagnostics/`
belong to t19 and were only read as evidence.  The single final 14-still pass is
t21's work and must use `rebuild3/scene/render_g3.py`.

## Honest exception

Shot 4 has `actors: []` in the frozen `rebuild2/camera/staging2.json`.  The gate
records a declared no-actor exception and enforces set coverage/detail there; no
actor was invented for the render.  All other 13 shots have real projected actor
bboxes.  Median luminance is a prediction calibrated to the observed g2 floor,
not a rendered measurement.
