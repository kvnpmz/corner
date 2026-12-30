# No-spoiler decimation tests

Second test set: the rear wing/spoiler was removed from the original
`/workspace/films/ps2/corner/car/white_mesh.glb` **first**, the attachment opening was capped, and
then the cleaned mesh was decimated. The original `white_mesh.glb` was not modified.

## Method

- Wing removal (trimesh / Python): selected faces with centroid `x < -0.70` and `y_up > 0.10`
  (glTF/trimesh coordinates: x = length with front +x, y = up, z = lateral).
- That isolated the wing + endplates + cradle/uprights as one connected island:
  12,789 faces / 6,397 vertices, bbox x[-0.9965, -0.7207], y_up[0.0982, 0.2586],
  z[-0.3882, 0.3403].
- The island touched the body through a single 23-edge opening on the deck's +z shoulder:
  x[-0.7978, -0.7394], y_up ~0.098-0.103, z[0.3053, 0.3292]. Deleting the island leaves no stump
  on the opposite side (the generator's -z mount was not topologically joined to the body).
- Hole repair: the rim was flattened onto the local deck vertex layer (y = 0.09825; max vertex
  shift about 0.004) and closed with a 23-triangle fan cap. Result is a closed, watertight,
  winding-consistent single-component mesh.
- Decimation (Blender 5.2.5, Decimate modifier, COLLAPSE, `use_collapse_triangulate=True`,
  Blender units; glTF coordinates: x = length, y = up, z = lateral).

## Results (verified with trimesh)

| file | bytes | verts | tris | watertight / 1 comp | Euler | volume | area | bounds size (L x H x W) |
|---|---:|---:|---:|:---:|---:|---:|---:|---|
| original (`../white_mesh.glb`, with spoiler) | 4,898,472 | 135,947 | 272,190 | yes / yes | -148 | 0.5431 | 6.4380 | 1.9585 x 0.6009 x 0.9665 |
| `white_mesh_no_spoiler.glb` | 4,668,748 | 129,574 | 259,424 | yes / yes | -138 | 0.5404 | 6.1424 | 1.9585 x 0.6009 x 0.9665 |
| `white_mesh_no_spoiler_2500_vertices.glb` | 92,540 | 2,500 | 5,276 | yes / yes | -138 | 0.5394 | 6.1969 | 1.9591 x 0.5995 x 0.9689 |
| `white_mesh_no_spoiler_2500_triangles.glb` | 42,572 | 1,112 | 2,500 | yes / yes | -138 | 0.5382 | 6.2499 | 1.9593 x 0.6025 x 0.9690 |

Notes on counts: the cleaned closed mesh has Euler characteristic chi = -138 (V - E + F), so a
closed triangulated mesh with 2,500 vertices has F = 2*(V - chi) = 5,276 triangles (and 2,500
triangles gives 1,112 vertices). Both tests therefore hit their stated targets exactly. The
first folder's 2,500-vertex test landed at 2,350 vertices because its formula assumed chi = 2.

## Visual read

- **Spoiler removal works cleanly.** Side and rear 3/4 views show a smooth fastback rear deck;
  no wing, endplates or uprights remain. Under extreme close-up the full-res cap is a flat,
  flush patch (~6 cm x 2.4 cm in model units) on the deck shoulder.
- **2,500 vertices / 5,276 tris:** silhouette, roof, arches and overall proportions survive;
  wheels/spokes soften noticeably, mirrors and fascia lose crispness, and the wing is simply
  gone. Close-up inspection shows a tiny pinch near the cap and minor shading artifacts.
- **2,500 triangles / 1,112 tris:** wheels turn into crude star shapes, lights/mirrors become
  blobs, the front fascia smears, and the existing rear glass/deck seam collapses into a dark
  crease in the rear 3/4 view. Still recognizable as a car in side view, but not a hero asset.
- Removing the wing first does not rescue the decimation losses elsewhere; it only gives a
  cleaner roofline/rear deck. For a 2,500-6,000-triangle final car, rebuild the mesh from the
  GLB as a reference (as planned for `gt3.py`) rather than shipping a decimated GLB directly.

## Files

- `white_mesh_no_spoiler.glb` - full-res cleaned original (wing removed + capped), before decimation
- `white_mesh_no_spoiler_2500_vertices.glb` - decimated, 2,500 verts / 5,276 tris
- `white_mesh_no_spoiler_2500_triangles.glb` - decimated, 1,112 verts / 2,500 tris
- `original_no_spoiler_4views.png` - 2x2 clay views of the cleaned full-res mesh
- `2500_vertices_4views.png` - 2x2 clay views of the 2,500-vertex decimation
- `2500_triangles_4views.png` - 2x2 clay views of the 2,500-triangle decimation
- `comparison_no_spoiler_original_2500_vertices_2500_triangles.png` - 3 rows x 2 views (side, front 3/4)
- `comparison_with_spoiler_vs_no_spoiler.png` - 2 rows x 2 views (side, rear 3/4) showing the wing removal
