# The Corner • reusable production rules

Reference this file from `next/PROMPT.md`. Use the episode number N from the first line of
`next/EPISODE.md` (`# Part N`). From the project root use `p=next`, `b=next/build.sh`, `o=next`.
Keep episode specifics in the brief.

## One live engine

Use the workspace virtual environment and the root `engine/`. Verify resolved imports.
Keep character modules, sets, staging, cameras and sound episode-local. Validate registry
IDs, build, paint, dress, pose and cast before expensive work. Test failures and compare
unaffected performances on matched frames. Run Python with `-B` and `PYTHONDONTWRITEBYTECODE=1`.
Review Git changes and commit episode sources before promotion. Leave earlier films intact.

## Assets and workspace

Use Python, ModernGL, EGL and FFmpeg. Follow the executable map in `FILMMAKING.md`. Edit original rigs
and clips in memory, use posed exports for inspection and solve clearances explicitly. Adapt the last
release's episode tools, tests, IDs, paths and dependencies. Avoid imports with historical write side
effects.

Keep code in `engine/` and `next/`. Use `next/mix.py`, `next/audio/` and `next/media/` for
episode assets. Read shared cast, set, cars and textures from `library/` and add new
content-addressed takes to `library/vo/cache/`. Keep originals intact. No `/mnt` writes,
attachments, uploads, publishing or pushes. Keep the mixed track in `next/audio/mix.wav`.

## Sound and edit

Marv speaks with Pocket TTS `jean` and Gus with `javert`. During planning choose an
[English Phonon voice](../tools/phonon/README.md) for every other speaker, including
Claire, Nell or Destiny if they return. Their old Pocket voices are unavailable here.
Set the choices in the episode voice bank as in `BANK` in
[Part 16 readings](../archive/corner/part16/part16/readings.py). `next/listen.py` uses
`sound.hear()` to run Parakeet on the full track and individual lines.

Audition alternatives, log decisions and lock takes by content hash. Voice
approval covers takes only. Derive timing and articulation from trimmed recordings at 48 kHz stereo,
1,600 samples per frame. Keep text separate from delivery. Sum float32 dialogue, atmosphere, Foley and
music stems exactly to float premix, then master to 24-bit PCM. Check intelligibility, dynamics, sync
and silence in stems and decoded edit. Disclose monitoring limits.

Deliver vertical 720 × 1280, 4× MSAA, 30 fps, BT.709 H.264 High, yuv420p faststart, stereo AAC-LC
48 kHz and separate timed UTF-8 captions. No overlays or watermarks.

Choose the x264 preset by build mode through `engine/presets.py`. Never read a preset or build mode
from the environment. Only live `turn`, `fit`, `clip` and `workprint` movies may use `superfast`.
Use `libx264 -preset fast -crf 15` for the review candidate, look tests, benchmarks and delivery. Default to the same settings for any other mode. Check the
encoded settings with `sh "$p/run" -m presets MOVIE` on the candidate and master.
Release keeps the exact approved candidate bytes. Never re-encode an approved candidate, even to
fix an incorrect preset. Stop on a mismatch. A replacement needs a new review and approval.

## Production order and commands

Use `/workspace/venv/bin` first on `PATH`, `OPENBLAS_NUM_THREADS=1` and pinned dependencies. Use the
`corner` CLI for shared steps; inspect its last `RESULT` line and the short digest, never the full log.

1. After checking Git status, run `corner fork N` once in production. It preserves the planning prompt and creates the episode heading. From Part 18 follow [DIRECTING.md](DIRECTING.md) from the first shot. Keep the generated prep, board, playback, renderer entry point and both direction reviews. Adapt the cast guard and supply the local readings, staging, sound, tests and reviews. After studying the references, complete the screenplay and provisional board. Test risky
   staging early in moving multi-angle renders.
2. Run `corner build N voices` (or `bash "$b" voices`), audition, then `corner build N approve`.
   Run `corner build N prep` to compile `next/cues.json` from those locks, mix and verify. For a change, edit a cue and use `corner direct N preview ID`. Inspect the actual render. Keep every episode check and the fresh preflights below.
3. Read `/workspace/tools/video_check.md`. Before expensive renders and after relevant changes run
   `corner verify N --only standard,episode`: one job runs the forced normal and deep checks,
   `test_preflight`, `smoke`, `gates`, `exhaustive` and the episode tests, and stops at the first
   failure with its fix. Fix and rerun until `RESULT ok`.
4. Use wrapper `turn`, `fit`, `clip` and `workprint` modes through `corner build`. Review the whole
   early audiovisual cut, retain it with inputs under `$o/work/early/`, fix causes and compare matched moments.
   From Part 18 keep the fork's parallel movie renderer. Follow the staging hooks in DIRECTING.md.
   Check the pipeline in the workprint and candidate render reports for active workers, native batches
   and readbacks. Investigate unexpected fallbacks before repeating a long render.
5. Run `corner build N candidate` (or `bash "$b"`) to render `$o/candidate.mp4` and refresh
   `$o/candidate.sha256` on every iteration. Save captions as `next/candidate.srt` and the render summary as `next/checks/render.json`. Record the engine hashes in `next/checks/candidate-engine.json`. Never overwrite an approved master. Run
   `sh "$p/run" engine/check.py "$p" "$o/candidate.mp4" --dest "$o/checks"`, then inspect the
   encoded film and run episode-specific edit, eye and performance reviews. Run `corner verify N`
   (adds the reviews and the release preflight) and require `RESULT ok`.

## Optional episode preflight rules

Use `constraints(play, c)` in `next/preflight.py` for any applicable contact, Foley sync, prop
ownership, collision clearance, dialogue retiming, eyeline or cut continuity checks. Follow
`/workspace/tools/video_check.md`. Supply episode measurements, windows and tolerances, list
external dependencies in `inputs()` and keep existing properties and probes. Check that the normal
and deep PASS lines report the expected `constraints=N`. An episode without this hook needs no edits.

Use `corner check N` or `corner check N --deep` while iterating. After either fails,
`corner check N --replay` diagnoses saved cases only. Rerun fresh verification after fixes.
All existing exhaustive checks, reviews, listening, approval and release steps still apply.

## Waiting, logs and the five-minute tool timeout

For any build, check or render, call `corner build N MODE --wait 240` (or `corner check N --deep`).
If the `RESULT` line says `state=running`, rerun the same command to attach or run
`corner status N --brief`; use `--detach` to return at once. Never poll with `sleep`, `tail`, `ps` or
log loops. In Codex use the longest permitted wait (`write_stdin` with `yield_time_ms: 300000`) and
keep `max_output_tokens` at 2000 or less. Read logs only through the CLI digest and failure excerpt;
if the digest is not enough, read a targeted slice with `rg -n` or `sed -n`, not the whole log.

## Required evidence and quality gates

Tie `checks/`, `work/comparisons/` and `work/detail/` under `$o` to the current hash. Preserve earlier
iterations as single MP4s under `next/versions/` with `corner evidence N --archive-iteration LABEL`. Fully decode, count frames and samples, verify clocks, metadata, opening and
captions. Require −16.5 to −13.8 LUFS, ≤ −1 dBTP and three PCM/AAC windows with ≤1 sample lag and
correlation ≥0.90.

Check every shot in motion, both sides of each cut, first and last frames, mouths, reactions, gaze,
lighting, contacts, inventory and clearance. Compare live calculations with manifests. Export posed
GLBs and independently import in Blender. Keep the script, boards, performances, manifests, stems,
comparisons, checks and limitations. Keep findings in `next/checks/review-notes.txt`.

Ignore Goose code-mode hints (code-mode tools are not available inside the production agent).

## Tier 1 • sole release approval gate

Record findings in `$o/checks/review-notes.txt`. Run `corner release N --preflight` and fix every
finding with its printed command; it catches engine and source drift and other problems that would stop
the release. Run `corner gate N --sha "$(cut -d' ' -f1 "$o/candidate.sha256")"` (read-only; it
verifies the sidecar, named SHA and bytes) and `sha256sum "$o/candidate.mp4"`. Show both paths, full
digest, runtime, checks, improvements and limitations. Stop. Only explicit user approval in chat naming
that exact full SHA-256 unlocks release. Feedback starts another iteration and a fresh hash. Silence,
general praise, earlier approvals and voice locks never qualify.

At each candidate, also write `next/checks/guide-draft.md` containing the exact replacement
“Continuity facts” text and the 15-line `EPISODE.md` card. Do not edit `FILMMAKING.md`,
`PLAN_NEXT.md` or the `next/EPISODE.md` stub during Tier 1.

## Tier 2 • after approval

Repeat `corner gate N --sha SHA` and compare the digest against the explicit approval.
Run `corner release N --sha SHA`. The tool confirms the exact bytes, promotes them
without re-encoding and runs the normal and deep video checks, engine checks and episode
reviews including captions. Never skip failed checks. Use `corner release N --status` to
follow progress.

At exit 10, finish the card from the draft with the Git revision recorded in the approval.
Keep `# Part N` at the start of the card. Update the continuity facts with the SHA and
`../archive/corner/partN/SCRIPT.md`, the series state and the next planning number.
Commit the guide edits separately. Resume with the same release command. It commits
`films/partN.mp4`, `films/partN.md` and `films/partN.checks.json` and retires the tracked
sources from `next/`. It removes `next/work/` and generated stills, then moves the rest
of the episode into `../archive/corner/partN/`. Report paths, digest, duration, checks and limitations. Keep work on
the workspace disk. To reproduce a film use its recorded source commit in a separate
checkout and supply the archived local inputs.
