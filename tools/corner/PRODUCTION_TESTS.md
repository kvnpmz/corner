# Shared production checks on Four Stars

> **A record of tests from December 2026.** The checks that run today are in [the command guide](README.md#checking). `production_bench.py`, `production_cost.py` and `rehearsal.py` were retired on 24 December 2026. They are in `discard/tools/corner/tests/` and in Git's history, so the commands below no longer run as written.

This exercise uses the released Part 17 as a read-only reference. The working project, film folder, copied assets, source archive, job locks, caches and logs are private to a temporary directory. Its new card is numbered 917. No approval, promotion, publication or shipping command runs. See [production hooks](../../corner/PRODUCTION.md) for the authoring contract and [the earlier directing and renderer tests](DIRECTING_TESTS.md) for the underlying playback work.

## What moved

The archived CLI event logs show where a production session repeats work. Part 16 recorded 73 jobs including eight voice runs, 15 prep attempts, six model checks, nine candidates and nine full verifications. Part 17 recorded 25 jobs including two voice runs, three preps, five pre-render verification attempts, two model checks, two candidates and three full verification attempts. These counts include failures in the corresponding categories. See `archive/corner/part16/out/part16/cli/events.jsonl` and `archive/corner/part17/checks/cli/events.jsonl` in the workspace. The new build automatically schedules the required verification and models, while retaining each as a standalone diagnostic.

The Part 16 archive separates `part16/`, `audio/mix_part16.py` and its build wrapper. Part 17 brings them into one episode tree. Both have local casting, readings, gates, smoke checks, GLB export and Blender import, captions, listening, opening, mouth, eye, gaze and boundary checks. The Part 16 shoe contacts and moving cast and the Part 17 windshield, steering and cabin acoustics need different creative inputs.

| Repeated task | Shared implementation | Episode decisions retained |
|---|---|---|
| Build and dispatch | CLI fork, required verification plan, directed runner, job lock and freshness checks | New scenes, tests and additional named reviews |
| Audition and conform | `voicebank.py` reads the screenplay, measures alternatives, checks the lock, derives the sample clock and saves selected inputs | Delivery, direction, alternate reads, repairs, choices and timing |
| Mix and inspect | `soundstage.py` places speech, manages stereo stems and the PCM master, tests sums, headroom, opening silence, level separation and decoded speech | Score, Foley, processing, reflections, level automation, special silence windows |
| Bodies and inspection | `ensemble/` supplies the two leads and the recurring women. `pose_checks.py` exports dressed meshes and checks separate Blender imports | Custom modules, looks, staging, pose solves, special checkpoints |
| Review and evidence | `screening.py` traverses candidate RGB once for the shared visual reviews. The CLI indexes measured outputs by content | Principals, visibility reasons, gaze targets, landmarks, special thresholds and manual review |

Independent engine decode, both forced video probes, generated and exhaustive tests, and the release driver remain separate. A new candidate adds a fresh full verification to the build. A successful development pass cannot create the evidence index.

## Measured workload

The authoring comparison counts the complete named files in `production_cost.py`. Both sides include the same seven retained scene and test files. The upgraded side includes the complete voice bank, hooks, repair, score and mix. Both exclude screenplay, staging, blocking, scene JSON, already shared player glue, generated evidence and rigs. The estimates use the local Qwen3 tokenizer with special tokens disabled.

| Measured material | Files | Lines | Characters | Tokens |
|---|---:|---:|---:|---:|
| Archived episode production code | 22 | 1,151 | 49,976 | 17,300 |
| Equivalent directed episode code and configuration | 10 | 580 | 29,083 | 11,307 |
| Original Part 17 rig code, counted separately | 9 | 2,015 | 90,715 | 36,792 |

That removes 571 authored lines and 5,993 tokens (34.6%) from this part of the episode. The complete generated audition manifest is 10,764 tokens. The 19-line summary cost 553 tokens and a single two-take query cost 106, including each CLI result line. The short views omit information and link back to the clips. Real context use depends on the model, new work, failed trials and how much source an agent reads. These figures do not measure the total cost of producing a film.

The isolated archive control completed eight pre-candidate steps and all 16 final checks. The directed rehearsal completed nine pre-render steps and 15 candidate steps. Some previously separate scripts now run inside a shared pass. The workprint ran the missing checks automatically, and the candidate reused the still-current pre-render receipt before running fresh full verification. The elapsed movie times come from `render.json` and exclude verification.

| Observation | Archived workflow | First rehearsal | Final rehearsal |
|---|---:|---:|---:|
| Workprint render and encode | 64.12 s | 37.46 s | 32.53 s |
| Candidate render and encode | 103.83 s | 69.26 s | 80.31 s |
| Final verification | 171.32 s | 168.73 s | 208.8 s |
| Poses checked through Blender | 15 | 71 | 71 |
| Live frames matched against the encode | 30 | 53 | 53 |

These are individual runs under variable load on Iris Xe. They include the existing three-worker renderer. Each directed movie used three readbacks and 9,840 native batches. The candidate reused painted maps. The first rehearsal took 241.8 s for the full candidate job. The repeat after strengthening the seek check and evidence index took 293.3 s. The control's separate candidate and final verification took 147.0 and 171.3 s. The archived pre-render pass took 41.0 s with a separate model job. The upgraded pre-render passes took 76.3 s and 165.2 s including model validation. On the repeat the Blender guard waited for memory headroom, and other tests shared the machine. The comparison does not establish a fixed end-to-end speedup.

In the two rehearsals, measuring 38 archived readings took 63.0 and 53.1 s. Repeating the command took 5.0 and 3.1 s, reusing all 38 measurements. Neither timed audition synthesized new speech. The offline voice suite separately exercises real synthesis, recognition, routing and cache hits.

## Fidelity and fault tests

* The 19 selected takes, event data, articulation, cameras, captions, four stem WAVs, premix, PCM24 master and AAC packets matched the original. Normalizing the old use of the step column for a silent jaw, the largest rig channel difference was 1.78 × 10⁻¹⁵. Every historical GLB triangle count and bounding box matched at the original tolerance.
* The 26 shots covered 1,577 frames at 30 fps, 720 × 1280 with 4× MSAA and fast CRF 15. Both full YUV comparisons against the release found differences in 566 frames. Aggregate PSNR was 58.17 dB on the first pass and 58.23 dB on the final rehearsal. All 47 windshield frames at the end were identical. The independent MP4 has a different digest. Visual sampling included the paired workprint and candidate sheet and the full-resolution windshield image at frame 1556. The benchmark never treats a new encode as approved.
* Audio measured −15.0 LUFS and −3.2 dBTP, with zero-sample lag across all three windows and minimum correlation 0.99944. Recognition flagged `what`, `stars`, `mints` and `say`. Padding resolved the last. The other differences involved “Four” versus “For”, number spelling and the plural in “mints”. They remain visible for listening review. This was a signal and transcription check without human monitoring.
* The final receipt lists 147 inputs, 23 saved dependencies and 129 indexed evidence files. Reviews covered 19 speaking lines, 18 eye shots and 16 measured sightlines. The worst caption error was 16 samples within the allowed 24.
* A separate private Git checkout started without the voice cache or checks. Restoring the declared files by digest and re-running prep reproduced the manifests, captions, receipts and mix byte for byte. Release preflight reported no errors and one expected missing-guide-draft warning. No release was attempted.
* The adversarial check copies only the disposable rehearsal. It rejects a wrong named SHA, altered recording, music stem, media code, voice settings, index, GLB, mouth sheet, eye report, decoded still, captions, release config, movie, sidecar, added media file and a linked stem. Restoring inputs makes the exact gate pass again.
* A 132-frame scene changed a reply on frames 97–120 and a camera on 62–131. Both edits refused the stale candidate, regenerated the preview and kept all other scene inputs exact. Independent GPU passes differed outside either edit by one level at one pixel on frames 12 and 53. The random-access check hashes prepared geometry and camera data, seeks away, and requires an exact picture repeat. A one-level change in up to two pixels permits a recorded retry, bounded to six seeks. Persistent variation, larger differences or changed input fail.

On the edited short scene, two successive `corner verify 917 --changed` runs passed seven checks in 26.71 and 16.03 seconds. The second validated and reused the normal and deep probes. The earlier forced receipt still referenced the prior edit. The proof reader refused both pre-render and candidate certification for the new one.

The final suite passed 165 CLI tests, 33 checker and constraint tests, 21 release tests and four offline voice tests. The live Part 16 and Part 17 movie hashes stayed unchanged. The copy of Part 17's 301 archived files and the control's 1,714 library files matched the workspace by digest.

## Reproduce

Use the installed workspace tools, the original local assets and Python assertions. From the workspace root run the following commands. The opt-in film test prints its private directory and retains it for inspection. Replace `$DIR` with that path. Allow several minutes per full run.

```sh
export PATH=/workspace/venv/bin:$PATH OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
(cd tools/corner && python -B -m unittest discover -s tests)
(cd tools/corner/release && python -B -m unittest discover -s tests)
python -B -m unittest tools.test_video_check tools.test_video_constraints tools.test_voices
python -B tools/corner/tests/production_bench.py
python -B tools/corner/tests/production_bench.py --check "$DIR/full"
RAYON_NUM_THREADS=1 tools/ACE-Step-1.5/.venv/bin/python -B tools/corner/tests/production_cost.py "$DIR/full"
python -B tools/corner/tests/rehearsal.py rebuild --folder "$DIR"
python -B tools/corner/tests/rehearsal.py short
```

For a serial control, run `python -B tools/corner/tests/rehearsal.py original` in a separate fresh directory. In its printed sandbox only, set `CORNER_CONFIG` to its `original.toml`, change into its `original/` and use `corner build 17 models`, `corner build 17 workprint`, `corner build 17 candidate` and `corner verify 17`. Wait for each job to finish. The archived code reads the copied live engine. The release reference is pinned by SHA-256 in the benchmark. The lower PSNR bound in the script detects substantial divergence, and the script reports counts for the complete movie and the ending. GPU and encoder variability make byte identity unsuitable as the only visual test.
