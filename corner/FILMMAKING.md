# The Corner • start here

Working root is `/workspace/corner`. Episodes use Python, ModernGL and FFmpeg. Part 25, “Feel the Burn”, is the latest released episode. Its card is `films/part25.md`. The sole live development engine is `engine/`. Work in `episodes/partN/` and use `library/` for shared assets. Read the episode number from the heading of `episodes/partN/EPISODE.md`.

**Keep this file current.** Update the Continuity facts block below (latest episode, script, master SHA-256, source commit) after verification. An unapproved candidate edits neither this file nor `PLAN_NEXT.md`; keep findings in `episodes/partN/checks/review-notes.txt`. If this file disagrees with code or episode files, trust the code. Shared production rules live in `CONTRACT.md`.

## Two separate sessions

For planning, use `PLAN_NEXT.md` as written. Before the first question read only the latest released episode card (`films/partP.md`), not this whole guide. Ask one necessary creative question in ordinary chat and end the turn. No widgets or background investigation during the interview. Silence grants no permission. After the interview read `PROMPT_TEMPLATE.md`, follow the planning instructions, and save the prompt. Preserve the separation between planning and production.

For implementation, give that saved prompt to a fresh session. Apply the workspace make-the-film skill through the checked review candidate in steps 1–4. Step 5 follows explicit approval of the exact full candidate SHA-256. No chat history is required. Check the actual moving references and ending. Keep the approved master and archived episode immutable. Keep all work local. No uploads, attachments, publication or remote pushes.

## Release gate

Review and release are two tiers; the gate is the exact candidate SHA-256. Tier 1 may re-render `episodes/partN/candidate.mp4` at the master resolution as often as needed. Every render rewrites `episodes/partN/candidate.sha256` after both forced preflights and the full check. Present the candidate path, sidecar path and full SHA-256, then stop. Leave both guides untouched and keep findings in `episodes/partN/checks/review-notes.txt`. Release stays locked until the user names that exact SHA-256 in chat. Silence, praise, approvals of earlier candidates or comments never authorize release. A comment starts another iteration, which re-renders, rewrites the hash and stops again.

Commit the source before promotion. Follow Tier 2 in `CONTRACT.md`. Repeat the read-only gate after approval and stop on any mismatch. Verification runs on the approved bytes.

**Exit 10 pauses for the guides.** Complete `episodes/partN/EPISODE.md` (at most 15 lines) with title, source commit, paths, hash, frames, duration, cast, wardrobe, objects and owners, ending and continuation. Update Continuity facts below. The series index and planning number are optional and independent of delivery. Resume with the same release command. It commits the movie, card and checks under `films/`, removes work and generated stills, then archives the sources in `../archive/corner/partN/`.

## Permanent opening rule

Every new episode begins immediately on a moving picture with exactly one spoken word from one character. Perform it as a controlled raised-volume exclamation that catches attention without startling, clipping or losing headroom. It must precede every other word, breath, music cue, ambience and effect. The rest of the first two seconds belongs to the natural decay and deliberate silence. No card or pickup.

At 30 fps and 48 kHz verify frames 0–59 and samples 0–95,999 per channel. All other stems must be digital zero. The first possible other cue is frame 60, sample 96,000. Leave enough guard time for codec lookahead. Check the script, events, picture, captions, isolated take, all stems, float sum, 24-bit PCM and decoded AAC. Inspect attack, tail and both sides of the boundary. Audition separately and against normal dialogue, measure active level and true peak, and disclose any monitoring limitation.

## Production playbook

1. Study the local profile meals first, especially Venezuela at 7.7–9.3, Spain at 7.3–8.8 and Brazil at 5–6 under `/workspace/ref/profiles/cornfake_ai/`. Use actual moving footage. Then study the six refstyle clips in `/workspace/ref`, especially 5 at 38–40 (4:3 reaction) and 6 at 4.2, 6 and 10.9 (whole treatment, especially the hairline, locks, light and cloth). No reference figures or footage in the picture. Preserve the ambition of a 100× leap. Prove progress with matched renders, observed performances and honest limits.
2. Write a complete script, then a provisional board with real blocking. Stable IDs connect text, gaps, action and cameras. Audition recordings. Conform from samples once. Track 30 fps, 48 kHz, 1,600 samples/frame, exclusive ends. Speaker and visible cast are independent. Do not key a reaction to a line number.
3. Prove physical contact, eyelines, expressions, wardrobe, light and camera cuts in small multi-angle tests. Inspect a whole early audiovisual workprint. Keep it with its source. Name what failed, change the cause and compare the same moment. Render a fresh candidate, review every cut and handoff, listen through the encoded audio and inspect motion.
4. Protect earlier edits. Use the forked wrapper, mixer hooks, local manifests and output paths. Commit shared changes with the episode sources. Keep novel performance, environment geometry, lighting and sound design in the episode. Vary the shot count, location and cast to suit the episode.
5. Keep each character to roughly 7,500 triangles. Keep poly counts low for all props, models and other assets.
6. Aim for a runtime of 50–60 seconds, with a hard limit of 60 seconds.

### Iteration

* Under directed-v1, after the map and Git check, run `corner fork N` and follow [DIRECTING.md](DIRECTING.md) and [CONTRACT.md](CONTRACT.md). Start the provisional board in `episodes/partN/cues.json`. Let prep resolve the edit, cameras and acting from the locked readings. Preview one beat with `corner direct N preview ID`. Keep the generated player and use its live rows and lenses in episode staging.

* After the repo map, start with `corner inspect FILE.py --outline` and request `--symbol NAME`, `--callers NAME` or `--changed` as needed.
* Use `corner verify N --changed` during development. Follow `CONTRACT.md` for fresh `--only standard,episode` before expensive renders and after relevant changes. This includes both forced probes. Require exit zero and explicit PASS. The candidate build runs full verification. `corner verify N` repeats it.
* Use `corner review N --shot ID --sheet` or `--changes` for fixes. Read measurements with `corner evidence N --check-audio`. Before replacing a checked cut, `corner evidence N --archive-iteration LABEL` saves a comparison copy. Keep the required sources and notes separately. Still watch and listen through the entire encode.

## Executable map

Read `REPO_MAP.txt` before opening any source file, and run `python3 -B repo_map.py` if `python3 -B repo_map.py --check` fails. It covers the engine and the newest forked episode, `corner fork` rebuilds it, and its footer lists the links an import search misses.

Use `/workspace/venv/bin/python3` and the project engine. Reproduce an old episode in a separate checkout of its source commit with the local inputs. Leave the working branch in place.

| Need | Source |
|---|---|
| Run | Use the episode runner and release settings with the workspace Python environment. |
| Cast | `engine/ensemble/`, `library/cast/` and `episodes/partN/craft.py` for adapter overrides. Posed GLBs are inspection snapshots. |
| Editorial | `engine/{voicebank,directed,soundstage}.py`, `episodes/partN/{voices,cues}.json` and `episodes/partN/mix.py`. Takes are keyed by engine version, voice, delivery and alternate. |
| Stage | `../archive/corner/part15/part15/{locations,room,play,table_render}.py`, `../archive/corner/part15/part15/characters/episode.glsl` and `engine/look.py` handle sets, contact, cameras, lighting and rendering. |
| Review | `engine/{production,pose_checks,screening,check,presets}.py`. Verify live imports and avoid loading any engine module twice. |
| Historical | `../archive/corner/part5/` preserves the original car and curb. Use ModernGL from the workspace environment. |

**Adding a character.** Name actors in cues.json and register new adapters in craft.CAST before generating voices. `engine/registry.py` validates every callable and its arity together, names the ID, module and missing operations and rejects duplicates. `../archive/corner/part12/part12/roster.py` retains Skip (T) and Tanner (X) and adds Mom (Y), Dad (Q) and the groom (H) from `../archive/corner/part12/part12/characters/{mother,father,husband}.py`. The engine supplies voices for Marv (M) and Gus (G) only. Give every other speaker, including Destiny (D), a Phonon voice in the episode voice bank before generating takes. Keep episode blocking, cameras, sets and music in the episode.

| Operation | Contract |
|---|---|
| `paint(id)` | Install named textures and return materials. |
| `cast(id, materials)` | Return a rig adapter with head and texture handles. |
| `pose(row, frame)` | Read the world-space row and return the character’s pose. Rows start with anchor XYZ in metres, body and head rotations in degrees, then facial channels. |
| `build(batch, adapter, pose)` | Append posed body geometry to the supplied `model.Mesh` or its subclass. The player packs the mesh after dressing and detail work. |
| `dress(batch, adapter, pose)` | Add clothes and accessories in the same space. |

The module owns its material, adapter and pose representations. `engine/control/paint.py` is historical measurement data from the pinned Part 7 control. Resolve it beside the selected paint module. Retain the original rigs and graphics bindings. Start from `Cast.pose` and source clips. Check walk sampling in `../archive/corner/part12/part12/company.py`, feet and gaze in `../archive/corner/part12/part12/acting.py`, and hand constraints in `../archive/corner/part12/part12/business.py`. Earlier standing fit is in Part 7. Part 8 uses SitCar with explicit seated legs. The head builder expects compatible topology, face maps and eye submeshes. New topology needs an adapter. Inspect hidden angles, hip, knee, shoe and prop clearances on actual chairs. The stage has no physics solver. Never import Part 5 scene or character modules in a new build because they write files.

## Continuity facts

The latest released episode is Part 25, “Feel the Burn”. See `films/part25.md`.
Master `films/part25.mp4`, SHA-256 `a787c7ea1349f59d22b1d614afa2f6327761a4e50055c6e1f80571ebde1c71de`, script `../archive/corner/part25/SCRIPT.md`.
On Marv's birthday, at home, he does push-ups in his midnight-blue tux and right earpiece to a trainer's video on a laptop on the bedroom floor. The video stays unseen. When the trainer rips the client's clothes off, Marv says “Okay”, takes a small unlabelled white bottle from his trouser pocket and shakes a dollop onto his left palm. Gus, in plum check over cream, walks in singing “Happy birthday to you” with a small iced cake and one lit candle. The song dies on “you”. Marv's lotion hand stays behind his back.
Gus shows the target on his phone: the trainer, grinning in a lime tank top, thumbs up. “Never seen him before.” The laptop calls “Feel the burn!”, Gus looks down and Marv shuts the lid with the toe of his shoe. The cake stays in the bedroom.
At blue hour the pink NO PLNS coupe is parked down a narrow old-town street, nose toward the client's house, both men belted, Marv at the wheel. Two silhouettes stretch behind a sheer curtain in the ground-floor window. “Okay.” Marv sets his pistol on the dash, muzzle toward his door. It is never aimed or fired. Then the same bottle, one shake over his palm. Gus, not turning his head: “Put the lotion down, Marv.” Hard cut.
Nobody says what the lotion is for. The trainer's name, the client and the mission's purpose remain open. The aerobics loop and the spy pulse are original, in `../archive/corner/part25/mix.py`. Gus's sung line is tuned from his own spoken take by `../archive/corner/part25/song.py`.
Part 25 source commit `b57d1b8456f2cf48a66287c09f62c641b37cb823`.

Part 24, “The Drop”, is a separate assignment. See `films/part24.md`.
Master `films/part24.mp4`, SHA-256 `f4d76d969d7a584ce61ff185df0c15b1721f9ab89ec2954af96a73c2233631b6`, script `../archive/corner/part24/SCRIPT.md`.
At the club rail, a regular in an olive polo orders Gus and Marv to clap. The vault key card is under his drink. The dancer in garnet sequins knows nothing about the handoff. When she lands, the audience erupts in applause. The regular takes a sip and Gus slips the striped card into his jacket. The tumbler comes down on bare wood. Gus leans in. “Marv. Tip her. That drop just got us the key card.”
Marv tells Gus, “She’s doing a great job, but I’m on a budget.” Marv lifts the edge of a bill, praises her and smooths the bill back into his oxblood bifold. Gus watches him tuck the wallet inside his left lapel. “I’m not paying for anyone’s college tuition tonight.” Marv turns back to the stage, grins and applauds with empty hands. Two full claps, then a hard cut on the third contact.
Gus keeps the vault key card. Marv keeps every dollar. We never see the vault. The movers’ payment and destination remain open.
The music starts with `neon_drive_bed.wav` and switches to `skyline_car_song.mp3` on the landing. Both tracks are in `../archive/corner/part24/media/`.
Part 24 source commit `68d7060b63ae3370dc4bec0077e7150d685e65bd`.

Part 23, “Keep Your Distance”, is a separate assignment. See `films/part23.md`.
Master `films/part23.mp4`, SHA-256 `0722d788bd9067825787df4021e55a01990cf24eddd2cf9e0fe6e74483fa6185`, script `../archive/corner/part23/SCRIPT.md`.
Marv and Gus are secret agents posing as movers on a fresh assignment to follow an older man when he leaves his apartment. They wear matching washed blue work jackets with stitched hand trucks, sturdy trousers and rubber soles. Neither wears a headset. Gus slips the surveillance print under the work order and leaves the clipboard with the quilted hand truck in the recess.
Gus says, “Nobody questions a mover.” The resident in the mustard cardigan immediately asks about moving his sofa. He accepts Marv’s five-thousand-dollar bid. Marv’s smile dies. “I was only joking.” The man answers, “I wasn’t.” Gus backs out first. A splayed foot catches in the doorway. They lose the inch they gained, back in farther, square the oxblood sofa and get it through. The man offers encouragement from behind them. Only the two movers carry it.
On the stairs Gus looks past Marv and says, “He’s following us.” The resident waits one pace behind Marv with his cup and saucer. Marv tells Gus, “Good. Don’t let us get away.” The movers struggle down one more step. The man takes one light step. Cut on the clink. Their cover holds. Payment and the man’s destination remain open. The Bellevue case is unchanged.
The original score “At Their Service” in `../archive/corner/part23/mix.py` ends on “Done.”
Part 23 source commit `cf5d7b79f6ece419ccaf6d7c2eaa76e1642b0170`.

Part 22, “Use the Voice”, is a separate assignment. See `films/part22.md`.
Master `films/part22.mp4`, SHA-256 `e64249bdc9cbd78a62389835450534a6cbdbd037021a5e6218406c26b53eef1c`, script `../archive/corner/part22/SCRIPT.md`.
On a separate day at home, Marv calls Gus on the emergency channel about his missing ginger tabby. Marv is in his midnight-blue tux with the right earpiece. Gus is heard only. The cat last slept on Marv's chest for two naps. “Meatball” is a pet name.
The seal of a fish-labelled tin breaks. The cat races in from screen left and sits by the empty bowl on the right. Marv lands on his backside holding the upright tin. The cat ignores “Kitty?” and turns both ears at the next little tick of the lid. Cut. The cat's hiding place stays unknown.
The hotel job and earlier assignments remain open. “Nine Lives” is the original instrumental in `../archive/corner/part22/mix.py`.
Part 22 source commit `676325167f52f930472c4c5ba5746ee9f9c4f075`. Earlier notes are in `../archive/corner/early/episodes/FILMMAKING-ARCHIVE.md`.

Part 21, “Wait for the Flush”. See `films/part21.md`.
Master `films/part21.mp4`, SHA-256 `de29c5c6e9281d44d7582e35472ddf745aa0f5787ba8b034d32212c4132b4502`, script `../archive/corner/part21/SCRIPT.md`.
At the Hôtel Bellevue, Gus monitors from the passenger seat of the parked pink coupe. The driver's seat is empty. Marv waits fully dressed on a closed lid with his right earpiece and telescoping applicator. He uses the noise from the adjoining stall to clip a live bug to a metal foot of the courier's brass-cornered tan case. Gus lifts the headphone cup away.
After the flush, the courier's oxblood shoes shuffle apart. A tiny squeak. Marv blows the paper away for a beat. He inhales, it swings back into his nose and he clamps a hand over his mouth. Hard cut as his torso bucks. The courier remains seated and unaware. The bug stays on the case. Marv has the empty applicator.
This hotel assignment is separate from the flower stall. The florist kept the signed pad. Marv pocketed the red microfilm pen and his pistol stayed holstered. The photographer and film contents remain open.
“Do Not Disturb” is the original instrumental in `../archive/corner/part21/mix.py`.
Part 21 source commit `8f9b0a2dc6ec31a342ce5362e892fe8d8feb45b9`. Earlier notes are in `../archive/corner/early/episodes/FILMMAKING-ARCHIVE.md`.

Part 20, “Standing Anywhere”, is a separate assignment. See `films/part20.md`.
Master `films/part20.mp4`, SHA-256 `c28caebe0f1a4df49884b49c214e54b4e5d6b31cfd0dc808a7a0796d6f5ea5c2`, script `../archive/corner/part20/SCRIPT.md`.
Marv and Gus are following a grey van in the agency’s pink NO PLNS coupe. Marv refuses to text and drive. Each message from his girlfriend stops him somewhere new, first on an old-town street, then in a back alley and finally on a highway shoulder. She asks him to call. The van gets away. She answers his long message with “K.”
Marv tosses his phone onto bare gravel, shoots it once and puts the pistol back inside his tux. Nobody is hurt. His right earpiece stays quiet. The coupe is parked with its hazards blinking. Gus takes his own ringing phone from his breast pocket, reads it and holds it out. “It’s for you.” Marv looks at him and leaves the phone in Gus’s hand. Hard cut on the ring.
Standalone. She is heard once and never named or seen. The argument, whether Marv takes the call and the van’s destination remain open. The original pulse in `../archive/corner/part20/mix.py` ends at the first typing dot.
Part 20 source commit `8f9b0a2dc6ec31a342ce5362e892fe8d8feb45b9`.
