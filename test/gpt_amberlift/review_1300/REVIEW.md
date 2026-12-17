# Cedar Pass optimization review

## Measured prints

All timings use wall time in the shared project container on Intel Iris Xe graphics. The output is 720 by 1280 at 30 frames per second. The full film prints include motion preparation, rendering, grading where applicable, FFmpeg, audio encoding from the existing mix and finalization. Scripting, recording and editorial work are outside this measurement.

| Print | Duration | Measured wall time | Equivalent for 60 seconds |
| --- | ---: | ---: | ---: |
| Part 12, initial busier run | 59 s | 318.74 s | 5m 23s |
| Part 12, Cedar style preview | 59 s | 326.06 s | 5m 31s |
| Part 12, standard renderer immediately after preview | 59 s | 197.90 s | 3m 21s |
| Cedar Pass, original optimization session crowd scene rerendered | 60 s | 420.91 s | 7m 01s |

For the 59 second film, the estimate adds 30 times the average incremental frame cost after the first frame. Full film prints ran in sequence. Other work on the host varied. The two stock prints reproduce the approved file byte for byte. Historical verification logs also show 174.2 and 369.7 seconds for the same film.

The back to back comparison gives 1.65 times the stock render time, or about 2m 10s extra for a 60 second episode. The standard and adapted startup milestones were 44.64 and 47.49 seconds. The earlier busier run took 77.19 seconds to reach the first frame. For planning on this machine, allow about 6 minutes for a similar episode under light load and about 8 to 9 minutes if performance follows the busier run. Only the lighter full preview time was measured. The busier estimate applies the matched frame cost ratio to the busier stock run with one startup.

Both finished prints decoded to 1,770 frames, and their encoded audio hashes agree. All 29 shot boundaries have a matching change in the corresponding frame. No black frames or adjacent identical thumbnails were detected. The production draw lists matched the preview for all 1,770 frames. I inspected samples of all 30 shots. The warm bulbs, deeper blue sky and grounding of the characters are the strongest changes. The close views still depend on the original skin and clothing maps. Some shadowed faces and dark suits would benefit from more fill.

## Same frames and same encoder

The paired benchmark drew the same 180 distinct production frames through each path, covering all 30 shots. It averaged 8.33 actors compared with 8.14 across the film. It used the same five warmed EGL workers and the same encoder settings. Two 90 frame blocks per path included encoder startup and flush. The control ran first on one block and second on the other. The matched images and export settings give the clearest measure of the extra work introduced by this adapter.

| Path | First selection | Second selection | Total |
| --- | ---: | ---: | ---: |
| Part 12 | 8.868 s | 7.941 s | 16.809 s |
| Cedar adapter | 14.355 s | 14.665 s | 29.020 s |

The adapter took 1.73 times as long in that test. Between the first and last frame writes the average was 146.57 ms per frame versus 86.63 ms, a factor of 1.69. The final preview has minor changes to skin fill, the sky and foot contacts. It recomputes the production motion as in the original print. Its audio stream matches the original. The preview uses Part 12 characters and surfaces, so it does not establish the performance of future character art.

## Optimization checks

* Rendering the unchanged five second scene took 160.26 s before optimization and 47.82 s after it on this shared host. A competing CPU job overlapped the earlier implementation's run. That ratio is unsuitable as a controlled comparison. Both MP4s match the original five second source video byte for byte. Every submitted character pose retained 7,500 triangles, including 3,468 for head and neck.
* All 184 geometry hashes match between Cedar versions. These cover the fixed set, 150 animated frames and 33 extra actor placements. The live optimized implementation reuses rigid meshes and dynamic GPU buffers, vectorizes deformations and overlaps image processing with drawing. The five second result showed no encoding or geometry drift.
* The separately verified 60 second stress clip matches the previous benchmark MP4 byte for byte. The harness in `low7500_opt/experiments/bench60.py` draws 1,800 frames of a repeated five second motion, 12 waist up copies, a fixed camera and no snowfall. It uses x264 slow. Its internal timer reported 417.561 seconds in this run and omits initialization and final encoder shutdown. The earlier 4.9 times figure compared against an extrapolated unoptimized Cedar scene. A direct comparison with Part 12 requires the matched test above.
* The optimized folder's original source ZIP is stale. It has the same SHA256 as the earlier source archive and lacks `src/fast.py`. Use the live source or the separately verified optimized archive. All 27 input files in that replacement archive passed checksum verification. I rendered frames 0, 65 and 149 from an unpacked copy and verified that each PNG matched the earlier renderer exactly.

## Why the style needs adaptation

The original Cedar shader treats world positions beyond a fixed plane as exterior and adds bounce and contact accents at specific diner coordinates. None of the 14,412 recorded Part 12 actor collar positions lie in the original lamp's shadow projection. The window rule would classify 9,523 of them as exterior. The camera and steam trajectory are also tied to a specific five second performance. The adapter keeps Part 12's animation and camera interface and replaces the drawing and grading stages.

The current single scene is repeatable in a fresh process. Calling `paint.make()` twice in one process produced a different grain map in both Cedar versions. Give each scene its own deterministic random state before supporting repeated builds. Keep mutable grading caches private to each worker. See README.md for the implementation and limits of the preview.
