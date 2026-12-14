# The Corner • start here

Working root is `/workspace/films/ps2/corner`. Part 5 is a frozen fallback. Episodes use Python, ModernGL and FFmpeg. Part 10, “Taken?”, is current. The sole live development engine is `engine/`. Released Part 10 uses the immutable `part10/frozen/engine/` snapshot. Part 9 remains pinned under `part9/core/`. Part 8 stays pinned under `part8/core/`. Part 7 stays pinned under `part7/core/`. Keep the original `shared/` unchanged for Part 6.

**Keep this file current.** The episodes, their release snapshots and the approved masters are the source of truth. Update the “Continuity facts” section below (latest episode, script path, ending to check, story state, production facts, build and restore pointers) and fold in the commands and gotchas learned as the last edit before packing a locked release. Delivery compares that packed copy with the live file. A session that stops at an unapproved candidate edits neither this file nor `PLAN_NEXT.md`. It keeps what it learned in `out/partN/verification/review-notes.txt`. If a statement here disagrees with the code or episode files, trust the code and fix this file.

## Two separate sessions

For planning, use [PLAN_NEXT.md](PLAN_NEXT.md) as written. Before the first question read only this guide’s “Continuity facts” section. Ask one necessary creative question in ordinary chat and end the turn. No widgets or background investigation during the interview. Silence grants no permission. After the interview follow the planning instructions for the template, episode handoff and saved prompt. Preserve the separation between planning and production.

For implementation, give that saved prompt to a fresh session. Apply the workspace make-the-film skill through the checked review candidate in steps 1–4. Step 5 follows explicit approval of the exact full candidate SHA-256. No chat history is required. Check the actual moving references and ending. Keep the approved master, production archive and delivery immutable. Keep all work local. No uploads, attachments, publication or remote pushes.

## Release gate

Review and release are two tiers, and the gate is the candidate hash. Tier 1 may re-render `out/partN/candidate.mp4` at the master's resolution as often as needed. Every render rewrites `out/partN/candidate.sha256` after both forced preflights and the full check. Present the full-resolution candidate path, sidecar path and SHA-256, then stop. Leave both guides untouched. Keep review findings in `out/partN/verification/review-notes.txt`. The release stays unlocked until the user names that exact SHA-256 in a chat message. A locked release is exactly that candidate and nothing else. Silence, a general “looks good”, approval of an earlier candidate or a comment does not authorize release. A comment starts another iteration round, which re-renders, rewrites the hash and stops again. Before tier 2 the session runs `sha256sum -c out/partN/candidate.sha256` and `sha256sum out/partN/candidate.mp4`. If the file is not identical to its sidecar, or its hash is not the one the user named, it stops and asks again. The voice lock `bash build_partN.sh approve` covers recordings only.

1. Run `bash build_partN.sh promote` without clobbering an existing master or re-encoding. Seal the exact candidate engine at this transition and record the source hashes.
2. Run `bash build_partN.sh verify` on the promoted bytes. Verify the frozen imports, both preflights, full decode, samples, delivered picture, historical preservation and documentation.
3. After successful verification update this guide, especially “Continuity facts”, and advance the number in `PLAN_NEXT.md`. Preserve the planning workflow. Finish these edits before packing.
4. Use `bash build_partN.sh pack out/partN/Part-N-production.zip` with a fresh name. The package includes input hashes, both updated guides and the frozen engine. Supply the master separately.
5. Run `python3 partN/rebuild.py out/partN/Part-N-production.zip` with that same name. Require an isolated offline build and an identical approved movie before isolated promotion.
6. Run `bash build_partN.sh deliver` and `sha256sum --check --quiet SHA256SUMS` inside the delivery. Compare both packed guides to the live copies.

The Part 5, 6 and 7 READMEs govern only those historical releases. Follow the hash gate for every new production.

## Storage and delivery

Keep all releases, delivery folders, historical versions and archives in this project under `out/`. Never create backups, delivery mirrors, chat attachments or temporary copies in `/mnt`, including `/mnt/data`. Give the user the actual workspace paths. Use the checked-in delivery tool and carry its path validation forward to each episode. Do not run scratch export scripts from previous sessions.

The original Part 5 and 6 production ZIPs are now `out/legacy-deliveries/Part-5-production.zip` and `out/legacy-deliveries/Part-6-production.zip`. Use these paths for any old documentation or saved manifests that refer to the original export location. Original hashes still apply. Historical restoration notes and earlier production files are preserved. See `out/legacy-deliveries/reconciliation.json` for the inventory at relocation.

## Permanent opening rule

Every new episode begins immediately on a moving picture with exactly one spoken word from one character. Perform it as a controlled raised-volume exclamation that catches attention without startling, clipping or losing headroom. It must precede every other word, breath, music cue, ambience and effect. The rest of the first two seconds belongs to the natural decay and deliberate silence. No card or pickup.

At 30 fps and 48 kHz verify frames 0–59 and samples 0–95,999 per channel. All other stems must be digital zero. The first possible other cue is frame 60, sample 96,000. Leave enough guard time for codec lookahead. Check the script, events, picture, captions, isolated take, all stems, float sum, 24-bit PCM and decoded AAC. Inspect attack, tail and both sides of the boundary. Audition separately and against normal dialogue, measure active level and true peak, and disclose any monitoring limitation.

## Production playbook

1. Study the local profile meals first, especially Venezuela at 7.7–9.3, Spain at 7.3–8.8 and Brazil at 5–6 under `/workspace/ref/profiles/cornfake_ai/`. Use actual moving footage. Then study the six refstyle clips in `/workspace/ref`, especially 5 at 38–40 (4:3 reaction) and 6 at 4.2, 6 and 10.9 (whole treatment, especially the hairline, locks, light and cloth). No reference figures or footage in the picture. Preserve the ambition of a 100× leap. Prove progress with matched renders, observed performances and honest limits.
2. Write a complete script, then a provisional board with real blocking. Stable IDs connect text, gaps, action and cameras. Audition recordings. Conform from samples once. Track 30 fps, 48 kHz, 1,600 samples/frame, exclusive ends. Speaker and visible cast are independent. Do not key a reaction to a line number.
3. Prove physical contact, eyelines, expressions, wardrobe, light and camera cuts in small multi-angle tests. Inspect a whole early audiovisual workprint. Keep it with its source. Name what failed, change the cause and compare the same moment. Render a fresh candidate, review every cut and handoff, listen through the encoded audio and inspect motion. Rebuild separately from the package only in tier 2, after the candidate is locked.
4. Protect earlier edits. Use a new episode folder, wrapper, mixer, manifests, cache mapping and output paths. Version or pin shared changes alongside the approved package. Keep novel performance, environment geometry, lighting and sound design in the episode. Vary the shot count, location and cast to suit the episode.
5. Keep each character to roughly 7,500 triangles. Keep poly counts low for all props, models and other assets.
6. Aim for a runtime of 50–60 seconds, with a hard limit of 60 seconds.

After prep run `python3 /workspace/tools/video_check.py partN --root "$PWD" --force` and repeat with `--deep --force` before either expensive render. Require exit zero and explicit PASS. Repeat after relevant changes.
See `/workspace/tools/video_check.md` for fresh runs, caching and failure replay.

## Executable map

Read `REPO_MAP.txt` before opening any source file, and run `python3 -B repo_map.py` if `python3 -B repo_map.py --check` fails.

N = 10 for the released film. Import modules by their flat names. For development select the single project-root `engine/` explicitly in the runner, wrapper and every tool. All future episodes start there. A released episode resolves its own sealed engine and packaged dependencies. For Part 10 this is `part10/frozen/engine/`. The wrapper and `part10/run` choose it automatically. Never edit it, point a new episode at it or fall back to a live engine if a snapshot is missing.

| Need | Source |
|---|---|
| Run and restore | `part10/README.md`, `build_part10.sh` and `part10/{run,prepare.py,release.py,storage.py,publication.py,package.py,rebuild.py,deliver.py}`. Parts 7–9 have their own wrappers and pinned cores. Part 6 uses `workflow/rebuild.py` and the original `shared/`. |
| Cast | `media/cast_sh2/{marv,gus,destiny}.glb` with original clips, `kit/glb.py` and `engine/{rig,players,paint,wardrobe,registry}.py`. Use the rigs for edits. Posed GLBs are inspection snapshots. |
| Editorial | `part10/{board,cut,readings,prepare}.py`, `engine/{sound,motion}.py`, `audio/mix_part10.py` and `part10/foley.py`. Takes are keyed by version, voice, delivery and alternate. |
| Stage | `engine/stage.py` creates EGL, shadows and textures. `part10/{company,tailor,acting,business,food,coupe,villa,play}.py` handle cast adaptation, clothing, performance, inventory, set, cameras, focus, lighting and heart geometry. |
| Review | `engine/{encode,review,check,snapshot}.py`, `part10/{preflight,smoke,gates,exhaustive,inspect_edit,eye_review,sightlines,performance_review,opening,render_proof}.py`. Check the actual module paths and never import a second identity such as `engine.paint` alongside `paint`. |
| Historical | `part5/` and `RESTORE_PART5.md` preserve the original car and curb. Only its graphics bindings in `part5/lib` enter the current build. |

**Adding a character.** Register explicitly in the episode roster before generating voices or rendering. `engine/registry.py` validates every callable and its arity together, names the ID, module and missing operations and rejects duplicates. `part10/characters/skip.py` is the first strategy, registered as T by `part10/roster.py`. Unregistered actors, including M, G, D, X and returning guests, follow the existing route. Keep episode blocking, cameras, sets and music in the episode.

| Operation | Contract |
|---|---|
| `paint(id)` | Install named textures and return materials. |
| `cast(id, materials)` | Return a rig adapter with head and texture handles. |
| `pose(row, frame)` | Read the world-space row and return the character’s pose. Rows start with anchor XYZ in metres, body and head rotations in degrees, then facial channels. |
| `build(batch, adapter, pose)` | Append posed body geometry to a `stage.Batch`. |
| `dress(batch, adapter, pose)` | Add clothes and accessories in the same space. |

The module owns its material, adapter and pose representations. `engine/control/paint.py` is historical measurement data from the pinned Part 7 control. Resolve it beside the selected paint module. The frozen control has the same bytes. Retain the original rigs and graphics bindings. Start from `Cast.pose` and source clips. Check walk sampling in `part10/company.py`, feet and gaze in `part10/acting.py`, and hand constraints in `part10/business.py`. Earlier standing fit is in Part 7. Part 8 uses SitCar with explicit seated legs. The head builder expects compatible topology, face maps and eye submeshes. New topology needs an adapter. Inspect hidden angles, hip, knee, shoe and prop clearances on actual chairs. The stage has no physics solver. Never import Part 5 scene or character modules in a new build because they write files.

## Continuity facts

### Current episode • Part 10, “Taken?”

Marv has studied how to ask Destiny to dance. When he sees how much her feet hurt, he offers her the first sit instead. The extra chair connects the promise Destiny kept to Gus with the one Marv makes to her.

#### Watch the release

The approved master is `out/part10.mp4`. Its SHA-256 is `95df0b345d82a5a6d42dc4ee152ba9c6a6c66299fc0c571b4ef33b92933f1dac`. Read `part10/SCRIPT.md` and see `out/part10/captions.srt` for the separate timed text. The movie runs 56.733333 seconds, 1,702 frames at 30 fps, with 39 shots and 21 dialogue cues. Picture is 720 × 1280, four samples per pixel, BT.709 H.264 High, yuv420p. Sound is stereo AAC-LC at 48 kHz. Count from zero. These viewing ranges include both endpoints. JSON ends are exclusive.

**Watch 1120–1701 with sound** for the whole invitation, especially 1310–1701 for her reaction, her sister’s intervention and both questions. **Watch 1462–1701 again silently** for the vacant chair, Skip’s approach, Gus turning and Marv’s gaze. The exact eight-second excerpt is `out/part10/ending.mp4`. Inspect 1594, 1607, 1608, 1620, 1653 and 1701 together. For Gus’s unfinished business, see 0–72 and 842–1022, with sound and then silently.

| Frames | Continuity |
|---|---|
| 0–72 | Continue Part 9’s shared look, red heart still rising. Destiny calls “Places!” over Gus. Guests cross the roughly 4.88 m sightline at 35–43. He keeps the double. |
| 73–402 | Marv wants to ask Destiny to dance. He watches Clavicular and Hexumlite to learn how to pick up women. Neither appears. He takes notes. |
| 403–595 | Destiny shifts off a sore heel while managing lunch and flowers. Marv forgets how to read when she smiles. Gus tells him to skip the class. |
| 596–841 | Two suits before the bare shoulders. Skip skipped school. It’s Saturday. He just wants to break the rules. Gus checks the jeans and flip-flops. Skip grins. |
| 842–1022 | The place beside the man in ivory is really Gus’s. They turn about 0.52 m apart. The priest lifts his hand at 962 and the row rises at 989. Neither man gets a word out. |
| 1023–1119 | Marv rehearses a dance invitation. The bride and maid of honour process. He notices Destiny’s feet. |
| 1120–1309 | “May I have the first sit?” He opens his free hand over the aisle chair at 1204–1235. The wide at 1236–1265 shows them together. |
| 1310–1461 | Destiny looks up before she smiles. Her sister reaches for her at 1366. Destiny asks “Save it for me.” She leaves to help her sister. |
| 1462–1593 | Skip bends in to ask “Taken?” at 1499. Marv answers “Yeah.” at 1519. Gus turns at 1546. “Are you?” starts at 1566. |
| 1594–1701 | Marv turns through a blink at 1607–1608, looking screen left toward Destiny. “God, I hope so.” starts at 1620. Speech ends at sample 2,645,760, 55.120 s. Stay on his face for the last 1.61 seconds. The wedding continues. |

#### Where to resume

Saturday afternoon at Villa Rosa. The four o’clock ceremony has begun. Exact local time remains open. The bride has entered. Vows and reception are still unseen. Retain the limestone loggia, paved approach, book table, garden, flowering pergola, string lights and cane chairs. B is Destiny’s sister in white. D is the maid of honour in fitted teal with gold jewellery, long dark hair and white and pink flowers. P is the priest. Destiny is back with her sister. She asked Marv to save a chair. They have never kissed, agreed to exclusivity or settled what they mean to one another. The rumour in Part 9 is unsubstantiated.

The extra ribboned seat by the aisle is still empty. At Z 14.66 m, the chair centres in increasing X are spare 0.813, Marv 1.450, Gus 2.087, X 2.724 and S 3.361. Seat height is about 0.50 m. The row is seated again. The man in ivory is the unnamed ex of both Gus and Destiny. Preserve his curls, shaped beard, earring, grey-green eyes, clove shirt and small red boutonnière. His girlfriend in blue remains beside him. No completed greeting, private conversation, handoff, breakup, new proposal, reconciliation or confrontation. His feelings remain open. No cab booking or trip has been established.

Use frame 1701 of `part10/animation.json` and `part10/cameras.json`, plus `part10/acting.py` and `part10/sightlines.py`. Acting anchors in metres are M (1.445, 1.219, 14.698), G (2.084, 1.216, 14.699), X (2.718, 1.215, 14.699), S (3.355, 1.217, 14.700), D (0.469, 1.511, 16.119), B (−0.229, 1.550, 15.861), P (−0.686, 1.621, 16.470) and T (−0.617, 1.641, 13.147). The last camera is at (1.331, 1.231, 15.511) aimed at (1.443, 1.182, 14.746), 34° vertical. Destiny is about 1.70 m from Marv’s eyes, offscreen. The camera holds on him.

Marv still carries the Sunbird bag with two singles and keeps the receipt in his deep petrol pinstripe jacket. Destiny has her separate wrapped single and her bouquet. Gus in plum check holds the double, extra pickles, two bottom buns because the man he loves hates seeds. Nobody has eaten on screen. Both men retain fitted trousers, white folded collars, gold pocket squares, dark shoes and silk ties bearing NO / PLANS / TODAY in ivory with gold rules. Slogan shirts stay off. Neither man ever wore the borrowed ring. The ring engraved “Forever yours... Gus” and borrowed navy dinner jacket stay locked in the trunk. Keep the pink coupe, brown interior, Gus at +X, Marv at −X, nose at +Z.

Skip (T, marius) has moved away from the chair. His working name is never spoken. He is an adult wedding guest with a short dense curl cap, glasses pushed up, heavy expressive brows, prominent nose, broad chin and a huge grin. Bare rounded shoulders taper to a low lettered waistband, belt, loose black denim and black flip-flops. The shrug, pocket entry and thigh brace belong to him. His performance and lines are original recordings. Keep local visual studies local.

#### Production anchors

Marv is jean, Gus javert and Destiny eponine. All voices use raea 0.1.14. X remains silent. Keep the editorial names Clavicular and Hexumlite. Delivery used “Clavicular and Heck sum light”. The approved short exchange uses `p10-taken-16` and `p10-yeah-1`, 23,040 samples each. The new reply starts promptly. Gus’s question and Marv’s final line keep their original clock.

See `part10/README.md`, `out/part10/production_report.md`, `out/part10/verification/review-notes.txt` and `part10/storyboard/Illustrated.pdf`. The production package is `out/part10/Part-10-production.zip`. The approved master is separate. Use `out/part10/delivery/INDEX.md` and `out/part10/verification/reproduction.json` to navigate the delivery and check the isolated rebuild. Part 10 always restores from `part10/frozen/engine/`. Continue development in the sole live root `engine/`.

### Reusable production from Part 10

For Part 11 and later, use **only the project-root `engine/` for development**. Keep the approved `part10/frozen/engine/` read-only. `part10/run` shows how to select a single flat import path. New episodes use their own paths, roster, data, mixer and wrapper. Validate `__file__` in the renderer, checker, mixer, export and restore. Keep the five-operation registry in the engine and the role in the episode. Retain the existing path for all legacy actors. See the executable map. The original seam proof used Part 9 Marv at 62, 840 and 1450 in clean processes, 720 × 1280, MSAA 4. All three raw RGB pairs matched. Seventeen live and frozen Part 10 renders also matched exactly. At approval seal an independent copy of the exact reviewed engine, verify its full manifest and leave it alone permanently. A release must restore offline without the live engine or previous episode.

**Every future opening** starts with a single projected exclamation. Frames 0–59 and samples 0–95,999 per channel at 48 kHz contain exactly one word by one character, the natural decay and the intentional silence. It must precede all other sound. Measure the active level against the rest of the dialogue. Check headroom, AAC lookahead and the other stems separately. Use `part10/opening.py` and the evidence in `out/part10/verification/{opening,attack}.json`. In Part 10 “Places!” occupies [0,42240) samples. Its encoded level is 3.97 dB above median dialogue and its true peak is −2.42 dBTP. The next decoded signal over −120 dBFS starts at 98,550. Avoid a pickup at the boundary.

**Cast.** The 20 characters range from 6,275 to 8,157 triangles for the primary exports. Skip has 7,865. Check `media/cast_part10` and `media/part10/{front,offer,sightline}.glb`. All characters share the unrounded control and saturated texture midpoint, brought 28% back toward the control and rounded once. The patch measures about RGB 210, 81, 76. Preserve `midpoint_texture()` as a comparison. Keep the individual iris colours M (132,100,62), G (126,180,222), D (100,156,94), X (105,138,132), T (148,172,164), rings, fibres, glints and pupils. Keep Marv’s corrected outward eye centres, 61-sample ten-row scalp, return edge, temples and eight locks. Keep Gus blond with deeper warm skin on the face, neck, ears and hands. Maintain both local outer lip texture corrections. Check `out/part10/comparisons/{eyes.png,faces.png,matched.jpg,skip-local.jpg}`, including the final gaze in the actual light.

**Timing and mix.** Keep 1,600 stereo samples per frame, alternate takes and trimmed sample counts. An alternate’s punctuation affects its cache key. The editorial text controls captions. In the revised “Yeah.” the first sustained energy is 20 ms into the cue, down from 260 ms. Compare short words in context and in narrow-band mono. Speech recognition recovered the final exchange, with lower confidence on “Taken?”. The production client lacked direct audio monitoring. Use listening wherever available. The waltz is synthesized in `audio/mix_part10.py` with `part10/reference/garden.wav` and timed material sounds. Four float32 stems sum exactly to the float premix. The 24-bit bus uses +1.15 dB and a 0.79 limiter with 4 ms attack and 80 ms release. The master measured −15.2 LUFS, −2.4 dBTP and zero sample delay in all three windows. The continuous encode needs no Part 9 splice.

**Restore and inspect.** Read `part10/README.md` and `out/part10/production_report.md`. On this host use CPython 3.14.10, the pinned runtime and bindings, EGL desktop OpenGL, FFmpeg and FFprobe 6.1.6 with libx264 and AAC, DejaVu and Blender 5.3.1. Use the same Intel Iris Xe and Mesa 26.2.8 for an exact match. An isolated restore extracts a verified ZIP into an empty local tree, checks every hash, removes derived targets, builds offline and compares the candidate with the approved hash before isolated promotion. Review `out/part10/verification/reproduction.json` and `restore.log`. Protect the master, archive and local delivery. `AGENTS.md` is optional. Do not copy a file from a historical delivery to replace a missing project file.

In an isolated working copy, or with the correct episode number substituted in a new production, use the following sequence. Keep released outputs untouched.

```bash
export PATH=/workspace/venv/bin:$PATH OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
bash build_part10.sh prep
python3 /workspace/tools/video_check.py part10 --root "$PWD" --force
python3 /workspace/tools/video_check.py part10 --root "$PWD" --deep --force
sh part10/run part10/test_preflight.py -v
sh part10/run part10/smoke.py
sh part10/run part10/gates.py
sh part10/run part10/exhaustive.py
bash build_part10.sh turn
bash build_part10.sh fit
W=288 C=4 L=quick sh part10/run part10/play.py 0 1 39 438 725 824 925 952 1219 1352 1502 1522 1608 1701
bash build_part10.sh clip 1462 1702
```

Restores run `out/part10/checker/tools/video_check.py`. Require explicit PASS from both forced runs. A mid-film start needs depth testing before the first shadow pass. Check two consecutive frames. Widths are divisible by 18. Clip ends are exclusive. Use `voices` and `approve` only for recording and locking takes in a new production. Make and preserve a complete early `workprint`. The default `bash build_part10.sh` creates and checks a full-size candidate and stops. Review with `sh part10/run part10/inspect_edit.py out/part10/candidate.mp4`, `sh part10/run part10/eye_review.py`, `sh part10/run part10/sightlines.py`, `sh part10/run part10/performance_review.py out/part10/candidate.mp4` and `sh part10/run part10/opening.py out/part10/candidate.mp4`. At the explicit approval gate compare named hash, sidecar and bytes again. Follow the ordered release commands above. Keep the packed copies of both guides byte-identical to their release versions.

### Historical episode • Part 9, “Like You Always Do”

The following account ends at Part 9’s cut, before Part 10’s interruptions and seating.


Read `part9/SCRIPT.md` and watch `out/part9.mp4` with sound. The master is 57.033333 seconds, 1,711 frames at 30 fps, 33 shots and 19 dialogue cues. Picture is vertical 720 × 1280, 4× MSAA, BT.709 H.264 High. Stereo AAC is 48 kHz. The separate captions are `out/part9/captions.srt`. The approved SHA-256 is `172398039a25baa5296a5e92fd0718f263747edf73628d134f34b92c8c74b03d`. Count from frame zero. The viewing ranges here include both endpoints. JSON ends are exclusive.

**Watch 1138–1710 with sound for the entire seat arrangement and recognition.** Start at 1324 for the double and the friends’ last exchange. Watch 1489–1710 again without sound to check screen direction. The important cuts are listed below.

| Frames | What happens |
|---|---|
| 0–289 | The pink coupe has just stopped at Villa Rosa. The two men walk in wearing the suits. A guest in coral and her date attract their attention. Marv asks if everyone is hot. Gus includes the priest. |
| 290–586 | Destiny fixes her sister’s veil. Marv’s attention settles. Gus asks about the talk surrounding her. |
| 587–889 | Marv’s declaration runs in four breath groups beginning at 608, 665, 744 and 802. Preserve the exact words in the script, including “is ran through”. His tenderness is sincere. The story gives no independent evidence for the rumour. Keep the silence after “forever”. |
| 890–1137 | Destiny notices Marv. He offers a regular cheeseburger because she might have missed lunch. She had a mint. The parcel is shared on 1037–1049, hers from 1050. She says “You remembered.” She retains her bouquet. |
| 1138–1323 | Destiny says she saved Gus a seat beside her ex. Gus corrects her with “Our ex.” Destiny says the man’s girlfriend is signing the book. |
| 1324–1488 | Gus checks his plum lapel while holding the separate double. He asks “How do I look?” at 1385. Marv’s “Like you always do” begins at 1439 and ends before 1476. It pays off the menswear scene in Part 7. No further speech. |
| 1489–1540, 1541–1592 | A view over Gus’s shoulder establishes the table across the terrace. A guest clears the sightline. The woman in blue signs the book beside the man in ivory. |
| 1593–1648 | Hold on Gus looking screen right. He stops moving with the extra burger still in hand. |
| 1649–1695 | The 47-frame push toward the man includes his blink at 1671. He looks up and left, within one degree of Gus at the cut. |
| 1696–1710 | Gus starts to smile as a small faceted red heart rises from his plum lapel. Exact reciprocal gaze on 1704–1710. The wedding continues around them. Cut on that first shared look. |

**Story as of the Part 9 cut.** It is Saturday at Destiny’s sister’s wedding, scheduled for four. The exact arrival time remains open. The location is Villa Rosa, with a paved approach, flowered pergola, open garden loggia, guest book and rows of chairs. The ceremony and reception had yet to be shown at that cut. The men are about 4.88 metres apart. No greeting, approach, conversation, handoff to the ex, reconciliation or confrontation has happened. His return look shows recognition. His feelings and the circumstances of Gus’s earlier proposal remain open. The new girlfriend is present. No breakup, booked cab or trip has been established.

Destiny is the same woman Marv fell for at the club. She is the maid of honour. She remembers the seat she offered in Part 6 in exchange for Gus giving sleeping Marv a goodnight kiss. That arrangement is confirmed, actual seating still unseen. Marv thinks of her as his girl. They have never kissed and have never agreed to exclusivity. Her response to lunch can be warm without resolving the relationship. The man she and Gus both call their ex remains unnamed. His code is X. He has dark curls, a shaped beard, an earring, grey-green eyes, an ivory dinner suit, dark clove shirt and a small red boutonnière. S is his girlfriend in blue. B is the bride in white. D wears a fitted teal dress, long dark hair and gold jewellery, carrying a bouquet of white and pink flowers.

**Objects and wardrobe.** Marv retains the Sunbird bag with two singles for himself and Gus and the receipt inside his deep petrol pinstriped jacket. Destiny has her single. Gus still holds the separately wrapped double with extra pickles and two bottom buns because the man he loves hates seeds. No burger has been eaten on screen. Keep the borrowed navy dinner jacket and diamond ring engraved “Forever yours... Gus” locked in the trunk. Neither man wears it. Keep the pink coupe, brown interior, Gus at +X, Marv at −X and nose at +Z. Gus wears plum check. Both suits have fitted trousers, white folded collars, gold pocket squares, dark shoes and dark silk ties with ivory NO / PLANS / TODAY lettering and gold rules. Both slogan shirts remain off.

**Faces and eyes.** Use `part9/core/paint.py`, `part9/core/players.py`, `part9/company.py` and `part9/reference`. All 19 characters share one red sclera. The original equal-weight control remains in `midpoint_texture()`. In the confirmed Part 9 look, move the unrounded midpoint 28% toward the pinned Part 7 control, then round once before lighting. The measured patch is about RGB 210, 81, 76. The earlier Part 8 reference is about 216, 68, 65. The iris is separate. Marv is hazel (132, 100, 62), Gus light blue (126, 180, 222), Destiny green (100, 156, 94). Preserve the individual guest colours, shaped lids, radial fibres, dark limbal rings, pupils, catchlights, gaze and blinks. Marv’s mapped centres moved out about 1.65 and 1.10 mm. Keep his 61-sample, ten-row scalp, return edge, temples and eight swept locks. Gus retains his blond hair and deeper warm skin on face, neck, ears and hands. Both men have a local texture correction at the outer lip edge. Check `out/part9/comparisons/eyes.png`, `marv-gaze.png`, `M-repair.png` and `G-repair.png` alongside the approved master.


### Restoring historical Part 9

Use `part9/README.md`, `out/part9/production_report.md` and `out/part9/Part-9-production.zip`. The pinned control is in `part9/control`. Its cast used 6,345–7,988 triangles. The small heart used 96 triangles and 15 logged poses. The mix used `v1_b_gentleshape.wav` and `garden.wav`, +2 dB and a 0.79 limiter with 4 ms attack and 80 ms release. Its master measured −15.9 LUFS, −2.0 dBTP and zero lag. For this historical edition keep `part9/assemble.py` and the saved x264 lookahead. It keeps the first 1,649 frames, joins a separate 62-frame ending at a keyframe and repeats the audio remux. Preserve `out/part9/verification/reproduction.json`, the release sources and `out/part9/delivery`.

### Earlier continuity and preserved editions

- Part 5 introduces Destiny and establishes that Gus proposed to her ex. Part 6 covers the seating offer. In Part 7 the fitting at Felix Fine Menswear gives Marv’s line “Let him think you always look that good.” Check `part7/SCRIPT.md` and `out/part7.mp4` frames 1438–1797 with sound, especially the tie at 1633, both suits at 1666 and the nod. The ginger cat was last seen at home. Keep Part 5 frozen, `shared/` and Part 6 unchanged and the pinned Part 7 core, cat-before-clock release and other editions intact.
- Part 8, “The Fourth Burger”, runs 1,729 frames, 57.633 seconds, 37 shots and 27 dialogue cues. Read `part8/SCRIPT.md` and watch `out/part8.mp4` frames 1017–1728 with sound for the Sunbird pickup, especially 1369–1728. The receipt goes into Marv’s jacket at 1268–1301. The fourth burger arrives at 1302–1323. Gus explains his plan, touches the plum lapel and says “I’ll get her a cab.” The service window shuts. The move to the wedding takes place between episodes.
- Preserve `out/part8-versions.md` and the two Part 8 editions. The main opening is “Wait, mister!” at 0–18. The companion at `out/part8-knitter.mp4` starts “Wait, knitter!” at 0–15. Gus speaks at frame 20 in both. Both movies predate the live per-character iris code and retain their shared iris. For historical proof use the recorded archive sources. The main and alternate packages and deliveries stay in `out/part8/` and `out/part8-knitter/`. Each restores to its own tree as `part8`. See `part8/README.md` for their commands. Use `part8/tailor.py` for the seated waist and trousers, `part8/business.py` for the service window contacts, `part8/coupe.py` for cabin grips and `part8/diner.py` and `district.py` for Sunbird.
