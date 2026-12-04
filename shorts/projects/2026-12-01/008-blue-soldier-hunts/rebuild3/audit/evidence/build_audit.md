# g3 T2 — build-only audit (no renders)

Replayed all 14 `rebuild2/camera/shots2.json` cameras against the real PolyFork set built by `rebuild2/scene/build_real_set.py`. No `bpy.ops.render` call and no image file was opened. g2 median luminance is quoted from `rebuild2/look/VERDICT.md` as evidence only.

- Blender: `5.0.0`; elapsed `12.018387 s`
- Contract canonical SHA-256: `7997a5eb2de42bd492ecc4d77ec2dca6d819491a617ea704b64893f0bf62a8cd` (unchanged)
- Scene triangles: `32057`; placements `38`; mesh objects `51`

## Per-shot rows

| shot | camera pos | lens/roll | dot(solved,actual) | tris in frustum | coverage(union/sum) | depth near–far m | front/back % | placements/objects | mats | occlusion flags | g2 median lum (evidence only) |
|---:|---|---|---:|---:|---:|---|---|---:|---|---|---:|
| 1 | `[-3.148562, 3.091877, 5.164465]` | 26.242988 / 0.08 | 1.000000 | 10413 | 0.318 / 2.488 | 0.839638–9.927948 | 53.4/46.6 | 21/25 | 1 | SUN rays point upward (illumination away from set) | 13.0 |
| 2 | `[-4.29558, 3.178793, 5.334528]` | 21.926952 / -0.08 | 1.000000 | 3118 | 0.127 / 0.390 | 0.786298–9.25921 | 47.2/52.8 | 9/9 | 1 | SUN rays point upward (illumination away from set) | 13.0 |
| 3 | `[-0.5, -6.10857, 2.6]` | 34.151435 / -0.08 | 1.000000 | 3819 | 0.617 / 2.438 | 1.6844–3.679941 | 66.3/33.7 | 11/15 | 1 | SUN rays point upward (illumination away from set) | 13.0 |
| 4 | `[-1.538844, -6.103241, 3.398813]` | 31.272477 / 0.0 | 1.000000 | 7738 | 0.284 / 1.464 | 2.868482–11.255007 | 50.4/49.6 | 16/16 | 1 | SUN rays point upward (illumination away from set) | 13.0 |
| 5 | `[2.190021, -4.011066, 4.69425]` | 23.973238 / 0.08 | 1.000000 | 2811 | 0.187 / 0.466 | 2.825253–9.192943 | 49.7/50.3 | 6/6 | 1 | SUN rays point upward (illumination away from set) | 13.0 |
| 6 | `[-3.341192, 0.42236, 5.163035]` | 24.479816 / 0.08 | 1.000000 | 11860 | 0.251 / 2.022 | 2.804082–10.216023 | 53.3/46.7 | 21/30 | 1 | SUN rays point upward (illumination away from set) | 13.0 |
| 7 | `[-3.327353, 2.987714, 5.208015]` | 27.93429 / 0.08 | 1.000000 | 16404 | 0.372 / 2.878 | 0.812222–9.866296 | 53.1/46.9 | 24/29 | 1 | SUN rays point upward (illumination away from set) | 13.0 |
| 8 | `[-0.094818, -6.088761, 1.945033]` | 39.9327 / -0.08 | 1.000000 | 16054 | 0.978 / 5.017 | 1.605604–9.72106 | 55.3/44.7 | 25/33 | 1 | largest nearest occluder back-facing, SUN rays point upward (illumination away from set) | 36.18 |
| 9 | `[-1.731851, 2.7, 4.554075]` | 20.462352 / -0.08 | 1.000000 | 2548 | 0.235 / 0.697 | 0.524614–6.464564 | 49.2/50.8 | 7/7 | 1 | SUN rays point upward (illumination away from set) | 13.0 |
| 10 | `[3.588913, -4.424999, 6.181046]` | 58.733294 / 0.08 | 1.000000 | 2379 | 0.276 / 0.940 | 3.473706–11.102469 | 51.8/48.2 | 6/6 | 1 | SUN rays point upward (illumination away from set) | 13.0 |
| 11 | `[-4.083955, 2.489623, 5.864497]` | 18.839415 / -0.08 | 1.000000 | 3692 | 0.187 / 0.604 | 0.975337–7.893467 | 49.3/50.7 | 10/10 | 1 | SUN rays point upward (illumination away from set) | 13.0 |
| 12 | `[-3.21087, 2.988765, 5.729079]` | 28.542094 / 0.08 | 1.000000 | 11741 | 0.453 / 2.228 | 0.701116–9.338801 | 53.4/46.6 | 20/20 | 1 | SUN rays point upward (illumination away from set) | 13.0 |
| 13 | `[4.27074, -3.169963, 4.494802]` | 60.0 / 0.0 | 1.000000 | 2270 | 0.389 / 1.437 | 2.268449–10.260612 | 48.7/51.3 | 6/6 | 1 | SUN rays point upward (illumination away from set) | 13.0 |
| 14 | `[-0.939729, -5.661531, 0.6525]` | 19.625816 / 0.0 | 1.000000 | 12299 | 0.964 / 3.717 | 0.348502–7.306216 | 53.3/46.7 | 24/33 | 1 | SUN rays point upward (illumination away from set) | 27.17 |

## GLB import / visibility / scale / material

| source GLB | imported meshes | tris (manifest) | bbox scale ratios | materials | vertex colours | hidden | placed clones |
|---|---:|---:|---|---|---|---:|---:|
| `concrete-pillbox-ea855a.glb` | 2 | 780 (780) | `[1.0, 1.0, 1.0]` scale_ok=True | Material_0.063 | Color | 0 | 1 |
| `sanctuary-stair-run-0a2120.glb` | 1 | 1800 (1800) | `[1.0, 1.0, 1.0]` scale_ok=True | Material_0.064 | Color | 0 | 1 |
| `ammo-crate-ee3ec0.glb` | 5 | 845 (845) | `[1.0, 1.0, 1.0]` scale_ok=True | Material_0.065, Material_1.003, Material_2.001, Material_3.001, Material_4.001 | Color | 0 | 3 |
| `world-war-ii-ba2289.glb` | 214 | 93276 (93276) | `[1.0, 1.0, 1.0]` scale_ok=True | Material_0.066, Material_0.067, Material_0.068, Material_0.069, Material_0.070, Material_0.071, Material_0.072, Material_0.073, Material_0.074, Material_0.075, Material_0.076, Material_0.077, Material_0.078, Material_0.079, Material_0.080, Material_0.081, Material_0.082, Material_0.083, Material_0.084, Material_0.085, Material_0.086, Material_0.087, Material_0.088, Material_0.089, Material_0.090, Material_0.091, Material_0.092, Material_0.093, Material_0.094, Material_0.095, Material_0.096, Material_0.097, Material_0.098, Material_0.099, Material_0.100, Material_0.101, Material_0.102, Material_0.103, Material_0.104, Material_0.105, Material_0.106, Material_0.107, Material_0.108, Material_0.109, Material_0.110, Material_0.111, Material_0.112, Material_0.113, Material_0.114, Material_0.115, Material_0.116, Material_0.117, Material_0.118, Material_0.119, Material_0.120, Material_0.121, Material_0.122, Material_0.123, Material_0.124, Material_0.125, Material_1.004, Material_1.005 | Color | 0 | 33 |

## Scene state

- Engine `BLENDER_EEVEE`, `[720, 1280]`, samples `64`, view `AgX` / `None`, exposure `0.0`, gamma `1.0`.
- World `WLD_BunkerSky`: colour `[0.045, 0.062, 0.092]`, strength `0.2`.
- Lights: LGT_Bounce_Doorway AREA energy=55.0 shadow=False dir=[0.819232, 0.0, -0.573462]; LGT_Fill_LowSky AREA energy=72.0 shadow=False dir=[0.566666, 0.598147, -0.566666]; LGT_Sun_HardUpperRight SUN energy=3.45 shadow=True dir=[-0.651718, 0.220874, 0.725588]
- SUN direction sanity: inverted=True, rays_upward=['LGT_Sun_HardUpperRight'] (Blender SUN shines along its local -Z; layout sun_direction is a vector from the set TOWARD the sun, so the light object must aim at -sun_direction.)

## t8 hypothesis tests

- **SUPPORTED** — SUN illumination inverted (light rays point away from set): `{"affects_shots": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14], "sun_inverted": true, "sun_ray_convention": "Blender SUN shines along its local -Z; layout sun_direction is a vector from the set TOWARD the sun, so the light object must aim at -sun_direction.", "sun_rays_upward": ["LGT_Sun_HardUpperRight"]}`
- **SUPPORTED** — ambient/world contribution too dim to rescue inverted sun: `{"lights": [{"direction": [0.819232, 0.0, -0.573462], "energy": 55.0, "name": "LGT_Bounce_Doorway"}, {"direction": [0.566666, 0.598147, -0.566666], "energy": 72.0, "name": "LGT_Fill_LowSky"}, {"direction": [-0.651718, 0.220874, 0.725588], "energy": 3.45, "name": "LGT_Sun_HardUpperRight"}], "world_colour": [0.045, 0.062, 0.092], "world_strength": 0.2}`
- **NOT SUPPORTED** — backface culling / inverted normals: `{"materials_with_backface_culling": [], "note": "~50/50 front/back is expected for closed solids seen from outside; it is not evidence of inverted normals.", "scene_back_area_fractions": [0.498671, 0.490531, 0.42659, 0.483721, 0.461381, 0.490074, 0.495527, 0.440268, 0.487751, 0.488327, 0.488274, 0.496768, 0.497688, 0.430631], "scene_triangle_back_fractions": [0.466148, 0.527903, 0.336737, 0.496252, 0.50338, 0.466863, 0.468605, 0.447303, 0.507849, 0.482135, 0.506501, 0.4664, 0.513216, 0.467111], "shots_back_fraction_gt_75pct": []}`
- **NOT SUPPORTED** — occluding wall interiors (camera inside or behind geometry): `{"all_nearer_hit_shots": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14], "camera_inside_bbox_or_mesh_shots": [], "cross_object_occluder_shots": [], "low_unique_coverage_shots": [], "note": "Most nearer hits are the same placement's own front surface before its bbox centre, not a true occluder."}`
- **NOT SUPPORTED** — shader / vertex-colour darkness: `{"objects_missing_attribute": 0, "objects_with_near_zero_attribute": 0, "objects_with_nonzero_attribute": 51, "palette_attribute": "Color"}`
- **NOT SUPPORTED** — render-state mismatch vs g2 still harness: `{"builder_default_mismatches": [{"actual": "None", "expected": "AgX - Medium High Contrast", "field": "look"}, {"actual": 64, "expected": 16, "field": "eevee_samples"}], "harness": {"clip_end": 1000.0, "clip_start": 0.1, "eevee_samples": 16, "exposure": 0.0, "film_transparent": false, "gamma": 1.0, "look": "AgX - Medium High Contrast", "render_engine": "BLENDER_EEVEE", "resolution": [720, 1280], "source": "rebuild2/look/render_stills.py lines 168-181", "view_transform": "AgX"}, "harness_overrides_these_before_render": true, "note": "render_stills.py sets look/samples/clip explicitly before each still, so builder defaults do not reach the g2 stills."}`

## Ranked root causes

1. SUN illumination inverted (light rays point away from set) — evidence shots 14/14 (supported=True)
2. ambient/world contribution too dim to rescue inverted sun — evidence shots 14/14 (supported=True)
3. backface culling / inverted normals — evidence shots 0/14 (supported=False)
4. occluding wall interiors (camera inside or behind geometry) — evidence shots 0/14 (supported=False)
5. shader / vertex-colour darkness — evidence shots 0/14 (supported=False)
6. render-state mismatch vs g2 still harness — evidence shots 0/14 (supported=False)

## Input SHA-256

- `rebuild2/visual_contract.json:canonical_sha256` — `7997a5eb2de42bd492ecc4d77ec2dca6d819491a617ea704b64893f0bf62a8cd`
- `shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/assets/polyfork/ammo-crate-ee3ec0.glb` — `298d74669f5c026163b71facbb46d00abfe5d6b16eb0a311f53bad8249589b4d`
- `shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/assets/polyfork/concrete-pillbox-ea855a.glb` — `e8f23cc214737515c9a06bca894d201f6f4f7c0d61afb19772b477004952db4c`
- `shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/assets/polyfork/manifest.json` — `92b899cbf4de6cdcca8ead9b74a5f35d9f39b49287df4ca4e92ca5a1384812e1`
- `shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/assets/polyfork/sanctuary-stair-run-0a2120.glb` — `14b2547df58ddfce059c43739460fcd7a43df04750e8a94f678e3ba2f8b9ebcf`
- `shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/assets/polyfork/world-war-ii-ba2289.glb` — `c8be3aead6c86de0cfe62dd50317fa4c0af29518167503ae235e2b1b1ef7ea27`
- `shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/metrics/measure.py` — `2e7dfb2af38654b1834de404ac94a9f25632fe49d86d18f106542cd9b7ff351c`
- `shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/scene/layout.json` — `e88b7cc918d2a519cac9383cd37018691d7fd347ee7ca7fc9aa0668ac39faab6`
- `shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/scene/lighting.py` — `0a82994573a78dc8841a45d00991f877bd6238082a372e24ed93ca7060e6f1ca`
- `shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild2/camera/shots2.json` — `3e2a09ec42c15bc449a49a84c990182f013e3b6ef9418a47e2fac043e52030b8`
- `shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild2/camera/staging2.json` — `1c26f0b4a2b4e72cd2d91d2d7fbf5082f80c9c710536952e211d6b8f5c72b335`
- `shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild2/look/VERDICT.md` — `50d48c701d2aa5dbc45c944836ab44f28bb193051589d30d659e1a1ea06b903c`
- `shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild2/look/render_stills.py` — `4040b753ca176007ba2bc20297099b0c187990e61bb330dfe42737256541d3ad`
- `shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild2/scene/build_real_set.py` — `adefdc7a687e2e38e2850ec421e705aa604f57a338bc2d14026181253774619d`
- `shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild2/scene/world.json` — `83bfe15b8df9dffe815c976556077127807909bb07fc057af677d15d0fe56cea`
- `shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild2/visual_contract.json` — `741b2056e26001a7f5eb8ff3dc97ddd0f681cf0f4279e2ed3289c9ff4c1f91ef`
- `shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild3/audit/audit_build.py` — `dc5240c525fcc7a5708b7ec2b58dd3be3b1893b54c15243ef537671cf5962fb1`
- `shorts/scripts/visual_contract.py` — `9f47362c1b094a8828944806cdad54fcb454e636d73dce4691dd725718a5e6be`

- `rebuild3/audit/evidence/build_audit.json` — `dbb90f7ef8bfa8f11ab26375c8e361fca205db9e7e829a8c679c84358dbfb6a0`

Full machine-readable per-shot ray probes, normals, lights and state hashes are in `evidence/build_audit.json`; `evidence/sha256_manifest.json` lists every input/output hash.
