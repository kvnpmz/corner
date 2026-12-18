# Workspace flattening, 18 December 2026

[The Corner](../corner/README.md) is now in `/workspace/corner`. Open sessions there. The [archive guide](README.md) describes the previous projects. [The completed plan](FLATTEN_PLAN.md) is archived here.

**All eight phases are complete.** Phases 1–7 freed 36.13 GB net. After Part 17 shipped, Phase 8 archived the old speech engine and six legacy scripts. The [17 finished films](../corner/films/) are in Git. For restoration, see Phase 8 below and [Undo](#undo).

## Phase 1

- Started from 525c148 on cleanup-before-part-16, tagged flatten-start. No recent changes or renders. The working tree matched the plan. Codex used the workspace shell and the specified tools.
- Initial allocated workspace size was 96,490,258,432 bytes. The filesystem had 218,843,488,256 bytes available.
- Saved the 29 coupe files after checking for other work in a separate commit.
- Set permissions and committed the Part 16 release, including the four release documents. Fast-forwarded main and switched to it.
- Installed the six files for moves, uniqueness and link checks. Only the voice launchers and their support files remained in staging at that point.
- Baseline follows. The map was already stale for Part 16. Phase 2 rebuilds it. Doctor saw this run itself in the live guard.

~~~
doctor
python 3.14.10 venv=yes (/workspace/venv/bin/python3)
ffmpeg /usr/sbin/ffmpeg (ffmpeg version 6.1.6 Copyright (c) 2000-2026 the FFmpeg developers)
ffprobe /usr/sbin/ffprobe (ffprobe version 6.1.6 Copyright (c) 2007-2026 the FFmpeg developers)
egl Mesa Intel(R) Iris(R) Xe Graphics (ADL GT2)
blender /workspace/tools/blender/current/blender (Blender 5.3.1)
raea /workspace/tools/raea-dist/raea/bin/raea (0.1.14)
disk 203.8 GiB free of 467.9 GiB (/workspace/films/ps2/corner)
git 44 changed/untracked entries
live guard additive-only; 1 process(es): 661781; 1 recent Codex rollout(s): 01a28a5d
RESULT ok cmd=doctor ep=- secs=0.3
ratchet
Candidate vs Part 15
Changes to review  LUFS +0.5, min_correlation +0.00013425
Part 16  b30ceb25d219a039100949eab08886147ed829e88288dd84f5381e5f1dd08bf8
1548 frames / 51.6s / 25 shots / 17 lines
-14.8 LUFS / -2 dBTP / max lag 0 samples / min correlation 0.999926
0 picture flags / 0 still non-cut frames / 720 px internal / 4x MSAA / 4 taps / fast
Evidence only. Review motion and sound. Release requires separate approval.
RESULT ok cmd=ratchet ep=16 secs=0.1
fork
fork 17 from 16 (dry-run): would copy 7 of 7 wiring items; story, board, blocking, cameras and choreography stay in part16
copy   build_part17.sh (23 identifiers part16 -> part17)
copy   part17/run (16 identifiers part16 -> part17)
copy   part17/storage.py (7 identifiers part16 -> part17)
copy   part17/preserve.sh (10 identifiers part16 -> part17)
copy   part17/requirements.txt (0 identifiers part16 -> part17)
copy   part17/runtime/ (178.3 MiB, bytes as-is, no caches)
wiring part17/release.toml (dropped: 34 prior voice WAV paths, add the new take list to [pack])
edit   build_part17.sh:12 carries Part 16 cast registry IDs; set Part 17 cast
edit   part17/release.toml review episode paths in verify, pack and rebuild: out/part17/verification/night/checker/video_check.py, out/part17/verification/night/take-decisions.json, out/part17/night.srt
todo   19 scripts the wiring runs are Part 17 work: readings.py, prepare.py, gates.py, proof.py, export.py, validate_assets.py …
NEXT corner fork 17 --from 16
RESULT ok cmd=fork ep=17 secs=0.1 planned=7 from=16
cli
..........................................................................................................
----------------------------------------------------------------------
Ran 106 tests in 29.978s

OK
release
......................
----------------------------------------------------------------------
Ran 22 tests in 6.770s

OK
video
.................................
----------------------------------------------------------------------
Ran 33 tests in 43.035s

OK
files
..............
----------------------------------------------------------------------
Ran 14 tests in 2.187s

OK
links
70 links in 7 files, 0 missing
map
REPO_MAP.txt is out of date; run: python3 -B repo_map.py
~~~

## Phase 2

- Saved tracked and ignored path lists. No unrelated changes or renders.
- Checked all four restore trees together against Git and the workspace. Saved 23 unique files in archive/corner/restore-leftovers. Removed the four restore trees including temporary caches and the byte-identical Part 15 delivery zip.
- Deleted 19,844 stills and related files, retaining the five linked Part 15 sequences in the benchmark notes (again, answer, faucet and two storm sheets) for the Part 15 archive.
- All 16 card hashes matched. Moved films 1–15 and series-state, copied film 16, and copied 16 cards. Part 9 used episodes/part9.
- Moved 212 paths including Parts 1–15, variants, studies and earlier systems. Only tactical films used ref/assets. Archived that folder and its symlink together with their relative layout. Updated the maps, episode pointers, release setting and rebuild of REPO_MAP.txt.
- Kept the listed shared assets and part5/lib, the Part 16 tree, car and evidence. Legacy kit scripts probe, blocking, blocking_trace, _coupe, _probe_cabin, anim_gate, gate and seat_margin refer to the earlier scene. The old texture scripts also refer to the retired tex tree.
- Part 16 has approval and verified master, and pack succeeded, but no old rebuild or delivery record. The original ratchet compared its candidate with Part 15, requiring the Part 15 evidence. Updated that path until Phase 5 can use films and benchmarks.
- Updated the release guard to recognize finished films after the Part 10 dry-run test exposed the old path. All baseline checks, all 175 tests and the regenerated code map pass. No unexpected tracked changes. Deleted 26,918,248,178 bytes in total (see moves/phase2-deleted.tsv).

## Phase 3

- Saved the ignored and tracked lists. Only this run had edited files. Read CURRENT.md and the live path references.
- Folded CURRENT into the project README, retired four shortcuts, archived two reference docs and renamed the whole project. Rewrote the root map, updated live paths and ignore rules. The temporary ratchet path follows the move.
- Preserved 427 project files and added 16 MP4s (565,589,281 bytes). All renames confirmed with -M20% for the rewritten README. Ignored and untracked paths unchanged apart from the films. Doctor, ratchet, fork, 175 tests, map and 53 links pass.
- Historical Markdown in benchmarks and the release notes is outside the live docs list. Left the test studies alone. The following test files retain old paths.

~~~
test/README.md
test/amber_atelier/analysis/inspect_glb.py
test/gpt_amberlift/research/extra.py
test/gpt_amberlift/review_1300/old/part12/PROMPT.md
test/gpt_amberlift/review_1300/preview.sh
test/gpt_amberlift/review_1300/samples.py
test/gpt_amberlift/review_1300/summarize.py
test/opus55_style/work/build_diner.py
test/opus55_style/work/probe/neckline_field.py
test/opus55_style/work/probe/probe_bnd.py
test/opus55_style/work/probe/probe_neck.py
test/opus55_style/work/probe/probe_shirt_top.py
test/opus55_style/work/probe/probe_sleeve.py
test/opus55_style/work/probe_cast.py
test/opus55_style/work/probe_face.py
test/opus55_style/work/probe_poses.py
test/v5_direct_720p/README.md
test/v5_direct_720p/lab/stage.py
test/v5_direct_720p/results/gate/G_09_px_vf13.json
test/v5_direct_720p/results/gate/H_05_v5.json
test/v5_direct_720p/results/gate/H_09_v4.json
test/v5_direct_720p/results/gate/I_02_v5.json
test/v5_direct_720p/results/gate/I_04_v4.json
test/v5_direct_720p/results/gate/M_as_v4.json
test/v5_direct_720p/results/gate/M_first_fast.json
test/v5_direct_720p/results/gate/N_13_v6one.json
test/v5_direct_720p/results/gate/a_fast.json
test/v5_direct_720p/results/gate/a_v4size.json
test/v5_direct_720p/results/gate/t6_smoke_v5.json
test/v5_direct_720p/results/gate/v5min_warm.json
test/v5_direct_720p/results/gate/v6_as_v5.json
test/v5_direct_720p/snapshot.py
test/v5_direct_720p/stage/part15/HANDOFF.md
test/v5_direct_720p/stage/part15/README.md
test/v5_direct_720p/v4/part15/HANDOFF.md
test/v5_direct_720p/v4/part15/README.md
test/v5_direct_720p/v5/part15/HANDOFF.md
test/v5_direct_720p/v5/part15/README.md
test/v5_direct_720p/v6/part15/HANDOFF.md
test/v5_direct_720p/v6/part15/README.md
~~~

## Phase 4

- Checked other work and tracked paths. Workspace ModernGL is 5.13.0.
- Checked the three production zips together. No unexpected unique files. Deleted only the enumerated Part 14–16 zips (moves/phase4-deleted.tsv).
- Moved the Part 5 bindings and superseded proposal and release notes into the archive. Kept historical evidence, benchmarks, tools/corner/PLAN.md and current templates. Existing runtimes and frozen episodes remain intact.
- Removed packaging, restore, sealing, per-episode dependencies, project inventories and full version copies from the new workflow. The fork now prepares four files. The approval records Git HEAD, and the card must contain that commit. Full candidate hash, engine drift, verification and the guide pause remain.
- Updated the live docs and regenerated the map. All 168 tests, doctor, ratchet, fork, links and map passed. Compared ignored files. Only newly archived data and logs changed.

## Phase 5

- Saved tracked and ignored lists and scanned live references. No concurrent changes.
- Moved the coupe and added the Part 17 card stub. Moved shared assets, including the unchanged voice cache, to library. Cast compared identical to Part 15.
- Deleted 4,559 Part 16 stills and the loose MP4 after verifying both copies and the Git blob. Bound the film, approval, checks, render and verification summary in part16.checks.json. Archived Part 16, scene, shared and src. Updated the checker, engine, kit, coupe, code map generator and ignore rules.
- Removed empty directories. Left audio/mix_part2.sh ignored in place because the list only authorized the Python mixer. Tools for the old street experiment still mention scene and src. The offline coupe baker reads the archived Part 16 modules with the shared cast.
- The CLI takes its episode number from the next card and reads released films from films/. Added tests of both fork layouts, source control, retained unrelated staging, failed commits, release records and candidate regressions. Future releases verify in place, commit the movie, card and checks, retire tracked sources and archive next/. Only generated stills and work are removed. Media assets survive.
- Updated planning, production and CLI docs. Rebuilt REPO_MAP.txt. Verified the coupe in an isolated copy, including contacts, renderer and 330 frames. The actual fork dry run found all five files. The real next/ still has only the card and coupe.
- All 173 tests passed. Doctor, Part 16 ratchet, code map and 54 links passed. No forbidden paths found. No tracking loss, including 29 coupe files and 29 textures. New project files are the two casts (24), Part 16 checks and the card. The edited coupe runner shows as a rename at -M20%. Ignored files match the moves. Preserved literal whitespace in the asset license and TSV fields.

## Phase 6

- Checked for changes and inventoried 1,534 files across the old voice tree and eight frozen directories. Found all local sources. Verified the Pocket TTS tarball against the official sums in the test directory.
- Previewed and moved all five launcher and listener paths. Removed the empty staging folders. No staged source was previously tracked.
- Copied the tools from the local sources, using offline uv with copy mode. Removed only the vendor launcher folder and temporary lock (352 bytes) after preview. All three SHA256SUMS manifests passed twice. Programs, models and voice files occupy 1,708,810,240 allocated bytes. Set owners and modes. The original installs and Goose dictation are unchanged.
- Marv and Gus keep jean and javert in Pocket TTS 3.3.0. Other speakers need a voice from the 42 English Phonon voices, via ptts 0.9.0. New keys include the engine and version. next/listen.py uses Parakeet v0.12.0 and next/checks/ for the candidate too. Rebuilt the map, wired doctor, set ignore and lint rules and updated the production and voice notes.
- Four offline voice tests passed. Decoded Part 16 in scratch using the supplied stand-ins. Dynamics passed at −15.1 and −25.99 dB. Exact matches were 13 of 17 lines. The whole transcript differed on date, laugh, last and campus as expected. The cache and all frozen inventories match byte for byte as lists of path, size and timestamp.
- Checked Git visibility for each launcher, setting, manifest, manual, binary and model directory. Only the expected generated and voice folders are ignored. The pre-existing comment lint issue is larger than the plan estimated. It flags 1,996 files, 1,988 in the untracked zonos3-mini build. None are Phase 6 files. Three old generate.sh scripts are visible to lint after the cache move. Left them alone.
- Doctor correctly reported all four speech tools, including Raea. All 177 tests passed, including the video and CLI suites. The Part 16 ratchet, preview fork, 63 links and code map passed.

## Phase 7

- Only changes from this run and the named car, test and Zonos work were present. Neither a Part 17 film nor its production scripts were present at the start of this phase.
- Repeated the full suite. All 105 CLI, 21 release, 33 video, 14 file tool and four voice tests passed. Doctor, the Part 16 ratchet, the five-file fork preview and the 3,812-token code map passed. Checked all 16 movies against their cards and Git blobs again. Their total size is 565,589,281 bytes.
- The final path search found no obsolete project paths in the ten live manuals. The fork reader translates old `build_part`, `media/cast_part` and `out/part` strings for archived episodes. Its tests model the old layout. The synthetic session fixture and `tools/corner/baseline-2026-12-14.json` quote historical log paths. The two benchmark Markdown notes, cards and historical guides retain their original paths by design. At that point Raea remained in the doctor, kit, car and installation settings pending Phase 8.
- Indexed all archive folders, including the tactical assets link, and added the plan, report and archive guide to the root README. All 66 links in the live manuals resolve. With the archive guide the count is 95.
- Prepared two optional lists. Each name is relative to `/workspace`. Checked every entry against the disk and confirmed the lists contain only untracked files. Neither list has been run.
- At the end of Phase 7 the Part 17 gate was still closed. The Part 17 MP4 had yet to be committed. `corner verify 17` returned `RESULT fail` at the first video check because `next/run` has not been forked yet. Its logs are ignored under `next/checks/cli/`. The production scripts belong to the Part 17 session. Left the plan at the workspace root and marked Phase 8 waiting.
- Verified that `main` contains `cleanup-before-part-16` and removed that branch with Git's merged-branch check. Its former tip `616a478` remains in history. Left all other branches in place.
- The car study and white mesh, the edits in `test/README.md`, the three voice study folders and `tools/zonos3-mini/` are still outside these commits. The third-party skill checkout and symlinks are unchanged.

## Disk use

The allocated size of `/workspace` measured by `du -sB1 .` fell from 96,490,258,432 to 60,359,831,552 bytes before the final metadata commit. This freed **36.13 GB (33.65 GiB) net**. The deleted files total 38,287,326,692 bytes by file length. New local speech software, Git objects and file allocation account for the difference between the two measures. Git now occupies about 1.10 GB. Keep a separate backup of this disk, including the archive and ignored assets.

| Phase | Deleted | Files | Bytes |
|---|---|---:|---:|
| 2 | Four temporary restore trees after saving their unique contents | 50,360 | 10,976,435,533 |
| 2 | Duplicate Part 15 delivery ZIP | 1 | 1,497,962,481 |
| 2 | Output stills and the stills folder | 19,844 | 14,443,850,164 |
| 4 | Part 14, 15 and 16 production ZIPs | 3 | 8,556,861,632 |
| 5 | Part 16 stills | 4,559 | 2,776,748,166 |
| 5 | Redundant loose Part 16 MP4 | 1 | 35,468,364 |
| 6 | Generated vendor entry point and lock | 2 | 352 |

The [move logs](moves/) record the full paths. Files that left Git for the archive remain on disk. Phase 3 also removed the redundant CURRENT page and four navigation symlinks from the live tree. Git retains them.

### Further savings available

| Inventory | Files | Bytes | Scope |
|---|---:|---:|---|
| [Optional WAVs](corner/optional-delete-wav.txt) | 1,159 | 6,784,352,920 | Stems, premixes, auditions and archived takes for released episodes |
| [Optional MP4s](corner/optional-delete-mp4.txt) | 433 | 3,840,360,745 | Candidates, earlier versions, silent drafts, workprints and review clips |

Together these account for 10.62 GB. The video estimate is lower than the original plan because the list excludes delivery masters, alternate masters and source references. It includes the working reviews of alternate cuts. The WAV list excludes final mixes, original reference sounds, runtime fixtures and the shared voice cache. Both lists exclude frozen copies. Deleting these files later would remove some evidence and source material for reproducing earlier cuts.

## Phase 8 · Retire Raea

- Resumed after Part 17, *Four Stars*, shipped in commit `1005eef`. Git holds the MP4, card and checks. The release ratchet verified 1,577 frames, 26 shots, 19 lines, −15 LUFS and zero samples of lag. The production directory is now in the Part 17 archive. No active episode or concurrent changes were found. The earlier uncommitted car and speech studies are untouched.
- Searched all listed active paths, including ignored and hidden files. After shipment there is no live next directory to search. Parsed imports and checked dynamic references in all 124 remaining Python files. No live module imports the six old kit scripts. The only other references to their filenames are documentation and one printed diagnostic. Workspace Blender reports 5.3.1.
- Saved the tracking and ignore inventories. The distribution had no tracked files. Previewed and moved the distribution and lock into `archive/tools-unused/` and all six scripts into `archive/corner/early/kit/`. Verified all 2,377 ordinary files in the distribution by SHA-256 and checked the seven archived tracked files against their Git blobs. The two internal links still resolve within the distribution.
- Removed the old doctor entry, config and fixture keys, ignore and lint entries, and the 66 bundled skills from the directory of tools. Its count now matches the remaining 174 skills across seven tools. Updated references to the retired kit scripts. Compared the affected Python syntax trees to confirm that only documentation and the diagnostic path changed.
- Set `corner/car/build_car.sh` to use `/workspace/tools/blender/current/blender` by default, keeping the `BLENDER_EXE` override. Ran the build in a temporary project. Blender 5.3.1 produced all four GLBs with the same node and mesh counts as the originals. Its warning about `Material.use_nodes` concerns Blender 6.0. No car models in the project changed.
- Kept the archive, old voice recordings, frozen builds, research, films and history intact. No files were deleted in this phase. The distribution still uses 1,335,353,344 allocated bytes on the same disk.
- Left both external directories intact. The old Blender install in `/root/.raea/` uses 1,271,508,992 bytes and the model downloads in `/root/.cache/raea-feed/` use 883,679,232 bytes. Both are safe to delete for this workspace. A future legacy run may need to download the assets again.
- Previewed and moved the plan to `archive/FLATTEN_PLAN.md` and updated the root README. Shipping Part 17 had left the generated code map stale and two links pointing into the retired production directory. Regenerated the map, changed the temporary paths in the project README to plain text and checked the Part 18 setup preview against the Part 17 archive. It found all five source files. No new episode was created.
- After the moves, the live search and workspace root listing contained no Raea references. Doctor reported Blender 5.3.1, Pocket TTS 3.3.0, Phonon via ptts 0.9.0 and Parakeet v0.12.0. All 177 tests passed (105 CLI, 21 release, 33 video, 14 tool and four voice tests). The ratchet verified Part 17 again, the code map passed and all 103 links across the live guides and archive documentation resolved.
- A temporary limit on concurrent threads interrupted a Git status check. Repeated it with a single Git index thread and ran the suites in sequence. The seven archived tracked originals, the plan move and the edits are isolated from the existing unrelated work. Previewed the engine-only restoration without moving anything back.

### Restoring legacy voices

Earlier episodes require the old engine to generate new takes and run their listening checks. To restore that engine alone, move `archive/tools-unused/raea-dist/` back to `tools/raea-dist/`. From `/workspace` use the following preview, then repeat the last command without `--dry-run` to restore. Keep the distribution out of Git.

~~~sh
printf 'archive/tools-unused/raea-dist\ttools/raea-dist\n' > /tmp/restore-raea.tsv
python3 -B tools/move.py /tmp/restore-raea.tsv --log restore-raea --dry-run
~~~

Use the full Phase 8 undo below instead if you also want the original scripts, lock, settings, documentation and plan location. A partial restore would occupy a destination needed for a full undo.

### Planning the next episode

Begin with [PLAN_NEXT.md](../corner/PLAN_NEXT.md) and the [Part 17 card](../corner/films/part17.md). After the interview the prompt goes to `corner/next/PROMPT.md`. The active engine uses Pocket TTS for Marv and Gus, Phonon for every other speaker and Parakeet for listening. Claire, Nell and Destiny will need new Phonon voices if they return.

## Commits

This is `git log --oneline flatten-start..` immediately before the final commit. The final commit is tagged `flatten-8`. The four commits between `flatten-7` and Phase 8 are the Part 17 production and release history.

~~~
1005eef Release The Corner Part 17
33de4e7 Record Four Stars in the episode and series guides and advance planning to Part 18
176757b Keep the unvoiced onset of Four and match the opening mouth shapes
ee1d062 Stage Four Stars, The Corner Part 17, for candidate review
90d7c64 Phase 7: Check the flattened workspace and write its report
85b6953 Phase 6: Speak with Pocket TTS and Phonon and listen with Parakeet, from tools in the workspace
eeafb17 Phase 5: Give the episode in production one folder and the shared assets another
e65095f Phase 4: Drop the production zip, frozen copies, per-episode runtime and project hash lists
1c758f0 Phase 3: Move The Corner to /workspace/corner and keep the finished films in git
fdc4eff Phase 2: Delete duplicate copies and old stills, gather the finished films and archive released episodes and earlier systems
2217373 Add the flatten plan with tools that move files reversibly, find unique files and check links
616a478 Record the Part 16 release
a71a7cb Add the Part 17 pink coupe groundwork
~~~

## Undo

Work from `/workspace`. Follow the [Undo section](FLATTEN_PLAN.md#undo) in reverse phase order. Save any new work first.

To undo Phase 8, preview `python3 -B tools/move.py --undo archive/moves/phase8.tsv --commit flatten-8 --dry-run`. Check the listed paths, repeat without `--dry-run`, then review and commit the staged undo. This restores the plan at the workspace root. The final report remains accessible with `git show flatten-8:archive/FLATTEN_REPORT.md`.

Phase 7 uses `git revert flatten-7`. To recreate the old branch name if needed, use `git branch cleanup-before-part-16 616a478`. Before reversing Phase 6, use the exact list in the plan to remove the copied programs and models. Keep the original local sources.

For each phase from 6 down to 2, substitute its number for N. Preview `python3 -B tools/move.py --undo archive/moves/phaseN.tsv --commit flatten-N --dry-run`, check the paths, run the same command without `--dry-run`, and commit the undo. Phase 1 saved existing work. No undo can restore the deleted untracked files. The report remains accessible with `git show flatten-7:archive/FLATTEN_REPORT.md`.

## Additional historical test paths

The Phase 3 list names the 40 test files that still mention the old project root or uppercase shortcut. The final search also found 536 other test files with earlier episode output, cast or build names. This includes saved logs and copied test worlds. No file in `test/` was changed.

<details>
<summary>Files matching the additional patterns</summary>

~~~
test/copperline/engine/play.py
test/gpt_amberlift/review_1300/ADAPTER.md
test/gpt_amberlift/review_1300/README.md
test/gpt_amberlift/review_1300/adapter_full.log
test/gpt_amberlift/review_1300/control_repeat.log
test/gpt_amberlift/review_1300/control_repeat.py
test/gpt_amberlift/review_1300/inspect_movies.py
test/gpt_amberlift/review_1300/measure.py
test/gpt_amberlift/review_1300/old.py
test/gpt_amberlift/review_1300/old/kit/part2_verify.py
test/gpt_amberlift/review_1300/old/media/part8/README.md
test/gpt_amberlift/review_1300/old/part12/EPISODE.md
test/gpt_amberlift/review_1300/old/part12/attack.py
test/gpt_amberlift/review_1300/old/part12/audition.py
test/gpt_amberlift/review_1300/old/part12/captions_check.py
test/gpt_amberlift/review_1300/old/part12/checkboth
test/gpt_amberlift/review_1300/old/part12/cut.py
test/gpt_amberlift/review_1300/old/part12/edit.py
test/gpt_amberlift/review_1300/old/part12/exhaustive.py
test/gpt_amberlift/review_1300/old/part12/export.py
test/gpt_amberlift/review_1300/old/part12/eye_review.py
test/gpt_amberlift/review_1300/old/part12/frozen/release/cornerrelease/config.py
test/gpt_amberlift/review_1300/old/part12/frozen/release/cornerrelease/paths.py
test/gpt_amberlift/review_1300/old/part12/frozen/release/cornerrelease/selection.py
test/gpt_amberlift/review_1300/old/part12/frozen/release/cornerrelease/steps.py
test/gpt_amberlift/review_1300/old/part12/gaps.py
test/gpt_amberlift/review_1300/old/part12/gates.py
test/gpt_amberlift/review_1300/old/part12/inspect_edit.py
test/gpt_amberlift/review_1300/old/part12/opening.py
test/gpt_amberlift/review_1300/old/part12/performance_review.py
test/gpt_amberlift/review_1300/old/part12/plates.py
test/gpt_amberlift/review_1300/old/part12/play.py
test/gpt_amberlift/review_1300/old/part12/prepare.py
test/gpt_amberlift/review_1300/old/part12/preserve.sh
test/gpt_amberlift/review_1300/old/part12/previz.py
test/gpt_amberlift/review_1300/old/part12/print.py
test/gpt_amberlift/review_1300/old/part12/proofs.py
test/gpt_amberlift/review_1300/old/part12/release.toml
test/gpt_amberlift/review_1300/old/part12/run
test/gpt_amberlift/review_1300/old/part12/sightlines.py
test/gpt_amberlift/review_1300/old/part12/storage.py
test/gpt_amberlift/review_1300/old/part12/study.py
test/gpt_amberlift/review_1300/old/part12/validate_assets.py
test/gpt_amberlift/review_1300/old/part12/words.py
test/gpt_amberlift/review_1300/p12full.log
test/gpt_amberlift/review_1300/paired/print_test.py
test/gpt_amberlift/review_1300/peek.py
test/gpt_amberlift/review_1300/pilot/print_test.py
test/gpt_amberlift/review_1300/timing.jsonl
test/gpt_amberlift/review_1300/write_report.py
test/phonon_tts/marv/index.html
test/v5_direct_720p/lab/live5.py
test/v5_direct_720p/lab/passes.py
test/v5_direct_720p/lab/passes_compare.py
test/v5_direct_720p/lab/quality.py
test/v5_direct_720p/lab/review.sh
test/v5_direct_720p/lab/review6.sh
test/v5_direct_720p/lab/review7.sh
test/v5_direct_720p/lab/series.py
test/v5_direct_720p/lab/series6.py
test/v5_direct_720p/lab/sheets.py
test/v5_direct_720p/lab/ten.py
test/v5_direct_720p/manifest/v4_inputs.sha256
test/v5_direct_720p/results/gate/A_01_v5.log
test/v5_direct_720p/results/gate/A_02_v5.log
test/v5_direct_720p/results/gate/A_03_v5.log
test/v5_direct_720p/results/gate/B_01_v4.json
test/v5_direct_720p/results/gate/B_01_v4.log
test/v5_direct_720p/results/gate/B_02_v4.json
test/v5_direct_720p/results/gate/B_02_v4.log
test/v5_direct_720p/results/gate/B_03_v5.log
test/v5_direct_720p/results/gate/B_04_v5min.log
test/v5_direct_720p/results/gate/B_05_v5min.log
test/v5_direct_720p/results/gate/B_06_v4.json
test/v5_direct_720p/results/gate/B_06_v4.log
test/v5_direct_720p/results/gate/B_07_v5.log
test/v5_direct_720p/results/gate/B_08_v5.log
test/v5_direct_720p/results/gate/B_09_v5min.log
test/v5_direct_720p/results/gate/B_10_v4.json
test/v5_direct_720p/results/gate/B_10_v4.log
test/v5_direct_720p/results/gate/B_11_v4.json
test/v5_direct_720p/results/gate/B_11_v4.log
test/v5_direct_720p/results/gate/B_12_v5min.log
test/v5_direct_720p/results/gate/B_13_v5.log
test/v5_direct_720p/results/gate/B_14_v5.log
test/v5_direct_720p/results/gate/B_15_v4.json
test/v5_direct_720p/results/gate/B_15_v4.log
test/v5_direct_720p/results/gate/B_16_v5min.log
test/v5_direct_720p/results/gate/B_17_v5min.log
test/v5_direct_720p/results/gate/B_18_v5.log
test/v5_direct_720p/results/gate/B_19_v4.json
test/v5_direct_720p/results/gate/B_19_v4.log
test/v5_direct_720p/results/gate/C_01_v5.log
test/v5_direct_720p/results/gate/C_02_v4.json
test/v5_direct_720p/results/gate/C_02_v4.log
test/v5_direct_720p/results/gate/C_03_v4.json
test/v5_direct_720p/results/gate/C_03_v4.log
test/v5_direct_720p/results/gate/C_04_v5.log
test/v5_direct_720p/results/gate/C_05_v5.log
test/v5_direct_720p/results/gate/C_06_v4.json
test/v5_direct_720p/results/gate/C_06_v4.log
test/v5_direct_720p/results/gate/D1_01_v5.log
test/v5_direct_720p/results/gate/D1_02_v5.log
test/v5_direct_720p/results/gate/E_01_v5.log
test/v5_direct_720p/results/gate/E_02_px.log
test/v5_direct_720p/results/gate/E_03_vf.log
test/v5_direct_720p/results/gate/E_04_sf.log
test/v5_direct_720p/results/gate/E_05_px_vf.log
test/v5_direct_720p/results/gate/E_06_px_sf.log
test/v5_direct_720p/results/gate/E_07_px_sf.log
test/v5_direct_720p/results/gate/E_08_px_vf.log
test/v5_direct_720p/results/gate/E_09_sf.log
test/v5_direct_720p/results/gate/E_10_vf.log
test/v5_direct_720p/results/gate/E_11_px.log
test/v5_direct_720p/results/gate/E_12_v5.log
test/v5_direct_720p/results/gate/E_13_vf.log
test/v5_direct_720p/results/gate/E_14_px_sf.log
test/v5_direct_720p/results/gate/E_15_v5.log
test/v5_direct_720p/results/gate/E_16_px_vf.log
test/v5_direct_720p/results/gate/E_17_px.log
test/v5_direct_720p/results/gate/E_18_sf.log
test/v5_direct_720p/results/gate/F_01_v5.log
test/v5_direct_720p/results/gate/F_02_px_sf.log
test/v5_direct_720p/results/gate/F_03_px_vf.log
test/v5_direct_720p/results/gate/F_04_sf.log
test/v5_direct_720p/results/gate/F_05_vf.log
test/v5_direct_720p/results/gate/F_06_px.log
test/v5_direct_720p/results/gate/F_07_px.log
test/v5_direct_720p/results/gate/F_08_v5.log
test/v5_direct_720p/results/gate/F_09_vf.log
test/v5_direct_720p/results/gate/F_10_sf.log
test/v5_direct_720p/results/gate/F_11_px_vf.log
test/v5_direct_720p/results/gate/F_12_px_sf.log
test/v5_direct_720p/results/gate/F_13_sf.log
test/v5_direct_720p/results/gate/F_14_px_vf.log
test/v5_direct_720p/results/gate/F_15_v5.log
test/v5_direct_720p/results/gate/F_16_px_sf.log
test/v5_direct_720p/results/gate/F_17_px.log
test/v5_direct_720p/results/gate/F_18_vf.log
test/v5_direct_720p/results/gate/G_01_v5.log
test/v5_direct_720p/results/gate/G_02_px_vf13.log
test/v5_direct_720p/results/gate/G_03_vf13.log
test/v5_direct_720p/results/gate/G_04_px_vf13.log
test/v5_direct_720p/results/gate/G_05_v5.log
test/v5_direct_720p/results/gate/G_06_vf13.log
test/v5_direct_720p/results/gate/G_07_v5.log
test/v5_direct_720p/results/gate/G_08_vf13.log
test/v5_direct_720p/results/gate/G_09_px_vf13_r2.log
test/v5_direct_720p/results/gate/H_01_v4.json
test/v5_direct_720p/results/gate/H_01_v4.log
test/v5_direct_720p/results/gate/H_02_v5.log
test/v5_direct_720p/results/gate/H_03_v6.log
test/v5_direct_720p/results/gate/H_04_v6.log
test/v5_direct_720p/results/gate/H_05_v5_r2.log
test/v5_direct_720p/results/gate/H_06_v4.json
test/v5_direct_720p/results/gate/H_06_v4.log
test/v5_direct_720p/results/gate/H_07_v5.log
test/v5_direct_720p/results/gate/H_08_v6.log
test/v5_direct_720p/results/gate/H_09_v4_r2.json
test/v5_direct_720p/results/gate/H_09_v4_r2.log
test/v5_direct_720p/results/gate/H_10_v4.json
test/v5_direct_720p/results/gate/H_10_v4.log
test/v5_direct_720p/results/gate/H_11_v6.log
test/v5_direct_720p/results/gate/H_12_v5.log
test/v5_direct_720p/results/gate/H_13_v6.log
test/v5_direct_720p/results/gate/H_14_v4.json
test/v5_direct_720p/results/gate/H_14_v4.log
test/v5_direct_720p/results/gate/H_15_v5.log
test/v5_direct_720p/results/gate/I_01_v6.log
test/v5_direct_720p/results/gate/I_02_v5_r2.log
test/v5_direct_720p/results/gate/I_03_v4.json
test/v5_direct_720p/results/gate/I_03_v4.log
test/v5_direct_720p/results/gate/I_04_v4_r2.json
test/v5_direct_720p/results/gate/I_04_v4_r2.log
test/v5_direct_720p/results/gate/I_05_v5.log
test/v5_direct_720p/results/gate/I_06_v6.log
test/v5_direct_720p/results/gate/I_07_v6.log
test/v5_direct_720p/results/gate/I_08_v5.log
test/v5_direct_720p/results/gate/J_frames_v4.log
test/v5_direct_720p/results/gate/J_frames_v5.log
test/v5_direct_720p/results/gate/J_frames_v6.log
test/v5_direct_720p/results/gate/L_frames_v6.log
test/v5_direct_720p/results/gate/M_as_v4_r2.log
test/v5_direct_720p/results/gate/M_as_v5.log
test/v5_direct_720p/results/gate/M_first_build.log
test/v5_direct_720p/results/gate/M_first_fast_r2.log
test/v5_direct_720p/results/gate/M_preset_only.log
test/v5_direct_720p/results/gate/M_v6_again.log
test/v5_direct_720p/results/gate/M_v6_new.log
test/v5_direct_720p/results/gate/M_v6_new_fast.log
test/v5_direct_720p/results/gate/N_01_v4.json
test/v5_direct_720p/results/gate/N_01_v4.log
test/v5_direct_720p/results/gate/N_02_v5.log
test/v5_direct_720p/results/gate/N_03_v6one.log
test/v5_direct_720p/results/gate/N_04_v6.log
test/v5_direct_720p/results/gate/N_05_v6.log
test/v5_direct_720p/results/gate/N_06_v6one.log
test/v5_direct_720p/results/gate/N_07_v5.log
test/v5_direct_720p/results/gate/N_08_v4.json
test/v5_direct_720p/results/gate/N_08_v4.log
test/v5_direct_720p/results/gate/N_09_v5.log
test/v5_direct_720p/results/gate/N_10_v6.log
test/v5_direct_720p/results/gate/N_11_v4.json
test/v5_direct_720p/results/gate/N_11_v4.log
test/v5_direct_720p/results/gate/N_12_v6one.log
test/v5_direct_720p/results/gate/N_13_v6one_r2.log
test/v5_direct_720p/results/gate/N_14_v4.json
test/v5_direct_720p/results/gate/N_14_v4.log
test/v5_direct_720p/results/gate/N_15_v6.log
test/v5_direct_720p/results/gate/N_16_v5.log
test/v5_direct_720p/results/gate/N_17_v4.json
test/v5_direct_720p/results/gate/N_17_v4.log
test/v5_direct_720p/results/gate/N_18_v6.log
test/v5_direct_720p/results/gate/N_19_v5.log
test/v5_direct_720p/results/gate/N_20_v6one.log
test/v5_direct_720p/results/gate/P_01_v4.json
test/v5_direct_720p/results/gate/P_01_v4.log
test/v5_direct_720p/results/gate/P_02_v5.log
test/v5_direct_720p/results/gate/P_03_v6.log
test/v5_direct_720p/results/gate/P_04_v6one.log
test/v5_direct_720p/results/gate/P_05_v6one.log
test/v5_direct_720p/results/gate/P_06_v6.log
test/v5_direct_720p/results/gate/P_07_v5.log
test/v5_direct_720p/results/gate/P_08_v4.json
test/v5_direct_720p/results/gate/P_08_v4.log
test/v5_direct_720p/results/gate/P_09_v5.log
test/v5_direct_720p/results/gate/P_10_v4.json
test/v5_direct_720p/results/gate/P_10_v4.log
test/v5_direct_720p/results/gate/P_11_v6one.log
test/v5_direct_720p/results/gate/P_12_v6.log
test/v5_direct_720p/results/gate/W_v6_passes.json
test/v5_direct_720p/results/gate/a_fast_r2.log
test/v5_direct_720p/results/gate/a_min.log
test/v5_direct_720p/results/gate/a_v4size_r2.log
test/v5_direct_720p/results/gate/enc_1.json
test/v5_direct_720p/results/gate/enc_2.json
test/v5_direct_720p/results/gate/moved4.json
test/v5_direct_720p/results/gate/moved4.log
test/v5_direct_720p/results/gate/moved5.log
test/v5_direct_720p/results/gate/st4.log
test/v5_direct_720p/results/gate/st5.log
test/v5_direct_720p/results/gate/t6_smoke_all.log
test/v5_direct_720p/results/gate/t6_smoke_v5_r2.log
test/v5_direct_720p/results/gate/v4_warm.json
test/v5_direct_720p/results/gate/v4_warm.log
test/v5_direct_720p/results/gate/v5min_warm2.log
test/v5_direct_720p/results/gate/v6_as_v4.log
test/v5_direct_720p/results/gate/v6_as_v5_r2.log
test/v5_direct_720p/results/gate/v6_first.log
test/v5_direct_720p/results/gate/v6_preset_only.log
test/v5_direct_720p/results/gate/v6_shading_only.log
test/v5_direct_720p/results/gate/w6_frames.json
test/v5_direct_720p/results/gate/w_ce_1.json
test/v5_direct_720p/results/gate/w_ce_2.json
test/v5_direct_720p/results/gate/w_px_1.json
test/v5_direct_720p/results/gate/w_px_2.json
test/v5_direct_720p/results/gate/w_px_3.json
test/v5_direct_720p/results/gate/w_t18_1.json
test/v5_direct_720p/results/quality_v6.json
test/v5_direct_720p/results/quality_v6_first_build.json
test/v5_direct_720p/results/shimmer_frames.json
test/v5_direct_720p/stage/build_part15.sh
test/v5_direct_720p/stage/out/part15/early/checks/checks.json
test/v5_direct_720p/stage/out/part15/early/checks/streams.json
test/v5_direct_720p/stage/out/part15/early/inputs/build_part15.sh
test/v5_direct_720p/stage/out/part15/early/inputs/part15/benchmark.py
test/v5_direct_720p/stage/out/part15/early/inputs/part15/characters/bones.py
test/v5_direct_720p/stage/out/part15/early/inputs/part15/characters/gus.py
test/v5_direct_720p/stage/out/part15/early/inputs/part15/characters/map_cache.py
test/v5_direct_720p/stage/out/part15/early/inputs/part15/ferry_proof.py
test/v5_direct_720p/stage/out/part15/early/inputs/part15/ferry_reference.py
test/v5_direct_720p/stage/out/part15/early/inputs/part15/figure_reference.py
test/v5_direct_720p/stage/out/part15/early/inputs/part15/legacy_frames.py
test/v5_direct_720p/stage/out/part15/early/inputs/part15/preflight.py
test/v5_direct_720p/stage/out/part15/early/inputs/part15/readings.py
test/v5_direct_720p/stage/out/part15/early/inputs/part15/release.toml
test/v5_direct_720p/stage/out/part15/early/inputs/part15/run
test/v5_direct_720p/stage/out/part15/early/inputs/part15/sculpt.py
test/v5_direct_720p/stage/out/part15/early/inputs/part15/storage.py
test/v5_direct_720p/stage/out/part15/early/inputs/part15/table_render.py
test/v5_direct_720p/stage/out/part15/early/inputs/part15/test_figure.py
test/v5_direct_720p/stage/out/part15/early/inputs/part15/test_preflight.py
test/v5_direct_720p/stage/out/part15/early/inputs/part15/validate_assets.py
test/v5_direct_720p/stage/out/part15/early/render.json
test/v5_direct_720p/stage/out/part15/look/checks/checks.json
test/v5_direct_720p/stage/out/part15/look/checks/streams.json
test/v5_direct_720p/stage/out/part15/look/render.json
test/v5_direct_720p/stage/out/part15/look_first/render.json
test/v5_direct_720p/stage/out/part15/verification/speed/reference/result.json
test/v5_direct_720p/stage/out/part15/verification/speed/reference_720/render.json
test/v5_direct_720p/stage/out/part15/verification/speed/reference_720/result.json
test/v5_direct_720p/stage/out/part15/verification/speed/wire_audit/render.json
test/v5_direct_720p/stage/out/part15/verification/speed/wire_audit/result.json
test/v5_direct_720p/stage/out/part15/verification/speed/wire_ten/render.json
test/v5_direct_720p/stage/out/part15/verification/speed/wire_ten/result.json
test/v5_direct_720p/stage/out/part15/verification/speed/wire_ten_audit/render.json
test/v5_direct_720p/stage/out/part15/verification/speed/wire_ten_audit/result.json
test/v5_direct_720p/stage/out/part15/verification/speed/wire_timed/render.json
test/v5_direct_720p/stage/out/part15/verification/speed/wire_timed/result.json
test/v5_direct_720p/stage/out/part15/verification/speed3/wire_direct_ten/result.json
test/v5_direct_720p/stage/part15/benchmark.py
test/v5_direct_720p/stage/part15/characters/bones.py
test/v5_direct_720p/stage/part15/characters/gus.py
test/v5_direct_720p/stage/part15/characters/map_cache.py
test/v5_direct_720p/stage/part15/ferry_proof.py
test/v5_direct_720p/stage/part15/ferry_reference.py
test/v5_direct_720p/stage/part15/figure_reference.py
test/v5_direct_720p/stage/part15/legacy_frames.py
test/v5_direct_720p/stage/part15/preflight.py
test/v5_direct_720p/stage/part15/preserve.sh
test/v5_direct_720p/stage/part15/readings.py
test/v5_direct_720p/stage/part15/release.toml
test/v5_direct_720p/stage/part15/run
test/v5_direct_720p/stage/part15/sculpt.py
test/v5_direct_720p/stage/part15/storage.py
test/v5_direct_720p/stage/part15/table_render.py
test/v5_direct_720p/stage/part15/test_figure.py
test/v5_direct_720p/stage/part15/test_preflight.py
test/v5_direct_720p/stage/part15/validate_assets.py
test/v5_direct_720p/v4/build_part15.sh
test/v5_direct_720p/v4/out/part15/look/render.json
test/v5_direct_720p/v4/out/part15/verification/speed/reference/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/B_01_v4/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/B_02_v4/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/B_06_v4/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/B_10_v4/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/B_11_v4/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/B_15_v4/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/B_19_v4/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/C_02_v4/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/C_03_v4/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/C_06_v4/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/H_01_v4/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/H_06_v4/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/H_09_v4_r2/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/H_10_v4/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/H_14_v4/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/I_03_v4/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/I_04_v4_r2/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/N_01_v4/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/N_08_v4/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/N_11_v4/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/N_14_v4/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/N_17_v4/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/P_01_v4/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/P_08_v4/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/P_10_v4/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/moved4/result.json
test/v5_direct_720p/v4/out/part15/verification/speed3/warm/result.json
test/v5_direct_720p/v4/part15/characters/bones.py
test/v5_direct_720p/v4/part15/characters/gus.py
test/v5_direct_720p/v4/part15/characters/map_cache.py
test/v5_direct_720p/v4/part15/ferry_proof.py
test/v5_direct_720p/v4/part15/ferry_reference.py
test/v5_direct_720p/v4/part15/figure_reference.py
test/v5_direct_720p/v4/part15/legacy_frames.py
test/v5_direct_720p/v4/part15/preflight.py
test/v5_direct_720p/v4/part15/preserve.sh
test/v5_direct_720p/v4/part15/readings.py
test/v5_direct_720p/v4/part15/release.toml
test/v5_direct_720p/v4/part15/run
test/v5_direct_720p/v4/part15/sculpt.py
test/v5_direct_720p/v4/part15/storage.py
test/v5_direct_720p/v4/part15/table_render.py
test/v5_direct_720p/v4/part15/test_figure.py
test/v5_direct_720p/v4/part15/test_preflight.py
test/v5_direct_720p/v4/part15/validate_assets.py
test/v5_direct_720p/v5/build_part15.sh
test/v5_direct_720p/v5/out/part15/look/render.json
test/v5_direct_720p/v5/out/part15/verification/speed/reference/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/A_01_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/A_02_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/A_03_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/B_03_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/B_04_v5min/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/B_05_v5min/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/B_07_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/B_08_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/B_09_v5min/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/B_12_v5min/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/B_13_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/B_14_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/B_16_v5min/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/B_17_v5min/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/B_18_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/C_01_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/C_04_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/C_05_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/D1_01_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/D1_02_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/E_01_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/E_02_px/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/E_03_vf/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/E_04_sf/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/E_05_px_vf/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/E_06_px_sf/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/E_07_px_sf/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/E_08_px_vf/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/E_09_sf/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/E_10_vf/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/E_11_px/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/E_12_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/E_13_vf/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/E_14_px_sf/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/E_15_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/E_16_px_vf/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/E_17_px/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/E_18_sf/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/F_01_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/F_02_px_sf/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/F_03_px_vf/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/F_04_sf/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/F_05_vf/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/F_06_px/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/F_07_px/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/F_08_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/F_09_vf/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/F_10_sf/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/F_11_px_vf/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/F_12_px_sf/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/F_13_sf/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/F_14_px_vf/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/F_15_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/F_16_px_sf/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/F_17_px/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/F_18_vf/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/G_01_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/G_02_px_vf13/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/G_03_vf13/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/G_04_px_vf13/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/G_05_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/G_06_vf13/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/G_07_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/G_08_vf13/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/G_09_px_vf13_r2/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/H_02_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/H_05_v5_r2/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/H_07_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/H_12_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/H_15_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/I_02_v5_r2/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/I_05_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/I_08_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/N_02_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/N_07_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/N_09_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/N_16_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/N_19_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/P_02_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/P_07_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/P_09_v5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/a_fast_r2/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/a_min/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/a_v4size_r2/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/enc_1/encoders.json
test/v5_direct_720p/v5/out/part15/verification/v5/enc_2/encoders.json
test/v5_direct_720p/v5/out/part15/verification/v5/min_warm/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/moved5/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/t6_smoke_all/result.json
test/v5_direct_720p/v5/out/part15/verification/v5/t6_smoke_v5_r2/result.json
test/v5_direct_720p/v5/part15/characters/bones.py
test/v5_direct_720p/v5/part15/characters/gus.py
test/v5_direct_720p/v5/part15/characters/map_cache.py
test/v5_direct_720p/v5/part15/ferry_proof.py
test/v5_direct_720p/v5/part15/ferry_reference.py
test/v5_direct_720p/v5/part15/figure_reference.py
test/v5_direct_720p/v5/part15/legacy_frames.py
test/v5_direct_720p/v5/part15/preflight.py
test/v5_direct_720p/v5/part15/preserve.sh
test/v5_direct_720p/v5/part15/readings.py
test/v5_direct_720p/v5/part15/release.toml
test/v5_direct_720p/v5/part15/run
test/v5_direct_720p/v5/part15/sculpt.py
test/v5_direct_720p/v5/part15/storage.py
test/v5_direct_720p/v5/part15/table_render.py
test/v5_direct_720p/v5/part15/test_figure.py
test/v5_direct_720p/v5/part15/test_preflight.py
test/v5_direct_720p/v5/part15/validate_assets.py
test/v5_direct_720p/v6/build_part15.sh
test/v5_direct_720p/v6/out/part15/look/render.json
test/v5_direct_720p/v6/out/part15/verification/speed/reference/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/H_03_v6/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/H_04_v6/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/H_08_v6/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/H_11_v6/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/H_13_v6/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/I_01_v6/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/I_06_v6/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/I_07_v6/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/M_as_v4_r2/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/M_as_v5/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/M_first_build/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/M_first_fast_r2/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/M_preset_only/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/M_v6_again/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/M_v6_new/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/M_v6_new_fast/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/N_03_v6one/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/N_04_v6/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/N_05_v6/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/N_06_v6one/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/N_10_v6/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/N_12_v6one/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/N_13_v6one_r2/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/N_15_v6/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/N_18_v6/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/N_20_v6one/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/P_03_v6/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/P_04_v6one/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/P_05_v6one/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/P_06_v6/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/P_11_v6one/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/P_12_v6/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/v6_as_v4/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/v6_as_v5_r2/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/v6_first/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/v6_preset_only/result.json
test/v5_direct_720p/v6/out/part15/verification/v6/v6_shading_only/result.json
test/v5_direct_720p/v6/part15/characters/bones.py
test/v5_direct_720p/v6/part15/characters/gus.py
test/v5_direct_720p/v6/part15/characters/map_cache.py
test/v5_direct_720p/v6/part15/ferry_proof.py
test/v5_direct_720p/v6/part15/ferry_reference.py
test/v5_direct_720p/v6/part15/figure_reference.py
test/v5_direct_720p/v6/part15/legacy_frames.py
test/v5_direct_720p/v6/part15/preflight.py
test/v5_direct_720p/v6/part15/preserve.sh
test/v5_direct_720p/v6/part15/readings.py
test/v5_direct_720p/v6/part15/release.toml
test/v5_direct_720p/v6/part15/run
test/v5_direct_720p/v6/part15/sculpt.py
test/v5_direct_720p/v6/part15/storage.py
test/v5_direct_720p/v6/part15/table_render.py
test/v5_direct_720p/v6/part15/test_figure.py
test/v5_direct_720p/v6/part15/test_preflight.py
test/v5_direct_720p/v6/part15/validate_assets.py
~~~

</details>

## Questions

- Should `corner/audio/mix_part2.sh` move beside the archived Part 2 mixer? This historical wrapper is the only file left in that directory. The plan named only the Python mixer for the move.
