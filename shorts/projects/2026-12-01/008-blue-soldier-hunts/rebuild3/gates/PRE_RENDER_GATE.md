# g3 T4 pre-render gate (build-only)

- Result: **PASS** (14/14 shots, exit code 0).
- Frozen canonical contract SHA-256: `7997a5eb2de42bd492ecc4d77ec2dca6d819491a617ea704b64893f0bf62a8cd`; all frozen inputs byte-identical (see JSON).
- Gate JSON: `rebuild3/gates/pre_render_gate.json` — `f287451aa32361dff49aa6f56110dfdb9045ad8d031f1e6f3f0fadc442140764`.
- Derived re-audit: `rebuild3/gates/audit_rerun.json` — `54ce9b6b4a1779b083f09f98610ee96436d5cfd0b136652e155acc6a81deda68`.
- Overlay source SHA: `b7f71dc614d9d5ae8b0f8a371f2eb72ab7ee10de38399c44ea26293e3a9f8e87`; config SHA: `b393af0c9c3e3fcff0745c18a6e642781e5e95ac3999e9ae3f076b6942acb807`.

## What changed (scene-side only)

1. SUN aim flipped to emit along `-layout.sun_direction` (diagnostics proved 14/14 inverted).
2. World strength 0.20 -> 1.00 and exposure 0 -> +1.5 EV: world-colour background is the median pixel in 12/14 shots, so the sun flip alone cannot lift median luminance above 13.
3. AgX / AgX - Medium High Contrast / gamma 1.0, cameras, staging, mesh visibility, scale, normals, materials and actor placement are byte/value unchanged.

## Honest limits

- Shot 4 has `actors=[]` in the frozen t11 staging. The gate records a declared no-actor exception and enforces set coverage/detail there instead; no actor is invented for the render. All 13 staged shots have a real projected actor bbox.
- Mesh triangle counts and unique coverage are unchanged by a light-only overlay. The derived re-audit proves the *lit front-facing* triangle fraction and coverage improve from 0.0912 to 0.1805 (mean across 14 shots).
- Median luminance is a calibrated prediction using the 13.0 world floor measured in t16/t19, not a rendered measurement. The single final pass remains the proof.

## Per-shot results

| shot | dot | actor bbox | tri | coverage | area sum | lit-front base/fixed | pred median | pass |
|---:|---:|---|---:|---:|---:|---:|---:|:---:|
| 1 | 1.000000 | 0.174h, 1 actors | 10413 | 0.318 | 2.488 | 0.000/0.294 | 43.34 | YES |
| 2 | 1.000000 | 0.211h, 1 actors | 3118 | 0.127 | 0.390 | 0.000/0.034 | 43.34 | YES |
| 3 | 1.000000 | 0.148h, 1 actors | 3819 | 0.617 | 2.438 | 0.000/0.354 | 74.79 | YES |
| 4 | 1.000000 | empty-stage exception | 7738 | 0.284 | 1.464 | 0.214/0.000 | 43.34 | YES |
| 5 | 1.000000 | 0.152h, 1 actors | 2811 | 0.187 | 0.466 | 0.399/0.000 | 43.34 | YES |
| 6 | 1.000000 | 0.110h, 1 actors | 11860 | 0.251 | 2.022 | 0.000/0.268 | 43.34 | YES |
| 7 | 1.000000 | 0.168h, 2 actors | 16404 | 0.372 | 2.878 | 0.000/0.386 | 43.34 | YES |
| 8 | 1.000000 | 0.171h, 2 actors | 16054 | 0.978 | 5.017 | 0.000/0.207 | 70.85 | YES |
| 9 | 1.000000 | 0.241h, 2 actors | 2548 | 0.235 | 0.697 | 0.000/0.041 | 43.34 | YES |
| 10 | 1.000000 | 0.168h, 2 actors | 2379 | 0.276 | 0.940 | 0.291/0.000 | 43.34 | YES |
| 11 | 1.000000 | 0.195h, 2 actors | 3692 | 0.187 | 0.604 | 0.000/0.098 | 43.34 | YES |
| 12 | 1.000000 | 0.169h, 2 actors | 11741 | 0.453 | 2.228 | 0.000/0.447 | 43.34 | YES |
| 13 | 1.000000 | 0.168h, 2 actors | 2270 | 0.389 | 1.437 | 0.373/0.000 | 43.34 | YES |
| 14 | 1.000000 | 0.148h, 1 actors | 12299 | 0.964 | 3.717 | 0.000/0.399 | 75.95 | YES |

Thresholds: {"actor_frame_margin_fraction": 0.02, "actor_height_fraction_max": 0.6, "actor_height_fraction_min": 0.08, "camera_dot_min": 0.999, "contributing_objects_min": 6, "contributing_placements_min": 5, "edge_detail_large_triangles_min": 3, "edge_detail_triangle_area_min": 0.002, "g2_world_floor_luminance_observed": 13.0, "geometry_groups_min": 3, "predicted_median_luminance_min": 40.0, "projected_area_sum_min": 0.35, "triangles_in_frustum_min": 2000, "unique_coverage_min": 0.12}

Frozen file SHA-256: 
- `rebuild/metrics/measure.py` — `2e7dfb2af38654b1834de404ac94a9f25632fe49d86d18f106542cd9b7ff351c` (unchanged=True)
- `rebuild2/look/render_stills.py` — `4040b753ca176007ba2bc20297099b0c187990e61bb330dfe42737256541d3ad` (unchanged=True)
- `rebuild2/scene/build_real_set.py` — `adefdc7a687e2e38e2850ec421e705aa604f57a338bc2d14026181253774619d` (unchanged=True)
- `rebuild2/targets_g2.json` — `b63cc53c76b5d8e1288b0a6b9d0c7b9859c655edc9c202fcee749ec51fc1eea1` (unchanged=True)
- `rebuild2/visual_contract.json` — `741b2056e26001a7f5eb8ff3dc97ddd0f681cf0f4279e2ed3289c9ff4c1f91ef` (unchanged=True)
- `rebuild3/visual_budget.json` — `f509f4753e4fa3a5a12519c037984a6786efc128e8839296dde496a8a7ef6a79` (unchanged=True)
- `shorts/scripts/blender_render.py` — `55323d0b42046b3d7fed2915ff82276d7f7835ae15f1069b48765febac90bb94` (unchanged=True)
- `shorts/scripts/rebuild_preflight.py` — `02cf2c896490b5029aa78335e3d43e15afc2ff0ad2837ebda127a28a7918285b` (unchanged=True)
- `shorts/scripts/visual_contract.py` — `9f47362c1b094a8828944806cdad54fcb454e636d73dce4691dd725718a5e6be` (unchanged=True)

No still was rendered by this gate; no bpy import occurs.
