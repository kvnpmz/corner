# REPORT — one frame, `2026-12-05-gta-sa-still`

Deliverable: `final.png`, 1600×1200, one frame. Built from `set.forma` (forma 0.4.5) and
`edit.tsx` (raea 0.1.14) by `build.sh`; nothing downloaded, nothing photographed, no model
generated — every pixel is geometry, flat colour, one sun and a HUD drawn as page.

```
./build.sh          # forma -> set.glb -> raea 800x600 frame -> 2x lanczos -> 12 % grade
./repro/build.sh    # the same chain again, into repro/  (0.0000 % of pixels differ)
```

## Clause by clause

| clause | verdict | what was measured | evidence |
|---|---|---|---|
| **FMT-1** 1600×1200, 4:3, 8-bit RGB, single frame, 2× upscale softness | **PASS** | 1600×1200, 3 channels, 8 bit, 4:3; master = the 800×600 engine frame ×2 lanczos; a facade edge carries a 3 px transition (1 px at 800), not a 1 px step and not 2×2 blocks | `evidence/format.txt`, `crop/edge-200.png` |
| **ERA-1** reads as a 2004 PS2 open-world frame, not modern low-poly, not PS1 | **PASS** (judgement) | flat node-free facets, zero texture maps, hard 39° sun, 0.28 fill, warm grade, soft output | `era/compare-100.png`, `ERA.md`, `crop/char-head-200.png` |
| **CHAR-1** one male, full body, feet in contact, head 1/7–1/6.8, shoulders 1.9–2.2 head-widths, modelled nose/brow/ears/hair | **PASS** | 1 character; head 0.262 m of 1.800 = **1/6.87**; shoulders 0.402 m / head 0.188 m = **2.14**; soles at y = 0.000 (**clearance 0**); nose, brow, two ears, hair block, jaw, eye slots all modelled | `crop/char-head-200.png`, `crop/char-feet-200.png`, `char/stats.json` |
| **CHAR-2** 1 800–3 200 triangles, ≥3 flat materials, no maps | **PASS** | **2 776** triangles (also 2 776 faces in the exported `char/char.glb`); 5 flat materials (skin, shirt, denim, hair, shoe); **0** texture maps | `char/stats.json` |
| **SET-1** street in a low-rise town: asphalt + centre line, raised kerb + sidewalk, ≥2 buildings with shopfronts, ≥8 props from the list | **PASS** | 3 shopfronts + 4 upper windows, kerb 0.17 m over asphalt, 11 blocks 4.3–6.3 m; **9** props: palm, street lamp, hydrant, low wall + railing, power pole + wires, car, blade sign, bin, awning | `SET.md`, `stills/set-100.png` |
| **CAR-1** vehicle visible, box-modelled, 600–1 400 tris, 3–6 materials, 8–12-sided wheels | **PASS** | **660** tris; **6** materials read back from the GLB (carpaint, carglass, tyre, hubcap, trim, taillight); 4 wheels of **10** sides; grounded on the flat of the tyre at z = 0 | `crop/car-200.png`, `car/stats.json` |
| **CAM-1** over the shoulder: 2.6–3.2 m behind, 1.6–1.9 m up, 8–12° down, FOV 65–75, character 30–45 % and lower-left, VP right of centre, horizon 52–58 % | **FAIL (one sub-clause)** | 3.15 m behind (3.60 straight), 1.75 m up, FOV 70, character **41.5 %** at x **26.4–33.6 %**, horizon **55.0 %**, VP **58.5 %** — but the camera is pitched **4° up, not 8–12° down**. With FOV 70 and the horizon at 52–58 %, 8–12° down is arithmetically impossible (it would put the horizon at 34–40 %, or need a 53° lens) | `CAM.md`, `crop/cam-measure.png`, `evidence/CAM.txt` |
| **LIGHT-1** one hard sun 25–40° elev, 30–50° azimuth to his left-rear, hard shadows, flat fill 25–35 % of key, p5 20–45 / p50 85–115 / p95 200–240 | **PASS** | sun **39°** elevation, **40°** to his left-rear, one `DirectionalLight` + one `AmbientLight`, 4096² maps; shadow penumbra **1–2 px** at 1600; fill/key **0.282**; **p5 38, p50 105, p95 212** | `LIGHT.md`, `light/histogram.txt`, `light/ratio.txt`, `crop/shadow-200.png` |
| **PAL-1** ten tones within ΔE 25, nothing else over 8 %, warm grade #FFD2A0 at 8–14 % | **PASS** | ΔE max **19.0** (foliage), others 0.0–11.8; every ≥8 % quantised cluster within ΔE 25 (worst 16.8); grade `#FFD2A0` soft light at **12 %** | `pal/palette.png`, `pal/regions.txt`, `PAL.md` |
| **HUD-1** radar disc 12–14 %, centre 5–7 %/6–8 %, health bar 60–70 % of it, armour above, money `$`+4–6 digits with a 2–3 px outline | **PASS** | disc **12.88 %** wide, centre **6.97 %** in / **7.75 %** up, 9 px ring; health **66.5 %** of the disc, red on dark; armour empty above; `$004820` 151×22 px at 2.0 %/1.7 % from the corner, outline **2 px** median | `hud/measure.txt`, `crop/hud-200.png` |
| **POST-1** no DOF, bloom, haze, grain, aberration, motion blur, vignette > 4 % | **PASS** | none of those components exist in the source; no `<Fog>` either; top-corner sky vs centre **0.966**; corners darker only where content is dark | `POST.md`, `crop/corner-200.png`, `evidence/POST.txt` |
| **QUAL-1** no floating geometry, no z-fighting, no prop through the character or car, no gap at the kerb | **PASS** | `forma lint --json`: 0 errors, no floating part; 23 interpenetrations are all joints (props seated 5 cm into the pavement, car panels overlapping, awning into its facade); wheels sunk 5 mm so no face is coplanar with the road; the one real fault found (a frond through the facade) fixed | `lint.json`, `crop/contact-200.png` |
| **REPRO-1** the documented chain rebuilds it, ≤1 % of pixels off by > 8/255 | **PASS** | 100.0000 % identical, max difference **0/255** | `repro/DIFF.txt`, `repro/build.sh` |

Eleven of twelve pass. The twelfth fails on one sub-clause that contradicts another sub-clause of
the same sentence; that is stated in `CAM.md` with the arithmetic, and the picture was built to
the measurable half of the clause.

## Rubric (0–10 each, my reading of the frame against the reference)

| axis | score | why |
|---|---|---|
| era read | 8 | facets, flat colour, hard sun and soft output all land; it is a touch cleaner and cooler than the reference's warm, bounced look |
| character read | 6 | proportions and budget are exact, but the arms read as slabs at the shoulder and the face is small on screen; PS2-adjacent rather than convincing |
| set density | 7 | nine props, three shopfronts, an honest street; the far half of the street thins out faster than a GTA block would |
| framing | 8 | horizon, vanishing point and character placement are where the spec wants them; the character sits a little high in the lower third |
| light | 8 | one sun, one fill, correct ratio, 1–2 px penumbra; the shadows are neutral where the era's were warm |
| palette | 9 | ten tones inside ΔE 19, a 12 % warm cast that behaves like a grade rather than a filter |
| HUD | 7 | every dimension in range; the radar's inner map is coarse and the font is brighter than an era bitmap face |
| purity of the output | 9 | nothing was added that was not asked for: no second character, no logo, no caption, no lens effect, no vignette |

Mean 7.8 → 78 %. Below the 80 % bar I set for myself, and the shortfall is the character's
arms and the flat shadow side, both named below.

## Three largest mismatches against the reference frame

1. **The shadow side is neutral and flat where the reference is warm and bounced.** The
   reference's face is filled with warm bounce from a room; this frame's fill is a single
   neutral sky term at 28 % of key (which LIGHT-1 demands: "no bounced light from the ground").
   The result is that the character's camera-side reads grey-brown and loses the reference's
   chocolate cast. Fixing it would break LIGHT-1, so it stays.
2. **The character's shoulders and arms.** The deltoid/upper-arm junction is a hard step: from
   behind, the sleeve reads as a flat white card attached to a white torso. The reference's
   geometry is denser (2 000 triangles in the head alone, per the source course); with 2 776
   triangles for the whole figure the budget went to the head, the hands and the shoes.
3. **The character is small in the frame.** 41.5 % of the height is at the top of the spec's own
   30–45 % band, and the reference is a head close-up: at 100 % you read every facet of a face
   there, and here you read a silhouette. That is a framing consequence of CAM-1's numbers
   (3 m behind, 70° lens), not a modelling choice.

## What I would fix with a third pass

- Put a shoulder loft over the arm/torso junction and thicken the sleeves so the arm reads as a
  solid, not a card.
- Give the character a slight forward lean and a step so the pose is not a mannequin at rest.
- Widen the palm's crown and add a second palm further down the street (both still on the prop
  list) to break the empty road at frame right.

## Passes spent

One build (the frame above), then **two** correction passes: the first fixed the light ratio and
solved every albedo against measurement, the second fixed the car's lights, the head's turn, the
palm and the HUD's disc size. `SPEC.md` was not touched after the first render.
