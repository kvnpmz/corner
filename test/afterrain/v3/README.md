# Stella V3

Play `../Stella_v3.mp4` for the six-second ferry shot. In `../Stella_v3_comparison.mp4`, V2 is on the left and V3 is on the right. The still `Stella_v3_comparison.png` shows frames 37 and 98. Watch the eyelids during the turn, the collar under the jaw and the fingertips against the sleeve.

The renderer submits exactly **7,500 character triangles** at each of the 180 poses. The count excludes the set, birds and harbour. V2 submitted 17,908 character triangles, including zero-area wedges at the ends of tubes and spheres. All V3 triangles have positive area.

| Character part | V2 submitted | V3 submitted |
| --- | ---: | ---: |
| Head and neck | 8,776 | 3,592 |
| Hair | 1,204 | 918 |
| Eyes and highlights | 1,504 | 316 |
| Hands and nails | 978 | 644 |
| Ring | 54 | 36 |
| Knit collar | 336 | 336 |
| Jacket and sleeves | 5,056 | 1,658 |
| **Total** | **17,908** | **7,500** |

The face and jacket use fixed triangle layouts chosen across seven poses. The reduction gives extra weight to the eyelids, smile, lapels and shoulders. The face retains its expression targets. Four rows of triangles connect the jaw to the knit, and the jacket opening now matches the knit edge for edge. The eyes use curved front surfaces inside the sockets. The camera, performance, six-second timing, painted textures, lighting and AAC track come from V2.

## Rebuild or inspect

Run these commands from `v3/`. Use the workspace Python environment or set `PYTHON` to an interpreter with the packages in `requirements.txt`. Rendering needs OpenGL 3.3 via EGL and FFmpeg with libx264.

```sh
sh run
${PYTHON:-/workspace/venv/bin/python} -B src/check.py
```

- `sh run 720 37 50 98 124` renders individual stills in `proof/`.
- `${PYTHON:-/workspace/venv/bin/python} -B src/check.py --mesh-only` checks the character without rendering. It verifies distinct, finite, non-degenerate triangles, part counts, mesh boundaries and shared positions at both collar edges. The full check also decodes the film and any comparison and compares their audio hashes to the original track.
- `sh compare` builds the comparison from both films in the parent folder. It needs FFmpeg with drawtext.
- `${PYTHON:-/workspace/venv/bin/python} -B src/export_glb.py 98` exports `Stella_v3.glb`. This is a static, waist-up inspection mesh of the selected frame with the painted lighting baked into a texture. It has no rig, set or screen-space finishing effects. The animation lives in the Python source.

The included `data/renzo.npz` and `data/coat.npz` are ready to render independently of V2. Only the optional offline topology builder `reduce.py` needs the original `../v2/` source. It adapts the quadric reduction from Cedar Pass in `test/gpt_amberlift/low7500`.

The assets and renderer derive from Stella V2, Copperline and Amberlift. The head and expression shapes use MakeHuman CC0 data. See `data/CC0.md` and `data/LICENSE` for the asset and DejaVu font notices.
