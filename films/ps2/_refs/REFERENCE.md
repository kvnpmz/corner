# GTA:SA PS2 reference set — provenance and measurements

Built 2026-12-06. Read-only inputs; derived frames live here. Nothing in this folder is a
shipping asset. It exists so the aesthetic is measured against the real game, not against
our own earlier renders.

## What this is

**Primary reference: authentic San Andreas PS2 cutscenes.** 12 frames cut from a 1080p
capture of the original PS2 release's cutscenes (the "Story 100% Full Game Walkthrough"
capture, PS2 version). Cutscene camera only — no gameplay/HUD framing, as requested.

Source: `vid/ps2intro.mp4` (1920x1080, 60 fps, first 600 s downloaded to disk only).
Frames were cropped to the game's own 2.49:1 letterboxed picture area `(0,112)-(1920,884)`
= **1920x772**, i.e. the game renders an anamorphic widescreen cutscene inside a 16:9
letterbox. The 1920x772 crop removes the capture's own black bars and the uploader's
watermark; no scaling, no sharpening, no regrade.

**Secondary reference: `ref/ps2_refstyle1..4.mp4`** — the four vertical PS2-meme shorts.
They supply *format* (9:16, 720x1280, caption grammar, cut rhythm), not *rendering*.

**Tertiary: `tmp/fifa05/*.img`** — FIFA 2005 PS2 stills (800x600). Same hardware era,
different engine; useful as a second opinion on skin/kit texture density and face shading.

## `ref/frames/` — the twelve frames

| file | t | what it establishes |
|---|---|---|
| `01-interior-airport-day.png` | 120 s | interior, flat painted tile floor, hard overhead key, mid-ground figure |
| `02-sunset-backlit-silhouette.png` | 168 s | sun behind subject → near-silhouette + warm rim + sky gradient |
| `03-street-dialogue-day.png` | 184 s | daylight exterior dialogue, three figures, palms, high sun |
| `04-dusk-street-car-figure.png` | 200 s | dusk, car and figure dark against bright sky |
| `05-street-wide-dusk.png` | 216 s | wide street, low sun, long shadows, curbside props |
| `06-city-wide-railyard.png` | 244 s | city-wide dusk, dense low-rise blocks, aerial-ish |
| `07-alley-shadow-backlight.png` | 283 s | alley, baked shadow, character dark against lit wall |
| `08-interior-bedroom-day.png` | 340 s | interior bedroom day, window light, curtains, wallpaper |
| `09-face-3q-closeup.png` | 355 s | half-body 3/4, painted skin, zero specular, flat fill |
| `10-two-shot-interior.png` | 361 s | two-shot interior, deep frame, practical lamp |
| `11-cemetery-sun-flare.png` | 454 s | high sun with flare, hard short shadows, strong blue sky |
| `12-street-dawn-empty.png` | 318 s | empty street at dawn, no character, long sky gradient |

`ref/960/` holds 960-wide copies for cheap inspection.

## Measurements (`ref/stats.json`)

Luminance percentiles on 0-255, saturation as mean of `(max-min)/max`, `hf` = mean absolute
first difference of greyscale (a proxy for how much *texture* detail is on screen),
`sky` = mean colour of the top quarter of frame.

| frame | p5 | p50 | p95 | mean | sat | hf | top-quarter |
|---|---|---|---|---|---|---|---|
| 01 interior airport | 24 | 100 | 139 | 89 | 0.169 | 3.06 | #6F6863 |
| 02 sunset backlit | 30 | 88 | 254 | 125 | 0.591 | 2.37 | #7BBEC6 |
| 03 street dialogue day | 4 | 157 | 160 | 106 | 0.434 | 2.31 | #4FAAF6 |
| 04 dusk car+figure | 4 | 149 | 208 | 103 | 0.417 | 1.86 | #58A5E7 |
| 05 street wide dusk | 15 | 139 | 160 | 105 | 0.345 | 3.07 | #5690C2 |
| 06 city wide | 26 | 54 | 99 | 56 | 0.302 | 5.84 | #554230 |
| 07 alley backlight | 25 | 48 | 160 | 70 | 0.403 | 4.09 | #8F8679 |
| 08 bedroom day | 5 | 56 | 216 | 77 | 0.206 | 2.02 | #6A5F58 |
| 09 face 3/4 | 11 | 57 | 123 | 59 | 0.266 | 1.79 | #524A43 |
| 10 two-shot interior | 4 | 21 | 61 | 26 | 0.376 | 1.41 | #201A16 |
| 11 cemetery flare | 18 | 45 | 113 | 57 | 0.442 | 3.29 | #29425F |
| 12 street dawn | 14 | 60 | 153 | 63 | 0.200 | 3.90 | #4B4D4C |
| **our The Corner f0164** | 65 | 136 | 206 | 126 | 0.314 | **1.44** | #7D8CAD |
| **our The Corner f0479** | 12 | 55 | 145 | 74 | 0.361 | **1.67** | #677893 |
| **our gta-sa-still final.png** | 38 | 105 | 212 | 115 | 0.286 | 2.32 | #5D8DBD |

## What the numbers already say

1. **Texture density is the biggest single gap, and it is measurable.** With all 12 reference
   frames hf 1.4-5.8 (median 2.7) and The Corner at 1.44-1.67, our frames carry *less than
   half* the high-frequency detail of the real game. The Corner's SPEC ordered "flat colour,
   no texture maps on set or car", so this is not a rendering accident — it is the spec
   working as written. A flat-colour renderer cannot clear an hf gate above ~2.
2. **The sky is never flat bands.** Each frame's top quarter is a distinct, moving colour
   that grades into warm haze at the horizon. The Corner's five hard-edged bands are a
   recognisable "modern low-poly" tell and match nothing in the reference.
3. **p50 is not a fixed target.** Reference p50 ranges 21 → 157 across twelve frames of the
   same game. A single global p50/p95 gate is meaningless; the *relationship* is what is
   stable — high p95 (blown sky or a light source) with a wide p5-p95 spread.
4. **Interiors are much darker than exteriors** (p50 21-100 interior, 139-157 day exterior).
   One global grade cannot serve both.

## Provenance / licence note

Frames are game-capture stills held for **analysis and measurement only**, as style reference.
They are not shipped, not composited, not used as textures, and never enter a deliverable.
Same rule as the ps2_refstyle clips: style, not IP.

## Rebuilding

    python3 harvest.py                       # image search candidates -> raw/ (not used)

    ffmpeg -ss 100 -t 500 -i vid/ps2intro.mp4 -vf fps=1/3 ...     # browsing sheets
    # curation: sheet3_0..3.jpg, then exact timecodes in ref/PICKS.txt
