Make The Corner Part 11 in /workspace/films/ps2/corner. Read this brief and FILMMAKING.md first. Before any other file read, read REPO_MAP.txt at the project root and use it to choose which file to open. The interview is complete. Use the workspace make-the-film skill autonomously through steps 1–4 and stop at a checked full-resolution review candidate. Reserve step 5 for the single release gate below. No intermediate approvals or chat retrieval.

# The Corner • Part 11

## Episode specifics

**Working title** • Nice Suit

Gus finally speaks to **Tanner** (X), the man in ivory who used to date both Gus and Destiny. Gus has spent the whole afternoon getting ready for this. The other guy is perfectly happy to see him and has apparently done no preparation at all. Let the audience discover how funny he is by watching Gus relax.

Tell a complete story in 50–60 seconds. Hard cap 1,800 frames at 30 fps. Let performance set the cut and shot count.

### Opening

Gus, on camera, **“Hi!”** A confident outdoor greeting delivered to the man in the very next chair. Cut from Part 10’s held smile to Gus turning away from Marv, already committing to the word. Widen immediately to reveal how little distance it has to travel. X blinks once. A guest two rows back returns the greeting with a little wave. X waits for Gus to notice.

Start on motion and the projected attack. One word, one speaker, natural decay and deliberate silence only through frames 0–59, samples 0–95,999 per channel. No inhale, chair, wrapper, garden, music, second voice or sound on the wave. Keep other stems at digital zero. Leave AAC guard space past frame 60 / sample 96,000 before the soft reply. Adapt `part10/opening.py` and `out/part10/verification/attack.py`. Check the take, events, mouth, caption, stems, sum, PCM and decoded AAC across both boundaries. Compare active level with ordinary dialogue and check true peak. Project without clipping or startling.

### Story and performance

Keep Gus in the lead. Give X his first audible reply, relaxed, amused and kind. Let Gus say “Tanner” for the first time as he offers lunch. Keep X as his internal ID and use Tanner in the captions. The hook is exact. The following is working dialogue. Tune contractions, pauses and wording to the takes while keeping the exchange, the gift and the last joke.

1. **The distance.** X, very quietly, “Hey, Gus.” A glance at the waving guest. “How far away did you think I was?” Gus considers this quite seriously. “When I thought of saying it, you were over by the book.” X looks all the way back to the signing table, judges the distance and nods. “Yeah, that’s about right.”
2. **Lunch.** Gus starts to straighten his lapel. His hand changes course. “I got you something, Tanner.” X looks down. “A double?” Gus, “Extra pickles.” X ducks a little to see underneath. “Two bottom buns?” Gus, as if everyone knows, “You hate the seeds.” Let X look back up at him. Give the simple “Thanks, Gus” time to land.
3. **The handoff.** X takes the weight. Gus is still holding on. Stay wide enough to see both faces and the hands in the same shot. X, with a tiny lift of the parcel, “You want your hand back?” Gus catches himself, lets go and laughs under his breath. For the first time his shoulders come down. X settles the double safely over his own lap.
4. **The suit.** They turn back to the ceremony. Just when Gus thinks that’s it, X murmurs, “Nice suit, by the way.” Gus turns the other way and whispers to Marv, “He likes the suit.” X leans just far enough into the same frame to correct the record, just as softly, “I *love* the suit.”

End on Gus between them. His empty hand starts the familiar lapel check, then lies still on his knee. Let him enjoy the compliment. Hold the smile through a little wedding sound. No tag. X has accepted lunch. His romantic intentions stay open. His girlfriend remains beside him, free to share the joke. No jealousy cut, proposal, reunion, breakup, cab, trip to the car or resolution for Marv and Destiny.

Write part11/SCRIPT.md before final blocking. Give lines and actions stable IDs. Board provisionally, audition, then conform once from samples. Track speaker, visible cast, action, expression, eyeline and camera independently.

### Continuity to inspect and honour

Read `part10/EPISODE.md` and `part10/SCRIPT.md`. Verify `out/part10.mp4` stays SHA-256 `95df0b345d82a5a6d42dc4ee152ba9c6a6c66299fc0c571b4ef33b92933f1dac` throughout. Watch 0–72, 842–1022 and 1120–1701 with sound. Replay the two interrupted looks and 1462–1701 silently. Compare 1594, 1607, 1608, 1620, 1653 and 1701. Use zero-based inclusive viewing ranges and exclusive JSON ends.

Continue Saturday’s ceremony at Villa Rosa before any vows or reception have been shown. Marv’s “God, I hope so” has ended. He looks screen left toward Destiny. Gus has turned to Marv. Start from frame 1701 in `part10/animation.json` and `part10/cameras.json`, with `part10/acting.py` and `part10/sightlines.py`. Keep Gus screen left of X in the frontal pair as at 922. At Z 14.66 m, chair centres in increasing X are empty ribboned aisle seat 0.813, Marv 1.450, Gus 2.087, X 2.724 and girlfriend in blue 3.361. Skip has moved away. Keep the priest, flowers, limestone loggia and book table geographically connected.

Destiny, in teal with her bouquet and wrapped single, is helping her sister in white. Her seat stays saved. Marv keeps the Sunbird bag with two singles and the receipt in his petrol pinstripe jacket. Gus wears plum check. Keep both white collars, gold squares, fitted trousers, dark shoes and NO / PLANS / TODAY ties. The engraved ring and borrowed navy jacket stay locked in the pink coupe’s trunk. Nobody eats.

Revisit `part8/SCRIPT.md` and `out/part8.mp4` 1369–1728 for the plan to let the suit do the work, then `part9/SCRIPT.md` and `out/part9.mp4` 1324–1710 for the lapel, double and first look. Play the callbacks physically. Match the partly open Sunbird wrapper and visible seedless top.

### Cast and reference direction

Keep Gus on javert. X was silent in Part 10. Audition distinct adult male reads in raea 0.1.14 against Gus, Marv (jean) and Skip (marius). Choose an easy conversational register with clear quiet consonants. Log the chosen voice in Part 11. Keep “Hey, Gus” unhurried and the last correction private. Let the garden and a restrained continuation of the wedding music return after the opening. Use the paper shift to mark the transfer of weight.

Use `media/cast_sh2/marv.glb` as X’s original rig base. Compare `media/cast_part10/{Ex,Ex-seated,Gus-seated,Girlfriend-seated}.glb` and `media/part10/{front,double}.glb` for shape, fit and scale. Preserve X’s dark curls, shaped beard, earring, grey-green eyes, clove shirt, ivory suit and little red boutonnière.

Start in `/workspace/ref/profiles/cornfake_ai/` with Venezuela `cornfake_ai - Dg3MiBPyK3M.mp4` 7.7–9.3 s for the rising food below two readable faces, Spain `cornfake_ai - DgstsqTSXoO.mp4` 7.3–8.8 for release and withdrawal and Brazil `cornfake_ai - Dg2YB_LIGn8.mp4` 5–6 for warm crowd depth. Then watch `/workspace/ref/ps2_refstyle.mp4` and `/workspace/ref/ps2_refstyle{2,3,4,5,6}.mp4` in order. Prioritize 5 at 38–40 s for the blink, sideways glance and held smile in 4:3, and 6 at 4.2, 6 and 10.9 s for hand timing, hairline, side light and cloth in portrait.

Study the moving sources and complete audio locally. Build original models and performances. Keep reference footage, faces, music and recordings out of the film.

### Picture ambition

Make the distance joke, the shared grip and the last whisper readable with sound off. Let attention move along the row in one shot. Retain lapel detail in sunlit ivory. Preserve Gus’s blond hair and deeper warm skin, both men’s lip edges under speech, the approved red sclera treatment and distinct irises (G 126/180/222, X 105/138/132). Compare `out/part10/comparisons/{eyes.png,faces.png,matched.jpg}` under the actual wedding light.

Adapt `part10/{business,food}.py`. Track exactly one double from Gus’s supporting palm through shared contact to X alone. Log first touch, load transfer, release and final owner. Verify every intervening frame from front, side and above for fingers, wrists, cuffs, knees, chairs, paper and continuous support. Check both directions of gaze, the long look back to the book, the quiet mouths and the final hand at rest. Save the moving tests, matched close-ups and posed handoff GLB. Record Tanner’s name, first speech, voice, burger ownership and last positions in the release notes after approval.

### Fixed engineering decision • Strategy pattern (GoF 4)

Move exactly one existing character, the ex **X**, into the registry. Follow `part10/characters/skip.py` and `part10/roster.py`. Create `part11/characters/ex.py` and register it once via `registry.register("X", ex)` in `part11/roster.py` before voices or rendering, using the flat import of root `engine/registry.py`. Retain T’s existing strategy and the legacy path for M, G, D and every other unregistered actor.

Move X’s existing work from the Part 11 adaptations of `part10/company.py` and `part10/business.py` into real `paint(id)`, `cast(id, materials)`, `pose(row, frame)`, `build(batch, adapter, pose)` and `dress(batch, adapter, pose)` operations. Dispatch through lookup in cast loading, rendering and export. Avoid a second legacy X or a special bypass. Preserve draw order, materials, transforms, facial channels and seated pose. Keep dialogue, blocking and prop cues in the episode. Test actual dispatch, identity, duplicate IDs, missing operations and arities.

**Structure moves. Behaviour must not.** Isolate the migration before new acting. Save a reversible checkpoint of just the files it touches. Compare identical inputs before and after the extraction in clean processes, including X visible at the Part 10 row, turn and close-up (887, 922, 947) using matched Part 11 test staging and the live engine. Require raw RGB equality. The historical seam exercises Part 9 and asserts M is unregistered. It cannot prove X dispatch by itself.

Run this separate mandatory seam check immediately after extraction and again for the candidate engine. From the project root, copy only the untouched test and baseline into a fresh `/tmp` directory. Keep the recorded working directory, interpreter, renderer and inputs. Run only the `after` phase. `seam.sh` writes beside the original, so leave it unused. Keep `seam.py`, `before.json` and all recorded hashes untouched.

```bash
set -eu
unset PYTHONOPTIMIZE LIGHT PALE OLD_CAST LABEL ROUGH SILENT
v=out/part10/verification
d=$(mktemp -d /tmp/corner11-seam.XXXXXXXX)
cp "$v/seam.py" "$v/before.json" "$d/"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
PYTHONPATH="$PWD/engine:part9:part5/lib:part9/runtime" /workspace/venv/bin/python -B "$d/seam.py" after "$PWD/engine"
cmp "$v/seam.py" "$d/seam.py"
cmp "$v/before.json" "$d/before.json"
cat "$d/seam.txt"
```

Require exit zero, live engine module paths and all original assertions. At 720 × 1280, MSAA 4, SHA-256 of raw RGB must equal `before.json` exactly for **62, 840 and 1450**. Save fresh results under `out/part11/verification/` and verify the originals and Part 10 master again. **If any hash moves, revert only this migration to its checkpoint, report the frame and expected/actual digests and stop.** A failed or unavailable check also stops production. No tolerance, substitution or new baseline. Keep historical inputs out of the standalone Part 11 rebuild.

## Reusable production instructions

Study the profile meals and all six moving style references in FILMMAKING.md in order. Compare matched frames and motion. Preserve the approved cast, gaze, skin, hair and eye controls under final lighting. Use posed low-poly 3D geometry, roughly 7,500 triangles per character, fitted clothing, planted feet, finger contacts and motivated cameras. Stage reactions in depth.

### One live engine

Baseline protected source, assets, audio, manifests, masters, packages and deliveries read-only. Use Python -B and PYTHONDONTWRITEBYTECODE=1. Save evidence under out/part11/verification/ and recheck after changes, candidate and release.

Use root engine/ alone for live work. Verify resolved imports in all tools. Never fall back to shared/, an episode core or a frozen copy. Keep character modules, sets, staging, cameras and sound episode-local. Validate registry IDs and build, paint, dress, pose and cast before expensive work. Test failures and compare unaffected performances on matched frames. Track the exact candidate engine for an immutable, self-contained release snapshot.

### Assets and workspace

Use Python, ModernGL, EGL and FFmpeg. Follow the executable map in FILMMAKING.md. Edit original rigs and clips in memory, use posed exports for inspection and solve clearances explicitly. Adapt the last release's episode tools, tests, IDs, paths and dependencies. Avoid imports with historical write side effects.

Keep work local to engine/, part11/, build_part11.sh, audio/mix_part11.py, audio/part11/, media/cast_part11/, media/part11/, out/part11/ and new content-addressed takes. Keep originals intact. No /mnt writes, attachments, uploads, publishing or pushes.

### Sound and edit

Retain established voices. Audition alternatives, log decisions and lock takes by content hash. Voice approval covers takes only. Derive timing and articulation from trimmed recordings at 48 kHz stereo, 1,600 samples per frame. Keep text separate from delivery. Sum float32 dialogue, atmosphere, Foley and music stems exactly to float premix, then master to 24-bit PCM. Check intelligibility, dynamics, sync and silence in stems and decoded edit. Disclose monitoring limits.

Deliver vertical 720 × 1280, 4× MSAA, 30 fps, BT.709 H.264 High, yuv420p faststart, stereo AAC-LC 48 kHz and separate timed UTF-8 captions. No overlays or watermarks.

### Production order and commands

Use pinned dependencies and `export PATH=/workspace/venv/bin:$PATH OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1`. From the project root set `p=part11`, `b=build_$p.sh` and `o=out/$p`. Implement the new wrapper and runner.

1. After preservation and reference study, complete the screenplay and provisional board. Test risky staging early in moving multi-angle renders.
2. Run `bash "$b" voices`, audition, then `bash "$b" approve`. Conform, mix and run `bash "$b" prep`.
3. Read /workspace/tools/video_check.md. Before expensive renders and after relevant changes run `python3 /workspace/tools/video_check.py "$p" --root "$PWD" --force` and repeat with `--deep --force`. Require exit zero and explicit PASS. Use `sh "$p/run" "$p/$test.py"` for each of `test_preflight`, `smoke`, `gates` and `exhaustive`. Fix and retest any failures.
4. Use `bash "$b" turn`, `bash "$b" fit`, `bash "$b" clip "$first" "$end"` with a zero-based start and exclusive end, and `bash "$b" workprint`. Review the whole early audiovisual cut, retain it with inputs under $o/early/, fix causes and compare matched moments.
5. Run `bash "$b"` to render $o/candidate.mp4 and refresh $o/candidate.sha256 on every iteration. Never overwrite an approved master. Run `sh "$p/run" engine/check.py "$p" "$o/candidate.mp4" --dest "$o/candidate"`, then inspect the encoded film. Run `sh "$p/run" "$p/$test.py" "$o/candidate.mp4"` for `inspect_edit`, `performance_review` and `opening`, and `sh "$p/run" "$p/$test.py"` for `eye_review` and `sightlines`.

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
3. After verification and before packing, record title, master, SHA-256, frames, duration, script, package, delivery, cast, wardrobe, objects and owners, ending and continuation in $p/EPISODE.md, one fact per line under 15 lines. Update FILMMAKING.md including Continuity facts, script, ending ranges, story state, production facts, verified lessons and build/restore pointers. Advance only the episode number in the first sentence of PLAN_NEXT.md to Part 12 while preserving its protocol.
4. Choose a fresh archive path z (default out/part11/Part-11-production.zip). Run `bash "$b" pack "$z"`. Include a complete SHA-256 input manifest, editable sources, assets, takes, frozen engine, dependencies, checker, guides, evidence and restore instructions.
5. `python3 "$p/rebuild.py" "$z"` in isolation using packaged inputs alone. Verify manifest, rerun checks, require identical approved movie bytes and retain reproduction results. Use a fresh archive for any repair.
6. `bash "$b" deliver`, then `(cd "$o/delivery" && sha256sum --check --quiet SHA256SUMS)`. Validate paths, archive, links and packed guide equality. Preserve the release. Report local paths, digest, runtime, checks, reproduction and limits.
