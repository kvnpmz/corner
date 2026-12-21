# The Corner • start here

Working root is `/workspace/corner`. Episodes use Python, ModernGL and FFmpeg. Part 19, “Cover Me”, is the latest released episode. Its card is `films/part19.md`. The sole live development engine is `engine/`. Work in `episodes/partN/` and use `library/` for shared assets. Read the episode number from the heading of `episodes/partN/EPISODE.md`.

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

* After the repo map, start with `corner inspect FILE.py --outline` and request `--symbol NAME` or `--changed` as needed.
* Use `corner verify N --changed` during development. Follow `CONTRACT.md` for fresh `--only standard,episode` before expensive renders and after relevant changes. This includes both forced probes. Require exit zero and explicit PASS. The candidate build runs full verification. `corner verify N` repeats it.
* Use `corner review N --shot ID --sheet` or `--changes` for fixes. Read measurements with `corner evidence N --check-audio`. Before replacing a checked cut, `corner evidence N --archive-iteration LABEL` saves a comparison copy. Keep the required sources and notes separately. Still watch and listen through the entire encode.

## Executable map

Read `REPO_MAP.txt` before opening any source file, and run `python3 -B repo_map.py` if `python3 -B repo_map.py --check` fails.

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

The latest released episode is Part 19, “Cover Me”. See `films/part19.md`.
Master `films/part19.mp4`, SHA-256 `38a316e47e375a3de3f6a989d4da570fdb98879110dc060b1b1456c86ab9fe73`, script `../archive/corner/part19/SCRIPT.md`.
Later that afternoon, Marv pulls the agency’s pink NO PLNS coupe up to the flower stall. A long black barrel between the geraniums belongs to a photographer. Control changes the drop over Marv’s right earpiece. The florist plays a fan, gets an autograph and keeps her signed pad. Marv slips her red pen containing the microfilm inside his tux. His pistol stays holstered.
Gus backs up Marv’s claim to be a movie star by introducing himself as his stunt double. Asked what for, he says “Anything over thirty seconds.” Through the long lens, Gus smiles on the left. Marv smiles on the right but cuts his eyes toward Gus. One shutter clack, then a hard cut on live motion. Both are belted and the coupe is stopped. The handoff is complete. The photographer’s identity and the contents of the microfilm are unknown.
“Carbon Copy” is the original instrumental in `../archive/corner/part19/mix.py`.
Part 19 source commit `22163376cf8abf43efefb3cbb47ba564cfdf637c`. Earlier notes are in `../archive/corner/early/episodes/FILMMAKING-ARCHIVE.md`.
