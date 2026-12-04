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
| 05 | [2.19, -4.01, 4.69] | 23.97 | 9.61 | 1.000 | blue | blue:Y/Y |
| 06 | [-3.34, 0.42, 5.16] | 24.48 | 3.76 | 1.000 | red | red:Y/Y |
| 07 | [-3.33, 2.99, 5.21] | 27.93 | 5.79 | 1.000 | blue | blue:Y/Y, red:Y/Y |
| 08 | [-0.09, -6.09, 1.95] | 39.93 | 6.52 | 1.000 | red | blue:Y/Y, red:Y/Y |
| 09 | [-1.73, 2.70, 4.55] | 20.46 | 1.22 | 1.000 | blue | blue:Y/Y, red:Y/Y |
| 10 | [3.59, -4.42, 6.18] | 58.73 | 4.55 | 1.000 | blue | blue:Y/Y, red:Y/Y |
| 11 | [-4.08, 2.49, 5.86] | 18.84 | 22.92 | 1.000 | blue | blue:Y/Y, red:Y/Y |
| 12 | [-3.21, 2.99, 5.73] | 28.54 | 4.83 | 1.000 | blue | blue:Y/Y, red:Y/Y |
| 13 | [4.27, -3.17, 4.49] | 60.00 | 1.18 | 1.000 | blue | blue:Y/Y, red:Y/Y |
| 14 | [-0.94, -5.66, 0.65] | 19.63 | 2.26 | 1.000 | red | red:Y/Y |

## Notes

- Shot 13 is a solved t10 candidate (not the old `in_world_grid_fallback`); the leap actor's full bbox is in frame and mesh-visible.
- Shot 11 keeps a documented 22.92 px landmark RMS: the t5 stair-target pixel pair is inconsistent with a real 6.26 m ceiling camera; actor framing and mesh visibility take priority over that stale reference pixel distance.
- Secondary actors outside the t5 frame were re-staged on real t10 courtyard/landing/parapet surfaces; see `staging2.json` corrections.
- Shot 2's set now reads 1,796 real GLB vertices (parapet 1,560 + walls 236) instead of the old 446-vertex 0.21x0.19 corner sliver. The doorway/courtyard are honestly still out of that shot's frame.
- Shot 13's leap apex was lowered from t5's z=5.35 (above the real 6.263 m ceiling once the head is added) to z=4.8, keeping a 0.55 m airborne arc; the solved 60 mm courtyard-side camera sees 1,382 real set vertices.
- Shot 6 is no longer treated as set-only: its red actor is staged in-frame and mesh-visible.
