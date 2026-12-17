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

## Verified baseline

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
corner build 15 benchmark repeat_audit 3 3 audit --wait 240
```

The cast source art is in Git. The local CLI, `part5/lib`, `part15/runtime`, voice
cache, prepared mix, captions and original look movie stay in the workspace.
The audit also reads `out/part15/look/render.json` and
`out/part15/verification/speed/reference/result.json`. See
`out/part15/verification/speed2/README.md` for the local timing and equality checks.
