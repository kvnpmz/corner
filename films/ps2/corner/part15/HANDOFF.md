# Part 15 look and cast prep handoff

Written 2026-12-16 16:53 CST for a fresh GPT 6.3 Astra session picking up after Claude Fable 5.2 hit its 5-hour usage limit at 16:46. The limit resets at 8:10 pm Central. No work is lost: all project state is on disk.

This is a **prep session** for Part 15, not the Part 15 episode itself. The deliverable is a short Marv and Gus talking-at-a-table **look test** for the user to review, plus the checks and evidence behind it. It is not a release candidate. Do not commit, push, release, freeze, pack, deliver, or edit `FILMMAKING.md`, `PLAN_NEXT.md` or `EPISODE.md`.

## What is actually required

The user's original task says "each at **about** 7,500 triangles", and `FILMMAKING.md` line 47 says "Keep each character to **roughly** 7,500 triangles". **Exact 7,500 is not a requirement.** V4's own check happened to measure exactly 7,500, which is why the previous session wrote "exactly 7,500" in its own notes and checklist. Do not pad triangles just to hit an exact number. The counts reported at cutoff (7,464 for Marv, 7,456 for Gus) are already within about half a percent of 7,500.

Requirements come from the user's task wording and the production rules. The "Remaining work" list below is mainly the previous session's proposed plan; verify it against the files and the user's words before treating any item as mandatory.

## Verify this handoff against the sources

Treat the user's own words, `PRODUCTION_RULES.md` and `FILMMAKING.md` as the authority. This handoff and Fable's notes are secondary and can harden suggestions into requirements, as the "exactly 7,500 triangles" error did. Before treating anything here as mandatory, check requirement-level claims against the user's messages and the rules. Fable-reported numbers and test results are claims to re-measure with the actual code and project tools, not facts to repeat.

The two Goose sessions behind this handoff are available through the `recall` tool:

- `20261216_18`, named "Following films/ps2/corner/PRODUCTION_RULES.md, move V4's", is the implementation session. Its first user message is the original task and the rest is Fable's work history.
- `20261216_8`, named "jolteon is a brand", is the planning session where the prompt and baseline commit were discussed.

For example: `python3 /workspace/tools/recall/recall.py show 20261216_18 --kind text -n 60 --width 2000 --budget 20000` and `python3 /workspace/tools/recall/recall.py show 20261216_8 --kind text -n 200 --width 800 --budget 50000`. Use `recall.py search` or the full Fable transcript path below for earlier details. If this handoff conflicts with the user's wording or the rules, follow them and note the conflict.

## Original task (verbatim)

Following films/ps2/corner/PRODUCTION_RULES.md, move V4's painted lighting, contact shading, texture processing and finishing pass from test/afterrain/v4 into the live Corner engine, run the finishing pass as a shader on the Iris Xe graphics instead of the CPU, and prove with matched frames of the V4 ferry shot that nothing visibly changed. Then make the rigged V4 man the new Marv and build a new Gus with his own face on the same skeleton and painted style, matching the skin, hair and eye colors of Gus in films/ps2/corner/out/part14.mp4, each at about 7,500 triangles and dressed as films/ps2/corner/episodes/series-state.md leaves them. Give both the shared red sclera and their own iris colors exactly as eyes() in films/ps2/corner/engine/paint.py paints them for Part 14, because those red eyes are the signature of the series. Above all, both must keep V4's painted look and seamless neck and shoulders in every pose, so check close up frames and fix any seam or unintended change before rendering a short test of Marv and Gus talking at a table for me to review.

The red eyes and the new outfits are deliberate changes from V4. "Unintended change" means anything else.

## State already completed and proven

- **Engine port (done, additive files in `films/ps2/corner/engine/`)**: `art.py`, `model.py`, `light.glsl`, `contact.glsl`, `finish.glsl`, `look.py`. The 14 legacy engine files were not edited: `check.py`, `encode.py`, `locks.py`, `motion.py`, `paint.py`, `players.py`, `registry.py`, `review.py`, `rig.py`, `snapshot.py`, `sound.py`, `stage.py`, `wardrobe.py`, `control/`.
  - Texture processing matches V4's OpenCV resampling bit for bit, including Intel IPP fused-lerp behaviour.
  - Finishing pass now runs as a GPU shader on the Iris Xe.
- **Ferry proof (done)**: `out/part15/verification/ferry-proof.json`, images under `out/part15/comparisons/ferry-*`, and `out/part15/verification/legacy-after-look.json`. Result: PASS 180 frames, lit identical 180, max/1 share about 3.9e-6; the legacy look is confirmed untouched.
- **V4 figure port (done)**: `part15/characters/figure.py` and related modules; `part15/test_figure.py` reproduces V4's man triangle for triangle in 15 poses (largest difference 0.0). `part15/figure_reference.py` and dumps in `out/part15/tmp/figure/` exist.
- **Cast assets (done)**: `media/cast_part15/` has V4's `renzo.npz`, `skeleton.npz`, `hair.npz`, `hands.npz`, `coat.npz`, `base.png`, `oil.png`, fonts, plus `gus.npz` built by `part15/sculpt.py` (Gus's MakeHuman head mix, mouth shift, eye position).
- **Characters built and dressed (in progress)**: `part15/characters/` has `bones.py`, `perform.py`, `maps.py`, `suit.py`, `episode.glsl`, `men.py`, `marv.py`, `gus.py`, `figure.py`; `part15/room.py`, `roster.py`, `play.py`. Both men render seated and dressed at a table through `look.Look(1080, deliver=720, samples=4)` with the episode shader. Part 14 eye textures are uploaded untouched via `Look.plain`; shared red sclera plus Marv brown and Gus blue irises as `paint.eyes(w)` paints them. Initial close-ups show seamless necks and legible "NO PLANS TODAY" ties. `part15/test_figure.py` still passes after the design hooks.
- **Part 14 colour targets measured from frame 647**: Gus brow `(105,49,24)`; hair top `(196,136,75)`, p90 `(241,176,99)`, side `(148,105,60)`; forehead `(170,96,60)`; cheek lit `(132,72,45)`, shade `(115,69,43)`; neck `(74,42,28)`; hand `(155,86,55)`; shirt `(218,197,161)`; collar wing `(235,224,194)`; tie `(40,28,40)`; Gus jacket `(85,50,46)`, lapel `(127,75,69)`; Marv jacket about `(53,77,74)`; crown gold about `(254,207,91)`, band red about `(255,73,88)`. Gus skin is the V4 skin system times `TAN=vec3(.70,.69,.73)`. References are in `/dev/shm/corner-work/ref/` (e.g. `p14_647.png`, `p14_1750.png`, `gus_face_647.png`).

## Exact state at the cutoff

The last project edits were around 16:39 local:

- Suit palettes darkened (Marv cloth `1f3b3b` / stripe `3f6360`; Gus cloth `4b2a2c` / stripe `5c3637` / pane `774a47`; shirt `c7b38f`, wing `d9ccb0`), tie base `#1e1627` / rib `#291f37`, cuffs and collar band `d9ccb0`.
- Tie knot raised to cover the collar front and the blade tucked into it.
- Crown enlarged (`band=19, valley=50, tip=132, flare=0.2`), stones enlarged, crown inside darkened using `gl_FrontFacing` in `episode.glsl`.
- Gus's hair rebuilt with `RINGS`, `SWEEP`, `swept`, `combed` strands lying in the cap surface, blond ramp `84501f` to `dba663`.
- Mugs moved to the table centre.

At 16:42 the session had a context compaction and re-read files. After 16:42 it only wrote a scratch close-up script and rendered images; no project code changed after 16:39.

The newest images are in `/dev/shm/corner-work/pv/`:

- `d_M_front.png`, `d_M_collar.png`, `d_M_collarL.png`, `d_M_collarR.png`, `d_M_face.png`, `d_M_faceL.png`, `d_M_faceR.png`
- `d_G_front.png`, `d_G_collar.png`, `d_G_collarL.png`, `d_G_collarR.png`, `d_G_face.png`, `d_G_faceL.png`, `d_G_faceR.png`

They were generated at 16:46 by `/dev/shm/corner-work/cu2.py` (run with `sh part15/run /dev/shm/corner-work/cu2.py front collar face`) and were **not viewed before the rate limit hit**. Earlier viewed close-ups are `c_two.png`, `c_marv.png`, `c_gus.png` (16:39).

Fable's last status line: "Still on Gus's paint: fixing the skin texture in his cleaned head map, then back to rendering close-ups."

Known open issues from Fable's own notes:

- Gus's cleaned head map and face show a noisy/speckled skin texture; his brows, skin tone, hair shape and blond colour still need checking against the Part 14 targets above.
- Check on screen: suit colour and stripe contrast, shirt collar read, tie knot and blade junction, crown fit/size/inside shading, mugs, collar band. The paper map red band is at 0.165 of the strip while the crown band height is 19/132 = 0.144, and stones sit at 19 mm (minor).
- The scratch close-up script reported triangle totals of **7,464 for Marv and 7,456 for Gus**. That is already around 7,500, within about half a percent. Exact 7,500 is not required; do not pad triangles to hit it. Confirm the counts with a project test rather than trusting scratch output.

The last pre-cutoff count from the scratch close-up script was `M {... 'tie': 36, 'paper': 42} 7464 crown clear 4.0` and `G {... 'Glocks': 670, ... 'tie': 36, 'paper': 42} 7456 crown clear 4.0`. Confirm with a project test rather than trusting scratch output.

Scratch helpers are in `/dev/shm/corner-work/`: `cu.py`, `cu2.py`, `pv.py`, `gusmaps.py`, `mapview.py`, `uvmap.py`, `v4ref.py`, `test_art.py`; references and `pv/` images. `/dev/shm` is ephemeral; move anything worth keeping into `part15/` or `out/part15/verification/`.

Full Fable transcript, if exact earlier code details are needed: `/root/.claude/projects/-workspace/d3258cdf-db91-417b-894d-5a120836af0f.jsonl` (read-only).

## Remaining work, in order

1. **Inspect the newest `d_*` close-ups** and finish art tuning against the Part 14 targets. User's top requirement: V4's painted look and seamless neck and shoulders in every pose; fix seams or unintended changes before the test. Gus's face and hair need priority.
2. **Confirm the triangle counts** are still around 7,500 (original task: "about 7,500"; `FILMMAKING.md`: "roughly 7,500") and report them. The reported 7,464 and 7,456 are already in range; only change them if the count is wrong or the art needs it, not to hit an exact number.
3. **Write project checks and tools** (avoid names that collide with `kit/` modules, since `engine/paint.py` imports `rig` which adds `kit/` to `sys.path`; `part15/closeups.py` is a safe name):
   - `part15/closeups.py`: neck and shoulders from several angles and in several poses for both men.
   - Cast test: report triangle counts and whether they are roughly 7,500 (no exact-7,500 requirement), no degenerate or duplicate triangles, join error < 1e-9 between head/band/coat rings, boundary loops head `[N]`, band `[N,N]`, coat `[20,20,N,60]`, tie and cuffs clear of table and coat, crown clear of hair, eye texture bytes equal `paint.eyes(w)`, registry registration of M and G.
   - On-screen eye colour measurement and Gus colour match report.
   - Posed GLB export with independent Blender import (`/workspace/tools/blender/current/blender`).
4. **Stage the short table exchange**: procedural rows in `perform.py` (head turns toward each other, blinks, gaze, gestures with `lopen`), articulation from recordings, cameras (two-shot needs about 37 degrees vertical field at 3.5 m; 3/4 singles), mugs and table contact. Draft lines from the previous session, if useful: Gus "Do I look different to you?" / Marv "You look expensive." / Gus "It's the lighting." / Marv "It's the neck. You've got one now." / Gus "Still got the eyes, though." / Marv "Yeah. Nobody's touching the eyes."
5. **Sound**: voices are jean for Marv and javert for Gus via `/workspace/tools/raea-dist/raea/bin/raea voice say <text> --voice <voice> -o out.wav`. Audition alternatives, log decisions, lock takes by content hash, write `audio/mix_part15.py`, stems to float premix, 24-bit master, timed UTF-8 captions `.srt`. `audio/mix_part15.py` does not exist yet.
6. **Render the look test**: 720x1280, 4x MSAA, 30 fps, H.264 High BT.709 yuv420p faststart, AAC-LC stereo 48 kHz, to something like `out/part15/look/<name>.mp4`. Never write `out/part15/candidate.mp4` or `out/part15.mp4`; it is a look test, not a release candidate. Run decode, loudness (-16.5 to -13.8 LUFS, <= -1 dBTP; three PCM/AAC windows with <= 1 sample lag and correlation >= 0.90), sync and caption checks; review every shot in motion.
7. **Housekeeping**: update `build_part15.sh` line 13 from `set(registry._registered)==set("HT")` to `"MG"` and adapt modes (many scripts it references are still missing because it was forked from Part 14: `cut.py`, `audition.py`, `plates.py`, `prepare.py`, `gates.py`, `gaps.py`, `captions_check.py`, `study.py`, `print.py`, `export.py`, `validate_assets.py`, `test_preflight.py`, `test_registry.py`, `smoke.py`, `exhaustive.py`, `inspect_edit.py`, `performance_review.py`, `opening.py`, `eye_review.py`, `sightlines.py`; only adapt what the look test needs). `part15/release.toml`, `storage.py`, `requirements.txt` and `runtime/` were also forked from Part 14 and are not adapted. Re-run `sh part15/preserve.sh <label>`, `part15/legacy_frames.py` and `part15/test_figure.py`; write `out/part15/verification/review-notes.txt`; regenerate `REPO_MAP.txt` with `python3 -B repo_map.py` if appropriate; clean the 1.8 GB `out/part15/tmp/ferry` dumps if safe; give a final report with paths, hashes, checks, the MSAA choice (proof at V4's setting without MSAA, delivery test with `samples=4`) and limitations.

## Constraints and gotchas

- Follow `films/ps2/corner/PRODUCTION_RULES.md`. Use the live root `engine/` only, never a frozen copy. Verify resolved imports in all tools.
- Keep work local to `engine/`, `part15/`, `build_part15.sh`, `audio/mix_part15.py`, `audio/part15/`, `media/cast_part15/`, `media/part15/`, `out/part15/` and new content-addressed takes. Keep originals intact.
- Use `sh part15/run ...` (sets `PYTHONPATH` to the live engine and part15), with `/workspace/venv/bin` first on `PATH`, `OPENBLAS_NUM_THREADS=1`, `PYTHONDONTWRITEBYTECODE=1`, and Python `-B`.
- No `/mnt` writes, attachments, uploads, publishing, pushes or commits.
- **Do not run `git clean` or revert untracked files.** Baseline commit is `6f87ec7 corner: baseline before Part 15 look move`. All current Part 15 and new engine work is untracked/uncommitted and must not be lost. Do not commit unless the user asks.
- Do not edit the 14 protected legacy engine files listed above. Do not edit `FILMMAKING.md`, `PLAN_NEXT.md` or `EPISODE.md` during Tier 1. No release, promotion, freeze, release hashes, guide or card edits, packing, isolated rebuild or delivery without explicit user approval naming an exact SHA-256. There is no approval yet.
- Do not create planning/decision/analysis documents unless asked. Evidence belongs in `out/part15/verification/`.
- If handing the user another paste-ready prompt, keep it short, plain, file-referencing, and free of dashes and semicolons.
