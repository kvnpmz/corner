# Directed playback decision and Four Stars rehearsal

> **A record of tests from December 2026.** How to make a scene today is in [Directing](../../corner/DIRECTING.md). `authoring_cost.py`, `rehearsal.py`, `match.py`, `pipeline_bench.py` and the Four Stars fixture were retired on 24 December 2026. They are in `discard/tools/corner/tests/` and in Git's history, so the commands below no longer run as written.

## Decision

A scene is authored in episode-local JSON. The engine expands compact actions and named objects into one validated timeline. Prep samples that timeline and writes the existing manifests, an additional silent-jaw track and a content receipt. Playback reads those exact bytes. The board API still resolves hypothetical event lists for retiming tests. An independent fresh conform during verification compares the outputs, cameras and loaded rows. This avoids the previous split between recorded cameras and a second live camera calculation.

A staged multi-file write rolls back on exceptions. The receipt is installed last. A process or power failure can still interrupt a set of filesystem renames. A partial set fails the content check and needs a new prep. A successful prep separately binds the mix to the direction receipt. The candidate render report ties both to the movie. The existing SHA approval and shipping code is unchanged.

The fork installs these entry points from Part 18. The adapter remains editable Python. Acting deltas and clocks are reusable. Novel body solves, interaction, voices, music, lens choices, sets, materials and frame checks belong in the episode. See [Directing](../../corner/DIRECTING.md).

## Original directing rehearsal

* The original 105 CLI tests passed before the change. All 121 CLI tests passed after the upgrade, along with 33 video checker and constraint tests. The original Part 17 player passed all eight applicable pre-candidate checks in isolation.
* A new empty project used the real CLI, the Part 17 archive and a copy of the default configuration with project, locks, caches and logs redirected. Dry run created no episode. Repeating setup kept edits. The tests supply creative inputs separately. The generated entry points are used as forked.
* A 132-frame test uses the first two locked lines and all eight gestures. A 25% stronger silent reply altered the picture on frames 97–120. All 108 other frames had identical rig, camera and cut inputs. In separate GPU passes one pixel differed by one level at each of frames 3, 12 and 30 outside the edit. A camera-only edit affected all 70 frames of its shot and left the other 62 unchanged. All three encoded previews differed. Both stale candidate attempts stopped before rendering.
* The complete test used the original 19 recordings and 26 setups, the Part 17 rigs, art, seat and wheel solves, lens function, mix, checks and lead-in. The fixture removes the original ending actions. Its six new cues include two hand-tuned pose sequences. Shot `peace` starts at `line.stop.end-3`. Marv's near-answer follows the cut and the blink follows the answer.

| Frame or measurement | Four Stars | Only the gap before stop increased by 6 |
|---|---:|---:|
| Exclusive line end | 1533 | 1539 |
| Windshield cut | 1530 | 1536 |
| Marv mouth peak | 1542 | 1548 |
| Marv blink peak | 1550 | 1556 |
| Gus blink peak | 1558 | 1564 |
| Exclusive film end | 1577 | 1583 |
| Worst grip error, sampled sequence | 0.807 mm | 0.778 mm |
| Largest road gaze angle, sampled sequence | 1.58° | 1.81° |

The checks cover frame 801, both pictures before the cut and every picture through the windshield. The original and directed versions matched in 47 of 50 raw RGB frames. At 1528, 1529 and 1560 a single pixel differed by one level. The manually delayed control and the automatic retime differed by one level at one pixel on 1534 and four on 1535. All 47 windshield frames matched for that pair. Articulation, camera and caption data agreed exactly for both pairs. The largest rig channel difference was below 2 × 10⁻¹⁵. Gus looks across at Marv, turns forward and leans back. The delayed head and jaw beats follow the new dialogue. Passing lights, road scenery, steering and breathing stay on the film clock, so they differ when comparing the shifted picture with the unshifted one.

The workprint captured all 102 recorded source dependencies. The rebuild used a separate Git checkout of the fixture sources, archived media and 21 inputs recovered by hash, including the take options and raw opening recording. No live voice cache was available in that checkout. Prep reproduced every manifest, receipt, caption and mixed sample byte for byte. On independently rendered samples the rebuilt version differed from the directed version by one level at four pixels across three frames.

The unshifted 48 kHz mix matched the archive exactly. Both candidates were 720 × 1280 at 30 fps with 4× MSAA. Full decode passed, with −15.0 LUFS, −3.2 dBTP and zero-sample lag in all three windows. The AAC streams matched the released audio byte for byte. Local transcription had the same four wording mismatches as the archive (`what`, `stars`, `mints`, `say`). This was an automated audio comparison without a human listening pass.

The MP4 files have different SHA-256 hashes. FFmpeg compared the decoded YUV samples across 1,577 frames. All 47 frames of the windshield ending matched both the release and the rebuild exactly. Earlier, 485 frames differed from the release (whole-film PSNR 59.04 dB) and 534 differed from the second render (58.62 dB). No visible change to the matched performance was apparent. Separate GPU runs of the archived player also show small pixel variations. The measurements cannot guarantee identical encodes. Each new render still requires its own review and exact hash approval.

All 19 full verification steps passed, including the normal and deep probes, contact and eyeline constraints, exhaustive checks, reviews and read-only release preflight. The disposable test has no guide draft. The SHA gate accepted its exact digest and refused a different one. No real approval, promotion, publication or delivery was attempted.

## Parallel rendering follow-up

The original directed entry point called `presets.encode(play.render, ...)` serially, just as Four Stars did. The new fork calls `engine/movie.py` for the whole cut and for selected ranges. It starts three geometry workers before opening EGL, reuses six shared vertex slots and queues up to three pixel transfers. One thread feeds the existing encoder in order. Oversize meshes transfer in full. An unsafe fork falls back to local geometry and reports the reason. The independent single-frame player still uses the original NumPy mesh builder and synchronous readback.

The test reuses Part 17's full two-pass windshield, transparency handling, shaders, light and 4× MSAA. The fixture's local staging adapts the CPU and drawing hooks and forwards the readback buffer. No part of the production archive or generated wiring is edited. Part 16's scene-specific shading switches are separate from CPU and transfer scheduling. Timings from two different episodes cannot identify the cost of serial geometry alone.

The full CLI workprint and candidate each used three workers, three buffers, all 1,577 shared frames, 9,840 native triangle batches and native RGB conversion on the Iris Xe. The peak was 45,762 actor vertices. The workprint captured all 104 source digests and painted the cast. The candidate reused the maps. Movie times including setup were 38.25 s and 76.44 s respectively. These exclude the wrapper's separate picture, sound and review checks. Fresh paint and all 28 saved maps matched exactly. Comparing all actor meshes, bindings and uniforms before drawing showed exact equality on all 1,577 frames.

The matched benchmark on this host used the same Four Stars scene and the same fast CRF 15 encoder in fresh processes. The serial control built each frame with NumPy and used synchronous readback. The pipeline could reuse the workprint paint. The full-film result is one pair and measures the combined changes. It cannot attribute a fixed percentage to an individual optimization or predict a future episode's time.

| Full film | Serial | Pipeline |
|---|---:|---:|
| Setup | 4.18 s | 2.31 s |
| Render and encode after setup | 115.96 s | 63.66 s |
| Per frame after setup | 73.53 ms | 40.38 ms |
| Total including setup | 120.14 s | 65.99 s |

This saved 45.1% of elapsed movie time. Before encoding, 883 pixels across 314 of 1,577 pictures differed by one code value. No larger change occurred. The most affected frame had 20 such pixels. The encoded AAC was byte-identical.

On the 120-frame cut, running first serial then parallel took 87.69 and 49.33 ms per frame after setup. Reversing the order took 64.59 ms parallel and 140.88 ms serial. The host's speed varied substantially. These short trials confirm the direction of the improvement. Use the matched full run for the main estimate.

The initial test extended the ten-pixel limit from the ending references to every frame. Two of the earlier shots' frames exceeded that count by one or two pixels. Repeated serial runs of the same 120 frames also differed (115 pixels over 50 pictures), and repeated pipeline runs differed (154 over 49). All differences were one level. The benchmark now enforces a maximum one-level difference everywhere and ten changed pixels per picture on average, retaining the original per-frame limit for frame 801 and 1528–1576. No production check or original reference test was relaxed.

All 19 checks passed. The rehearsal's only preflight warning was the missing guide draft. A read-only gate check accepted the correct SHA and refused an incorrect one. The candidate's AAC stream equalled both the release and the earlier serial rehearsal. All 47 decoded windshield frames matched both. The full comparison found differences in 483 earlier pictures against the release (59.15 dB PSNR) and 550 against the prior serial rehearsal (58.37 dB). The candidate is a new file and still requires its own approval for any release.

All three 30-frame previews started at absolute frame 94 and used three workers and 300 native batches. The motion edit affected frames 97–120 and the camera edit affected frames 62–131. Outside each edit the inputs stayed exact. The only other changes were one pixel by one level on frame 53 for motion and on frames 0 and 30 for camera. The unshifted 50-frame reference set matched the archived player exactly. The delayed set matched except for one pixel on frame 1534 and three on 1535, all by one level. The measured cut, mouth and blink anchors stayed as in the table.

A separate 24-frame preview with `CORNER_NUMPY=1` completed using three workers, zero native mesh batches and the Pillow readback. The renderer reports fallbacks so a missing accelerator shows up in the build evidence.

The clean checkout restored the 21 saved inputs and reproduced the manifests, receipts, captions and mix exactly. Its cold workprint repainted all 28 maps identically. Its candidate used three workers, the same native counts and the same settings. In the 50 raw reference frames, two pixels differed by one level, one on frame 1529 and one on frame 1560. All 47 decoded ending frames and the AAC stream matched the first accelerated build exactly. The other 510 differing decoded frames gave a whole-film PSNR of 58.64 dB.

The CLI suite now has 131 passing tests. All 33 independent video and constraint tests passed. The added coverage exercises a fresh fork, preserved older render scripts, the default visible cast, shared-memory reuse, precision and oversize fallback, native mesh equivalence, encoder and worker errors, buffer cleanup, cache corruption and invalidation.

## Enforcing the default renderer

The CLI and the forked shell wrapper send `beat`, `workprint`, `look` and `candidate` to `engine/render_cut.py`. The engine runs the inherited storage and cast checks, calls the shared movie pipeline, keeps the full decode and listening checks and writes the candidate sidecar only after the checks pass. The episode can supply staging, poses and drawing hooks. A changed episode-local `table_render.py` has no role in selecting a renderer.

The `preserved` exercise puts the actual Part 17 serial renderer in a disposable project before the fork. Both forks kept it byte for byte. The full-resolution look render still completed 1,577 frames with three workers, three readbacks, 9,840 native batches and native RGB. It reattached after the normal job timeout and passed the picture and listening checks. A separate direct shell preview rendered 24 frames with three workers and 240 native batches.

The new workprint and candidate each reported 1,577 encoded frames and the same acceleration counts as the look render. All 105 source files were captured by digest. The edit, cameras, actor channels, articulation, captions, mix, delivery settings and encoded audio matched the previous accelerated rehearsal. Concurrent test runs shared the GPU, so the performance comparison above remains the isolated benchmark.

Production fails before opening the graphics context if workers cannot start safely. The full candidate review and read-only preflight reject missing, serial or incomplete pipeline reports. These checks protect against accidental workflow changes. Anyone able to change the engine or fabricate its reports can still change this behavior.

All 134 CLI tests and 33 independent video and constraint tests passed. The CLI tests include altered and missing reports, an early graphics context, a comment masquerading as wiring, stale job collection, preserved scripts, job attachment and status hints.

The isolated candidate passed all 19 verification steps. Release preflight found only the missing rehearsal guide draft. The SHA gate accepted the matching digest and refused the wrong one. A clean checkout reproduced the compiled files, captions and mix exactly. Its 50 raw reference frames differed by a single level on four pixels in total. The checkout rendered the 30-frame answer preview using three workers, three buffers and 300 native batches.

## Authoring cost

These are character counts and edit sites. No model token meter was available. The measurement excludes generated tracks. It counts the old shot, ending keys, blink marks and mouth expression against the compact JSON shot and all six cues.

| Task | Legacy Python | Directed scene |
|---|---:|---:|
| Hand-matched ending | 347 characters | 865 characters |
| Extra bridge to the historical lead-in | — | 231 Python characters |
| Timing literals replaced to delay the line | 13 | 1 |
| Digits in those replacements | 50 | 2 |

The new setup supplies the equivalent of 4,291 characters of old prep, edit, player and render wiring at fork. The near-answer, blink and settle alone use 166 characters. Matching all of the original performance required additional custom poses. The measured savings are in setup and revision. A whole-episode token reduction remains unmeasured.

## Repeat locally

The current fixture also uses the [shared production workflow](PRODUCTION_TESTS.md). The measurements above describe earlier revisions.

Use the workspace Python. The optional rehearsal creates private projects with separate configs, caches and logs. It uses 917 solely as a test number. Only the disposable fixture gets a test commit. Never release these projects.

```sh
set -e
export PATH=/workspace/venv/bin:$PATH PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
cd /workspace/tools/corner
python3 -B -m unittest discover -s tests
python3 -B tests/authoring_cost.py
(cd /workspace && python3 -B -m unittest tools.test_video_check tools.test_video_constraints)
d=$(mktemp -d /tmp/corner-rehearsal-XXXXXXXX)
for case_name in original short full delay legacy-delay rebuild preserved
do
    python3 -B tests/rehearsal.py "$case_name" --folder "$d"
done
python3 -B tests/match.py "$d"
```

For full movie checks, use the two test roots and their matching configurations. Run one command at a time and reattach to any running job until it finishes. Check the final RESULT each time.

```sh
cd "$d/full" && export CORNER_CONFIG="$d/full.toml"
corner build 917 workprint
corner build 917 candidate
corner verify 917
bench=/workspace/tools/corner/tests/pipeline_bench.py
sh next/run "$bench" --inputs
sh next/run "$bench"
sh next/run "$bench" --full
cd "$d/rebuild" && export CORNER_CONFIG="$d/rebuild.toml"
corner build 917 workprint
corner build 917 candidate
corner verify 917
ffmpeg -nostats -i "$d/full/next/candidate.mp4" -i next/candidate.mp4 -filter_complex "psnr=stats_file=$d/rebuild.psnr" -an -f null -
```

The performance review reads the early workprint for side-by-side comparisons. A clean checkout has no work tree. In the rehearsal that review correctly stopped at the missing workprint. Regenerate it locally before full verification.

The optional benchmark needs the private full rehearsal and its current paint cache. Run with the GPU otherwise idle. `--inputs` compares paint and meshes, the default times two pairs on frames 1457–1576 in opposite orders, and `--full` times one pair on the whole film. Each trial starts a fresh process. Both paths use the same prepared rows, scene, audio, GPU and fast CRF 15 settings. The test retains raw frames for comparison outside the timed interval. Allow about 6 GB free memory and 9 GB temporary disk for the full comparison. Ordinary production uses bounded queues.
