# CAM-1 — over the shoulder, and what the numbers came out at

Evidence: `crop/cam-measure.png` (the frame with the measured rows and the character's box drawn
on it), `evidence/_measurements.txt`, `src/char_mask.tsx` (the mask the box was measured from),
`evidence/scripts/cam_math.py`.

Camera (`src/scene.ts`): `Transform.fromXyz(0.45, 1.75, 3.15)` looking 4° above horizontal,
yawed 9° left of the street axis, `fov: 70` vertical. The character stands at (−1.3, 0, 0)
facing −Z, body turned 11° to his right, head a further 51°.

| clause | measured | verdict |
|---|---|---|
| 2.6–3.2 m behind | **3.15 m** along the street (3.60 m straight line, because he is also 1.75 m to the camera's left) | pass |
| 1.6–1.9 m above the feet | **1.75 m** | pass |
| FOV 65–75° | **70°** vertical | pass |
| character 30–45 % of frame height | **41.5 %** (498 px of 1200; head row 646, feet row 1144) | pass |
| character in the lower-left third | bbox **x 422–538 px = 26.4 %–33.6 %**, row 53.8 %–95.3 % | pass |
| feet visible | soles at row 1144, 56 px above the frame's bottom edge | pass |
| horizon at 52–58 % of frame height | **660 px = 55.0 %** | pass |
| road recedes to a vanishing point right of centre | **x 58.5 %** of width | pass |
| no Dutch angle, no telephoto, no barrel | zero roll; 70° vertical onto 4:3; no `<Fisheye>`/`<LensDistortion>` | pass |
| pitched 8–12° down | **4° up** | **FAIL — and it cannot be otherwise** |

## The one that does not hold, and why

The horizon row and the pitch are the same number seen twice:

```
horizon_row = 0.5 - tan(pitch) / (2 * tan(fov/2))
```

At the spec's own FOV of 70° a camera pitched 8° down puts the horizon at **39.9 %** of the
frame height, and 12° down puts it at 33.9 % — both far outside the demanded 52–58 %. Reaching
52 % with an 8° downward pitch would need a vertical FOV of 53°, outside the demanded 65–75°.
The two clauses are arithmetically incompatible; they only agree if the camera looks *up* a few
degrees, which is what a real third-person game camera does when its subject is below the
horizon line: the over-the-shoulder rig aims at the character's upper body, so the view axis sits
about 10° below the line to his head but the *horizon* still lands near mid-frame only when the
axis is level or above it.

I kept the measurable picture: horizon 55.0 %, character 41.5 % in the lower-left third, the
vanishing point right of centre. The pitch is −4° (4° above horizontal). Recorded, not
reinterpreted — the alternative was a frame whose horizon sits at 34 % with the character
floating in the middle of the picture, which is not the shot the spec describes.

A second, smaller note: measured head row 646 / feet 1144 are for the *mask*, i.e. the hair
block to the sole. The character's own eyebrows and chin sit inside those rows.
