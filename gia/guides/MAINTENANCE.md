# Maintenance

This page is for the shared studio, the series look and the records. A person making a film can go straight to [Directing](DIRECTING.md). Read [MASTER.md](MASTER.md) first, including [how the owner wants the work done](MASTER.md#important-how-to-work).

## Before you change anything shared

In the GIA folder run `./gia status --brief` and `./gia batch status`. If status names several films, repeat `./gia status N --brief` with each number. Check `./gia doctor` for active jobs, disk, render and listening devices and installed voice tools. The doctor leaves sign-ins alone. Each movie records the tools that made it. A shared change can put unfinished movies out of date. Work between films or tell the owner which films would have to run again.

Keep each change in its own local commit. Name the files explicitly. Several people can be using this folder. Leave other work, including the original studio’s history, alone.

Run the tests that cover your change. Then exercise a real film in a private copy.

```sh
./gia bootstrap
./gia test --filter "FullyQualifiedName~Direct"
./gia test --filter "FullyQualifiedName~Video"
./gia test
./gia workshop cycle 56
```

Check the number that actually ran, especially with a filter. Run one suite at a time on this laptop. Keep to at most four heavy processes across all sessions, two while films are being made. A nine-way test run once brought the machine down. Give a busy machine time. Repeat a timing failure on its own.

An ordinary `./gia test` in a new checkout skips the 46 document scenarios and the tests that need the earlier studio’s files, the private answer key or a listening and video run. The discarded verification files are gone. For an extended check, first restore `.golden` from a verified private backup if available, then run

```sh
GIA_ARCHIVES=1 GIA_EXTENDED_VECTORS=1 GIA_NANO_CHECK=1 GIA_QUALITY_CHECK=1 ./gia test
```

This includes the saved clocks, sound, body and picture data, local speech recognition and earlier edits with bad sound. All 46 documents should still be skipped. Keep the local reference files and personal records out of Git.

The cycle command copies the chosen film, including take locks and saved times, into an empty project here. It makes both cuts, repeats candidate preparation and verifies again. The file hashes and modification times of the movie, checksum and verification record must stay the same on that repeat. Part 56 took under three minutes in the integrated trial. Only films with GIA sources can run. Use `--with FOLDER` for a folder inside this studio with just the film sources or media to lay over the copy. For an early translation with recorded timing from Parts 18 to 25, `--current-sound` tries the current trim.

An old film can fail a new rule. For instance the original Part 25 left its push-ups and two extras out of the seam and foot checks. Find the first disagreement and its cause. Keep the check intact.

## The shared engine

Read the [shared map](../REPO_MAP.txt). The C# program is in `app`, including the model reader and writer in `app/Model`. Shared tables and film functions live in `house`. The drawing programs live in `shaders` and the Zig routines in `native`. Command handlers are registered in `app/Parts.cs`. Keep their help and the reporting strategies in `app/Parts.Reporting.cs`. `app/Gia.csproj` defines which C# files the build and runtime count as production inputs. Keep one job to a part and one command entry point to a file. The project’s [scenarios](../specs/features/) cover behavior.

Move a piece out of a film when a second film needs it. Keep the first film’s behavior and add a test. Take plain values and avoid doing work on import. For an explanation, use only one doc line directly above a declaration, `///` in C# or Zig and `---` in Lua. This is the text the help command reads.

Put a new gesture in `house/gestures.lua` with the channels it moves, its rise and fall in frames and its allowed adjustments. Run `./gia direct actions` and test its peak, return to rest, a conflict and that it leaves other channels alone. See `house/acting.lua` for manners, idles and moods, `house/lights.lua` for the lights. A new gesture needs no C# build.

```sh
./gia workshop map
./gia workshop map --check
./gia workshop map 56
./gia lint 56 --strict
```

After adding, removing or renaming a shared function, the first command refreshes the saved map. Commit any change to it. The second checks that the map is current and under 4,000 estimated tokens. The third adds a film’s functions on screen only. Neither a film build nor a release rewrites the map. Lint checks the map, guide sizes, local file structure, cast and proof. Give a number if several films are in progress. `--strict` makes a failure stop the command. Warnings and pending work still show separately.

## Storage and recovery

Run `./gia storage 57-66 --json` to see measured film bytes and the next ten-film estimate. Each film includes its sources, evidence, versions and work. Hard links in the film inventory count once, against the first part seen. Library and master totals are separate inventories. Linked paths, special files and other volumes are excluded. Keep jobs on one volume. Free space is measured at the project root.

The estimate uses the largest retained footprint among the last ten local releases, floored at 1 GiB per film. It adds one version per attempt, render and encoding space per concurrent renderer, and verification space per concurrent film. This is a planning allowance. Production polls free space and stops admitting jobs under pressure. A job that reaches the reserve is interrupted. Recover space safely and repeat the command to resume. Job locks stay local to a project. Voice, render and enabled transcription pools share studio limits across projects under the same GIA home. A zero host limit leaves that pool to project settings.

These optional integer settings in `gia.toml` show defaults. The film budget covers all numbered film folders. Zero leaves it uncapped. MiB means 1,048,576 bytes.

```toml
[storage]
reserve_mib = 8192
films_mib = 0
speech_mib = 512
retain_days = 30
auto_trim = 0
retained_mib = 1024
version_mib = 128
render_mib = 2048
verify_mib = 512
encode_mib = 256
```

When the shared speech cache is full, GIA skips new entries. Only the studio setting `auto_trim = 1` permits pressure eviction of expired decoded samples with an intact checksum and matching original recording. Keep originals. If active descriptors cannot be checked, leave the file alone.

Use `./gia cleanup --preview` or `./gia cleanup --preview N --json` to inspect eligible delivery leftovers and exclusions. GIA checks the release archive, original path, age, content, links and active users. A redundant movie must match the surviving master. Unlisted files, historical workprints, active films, takes, inputs and evidence stay protected. Each ID identifies one entry of one delivery manifest.

* `./gia cleanup stage N ID` moves a verified file into owner review on the same volume. This frees zero bytes.
* `./gia cleanup restore N ID` verifies and returns it to the post-delivery location. If interrupted, preview and repeat either operation. Each move is atomic and refuses overwrite.
* Only after the owner explicitly authorizes permanent removal of that exact staged item, use `./gia cleanup delete N ID --sha SHA` with its full SHA-256. This cannot be undone. The allocated bytes unlinked and the volume's observed free-space change are separate measurements. A CLI cannot authenticate the person who gave consent.

## Changes and versions

`./gia explain changes --episode N` compares the live sources with the saved direction. Prepare again after edits. GIA checks the compiled performance, lettering, mix, toolchain and output bytes before reusing a cut. Shot previews keep the MP4, sheet and motion report together. A new mix can reuse checked video. Changes whose effects may cross a cut invalidate the shared picture. Follow [the rules](CONTRACT.md) for fresh review and exact owner approval.

`./gia library --json` checks the production edition against the Part 66 manifest and the later cast compatibility fixes. An asset's exact path and SHA-256 identify the version. New editions need an explicit change to the approved reference after owner approval. Keep experiments apart. `./gia library N --json` reads the original recorded pins, including older compatibility inputs. A record lists dependencies available to that production, including some it may never have drawn. Use the cast restoration instructions below for missing files.

## Batch measurements

The ten-film supervisor adds operations to the existing production record and report. Open them from `./gia batch open latest`. Active job time merges overlapping intervals. Queuing, drawing with encoding and checks sum recorded work across jobs. Cache counts cover measured answers. Work size is sampled roughly every ten seconds and at completion. Short peaks and files outside each film's work folder can escape those samples. A repeated hash merits inspection and may be intentional. Comparisons require the same schema, batch size and job coverage for every film. Recommendations stay advisory. They do not change the creative rules, assets or checks. Audience findings, saved inspiration and original ideas keep their existing separate sources.

## The starter files

`./gia fork N` installs a card and production records. There are no starter programs to edit. A chosen writer’s draft is kept under `out/briefs`. Leave `out/installation.json` and `out/contract.json` alone. A change to the promise a film depends on, or to what a release guarantees, needs a new version alongside `gia-directed-v1`, support for the older version and a rehearsal between films.

## The look

The approved look is `style-1`, Hard Boiled, Part 18. Its original movie, shots and frames are identified in `/workspace/archive/python-corner/corner/reference/manifest.json`. See `app/Picture/Look.cs` and the three shaders `light.glsl`, `contact.glsl` and `finish.glsl`.

1. Use `./gia prompt keep N` for a brief about a finished film and one thing worth keeping.
2. Between films, make any proposed change as a new named version. Keep every earlier version.
3. Compare the same shots in motion and in stills. Check the light crossing both faces, the moment things touch, reflections on glass and fine textures that may shimmer. Try `./gia review N --changes --compare MOVIE` for a film in production.
4. Show the owner. Only the owner accepts a new look by name. A comparison gives no approval of the look or a film.

The original reference shots were staged in a past production. `./gia reference render` explains that limitation. `./gia reference accept --style 1` refuses to grant authority that belongs to the owner.

## Models, voices and textures

* The finished pink coupe lives in `library/vehicles/pink_coupe/v1`. Earlier baking also used the archives of Parts 16 and 18 and a car study. Never import those into a live film.
* See [cast assets](#cast-assets) for the current characters and earlier wardrobe. Shared props include Marv’s pistol in `library/props`.
* Keep every recording. The same words can produce different takes. GIA reads earlier recordings in place and saves new ones under `library/vo/cache` here. Its checks identify the chosen bytes.
* Keep separate local backups of the library, film media, masters, evidence, original archive and private metrics and numbers. Much of this material is outside Git.

### Cast assets

Use `Figure.Create("M", 66)` for Part 66 Marv. The ensemble fits `library/cast/marv.npz` to the pose and adds the eyes, hair and wardrobe. Judge the face with `shaders/light.glsl`, the portrait maps and the series eye paint enabled. Compare with frames 325 and 1255 of `masters/part66.mp4`. Gus and the women use Marv’s rest coordinates for their paint.

From Part 67 onward, GIA automatically applies [Marv’s fit](../app/Scene/Marv67.cs) during staging for his usual `M` role with the default costume or `shirt`. Use `Play` and `Renderer` or `./gia direct N rehearse` with a frame number to see the complete result. It includes the 9 mm nose projection, 2 mm bridge bump, 8 mm shorter forehead, lowered hairline, clean forehead and 4 mm longer chin. The head sits 22 mm farther back and the upper shirt comes in by up to 25 mm. The series cast files remain shared.

The obsolete Marv rig is archived at `/workspace/archive/gia/cast_sh2/marv_legacy.glb`. Only the early cast loader reads it. If that archive is absent, the loader reads the Python Corner original in place. Bootstrap keeps both out of the active library. The other early models remain in `library/cast_sh2`. The portrait and GLB options of `gia geometry` require the legacy path and show that earlier cast. Leave the Python Corner originals and old workprint snapshots in place.

For a GIA film with a prepared cut, `out/direction.json` lists the inputs. For each recording named there, look up its full fingerprint under `inputs`. A file kept in the film’s `input-store` lives at `out/checks/direction-inputs/FINGERPRINT`. This includes the uncut source of a chosen reading with a shortened pause or a repair. Several edits can share one source. The list of final choices in `out/approved.json` alone won’t tell you which originals you need.

To check a restoration, work on a private copy of the matching source commit, with its own settings, locks and cache. Restore missing files to their named paths inside that copy from a verified backup. Keep every different file and investigate it. Check the SHA-256 of each recording against the list. Run `./gia direct N check` before rebuilding. Never replace an old take by asking for the words again.

In the promoted workspace, the commit subject `Record Part N conform SHA` names a private manifest in `films/N/out/checks/direction-inputs/SHA`. Its `files` map pairs each edit path with the SHA-256 of a copy in the same folder. For a local milestone, use the SHA-256 at the end of the milestone subject. Its manifest gives the source of each file. Verify the manifest and each copy by its digest. Keep that folder with the film backup. Git alone cannot recover the private files. Earlier commits without this suffix retain the original layout. An independent project can select the same private storage with `edits = "private"` under `[repository]` in its settings.

## Rebuilding an old film

A remake is for study only. Keep the release unchanged. The old films can all be searched. Only a film translated to GIA can be built here. The four complete translations are 31, 47, 53 and 56. Their review movies are still called `candidate.mp4`. The older history and its record of what is missing are in `/workspace/archive/python-corner/corner/history/README.md`.

1. Use `./gia index film N` to locate the original and `./gia index frames N 0,90` for pictures. After a clean checkout use `./gia convert 56 --records` on a complete translation to restore missing take choices and the earlier clock. The plain converter imports documents, voices and scene data only. The director still has to translate custom sets, camera work, movement, sound and checks.
2. Check recordings and media by SHA-256. Restore missing items only from a verified matching copy. Keep any different file and investigate. For a GIA release, `./gia evidence N --check-archive` checks the retained files and names its source commit. Keep a historical checkout isolated, with its own configuration, locks, caches and Git inside GIA.
3. Use the cycle command above. In a separate production copy the individual stages are `./gia build N prep`, `./gia verify N --only standard,episode`, the early cut, checked candidate and `./gia verify N --full`. [Directing](DIRECTING.md#the-order-of-work) gives the sequence.
4. Compare with the approved movie. A graphics change may move a few colours by one level. The encoder’s thread count can change the final bytes too. Earlier Part 22 used nine encoder threads on six processors, where many used eighteen. Check the original settings first. An earlier study of Parts 19 to 25 used their own software and matched the original bytes. That was a different test from [the GIA comparisons](Pictures.md).

## Checking a finished film

`./gia evidence N --check-delivery` compares a delivered film with its record. `./gia evidence N --check-archive` also verifies the local retained files of a GIA release. If a safety copy of your own work failed, `./gia save N prep` retries that milestone. Other names are `approve`, `workprint` and `candidate`. Use the one the error named.

If a release stops halfway, follow [the rules](CONTRACT.md#release). The same command picks it up. Leave the files where they are.

## Records and studies

The master, card and release record belong in `masters`. Copies in `to-post` can go at any time. The sources and working material of a film stay in `films/N`. `./gia index refill` rebuilds the film index and private numbers from files. It works offline. An index cannot prove approval.

The original studio keeps its fixed history index, protected list, story ledger through Part 18, benchmark reports, workshop studies and early film records. The archive and discard folders and the other experiments in this workspace stay untouched. They record the past. Never treat old instructions there as current. Leave decisions about deletion to the owner. GIA’s own measurements are in the comparison report at `/workspace/archive/gia/rebuild-trial/REPORT.md` and [the command benchmarks](Costs.md).

## Measuring

`./gia metrics --audit 42-46` measures a batch alongside its predecessor. See [Auditing](AUDITING.md). The program recognises production chats by their opening message and follows them to the backend session. `./gia metrics --discover N` lists likely sessions using the configured records. Explicit entries in `metrics/sessions.toml` come first. `./gia metrics --episodes 42-46` compares registered episodes to the first baseline. Change that registry or append to `metrics/episodes.jsonl` only when the owner requests it. Keep the records and all private logs out of Git.

Render times on this laptop can vary by half with temperature and other work. Alternate versions on the same film in one sitting. For picture changes play the same shot moving, then compare frame by frame. Averages and stills have missed shimmer a viewer saw immediately.

## Changing these documents

Change [MASTER.md](MASTER.md) only at the owner’s request and show the exact change. If a guide disagrees with it, fix that guide. Write in plain words. Give each fact one home and link to it from [the overview](../README.md#which-document-to-read). A choice that worked once becomes a rule only if the owner says so.

Keep [Directing](DIRECTING.md) as the index. If you add or rename a chapter, update `DirectingChapters` in `app/Catalog/Search.cs`. Help and batch revisions use the same list.

Name the command and what it promises. The shared part of [Brief.md](Brief.md) goes into each new brief, so keep it short. Lint warns at 28,000 bytes for FILMMAKING.md, 4,096 for PLAN_NEXT.md and 10,240 for a film brief. After a change run `./gia test --filter "FullyQualifiedName~Guide"` to check commands, paths, links, quoted messages, the shared map and the printed sample. Then read the change as the person who will use it.
