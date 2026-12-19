# Directed playback decision and Four Stars rehearsal

## Decision

A scene is authored in episode-local JSON. The engine expands compact actions and named objects into one validated timeline. Prep samples that timeline and writes the existing manifests, an additional silent-jaw track and a content receipt. Playback reads those exact bytes. The board API still resolves hypothetical event lists for retiming tests. An independent fresh conform during verification compares the outputs, cameras and loaded rows. This avoids the previous split between recorded cameras and a second live camera calculation.

A staged multi-file write rolls back on exceptions. The receipt is installed last. A process or power failure can still interrupt a set of filesystem renames. A partial set fails the content check and needs a new prep. A successful prep separately binds the mix to the direction receipt. The candidate render report ties both to the movie. The existing SHA approval and shipping code is unchanged.

The fork installs these entry points from Part 18. The adapter remains editable Python. Acting deltas and clocks are reusable. Novel body solves, interaction, voices, music, lens choices, sets, materials and frame checks belong in the episode. See [Directing](../../corner/DIRECTING.md).

## What was exercised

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

Use the workspace Python. The optional rehearsal creates private projects with separate configs, caches and logs. It uses 18 solely as a test number. Only the disposable fixture gets a test commit. Never release these projects.

```sh
set -e
export PATH=/workspace/venv/bin:$PATH PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
cd /workspace/tools/corner
python3 -B -m unittest discover -s tests
python3 -B tests/authoring_cost.py
(cd /workspace && python3 -B -m unittest tools.test_video_check tools.test_video_constraints)
d=$(mktemp -d /tmp/corner-rehearsal-XXXXXXXX)
for case_name in original short full delay legacy-delay rebuild
do
    python3 -B tests/rehearsal.py "$case_name" --folder "$d"
done
python3 -B tests/match.py "$d"
```

For full movie checks, use the two test roots and their matching configurations. Run one command at a time and reattach to any running job until it finishes. Check the final RESULT each time.

```sh
cd "$d/full" && export CORNER_CONFIG="$d/full.toml"
corner build 18 workprint
corner build 18 candidate
corner verify 18
cd "$d/rebuild" && export CORNER_CONFIG="$d/rebuild.toml"
corner build 18 workprint
corner build 18 candidate
corner verify 18
ffmpeg -nostats -i "$d/full/next/candidate.mp4" -i next/candidate.mp4 -filter_complex "psnr=stats_file=$d/rebuild.psnr" -an -f null -
```

The performance review reads the early workprint for side-by-side comparisons. A clean checkout has no work tree. In the rehearsal that review correctly stopped at the missing workprint. Regenerate it locally before full verification.
