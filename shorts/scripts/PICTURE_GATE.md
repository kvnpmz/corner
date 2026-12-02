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

# print the sample times + expected stills the gate would score (t67)
$PY shorts/scripts/picture_gate.py --project <proj> --samples

# override the overlay/transition evidence (defaults: reference analysis)
$PY shorts/scripts/picture_gate.py --project <proj> \
  --timeline <analysis>/packaging/timeline.json \
  --subtitles <analysis>/packaging/subtitles.srt --breakdown <analysis>/breakdown.json

# A/B: disable overlay masking (diagnostic only, not the gate)
$PY shorts/scripts/picture_gate.py --project <proj> --no-mask

# release bar (same instrument; any miss fails)
$PY shorts/scripts/gate_stills.py --project <proj> --strict

# Option C acceptance: per-shot two_time gates, ssim/edge are printed as
# non-gating diagnostics; missing/stale samples still fail
$PY shorts/scripts/gate_stills.py --project <proj> --two-time-only

# block a render before it starts; on fail frames/f_*.png is emptied
$PY shorts/scripts/frames.py --project <proj> --gate-strict
# same, under the Option C acceptance
$PY shorts/scripts/frames.py --project <proj> --gate-two-time

# recalibrate the thresholds on a reference video
$PY shorts/scripts/picture_gate.py --calibrate --project <proj>

# unit tests (34, cv2+numpy only, no reference video needed)
cd shorts/scripts && $PY -m unittest test_picture_gate
```

Loose `gate_stills.py` (no `--strict`) is unchanged: it still reads
`preview/compare_stills.json` mean with `PICTURE_MIN_SCORE` (0.30). The
`compare_stills` mean is provisional and is **not** this gate.

## Acceptance modes

`strict` (default) gates on all three metrics.  `two_time` is the Option C
acceptance accepted by Root for this short: the per-shot start→mid→end
two-time track must reach the frozen 0.833 (5/6), while SSIM and edge are
still computed and printed as **non-gating diagnostics** with their actual
numbers.  Thresholds are unchanged in both modes.

Integrity misses — a missing/unreadable still, a sample outside the shot
interior, or a still whose sidecar `t` does not match the sample (stale) —
fail in **both** modes.  Only the two per-sample picture thresholds are
demoted in `two_time`.

Flags: `--two-time-only` / `--acceptance two_time` (gate_stills,
picture_gate) and `--gate-two-time` / `--acceptance two_time` (frames.py).
`PICTURE_ACCEPTANCE=two_time` sets the mode when no flag is given; an
explicit `--strict` / `--gate-strict` always means strict.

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

## Sample placement (t67)

Old defect: discovery sampled `t0+0.05` / mid / `t1-0.05`, so on shot c01
(0–4.3 s) the end sample 4.25 s landed inside the 0.1 s whip (Laplacian
706→348, |gx|/|gy| 0.85→0.99; `kit3d/out/t64/ref_track.json`). The rule now:

```
margin = clamp(0.05 * (t1 - t0), 0.15 s, 0.30 s)
start  = t0 + margin
end    = t1 - margin
mid    = midpoint of [start, end]
```

* c01 window is **[0.215, 4.085]**: the end is clear of the whip
  (Laplacian 705.6 at 4.085 s vs 348.2 at 4.25 s; 4.10 s is the last sharp
  frame, 4.15 s is already −19 %).
* A transition declared in `analysis/breakdown.json` only widens the trim:
  the sample moves past `span_end + 0.05 s` (c07 start 13.083 s after the
  0.53 s wipe; c14 start 38.25 s after the 1.2 s flash).
* Shots shorter than 2×0.15 s cannot honour the floor: they keep three
  distinct samples at 20 % of the duration and are flagged `narrow` (c02 is a
  0.1 s whip; its track is advisory, not a clean picture track).
* A sample outside `window`, or a still whose `<still>.json` sidecar `t`
  differs from the sample's `ref_t` by more than one 30 fps frame, is named
  and fails. A stale still is **never** silently relabelled with a new time.

`--samples` prints the discovered times and expected still paths: the
renderer must render exactly those times (the blender stills path currently
renders one mid per scene; start/end stills are still outstanding for t65).

## Overlay masking (t67)

Defect: burned-in reference subtitles moved the reference centroid `cy` by
−0.089 / −0.086 (t64: 0.409→0.308 at 0.05 s, 0.468→0.370 at 4.10 s). Coverage
and centroid now exclude overlay rectangles from **both** the generated and
the reference image:

* rectangles come from `<analysis>/packaging/timeline.json` (`bbox` is
  normalised `[x, y, w, h]`; entries with `part_of_picture` are skipped);
* if only `packaging/subtitles.srt` exists, an active cue selects a text band
  **detected** on the reference frame (bright strokes with a dark outline);
* rectangles are padded by `MASK_PAD = 6 px` at 360 px width for Sobel/blur
  leakage, and coverage/centroid are computed over the kept pixels only —
  excluded, not filled with a colour;
* SSIM and edge stay whole-frame (the frozen thresholds were calibrated that
  way). `PICTURE_MASK=0` / `--no-mask` is an A/B diagnostic switch, not the
  gate.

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

## t67 re-run of the t64 track (frozen thresholds)

Driver: `kit3d/t67_track_rerun.py`; artefacts
`kit3d/out/t67/track_rerun.json`. It reuses t64's existing stills (no frame
was rendered) and imports this module unchanged. Thresholds are still
0.812 / 0.429 / 0.833.

| track | sample | t (s) | ssim | edge |
| --- | --- | --- | --- | --- |
| track2 (t64 deliverable) | start | 0.050 | 0.784 | 0.257 |
| | mid | 2.150 | 0.809 | 0.270 |
| | end | 4.250 | 0.804 | 0.177 |
| track (iter 1) | start | 0.050 | 0.777 | 0.277 |
| | mid | 2.150 | 0.809 | 0.270 |
| | end | 4.250 | 0.821 | 0.175 |

Two-time, computed on the same three times with the overlay mask on both
images (t64's plain numbers in parentheses for contrast):

| track | masked | plain |
| --- | --- | --- |
| track2 | **4/6 = 0.667** (fails 0.833) | 4/6 = 0.667 |
| track | 3/6 = 0.500 | 2/6 = 0.333 |

Honest verdict:

* The mask removes the subtitle artefact (reference `cy` 0.409→0.308 at
  0.05 s; 0.468→0.370 at 4.10 s) but does not move track2 off 4/6: its two
  remaining misses are the 0→1 coverage and `cx` signs (reference falls,
  render rises). Those are content/camera gaps, not overlay contamination.
* Under the new placement rule c01's valid window is [0.215, 4.085], so
  **both** t64 end points (0.05 s and 4.25 s) are outside it: only the 2.15 s
  mid sample is compliant. The two-time numbers above are a legacy
  diagnostic, not a compliant track.
* The reference interior (masked) deltas are coverage −0.071 / −0.057,
  `cx` −0.059 / +0.046, `cy` +0.130 / −0.069. There is no generated still at
  4.085 s, so the interior reference is reported but not scored.
* Gate verdict on the existing evidence: **fail** (ssim/edge and two-time);
  thresholds were not weakened or recalibrated.

