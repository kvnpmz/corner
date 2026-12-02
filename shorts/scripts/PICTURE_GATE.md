# Reference-video picture gate

Instrument for the blue-soldier bunker short. It replaces eye verdicts with
three numbers measured against `/workspace/shorts/ref/fs-ytP2dzZs/video.mp4`.
It depends on **cv2 + numpy only** (no scipy, no skimage, no `cv2.quality`).

## Run

```bash
PY=/workspace/venv/bin/python

# one still against the reference at a time
$PY shorts/scripts/picture_gate.py \
  --still <still.png> --ref-video /workspace/shorts/ref/fs-ytP2dzZs/video.mp4 \
  --time 2.15 --json report.json

# a project (start/mid/end samples, see preview/gate/samples.json)
$PY shorts/scripts/picture_gate.py --project <proj> --json report.json

# release bar (same instrument; any miss fails)
$PY shorts/scripts/gate_stills.py --project <proj> --strict

# block a render before it starts; on fail frames/f_*.png is emptied
$PY shorts/scripts/frames.py --project <proj> --gate-strict

# recalibrate the thresholds on a reference video
$PY shorts/scripts/picture_gate.py --calibrate --project <proj>

# unit tests (11, cv2+numpy only, no reference video needed)
cd shorts/scripts && $PY -m unittest test_picture_gate
```

Loose `gate_stills.py` (no `--strict`) is unchanged: it still reads
`preview/compare_stills.json` mean with `PICTURE_MIN_SCORE` (0.30). The
`compare_stills` mean is provisional and is **not** this gate.

## Metrics

Images are decoded BGR uint8, resized to width 360 (`INTER_AREA`, aspect kept),
then:

1. **SSIM** — hand-rolled from `cv2.GaussianBlur` on each CIE Lab channel,
   11x11 window, sigma 1.5, C1=(0.01·255)²=6.5025, C2=(0.03·255)²=58.5225.
   Score = mean of the three channel means. No `skimage.metrics`, no
   `cv2.quality`.
2. **Edge agreement** — Sobel magnitude (`ksize=3`) of the grey image,
   blurred with sigma 1.0 (1 px tolerance), Dice overlap
   `2·Σmin(gA,gB)/(ΣgA+ΣgB)`. Blank vs textured = 0, identical = 1.
3. **Two-time consistency** — per shot, generated start/mid/end vs reference
   start/mid/end. Descriptor per frame: coverage (fraction of pixels above the
   mean gradient) and gradient-weighted centroid (x, y normalised). For
   start→mid and mid→end each of coverage/cx/cy must share the reference
   direction (±tolerance, coverage 0.01, centroid 0.02) or both be flat.
   Score = hits/6. A shot with fewer than 3 samples fails as incomplete.
   numpy only.

## Thresholds (calibrated, not guessed)

Reference-vs-reference baselines, deterministic draws (seed 0), 14 shots:

| metric | near (same shot, 0.03–0.40 s) | far (2–6 s away) | T |
| --- | --- | --- | --- |
| ssim | 0.844 | 0.779 | **0.812** |
| edge | 0.513 | 0.345 | **0.429** |
| two_time | 1.000 (self) | 0.423 (shuffled) | **0.833** (5/6) |

Formula: `T = (median_near + median_far) / 2`; two-time uses at most one of
six direction checks may miss. `--calibrate` reproduces these numbers.
Env overrides for experiments: `PICTURE_SSIM_MIN`, `PICTURE_EDGE_MIN`,
`PICTURE_TWO_TIME_MIN`, `PICTURE_GATE_WIDTH`.

## Validation numbers (2026-12-02)

`shorts/kit3d/out/t36/still_2p15.png` (the existing 2.15 s still), reference
frame at 2.15 s:

| metric | value | threshold | verdict |
| --- | --- | --- | --- |
| ssim | 0.849 | 0.812 | pass |
| edge | 0.190 | 0.429 | **fail** |
| two_time | n/a | 0.833 | **fail** (only 1 still for c01) |

Same still against neighbouring / wrong times (shows the instrument moves in
the right direction): 2.00 s ssim 0.847 / edge 0.176; 2.30 s 0.851 / 0.185;
6.30 s 0.776 / 0.135; 20.0 s 0.777 / 0.160.

Project `preview/stills` (14 mid stills, raea placeholder): ssim 0.753–0.852,
edge 0.129–0.275. Strict gate fails all 14 on edge, 10/14 also on ssim, and
all 14 on incomplete start/mid/end. This is an honest fail: the current
picture is a blockout, not a match.

Negative tests (`test_picture_gate.py`) prove each metric rejects a wrong
image: noise fails SSIM, blank/rotated fail edge, reversed or static tracks
fail two-time, and each miss is named as `<shot>/<tag> <metric> value < T`.
