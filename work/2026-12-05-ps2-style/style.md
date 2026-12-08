# PS2-style reference set — frame-accurate build spec

Evidence convention: every claim cites an extracted frame \`frames/<file>-<seconds>.png\`, a log under \`analysis/\`, or a timestamp in \`frames/watchN/frames/\`. Measurements: \`analysis/measurements.txt\` and \`analysis/palette.txt\`. No vision-model quotation is used (see \`sources.md\` § Tool attempts 4–6).

## 1. Sources and what is common vs what differs

| file | duration | fps | frames | story / on-screen text (watch OCR) |
|---|---:|---:|---:|---|
| ps2_refstyle.mp4 | 31.667 | 30 | 950 | kitchen “my son is a doctor / real estate agent / engineer what about your son” 1–7 s; “UNEMPLOYED DEPT.” cash 16–29 s; end card 29 s (\`analysis/watch1.log\`) |
| ps2_refstyle2.mp4 | 11.331 | 23.917 | 271 | “how málaga must feel like...” 0–2 s; sardines, cathedral, scooter, night dancing (\`analysis/watch2.log\`) |
| ps2_refstyle3.mp4 | 24.440 | 25 | 611 | French dinner “ALORS / GOUJOURS pas? / 5 heures / pour quoi faire?” 0–20 s; black car 22–24 s (\`analysis/watch3.log\`) |
| ps2_refstyle4.mp4 | 32.800 | 30 | 984 | “POV: The uncle you see once a year” 0–3 s; PS5 + cash, hoodie family, same end card 26.63–29.4 s, black tail to 32.8 s (\`analysis/watch4.log\`) |

**Common = style:** 720x1280 h264/yuv420p, 3D real-time cinematics with painted textures, flat warm interiors or sunlit stone streets, pixel/block caption font with black outline, hard cuts, unmodulated music bed. **Shared brand:** end card at \`frames/ps2_refstyle-29.00.png\` and \`frames/ps2_refstyle4-26.63.png\` is pixel-identical at 32x32 proxy (L1 0.001, \`analysis/measurements.txt\`); same hoodie crest in \`frames/ps2_refstyle-16.00.png\` and \`frames/ps2_refstyle4-3.40.png\`. **Differs = story & palette variant:** family kitchen (filmmaker 1), travel montage (2), French dinner/car (3), POV uncle/PS5 (4); not the same film re-encoded (hashes and fps differ; \`sources.md\`).

## 2. Recognizable in one second

1. **Vertical 9:16 game-engine frame**, 720x1280, no letterbox (\`frames/ps2_refstyle-1.00.png\`).
2. **Blocky white pixel captions with heavy black outline**, 1–2 lines, center or upper-left (\`analysis/typography/typography_sheet2.png\`).
3. **Simplified 3D faces:** hard-edged hair blocks, smooth skin texture, eyes as flat inserts (\`frames/ps2_refstyle4-7.43.png\`).
4. **Warm painted diffuse surfaces:** mustard walls, orange wood, floral wallpaper, teal cabinets (\`analysis/measurements.txt\` region table).
5. **Static camera at table/eye height, hard cut every 1–3 s** (\`analysis/cuts.txt\`).
6. **Branded black hoodie + “UNEMPLOYED DEPT.” crest and end card with BUY NOW / LINK IN BIO** (\`frames/ps2_refstyle-29.00.png\`).

## 3. Palette

Weighted k=12 over 24 quantised representative frames (\`analysis/palette.txt\`); shares are px of that sample, not whole-film coverage.

| name | hex | share | where used (frame artefacts) |
|---|---|---:|---|
| warm wood / skin mid | #6B513B | 19.94% | tables, stone, skin shadows, \`frames/ps2_refstyle4-25.00.png\`, \`frames/ps2_refstyle2-8.49.png\` |
| pale timber / plaster | #98765A | 15.56% | wallpaper, stone, tablecloth, \`frames/ps2_refstyle3-5.88.png\` |
| brown shadow | #51311E | 11.78% | kitchen wall, hair, hair/wood shade, \`frames/ps2_refstyle-1.00.png\` |
| near-black warm | #28211D | 9.64% | black tee/hoodie, dark rooms, \`frames/ps2_refstyle3-10.04.png\` |
| mustard / amber | #D0884A | 8.53% | wood highlights, skin, cash, \`frames/ps2_refstyle-19.50.png\` |
| burnt orange | #9A5C27 | 7.98% | cabinets/door/table edge, \`frames/ps2_refstyle-13.00.png\` |
| bone highlight | #BFA999 | 5.12% | skin lights, pale card, \`frames/ps2_refstyle-29.00.png\` |
| near-black blue | #1C1610 | 5.91% | end-card ground, hoodie, \`frames/ps2_refstyle-29.00.png\` |
| slate blue sky | #6CBAF7 | 4.91% | Málaga sky only, \`frames/ps2_refstyle2-0.00.png\` |
| grey-neutral | #4A4948 | 4.41% | shirt/road/tyre, \`frames/ps2_refstyle3-22.36.png\` |
| deep cool shadow | #25160E | 4.07% | hair, shaded wood, \`frames/ps2_refstyle4-19.30.png\` |
| night blue-black | #141122 | 2.14% | night dancing only, \`frames/ps2_refstyle2-7.11.png\` |

Region means (\`analysis/measurements.txt\`): mustard wall #8D6018, teal cabinet #535842, maroon cardigan #481D19, skin #985C2E / #B87746, table #C87B3B / #8D511B, floor #695731, floral wallpaper #8D6F59, hoodie #1A150E, sky #56728D, untextured sky band #B59F93. Per-film notes: film 2 adds 18.2% sky-blue and 8.6% night-blue (absent elsewhere); film 3 is 25.4% near-black (black tee) + 25.3% pale timber; film 4 is the most wood/skin-dominant; film 1 carries the maroon/teal kitchen only.

## 4. Typography

| instance | family call | case | measured size | outline | lines / position | animation |
|---|---|---|---|---|---|---|
| \`frames/ps2_refstyle-1.00.png\` 1–9 s | pixel/bitmap heavy sans | lower case | fill+descender 29 px, inter-line gap 17 px, stroke run ~4 px; abs x 237–461, y 950–1023 | 4–5 px black, slight offset | 2, centered ~y 950–1023 (\`analysis/typography/typography_refined.txt\`, \`analysis/typography/film1_caption_large.png\`) | hard on/off with caption change at 1/4/7 s (\`analysis/watch1.log\`) |
| \`frames/ps2_refstyle2-0.00.png\` 0–2 s | same pixel family | lower case, accent “málaga” | 1 line, ~30 px glyph, upper-left x≈140–420, y≈350–390 (\`analysis/typography/film2_top_large2.png\`) | black | 1, upper-left | hard on at 0 s, off by 3 s (\`analysis/watch2.log\`) |
| \`frames/ps2_refstyle4-0.00.png\` 0–3 s | same pixel family | title case “POV: The uncle...” | 2 lines: 33 px and 23 px, abs x 140–429 / 177–403, y 202–234 / 270–292 | black | 2, upper-left | hard on/off at 3.4 s cut (\`analysis/watch4.log\`) |
| \`frames/ps2_refstyle3-1.44.png\` 0–20 s | different heavy condensed display (not pixel) | mixed upper/lower | 50 px cap height, abs x 108–610, y 859–908 | thick black drop/3D offset | 1, lower center (\`analysis/typography/film3_dinner_large2.png\`) | swaps per line every ~1–3 s (\`analysis/watch3.log\`) |
| end card \`frames/ps2_refstyle-29.00.png\` | condensed poster face (Anton/Impact-like) + brush script BUY NOW | upper case | headline ~2 lines, tagline ~30 px, BUY NOW ~100 px band at y 998–1109 | none / white-on-red | stacked center + bottom CTA chip | appears at 28.93 s (film1) / 26.63 s (film4); film4 then black from 29.4 s |

Free candidates for the pixel family: **Silkscreen Bold**, **Pixelify Sans Bold**, **Press Start 2P** (monospaced fallback). For film 3: **Anton**, **Bebas Neue Bold**, **Archivo Black**. Shape evidence: squared stem ends and stepped diagonals in \`analysis/typography/film1_caption_large.png\`; flat high-contrast stems with cut corners in \`analysis/typography/film3_dinner_large2.png\`. Family names are shape matches, not font-file identification.

## 5. Lighting

| film / frame | key (estimated from highlights) | fill / bounce | p5 / p50 / p95 luminance | shadow / post |
|---|---|---|---|---|
| \`frames/ps2_refstyle-1.00.png\` | warm upper-left front, yellow wall and left cheek brighter | pale cool window/counter fill | 25 / 84 / 148 | soft contact shadow under chin; no bloom |
| \`frames/ps2_refstyle-19.50.png\` | same warm kitchen key on cash stacks | table bounce orange | 15 / 89 / 159 | hard-ish cast shadow of cash on wood |
| \`frames/ps2_refstyle2-0.00.png\` | high sun upper-left, sky #56728D | stone bounce warm #7E5A3D | 50 / 87 / 182 | short, hard cast shadows on steps |
| \`frames/ps2_refstyle2-7.11.png\` | practical lights left/behind dancers | blue night ambient | night frame, see \`analysis/measurements.txt\` | high-contrast local pools |
| \`frames/ps2_refstyle3-1.44.png\` | window from frame-left, warm room key | tablecloth bounce pink-beige | 29 / 73 / 158 | soft under-chin shadow; no rim bloom |
| \`frames/ps2_refstyle4-3.40.png\` | blue window from right/rear, warm interior front | wood table bounce #8D511B | 33 / 89 / 146 (0 s frame) | face lit front-right; no haze |

Direction is inferred from highlight falloff and cast shadows in the cited frames; no light rig was present in the files. **No measurable bloom/DOF:** edge proxy adjacent-pixel deltas >10 = 1.2–7.1%, >40 = 0.1–2.7% across ten frames (\`analysis/measurements.txt\`); near faces and distant walls show the same softness (e.g. \`frames/ps2_refstyle2-8.49.png\`). Grain: no frame-level noise; variation is texture paint only.

## 6. Camera

| evidence | lens / FOV estimate | height & distance | angle & movement |
|---|---|---|---|
| \`frames/ps2_refstyle-1.00.png\`, \`frames/ps2_refstyle-21.50.png\` | ~35–50 mm eq.; mild perspective on faces | ~1.1–1.3 m, 1–2 m from sitters | eye-level, locked; hard cuts |
| \`frames/ps2_refstyle-13.20.png\` → \`frames/ps2_refstyle-19.30.png\` | ~28–35 mm | starts ~0.3 m above floor, tilts/rises to waist height | low-angle upward reveal, only pronounced move in film 1 |
| \`frames/ps2_refstyle2-0.00.png\`, \`frames/ps2_refstyle2-8.49.png\` | ~24–28 mm (wide architecture, little convergence) | ~1.5 m, 3–10 m | eye-level, locked |
| \`frames/ps2_refstyle3-10.04.png\` | ~50–70 mm (flat close face) | eye-level, ~0.7 m | locked close-up |
| \`frames/ps2_refstyle4-0.00.png\` | ~35 mm | seated ~0.9 m, table fills lower third | POV down the table, locked; reverse at 3.4 s |

Shot-scale mix: interiors favor medium two-shots and close-ups (film1 6/9 shots ≤2.5 s; film3 12/12 ≤2.84 s); film2 favors wide establishing + medium; film4 opens POV wide then alternates close reactions and group wide. Numbers in §9.

## 7. Render type

**3D real-time, pre-baked textures**, not hand-drawn 2D. Evidence: changing parallax between head/torso and wall across cuts (\`frames/ps2_refstyle-3.00.png\` vs \`frames/ps2_refstyle-4.00.png\`), hard model facets in face close-ups (\`frames/ps2_refstyle4-7.43.png\`), planar floral wallpaper and woodgrain textures with visible repetition (\`frames/ps2_refstyle3-1.44.png\` wallpaper). Native delivery 720x1280 h264 yuv420p; sources show soft edge steps (only 0.1–2.7% of sampled adjacent pairs differ >40 gray levels, \`analysis/measurements.txt\`) and bitrate 0.51–1.33 Mb/s (\`sources.md\`), consistent with PS2-era low internal render upscaled/compressed rather than native crisp 720p. **Faces:** textured low-poly head meshes, block hair, flat eye inserts; mouth opens as a small dark polygon (\`frames/ps2_refstyle4-9.93.png\`). **Texture language:** painted/photo-derived diffuse maps, no normal maps; **polygon density** low on hair/hands, moderate on architecture; **no DOF, no bloom, no noise** (§5). No geometry clipping or z-fighting visible except untextured beige sky bands at \`frames/ps2_refstyle2-10.33.png\` (proxy #B59F93).

## 8. Shots

Cut source: ffmpeg \`select='gt(scene,0.25)'\` with showinfo (\`analysis/cuts.txt\`); watch-skill scene boundaries agree within ~1 frame. Times are source seconds; out = next cut.

**ps2_refstyle.mp4 (9 shots)**

| # | in | out | dur | scale | subject | camera | set | notes |
|---:|---:|---:|---:|---|---|---|---|---|
|1|0|13.2|13.20|MS/2-shot|three women at table|locked eye-level| mustard kitchen |captions at 1/4/7 s (\`frames/ps2_refstyle-1.00.png\`)|
|2|13.2|19.5|6.30|low→MS|hoodie man, cash|low-angle tilt/rises|cabinet/floor→kitchen|crest visible 16 s (\`frames/ps2_refstyle-16.00.png\`)|
|3|19.5|20.73|1.23|CU|cash stacks thrown on table|locked high|wood table|\`frames/ps2_refstyle-19.50.png\`|
|4|20.73|21.5|0.77|CU|woman's reaction|locked|kitchen|\`frames/ps2_refstyle-20.73.png\`|
|5|21.5|22.27|0.77|MS|three women react|locked|kitchen|\`frames/ps2_refstyle-21.50.png\`|
|6|22.27|24.7|2.43|CU|shocked woman|locked|kitchen|\`frames/ps2_refstyle-24.00.png\`|
|7|24.7|26.87|2.17|MS|hoodie man|locked|kitchen|\`frames/ps2_refstyle-24.70.png\`|
|8|26.87|28.93|2.07|WS|group + cash|locked|kitchen|\`frames/ps2_refstyle-26.87.png\`|
|9|28.93|31.67|2.73|card|brand end card|flat graphic|black|\`frames/ps2_refstyle-29.00.png\`|

**ps2_refstyle2.mp4 (7 shots)**

| # | in | out | dur | scale | subject | camera | set | notes |
|---:|---:|---:|---:|---|---|---|---|---|
|1|0|1.338|1.34|WS|archway panorama|locked|Málaga|top-left caption 0–2 s|
|2|1.338|3.805|2.47|MS|sardines grilling|locked low|beach|\`frames/ps2_refstyle2-1.34.png\`|
|3|3.805|5.728|1.92|WS|cathedral square|locked|plaza|\`frames/ps2_refstyle2-3.81.png\`|
|4|5.728|7.108|1.38|MS|woman on scooter|locked|street|\`frames/ps2_refstyle2-5.73.png\`|
|5|7.108|8.488|1.38|MS|night dancing|locked|promenade|\`frames/ps2_refstyle2-7.11.png\`|
|6|8.488|10.327|1.84|WS|castle stairs|locked|alcazaba|\`frames/ps2_refstyle2-8.49.png\`|
|7|10.327|11.331|1.00|WS|shopping street|locked|street|beige sky bands \`frames/ps2_refstyle2-10.33.png\`|

**ps2_refstyle3.mp4 (12 shots)**

| # | in | out | dur | scale | subject | camera | set | notes |
|---:|---:|---:|---:|---|---|---|---|---|
|1|0|1.44|1.44|WS|French family dinner|locked|dining room|“ALORS” 0 s|
|2|1.44|3.44|2.00|MS|sunglasses man|locked|dining room|“GOUJOURS pas?” (\`frames/ps2_refstyle3-1.44.png\`)|
|3|3.44|5.88|2.44|OTS|family from behind|locked|dining room|\`frames/ps2_refstyle3-3.44.png\`|
|4|5.88|7.6|1.72|CU|man with lobster|locked|dining room|“5 heures”|
|5|7.6|10.04|2.44|CU|older man|locked|dining room|\`frames/ps2_refstyle3-7.60.png\`|
|6|10.04|12.88|2.84|XCU|sunglasses man|locked|dining room|\`frames/ps2_refstyle3-10.04.png\`|
|7|12.88|14.64|1.76|WS|table group|locked|dining room|\`frames/ps2_refstyle3-12.88.png\`|
|8|14.64|16.16|1.52|MS|man|locked|dining room|\`frames/ps2_refstyle3-14.64.png\`|
|9|16.16|17.52|1.36|MS|man in blue shirt|locked|dining room|\`frames/ps2_refstyle3-16.16.png\`|
|10|17.52|20.24|2.72|MS|black-tee man|locked|dining room|\`frames/ps2_refstyle3-17.52.png\`|
|11|20.24|22.36|2.12|CU|car interior|locked|car|\`frames/ps2_refstyle3-20.24.png\`|
|12|22.36|24.44|2.08|WS|house + black car|locked|driveway|\`frames/ps2_refstyle3-22.36.png\`|

**ps2_refstyle4.mp4 (12 shots)**

| # | in | out | dur | scale | subject | camera | set | notes |
|---:|---:|---:|---:|---|---|---|---|---|
|1|0|3.4|3.40|POV WS|red door, uncle enters|locked seated|dining table|POV caption 0–3 s|
|2|3.4|6.0667|2.67|MS|uncle with bags|locked reverse|door|\`frames/ps2_refstyle4-3.40.png\`|
|3|6.0667|7.4333|1.37|CU|father teal polo|locked|dining room|\`frames/ps2_refstyle4-6.07.png\`|
|4|7.4333|8.9|1.47|XCU|father shocked|locked|dining room|\`frames/ps2_refstyle4-7.43.png\`|
|5|8.9|9.9333|1.03|MS|uncle, PS5 + cash|locked|door|\`frames/ps2_refstyle4-8.90.png\`|
|6|9.9333|11.2333|1.30|CU|father reaction|locked|dining room|\`frames/ps2_refstyle4-9.93.png\`|
|7|11.2333|15.7333|4.50|MS|family, PS5, cash|locked|door area|\`frames/ps2_refstyle4-11.23.png\`|
|8|15.7333|17.6333|1.90|CU|woman|locked|door area|\`frames/ps2_refstyle4-15.73.png\`|
|9|17.6333|19.3|1.67|MS|uncle/family|locked|door|\`frames/ps2_refstyle4-17.63.png\`|
|10|19.3|26.6333|7.33|WS|family + kids in crest hoodies|locked|living room|\`frames/ps2_refstyle4-25.00.png\`|
|11|26.6333|29.4|2.77|card|brand end card|flat graphic|black|same as film1 card (\`frames/ps2_refstyle4-26.63.png\`)|
|12|29.4|32.8|3.40|black|hold/fade out|n/a|black|\`frames/ps2_refstyle4-31.00.png\`|

## 9. Pacing

| file | shots | cuts/min | mean | median | shortest | longest | still-frame share* | caption changes/min |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| film1 | 9 | 15.2 | 3.52 | 2.17 | 0.77 | 13.20 | 58.6% | ~13.6 (1/4/7 s, \`analysis/watch1.log\`) |
| film2 | 7 | 31.8 | 1.62 | 1.38 | 1.00 | 2.47 | 0.4% | ~5.3 (0–2 s, \`analysis/watch2.log\`) |
| film3 | 12 | 27.0 | 2.04 | 2.06 | 1.36 | 2.84 | 8.2% | ~22 (0/1/3/5/6/8/16/17/20 s, \`analysis/watch3.log\`) |
| film4 | 12 | 20.1 | 2.73 | 2.00 | 1.03 | 7.33 | 38.3% | ~1.8 (0–3 s, \`analysis/watch4.log\`) |
| merged | 40 | 21.5 | 2.51 | ~2.0 | 0.77 | 13.20 | 26.6% | ~9.6 |

\* \`mpdecimate\` kept/total: 557/950, 270/271, 561/611, 607/984 (\`analysis/cuts.txt\`); share = 1 − kept/total. Rhythm: one long setup or travel wide, then a 1–3 s hard-cut chain of reaction close-ups, closed by a static branded card.

## 10. Sound and stems

| file | integrated LUFS | true peak | LRA | silence ≥0.15 s @ −40 dB | stems (described, not timbre-judged) |
|---|---:|---:|---:|---|---|
| film1 | −14.5 | −0.4 dBTP | 8.4 LU | none detected | continuous bed + level shifts around cash reveal 19.5–26.9 s (\`analysis/audio/ps2_refstyle_rms.txt\`) |
| film2 | −14.2 | −3.3 dBTP | 1.0 LU | none detected | near-constant bed across 7 quick cuts; no dynamic punctuation measurable |
| film3 | −14.0 | −0.5 dBTP | 4.3 LU | none detected | continuous bed through dinner; level shifts near 20.24 s car cut |
| film4 | −14.4 | −0.8 dBTP | 7.2 LU | none detected | continuous bed; card at 26.63 s and black tail 29.4–32.8 s |

Source summaries: \`analysis/audio/*_rms.txt\`, loudnorm/silencedetect in \`sources.md\` §7. Measured RMS windows sit near −16 dB with no sub-0.15 s gaps. **Voice:** no transcript (\`watch-skill local whisper unavailable (transcribe.local_failed)\`, all \`analysis/watchN.log\`); speech is carried visually by captions, but presence of spoken audio cannot be confirmed. **Music:** continuous bed inferred from uninterrupted RMS and zero silence runs; **SFX:** cannot be localized by the available tools — closest proxy is the cut list (§8), not a listening claim. Words/min = unavailable. No spectral centroid/rolloff was exposed by the ffmpeg build used.

## 11. Build implications

- **Set density:** interior rebuilds need full dressed rooms (cabinets, curtains, floral wallpaper, plates, food props, paper cups) not empty blocks; cite \`frames/ps2_refstyle-1.00.png\`, \`frames/ps2_refstyle3-1.44.png\`, \`frames/ps2_refstyle4-0.00.png\`. Exteriors need dense texture-mapped stone architecture + palm silhouettes + sunlit sky (\`frames/ps2_refstyle2-0.00.png\`).
- **Face treatment:** textured low-poly heads, block hair, simple mouth polygon, no realistic grooming; use flat eye inserts and avoid smooth high-poly/shader skin (\`frames/ps2_refstyle4-7.43.png\`).
- **Light rig:** one warm directional key from window/upper-left or right-rear for film4, weak cool ambient fill, no GI bloom; target p5/p50/p95 ≈ 25/84/148 for warm interiors, 50/87/182 for sunlit exterior (§5).
- **Post:** no DOF/bloom/grain; keep hard edge steps; slight h264/720p softness acceptable (\`analysis/measurements.txt\`); no motion blur on cuts.
- **Captions:** pixel font, white fill + 4–5 px black outline, 29–33 px at 720 width, 1–2 lines, hard swap on caption change; film3 uses a different condensed display font; end card is a flat graphic overlay with headline + “CLOSED - NO APPLICATIONS” + BUY NOW chip (\`frames/ps2_refstyle-29.00.png\`).
- **End card:** reuse the identical graphic at 2.73–2.77 s before black; film4 adds 3.4 s black hold (\`frames/ps2_refstyle4-31.00.png\`).
- **Three hardest things to rebuild:** (1) the exact pixel-font/condensed-font pairing and its anti-aliased outline at 720p; (2) face expressiveness with only low-poly textured heads and no blendshapes; (3) matching the hand-painted texture density/repetition on walls, food and stone without source textures.

## 12. What this changes vs the earlier “low-poly beach” assumption

These references are **not** a low-poly beach: only film 2 goes outdoors, and its sand/stone is densely photo-painted under a hard sun (\`frames/ps2_refstyle2-1.34.png\`); the other three are interior sitcom-style sets with floral wallpaper, wood tables and dressed shelving (\`frames/ps2_refstyle-1.00.png\`, \`frames/ps2_refstyle3-1.44.png\`, \`frames/ps2_refstyle4-0.00.png\`). The identity comes from pixel captions, static camera, hard 1–3 s cuts and a branded hoodie/end card (\`analysis/typography/typography_sheet2.png\`, \`frames/ps2_refstyle-29.00.png\`), not from beach geometry. Rebuild priority moves from terrain/low-poly shaping to **dense diffuse textures, facial texture work, typography and card graphics**.
