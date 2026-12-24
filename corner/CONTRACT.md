# Directed production contract

The tool selects `directed-v1` and checks the versioned definition, template digest, installed wiring and matching Part heading before loading code. Style and renderer versions have separate identities. A changed interface, template, check or release guarantee needs a new name, a compatible reader and rehearsal between films.

## Claim and scope

Use `corner new` for the next available number or `corner fork N --from M` for exactly N. The global `new.lock` covers claims against the slot, deliveries, archive and legacy card. Inspect a plan first with `--dry-run`. A prewritten prompt is preserved. An existing production is never replaced. The only unstamped bridge is the verified Part 18 delivery. Historical `next/` references resolve to that archive. See [history](history/README.md).

Work in `episodes/partNN/` under the project root. One writer holds `partN.lock`. Different episodes can run together. The final delivery commit and archive move share `release.lock`. All locks live in `/dev/shm/corner-locks/`. Keep shared engine, kit and library read-only during production. Reject linked slots and paths outside the selected slot. The only shared cache writes use exclusive links for new content-addressed voice entries.

## Ownership

* The tool owns contract.toml, build.sh, run, board.py, prepare.py, play.py, readings.py, roster.py and the storage guard. Use verify-inputs.toml and release.toml for checked extensions.
* Authors track PROMPT.md, EPISODE.md, SCRIPT.md, cues.json, voices.json, take-decisions.json, approved.json, blocking.py, staging.py, mix.py, craft.py, characters, shaders, tests and optional preflight.py. Customize proof.py for diagnostics. table_render.py is compatibility glue.
* Track the conform outputs performance.json, shots.json, cameras.json, articulation.json, animation.json, direction.json, prepared.json and candidate.srt. Retain stems, premix and mix in audio/ by digest. The sample rate is 48 kHz with 1,600 samples per frame and exclusive ends.
* Declare local binary data in media/manifest.json. Keep executables in source. Inputs missing from Git have digest-addressed recovery copies under checks/direction-inputs/. Keep auditions in checks/night/, notes and proofs in checks/, previews in work/early/night/, work/detail/ and work/comparisons/. Keep candidate.mp4, candidate.sha256 and versions/ local.
* Shared cast and cast_sh2 are distinct sets. Preserve the older cast, cars, set and textures. Props include Marv’s pistol. The voice cache is local. kit/glb.py is a live dependency. car/ and evidence/ retain workshop history.
* For the recurring vehicle, declare `{"pink_coupe":"v1"}` in assets.json and import pink_coupe. Runtime uses the baked meshes, maps, rig and shaders in library/vehicles/pink_coupe/v1/. The original authoring and diagnostic tools remain in the Part 18 media archive. Re-baking still needs Part 16 authoring modules and the car study. Never import those from a live episode.
* Clearance is automatic. `production.py gates` runs it inside `corner verify N --only standard,episode`, so the workprint and candidate run it too. Every visible figure on every frame is checked for open costume joins, soles more than 2 mm below the floor and duplicate or zero area triangles, and every pair `craft.crossings` declares is checked for crossings. A failure names the frames, both meshes, the depth and the deepest point. Cast without the ensemble costume maps is skipped and named in the headline. `checks/clearance.json` keeps the full record and the workprint repeats its headline. List only drawn figures as visible. Declare stairs and raised floors with FLOOR or floor, and give a held prop a grip allowance instead of leaving it out.
* For extra checks in episode tests use `mesh_checks.separate(a, b, frame, label)`, which also reports the depth, `raised` to drop ground and `audit` on chosen frames. Set `include_edges=True` to count crossings at face boundaries.
* Before build and dress, use `ensemble.furniture.hooks(pose, table, seat)` with two `Surface(x, z, width, depth, height)` rectangles in metres for seated figures facing +Z.
* Use `ensemble.hands` for named shapes, `touching` and `repose`. Verify reachable targets with `grip`. Apply `hand_data` and `wrap` to posed skin in handle coordinates.
* For a windscreen shot, `pink_coupe.through_glass(..., readback=buffer)` writes the final RGBA pass and returns `None`. Omit the buffer for top-down RGB.
* For the painted pistol insert, call `pistol_aim.place(local, shoulder, target)` under `Mesh.at`. Use the same options for `ray` and `check_insert`, supplying obstacle meshes and lens positions for the checked frames.
* For live riders use `pink_coupe.fittings.ride(frame, driver=..., controls=..., pos=..., rot=...)` and `cast=""`. Add `belt` after dressing with the same car transform. Draw `wipers` and optional `ticket` in car space.
* Select `ensemble.tux` for M in `craft.CAST` for Marv’s midnight-blue tuxedo. Add the right earpiece and lead with `tux.earpiece(mesh, pose)` in staging details.
* Use `footsteps.contacts({actor: walk_values})` for fractional landing frames and `footsteps.shoe(rng, actor)` for a 48 kHz mono step. Set `frequency` in Hz for new actors and mix the steps locally.
* For painted extras and traffic, add `street_life.inputs()`, call `upload(scope)` and stage `walker` or `place(mesh, vehicle(kind, i), at)` on your own routes. Reserve tags −81 through −335 for `crowd` visibility checks.

## Delivery

Preserve all required reviews and extra tests. Complete the workprint and verification of the current inputs and movie before the full SHA gate. Wait for explicit owner approval. Keep the guide stop, 15-line card and Continuity facts. Deliver only the master, card and compact checks record in films/. Archive the slot once in ../archive/corner/partN/. The series index is optional.

## Guide migration

The entire command sequence, voice choices, cast and hook interfaces from PRODUCTION.md follow under Production hooks. The engine, assets, sound, edit, preflight, waiting, evidence and both release tiers from PRODUCTION_RULES.md follow under Reusable production rules. Scene syntax stays in [Directing](DIRECTING.md).

## Production hooks for directed episodes

Run the following from the project root with the workspace Python on PATH. Substitute the number on the card for N. The [production rules](CONTRACT.md) govern planning, monitoring and release. [Directing](DIRECTING.md) covers the edit, blocking, poses, lighting and parallel drawing.

```sh
corner fork N
corner status N --brief
# Write SCRIPT.md, cues.json actors and voices.json before generating.
corner build N voices
corner direct N takes
corner direct N take ID
# Audition the WAVs, set pick and why. This only locks voice takes.
corner build N approve
# Finish the scene, creative mix and staging. Add episode checks.
corner prepare N
corner direct N preview ID
corner build N workprint
# Inspect the whole early edit. Make changes and review the affected beats.
corner prepare N --candidate
corner evidence N --check-audio
```

Reissue the same command to attach to a running job or resume an interrupted one. Require a finished successful result. Workprint, look and candidate automatically run missing or stale pre-render checks. A successful candidate includes full verification. Continue to evidence review and the exact-SHA stop. No separate verification pass is needed.

## Write the choices once

Use one line per cue in `episodes/partN/SCRIPT.md`, such as `**G / wait** Wait!`. The caption comes from this line. A corresponding `episodes/partN/voices.json` entry looks like this.

```json
{"voices": {}, "lines": {
  "wait": {"direction": "Short, urgent", "at": 0, "reads": ["Wait!", "Wait!!"],
           "pick": 1, "why": "Clearer onset without a longer pause"}
}}
```

* M and G use Jean and Javert. For other speaking IDs set e.g. `"voices":{"C":"Harper"}`. Use `../tools/phonon/say --list`. Omit reads for two seeded deliveries of the caption. A read may be an object with delivery, unique tag, alternate Phonon voice, or repair name. A repair calls `craft.repair(id,name,raw)` with the original 48 kHz mono waveform. Return a new mono array. Change the repair name when changing its algorithm. The original stays in the cache.
* Use one of `gap` in frames after the previous exclusive end (default zero), absolute frame `at`, or absolute `sample`. Declare interruptions with `overlap:true`. Keep separate speakers and verify caption packets. Use `silent:true` with empty lines for a speechless study. A candidate needs the series opening and normal speech for comparison.
* Inspect the padded clips under `checks/night/`. An asterisk in the digest flags a transcription mismatch. Use `takes --json` for all results. Set zero-based pick and a reason per line. Rerun voices and approve for changed readings. Edit timing without relocking. Approval checks audition bytes and records decisions. Prep saves the option manifest, selected audio and repair sources for rebuilds.
* Put custom cast modules in `episodes/partN/characters/` and map IDs to imported modules in `craft.CAST`. The shared roster selects M, G, C and F from `engine/ensemble` unless overridden. Adapt clothing with staging.fit and details. The screen checks accept custom landmarks. Keep cast, exposure, paint and wardrobe comparisons for every new look.

## Sound and checks

Keep imports side-effect free. In `episodes/partN/mix.py`, implement `design(session)`. Use session.events, samples, times (seconds by line ID) and the float32 stereo arrays in session.stems. For example, `session.add("foley", click, line="wait", frame=2, offset=120, db=-32, pan=.25)` offsets by two frames and 120 samples. Omit line to place from zero. Optional `levels(event)` returns db, pan and fade overrides, `process(event,x)` returns equal-length mono, `reflection(session,event,x)` adds room response, and GAIN sets dB before limiting. Dialogue is placed from locked samples. Put tails on atmosphere. Check the premix, master, loudness, interruptions and quiet sections.

Use these optional `episodes/partN/craft.py` hooks for specificity.

| Input | Meaning |
|---|---|
| inputs() | Additional project-relative files to bind and save. Declare non-code dependencies outside the cast and episode media. |
| POSES, MATCH | Map of cast IDs to extra frame lists for Blender, and extra frames for full-resolution matches. Endpoints, beat poses and shot matching already run. |
| SILENCE | List of (stem, first sample, exclusive end). MIN_SPEECH and MIN_SEPARATION_DB tune level checks for intentional mixes. Document and prove exceptions. |
| ISOLATED_UNTIL | Set 96000 for the isolated hook on previews too. Candidate always tests two seconds. |
| PRINCIPAL, HIDDEN | Map shot IDs to eye subjects for multi-actor shots, or to reasons faces cannot be seen, e.g. a hand insert. Offscreen dialogue is automatic. |
| BLUE, CONTRAST | Shot IDs needing blue iris or extra contrast checks. Single-subject shots default to bilateral series eye checks. |
| SIGHTS | List of (actor, target actor or XYZ, frames, maximum degrees). Set actual targets for this scene. |
| landmarks(k,f,pose) | Return centre, ray, both eyes, mouth in world space plus talk and blink. For a custom look or short visibility provide equivalent assertions in check_eyes(shot, open_rows) or check_mouth(line, frames, jaw, rms, area). |
| FLOOR, floor(k,f,xyz) | Ground height in metres for the clearance gate, or a function of actor, frame and shoe vertices returning it. Declare stairs, decks and raised floors. |
| crossings(f,people) | Yield (name, mesh, name, mesh) for each person, prop or vehicle pair that must stay apart on frame f, e.g. sofa and door jamb or hands and a tin. people maps visible IDs to (pose, Mesh). `mesh_checks.hands(mesh, cast)` gives both hands. A fifth value in metres allows a held prop's grip, so only deeper crossings fail. |
| UNAUDITED | Map of actor IDs to the episode test that checks their costume instead. The headline names them. |
| check(play), check_stems(events,stems), review(play,movie,reports) | Extra gates and measurements. Raise on failure. Retain property tests, negative controls, exhaustive checks and episode-specific release reviews. |

The CLI verifies the shared entry points and required release commands. Add reviews under fresh names in release.toml. If the fork preserved incompatible files, move local logic into hooks. Compare against `../tools/corner/templates/direct/` (substitute the card number for @N@ in build.sh) and the required commands in `../tools/corner/cornerctl/production.py`. Keep the episode runner, player, roster, readings, board, prep and build wrapper intact.

Inspect `checks/evidence-index.json`, the audio flags, shot sequences, eye pairs, mouths, live matches, workprint comparison and full frames under `work/detail/`. Evidence proves the measured checks only. Watch the full cut and review the sound. Record any monitoring limits. Never infer approval from a successful command.

## The Corner • reusable production rules

Reference this file from `episodes/partN/PROMPT.md`. Use the episode number N from the first line of
`episodes/partN/EPISODE.md` (`# Part N`). From the project root use `p=episodes/partN`, `b=episodes/partN/build.sh`, `o=episodes/partN`.
Keep episode specifics in the brief.

## One live engine

Use the workspace virtual environment and the root `engine/`. Verify resolved imports.
Use the shared ensemble. Keep new character modules, sets, staging, cameras and sound episode-local. Validate registry
IDs, build, paint, dress, pose and cast before expensive work. Test failures and compare
unaffected performances on matched frames. Run Python with `-B` and `PYTHONDONTWRITEBYTECODE=1`.
Review changes in your slot before `corner prepare N`. It commits the episode sources before compiling the final direction and commits changed conform outputs separately. Leave earlier films intact.

## Assets and workspace

Use Python, ModernGL, EGL and FFmpeg. Follow the executable map in `FILMMAKING.md`. Edit original rigs
and clips in memory, use posed exports for inspection and solve clearances explicitly. Use the fork and the hooks in [CONTRACT.md](CONTRACT.md). Avoid imports with historical write side
effects.

Keep code in `engine/` and `episodes/partN/`. Use `episodes/partN/mix.py`, `episodes/partN/audio/` and `episodes/partN/media/` for
episode assets. Read shared cast, set, cars and textures from `library/` and add new
content-addressed takes to `library/vo/cache/`. Keep originals intact. No `/mnt` writes,
attachments, uploads, publishing or pushes. Only `corner listen` and `corner review --listen` may send
clips out, to OpenAI for advice. Keep the mixed track in `episodes/partN/audio/mix.wav`.

## Sound and edit

Marv speaks with Pocket TTS `jean` and Gus with `javert`. During planning choose an
[English Phonon voice](../tools/phonon/README.md) for every other speaker, including
Claire, Nell or Destiny if they return. Their old Pocket voices are unavailable here.
Set the choices in `episodes/partN/voices.json`. The CLI uses Parakeet on the mix and each line, then checks mismatches with padded clips.

Audition alternatives, log decisions and lock takes by content hash. Voice
approval covers takes only. Derive timing and articulation from trimmed recordings at 48 kHz stereo,
1,600 samples per frame. Keep text separate from delivery. Sum float32 dialogue, atmosphere, Foley and
music stems exactly to float premix, then master to 24-bit PCM. Check intelligibility, dynamics, sync
and silence in stems and decoded edit. Disclose monitoring limits.

Deliver vertical 720 × 1280, 4× MSAA, 30 fps, BT.709 H.264 High, yuv420p faststart, stereo AAC-LC
48 kHz and separate timed UTF-8 captions. No overlays or watermarks.

Choose the x264 preset by build mode through `engine/presets.py`. Never read a preset or build mode
from the environment. Only live `turn`, `fit`, `clip` and `workprint` movies may use `superfast`.
Use `libx264 -preset fast -crf 15` for the review candidate, look tests, benchmarks and delivery. Default to the same settings for any other mode. Check the
encoded settings with `sh "$p/run" -m presets MOVIE` on the candidate and master.
Release keeps the exact approved candidate bytes. Never re-encode an approved candidate, even to
fix an incorrect preset. Stop on a mismatch. A replacement needs a new review and approval.

## Production order and commands

Use `/workspace/venv/bin` first on `PATH`, `OPENBLAS_NUM_THREADS=1` and pinned dependencies. Use the
`corner` CLI for shared steps; inspect its last `RESULT` line and the short digest, never the full log.

1. After checking Git status, run `corner fork N` once in production. It preserves the planning prompt and creates the episode heading. Under directed-v1 follow [DIRECTING.md](DIRECTING.md) from the first shot. Keep the generated prep, board, playback, renderer entry point and both direction reviews. Use the generated roster and readings, then supply staging, sound, tests and review targets in the production hooks. After studying the references, complete the screenplay and provisional board. Test risky
   staging early in moving multi-angle renders.
2. Run `corner build N voices` (or `bash "$b" voices`), inspect `corner direct N takes`, audition, then `corner build N approve`.
   Use `corner build N prep` for draft work without committing. Before the workprint, run `corner prepare N` to record the sources, compile the locked cues, mix and write captions.
3. Read `/workspace/tools/video_check.md`. The renderer checks direction freshness first. It requires both video probes, clearance, imports, random access, Blender pose validation and all supplied standard and episode tests. To check these independently use `corner verify N --only standard,episode`. Investigate early warnings about eyes and low motion in the actual footage. Full movie checks still apply.
4. Use wrapper `turn`, `fit`, `clip` and `workprint` modes through `corner build`. Review the whole
   early audiovisual cut, retain it with inputs under `$o/work/early/`, fix causes and compare matched moments.
   Under directed-v1 the CLI invokes the shared parallel renderer automatically. Follow the staging hooks
   in DIRECTING.md. Check native batches and readbacks in the workprint and candidate reports.
5. Run `corner prepare N --candidate` after reviewing the workprint. For a local correction, audition and approve any changed takes, inspect the affected beat with `corner direct N preview ID` and use the same command. Keep the early workprint for comparison. An already committed and prepared episode can also use `corner build N candidate`.
   The job reuses an intact encode when its render inputs match, even if a review failed before the sidecar was written. It verifies delivery settings, decode, listening, performance, eyes, sightlines, episode checks, the sidecar and release preflight. Require `RESULT ok`, then inspect the encode and `corner evidence N --check-audio`. Never overwrite an approved master.
6. `corner verify N` checks the current movie and reuses valid results tied to the inputs, plan, runtime and evidence. Use `--full` to force a new pass for diagnosis. `--changed` is for development only. Declare extra test dependencies and outputs in `verify-inputs.toml` and pass `{master}` to reviews that need the movie.

## Optional episode preflight rules

Use `constraints(play, c)` in `episodes/partN/preflight.py` for any applicable contact, Foley sync, prop
ownership, collision clearance, dialogue retiming, eyeline or cut continuity checks. Follow
`/workspace/tools/video_check.md`. Supply episode measurements, windows and tolerances, list
external dependencies in `inputs()` and keep existing properties and probes. Check that the normal
and deep PASS lines report the expected `constraints=N`. An episode without this hook needs no edits.

Use `corner check N` or `corner check N --deep` while iterating. After either fails,
`corner check N --replay` diagnoses saved cases only. Resume production after fixing the cause.
All existing exhaustive checks, reviews, listening, approval and release steps still apply.

## Waiting, logs and the five-minute tool timeout

For any build, check or render, call `corner build N MODE --wait 240` (or `corner check N --deep`).
If the `RESULT` line says `state=running`, rerun the same command to attach or run
`corner status N --brief`; use `--detach` to return at once. Never poll with `sleep`, `tail`, `ps` or
log loops. In Codex use the longest permitted wait (`write_stdin` with `yield_time_ms: 300000`) and
keep `max_output_tokens` at 2000 or less. Read logs only through the CLI digest and failure excerpt;
if the digest is not enough, read a targeted slice with `rg -n` or `sed -n`, not the whole log.

## Required evidence and quality gates

Tie `checks/`, `work/comparisons/` and `work/detail/` under `$o` to the current hash. The renderer saves a replaced candidate under `episodes/partN/versions/` by SHA. Fully decode, count frames and samples, verify clocks, metadata, opening and
captions. Require −16.5 to −13.8 LUFS, ≤ −1 dBTP and three PCM/AAC windows with ≤1 sample lag and
correlation ≥0.90.

Check every shot in motion, both sides of each cut, first and last frames, mouths, reactions, gaze,
lighting, contacts, inventory and clearance. Compare live calculations with manifests. Export posed
GLBs and independently import in Blender. Keep the script, boards, performances, manifests, stems,
comparisons, checks and limitations. Keep findings in `episodes/partN/checks/review-notes.txt`.

Ignore Goose code-mode hints (code-mode tools are not available inside the production agent).

## Tier 1 • sole release approval gate

Record findings in `$o/checks/review-notes.txt`. Run `corner release N --preflight` and fix every
finding with its printed command; it catches engine and source drift and other problems that would stop
the release. Run `corner gate N --sha "$(cut -d' ' -f1 "$o/candidate.sha256")"` (read-only; it
verifies the sidecar, named SHA and bytes) and `sha256sum "$o/candidate.mp4"`. Show both paths, full
digest, runtime, checks, improvements and limitations. Stop. Only explicit user approval in chat naming
that exact full SHA-256 unlocks release. Feedback starts another iteration and a fresh hash. Silence,
general praise, earlier approvals and voice locks never qualify.

At each candidate, also write `episodes/partN/checks/guide-draft.md` containing the exact replacement
“Continuity facts” text and the `EPISODE.md` card of at most 15 lines. Start the card with `# Part N • Title`. Use one field per line separated from its value by ` • `. Include Master, SHA-256, Frames, Duration, Script, Source commit, Cast, Wardrobe, Ending and Continuation. Leave `SOURCE_COMMIT` for release to fill. Do not edit `FILMMAKING.md`, `PLAN_NEXT.md` or the episode stub during Tier 1.

## Tier 2 • after approval

Repeat `corner gate N --sha SHA` and compare the digest against the explicit approval.
Run `corner release N --sha SHA`. The tool confirms the exact bytes and committed sources, validates the full verification record against the current inputs and evidence, and promotes without re-encoding. Never skip failed checks. Use `corner release N --status` to follow progress.

At exit 10, review the card. Release fills the source revision, frames and duration in a matching draft or supplies a factual template to complete manually. Preserve the approved SHA and `# Part N` heading. Update the continuity facts with the SHA and `../archive/corner/partN/SCRIPT.md`. The series index and planning number are independent of delivery.
Commit only your shared guide edits separately. Resume with the same release command. It commits
`films/partN.mp4`, `films/partN.md` and `films/partN.checks.json` and retires the tracked
sources from `episodes/partN/`. It removes `episodes/partN/work/` and generated stills, then moves the rest
of the episode into `../archive/corner/partN/` and refreshes the repository map. Retry the same SHA after interruptions. Report paths, digest, duration, checks and limitations. Keep work on
the workspace disk. To reproduce a film use its recorded source commit in a separate
checkout and supply the archived local inputs.
