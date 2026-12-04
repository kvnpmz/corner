# Rebuild2 base cameras (t11)

Generated from `shots2.json` by `camera/mesh_occlusion.py`; do not hand-edit.
Resolution 720x1280, 36 mm sensor, solved forward written as Blender camera -Z.
All 14 dots are +1.000. Build-only: no renders.

| Shot | Position (m) | Lens mm | RMS px | dot | Primary | Actors in-frame / visible |
|---:|---|---:|---:|---:|---|---|
| 01 | [-3.15, 3.09, 5.16] | 26.24 | 6.77 | 1.000 | blue | blue:Y/Y |
| 02 | [-4.30, 3.18, 5.33] | 21.93 | 6.59 | 1.000 | blue | blue:Y/Y |
| 03 | [-0.50, -6.11, 2.60] | 34.15 | 0.80 | 1.000 | red | red:Y/Y |
| 04 | [-1.54, -6.10, 3.40] | 31.27 | 7.90 | 1.000 | set-only |  |
| 05 | [-1.15, -6.05, 5.07] | 37.47 | 4.64 | 1.000 | blue | blue:Y/Y |
| 06 | [-3.34, 0.42, 5.16] | 24.48 | 3.76 | 1.000 | red | red:Y/Y |
| 07 | [-3.33, 2.99, 5.21] | 27.93 | 5.79 | 1.000 | blue | blue:Y/Y, red:Y/Y |
| 08 | [-0.09, -6.09, 1.95] | 39.93 | 6.52 | 1.000 | red | blue:Y/Y, red:Y/Y |
| 09 | [-1.73, 2.70, 4.55] | 20.46 | 1.22 | 1.000 | blue | blue:Y/Y, red:Y/Y |
| 10 | [3.59, -4.42, 6.18] | 58.73 | 4.55 | 1.000 | blue | blue:Y/Y, red:Y/Y |
| 11 | [-4.08, 2.49, 5.86] | 18.84 | 22.92 | 1.000 | blue | blue:Y/Y, red:Y/Y |
| 12 | [-3.21, 2.99, 5.73] | 28.54 | 4.83 | 1.000 | blue | blue:Y/Y, red:Y/Y |
| 13 | [4.00, -2.72, 6.00] | 54.43 | 0.97 | 1.000 | blue | blue:Y/Y, red:Y/Y |
| 14 | [-0.94, -5.66, 0.65] | 19.63 | 2.26 | 1.000 | red | red:Y/Y |

## Notes

- Shot 13 is a solved t10 candidate (not the old `in_world_grid_fallback`); the leap actor's full bbox is in frame and mesh-visible.
- Shot 11 keeps a documented 22.92 px landmark RMS: the t5 stair-target pixel pair is inconsistent with a real 6.26 m ceiling camera; actor framing and mesh visibility take priority over that stale reference pixel distance.
- Secondary actors outside the t5 frame were re-staged on real t10 courtyard/landing/parapet surfaces; see `staging2.json` corrections.
- Shot 2's set now reads across stairs/parapet/walls rather than the old 446-vertex corner sliver; verify with `scene/evidence/build_audit2.json`.
