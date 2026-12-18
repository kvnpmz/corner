# Checks before Part 16 · 2026-12-17

Paths start at `/workspace/films/ps2/corner/` unless marked otherwise. Checks used `/workspace/venv/bin` first on PATH, `OPENBLAS_NUM_THREADS=1`, Python `-B`, `PYTHONDONTWRITEBYTECODE=1` and disabled Mesa shader caching. Production data stayed read-only. Independent tests used disposable fixtures outside the workspace.

## Part 16 readiness

- All 109 links in the five new indexes resolved. All eight intended Part 16 destinations are vacant. `corner prompt plan 16` points to `PLAN_NEXT.md`. `corner fork 16 --from 15 --dry-run` planned 7/7 items. Normal and deep `corner check 16 --dry-run` both selected the shared checker. No Part 16 files were created.
- The dry run calls out `build_part16.sh:12` and 20 episode scripts to review. Inspecting the forked TOML in memory showed that `[pack].extra_sources` retains **40 Part 15 WAV paths**. The private checker, caption and decision paths still assume the `channel` layout. Adapt these and the cast assertion to the new episode. See the [setup guide](../films/ps2/corner/README.md).
- `corner doctor` found FFmpeg, FFprobe, Intel Iris Xe EGL, Blender and Raea. Its live guard reported additive-only. The six refstyle and four cornfake_ai reference clips all returned video durations. The Make-the-film skill path, V4 reference code, Part 5 graphics bindings, GLB helper and all seven Python version pins resolved.
- `python3 -B repo_map.py --check` passed. All 68 mapped scripts parsed, as did Part 15 JSON and TOML. Shell syntax passed for the Part 15 build, runner and preservation scripts. All 18 top-level engine modules imported from root `engine/` with no frozen imports. The live registry accepted Marv, Gus and the officer. All cast arrays loaded. All 23 live engine files and the 23 sealed copies matched the frozen manifest. All 12 frozen release-tool files matched as well.

## Part 15 checks

- `corner gate 15` verified the separate candidate against the card SHA and sidecar. `corner evidence 15 --check-audio` confirmed recorded results of −15.3 LUFS, −2 dBTP and three zero-sample lags. The candidate passed the fast/CRF 15 settings check.
- With Part 15's sealed engine and pinned Python paths, `storage.py`, `gates.verify()` and `captions_check.check()` passed. The board and four stems aligned for 1,740 frames and 35 shots. All 20 captions matched within 16 samples. All 42 preflight inputs existed and all 40 takes across both banks matched their hashes.
- All 2,803 non-master entries in `out/part15/source_hashes.json` matched. The recorded master hash agreed across the source list, approval, card, series state, guide, delivery index and release state. The production ZIP passed its sidecar check and its 18 cast files matched the workspace. All 1,962 delivery paths exist. All 1,852 non-video entries matched their hashes. No final film was opened for hashing or playback.
- All **224 tests passed**. Python unittest discovery ran from `/workspace/tools/corner` (93), its `release/` folder (22), `/workspace/tools/recall` (15) and `/workspace/tools/session-monitor` (30). The monitor suite warned about unclosed SQLite and file handles. The two video-check suites ran 33 tests and `tools/sculta-check/tests/run_tests.py` ran 18. Part 15 ran 11 preflight tests and two figure tests with 15 identical reference poses. The preflight suite used a temporary working directory with copies of `storage.py` and the PCM mix for its cache and solid-color encoder fixtures.

## Failures and limits

- `npm run lint:comments` exited 1 with 28 comments over the zero baseline in 13 files. They are `engine/{look,presets}.py`, their `part15/frozen/engine/` copies and `part15/{acting,characters/officer,characters/perform,exhaustive,locations,opening,play,readings,sightlines}.py`.
- `corner lint 15` returned success but flagged F3 at 4,539 lines of local Python against 3,000. It skipped F2, F5 and F7. Registry and manifest checks above were independent.
- `audit_imports.py --runner` exited 1 in the Part 10 runner environment. Lines 21–25 and 109–111 assume a live engine for the old episode. `part10/run` selects its frozen engine. The test used the corresponding interpreter paths directly to avoid creating an output folder.
- Both `corner check 15 --dry-run` and its deep variant refused a released episode. I skipped production checks that render frames, write evidence, rebuild a film or read a final movie. No lint baseline, production code or release record was changed to obtain a pass.

## Existing missing paths

These are gaps in historical inventories, separate from the [moves](MOVES.md). Each line below identifies the missing target in its original manifest. Counts overlap across manifests. The last row tests path existence only.

| Manifest | Missing / listed | Lines with absent paths |
|---|---:|---|
| `out/legacy-deliveries/SHA256SUMS` | 6 / 15 | 1, 3-5, 7, 10 |
| `out/part7/delivery/SHA256SUMS` | 5 / 55 | 11, 22, 31, 37, 48 |
| `out/part8-knitter/delivery/SHA256SUMS` | 27 / 178 | 6, 49-71, 118, 121, 157 |
| `out/part8/delivery/SHA256SUMS` | 26 / 179 | 6, 50-72, 119, 122 |
| `out/part9/delivery/SHA256SUMS` | 634 / 1038 | 5, 71-74, 79-80, 84-86, 94-403, 467-776, 860, 862, 871, 926 |
| `out/part10/delivery/SHA256SUMS` | 1198 / 1711 | 6, 131-132, 137-139, 141, 143, 148, 151-717, 769-809, 838, 848-1416, 1528, 1531, 1536-1538, 1545, 1548-1550, 1622, 1646 |
| `out/part11/delivery/SHA256SUMS` | 4748 / 10955 | 6, 97-99, 113-120, 122, 125-1624, 1629-1667, 1713, 1725-3224, 3229-3267, 3295, 3315, 3327-4826, 4831-4869, 4897, 5005-5047, 5049-5050, 5096, 7004, 7738, 7742, 7889-7931, 7933-7934, 7980, 9888, 10622, 10626, 10726, 10730, 10739, 10818-10820, 10824-10826, 10839, 10873-10875, 10879-10881 |
| `out/part12/delivery/SHA256SUMS` | 20274 / 20802 | 6, 180-20452 |
| `out/part13/delivery/SHA256SUMS` | 1 / 4840 | 6 |
| `out/part14/delivery/SHA256SUMS` | 1 / 6799 | 6 |
| `out/part15/delivery/SHA256SUMS` | 0 / 1962 | None |
| `out/part15/verification/baseline.sha256` | 3 / 95711 | 10691, 19122, 45052 |

| Episode card and line | Missing package |
|---|---|
| `episodes/part7-1931/EPISODE.md:7` | `out/part7-1931/output/Part-7-production.zip` |
| `episodes/part7-clock-first/EPISODE.md:7` | `out/part7-clock-first/output/Part-7-production.zip` |
| `episodes/part7-original/EPISODE.md:7` | `out/part7-original/Part-7-production.zip` |
| `episodes/part8-knitter/EPISODE.md:7` | `out/part8-knitter/Part-8-production.zip` |
| `episodes/part9/EPISODE.md:7` | `out/part9/Part-9-production.zip` |
| `part10/EPISODE.md:40` | `out/part10/Part-10-production.zip` |
| `part11/EPISODE.md:7` | `out/part11/Part-11-production.zip` |
| `part12/EPISODE.md:7` | `out/part12/Part-12-production.zip` |
| `part13/EPISODE.md:8` | `out/part13/Part-13-production.zip` |
| `part5/EPISODE.md:7` | `out/legacy-deliveries/Part-5-production.zip` |
| `part6/EPISODE.md:7` | `out/legacy-deliveries/Part-6-production.zip` |
| `part7/EPISODE.md:7` | `out/part7/Part-7-production.zip` |
| `part8/EPISODE.md:7` | `out/part8/Part-8-production.zip` |

The two legacy production ZIPs also appear in `PRODUCTION_RULES.md:156–157` and `out/legacy-deliveries/README.md:3`. The older delivery indexes under `out/<folder>/delivery/INDEX.md` refer to missing ZIPs at `part8:27`, `part8-knitter:27`, `part9:26`, `part10:27`, `part11:4`, `part12:4`, `part13:17` and `part14:4`. See also `out/part{11,12,13}/release/package.json:2`. The main Part 14 ZIP still exists outside its delivery folder.

## Follow-up · Part 16 production workflow

This section updates the initial checks above. The [current production page](../Corner/CURRENT.md) is the entry point. The [move log](MOVES.md) records the study directory rename. Git can display the old prompt as a deletion and the new one as an addition because nearly every line contains a path. All 27 tracked files matched after accounting for the four path substitutions. All 216 ignored files matched byte for byte by relative path and SHA-256. The study wrapper passed shell syntax checks. The lab found the live engine, episode shader and font. No current link or import broke.

| Check | Follow-up result |
|---|---|
| Navigation and setup | All 195 local links across 13 indexes and guides resolved. The map check and doctor passed. All eight production destinations remained vacant. The plan prompt still starts the interview. The production prompt warns that the brief is absent. |
| Fork and checks | The fork preview found 7/7 wiring items and 18 referenced scripts to adapt. It now excludes 40 old voice paths and flags the cast and inherited checker, caption and take-decision paths. The old count of 20 included a supplied storage script and a generated frozen manifest. Normal and deep Part 16 check previews passed. Neither ran film checks. |
| Part 15 | All 18 live engine imports, the sealed engine manifest, all 42 preflight inputs and 2,803 non-video source hashes passed. The board, cameras, dialogue, four stems, 1,740-frame clock, audio evidence and 20 captions passed. The maximum caption error was 16 samples. The separate candidate matched the approved digest. |
| Comparisons | `corner ratchet` verified the recorded Part 15 benchmark. The chandelier replay reproduced the change at frame 158 from 25.243889 to 17.848437. All 12 hand study events matched the intended shot and candidate. The review preview listed existing pages. |
| Automated tests | 159 passed in this round. Python unittest discovery passed 104 CLI and 22 release tests. `tools.test_video_check` and `tools.test_video_constraints` passed 33 tests. Fixtures were isolated from production. |
| Limits | `npm run lint:comments` still failed on the same 28 comments across 13 files listed above. `corner lint 15` still reported 4,539 lines against 3,000. The historical Part 10 audit was not repeated. No Part 16 candidate exists, so its comparison refused as expected. The archive preview also correctly refused a write against released Part 15. No film was rendered, rebuilt or promoted. |

### Earlier authorized removals

The five previously approved folders were already absent at the start of the follow-up. This pass removed nothing. Their untracked data cannot be restored by a Git revert. Existing release records were left as found. The following line ranges are additional to the earlier missing-path inventory.

- Part 14 has 1,827 absent Part 13 restore detail entries in `verification/baseline.sha256` lines 10907–12733 and `verification/protected.sha256` lines 10906–12732. Both files occur under each of `out/part14/`, `out/part14/delivery/`, `out/part14/iterations/90ecba123eb5/`, `out/part14/iterations/92bd4d8d38ad/` and `out/part14/corner-14-restore-1669excu/out/part14/`.
- Part 15 has 7,261 absent detail entries in each `verification/baseline.sha256` under `out/part15/`, `out/part15/delivery/`, `out/part15/previous/07a5d1b4/` and `out/part15/corner-15-restore-tcdvjdls/out/part15/`. Part 13 restore lines are 10997–12823. Part 14 restore lines are 34952–36763. Part 14 iteration lines are 58526–60335 for `90ecba123eb5` and 63323–65134 for `92bd4d8d38ad`.
- Part 15's old `tmp/speed2/` path is scratch space. The lab names it on lines 7 and 22 and creates it on line 79 of `verification/speed2/tools/lab.py` under `out/part15/`, `out/part15/delivery/` and `out/part15/corner-15-restore-tcdvjdls/out/part15/`. No need to rerun the benchmark.

## Workspace root consolidation · December 17

- Nine moves preserved the paths within each folder, file identities, sizes, modes, owners, timestamps and link targets. All 54,490 regular files matched on a second pass after tests. Six compatibility links resolve to the new directories. All 12 pre-existing links inside moved folders still resolve at their original paths. The backup and old prompt passed their SHA-256 checks.
- Six non-hidden directories remain at the root, plus the existing `Applications` link. GIO lists those seven and three files by default. `gio list -h /workspace` includes the six compatibility names listed in `.hidden`. Plain `ls` also displays those links.
- Both Python environments work at old and new paths. The main interpreter loaded NumPy, SciPy, Pillow, ModernGL, ONNX Runtime and Kokoro. Both V4 voice styles loaded with the speech model. The ACE-Step editable package imported, its dependencies were discoverable, and the nested Git HEAD and status fingerprint stayed identical. All 39 main and 42 ACE-Step absolute Python shebangs resolve. No model inference, server start or music generation was needed.
- All **237 tests passed**. The CLI ran 106, release 22, video checks 33, recall 15, session monitor 30, Sculta checks 18 and Part 15 preflight and figure tests 13. The episode tests used an isolated temporary project and synthetic encoder fixtures. All 15 comparison poses were identical. The monitor tests again reported unclosed handles.
- Doctor, map, candidate SHA, recorded audio, board, stem, caption, reference clip, chandelier replay and Part 16 preview checks passed. All 18 engine imports, 42 preflight inputs, 2,803 non-video source hashes and the sealed engine manifest matched. All eight Part 16 paths remain vacant. There was no film render, rebuild or release.
- The existing comment lint still fails on 28 comments in 13 files. Part 15 still triggers the line budget warning. The Part 10 historical import audit remains unresolved. No prior result was reset.
