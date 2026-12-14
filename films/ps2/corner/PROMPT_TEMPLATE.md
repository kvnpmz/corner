Make The Corner Part {{N}} in /workspace/films/ps2/corner. Read this brief and FILMMAKING.md first. Before any other file read, read REPO_MAP.txt at the project root and use it to choose which file to open. The interview is complete. Use the workspace make-the-film skill autonomously through steps 1–4 and stop at a checked full-resolution review candidate. Reserve step 5 for the single release gate below. No intermediate approvals or chat retrieval.

# The Corner • Part {{N}}

## Episode specifics

**Working title** • {{title}}

{{premise_tone_and_character_focus}}

Tell a complete story in 50–60 seconds. Hard cap 1,800 frames at 30 fps. Let performance set the cut and shot count.

### Opening

{{opening_picture_speaker_exact_hook_and_delivery}}

{{opening_timing_sound_boundaries_and_decoded_checks}}

### Story and performance

{{fixed_decisions_exact_words_pronunciations_and_permitted_fallbacks}}

{{ordered_beats_working_dialogue_performance_blocking_and_flexibility}}

{{last_image_payoff_and_what_must_stay_open}}

Write part{{N}}/SCRIPT.md before final blocking. Give lines and actions stable IDs. Board provisionally, audition, then conform once from samples. Track speaker, visible cast, action, expression, eyeline and camera independently.

### Continuity to inspect and honour

Read {{previous_card_and_script}} and verify {{previous_master}} against its recorded SHA-256. Watch {{ending_range}} with sound and replay silently for screen direction. Use zero-based inclusive viewing ranges and exclusive JSON ends.

{{handoff_geography_cast_wardrobe_objects_owners_and_unresolved_threads}}

{{specific_earlier_callbacks_and_source_pointers}}

### Cast and reference direction

{{new_or_changed_roles_design_voice_motion_and_matched_proofs}}

{{reference_paths_priority_timecodes_and_usage_limits}}

Study the moving sources and complete audio locally. Build original models and performances. Keep reference footage, faces, music and recordings out of the film.

### Picture ambition

{{visual_priorities_staging_lighting_and_approved_appearance_controls}}

{{episode_specific_tests_evidence_and_release_notes}}

## Reusable production instructions

Study the profile meals and all six moving style references in FILMMAKING.md in order. Compare matched frames and motion. Preserve the approved cast, gaze, skin, hair and eye controls under final lighting. Use posed low-poly 3D geometry, roughly 7,500 triangles per character, fitted clothing, planted feet, finger contacts and motivated cameras. Stage reactions in depth.

### One live engine

Baseline protected source, assets, audio, manifests, masters, packages and deliveries read-only. Use Python -B and PYTHONDONTWRITEBYTECODE=1. Save evidence under out/part{{N}}/verification/ and recheck after changes, candidate and release.

Use root engine/ alone for live work. Verify resolved imports in all tools. Never fall back to shared/, an episode core or a frozen copy. Keep character modules, sets, staging, cameras and sound episode-local. Validate registry IDs and build, paint, dress, pose and cast before expensive work. Test failures and compare unaffected performances on matched frames. Track the exact candidate engine for an immutable, self-contained release snapshot.

### Assets and workspace

Use Python, ModernGL, EGL and FFmpeg. Follow the executable map in FILMMAKING.md. Edit original rigs and clips in memory, use posed exports for inspection and solve clearances explicitly. Adapt the last release's episode tools, tests, IDs, paths and dependencies. Avoid imports with historical write side effects.

Keep work local to engine/, part{{N}}/, build_part{{N}}.sh, audio/mix_part{{N}}.py, audio/part{{N}}/, media/cast_part{{N}}/, media/part{{N}}/, out/part{{N}}/ and new content-addressed takes. Keep originals intact. No /mnt writes, attachments, uploads, publishing or pushes.

### Sound and edit

Retain established voices. Audition alternatives, log decisions and lock takes by content hash. Voice approval covers takes only. Derive timing and articulation from trimmed recordings at 48 kHz stereo, 1,600 samples per frame. Keep text separate from delivery. Sum float32 dialogue, atmosphere, Foley and music stems exactly to float premix, then master to 24-bit PCM. Check intelligibility, dynamics, sync and silence in stems and decoded edit. Disclose monitoring limits.

Deliver vertical 720 × 1280, 4× MSAA, 30 fps, BT.709 H.264 High, yuv420p faststart, stereo AAC-LC 48 kHz and separate timed UTF-8 captions. No overlays or watermarks.

### Production order and commands

Use /workspace/venv/bin first on PATH, OPENBLAS_NUM_THREADS=1 and pinned dependencies. From the project root set `p=part{{N}}`, `b=build_$p.sh` and `o=out/$p`. Implement the new wrapper and runner.

1. After preservation and reference study, complete the screenplay and provisional board. Test risky staging early in moving multi-angle renders.
2. Run `bash "$b" voices`, audition, then `bash "$b" approve`. Conform, mix and run `bash "$b" prep`.
3. Read /workspace/tools/video_check.md. Before expensive renders and after relevant changes run `python3 /workspace/tools/video_check.py "$p" --root "$PWD" --force` and repeat with `--deep --force`. Require exit zero and explicit PASS. Use `sh "$p/run" "$p/$test.py"` for each of `test_preflight`, `smoke`, `gates` and `exhaustive`. Fix and retest any failures.
4. Use wrapper turn, fit, clip and workprint modes. Review the whole early audiovisual cut, retain it with inputs under $o/early/, fix causes and compare matched moments.
5. Run `bash "$b"` to render $o/candidate.mp4 and refresh $o/candidate.sha256 on every iteration. Never overwrite an approved master. Run `sh "$p/run" engine/check.py "$p" "$o/candidate.mp4" --dest "$o/candidate"`, then inspect the encoded film and run episode-specific edit, eye and performance reviews.

### Required evidence and quality gates

Tie verification/, comparisons/ and detail/ under $o to the current hash. Preserve earlier iterations separately. Fully decode, count frames and samples, verify clocks, metadata, opening and captions. Require −16.5 to −13.8 LUFS, ≤ −1 dBTP and three PCM/AAC windows with ≤1 sample lag and correlation ≥0.90.

Check every shot in motion, both sides of each cut, first and last frames, mouths, reactions, gaze, lighting, contacts, inventory and clearance. Compare live calculations with manifests. Export posed GLBs and independently import in Blender. Keep the script, boards, performances, manifests, stems, comparisons, checks and limitations.

### Tier 1 • sole release approval gate

Record findings in $o/verification/review-notes.txt. Run `sha256sum -c "$o/candidate.sha256"` and `sha256sum "$o/candidate.mp4"`. Show both paths, full digest, runtime, checks, improvements and limitations. Stop. Only explicit user approval in chat naming that exact full SHA-256 unlocks release. Feedback starts another iteration and a fresh hash. Silence, general praise, earlier approvals and voice locks never qualify.

Until then no promotion, freeze, release hashes, guide or card edits, packing, isolated rebuild or delivery.

### Tier 2 • after approval

Repeat both hash commands. Stop on any mismatch with the approved digest, sidecar or movie. Then proceed in order.

1. `bash "$b" promote` without overwrite or re-encode. Freeze and verify the exact candidate engine under $p/frozen/engine/ and record release source identity.
2. `bash "$b" verify` on out/$p.mp4. Recheck the approved hash, decode, evidence, preservation, both preflights and independent frozen imports.
3. After verification and before packing, record title, master, SHA-256, frames, duration, script, package, delivery, cast, wardrobe, objects and owners, ending and continuation in $p/EPISODE.md, one fact per line under 15 lines. Update FILMMAKING.md including Continuity facts, script, ending ranges, story state, production facts, verified lessons and build/restore pointers. Advance PLAN_NEXT.md to Part {{next_N}} while preserving its protocol.
4. Choose a fresh archive path z (default out/part{{N}}/Part-{{N}}-production.zip). Run `bash "$b" pack "$z"`. Include a complete SHA-256 input manifest, editable sources, assets, takes, frozen engine, dependencies, checker, guides, evidence and restore instructions.
5. `python3 "$p/rebuild.py" "$z"` in isolation using packaged inputs alone. Verify manifest, rerun checks, require identical approved movie bytes and retain reproduction results. Use a fresh archive for any repair.
6. `bash "$b" deliver`, then `(cd "$o/delivery" && sha256sum --check --quiet SHA256SUMS)`. Validate paths, archive, links and packed guide equality. Preserve the release. Report local paths, digest, runtime, checks, reproduction and limits.
