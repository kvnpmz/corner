# PS2-style reference set — frame-accurate build spec (v2)

Evidence convention: `[vlm]` = local vision CLI answer (raw in `analysis/vlm/raw/`); `[rea]` = rea-video 0.1.0 decompose (`analysis/decompose/<stem>/`, summary `analysis/vlm/rea_summary.txt`); `[px]` = pixel measurement (`analysis/vlm/measurements_v2.txt`, `analysis/vlm/typo_v2.txt`, `analysis/measurements.txt`). Every number cites a path under `analysis/` or a frame. v1 remains untouched in `style.md`. Full question-to-answer map: `analysis/vlm/verdicts.md`; commands/errors: `analysis/vlm/commands.md`.

## What changed from v1

| claim | v1 | v2 | evidence |
|---|---|---|---|
| depth of field | no measurable DOF | confirmed none; one VLM DOF claim was a false read of low-detail background; scooter "blur" is wheel motion blur | `raw/f4_face_initial.txt`, `raw/face_eyes_followup.txt`, `raw/scooter_blur_followup.txt`, `analysis/vlm/measurements_v2.txt` |
| bloom / haze | none | none in daylight; localized halo around night practicals (radial gray 150.8→67.6 in 14–22 px) | `raw/night_glow_followup.txt`, `analysis/vlm/measurements_v2.txt` |
| face construction | textured low-poly heads, **flat eye inserts** | modelled 3D eyeballs with painted iris/pupil + white catchlight, modelled lids/lips/nose; smooth-shaded low-poly head | `raw/face_eyes_followup.txt`, `frames/ps2_refstyle4-7.43.png` |
| caption size / outline | 29–33 px, 4–5 px outline | film1 29+29, film2 33, film3 50, film4 **42+32** px; stems ≈4–5 px, outline ≈3–5 px | `analysis/vlm/typo_v2.txt`, `analysis/vlm/typo_profiles.txt` |
| film 3 font | different condensed display | confirmed heavy condensed display with extruded dark shadow, not pixel family (VLM called it pixel — rejected) | `raw/font_f3.txt`, `analysis/vlm/typo_v2.txt`, `analysis/vlm/crops/f3_caption.png` |
| caption text | watch OCR | crop OCR + rea cues: film3 crop visibly "GOUJOURS pas?" (VLM OCR "moogles potions" wrong); film4 POV caption persists to 5.6 s, not 3 s | `raw/ocr_f3_caption.txt`, `analysis/vlm/text_cues.txt`, `frames/ps2_refstyle4-5.00.png` |
| palette | sky region #56728D | that was a mixed wall+sky mean; pure sky #66B6FF; all other 13 region hexes confirmed | `analysis/vlm/measurements_v2.txt`, `analysis/measurements.txt` |
| cuts / pacing | 9/7/12/12 shots; 15.2/31.8/27.0/20.1 cuts/min | **12/8/12/12**; 20.8/37.1/27.0/20.1 cuts/min; means 2.64/1.42/2.04/2.73 s | `analysis/vlm/rea_summary.txt`, `analysis/cuts.txt` |
| sound / voice | continuous bed, no silence, voice unconfirmed | no silence confirmed; voice present in films 1/3/4 (strong vocal stems), absent film 2; no transcript or speaker turns (ASR/speakers not installed); SFX events 14/1/5/9 | `analysis/vlm/rea_summary.txt`, `analysis/decompose/*/stems/` |
| made-with | 3D real-time cinematics | unchanged; `[rea]` "AI video 41–78%" is low-confidence and VLM-less, explicitly rejected | `analysis/vlm/decompose_*.log`, `analysis/vlm/rea_summary.txt` |
| set density | "full dressed rooms" | moderate: 12/20/19 detected objects/frame, low geometric detail; not empty but not dense by photoreal standards | `raw/detect_f1.txt`, `raw/detect_f3.txt`, `raw/detect_f2.txt` |

## 1. Sources and what is common vs what differs

| file | duration / fps | shots v1 → v2 | story / on-screen text |
|---|---|---|---|
| `ps2_refstyle.mp4` | 31.667 s / 30 fps (`sources.md`, `analysis/probe.json`) | 9 → 12 (`analysis/vlm/rea_summary.txt`) | kitchen "my son is a doctor / real estate agent / engineer what about your son" 0.5–12.0 s; hoodie brand 15.9–18.1 s; card 26.5–29.4 s (`analysis/vlm/text_cues.txt`) |
| `ps2_refstyle2.mp4` | 11.331 s / 23.917 fps (`sources.md`) | 7 → 8 (`analysis/vlm/rea_summary.txt`) | "how málaga must feel like..." 0–1.3 s; sardines, cathedral, scooter, night dancing, stairs (`analysis/vlm/text_cues.txt`, `frames/ps2_refstyle2-5.73.png`) |
| `ps2_refstyle3.mp4` | 24.440 s / 25 fps (`sources.md`) | 12 → 12 (`analysis/vlm/rea_summary.txt`) | French dinner "ALORS / TU TRAVAILLES / TOUJOURS pas? / 5 heures / POUR quoi faire?" 0–20.8 s; black car 22.36–24.44 s (`analysis/vlm/text_cues.txt`) |
| `ps2_refstyle4.mp4` | 32.800 s / 30 fps (`sources.md`) | 12 → 12 (`analysis/vlm/rea_summary.txt`) | "POV: The uncle you see once a year" 0–5.6 s; PS5/cash, crest hoodies, card 26.63–29.4 s, black tail to 32.8 s (`analysis/vlm/text_cues.txt`) |

**Common = style:** 720×1280 h264/yuv420p (`sources.md`), 3D real-time cinematics with painted textures `[vlm]` (`raw/f1_kitchen.txt`, `raw/f3_dinner.txt`), flat warm interiors or sunlit stone streets, pixel/block caption font with black outline except film 3's display face, hard cuts, continuous music bed `[rea]` (`analysis/vlm/rea_summary.txt`). **Shared brand:** end card at `frames/ps2_refstyle-29.00.png` and `frames/ps2_refstyle4-26.63.png` is pixel-identical at 32×32 proxy (L1 0.001, `analysis/measurements.txt`) and VLM-identical with full text transcription (100%, `raw/cross_card.txt`). `[vlm]` cross-call: same Sims-like 3D style, different sets/casts (90%/85%, `raw/cross_worlds.txt`).

## 2. Recognizable in one second

1. **Vertical 9:16 game-engine frame**, 720×1280, no letterbox (`frames/ps2_refstyle-1.00.png`, `sources.md`).
2. **Blocky white pixel captions with heavy black outline**, 1–3 lines, center or upper-left (`analysis/vlm/crops/f1_caption.png`, `analysis/vlm/typo_v2.txt`); film 3 substitutes a heavy condensed display line (`frames/ps2_refstyle3-1.44.png`).
3. **Simplified 3D faces:** modelled eyeballs with catchlights, block/sculpted hair, smooth-shaded low-poly head `[vlm]` (`frames/ps2_refstyle4-7.43.png`, `raw/face_eyes_followup.txt`).
4. **Warm painted diffuse surfaces:** mustard walls, orange wood, floral wallpaper, teal cabinets (`analysis/vlm/measurements_v2.txt`).
5. **Static/eye-level camera at table height, hard cut every 1–3 s**, with one low-angle reveal in film 1 (`analysis/vlm/rea_summary.txt`, `frames/ps2_refstyle-13.20.png`).
6. **Branded black hoodie + "UNEMPLOYED DEPT." crest and BUY NOW / LINK IN BIO card** (`frames/ps2_refstyle4-5.00.png`, `frames/ps2_refstyle-29.00.png`, `raw/cross_card.txt`).

## 3. Palette

Master k=12 weighted over 24 frames is unchanged: #6B513B 19.94%, #98765A 15.56%, #51311E 11.78%, #28211D 9.64%, #D0884A 8.53%, #9A5C27 7.98%, #1C1610 5.91%, #BFA999 5.12%, #6CBAF7 4.91%, #4A4948 4.41%, #25160E 4.07%, #141122 2.14% (`analysis/palette.txt`, `analysis/measurements.txt`). Shares are px of that 24-frame sample, not whole-film coverage.

Second-pass `dominant_colors.py` candidate checks (40×40 regions, tol 16) confirm v1 region means: mustard wall #8D6018, teal cabinet #535842, maroon cardigan #481D19, wood table #C87B3B, floor #695731, floral wallpaper #8D6F59, black tee #211F20, dining wood #8D511B matched at 86.9%/96.5%/90.5%/100% within tolerance (`analysis/vlm/measurements_v2.txt`). **Correction:** the v1 "Málaga sky #56728D" sample at (400,100) mixes wall #45301C 47.5% with sky #63B3FE 45%; a pure sky patch (380,200,420,240) is #66B6FF 100% (`analysis/vlm/measurements_v2.txt`); the untextured sky band remains #B59F93 100% (`frames/ps2_refstyle2-10.33.png`, same file). Face region is a spread, not a single hex: #985C2E 28.1%, #B87746 38.6%, #C87B3B 31.8% (`analysis/vlm/measurements_v2.txt`).

Per-film cluster shares unchanged (`analysis/measurements.txt`): film 2 adds 18.2% sky blue / 8.6% night blue; film 3 is 25.4% near-black + 25.3% pale timber; film 4 is most wood/skin-dominant; film 1 carries maroon/teal kitchen only.

## 4. Typography

| instance | family | text / timing | native size | outline / position | evidence |
|---|---|---|---|---|---|
| film 1 0.5–2.1 s | pixel/bitmap | "my son is a" 0.5–2.1, "doctor" 1.5–2.1; next cues 3.4–5.7, 6.0–9.6, 10.3–12.0 s | 29 px rows y950–978 and y995–1023; x237–461 | ~4–5 px stem, ~3–5 px black; centered | `analysis/vlm/typo_v2.txt`, `analysis/vlm/typo_profiles.txt`, `analysis/vlm/text_cues.txt`, `frames/ps2_refstyle-1.00.png` |
| film 2 0–1.3 s | pixel family, accented "málaga" | "how málaga must feel like..." | 33 px y385–417; x106–507 | black outline; upper-left | `analysis/vlm/typo_v2.txt`, `analysis/vlm/text_cues.txt`, `analysis/vlm/crops/f2_caption.png` |
| film 3 0–20.8 s | heavy condensed display + extruded shadow `[vlm]` | 20 cues: "ALORS" 0–0.5, "tU tRaVaIlles" 0.5–0.8, "toUJoURs pas?" 0.8–1.4, "5 heuRes" 5.4–6.4, "PoUR quOI faiRe?" 8.8–10.1 s | 50 px y859–908; x108–610 | thick dark extrusion, lower center | `analysis/vlm/typo_v2.txt`, `analysis/vlm/text_cues.txt`, `raw/font_f3.txt`, `analysis/vlm/crops/f3_caption.png` |
| film 4 0–5.6 s | pixel family | "POV: The uncle you / see once a year" 0–5.6 s | 42 px y202–243, 32 px y270–301; x140–555 | ~3–5 px black; upper-left | `analysis/vlm/typo_v2.txt`, `analysis/vlm/text_cues.txt`, `frames/ps2_refstyle4-5.00.png` |
| end card 26.5–29.4 s | condensed poster face + brush script `[vlm]` | "EST. 2025 / THE UNEMPLOYED DEPT. / NOT HIRING / CLOSED - NO APPLICATIONS / BUY NOW / LINK IN BIO" | headline band y120–519, BUY NOW y998–1109 | white/red flat graphic | `analysis/vlm/text_cues.txt`, `analysis/typography_refined.txt`, `raw/cross_card.txt` |

VLM OCR on 2× crops: `"my son is a / doctor"`, `"how málaga must fe..."`, `"POV: The uncle you / see once a year"` (`raw/ocr_f1_caption.txt`, `raw/ocr_f2_caption.txt`, `raw/ocr_f4_caption.txt`); film 3 OCR returned `"moogles potions"`, visibly wrong — the crop reads `GOUJOURS pas?` (`raw/ocr_f3_caption.txt`, `analysis/vlm/crops/f3_caption.png`). `[vlm]` font-family calls on the crops are low-confidence and partly wrong (1 px stems/outline; "film 3 pixel font") — rely on pixel runs above, not those calls (`raw/font_f1.txt`, `raw/font_f3.txt`, `analysis/vlm/typo_profiles.txt`). Free shape candidates remain Silkscreen Bold / Pixelify Sans Bold / Press Start 2P for pixel; Anton / Bebas Neue Bold / Archivo Black for film 3 (`analysis/typography/typography_sheet2.png`); names are shape matches, not font-file IDs.

## 5. Lighting

| film / frame | key (from highlights) | fill | p5/p50/p95 | shadow / post |
|---|---|---|---|---|
| `frames/ps2_refstyle-1.00.png` | warm upper-left front | pale cool window/counter | 25/84/148 | soft contact shadow; no bloom `[vlm]` (`analysis/measurements.txt`, `raw/f1_kitchen.txt`) |
| `frames/ps2_refstyle-19.50.png` | warm kitchen key on cash | table bounce | 15/89/159 | hard-ish cast shadow (`analysis/measurements.txt`) |
| `frames/ps2_refstyle2-0.00.png` | high sun upper-left | warm stone bounce | 50/87/182 | short hard shadows (`analysis/measurements.txt`) |
| `frames/ps2_refstyle2-7.11.png` | practical lights left/behind dancers | blue night ambient | night frame | local halos: bright practical gray 150.8 near center → 67.6 at 14–22 px, plateau ~70–75 `[px]` (`analysis/vlm/measurements_v2.txt`, `raw/night_glow_followup.txt`) |
| `frames/ps2_refstyle3-1.44.png` | window frame-left, warm room key | tablecloth bounce | 29/73/158 | no rim bloom `[vlm]` (`analysis/measurements.txt`, `raw/f3_face.txt`) |
| `frames/ps2_refstyle4-3.40.png` | blue window right/rear, warm front | wood table bounce | 33/89/146 (0 s frame) | no haze `[vlm]` (`analysis/measurements.txt`, `raw/f4_hoodie.txt`) |

Direction remains inferred from highlights, not a light rig. **No measurable DOF:** face and background picture regions have near-identical adjacent-pixel gradients (1.35 vs 1.28 mean `|d|`; >40 0.06% vs 0.00%) and the distant cathedral has *more* HF energy (5.63) than near faces (0.35–0.57) (`analysis/vlm/measurements_v2.txt`). `[vlm]` follow-up concurs (`raw/face_eyes_followup.txt`, `raw/scooter_blur_followup.txt`). Grain: none frame-level; variation is texture paint (`analysis/measurements.txt`).

## 6. Camera

| evidence | lens / FOV estimate | height & distance | angle & movement |
|---|---|---|---|
| `frames/ps2_refstyle-1.00.png`, `frames/ps2_refstyle-21.50.png` | ~35–50 mm eq.; mild face perspective | ~1.1–1.3 m, 1–2 m | eye-level, locked; `[rea]` shot #1–4 "smooth move/static" at 0–13.2 s (`analysis/measurements.txt`, `analysis/decompose/ps2_refstyle/video/timeline.md`) |
| `frames/ps2_refstyle-13.20.png` → `frames/ps2_refstyle-19.30.png` | ~28–35 mm | floor → waist height | low-angle upward reveal; `[rea]` #5 13.2–19.433 s "smooth move" (`analysis/vlm/rea_summary.txt`) |
| `frames/ps2_refstyle2-0.00.png`, `frames/ps2_refstyle2-8.49.png`, `frames/ps2_refstyle2-5.73.png` | ~24–28 mm wide | ~1.5 m, 3–10 m | eye-level locked except low-front scooter angle; wheel smear is rotational motion blur, not DOF `[vlm]` (`raw/scooter_blur_followup.txt`) |
| `frames/ps2_refstyle3-10.04.png` | ~50–70 mm flat close face | eye-level ~0.7 m | locked; `[rea]` #6 10.04–12.88 s "smooth move" flagged low confidence (`analysis/decompose/ps2_refstyle3/video/timeline.md`) |
| `frames/ps2_refstyle4-0.00.png` | ~35 mm | seated ~0.9 m | POV down table; reverse at 3.4 s (`analysis/vlm/rea_summary.txt`) |

All `[rea]` camera keys are tool-inferred without VLM; treat as low-confidence metadata, not measured rig data (`analysis/vlm/decompose_*.log`). Shot-scale mix: interiors favor medium two-shots/close-ups, film 2 establishes wide then alternates, film 4 opens POV then close reactions and a group wide (`analysis/vlm/rea_summary.txt`, `frames/ps2_refstyle4-25.00.png`).

## 7. Render type

**3D real-time, pre-baked textures**, not hand-drawn 2D: `[vlm]` calls consistently report geometry + wrapped textures, faceted scooter/face forms and tiled painted stone (`raw/f1_kitchen.txt`, `raw/f2_sky.txt`, `raw/f3_dinner.txt`). `[rea]` labels 74%/41%/48%/78% "AI-generated video" at global confidence 0.606/0.479/0.663/0.627 with the verbatim "no VLM config" warning — rejected as ungrounded (`analysis/vlm/rea_summary.txt`, `analysis/vlm/decompose_*.log`). Delivery is native 720×1280 h264 yuv420p at 0.51–1.33 Mb/s; softness is compression/upscale-like, e.g. face >40 gray adjacent pairs 0.06% and HF 0.35 (`sources.md`, `analysis/vlm/measurements_v2.txt`).

**Faces (corrected):** smooth-shaded low/mid-poly head, painted skin, **modelled eyeballs** with painted iris/pupil and white catchlight inside modelled lids, modelled brow/nose/lips, single-block teeth, solid sculpted hair cap/clumps `[vlm]` (`raw/face_eyes_followup.txt` 99%, `raw/f4_face_initial.txt`, `frames/ps2_refstyle4-7.43.png`). A minority `[vlm]` call claims alpha hair cards on the hoodie group — unresolved (`raw/f4_hoodie.txt`). **Texture language:** painted albedo with baked shading; no clearly visible normal maps (`raw/material_followup.txt`); one contradictory cash call claimed normal maps (`raw/f1_cash.txt`). **No DOF, no daylight bloom, no grain**; night practicals have localized glow (§5). Untextured beige sky bands remain at `frames/ps2_refstyle2-10.33.png` (proxy #B59F93, `analysis/vlm/measurements_v2.txt`).

## 8. Shots

Cut source: `[rea]` detector in `analysis/decompose/*/breakdown.json` and `analysis/vlm/rea_summary.txt`; v1 ffmpeg `scene>0.25` times in `analysis/cuts.txt` retained for cross-reference. Subject/set descriptions come from the cited frames. `[rea]` made-with labels are low-confidence and are not repeated per row (see §7).

**ps2_refstyle.mp4 — 12 shots** (`analysis/vlm/rea_summary.txt`)

| # | in–out s (dur) | subject / set | camera `[rea]` | frame |
|---:|---|---|---|---|
|1|0–3.167 (3.167)|three women at kitchen table; caption "my son is a doctor"|smooth move|`frames/ps2_refstyle-1.00.png`|
|2|3.167–5.8 (2.633)|kitchen women, "real estate agent" cue|static, slide 0.5 s|`frames/ps2_refstyle-4.00.png`|
|3|5.8–8.167 (2.367)|kitchen women, "engineer" cue|static|`frames/ps2_refstyle-7.00.png`|
|4|8.167–13.2 (5.033)|reaction group, "what about your son"|static, slide 0.4 s|`frames/ps2_refstyle-11.00.png`|
|5|13.2–19.433 (6.233)|hoodie man, cash; low-angle rise; crest at 16 s|smooth move|`frames/ps2_refstyle-16.00.png`|
|6|19.433–20.733 (1.3)|cash thrown on wood table|smooth move|`frames/ps2_refstyle-19.50.png`|
|7|20.733–21.433 (0.7)|woman reaction|static (subject moves)|`frames/ps2_refstyle-20.73.png`|
|8|21.433–22.267 (0.834)|three women react|static|`frames/ps2_refstyle-21.50.png`|
|9|22.267–24.7 (2.433)|shocked woman|static|`frames/ps2_refstyle-24.00.png`|
|10|24.7–26.867 (2.167)|hoodie man|static|`frames/ps2_refstyle-24.70.png`|
|11|26.867–28.933 (2.066)|group + cash wide|static|`frames/ps2_refstyle-26.87.png`|
|12|28.933–31.667 (2.734)|brand end card|static|`frames/ps2_refstyle-29.00.png`|

**ps2_refstyle2.mp4 — 8 shots** (`analysis/vlm/rea_summary.txt`)

|#|in–out s (dur)|subject / set|camera `[rea]`|frame|
|---:|---|---|---|---|
|1|0–1.338 (1.338)|archway, Málaga skyline; top-left caption|smooth move|`frames/ps2_refstyle2-0.00.png`|
|2|1.338–2.3 (0.962)|sardines grilling|smooth move|`frames/ps2_refstyle2-1.34.png`|
|3|2.3–3.805 (1.505)|plaza / cathedral approach|smooth move|`frames/ps2_refstyle2-3.00.png`|
|4|3.805–5.728 (1.923)|cathedral square|smooth move|`frames/ps2_refstyle2-3.81.png`|
|5|5.728–7.108 (1.38)|scooter in street|smooth move|`frames/ps2_refstyle2-5.73.png`|
|6|7.108–8.488 (1.38)|night beach dancing|smooth move|`frames/ps2_refstyle2-7.11.png`|
|7|8.488–10.327 (1.839)|alcazaba stairs|smooth move|`frames/ps2_refstyle2-8.49.png`|
|8|10.327–11.331 (1.004)|shopping street, beige sky bands|smooth move|`frames/ps2_refstyle2-10.33.png`|

**ps2_refstyle3.mp4 — 12 shots** (`analysis/vlm/rea_summary.txt`)

|#|in–out s (dur)|subject / set|camera `[rea]`|frame|
|---:|---|---|---|---|
|1|0–1.44 (1.44)|dinner wide, "ALORS"|planar zoom/pan|`frames/ps2_refstyle3-0.00.png`|
|2|1.44–3.44 (2.0)|sunglasses man, "TOUJOURS pas?"|smooth move|`frames/ps2_refstyle3-1.44.png`|
|3|3.44–5.88 (2.44)|family from behind|smooth move|`frames/ps2_refstyle3-3.44.png`|
|4|5.88–7.6 (1.72)|man with lobster, "5 heures"|smooth move|`frames/ps2_refstyle3-5.88.png`|
|5|7.6–10.04 (2.44)|older man|planar zoom/pan|`frames/ps2_refstyle3-7.60.png`|
|6|10.04–12.88 (2.84)|sunglasses man XCU|smooth move|`frames/ps2_refstyle3-10.04.png`|
|7|12.88–14.64 (1.76)|table group wide|planar zoom/pan|`frames/ps2_refstyle3-12.88.png`|
|8|14.64–16.16 (1.52)|man|planar zoom/pan|`frames/ps2_refstyle3-14.64.png`|
|9|16.16–17.52 (1.36)|man in blue shirt|planar zoom/pan|`frames/ps2_refstyle3-16.16.png`|
|10|17.52–20.24 (2.72)|black-tee man|smooth move|`frames/ps2_refstyle3-17.52.png`|
|11|20.24–22.36 (2.12)|car interior|planar zoom/pan|`frames/ps2_refstyle3-20.24.png`|
|12|22.36–24.44 (2.08)|house + black car|smooth move|`frames/ps2_refstyle3-22.36.png`|

**ps2_refstyle4.mp4 — 12 shots** (`analysis/vlm/rea_summary.txt`)

|#|in–out s (dur)|subject / set|camera `[rea]`|frame|
|---:|---|---|---|---|
|1|0–3.4 (3.4)|POV red door, uncle enters; caption persists|static|`frames/ps2_refstyle4-0.00.png`|
|2|3.4–6.067 (2.667)|uncle with PS5/cash, hoodie crest|static (subject moves)|`frames/ps2_refstyle4-5.00.png`|
|3|6.067–7.433 (1.366)|father teal polo|static|`frames/ps2_refstyle4-6.07.png`|
|4|7.433–8.9 (1.467)|father shocked XCU|static|`frames/ps2_refstyle4-7.43.png`|
|5|8.9–9.933 (1.033)|PS5 + cash on table|static|`frames/ps2_refstyle4-8.90.png`|
|6|9.933–11.233 (1.3)|father reaction|smooth move|`frames/ps2_refstyle4-9.93.png`|
|7|11.233–15.733 (4.5)|family with PS5/cash|static|`frames/ps2_refstyle4-11.23.png`|
|8|15.733–17.633 (1.9)|woman|handheld shake|`frames/ps2_refstyle4-15.73.png`|
|9|17.633–19.3 (1.667)|uncle/family|static|`frames/ps2_refstyle4-17.63.png`|
|10|19.3–26.633 (7.333)|family + crest hoodies|static (subject moves)|`frames/ps2_refstyle4-25.00.png`|
|11|26.633–29.4 (2.767)|brand end card|static|`frames/ps2_refstyle4-26.63.png`|
|12|29.4–32.8 (3.4)|black tail|no camera|`frames/ps2_refstyle4-31.00.png`|

## 9. Pacing

| file | shots | cuts/min | mean s | shortest / longest s | still-frame share* | text cues (all kinds) |
|---|---:|---:|---:|---:|---:|---:|
| film 1 | 12 | 20.8 | 2.64 | 0.700 / 6.233 | 58.6% | 14 (`analysis/vlm/text_cues.txt`) |
| film 2 | 8 | 37.1 | 1.42 | 0.962 / 1.923 | 0.4% | 3 (`analysis/vlm/text_cues.txt`) |
| film 3 | 12 | 27.0 | 2.04 | 1.36 / 2.84 | 8.2% | 20 (`analysis/vlm/text_cues.txt`) |
| film 4 | 12 | 20.1 | 2.73 | 1.033 / 7.333 | 38.3% | 38 (`analysis/vlm/text_cues.txt`) |
| merged | 41 | 22.1 | 2.44 | 0.700 / 7.333 | 26.6% | 75 (`analysis/vlm/text_cues.txt`) |

Shots/cuts/means, shortest/longest: `analysis/vlm/rea_summary.txt` and `analysis/decompose/*/breakdown.json`; cuts/min = (shots−1)/duration×60 using durations in `sources.md`. Merged mean = 100.238 s / 41 shots (`sources.md`, `analysis/vlm/rea_summary.txt`). * `mpdecimate` kept/total 557/950, 270/271, 561/611, 607/984 (`analysis/cuts.txt`), share = 1 − kept/total; not re-derived from rea. Text cues include OCR fragments of hoodie/end-card labels, so they are not the v1 "caption changes/min" metric (`analysis/vlm/text_cues.txt`). Rhythm unchanged: one long setup or travel wide, then a 1–3 s hard-cut chain of reaction close-ups, closed by a static branded card (`analysis/vlm/rea_summary.txt`, `frames/ps2_refstyle-29.00.png`).

## 10. Sound and stems

| file | LUFS / true peak / LRA (`analysis/audio/`) | `[rea]` rms dBFS / silence ratio/ tempo (`analysis/vlm/rea_summary.txt`) | voice `[rea]` | music `[rea]` | SFX events `[rea]` | stem mean dB (original / vocals / music / effects) |
|---|---|---|---|---|---:|---|
| film 1 | −14.5 / −0.4 dBTP / 8.4 LU (`analysis/audio/ps2_refstyle_rms.txt`) | −16.2 / 0.0 / 147.7 BPM (`analysis/vlm/rea_summary.txt`) | present, ratio 0.268, segments 0–5, 9–12.5 s (`analysis/vlm/rea_summary.txt`) | 0.789 of 0–31 s; C major, changes at 4.5/14/18 s (`analysis/vlm/rea_summary.txt`) | 14 (`analysis/vlm/rea_summary.txt`) | −16.0 / −20.7 / −18.1 / −28.0 (`analysis/decompose/ps2_refstyle/stems/`) |
| film 2 | −14.2 / −3.3 dBTP / 1.0 LU (`analysis/audio/ps2_refstyle2_rms.txt`) | −15.5 / 0.0 / 103.4 BPM (`analysis/vlm/rea_summary.txt`) | absent, ratio 0.0 (`analysis/vlm/rea_summary.txt`); vocals stem −59.5 dB (`analysis/decompose/ps2_refstyle2/stems/`) | 0.932 of 0–10.5 s; C major, change at 4.0 s (`analysis/vlm/rea_summary.txt`) | 1 (`analysis/vlm/rea_summary.txt`) | −15.3 / −59.5 / −15.3 / −57.5 (`analysis/decompose/ps2_refstyle2/stems/`) |
| film 3 | −14.0 / −0.5 dBTP / 4.3 LU (`analysis/audio/ps2_refstyle3_rms.txt`) | −15.7 / 0.0 / 147.7 BPM (`analysis/vlm/rea_summary.txt`) | present, ratio 0.245, segments 9–10, 12–15, 16–18 s (`analysis/vlm/rea_summary.txt`) | 0.90 of 1.5–23.5 s; changes at 6.5/16.5 s (`analysis/vlm/rea_summary.txt`) | 5 (`analysis/vlm/rea_summary.txt`) | −15.4 / −21.1 / −17.1 / −32.5 (`analysis/decompose/ps2_refstyle3/stems/`) |
| film 4 | −14.4 / −0.8 dBTP / 7.2 LU (`analysis/audio/ps2_refstyle4_rms.txt`) | −16.2 / 0.0 / 147.7 BPM (`analysis/vlm/rea_summary.txt`) | present, ratio 0.381, segments 0.5–3, 7.5–14, 15–18.5 s (`analysis/vlm/rea_summary.txt`) | 0.869 of 0–32 s; changes at 4.5/14 s (`analysis/vlm/rea_summary.txt`) | 9 (`analysis/vlm/rea_summary.txt`) | −16.0 / −19.3 / −18.9 / −27.9 (`analysis/decompose/ps2_refstyle4/stems/`) |

**Voice verdict:** films 1/3/4 carry strong vocal stems and `[rea]` voice segments; film 2 has none. This corrects v1's "voice unconfirmed". But `speech` and `speakers` both return `{"ok": false, "reason": "not_installed"}` in every `analysis/decompose/*/breakdown.json` — no transcript, no words/min, no speaker turns are available; voice segments are stem-energy estimates, not ASR. **Music:** continuous bed, no silence ≥0.15 s at −40 dB (`analysis/audio/*_rms.txt`, `analysis/vlm/rea_summary.txt`). **SFX:** separate effects stem exists for all four and `[rea]` times the events (film 1 pops/dings at 3.16/5.83/8.16/12.27/13.29/15.05/15.68/16.30/16.87/17.41/18.23 s etc.; film 2 one whoosh at 0.25 s; film 3 five; film 4 nine) — `analysis/vlm/rea_summary.txt`. Cuts are not beat-synced: cuts-on-beat 0.273/0.286/0.182/0.182 vs chance 0.278/0.236/0.309/0.299 (`analysis/vlm/rea_summary.txt`).

## 11. Build implications

- **Set density:** moderate, not empty: 12/20/19 detected objects in kitchen / dinner / Málaga frames (`raw/detect_f1.txt`, `raw/detect_f3.txt`, `raw/detect_f2.txt`); `[vlm]` calls the kitchen sparse (`raw/set_density_followup.txt`). Dress with cabinets, curtain, paper towel, utensils, cup, plates, lobster, cutlery, fountain, hedges, palms, city backdrop; keep geometry low-detail (`frames/ps2_refstyle-1.00.png`, `frames/ps2_refstyle3-1.44.png`, `frames/ps2_refstyle2-0.00.png`).
- **Face treatment (corrected):** smooth low-poly head, modelled eyeballs with catchlight, modelled lids/lips, block hair; do not use flat eye decals or high-poly groom/shader skin (`raw/face_eyes_followup.txt`, `frames/ps2_refstyle4-7.43.png`).
- **Light rig:** one warm directional key (upper-left; right-rear for film 4), weak cool ambient, no GI bloom; p5/p50/p95 ≈25/84/148 warm interiors, 50/87/182 sunlit exterior; night practicals get a small emissive halo only (`analysis/measurements.txt`, `analysis/vlm/measurements_v2.txt`).
- **Post:** no DOF/bloom/grain (`analysis/vlm/measurements_v2.txt`, `raw/face_eyes_followup.txt`); keep hard edge steps and slight 720p softness; wheel smear in `frames/ps2_refstyle2-5.73.png` is object motion blur, not a lens effect (`raw/scooter_blur_followup.txt`).
- **Captions:** pixel font, white fill + ~3–5 px black outline, native 29–42 px at 720 width; film 3 uses a 50 px condensed display with extrusion; hard swaps per `analysis/vlm/text_cues.txt`; end card is a flat graphic with BUY NOW / LINK IN BIO (`analysis/vlm/typo_v2.txt`, `raw/cross_card.txt`).
- **End card:** reuse identical graphic at 28.933–31.667 s (film 1) and 26.633–29.4 s (film 4), then 3.4 s black tail for film 4 (`analysis/vlm/rea_summary.txt`, `frames/ps2_refstyle-29.00.png`, `frames/ps2_refstyle4-31.00.png`).
- **Three hardest things:** (1) exact pixel/display font pairing and anti-aliased outline at 720p (`analysis/vlm/typo_v2.txt`); (2) face expressiveness with modelled eyes but minimal rigging (`frames/ps2_refstyle4-7.43.png`); (3) painted texture density/repetition on walls, food, stone without source maps (`raw/material_followup.txt`).

## 12. What this changes vs the earlier "low-poly beach" assumption

These references are **not** a low-poly beach: only film 2 goes outdoors, and its sand/stone is densely photo-painted under a hard sun (`frames/ps2_refstyle2-1.34.png`); the other three are interior sitcom-style sets with floral wallpaper, wood tables and dressed shelving (`frames/ps2_refstyle-1.00.png`, `frames/ps2_refstyle3-1.44.png`, `frames/ps2_refstyle4-0.00.png`). `[vlm]` cross-call confirms a shared Sims-like style but different sets/casts (`raw/cross_worlds.txt`); `detect` inventories 12–20 elements per interior frame (`raw/detect_f1.txt`, `raw/detect_f3.txt`). Identity comes from pixel captions, static camera, hard 1–3 s cuts and branded hoodie/end card (`analysis/vlm/crops/f1_caption.png`, `raw/cross_card.txt`), not beach geometry. Rebuild priority remains **dense diffuse textures, modelled-face texture work, typography and card graphics** — with the v2 correction that eyes are modelled, not flat inserts (`raw/face_eyes_followup.txt`).
