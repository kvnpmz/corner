# Marv’s pistol · Part 18

The [original review](../../../../test/part18_pistol/animation/Marv_pistol_test.mp4) shows the action at speed and repeats it at one-third speed from the other side. The production clip runs once. It includes Marv’s right forearm, so frame it as a close-up and leave his other right-hand geometry out of the shot.

| Asset | Use |
| --- | --- |
| [Marv’s take](marv_pistol.glb) | 84 frames at 30 fps. The finger, slide, recoil, flash, sparks and case share one clock. |
| [Pistol alone](pistol_400_painted.glb) | 400 triangles, six named parts, three materials, 216 × 34 × 139 mm. |
| [Flash alone](muzzle_flash.glb) | One burst starting at its brightest point. The origin is at the muzzle, pointing along +X. |
| [Sync cue](sync.wav) | 48 kHz stereo, 134,400 samples per channel. Align the start of the cue with the start of the take. |
| [Blender scene](marv_pistol.blend) | Editable take, two cameras, packed paintings and sound. Blender frame 32 is the peak. |
| [Paintings](textures/) | Editable originals of the six PNGs embedded in the take. |

## Use in The Corner

The [adapter](../../../engine/marv_pistol.py) uses the engine’s metre scale and Y-up coordinates. Frames are local and zero-based. The first light and audio peak fall at offset 31, or 49,600 samples from the start. The clip draws nothing before frame 0 or after frame 83.

Import `marv_pistol` in the episode’s `staging.py`. Call `marv_pistol.upload(scope)` once in `stage` after creating the Look. In `prepare`, append the layer to the shot using the current frame and the chosen start frame.

```python
local = f - start
if 0 <= local < marv_pistol.FRAMES:
    batch = batch_type()
    with batch.at(position, rotation):
        marv_pistol.draw(batch, local)
    layers.append(dict(mesh=batch.pack()))
```

For a separate prop use `marv_pistol.draw(batch, asset=marv_pistol.PROP)`. The prop’s local muzzle is `marv_pistol.MUZZLE`. Inside that placement, use `with batch.at(marv_pistol.MUZZLE):` and call `marv_pistol.draw(batch, f - burst_start, marv_pistol.FLASH)` to fire the separate effect. The complete take already draws its own flash.

Include `marv_pistol.inputs()` in the paths returned by `blocking.inputs()` for the direction receipt. Mix `marv_pistol.SOUND` at sample `start * 1600`. The episode supplies the shot timing, camera, environment, sound mix and post-processing. The review’s defocused Part 17 plate and smoke are preview effects.

Run `python3 -B -m unittest discover -s ../tools/corner/tests -p test_marv_pistol.py` from the project root with the workspace virtual environment. The [archived build instructions](../../../../archive/corner/experiments/part18/pistol/animation/README.md) cover the painted source and Blender checks.
