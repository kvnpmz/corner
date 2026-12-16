# The Corner • start here

Working root is `/workspace/films/ps2/corner`. Episodes use Python, ModernGL and FFmpeg. Part 14, “Family Style”, is the latest released episode. Its card is `part14/EPISODE.md`. The sole live development engine is `engine/`. Parts 10–14 each use their own immutable `partN/frozen/engine/` snapshot; Part 9, 8 and 7 stay pinned under `partN/core/`; Part 5 is a frozen fallback; keep `shared/` unchanged for Part 6.

**Keep this file current.** Update the Continuity facts block below (latest episode, script, master SHA-256, restore pointers) as the last edit before packing a locked release; delivery compares packed and live copies. An unapproved candidate edits neither this file nor `PLAN_NEXT.md`; keep findings in `out/partN/verification/review-notes.txt`. If this file disagrees with code or episode files, trust the code. Shared production rules live in `PRODUCTION_RULES.md`.

## Two separate sessions

For planning, use `PLAN_NEXT.md` as written. Before the first question read only the latest released episode card (`partP/EPISODE.md` or `episodes/partP/EPISODE.md`), not this whole guide. Ask one necessary creative question in ordinary chat and end the turn. No widgets or background investigation during the interview. Silence grants no permission. After the interview read `PROMPT_TEMPLATE.md`, follow the planning instructions, and save the prompt. Preserve the separation between planning and production.

For implementation, give that saved prompt to a fresh session. Apply the workspace make-the-film skill through the checked review candidate in steps 1–4. Step 5 follows explicit approval of the exact full candidate SHA-256. No chat history is required. Check the actual moving references and ending. Keep the approved master, production archive and delivery immutable. Keep all work local. No uploads, attachments, publication or remote pushes.

## Release gate

Review and release are two tiers; the gate is the exact candidate SHA-256. Tier 1 may re-render `out/partN/candidate.mp4` at the master resolution as often as needed. Every render rewrites `out/partN/candidate.sha256` after both forced preflights and the full check. Present the candidate path, sidecar path and full SHA-256, then stop. Leave both guides untouched and keep findings in `out/partN/verification/review-notes.txt`. Release stays locked until the user names that exact SHA-256 in chat. Silence, praise, approvals of earlier candidates or comments never authorize release. A comment starts another iteration, which re-renders, rewrites the hash and stops again.

Before Tier 2 set `N` to the episode number and `sha` to the approved SHA-256, then run `corner gate "$N" --sha "$sha"` and `sha256sum "out/partN/candidate.mp4"`. Stop on any mismatch. Never re-encode the approved candidate or overwrite a master, archive or delivery. From the project root run:

```bash
corner release "$N" --sha "$sha"
```

The tool checks the approval, copies the approved bytes to `out/partN.mp4`, seals the engine and release tool, and verifies the master; state and logs are under `out/partN/release/`.

**Exit 10 pauses for the guides.** Complete `partN/EPISODE.md` (at most 15 lines, one fact per line) with title, paths, hash, frames, duration, cast, wardrobe, objects and owners, ending and continuation. Update the Continuity facts block below and `episodes/series-state.md` with the new master, SHA-256, script path, ending ranges, story state and restore pointers. Verify only the episode number in the first sentence of `PLAN_NEXT.md` advanced. Then:

```bash
corner release "$N" --sha "$sha" --from pack --until pack
corner release "$N" --sha "$sha" --from rebuild --until rebuild --detach
corner release "$N" --status
```

Wait for packing before starting the isolated rebuild. Start it once; while status is `running`, leave it running; on error inspect the log and stop. When the rebuild succeeds with `NEXT deliver`, run `corner release "$N" --sha "$sha"` once to deliver. An explicit `--from` repeats a step. Require byte-identical reproduction, checked links, matching packed guides and `sha256sum --check --quiet SHA256SUMS` inside `out/partN/delivery/`. Use `partN/release.toml` for episode differences; keep release logic in `corner-release` (see `/workspace/tools/corner/release/README.md`). Full gate details, storage rules and tool behavior are in `PRODUCTION_RULES.md`.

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

After prep run `corner check N` and repeat with `corner check N --deep` before either expensive render (N is the episode number). Require exit zero and explicit PASS. Repeat after relevant changes. Each `corner build` or `corner check` call waits at most 240 s (`--wait`, hard cap 280 s) and returns `state=running` before the five-minute tool timeout; rerun the same command to attach, or use `--detach` and `corner status N`. Never poll logs with `sleep` or `tail`.
See `/workspace/tools/video_check.md` for fresh runs, caching and failure replay.

## Executable map

Read `REPO_MAP.txt` before opening any source file, and run `python3 -B repo_map.py` if `python3 -B repo_map.py --check` fails.

N = 14 for the released film. Import modules by their flat names. For development select the single project-root `engine/` explicitly in the runner, wrapper and every tool. All future episodes start there. A released episode resolves its own sealed engine and packaged dependencies. For Part 14 this is `part14/frozen/engine/`. `part14/run` selects it automatically. Follow `part14/release.toml` for the isolated build and checks. Keep the sealed engine read-only and unique to its own release. Stop if its snapshot is missing.

| Need | Source |
|---|---|
| Run and restore | For a new episode use `corner build N` and `corner check N` through review, then `corner release N --sha <approved SHA-256>` after approval. See `part14/{run,prepare.py,storage.py,release.toml}` and the packaged `part14/frozen/release/corner-release`. Keep earlier releases on their original tools. |
| Cast | `media/cast_sh2/{marv,gus,destiny}.glb` with original clips, `kit/glb.py` and `engine/{rig,players,paint,wardrobe,registry}.py`. Use the rigs for edits. Posed GLBs are inspection snapshots. |
| Editorial | `part14/{board,cut,edit,readings,prepare}.py`, `engine/{sound,motion}.py`, `audio/mix_part14.py` and `part14/foley.py`. Takes are keyed by version, voice, delivery and alternate. |
| Stage | `engine/stage.py` creates EGL, shadows and textures. `part14/{company,tailor,acting,business,bay,play}.py` handle cast adaptation, clothing, performance, inventory, set, cameras, focus, lighting and the handoff. |
| Review | `engine/{encode,review,check,snapshot}.py`, `part14/{preflight,smoke,gates,exhaustive,inspect_edit,eye_review,sightlines,performance_review,opening}.py`. Check the actual module paths and never import a second identity such as `engine.paint` alongside `paint`. |
| Historical | `part5/` and `RESTORE_PART5.md` preserve the original car and curb. Only its graphics bindings in `part5/lib` enter the current build. |

**Adding a character.** Register explicitly in the episode roster before generating voices or rendering. `engine/registry.py` validates every callable and its arity together, names the ID, module and missing operations and rejects duplicates. `part12/roster.py` retains Skip (T) and Tanner (X) and adds Mom (Y), Dad (Q) and the groom (H) from `part12/characters/{mother,father,husband}.py`. M, G, D and the other unregistered actors follow the existing route. Keep episode blocking, cameras, sets and music in the episode.

| Operation | Contract |
|---|---|
| `paint(id)` | Install named textures and return materials. |
| `cast(id, materials)` | Return a rig adapter with head and texture handles. |
| `pose(row, frame)` | Read the world-space row and return the character’s pose. Rows start with anchor XYZ in metres, body and head rotations in degrees, then facial channels. |
| `build(batch, adapter, pose)` | Append posed body geometry to a `stage.Batch`. |
| `dress(batch, adapter, pose)` | Add clothes and accessories in the same space. |

The module owns its material, adapter and pose representations. `engine/control/paint.py` is historical measurement data from the pinned Part 7 control. Resolve it beside the selected paint module. The frozen control has the same bytes. Retain the original rigs and graphics bindings. Start from `Cast.pose` and source clips. Check walk sampling in `part12/company.py`, feet and gaze in `part12/acting.py`, and hand constraints in `part12/business.py`. Earlier standing fit is in Part 7. Part 8 uses SitCar with explicit seated legs. The head builder expects compatible topology, face maps and eye submeshes. New topology needs an adapter. Inspect hidden angles, hip, knee, shoe and prop clearances on actual chairs. The stage has no physics solver. Never import Part 5 scene or character modules in a new build because they write files.

## Continuity facts

Latest released episode: Part 14, “Family Style”. See `part14/EPISODE.md` and
`episodes/series-state.md`. Master `out/part14.mp4`, SHA-256
`40c8ee6160e5a633233d0332438e27c10754d625d9b6325af718ff2ac492f149`, script `part14/SCRIPT.md`.
On Sunday at Golden Bay each man invents a birthday for the other. The shutter frames are
1323 and 1698. In frames 1706–1771 Gus pockets the two-crown print while Marv shields the
one-crown print from duck sauce. Both still wear crooked crowns. Neither thanks the other.
The encore, missing hours after the wedding, Destiny’s run and the car conversation stay open.
The ring and borrowed jacket remain in the locked coupe. Dad has his glasses.
Build with `build_part14.sh` and `part14/release.toml`. Restore from the instructions in
`out/part14/Part-14-production.zip`. See `out/part14/release/state.json` and
`out/part14/delivery/INDEX.md`. Earlier notes are in `episodes/FILMMAKING-ARCHIVE.md`.
