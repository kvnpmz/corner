# V5 and V6 lab: light the frame at 720 × 1280, shade each pixel once

An isolated experiment on the table study. V4 lights and finishes every frame at
1080 × 1920 with 4× MSAA and reduces it to 720 × 1280. V5 lights and finishes at
720 × 1280 with the same 4× MSAA. Nothing else is meant to change. The findings
are in [REPORT.md](REPORT.md).

V6 is V5 with two more changes: the light shader runs once per pixel instead of
once per sample, with each painted map still read at the pixel's four sample
points, and the movie is encoded with x264's `superfast` preset. The findings
are in [REPORT_V6.md](REPORT_V6.md). Part 15 has not been started.

Nothing here writes outside this folder. The production tree, its outputs, the
earlier optimization records and the Zig lab are read once by `snapshot.py`.

## Layout

| Path | Contents |
|---|---|
| `v4/` | The finished C optimization pipeline, copied unchanged. It is the control. |
| `v5/` | The same files with four edited. See `v5.patch`. |
| `v6/` | V5's files with five edited. See `v6.patch`. |
| `manifest/v4_inputs.sha256` | The 2,781 files of the snapshot. |
| `lab/` | Gate, runners, timing, audit and comparison scripts. |
| `results/` | Every timing run, gate record, audit and measurement. |
| `review/` | Both movies, the comparison movies and still sheets. |
| `review/v6/` | V6's movie and its comparisons with V5. |
| `review/v6/first_build/` | The movie and comparisons of V6's first build, which read each map once per pixel. |
| `review/trials/` | Movies from the trial runs that led to V6. |

`snapshot.py` copies the files named in the C snapshot listing from
`/workspace/films/ps2/corner`. It checks every file against that listing and
checks the 99 renderer and input sources against the fingerprints the C session
saved with its last benchmark runs. It refuses to overwrite an existing copy.

## Location

The lab was built and measured at `/root/v5-render-lab`, then moved here file
for file. Logs and records under `results/` and `out/` keep the old path. The
runs `moved4` and `moved5` repeat the V4 control and V5 from this folder, and
both movies came out byte for byte as before. A move repaints the static maps
once, because their cache is keyed by the source paths.

The folder is listed in `PRUNE_PREFIXES` of `tools/lint_no_comments.py`, like
the other experiments under `test/`. `v5/engine/look.py` carries a two-line
comment. The live engine allows none, so drop it if the patch is applied there.

## What V5 changes

| File | Change |
|---|---|
| `part15/play.py` | The lit frame is the delivered width. `CORNER_SUPERSAMPLE=1` restores V4's 3:2 lit frame. |
| `part15/table_render.py` | The size assertion follows `play.internal`. |
| `engine/look.py` | The Iris Xe fast path accepts 720 × 1280 as well as 1080 × 1920. |
| `engine/finish.glsl` | The tile shader takes its tile height, rows per invocation and border from `look.py`. |

V4 hard-wires its two Iris Xe fast paths to 1080 × 1920. With only the size
changed they switch off. The last two edits carry them to 720 × 1280.
`CORNER_UNTILED=1` still selects the plain shader and fragment passes.

## What V6 changes

| File | Change |
|---|---|
| `part15/play.py` | Sample shading stays off and the stage is opened with `once` and `taps=4`. `CORNER_SAMPLE_SHADING=1` restores V5's run per sample. `CORNER_SINGLE_TAP=1` restores the first build's one map read per pixel. |
| `engine/look.py` | `once` compiles the light shader with centroid inputs and without the sample-zero test. `taps=4` hands it the four sample points and checks them against the card. V5's comment on `TILES` moved into the docstring. |
| `engine/light.glsl` | Inputs are centroid under `ONCE`. The room shader's `gl_SampleID` test is skipped there, because any use of it forces a run per sample. Under `SPOTS` the map lookup reads at the four sample points and averages. |
| `engine/encode.py` | `encode` takes a `preset`. The default is still `fast`. |
| `part15/table_render.py` | The table movie is encoded with `superfast`. `CORNER_PRESET=fast` restores V5's. |

With `CORNER_SAMPLE_SHADING=1 CORNER_PRESET=fast` the V6 copy reproduces V5's
movie byte for byte, and with `CORNER_SUPERSAMPLE=1` as well it reproduces
V4's. `CORNER_SINGLE_TAP=1` alone gives the first build's movie.

## Trials behind V6

`where5.py` times each pass of a frame on the card and tries the light pass run
once per pixel. `encoders.py` times the engine's FFmpeg command with one thing
changed at a time. `trial6.py` runs the whole movie with trial switches applied
to private shader copies, and `series6.py` runs those in alternation.
`summarize6.py`, `motion6.py`, `quality6.py` and `review6.sh` report on them.
Each script's first lines say how to call it.

## The motion check on V6

The first build of V6 read each painted map once per pixel. Stepping through its
frames showed the table's wood grain moving in small steps in the two wide
shots. `frames.py` keeps the 300 frames of any copy. `shimmer.py` measures
flicker by shot and area from frames or from delivered movies. `slices.py`
draws one column of the picture through a shot. `trial7.py` tried the
four-point map lookup on a private shader copy before it went into `v6/`, and
times the frame loop alone. `review7.sh` builds the close view of the table.

## Run

Use the workspace Python 3.14, the system C compiler, FFmpeg and the Mesa Iris
Xe driver. Each copy keeps its own `part15/run` wrapper, so the environment is
the one the production tree uses. Give every run a new name.

```sh
cd /workspace/test/v5_direct_720p
lab/run v4 warm4 out/part15/verification/speed3/live.py @   # V4 control, asserts V4's MP4
lab/run v5 warm5 ../lab/live5.py @                          # V5
CORNER_UNTILED=1 lab/run v5 plain5 ../lab/live5.py @        # V5 without the fast paths
lab/run v6 warm6 ../lab/live6.py @                          # V6, asserts the trial's movie
CORNER_SINGLE_TAP=1 lab/run v6 first6 ../lab/live6.py @     # V6's first build, asserts its movie
python3 -B lab/series.py S v4 v5 v5min v5min v4 v5          # back-to-back series
python3 -B lab/series.py R --rest 75 v5 v4 v4 v5            # rested starts
python3 -B lab/series.py T v4 v5 v6 v6one v6 v5 v4          # V6 and its first build in the same sitting
python3 -B lab/summarize.py S --skip-first
```

`lab/run` waits until no other session is rendering. If one starts during a
run, it stops that run only and repeats it under a new name. The gate record
beside each log keeps the wall time, CPU used by everything else, the graphics
clock and how long the card was held at its power limit.

The first run in a copy paints the static maps and fills the shader cache.
Timed runs reuse both, as the C session's did.

## Check

```sh
lab/run v5 audit5 ../lab/audit5.py @ --frames                        # V5, keeps raw RGB
CORNER_UNTILED=1 lab/run v5 auditplain ../lab/audit5.py @            # must equal audit5
CORNER_SUPERSAMPLE=1 lab/run v5 audit4 ../lab/audit5.py @ --frames   # must equal V4
/workspace/venv/bin/python3 -B lab/quality.py
/workspace/venv/bin/python3 -B lab/sheets.py
/workspace/venv/bin/python3 -B lab/streams.py review/V4_table_300.mp4 review/V5_table_300.mp4
```

Other diagnostics, each run through `lab/run v5 NAME ../lab/SCRIPT @`:
`stages5.py` times drawing and encoding apart, `startup.py` times imports and
input checks, and `passes.py FRAME...` keeps each pass of chosen frames for
`passes_compare.py`. `lab/review.sh` rebuilds the movies in `review/`.

The audits compare each frame's vertex batches, the room and all 28 uploaded
maps with the V4 reference audit. At V4's size the audit also requires every
RGB frame, every luma minimum, the decoded frames and the MP4 to equal V4's.
`quality.py` and `sheets.py` read the raw frames of the runs named at the top
of each script. Those files are 829 MB each and are removed after the review
images are made. Re-run the two `--frames` audits to rebuild them.
