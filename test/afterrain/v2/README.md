# Stella, version 2

The main film is `../Stella_v2.mp4`. It has the same camera, acting, setting, six-second duration and audio as `../Stella.mp4`. The original is on the left of `../Stella_v2_comparison.mp4`. Both panes use the same native crop. The still comparison shows frames 37 and 98.

## What changed

At the start, watch the line from the near ear to the shoulder. The first version tucked the head mesh into a separate upright neck. The joint left a pale wedge under the ear. Each sleeve also crossed into the chest as a separate volume. The effect was clearest under the lamp.

Inkwell fits a continuous garment to a posed body. Its rig shares the turn across the head and neck and gives the clavicles a little independent movement. Its two baked lighting poses keep soft areas of shade attached to the cloth. Those were the useful ideas for this shot.

- The new throat starts on a 42-point loop under the original jaw and ends at the sweater. It bends and twists between the turning skull and the collarbones. The original portrait, hair, gaze and expression curves remain in place.
- The ribbed navy knit sits lower at the front and slips under the folded jacket collar at the sides. A single coat mesh runs from the lapels over the shoulders to the cuffs. Its surface divides at the underarms, so the crease starts there. The elbows still rest on the rail.
- Two broad patterns of light on the jacket blend with the turn. The lantern picks up the near shoulder and the shadow below the chin shifts across the far lapel. These patterns were authored for Stella. No Inkwell textures or footage were used.

The coat and neck were fitted to this particular folded-arm performance. A different pose, especially a raised arm, would need a new fit.

## Rebuild

The source includes the artwork, model data, shader programs and original AAC track. Use the packages in `requirements.txt`, a working OpenGL 3.3 EGL context and FFmpeg with libx264. The scripts default to the workspace interpreter. Set `PYTHON` to another interpreter if needed.

From this directory, run the following commands to render the film and check its frames, sound, neck seams and garment boundaries.

```sh
sh run
${PYTHON:-/workspace/venv/bin/python} -B src/check.py
```

Use `sh run 720 37 62 98 124` for individual frames under `proof/`. Use `sh compare` to rebuild the comparison with the original film in the parent directory. The comparison needs the FFmpeg drawtext filter. The main render uses only the files in this folder.

## Assets

All character and environment inputs come from the original Stella experiment. The head, expression shapes and underlying skin were adapted from Copperline using MakeHuman CC0 data. The mesh and rendering utilities derive from Amberlift. The harbour painting and oil texture atlas were created for Stella. See `data/CC0.md` and `data/LICENSE` for the underlying asset and font notices.
