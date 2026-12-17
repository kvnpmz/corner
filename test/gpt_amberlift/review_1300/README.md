# Cedar Pass renderer review

This folder holds independent checks and a temporary Part 12 drawing adapter. Everything runs inside the existing project container. The production tree and both original Cedar folders are inputs. Only this review folder gets new runtime files.

## Checks

* `timing.jsonl` records process launch through shutdown. `measure.py` runs the two five second films, the original Part 12 print and the unmodified crowd benchmark. The entries named fast and base are the new and old Cedar implementations. The base run overlapped unrelated CPU work. Use the measurements as observations on this machine.
* `geometry.py` checks submitted float32 geometry including the set, every animation frame and 33 transformed crowd poses. `digest.py` compares those hashes and counts actors. `lamp_check.py` tests recorded collar anchors against the fixed Cedar shadow projection.
* `old/` is a scratch copy of the Part 12 inputs. Its own launcher checks the frozen engine manifest. The output is `old/out/part12/review.mp4`.
* `fast/` and `base/` are scratch copies of each runtime. `pack.py` creates a separate corrected ZIP from the optimized live source. Neither original archive changes.
* `probe/` is the first eight frame test. `paired/` is the second adapter that preserves ground contacts and adjusts the light on skin. `prepare_probe.py` and `prepare_pair.py` show how these local drawing variants were derived from the optimized implementation.
* `samples.jpg` shows three frames each from the verified single, the synthetic crowd and the prior production. The synthetic benchmark repeats five seconds of animation 12 times. All frames are drawn and encoded separately.

## Matched workload

Run `python3 run_paired.py` from this folder after setting `OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1` and `PYTHONDONTWRITEBYTECODE=1`. It starts five independent EGL processes and an ordered encoder. After preparing both draw paths, it renders two 90 frame sequences sampled from the same 30 shots through each renderer. Each path runs first once. Longer shots receive more frames. The mixed sequences are just for timing. Their audio is a common encoding input and does not follow the cuts.

The adapter reads published pose rows and camera values for both paths. It keeps full bodies, facial motion, props, textures and the camera, maps the indexed material batches to Cedar's dynamic layout and positions a light relative to each shot. It uses the Cedar shadow map, contact shading, glow, grain and grading. The experimental shader adds a depth based approximation of background focus and reads foot contacts. It omits the booth, window and steam treatment. Its lighting, material mapping and focus are provisional. The Cedar demo's cached single actor templates do not apply to Part 12's cast.

Both matched paths encode at 720 by 1280, 30 fps, x264 fast, CRF 15 with AAC. The original Cedar crowd benchmark uses x264 slow with four encoder threads. The full Part 12 print uses a 720 by 1280 target with four sample antialiasing. The adapter uses the Cedar 1080 by 1920 internal target and reduces it after grading. Each adapter process uses a single inner grading thread to avoid oversubscribing the shared CPU.

See `paired/result.json` for the blocks. The file `pair_stats.py` validates dimensions and counts, and reports both total time and the interval between writing the first and last frames. The latter reduces the impact of starting and draining a new encoder every three seconds. The 60 second estimate scales the measured Part 12 frame time by the matched ratio and charges the observed first frame cost once. This is a planning estimate. It excludes writing, asset preparation, audio production and review.

## Full preview and final results

See `REVIEW.md` for the findings. The complete preview is `old/out/part12/cedar_pilot.mp4`. The final adapter is in `pilot/`. The comparison version is in `paired/`. Run `sh preview.sh` from here for the full print. The separate review bundle includes its README as well as the adapter, matched benchmark, timings and visual evidence. Both standard full prints match the production video. The first attempt at a long crowd rerender was interrupted. The completed 1,800 frame run is recorded in `12x1800.log` and `timing.jsonl`.
