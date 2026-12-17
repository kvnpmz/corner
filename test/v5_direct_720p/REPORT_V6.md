# V6: shading each pixel once, encoding with `superfast`

17 December 2026 · table study, first 300 frames · Core i5-1235U, Iris Xe, Mesa 26.2.8

## Result

V6 renders and encodes the ten-second benchmark in **37% less time than V5** in
the same sitting, and 54% less than V4. From rested starts it is 32% and 60%.
Its frames differ from V5's by **0.07 of 255 levels on average**, a quarter of
what separates V5 from V4, and over the whole film its motion measures within
1% of V5's. The movie file is **55% larger**.

| 300 frames, render and encode | V4 | V5 | V6 first build | V6 |
|---|---:|---:|---:|---:|
| Back to back, 5 runs each, best | 10.11 s | 7.83 s | 4.68 s | **4.70 s** |
| Back to back, 5 runs each, median | 11.05 s | 8.11 s | 4.75 s | **5.13 s** |
| Rested 75 s, 3 runs each, best | 7.46 s | 4.50 s | 2.70 s | **3.04 s** |
| Rested 75 s, 3 runs each, median | 7.71 s | 4.52 s | 2.82 s | **3.06 s** |

**This is V6's second build.** The first read each painted map once per pixel.
Stepping through its frames showed the table's wood grain moving in small steps
in the two wide shots, where V5's glides. V6 now reads each map at the pixel's
four sample points, as V5 does, and shades everything else once. That gives
back 0.2 s of card time per 300 frames. See "The motion check".

## What V6 is

V5 with these changes, each with a switch that takes it back.

- **The light shader runs once per pixel.** V5 runs it on each of the four
  samples. Coverage, depth and stencil stay at four samples, so edges are
  antialiased as before. `CORNER_SAMPLE_SHADING=1` restores V5's.
- **Painted maps are still read at the pixel's four sample points** and
  averaged, inside that one run. `CORNER_SINGLE_TAP=1` reads them once, which
  is the first build.
- **The table movie is encoded with x264's `superfast` preset.** CRF 15 and
  every other encoder argument are unchanged. `CORNER_PRESET=fast` restores
  V5's. The engine's own default stays `fast`.

`v6/` differs from `v5/` in five source files (`v6.patch`) and a note in its
README. Part 15 was not started.

## The motion check

I rendered the 300 frames of V4, V5 and the first build again, confirmed they
encode to the three delivered video streams bit for bit, and measured how each
version changes from frame to frame, shot by shot and area by area. Flicker
here is the mean second difference of luma in time: smooth motion gives little,
a surface that moves in steps gives more.

| Flicker, V5 = 1.00 | V4 | V6 first build | V6 |
|---|---:|---:|---:|
| Wide shots: table top | 0.90 | 1.54 | 1.06 |
| Wide shots: lamp-lit end of the table | 0.90 | 1.95 | 1.06 |
| Wide shots: tie lettering | 1.07 | 1.26 | 1.08 |
| Wide shots: whole frame | 0.95 | 1.12 | 1.03 |
| Close shots: tie lettering | 0.97 | 1.14 | 1.04 |
| Close and medium shots: whole frame | 0.98 to 0.99 | 1.01 to 1.02 | 1.00 |
| Whole film | 0.985 | 1.022 | 1.004 |
| Delivered movies: table top in the wide shots | 0.91 | 1.31 | 1.02 |
| Delivered movies: whole film | 0.985 | 1.023 | 1.009 |

- **What the first build did.** The two wide shots are the first 0.9 s and the
  last 1.1 s. In the opening shot the camera drifts up to a fifth of a pixel
  per frame.
  The look's map lookup snaps toward texel centres to keep texels crisp. Read
  once per pixel, a snapped map holds and then jumps as the surface drifts.
  Read at four points it glides. `review/v6/table_time_slices.png` shows it.
- **Where.** 698 of 25,200 sixteen-pixel blocks flickered more than V5's by
  half a level or more: the table top, the bench, the tie lettering. V5 has
  232 such blocks against V4. V6 now has 18 against V5.
- **One-frame pops**, pixels that jump by 16 levels or more for a single
  frame: V4 5,235 per frame, V5 5,291, first build 5,368, V6 5,289.
- **The preset is not part of it.** On the same frames `superfast` leaves an
  error that changes 0.54 levels from frame to frame, as `fast` does, and its
  quality varies less from one frame to the next (0.33 dB against 0.50 dB).
- **What remains.** The thin wall trim flickers 9% more than V5's, the same as
  in the first build. V5's own trim flickers 11% more than V4's.

I stepped through frames and measured. I did not watch the movies at speed.
`review/v6/V5_V6_table_close.mp4` plays the affected area of both wide shots
four times over, V5, the first build and V6 side by side at three times size.

## Performance

Same procedure as the V5 study: a fresh process per run, three mesh workers,
three readbacks, static maps reused, time from the encoder's `Encoded` line.
Other programs used 1.0 to 2.4 processor cores throughout, so compare within
a sitting.

| Median, back to back | V4 | V5 | V6 first build | V6 |
|---|---:|---:|---:|---:|
| Render and encode | 11.05 s | 8.11 s | 4.75 s | 5.13 s |
| Complete movie call | 11.38 s | 8.41 s | 5.09 s | 5.44 s |
| Imports and input checks, added to each | 2.3 s | 2.3 s | 2.3 s | 2.3 s |

**Where the gain comes from.** Trial runs on the V5 copy, six each, alternating
back to back, in the first build's sitting:

| Median | Seconds | Against V5 |
|---|---:|---:|
| V5 | 8.07 | |
| Once-per-pixel shading only, one map read | 7.67 | −5% |
| `superfast` only | 5.48 | −32% |
| Both | 5.22 | −35% |

After V5 the encoder was more than half of a run. `superfast` cuts its work
from about 25 processor-seconds to about 8 on the same frames. Shading once
per pixel cuts the card's time in the light pass from 1.3 s to 0.5 s over 300
frames, and the four-point map read brings it to 0.7 s. A frame's shader runs
fall from 6.1 million to 3.1 million either way.

**What the four-point read costs.** 0.17 s of card time in the light pass.
The frame loop alone took 2.24 to 2.47 s without it and 2.56 to 2.66 s with
it, in alternating runs. Back to back, whole runs differ by 0.38 s at the
median and 0.12 s at the mean, which is within their spread. From rested
starts they differ by 0.24 s at the median and 0.21 s at the mean.

**Every observation, in order.** A gate held each run until no other session
was rendering.

- Back to back, this build's sitting: V4 10.11, 11.59, 11.43, 10.93, 11.05.
  V5 8.50, 8.63, 7.83, 8.11, 7.98. First build 5.54, 4.68, 4.75, 5.09, 4.74.
  V6 4.70, 5.42, 5.13, 5.30, 4.83.
- Rested 75 s before each run, straight after: V4 8.27, 7.71, 7.46. V5 4.52,
  5.51, 4.50. First build 2.70, 3.02, 2.82. V6 3.04, 3.06, 3.08. The last
  first-build run and the last V6 run started at 76 and 71 degrees, the
  others at 47 to 53.
- First build's sittings, six hours earlier. Back to back: V4 12.64, 11.97,
  11.86, 11.58, 12.65. V5 10.96, 9.10, 8.78, 9.55, 9.22. First build 6.29,
  6.10, 5.27, 5.27, 5.42. Rested: first build 3.25, 3.39, 2.79. V5 4.76, 5.26.
- Trials: V5 6.65, 10.16, 7.98, 5.40, 8.15, 8.24. Shading only 8.98, 8.81,
  6.80, 7.57, 7.76, 7.33. `superfast` only 7.16, 6.55, 4.79, 5.51, 5.03, 5.46.
  Both 5.75, 5.88, 6.06, 4.70, 4.44, 4.33.

## Visual quality

Measured on the 300 frames each version handed to the encoder.

| Against V5 | V6 | V6 first build |
|---|---:|---:|
| PSNR, all frames | 58.3 dB | 55.0 dB |
| PSNR, close and medium shots | 59.0 to 59.7 dB | 55.9 to 56.9 dB |
| PSNR, wide two-shots | 55.5 dB | 51.6 dB |
| SSIM | 0.9995 | 0.999 |
| Mean difference | 0.07 levels | 0.15 levels |
| Pixels off by more than 2 / 8 / 16 levels | 0.22% / 0.007% / 0.0001% | 0.63% / 0.011% / 0.0002% |
| Largest single pixel difference | 26 levels | 26 levels |
| Mean colour shift, R G B | +0.02, +0.01, +0.01 | +0.05, +0.03, +0.02 |
| Largest shift averaged over 40 × 40 pixels | 1.5 levels | 1.5 levels |
| Sharpness, mean gradient / Laplacian | 0.0% / 0.0% | +1.5% / +3.8% |
| Frame-to-frame change | +0.1% | +1.1% |

42% of the squared difference sits in the 10% of the picture within two pixels
of a strong edge.

Each delivered movie is as close to its own frames as before: PSNR-Y 49.04 dB
for V6 against 48.97 dB for V5, SSIM-Y 0.9937 against 0.9939. The two delivered
movies are 48.1 dB apart with SSIM-Y 0.990. As they play, V6 changes 0.1% more
from frame to frame and is 2.3% sharper, which is the preset keeping more fine
detail.

## Expected sampling differences

- **Lighting is worked out once per pixel instead of four times.** Painted
  light varies slowly across a pixel, so this is the part that could be
  dropped. Edges are unchanged.
- **Maps are read at the same four points as in V5.** The points are offsets
  from the shading point along the map's own screen gradients. Inside a
  surface that is where V5's samples sit.
- **Inputs taken at a covered point of the pixel.** Run once at the pixel
  centre, the shader reads outside thin triangles: 570 wild pixels in 55 of
  the 300 frames, seen as 3 × 3 specks at collar tips. With centroid inputs
  there are none.
- **Along triangle edges inside a mesh** a few pixels differ from V5's by 5
  to 15 levels for a frame. Gradients of centroid inputs are less exact there.
  They are counted in the pops above.
- **Contact shading** reads one distance per pixel as before. That distance is
  now taken at the centroid instead of at the first sample.
- **Minimum luma** moves by one level in 29 frames.
- **`superfast`** searches motion less and spends more bits instead. At CRF 15
  the fidelity is the same and the file is larger.

## Things to know

1. **The file grows 55%**, 7,177,188 against 4,635,091 bytes, 5.7 against
   3.7 Mbit/s. All of it is the preset. With V5's preset, V6's frames give a
   file 0.5% larger than V5's.
2. **The x264 settings differ as the preset implies.** Every other stream
   field except bit rate is identical, and the audio packets are bit-identical.
3. **The four sample points are written into `look.py`** and checked against
   the card when the stage opens. A card that places them elsewhere stops
   there.
4. **V5's and V4's recorded values no longer match.** `benchmark.py` asserts
   sample shading. V6 used its own timing script. Adopting V6 needs new
   references, as V5 did.
5. **V5's two-line comment in `look.py` is gone** and its content is in the
   docstring, so `v6.patch` adds no Python comment.
6. **The first report pointed at the wrong movie.** It named the 3× zoom
   movie as the place to look for shimmer on the wood grain and the tie's
   lettering. That crop shows neither. The close view named above does.

With `CORNER_SAMPLE_SHADING=1 CORNER_PRESET=fast` V6 reproduces V5's movie
byte for byte, and with `CORNER_SUPERSAMPLE=1` as well it reproduces V4's.
`CORNER_SINGLE_TAP=1` reproduces the first build's movie, and with
`CORNER_PRESET=fast` as well the shading-only trial's. `CORNER_SAMPLE_SHADING=1`
alone gives the preset-only trial's. V6 as it stands gave the same movie in
every run.

## Tried and left out

- **`veryfast`.** At CRF 15 it is 1.2 dB lower with a 15% smaller file. At
  CRF 13 it matches today's fidelity with an 11% larger file. The encoder
  alone then takes 1.9 s against 1.6 s for `superfast`, and whole runs were
  within the noise of each other.
- **Half the contact-shading taps.** 48.6 dB against V5, a larger change than
  V5 made, for a quarter of a second of card time over 300 frames.
- **Reusing repeated frames.** All 300 frames differ.
- **Handing the encoder YUV.** No gain. The conversion costs 0.27 s.
- **Fewer encoder threads.** Slower: 4.5 s at eight threads against 3.6 s.
- **The card's own encoder.** It does not start in this container.

## Limits

One study of seven shots on a busy machine. Motion was measured and stepped
through, not watched at speed. No 1,800-frame run was made.

## Files

| | |
|---|---|
| `review/v6/V6_table_300.mp4` | V6, SHA-256 `5191cee2…2972` |
| `review/v6/V5_V6_table_close.mp4` | The table and tie in the wide shots: V5, first build, V6 at three times size |
| `review/v6/table_time_slices.png` | One column of the table through the opening shot: V5, first build, V6 |
| `review/v6/V5_V6_side_by_side.mp4` | The two delivered movies, re-encoded for viewing |
| `review/v6/V5_V6_zoom_3x.mp4` | A 240 × 426 region of faces and crowns at three times size |
| `review/v6/most_different_regions.png` | The five regions that differ most: V5, V6, difference × 16 |
| `review/v6/first_build/` | The first build's movie, SHA-256 `0733c0d9…dd2f`, and its comparisons |
| `review/trials/` | Movies from the trial runs |
| `README.md`, `v6.patch`, `results/` | Reproduction, the change, every record |
