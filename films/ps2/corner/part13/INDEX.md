# The Corner • Part 13
## Muscle Memory

[Watch the film](part13.mp4) · [Captions](captions.srt) · [Screenplay](SCRIPT.md) · [Illustrated storyboard](storyboard/Illustrated.pdf)

Marv and Gus have forgotten the night. Their hands still remember how to fold a fitted sheet.

59.800 seconds · 1,794 frames · 30 fps · 720 × 1280 · Stereo AAC at 48 kHz

The approved film has SHA-256 `c8b03ebc92ab7f68deb7f26a6911584f43d2b3e3686f6ea6b94a97656e362e84`.

## Inside this delivery

- Follow the [episode card](EPISODE.md) and [series continuity](verification/series-state.md) into the next episode.
- Compare the [early cut](early/workprint.mp4) with the [finished shots](comparisons/before-after.jpg). The [review notes](verification/review-notes.txt) explain changes, listening limits and missing historical outputs.
- Read the [master checks](verification/master.json), [decode and sync measurements](verification/checks.json) and [isolated rebuild result](verification/reproduction.json).
- The [production archive](Part-13-production.zip) includes the editable sources, recorded takes, rendering engine and release tool. Its [SHA-256 file](Part-13-production.zip.sha256) travels beside it.

## Check or restore

Run `sha256sum --check --quiet SHA256SUMS` in this folder to check every listed file against the [delivery manifest](SHA256SUMS).

To reproduce the approved film, start in a separate working directory with a fresh copy of the archive and its checksum. Verify the checksum before extraction. The episode-specific restore sequence is in the `[rebuild]` section of `part13/release.toml` inside the archive. It uses the packaged engine, the locked takes and the original illustrated board. Use that sequence for Part 13 in place of the generic build command in `RESTORE.md`. The archive contains the inputs to render the movie. The approved master is supplied separately.

For a new edit, work on a copy. The dialogue in `part13/SCRIPT.md` uses four fields per line. Keep the line ID, speaker, words and performance note separated by vertical bars. Changes to a reading need a new take and timing pass. Changes to the action need corresponding staging and camera work.
