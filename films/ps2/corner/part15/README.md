# Part 15 · Painted V4 look

The live renderer in `engine/` and the Marv and Gus rigs in `part15/characters/`
are ready for episode work. **The Icing** is a seven-shot wardrobe and performance
study at a table. Its five lines, voice selections, cameras and acting belong to
that study. The local preview is `out/part15/look/table.mp4`.

## Moving to the episode

Start from [the production rules](../PRODUCTION_RULES.md). A minute at 30 fps
needs 1,800 frames. The render loop takes its length from `play.N`. The current
board takes its timing from five specific readings, and `benchmark.py` deliberately
requires the original 309 frames.

Write the episode and board, record and time the dialogue, then adapt the set,
acting, cameras, mix and reviews to the new shots. Keep the table reference
separate. Wire a candidate build and its checks before using the release workflow.
`build_part15.sh` currently builds the study. The rebuild commands in
`release.toml` are placeholders.

## Optimization benchmark

The renderer still shades all four color samples at 1080 × 1920. On Iris Xe the
room shader zeros the unused normal and distance samples. Contact shading reads
only sample zero. Keep the original material shader for actors. Switching the
actors to the compact variant changed a few colors during testing.

The compute shader grades 40 × 30 pixels at a time with a mirrored five-pixel
border. It keeps both directions of soft focus in shared memory and writes the
same full-size eight-bit image before reduction. Other frame sizes keep the
separate fragment passes.

Movie builds reuse static paint in `out/part15/tmp/cache/painted_maps.npz` when
the cast art, painting code and library versions match. The rig, mesh, draw,
readback and encode run anew. On x86-64, a system C compiler enables native
triangle packing and RGB readback. The renderer compiles the helper into a private
temporary directory before forking and removes it after loading. NumPy and Pillow
remain available if compilation fails. For comparisons, `CORNER_NUMPY=1` disables
the helper, `CORNER_UNTILED=1` disables the new GPU paths and `CORNER_REPAINT=1`
bypasses the map cache.

On the Core i5-1235U and Iris Xe with Mesa 26.2.8, the first 300 frames took
10.94, 11.36 and 12.08 seconds to render and encode with the original encoder.
The median was 11.73 seconds including movie setup and 14.57 seconds including
imports and input checks. Each run started a fresh Python process and reused
the static maps. A separate forced repaint took 14.99 seconds including movie
setup, or 18.82 seconds with imports and checks. All four 300-frame MP4s matched
the original encoder output byte for byte. The one-second target remains open.

| Study benchmark with RGB hashing | Before | After |
|---|---:|---:|
| 300 frames, render and encode | 12.56 s¹ | 11.79 s |
| 309 frames, render and encode | 13.32 s | 11.94 s |
| 309 frames, including imports and checks | 18.58 s | 14.91 s |
| 1,800 frames, cycled inputs, render and encode | 82.03 s¹ | 67.09 s¹ |

Times are medians of three runs except for single observations marked ¹.
The 60-second comparison uses the previous session’s duration test. It feeds
the same 309 performance rows and audio through the live pipeline on repeat.
All 1,800 RGB frames, luma minima and the final MP4 matched. The local timing
records and extra diagnostics are in `out/part15/verification/speed3/`.

With the same 300 meshes prepared, drawing and RGB readback alone took a
median of 7.43 seconds. Feeding ready RGB to the unchanged encoder took a
median of 4.24 seconds. These stages overlap during a movie build. Together
they took 9.92 seconds in a separate run with prepared geometry. These times
describe the current implementation on this machine.

## Previous baseline

The seven shots run 10.3 seconds. On the local Iris Xe, the median render and
encode took 13.18 seconds across five runs with three mesh workers and three
readbacks. The 4× MSAA render at 1080 × 1920 delivers 720 × 1280 at 30 fps.
The audit matched all 309 original RGB frames and the encoded movie.

The reference MP4 has SHA-256
`73ae1d500b1acb1a19f8ed50ff3a59b05400e65214664d1d87c8497869279c96`.

A separate duration check cycled the study’s performance and audio through the
live renderer and encoder for 1,800 frames. All RGB frames and luma minima
matched the corresponding reference frames. Both streams lasted 60 seconds
and the file decoded cleanly. This run took 82.03 seconds to render and encode.
New staging and effects can change that time. The local test and measurements
are in `out/part15/verification/speed2/duration/`.

## Recheck in this workspace

Run from `/workspace/films/ps2/corner` with a fresh benchmark name each time.

```sh
export PATH=/workspace/venv/bin:$PATH OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
corner verify 15 --only standard,episode --wait 240
sh part15/run out/part15/verification/speed3/live.py direct_ten
corner build 15 benchmark repeat_ten 3 3 ten --wait 240
corner build 15 benchmark repeat_ten_audit 3 3 ten_audit --wait 240
corner build 15 benchmark repeat_full 3 3 timed --wait 240
corner build 15 benchmark repeat_audit 3 3 audit --wait 240
```

The local `live.py` times a direct call to `render_movie`. Its `Encoded` line
reports the render and encode loop with the normal production luma check.
The final record includes setup, and separately reports imports and checks.
The same direct call can also be measured without the local timing script.

```sh
sh part15/run - <<'PY'
from time import perf_counter
from pathlib import Path
import tempfile
import table_render as table
from benchmark import MASTER, TEN_MOVIE

table.verify()
with tempfile.TemporaryDirectory(dir="out/part15/tmp") as tmp:
    movie = Path(tmp) / "ten.mp4"
    start = perf_counter()
    scope, lows, workers = table.render_movie(movie, 720, 4, count=300)
    print("Movie seconds", perf_counter() - start, "reused maps", scope.reused_maps)
    assert workers == 3 and lows == MASTER["minimumLuma"][:300]
    assert table.sound.digest(movie) == TEN_MOVIE
PY
```

`ten` and `ten_audit` encode frames 0 through 299 of the original study with
ten seconds of audio. The shorter encode has its own MP4 and decoded-frame
digests from the unmodified renderer at `75727d6`. The two full modes still
check all 309 frames. Every mode verifies pre-encode RGB, minimum luma, decoded
frames with timestamps and the whole file. Audit modes also compare the ordered
vertex batches, room and all 28 textures.

In `out/part15/verification/speed/<name>/result.json`, `seconds.encode` includes
live frame production, luma checks, RGB hashing, FFmpeg drain and ffprobe. The
bounded mesh queue starts during setup. `seconds.total` also includes imports,
input checks, painting or map loading, native compilation, pool startup, EGL and
teardown. Independent decode and the CLI wrapper are outside both clocks.

The cast source art is in Git. The local CLI, `part5/lib`, `part15/runtime`, voice
cache, prepared mix, captions and original look movie stay in the workspace.
The audit also reads `out/part15/look/render.json` and
`out/part15/verification/speed/reference/result.json`. See
`out/part15/verification/speed2/README.md` for the local timing and equality checks.
