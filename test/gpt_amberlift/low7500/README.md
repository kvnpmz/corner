# Cedar Pass • 7,500-triangle character

A five-second, single-shot 3D animation for the Part 13 visual study. The scene, character performance, camera, surface painting, lettering, music and sound effects are generated locally. No reference video frames or reference sound are used in the render.

## Character budget

The renderer draws 7,500 non-degenerate character triangles per frame, down from 15,484 submitted triangles. The head and neck use 3,468. The remaining 4,032 include eyes, hat, clothes, arms and hands. The mug, props and snow are separate.

- Run `/workspace/venv/bin/python audit.py` to check all 150 frames.
- Run `/workspace/venv/bin/python export_glb.py 0` to write a static, textured GLB of the waist-up character in frame 0, with no mug. Choose any frame from 0 through 149. The GLB uses standard materials. The animation, lighting and grading are in the Python renderer.
- The offline simplifier evaluates collapses in three poses, locks UV seams and weights the eyes and lips. Small round details use fewer sides and the mesh builder omits zero-area triangles at sphere poles and tube ends.

## Reproduce the shot

Run `sh run` from the unpacked directory in the project container. It creates or replaces `Cedar_Pass_7500.mp4` there. It uses the project's Python interpreter and FFmpeg. All runtime assets are included in `data/`. No network access is needed to render.

For a quick look at selected zero-based frames, run `sh run 720 0 35 65 114 149`. This writes PNGs in `proofs/`. The first number sets render width. Use 1080 for the internal resolution of the final render, which is filtered down to 720 × 1280 during encoding.

On a separate Linux machine, use a Python environment with the packages in `requirements.txt`, a working EGL/OpenGL 3.3 driver and FFmpeg with libx264 and AAC. Set `PYTHON` to your interpreter. For example, with an activated environment, use `PYTHON=python sh run`. Mesa software rendering can be selected with `LIBGL_ALWAYS_SOFTWARE=1`. Tested in the project container with Python 3.14, Mesa Intel graphics and FFmpeg 6.1.6. Different drivers may vary slightly in sampling and shading.

## What changed during the study

I sampled both Fragtoons and both proudly.jobless videos across their full running times, inspected key frames at native size and looked at other profiles and Parts 11 and 12 for context. The cabin holds nearly still. The courtyard moves slowly forward. The office and classroom let a small number of facial cues carry a shot. The common visual cue I wanted to keep was the contrast between legible outlines and coarse, mottled surfaces.

I chose a roadside diner just before sunrise. A slow camera move separates the foreground plate, the drinker and the distant trees. The mug rim follows the mouth through the sip. Its transform drives the grip, elbow solve, coffee surface and steam emission. The gaze leads the turn toward the snow.

The most useful change was controlling texture resolution independently of silhouette quality. The main render is supersampled, but the plaid, knit, wood, facial paint and ceramic designs each have their own low-resolution maps. The shader softens transitions between texels and uses mipmaps in motion. A blended shadow map and screen-space occlusion ground the props. Painted pools of warm light on the booth and counter balance the cool window.

I compared eight camera placements and checked the full motion at preview resolution. I corrected a clipping hat patch, the collar, the sleeve crossing the tabletop, a texture seam at the jaw and weak contact shadows. The final lighting pass reduced the window and lamp brightness to draw attention toward the face and cup.

For a future episode, I would first test the surface treatment on a familiar close-up, with the existing camera and performance held constant. The remaining differences are most visible in the stiff grip, the regular folds of the coat and the cleaner edges on the props. The camera and arm move more than in the cabin reference.

## Files to change

| File | Controls |
|---|---|
| src/scene.py | Character, clothing, mug, eye and head animation, two-link arm solve and timing in seconds |
| src/place.py | Diner, sign, pendant, breakfast, exterior, pine cards and snow in world space |
| src/model.py | Mesh and transform helpers in metres, with Y up |
| src/paint.py | Procedural diffuse maps, baked facial paint and graphic motifs |
| src/diffuse.glsl and src/contact.glsl | Lighting, depth shadows, material response and contact shading |
| src/fx.py | Projected steam wisps, glow, falloff, grain and grade |
| src/radio.py | Original synthesized keys, room tone, fabric and ceramic sounds |
| src/render.py | Camera, render passes, supersampling and FFmpeg output |

## Asset credits

- `head.npz` contains a cropped and shaped MakeHuman base head, UVs and expression deltas. `face.png` comes from the MakeHuman young light-skinned male diffuse map. The original mesh, targets and skin are CC0. See `data/CC0.md`.
- Grayscale texture inputs for weathered plank siding, brushed concrete, cotton jersey and white stucco come from the project's Poly Haven CC0 library.
- The lettering uses DejaVu Sans Bold. Its license is included in `data/LICENSE`.
- `prepare.py` records the optional extraction step from the original project's tools directory. To rebuild from the original workspace assets, run `prepare.py` and then `simplify.py` from the source directory with the project Python interpreter. The high-resolution intermediate is only used offline. The included assets are ready to render.
