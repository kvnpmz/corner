# Stella V4

V4 is a copy of Afterrain V3 fitted to Sunbreak’s MakeHuman skeleton. Both films draw the same full character, including his legs and deck boots.

- **Stella_v4_comparison.mp4** shows the V3 ferry film on the left and the V4 render on the right, with the original sound and both frames uncropped. Each side is 720 × 1280. The comparison runs for six seconds at 30 fps.
- **Stella_v4_test.mp4** runs for 12.5 seconds at 30 fps. He walks through the cabin, greets someone, sits at the table, reaches forward and slides a cup of coffee toward them. The dialogue uses a synthetic voice.
- **Stella_v4_details.jpg** shows the neck and shoulders in 18 close camera renders. The middle and right columns show the same pose from opposite sides. The extra cameras look beyond the painted ferry backdrop in one view. Individual crops are in `proof/details/`.

## What carries the motion

`src/mh.py` and `src/body.py` are copies of Sunbreak’s loader and skeleton code. `src/pose.py` adapts its ferry performance, elbow targets and hand controls. `src/motion.py` uses that skeleton for both shots. It loads the fitted hierarchy, solves the spine, neck, clavicles, arms, fingers and legs, and keeps each supporting foot planted. On the ferry, the elbows and wrists follow V3’s rail contact marks. The cabin performance uses a separate walk and seated pose with hand targets on the table.

The body uses a combination of bone transforms, skin weights and clothing shaped around joint positions. The V3 head mesh, UVs and painted maps are unchanged. The jaw opens with MakeHuman speech shapes and a small recessed mouth interior. The throat grows from the jaw boundary and ends at the knit. Each join uses 42 shared positions. The coat is a single connected mesh from neckline to cuffs and hem. Its lower panel folds above the thighs when the character sits.

The rig is in the Python project. `Stella_v4_pose.glb` is a static snapshot at walking frame 82, useful for inspecting the mesh. The GLB has no animation or skeleton. The fingers, hair and lower coat are simplified. The placement of the ring hand differs a little from V3.

## Triangle count and checks

| Character geometry | Triangles |
| --- | ---: |
| Head and neck | 3,592 |
| Eyes, catchlights and mouth interior | 356 |
| Hair | 678 |
| Hands and ring | 642 |
| Knit | 252 |
| Jacket and sleeves | 1,348 |
| Trousers | 392 |
| Boots | 240 |
| **Full character** | **7,500** |

The set and props are separate. The mesh checks cover all 180 ferry frames and 375 cabin frames. They test for duplicate or collapsed triangles, changes to the coat and neck topology, open joins, foot positioning, table clearance and fingertip contact during the push. The film check decodes each frame and compares audio hashes against the included tracks.

## Run

From `v4/`, use the workspace environment or set `PYTHON` to an interpreter with `requirements.txt`. Rendering uses EGL OpenGL 3.3 and FFmpeg with libx264 and drawtext. The comparison reads `../Stella_v3.mp4`, or a path supplied in `V3_FILM`. The archive includes the V3 reference alongside the V4 folder.

```sh
sh run all
```

For individual renders and checks, use any of these commands.

```sh
sh run
sh compare
TEST=1 sh run
TEST=1 DETAIL=1 ANGLE=32 sh run 720 9 109 204 235 280 306
${PYTHON:-/workspace/venv/bin/python} -B src/details.py
${PYTHON:-/workspace/venv/bin/python} -B src/check.py --mesh-only
${PYTHON:-/workspace/venv/bin/python} -B src/export_glb.py 82
```

`sh run` places the standalone ferry take in `proof/Stella_v4.mp4`. Frame numbers start at zero. The normal render uses the included fitted data and audio. No external model download is needed.

## Inputs

- The head, textures, shaders, deck, camera and harbour sound come from Afterrain V3. V3 used Copperline, Amberlift and MakeHuman CC0 assets. Asset and font notices are in `data/CC0.md` and `data/LICENSE`.
- The optional `reduce.py` rebuilds the fitted data using the adjacent V3 source, the local MakeHuman installation and the included Sunbreak code. It retains the inherited V3 face.
- The optional `sound.py` rebuilds the cabin track and speech controls. The original dialogue was synthesized locally with Kokoro using the George and Daniel voice presets. The source archive includes the synthesized lines in `build/lines.npz` so remixing needs no voice model. Footsteps, chair and cup sounds are synthesized in the script.
