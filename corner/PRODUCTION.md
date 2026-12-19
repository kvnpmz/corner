# Production hooks for directed episodes

Run the following from the project root with the workspace Python on PATH. Substitute the number on the card for N. The [production rules](PRODUCTION_RULES.md) govern planning, monitoring and release. [Directing](DIRECTING.md) covers the edit, blocking, poses, lighting and parallel drawing.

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
corner build N prep
corner direct N preview ID
corner verify N --only standard,episode
corner build N workprint
# Inspect the whole early edit. After edits, repeat prep and fresh verification.
corner build N candidate
corner evidence N --check-audio
```

A running job needs the same command again. Require a finished successful result. Workprint, look and candidate automatically run missing or stale pre-render verification. Candidate includes a fresh full verification. After fixing a failed review use `corner verify N` on the same bytes if the sidecar is current. A failure before the sidecar requires a fresh candidate. Keep the guide draft, review notes, comparison and exact-SHA stop in the production rules.

## Write the choices once

Use one line per cue in `next/SCRIPT.md`, such as `**G / wait** Wait!`. The caption comes from this line. A corresponding `next/voices.json` entry looks like this.

```json
{"voices": {}, "lines": {
  "wait": {"direction": "Short, urgent", "at": 0, "reads": ["Wait!", "Wait!!"],
           "pick": 1, "why": "Clearer onset without a longer pause"}
}}
```

* M and G use Jean and Javert. For other speaking IDs set e.g. `"voices":{"C":"Harper"}`. Use `../tools/phonon/say --list`. Omit reads for two seeded deliveries of the caption. A read may be an object with delivery, unique tag, alternate Phonon voice, or repair name. A repair calls `craft.repair(id,name,raw)` with the original 48 kHz mono waveform. Return a new mono array. Change the repair name when changing its algorithm. The original stays in the cache.
* Use one of `gap` in frames after the previous exclusive end (default zero), absolute frame `at`, or absolute `sample`. Declare interruptions with `overlap:true`. Keep separate speakers and verify caption packets. Use `silent:true` with empty lines for a speechless study. A candidate needs the series opening and normal speech for comparison.
* Inspect the padded clips under `checks/night/`. An asterisk in the digest flags a transcription mismatch. Use `takes --json` for all results. Set zero-based pick and a reason per line. Rerun voices and approve for changed readings. Edit timing without relocking. Approval checks audition bytes and records decisions. Prep saves the option manifest, selected audio and repair sources for rebuilds.
* Put custom cast modules in `next/characters/` and map IDs to imported modules in `craft.CAST`. The shared roster selects M, G, C and F from `engine/ensemble` unless overridden. Adapt clothing with staging.fit and details. The screen checks accept custom landmarks. Keep cast, exposure, paint and wardrobe comparisons for every new look.

## Sound and checks

Keep imports side-effect free. In `next/mix.py`, implement `design(session)`. Use session.events, samples, times (seconds by line ID) and the float32 stereo arrays in session.stems. For example, `session.add("foley", click, line="wait", frame=2, offset=120, db=-32, pan=.25)` offsets by two frames and 120 samples. Omit line to place from zero. Optional `levels(event)` returns db, pan and fade overrides, `process(event,x)` returns equal-length mono, `reflection(session,event,x)` adds room response, and GAIN sets dB before limiting. Dialogue is placed from locked samples. Put tails on atmosphere. Check the premix, master, loudness, interruptions and quiet sections.

Use these optional `next/craft.py` hooks for specificity.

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
| check(play), check_stems(events,stems), review(play,movie,reports) | Extra gates and measurements. Raise on failure. Retain property tests, negative controls, exhaustive checks and episode-specific release reviews. |

The CLI verifies the shared entry points and required release commands. Add reviews under fresh names in release.toml. If the fork preserved incompatible files, move local logic into hooks. Compare against `../tools/corner/templates/direct/` (substitute the card number for @N@ in build.sh) and the required commands in `../tools/corner/cornerctl/production.py`. Keep the episode runner, player, roster, readings, board, prep and build wrapper intact.

Inspect `checks/evidence-index.json`, the audio flags, shot sequences, eye pairs, mouths, live matches, workprint comparison and full frames under `work/detail/`. Evidence proves the measured checks only. Watch the full cut and review the sound. Record any monitoring limits. Never infer approval from a successful command.
