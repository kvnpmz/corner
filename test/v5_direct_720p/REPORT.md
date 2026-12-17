# V5: lighting the frame at 720 × 1280

17 December 2026 · table study, first 300 frames · Core i5-1235U, Iris Xe, Mesa 26.2.8

## Result

V5 renders and encodes the ten-second benchmark in **25% to 29% less time than
V4** under matched conditions. Its frames differ from V4's by **0.27 of 255
levels on average**, more than half of it on thin rims along edges. Only the
size of the lit frame changed.

| 300 frames, render and encode | V4 best | V4 median | V5 best | V5 median | V5 saves |
|---|---:|---:|---:|---:|---:|
| Rested start, alternating, 3 runs each | 6.81 s | 6.84 s | **4.75 s** | **4.85 s** | 29% |
| Back to back, alternating, 6 runs each | 9.77 s | 9.99 s | **7.31 s** | **7.46 s** | 25% |
| Recorded baseline, C session, 3 runs | 10.94 s | 11.36 s | | | |
| The same three-run procedure on V5 | | | 5.32 s | 8.94 s | |

Quote the alternating rows. The recorded baseline and the three-run V5 series
were taken in different machine states, so the last two rows overstate the gain.
V4 itself measured 9.99 s back to back and 6.84 s rested tonight, unchanged and
byte-identical. See *Why the times move*.

## What V5 is

V4 lights and finishes at 1080 × 1920 with 4× MSAA and reduces the finished
frame to 720 × 1280. V5 lights and finishes at 720 × 1280 and skips the
reduction. It keeps V4's multisampling exactly: four samples, every sample
shaded. Per-sample shading was left on because it is part of V4's setting.
Turning it off would be a separate experiment.

The lab is `/workspace/test/v5_direct_720p`. It was measured at
`/root/v5-render-lab` and moved here file for file, so the logs keep that path.
`v4/` is the finished C optimization pipeline,
copied and checked against that session's fingerprints. `v5/` differs in four
source files (`v5.patch`) and a note in its README. Part 15 was not started.

## Performance

Same procedure as the C session: a fresh process per run through `part15/run`,
three mesh workers, three readbacks, static maps reused, time taken from the
engine encoder's own `Encoded` line. V4 ran the C session's `live.py` unchanged.

| Median | V4 | V5 |
|---|---:|---:|
| Complete movie call, rested | 7.14 s | 5.13 s |
| Complete movie call, back to back | 10.29 s | 7.75 s |
| Imports and input checks, added to either | 2.20 s | 2.20 s |

With prepared meshes in one process, medians of three. These run back to back,
so mostly at the power limit:

| Stage | V4 size | V5 |
|---|---:|---:|
| Draw and RGB readback | 6.67 s | 3.26 s |
| Unchanged encoder from ready RGB | 3.75 s | 3.73 s |
| Both together | 8.96 s | 6.19 s |

Drawing halves. Encoding does not change, and it is now the larger stage.

**Why the times move.** A few seconds into a run the laptop holds the package
at its sustained power limit. The card's clock falls from 1200 MHz to about
700 MHz and the CPU from about 3 GHz to about 1 GHz. A run that follows another
within seconds spends much of its time there. After 75 quiet seconds neither
version was limited at all. The recorded 10.94 s, 11.36 s and 12.08 s each came
directly after two other benchmark renders in an unbroken chain.

**Every observation, in order.** A gate held each run until no other session
was rendering. It repeated three audit runs and no timed run.

- V5, three back to back after a 67 s pause: 5.32, 8.94, 9.09
- V5, two more back to back: 6.87, 10.45
- Back to back, alternating: V4 11.08, 9.99, 10.72, 9.99, 9.77, 9.86.
  V5 8.52, 7.58, 7.65, 7.31, 7.31, 7.35. V5 without the fast paths 8.23, 7.97,
  7.97, 8.05, 7.75, 7.79. One V4 warm-up run of 9.03 is excluded.
- Rested: V5 4.75, 4.85, 4.92. V4 6.86, 6.84, 6.81.

## Visual quality

Measured on the 300 frames each version handed to the encoder.

| V5 against V4 | |
|---|---:|
| PSNR, all frames | 51.4 dB |
| PSNR, close-ups / wide two-shots | 51.6 to 52.5 dB / 49.0 dB |
| SSIM | 0.998 |
| Mean difference | 0.27 levels |
| Pixels off by more than 2 / 8 / 16 levels | 1.7% / 0.09% / 0.005% |
| Largest single pixel difference | 34 levels |
| Mean colour shift, R G B | −0.03, −0.01, −0.01 levels |
| Largest shift averaged over 40 × 40 pixels | 1.9 levels |
| Sharpness, mean gradient / Laplacian | +1.0% / −0.3% |
| Frame-to-frame change | +0.5% |

57% of the squared difference sits in the 9% of the picture within two pixels
of a strong edge. In the delivered MP4s the two versions are 48.4 dB apart with
SSIM 0.992. For scale, each MP4 is about 43.8 dB from its own source frames,
so the encode changes the picture about six times more than V5 does, measured
as squared error.

In the sheets and 4× crops I could not tell the versions apart at normal size.
Enlarged, the difference is a faint rim on crown points, cup rims, collars and
lettering. I reviewed stills and measurements and did not watch playback. The
3× zoom movie is the place to look for edge crawl.

## Expected sampling differences

- **Fewer shaded samples.** A delivered pixel gets 4 instead of 9. Edge
  coverage moves in quarter steps. Thin bright lines such as the wall rail
  change by up to 1.3 levels over a 40-pixel block.
- **One filter fewer.** V4 resolves, softens, then area-averages 3:2. V5
  resolves and applies the same soft focus, 0.82 delivered pixels. Soft focus
  dominates both, which is why sharpness is equal.
- **Maps read one step coarser.** The painted maps choose their mip from screen
  derivatives, 0.58 of a level blurrier per sample. Lettering and plaid show no
  softening.
- **Contact shading on a coarser grid.** It reads one distance per lit pixel.
  This causes the only broad differences: up to 2 levels over a 40-pixel block
  in one frame-edge region. Mean contact darkening matched to three decimals
  in the five frames traced.
- **One rounding instead of two.** Minimum luma moves by one level in 34
  frames.
- **Unchanged by design.** Glow and edge falloff use the same 144 × 256 grid.
  No shader uses pixel-sized grain or dither.

The small red shift was not traced to a single step.

## Unintended changes

1. **V4's two Iris Xe fast paths are tied to 1080 × 1920.** With only the size
   changed they switch off silently and V5 runs 7.97 s instead of 7.46 s back
   to back. I carried both to 720 × 1280. All 300 frames equal the plain path.
2. **The MP4 grows 0.3%**, 4,635,091 against 4,620,299 bytes. One P frame
   became a B frame.
3. **V4's recorded luma minima and hashes no longer match.** `benchmark.py`,
   `live.py` and `opening.py` assert 1080 × 1920 or V4's values. V5 used its
   own timing and audit scripts. Adopting V5 needs new references.
4. **My error, corrected.** A stray bytecode cache in the V4 copy shortened its
   imports by 0.15 s in later runs. It did not touch the render or movie
   clocks. Startup above was re-measured clean.

Nothing else changed. At V4's size the V5 copy reproduces V4's MP4 byte for
byte. At its own size the vertex batches of all 300 frames, the room, the 28
maps, cameras and uniforms equal V4's. The audio stream is bit-identical. The
x264 settings and every stream field except bit rate are identical.

## Limits

One study of seven shots. Finer geometry, distant lettering or a moving camera
could show more than this did. No 1,800-frame run was made.

## Files

| | |
|---|---|
| `review/V4_table_300.mp4` | V4, SHA-256 `ececa6c6…b3e` |
| `review/V5_table_300.mp4` | V5, SHA-256 `bdb879c5…3ac` |
| `review/V4_V5_side_by_side.mp4` | Both from the pre-encode frames, re-encoded for viewing |
| `review/V4_V5_zoom_3x.mp4` | A 240 × 426 region at three times size |
| `review/compare_*.png`, `features_150.png` | Worst frame of each shot and chosen close-up features |
| `README.md`, `v5.patch`, `results/` | Reproduction, the change, every record |
