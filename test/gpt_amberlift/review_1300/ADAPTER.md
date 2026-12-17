# Part 12 lighting preview

This is a review harness for The Corner. It draws a separate copy of the entire episode using Cedar Pass lighting, contact shading and post processing. It keeps the existing cast, wardrobe, actions, camera moves, cut timing, props, mixed audio and ordered Part 12 encoder. The original production and both Cedar studies remain unchanged.

## Reproduce inside the project container

Extract the archive to a new directory under `/workspace/test/`. Run these commands from the extracted folder. The first command copies the required local Part 12 project inputs into `old/` next to the adapter. This takes approximately one gigabyte of space. The scripts rely on this project's assets, runtime, EGL and FFmpeg.

| Command | Result |
| --- | --- |
| `sh preview.sh` | The full adapted film in `old/out/part12/cedar_pilot.mp4` |
| `sh preview.sh control` | The stock Part 12 film in `old/out/part12/review.mp4` |
| `sh preview.sh matched` | Four short timing blocks, sample stills and timing data in `paired/`, plus the summary in the review folder |

The short timing blocks cut nonconsecutive moments together and use the same audio input for encoding load. Only the complete film has the correct audio timing.

## How it works

* `pilot/bridge.py` takes production geometry in metres, carries over its vertex color and texture coordinates, expands the indexed meshes, provides specular response by material and adds foot contacts. It creates one static batch for each set. The key light is anchored relative to the middle camera of each shot. Real production lighting should use authored positions and continuity across angles.
* `pilot/backend.py` is the Cedar Pass EGL drawing path adapted to Part 12 batches and cameras. It uses the existing worker context, uploads changing geometry to a reusable buffer, renders a shadow map, records surface normals and distances and reads the image back at half precision. It uses a 1080 by 1920 internal target and returns 720 by 1280 frames.
* `pilot/diffuse.glsl` replaces the booth, table, window plane and mug lighting with outdoor and evening settings. `pilot/contact.glsl` adds depth dependent soft focus to the Cedar contact shader. `pilot/fx.py` keeps the Cedar grade and omits steam. This test keeps Part 12 skin, hair and clothing art. It does not regenerate the painted Cedar face.
* `pilot/print_test.py` regenerates the precise performance with the existing Part 12 code, renders across five processes, overlaps post processing with drawing and sends frames in order to the original production encoder. Each process uses one inner thread for color math and one for OpenCV.
* `paired/` holds the preceding comparison variant. Both control and treatment read the same recorded poses and camera rows, sample the same 180 frames over all 30 shots and run on the same five workers. The order reverses after 90 frames. Both use x264 fast at CRF 15 with AAC. Timing starts after shared setup and includes both encoder flushes per path. The final full film includes a small adjustment to skin fill, the daylight sky and contact strength after inspecting this comparison.

## Limits of the test

The stock renderer emits warnings about zero radii and invalid surface normals around the late props. The adapter replaces nonfinite normals with an upward normal before submission. The original stage code remains untouched.

The adapter still depends on the Part 12 scene interface and shade settings chosen for these sets. Several material modes share a simple diffuse treatment. The adapter omits the original foliage movement and some of the separate terrace lighting effects. Some shadowed faces are darker, and background softness differs in places. Per shot lamp placement can change light direction on cuts. The CPU still builds the original full body characters. Cedar's cached templates describe a single waist up performance and cannot replace the cast's body animation or dialogue controls.

For a new episode, keep the production actor and camera interface. Break out lighting, surface response, background focus and effects into per set controls. Repaint selected face and clothing maps for the desired material style. Use an interior conversation and a crowded wide shot to check expressions, ground contact, shadow direction and eye detail in motion before scaling up.
