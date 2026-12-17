# Sunbreak

Sunbreak builds on Afterrain's *Stella*: same scene, same painted art, same
head and performance. The character now has an anatomical body, so the
shoulders slope the way Inkwell's do. It is a separate experiment.
`afterrain/` and `inkwell/` were only read, never changed.

## What to look at

| File | What it is |
| --- | --- |
| `Stella.mp4`, `Stella_Close.mp4` | The two films. Same names, cameras, timing and audio bed as Afterrain's, so they compare one to one |
| `compare/Afterrain_vs_Sunbreak.mp4` | Afterrain (left) and Sunbreak (right), main camera, in sync |
| `compare/Afterrain_vs_Sunbreak_Close.mp4` | The same for the close camera |
| `compare/Board_37_98.jpg` | Frames 37 and 98 from both films and both cameras, above the proudly.jobless, fragtoons and Inkwell references |
| `Stella_Review.html` | Afterrain's offline viewer, rebuilt for Sunbreak |
| `Stella_sequence.jpg`, `Stella_Close_sequence.jpg` | Twelve-frame strips written by `src/verify.py` |

## What changed, and why

**Shoulders and body.**
- **Afterrain's problem.** Afterrain's torso was a hand-built boxy shell, and its arms were tubes attached to that shell. This made the flat shoulder shelf that looked wrong.
- **Where the body comes from.** Afterrain's head (`renzo.npz`) is itself a cut-out of the MakeHuman base mesh with copperline's sculpt. Sunbreak applies the same sculpt to the whole CC0 base mesh (`src/body.py`). The result is the body that head was cut from.
- **Effect.**
  - The face, its UVs and its expression targets stay exactly as they were.
  - The neck, trapezius, deltoids and arms are now one skinned surface on the MakeHuman skeleton.
  - This follows Inkwell's lesson that a real body gives natural shoulders. Sunbreak reuses Inkwell's small MakeHuman loader (`src/mh.py`, copied).

**Pose (`src/pose.py`).**
- Afterrain's head path and its turn, nod, blink, smile, brow and gaze curves are kept unchanged.
- The trunk leans over the rail and the shoulders follow the arms.
- Each elbow is placed at an exact height on the rail cap, and two-bone IK crosses the forearms.
- The left hand drapes over the right forearm. It keeps Afterrain's finger ripple at 2.4 s, the index tap at 4.1 s and the small wrist lift.
- The right hand tucks under in shadow.
- The sleeves press flat on the cap instead of sinking into it.

**Jacket (`src/wardrobe.py`, `src/repaint.py`).**
- **Fit.** The jacket is the body surface pushed out and shrink-wrapped. It covers the hollows under the chest but keeps the shoulder line.
- **Front art.** Afterrain's front panel is projected straight on, the way Afterrain mapped its shell. Pockets, buttons, placket and the gold badge therefore read undistorted.
- **Art placement.** The panel sits higher than before, so the badge and both pocket flaps show above the crossed forearms.
- **Shoulders and back.** The shoulder tops and back use the plain corduroy with a seam, like a yoke. This stops the panel's edge rows smearing over the shoulders.
- **Shading.** Painted form tones follow Afterrain's shell values: bright upper chest, falling away down the body and round the sides, with a shadow under the knit. The sleeves darken underneath and where they press on the rail.

**Collar and turtleneck.**
- **Collar geometry.** The painted collar flaps are now a modelled corduroy collar. The stand rides the knit tube, and the leaf rides the posed jacket surface, so it can never sink into it.
- **Collar texture.** It is drawn after the painted flap: wales parallel to the edge, a lighter piped edge and a stitch line.
- **Turtleneck.** The neck of the knit is a fitted, ribbed low-poly tube.
- **The V.** The V under it is painted back into the art with ribs that continue the tube, edged by stitched lapels.
- **Badge.** The badge was moved out from under the collar point.

**Neck (`src/light.glsl`).**
- **Afterrain's problem.** Afterrain's head ended at the jaw, above a separate pale cylinder for the neck.
- **Sunbreak.** The head now continues into a real neck. A per-vertex signed distance from the jawline (`wardrobe._throat`) tells the face shader where the jaw ends.
- **Above the jawline:** Afterrain's beard and under-jaw painting stays as it was.
- **Below the jawline:** the throat is painted from the portrait's own throat, with a soft cast shadow and a trace of stubble.
- **Side of the head.** The anatomical texture is warmed toward the portrait's skin.

**Hands.**
- The MakeHuman hands are painted darker toward the fingertips and on the palm side.
- A gold band, fitted to the cross-section of the left ring finger, rides that bone.

Unchanged from Afterrain: the deck, backdrop, lantern, lights, finishing pass, hair, eyes, portrait painting, and all texel densities and colour treatment.

## Run it

```sh
sh run all                    # both films, matched controls, verify, viewer (~1.5 min)
sh run 720 37 98              # stills of frames 37 and 98 -> proof/0_37.png ...
CLOSE=1 sh run 720 37 98      # close camera stills -> proof/c0_37.png ...
```

`src/verify.py` passes on both films:
- 180 frames each, H.264 with AAC.
- Consecutive frame differences of 0.3 to 2.3 code values.
- Main-film frames 37 and 98 within 1.6 code values of the matched renders.

## Provenance

- **MakeHuman base mesh, skeleton and targets** (CC0): read from the local MakeHuman install at `tools/makehuman`.
- **Sculpt values:** copperline's.
- **`src/mh.py`:** copied from Inkwell.
- **Afterrain sources:** everything else in `src/` started as a copy of Afterrain's.
- **Derived art:** `repaint.py` derives its art from Afterrain's `data/oil.png` at load time. No new image files.

## Known limits and next steps

- **Polygon count.** The character draws about 23k triangles, against Afterrain's 14k. The head is the same as Afterrain's (about 8.5k). The hands alone are about 6.5k and could be decimated or swapped for a MakeHuman proxy without visible loss at these framings.
- **Small artifacts in the close shot:** a small cuff lip at the left wrist, and the jacket's front edges showing as two small points beside the V.
- **Light-and-paint boards.** The "Vespro swatches" control mode in the light-and-paint boards still swaps only Afterrain's original maps. The new front, collar and turtleneck maps are not swapped.
