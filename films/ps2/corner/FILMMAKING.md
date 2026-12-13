# The Corner • start here

Working root is `/workspace/films/ps2/corner`. The repository README describes an earlier renderer. Part 5 is a frozen fallback. Part 6 uses the extracted Python, ModernGL and FFmpeg code in `shared/`.

## Two separate sessions

For planning, paste the complete plain text of [PLAN_NEXT.md](PLAN_NEXT.md) into a fresh chat, changing only the episode number if needed. The first response must be just one short question in ordinary chat, then end the turn and wait for an explicit answer. Ask one necessary question per turn. No widgets, investigation, history, skill reading, references, planning, specifications, writing or background work before the interview ends. Silence is never permission. Return one complete prompt in chat after targeted investigation. No scripts to run before the first question.

For implementation, paste that prompt into a new chat. Use the workspace make-the-film skill. Work autonomously to an actual edited film with sound. No uploads, publication or remote pushes. Preserve the last master and its package. The current story ends in [part6/SCRIPT.md](part6/SCRIPT.md). The wedding remains ahead. Check the last 12 seconds of `out/part6.mp4` for the delivery and exact turn. No historical transcripts needed.

## Production playbook

1. Study the local profile meals first, especially Venezuela at 7.7–9.3, Spain at 7.3–8.8 and Brazil at 5–6 under `/workspace/ref/profiles/cornfake_ai/`. Use actual moving footage. Then study the six refstyle clips in `/workspace/ref`, especially 5 at 38–40 (4:3 reaction) and 6 at 4.2, 6 and 10.9 (hair only). No reference figures or footage in the picture. Preserve the ambition of a 100× leap. Prove progress with matched renders, observed performances and honest limits.
2. Write a complete script, then a provisional board with real blocking. Stable IDs connect text, gaps, action and cameras. Audition recordings. Conform from samples once. Track 30 fps, 48 kHz, 1,600 samples/frame, exclusive ends. Speaker and visible cast are independent. Do not key a reaction to a line number.
3. Prove physical contact, eyelines, expressions, wardrobe, light and camera cuts in small multi-angle tests. Inspect a whole early audiovisual workprint. Keep it with its source. Name what failed, change the cause and compare the same moment. Render a fresh candidate, review every cut and handoff, listen through the encoded audio and inspect motion. Rebuild separately from the package.
4. Protect earlier edits. Use a new episode folder, wrapper, mixer, manifests, cache mapping and output paths. Version or pin shared changes alongside the package. Keep novel performance, environment geometry, lighting and sound design in the episode. The templates are examples, not required shot counts, locations or cast sizes.

## Executable map

| Need | Source |
|---|---|
| Deliver and restore | [part6/README.md](part6/README.md), `build_part6.sh`, `part6/prepare.py`, `part6/package.py`, `workflow/rebuild.py` |
| Cast | `media/cast_sh2/{marv,gus,destiny}.glb` plus `shared/{rig,players,paint,wardrobe}.py`. Use the originals for edits. Posed GLBs are snapshots. Marv M jean, Gus G javert, Destiny D eponine. See `shared/sound.py` for registry and take keys. |
| Editorial | `part6/{board,cut}.py`, `shared/{sound,motion}.py` and `audio/mix_part6.py`. Approve by content hash. Stems sum before limiting. |
| Stage | `shared/stage.py` creates the EGL context and textures in memory. Set directional, ambient and key colors before drawing. `part6/{diner,service,play}.py` owns set, people, blocking and moving cameras. |
| Checks | `shared/{encode,review,check,snapshot}.py` stream frames, inspect time, loudness, speaker coverage, motion and sync, and export meshes. Run `sh part6/run workflow/smoke.py` for independent edit and cache checks. |
| Historical | [RESTORE_PART5.md](RESTORE_PART5.md) for the car and curb. [AUDIT.md](AUDIT.md) records discovery issues. |

Use `Cast.pose` with source clips for a starting pose. The current booth uses SitBooth denim and planted shoes. For new blocking use appropriate leg anchors, body and wrist constraints. The head builder expects compatible topology, face maps and eye submeshes. New topology needs an adapter. The stage has no physics solver. Inspect hidden angles, clearances and cut edges. Never import Part 5 scene or character modules inside a new build. They have file-writing side effects.
