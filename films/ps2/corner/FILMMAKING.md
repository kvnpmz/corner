# The Corner • start here

Working root is `/workspace/films/ps2/corner`. Part 5 is a frozen fallback. Episodes use Python, ModernGL and FFmpeg. Part 7 pins its version under `part7/core/`. Keep the original `shared/` unchanged for Part 6.

**Keep this file current.** It is the map, not the territory — the episodes and `shared/` code are the source of truth. At the end of every implementation session, update the “Continuity facts” section below (latest episode, script path, ending to check) and add any new commands or gotchas learned. If a statement here disagrees with the code or episode files, trust the code and fix this file.

## Two separate sessions

For planning, paste the complete plain text of [PLAN_NEXT.md](PLAN_NEXT.md) into a fresh chat, changing only the episode number if needed. The first response must be just one short question in ordinary chat, then end the turn and wait for an explicit answer. Ask one necessary question per turn. No widgets, investigation, history, skill reading, references, planning, specifications, writing or background work before the interview ends. Silence is never permission. Return one complete prompt in chat after targeted investigation. No scripts to run before the first question.

For implementation, paste that prompt into a new chat. Use the workspace make-the-film skill. Work autonomously to an actual edited film with sound. No uploads, publication or remote pushes. Preserve the last master and its package. Check the ending of the most recent episode (path in “Continuity facts” below). No historical transcripts needed.

## Production playbook

1. Study the local profile meals first, especially Venezuela at 7.7–9.3, Spain at 7.3–8.8 and Brazil at 5–6 under `/workspace/ref/profiles/cornfake_ai/`. Use actual moving footage. Then study the six refstyle clips in `/workspace/ref`, especially 5 at 38–40 (4:3 reaction) and 6 at 4.2, 6 and 10.9 (whole treatment, especially the hairline, locks, light and cloth). No reference figures or footage in the picture. Preserve the ambition of a 100× leap. Prove progress with matched renders, observed performances and honest limits.
2. Write a complete script, then a provisional board with real blocking. Stable IDs connect text, gaps, action and cameras. Audition recordings. Conform from samples once. Track 30 fps, 48 kHz, 1,600 samples/frame, exclusive ends. Speaker and visible cast are independent. Do not key a reaction to a line number.
3. Prove physical contact, eyelines, expressions, wardrobe, light and camera cuts in small multi-angle tests. Inspect a whole early audiovisual workprint. Keep it with its source. Name what failed, change the cause and compare the same moment. Render a fresh candidate, review every cut and handoff, listen through the encoded audio and inspect motion. Rebuild separately from the package.
4. Protect earlier edits. Use a new episode folder, wrapper, mixer, manifests, cache mapping and output paths. Version or pin shared changes alongside the package. Keep novel performance, environment geometry, lighting and sound design in the episode. The templates are examples, not required shot counts, locations or cast sizes.
5. Keep each character to roughly 7,500 triangles. Keep poly counts low for all props, models and other assets.
6. Aim for a runtime of 50–60 seconds, with a hard limit of 60 seconds.

After prep, run `python3 /workspace/tools/video_check.py partN` before rendering.
See the [preflight guide](../../../tools/video_check.md) for fresh runs, caching and failure replay.

## Executable map

Paths are per-episode (`partN/`); substitute the current episode number.

| Need | Source |
|---|---|
| Deliver and restore | `partN/README.md`, `build_partN.sh`, `partN/prepare.py`, `partN/package.py`, `partN/rebuild.py (Part 7), workflow/rebuild.py (Part 6)` |
| Cast | `media/cast_sh2/{marv,gus,destiny}.glb` plus `shared/{rig,players,paint,wardrobe}.py`. Use the originals for edits. Posed GLBs are snapshots. Marv M jean, Gus G javert, Destiny D eponine. See `shared/sound.py` for registry and take keys. |
| Editorial | `partN/{board,cut}.py`, `shared/{sound,motion}.py` and `audio/mix_partN.py`. Approve by content hash. Stems sum before limiting. |
| Stage | `shared/stage.py` creates the EGL context and textures in memory. Set directional, ambient and key colors before drawing. Episode files (e.g. `part6/diner.py`, `part6/service.py`, `part6/play.py`) own set, people, blocking and moving cameras. |
| Checks | `shared/{encode,review,check,snapshot}.py` stream frames, inspect time, loudness, speaker coverage, motion and sync, and export meshes. Run `sh part7/run part7/smoke.py` for independent edit and cache checks. |
| Historical | `part5/` (car and curb, frozen fallback) and `RESTORE_PART5.md`. |

Use `Cast.pose` with source clips for a starting pose. Part 7 uses SitCar as an initial pose with explicit car legs and independent standing trousers and shoes. For new blocking use appropriate leg anchors, body and wrist constraints. The head builder expects compatible topology, face maps and eye submeshes. New topology needs an adapter. The stage has no physics solver. Inspect hidden angles, clearances and cut edges. Never import Part 5 scene or character modules inside a new build. They have file-writing side effects.

## Continuity facts

- **Latest episode** is Part 7, “Dress Code”, from `part7/SCRIPT.md` and `out/part7.mp4`. The master runs 61.8667 seconds, 1,856 frames at 30 fps, 38 shots and 29 dialogue performances. Frame ranges are half-open.
- **Check the last 12 seconds** from frame 1496 through 1855 with sound. At Felix Fine Menswear Marv sees the while-you-wait lettering offer. The curtains close. At 1656 he straightens a dark, wide NO / PLANS / TODAY tie. The two-shot at 1694 reveals Gus in the identical tie. Gus says “She said lose the shirts.” Marv says “We did.” At 1798 they are together again, Marv left and Gus right, turning forward, nodding and smiling. End in the shop. No arrival, ceremony, reception or ex has been shown.
- **Saturday so far**. After breakfast Gus drove Marv home in the pink coupe and went home himself. Destiny ended the long call. Marv set the alarm, called her back at 8 a.m. for the fitting and went straight back to sleep. At noon Gus picked him up. Destiny finished her fitting, with no precise appointment stated. She was getting her hair done when he called from the car. Gus says the wedding is at four. The final shop scene is after noon and before the wedding. No exact departure time.
- **Relationships**. Destiny is maid of honour at her sister’s wedding. She asked Marv to accompany her as a favour because her ex and his new girlfriend will be there. He treats it as a date. His feelings are real, hers remain open. Gus proposed to that same ex. He is going to the wedding and cares how he looks to him. Marv helped him choose plum with “Let him think you always look that good.” The proposal, its outcome and the ring are still unresolved.
- **Props**. Marv wore the ex’s borrowed navy dinner jacket over his dark NO PLANS TODAY T-shirt in the coupe. Gus wore his cream one. At the shop the diamond ring engraved “Forever yours... Gus” is inside the borrowed jacket, locked in the trunk of Gus’s pink coupe. Both T-shirts came off for formal dress. No return, disposal, sale or transfer is established. Neither man wears the ring.
- **Wedding clothes**. Reuse the last frame exactly. Marv wears a deep teal pinstripe suit, Gus a plum check, with fitted trousers, white shirts, folded collars, gold pocket squares, dark shoes and matching broad dark silk ties with three lines of ivory lettering and gold rules. Use `part7/tailor.py` (bolts, suit, sleeve, legs) and the formal branch of person in `part7/play.py`. The lettered UV blade follows the chest. Never add the casual torso print here. Update foot anchors when changing marks. `media/cast_part7/{Marv,Gus}-wedding.glb` are inspection poses. Use `media/cast_sh2` plus its clips for edits.
- **Production**. Voices are still Marv jean, Gus javert, Destiny eponine on speaker only, local raea 0.1.14. Car and street ports are in `part7/{coupe,district}.py`. The bedroom, phone, shop, hanger and grips are in `part7/props.py` and `play.py`. New lighting uniforms are interior and phase. Camera tracking, jaw and performance data live in part7. The mixer is `audio/mix_part7.py`. No automatic contacts. Check hands, phone, collars, hems and cut edges from more than one angle.
- **Look**. Continue from `part7/core`, including players, locks, paint and stage. Marv’s swept cut uses a 145-column brush, 23 surface rows and a folded edge. The custom lock sampler assumes these dimensions. Painted strokes use a scalp projection without a pole of radial stripes. Keep his clean chin, Gus’s warm complexion and their tired eyes. Compare `out/part7/comparisons/{cast,hair,turn,wardrobe}.jpg`. The real Part 6 control runs from the pinned shared directory. OLD_CAST is older. The six refstyle clips remain outside the film.
- **Restore and build**. See `part7/README.md`, `out/part7/production_report.md`, `/mnt/data/Part-7-production.zip` with input-manifest.json and the separate `/mnt/data/Part-7-reproduction.json`. A checkout alone is insufficient. From a fresh extraction run `bash build_part7.sh`, then `bash build_part7.sh verify`. From a built tree use `python3 part7/rebuild.py /mnt/data/Part-7-production.zip`. Use `bash build_part7.sh prep` before `turn`, `fit` or `W=288 C=4 L=look sh part7/run part7/play.py 668 1052 1683 1855`. Widths must be divisible by 18. `sh part7/run part7/plates.py` writes the captions and comparison plates. The tools under workflow still target Part 6. Preserve all earlier wrappers, masters, approved recordings, historic workprints and archives.
