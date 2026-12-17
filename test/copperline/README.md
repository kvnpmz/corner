# Vespro

A five-second balcony scene. Renzo hears Pip, glances down and rubs the cat's cheek. The cat leans into his hand. The soundtrack is an original synthesized miniature for guitar, distant bell, street ambience and cat sounds. The master is a vertical 720 × 1280 H.264 clip at 30 fps with stereo AAC.

## What I took from the references

I studied all four primary clips across their running times, with native-size checks of the cabin, courtyard, office and classroom. I also compared the other profiles, the PS2 reference set and shots from Parts 10–12. The small material cues mattered more than the object count.

| Evidence | Decision for this shot |
|---|---|
| Fragtoons cabin, around 4 s. The blanket bends in broad planes. Its plaid softens over the knees. Even the kettle carries patches of color. | Build folds into the outline and weave the pattern into a small diffuse map. Darken the areas where the cat sits. Vary the sizes of the marks in wood, stone, fur and cloth. |
| Fragtoons courtyard, around 4–6 s. Dark outlines, amber plaster, pockets of indigo sky and little clusters of flowers set up the figures. | Leave room between the heads for the look. Frame it with geraniums and a vine. Separate the front lantern, wall, tower and sky in depth. Paint the warmth into the plaster and the halo into the sky. |
| Proudly.jobless office, around 8–11 s. The driver reads through dark brows, hairline, stubble and jaw. The office worker's brow changes before he speaks. | Reshape the lower face, block in locks and paint the brow, beard, sockets and mouth at the scale of the final head. Give the eye shift, blink, turn and smile separate cues. |
| Proudly.jobless classroom, around 5–9 s. The boy's stripes and the teacher's lapels remain legible through very simple changes of plane. | Taper a short sleeve around the arm and keep the garment readable in large bands. Use a thumb and curved fingers to describe the grip. |

Amberlift's best idea was to choose the scale of the paint independently for each asset. The small enamel sign, cut of the shearling collar, mug motif and worn boards make the diner feel inhabited. At full size the concentric sleeve bulges, broad beard boundary and stiff mug grip drew my attention. Its steam, contact pass and glow also help the result. I carried forward the material choices with new artwork and left those effects out. No reference frames, reference sound or Cedar Pass render passes are in the clip.

I tested the silhouettes first, then the expression and touch, then the set. Comparing the takes exposed a disappearing wrist strap, a pointed neck seam, a stone edge through the cloth and ivy crossing the moon. I corrected those, delayed the reaction until the meow and chose the more subdued of two fabric and stone palettes. For a future episode I would retain this order of work and review faces at the actual delivery size before committing to a complete cast.

## What remains visible

The lantern has a harder boundary than the Fragtoons lamps. Part 12 softens the background as one layer and keeps the foreground sharp. The tower therefore looks softer than the village in the courtyard. The existing light does not respond to the lantern as a local source. Painted warmth works for this composition and would need revisiting for a reverse angle. The wrist and cat's shoulder still show simple joins. The whiskers and leaf cutouts can shimmer slightly in motion. These are the main reasons I would avoid assigning a percentage match.

## Reproduction

Run these commands in this directory in the project container. The first one renders the film. The other commands are optional.

```sh
sh run
sh run 720 0 32 53 90 149
sh run paint
sh run audio
sh run model 90
/workspace/venv/bin/python -B verify.py
```

The still command writes to `proof/`. The paint and audio commands regenerate the included runtime maps and WAV. Rendering needs no network or external media. The model command exports a static GLB at any selected frame. It has eight editable groups, UVs, vertex colors and 24 embedded maps. I verified import in Blender 5.3.1. The GLB is a convenience for inspecting and editing the geometry. It does not contain the Python performance or Part 12 shading. The character is a waist-up sculpt for this shot. The set extends only as far as the camera needs.

The supplied run script defaults to the project Python. For a separate machine set `PYTHON` to a suitable interpreter and see `requirements.txt`. The engine requires OpenGL 3.3 through EGL, FFmpeg with H.264 and AAC, ffprobe and the DejaVu Serif Bold typeface at the location used by Part 12. The tested container uses Python 3.14 and Mesa Intel graphics.

## Implementation

- `film.py` calls the released `play.setup`, `play.data`, `play.render` and `encode`. The clip uses samples 116–265 of a new shot list, so all frames use the episode's evening setup, with the existing **wave** camera move, 4× MSAA, shadow and focus passes. There is no subsequent picture processing.
- `business.py` supplies the episode's scene interface with a new cast, props, target anchor and performance rows. `engine/play.py` is a byte-for-byte copy of Part 12's play module. The other engine files are from its frozen engine. `verify.py` checks their hashes and decodes the master.
- `painter.py`, `feline.py` and `craft.py` build the figures, wardrobe and poses with the existing motion functions and scene batches. `porto.py` and `garden.py` build the set. `fresco.py` paints the maps in `assets/`. `serenade.py` builds the soundtrack. `sculpture.py` uses the project's `kit/glb.py` for export.
- `source/` contains the cropped face, expression targets and texture inputs. `extract.py` records the optional initial import from the project's tools directory. It is unnecessary for normal builds. The base mesh, targets and male skin are MakeHuman CC0. The plaster, wood, brushed concrete and cotton swatches come from the project's Poly Haven CC0 collection. See `source/CC0.md`.
