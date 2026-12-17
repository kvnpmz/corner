# Part 15 · V6 renderer study

The live renderer in `engine/` and the Marv and Gus rigs in `part15/characters/`
are ready for episode work. **The Icing** is a seven-shot wardrobe and performance
study at a table. Its five lines, voice selections, cameras and acting belong to
that study. The earlier V4 preview stays at `out/part15/look/table.mp4`.
The V6 study is in `out/part15/verification/v6_study/look/table.mp4`.

## Moving to the episode

Start from [the production rules](../PRODUCTION_RULES.md). A minute at 30 fps
needs 1,800 frames. The render loop takes its length from `play.N`. The current
board takes its timing from five specific readings, and `benchmark.py` deliberately
requires the original 309 frames.

Write the episode and board, record and time the dialogue, then adapt the set,
acting, cameras, mix and reviews to the new shots. Keep the table reference
separate. Wire a candidate build and its checks before using the release workflow.
`build_part15.sh` currently builds the study. The rebuild command in
`release.toml` selects the sealed renderer. The package inputs and reviews
still need to be adapted for an actual episode.

## V6 renderer

The live study lights 720 × 1280 directly. Its four MSAA samples retain depth,
stencil and coverage. The light shader runs at pixel frequency and estimates
the four painted map coordinates from UV derivatives and the framebuffer's
sample offsets. On Iris Xe the tiled finish writes 40 × 32 pixels at a time
with a four-pixel border. The separate fragment passes remain available.
Draft rendering stays at 360 × 640 without MSAA.

The build mode selects the preset through `engine/presets.py`. The table
workprint uses superfast. The look, benchmarks and isolated rebuild use the
original fast/CRF 15 encoder. See [production rules](../PRODUCTION_RULES.md)
for candidate approval and release.

Movie builds reuse static paint in `out/part15/tmp/cache/painted_maps.npz` when
the cast art, painting code and library versions match. The rig, mesh, draw,
readback and encode run anew. On x86-64, a system C compiler enables native
triangle packing and RGB readback. The renderer compiles the helper into a private
temporary directory before forking and removes it after loading. NumPy and Pillow
remain available if compilation fails. For comparisons, `CORNER_NUMPY=1` disables
the helper, `CORNER_UNTILED=1` disables the tiled finish and `CORNER_REPAINT=1`
bypasses the map cache.

## Recheck in this workspace

Run from `/workspace/films/ps2/corner` with a fresh benchmark name each time.

```sh
export PATH=/workspace/venv/bin:$PATH OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
corner verify 15 --only standard,episode --wait 240
corner build 15 workprint repeat_study --wait 240
corner build 15 look repeat_study --wait 240
corner build 15 review repeat_study --wait 240
corner build 15 benchmark repeat_ten 3 3 ten --wait 240
corner build 15 benchmark repeat_ten_audit 3 3 ten_audit --wait 240
corner build 15 benchmark repeat_full 3 3 timed --wait 240
corner build 15 benchmark repeat_audit 3 3 audit --wait 240
```

Use the same fresh study name for workprint, look and review. This keeps both
sizes and their checks under `out/part15/verification/NAME/`. Omitting the name
retains the original paths and refuses to replace an existing movie.

`ten` and `ten_audit` encode frames 0 through 299 of the original study with
ten seconds of audio. The shorter encode has its own MP4 and decoded-frame
digests for V6 at fast/CRF 15. The two full modes still
check all 309 frames. Every mode verifies pre-encode RGB, minimum luma, decoded
frames with timestamps and the whole file. Audit modes also compare the ordered
vertex batches, room and all 28 textures.

In `out/part15/verification/speed/<name>/result.json`, `seconds.encode` includes
live frame production, luma checks, RGB hashing, FFmpeg drain and ffprobe. The
bounded mesh queue starts during setup. `seconds.total` also includes imports,
input checks, painting or map loading, native compilation, pool startup, EGL and
teardown. Independent decode and the CLI wrapper are outside both clocks.

Benchmarks read the local `out/part15/verification/speed/reference_720/`
movie, captions, render manifest and frame records. Keep the 1080-wide study
and its separate `speed/reference/` records intact. The direct timings and
comparison against the prior renderer are under `out/part15/verification/v6-live/`.
