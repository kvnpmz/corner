# The Corner — Part 2: build log (2026-12-09)

## Outputs
- `out/part2/master_sound.mp4`: h264 720x1280 30 fps, 1680 frames, 56.000 s, AAC 256k 48 kHz
- `out/part2/master_silent.mp4`: the same picture, no audio
- Part 1 is untouched: `out/master*.mp4` and `out/poster.png` still have their mtimes from 03:37/05:17 this morning.

## Rebuild
```
./build_part2.sh                 # blocking -> render (edit_part2.tsx) -> encode -> audio/mix_part2.sh -> mux
SKIP_RENDER=1 ./build_part2.sh   # reuse out/part2/eng frames
python3 kit/part2_verify.py      # the verification below
```
New files only. build.sh, edit.tsx, blocking.json, audio/mix.py, audio/mix.sh and the board are unchanged.
- picture: kit/part2_blocking.py -> part2/blocking.json, edit_part2.tsx, media/part2/ (copies of the cast and car glbs), kit/part2_camcheck.py
- voice: kit/part2_lines.py, audio/vo/part2/generate.sh (one batch), kit/part2_vo_trim.py, audio/vo/part2/*.wav, lines.json
- sound effects: audio/sfx/part2/{tyres,engine_off,club_door,room_tone}.wav (raea make sao, improvised)
- mix: audio/mix_part2.py, audio/mix_part2.sh -> audio/part2/{stems,premix.wav,mix.wav,placement.json}

## Decisions confirmed with the director before the build
- 22 is the lit radio dial, with the last 12 frames falling to black. The dial reads at this crop (88–104 scale and needle), so no black fallback was needed.
- 19 OUT / 20 SLAM / 21 INSIDE as revised. Gus is in frame in 21.
- Marv uses sit_car for 01–11 and stand_door for 12–22. Gus uses sit_car for 01–18 and stand_door for 19–22, with no get-out animation. 19 opens with both already at the kerb and the west door standing open; 20 slams that same door.
- 12 is 2.8 s and 13 is 3.4 s from 30.0 s. Gus's line follows Marv's 0.05 s after it ends.
- Music runs 0 -> 50.4 s and hard-cuts on the slam (f1512).

## Verification (kit/part2_verify.py, run on the master files)
```
master_silent.mp4: 720x1280 30/1 fps, 1680 frames, 56.000 s, audio=none  [MATCH]
master_sound.mp4: 720x1280 30/1 fps, 1680 frames, 56.000 s, audio=aac 56.000000 s  [MATCH]

shot  board in   frames  cut found      line(s): board in-point -> onset in master audio
01    0.00 s    96    start         MARV 0.000->0.053  [MATCH]
02    3.20 s    60    f96 84x       MARV 3.200->3.258  [MATCH]
03    5.20 s    96    f156 243x     MARV 5.200->5.254  [MATCH]
04    8.40 s    60    f252 247x     GUS 8.400->8.453  [MATCH]
05   10.40 s    60    f312 230x     MARV 10.400->10.455  [MATCH]
06   12.40 s    66    f372 182x     GUS 12.400->12.449  [MATCH]
07   14.60 s    66    f438 121x     GUS 14.600->14.657  [MATCH]
08   16.80 s    84    f504 203x     MARV 16.800->16.855  [MATCH]
09   19.60 s    96    f588 169x     MARV 19.600->19.653  [MATCH]
10   22.80 s    60    f684 260x     GUS 22.800->22.853  [MATCH]
11   24.80 s    72    f744 161x     -  [MATCH]
12   27.20 s    84    f816 97x      MARV 27.200->27.250; GUS 28.340->28.392  [MATCH]
13   30.00 s   102    f900 419x     MARV 30.000->30.057  [MATCH]
14   33.40 s    60    f1002 171x    GUS 33.400->33.453  [MATCH]
15   35.40 s    60    f1062 468x    MARV 35.400->35.452  [MATCH]
16   37.40 s   114    f1122 266x    GUS 37.400->37.457  [MATCH]
17   41.20 s   120    f1236 267x    GUS 41.200->41.240  [MATCH]
18   45.20 s    60    f1356 256x    GUS 45.200->45.255  [MATCH]
19   47.20 s    66    f1416 322x    -  [MATCH]
20   49.40 s    66    f1482 86x     -  [MATCH]
21   51.60 s    66    f1548 14x     -  [MATCH]
22   53.80 s    66    f1614 295x    -  [MATCH]

overlapping lines: none
radio: peak in the 0.1 s before 50.40 s = 0.0199; after = 0.000000  [MATCH]
shot 22 (from 53.80 s): peak 0.000000 in master audio  [MATCH (silence)]

RESULT: ALL MATCH
```
"Cut found": the frame-difference spike at the board's cut frame, as a multiple of the median in-shot difference. Each dialogue onset is 40–57 ms after its in-point. That is the 50 ms pre-roll kept so soft consonants aren't clipped (see below).

## Loudness (ebur128 on out/part2/master_sound.mp4)
```
    I: -14.0 LUFS
    LRA: 6.8 LU
    Peak: -1.9 dBFS
```
Target: part 1's audio/mix.sh (loudnorm I=-14, TP=-1.3, LRA=11, two-pass linear). Part 1's master measures -14.0 LUFS / -1.3 dBFS.

## Voice
One batch run of `raea voice say`: Marv = jean, Gus = javert. Each line's leading silence is trimmed (about 1.1 s of TTS lead-in). Internal pauses of 0.35 s or more are cut to 0.15 s, which the TTS needed to fit the shots.
```
MARV (jean): median f0 105 Hz (IQR 96-119), spectral centroid 875 Hz, 330 voiced frames
GUS (javert): median f0 84 Hz (IQR 78-118), spectral centroid 1668 Hz, 66 voiced frames
```
Speech-recognition check of every final file (`raea voice hear`):
```
s01_0_marv.wav | want: Every man in this town is going to the club. | heard: Every man in this town is going to the club.
s02_0_marv.wav | want: To throw cash at dancers. | heard: To throw cash at dancers.
s03_0_marv.wav | want: Not me. I'm finding the love of my life. | heard: Not me. I'm finding the love of my life.
s04_0_gus.wav | want: What's her name? | heard: What's her name?
s05_0_marv.wav | want: I don't know her yet. | heard: I don't know her yet.
s06_0_gus.wav | want: So we're driving to a strip club | heard: So driving to a strip club.
s07_0_gus.wav | want: to meet a woman you don't know. | heard: To meet a woman you don't know.
s08_0_marv.wav | want: I'm not throwing cash. Love. That's different. | heard: I'm not throwing cash. Love. That's different.
s09_0_marv.wav | want: Twenty says I don't spend a dollar in there. | heard: Twenty. Says I don't spend a dollar in there.
s10_0_gus.wav | want: Done. | heard: Done.
s12_0_marv.wav | want: I'm only here for love. | heard: I'm only here for love.
s12_1_gus.wav | want: Sure. | heard: Sure.
s13_0_marv.wav | want: You know, the love of my life might be in there. | heard: You know, the love of my life might be in there.
s14_0_gus.wav | want: She's not. | heard: She's not.
s15_0_marv.wav | want: How do you know? | heard: How do you know?
s16_0_gus.wav | want: Because I said that. In a parking lot just like this. | heard: Because I said that. In a parking lot just like this.
s17_0_gus.wav | want: Twelve years ago. I came out with a bar tab and a court date. | heard: Twelve years ago, I came out with a bar tab and a court date.
s18_0_gus.wav | want: Go on, then. | heard: Go on then.
```
- 06 is heard as "So driving…". The audio is intact: the same file with 0.5 s of silence in front is heard as "So we're driving to a strip club." The recognizer struggles with an immediate onset.
- 09 is heard as "Twenty. Says…", with a short break after "Twenty". The text was sent as "Twenty, says…" (punctuation only, same words) because both jean and marius otherwise said "When he says". That's also why Marv is jean, not marius.
- 13 was sent as "You know... the love…" (punctuation only), because the TTS dropped "You know," without it.
- 17 runs 3.8 s in its 4.0 s slot: pauses 0.08 s and tempo x1.108. Without that it ran 4.14 s and would have overlapped 18.

## Shot table
| shot | board | built | result |
|---|---|---|---|
| 01 | LOW 20 two-shot through windscreen | hood-level cam through near-clear glass, Marv left / Gus right | match |
| 02 | HIGH 28 Marv | under the roof, looking down | match |
| 03 | EYE 35 Marv | | match |
| 04 | LOW 40 Gus | from the dash top | match |
| 05 | HIGH 50 Marv | very tight | match |
| 06 | EYE 24 Gus, mirrored | Gus framed on the opposite side to 07 | match |
| 07 | LOW 35 Gus | | match |
| 08 | EYE 28 Marv | | match |
| 09 | HIGH 40 reverse two-shot | high from Gus's side onto Marv | partial: no "20" bill (no prop); reads more as a Marv single |
| 10 | EYE 50 Gus | | match |
| 11 | LOW 28 lot wide; tyres, engine, engine OFF | low kerb cam, car rolls in and stops at 26.4 s; tyres, engine and engine-off sounds | match (a kerbside space, not a lot; see improvised) |
| 12 | EYE 32 side-on through window | Marv out in the foreground, Gus at the wheel through the open west door | match |
| 13 | LOW 35 Marv at club door | low, neon-lit | match (sign not in frame) |
| 14 | HIGH 50 Gus alone, mirrored | Marv's seat empty | match |
| 15 | EYE 24 Marv at door, mirrored, off-axis | other side of the door from 13 | match |
| 16 | LOW 20 Gus wide | | match |
| 17 | EYE 35 Gus, mirrored | | match |
| 18 | HIGH 40 Gus | | match |
| 19 | EYE 28 off-axis OUT: both at kerb, radio on | both standing, west door open | match (the open leaf is partly hidden by Gus) |
| 20 | LOW 24 SLAM | the door swings 62°->0 and shuts on f1512 = 50.4 s, the slam on that frame, radio cut | match (Gus's hand doesn't touch the door) |
| 21 | HIGH 35 off-axis INSIDE: backs in doorway, door swinging shut | high inside cam over the doorway, both backs, door leaf closes; thud at f1599 | match (door mostly out of frame; see below) |
| 22 | EYE 50 radio dial, last frames black | lit dial, 12-frame fall to black, silence | match |

Timing: 22 of 22 shots match the board's frames and in-points, and 18 of 18 lines start at their in-points with no overlaps. No shot was re-timed.

## What changed during the build
- Standing figures were 0.80 m too low: the stand_door glb's origin is at the hips. All standing figures were lifted 0.80 m.
- Camera-lurch: the first full render had 72 raea errors, all camera-lurch inside shots. My handheld shake was faster than the push-in, so the camera reversed direction, and JSON rounding to 0.1 mm added steps. I removed the shake, made the push-in constant-speed and raised the precision. Re-render: **0 errors** (27 warnings: exposure on deliberately dark night frames, the neon text "in the air", and set.glb doubled faces, which predate this build).
- Loudness: the first mix reached only -14.8 LUFS. The slam and the dialogue's crest exceeded the 12.7 dB headroom, and the radio stem was 30 dB under the dialogue (inaudible). Fixes: dialogue compression, slam -8 dB, club door -10 dB, radio raised to about 14 dB under the dialogue, and a peak limiter at loudness +11.6 dB before loudnorm. Result: -14.0 LUFS / -1.9 dBTP.

## Improvised (not in the board or the brief)
- Night street: dark ambient, sodium street lights every 24 m, a dark ground plane past the set's end. The car drives the first 9 s beyond the built set, so only dark ground and lights pass the windows there.
- The club: a neon "RODEO" sign (Text3D) and pink and amber light at the hero corner door (-7.39, -69.59), plus an interior room for 21 (walls, bar with a neon strip, three lights, inward-swinging door). The set has no club and no interior.
- Dashboard radio prop (amber dial, 88–108 scale, red needle), lit throughout.
- Rim lights per the board: amber on Marv's side, cool blue on Gus's.
- Arrival is to a kerbside space by the club door, not a parking lot.
- "Mirrored" was read as framing the subject on the opposite side, not flipping the image. A flip would reverse the RODEO lettering, and the board's sketch for 15 shows it readable.
- Shot 21's camera is high inside, just over the doorway: from inside, the backs are only visible once the men have passed beneath the camera.
- Sound effects made with raea make sao: tyres, engine-off, club door thud, club room tone. The radio is filtered to a car-speaker band (140 Hz–5.2 kHz) and lightly compressed.
- No warm grade applied (src/grade_dir.py is part 1's day grade).

## Known defects
- No shot frames the RODEO lettering. The neon lights the facade pink but the sign stays above the frame in 13 and 15.
- Figures are static poses that slide: no lip-sync, no walk cycle in 21, no turning heads, no get-out. Gus's hand in 20 doesn't reach the door. The figures are barefoot, as the poses come.
- 09 has no "20" bill prop.
- First 9 s: the car is past the end of the built street, so the background is mostly dark.
- The figures' clothes sometimes clip the seats or car interior; this predates the build (allowOverlap).
- Dropping the handheld shake departs from the saved dynamic-coverage recipe; every shot now has a smooth constant push-in.
