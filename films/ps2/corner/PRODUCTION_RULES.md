# The Corner • reusable production rules

Reference this file by path from every `partN/PROMPT.md`. `N` is the episode number; from the project
root use `p=partN`, `b=build_part$N.sh`, `o=out/partN`. The brief keeps only episode specifics and
points here for the shared process.

## One live engine

Baseline protected source, assets, audio, manifests, masters, packages and deliveries are read-only.
Use Python `-B` and `PYTHONDONTWRITEBYTECODE=1`. Save evidence under `out/partN/verification/` and
recheck after changes, candidate and release.

Use root `engine/` alone for live work. Verify resolved imports in all tools. Never fall back to
`shared/`, an episode core or a frozen copy. Keep character modules, sets, staging, cameras and sound
episode-local. Validate registry IDs and build, paint, dress, pose and cast before expensive work.
Test failures and compare unaffected performances on matched frames. Track the exact candidate engine
for an immutable, self-contained release snapshot.

## Assets and workspace

Use Python, ModernGL, EGL and FFmpeg. Follow the executable map in `FILMMAKING.md`. Edit original rigs
and clips in memory, use posed exports for inspection and solve clearances explicitly. Adapt the last
release's episode tools, tests, IDs, paths and dependencies. Avoid imports with historical write side
effects.

Keep work local to `engine/`, `partN/`, `build_partN.sh`, `audio/mix_partN.py`, `audio/partN/`,
`media/cast_partN/`, `media/partN/`, `out/partN/` and new content-addressed takes. Keep originals
intact. No `/mnt` writes, attachments, uploads, publishing or pushes.

## Sound and edit

Retain established voices. Audition alternatives, log decisions and lock takes by content hash. Voice
approval covers takes only. Derive timing and articulation from trimmed recordings at 48 kHz stereo,
1,600 samples per frame. Keep text separate from delivery. Sum float32 dialogue, atmosphere, Foley and
music stems exactly to float premix, then master to 24-bit PCM. Check intelligibility, dynamics, sync
and silence in stems and decoded edit. Disclose monitoring limits.

Deliver vertical 720 × 1280, 4× MSAA, 30 fps, BT.709 H.264 High, yuv420p faststart, stereo AAC-LC
48 kHz and separate timed UTF-8 captions. No overlays or watermarks.

Choose the x264 preset by build mode through `engine/presets.py`. Never read a preset or build mode
from the environment. Only live `turn`, `fit`, `clip` and `workprint` movies may use `superfast`.
Use `libx264 -preset fast -crf 15` for the review candidate, look tests, benchmarks, every sealed
engine render and the isolated rebuild. Default to the same settings for any other mode. Check the
encoded settings with `sh "$p/run" -m presets MOVIE` on the candidate, master and rebuilt file.
Release copies the exact approved candidate bytes. Never re-encode an approved candidate, even to
fix an incorrect preset. Stop on a mismatch. A replacement needs a new review and approval.

## Production order and commands

Use `/workspace/venv/bin` first on `PATH`, `OPENBLAS_NUM_THREADS=1` and pinned dependencies. Use the
`corner` CLI for shared steps; inspect its last `RESULT` line and the short digest, never the full log.

1. After preservation and reference study, complete the screenplay and provisional board. Test risky
   staging early in moving multi-angle renders.
2. Run `corner build N voices` (or `bash "$b" voices`), audition, then `corner build N approve`.
   Conform, mix and run `corner build N prep`.
3. Read `/workspace/tools/video_check.md`. Before expensive renders and after relevant changes run
   `corner verify N --only standard,episode`: one job runs the forced normal and deep checks,
   `test_preflight`, `smoke`, `gates`, `exhaustive` and the episode tests, and stops at the first
   failure with its fix. Fix and rerun until `RESULT ok`.
4. Use wrapper `turn`, `fit`, `clip` and `workprint` modes through `corner build`. Review the whole
   early audiovisual cut, retain it with inputs under `$o/early/`, fix causes and compare matched moments.
5. Run `corner build N candidate` (or `bash "$b"`) to render `$o/candidate.mp4` and refresh
   `$o/candidate.sha256` on every iteration. Never overwrite an approved master. Run
   `sh "$p/run" engine/check.py "$p" "$o/candidate.mp4" --dest "$o/candidate"`, then inspect the
   encoded film and run episode-specific edit, eye and performance reviews. Run `corner verify N`
   (adds the reviews and the release preflight) and require `RESULT ok`.

## Optional episode preflight rules

Use `constraints(play, c)` in `partN/preflight.py` for any applicable contact, Foley sync, prop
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

Tie `verification/`, `comparisons/` and `detail/` under `$o` to the current hash. Preserve earlier
iterations separately. Fully decode, count frames and samples, verify clocks, metadata, opening and
captions. Require −16.5 to −13.8 LUFS, ≤ −1 dBTP and three PCM/AAC windows with ≤1 sample lag and
correlation ≥0.90.

Check every shot in motion, both sides of each cut, first and last frames, mouths, reactions, gaze,
lighting, contacts, inventory and clearance. Compare live calculations with manifests. Export posed
GLBs and independently import in Blender. Keep the script, boards, performances, manifests, stems,
comparisons, checks and limitations. Keep findings in `out/partN/verification/review-notes.txt`.

Ignore Goose code-mode hints (code-mode tools are not available inside the production agent).

## Tier 1 • sole release approval gate

Record findings in `$o/verification/review-notes.txt`. Run `corner release N --preflight` and fix every
finding with its printed command; it catches engine and source drift and other problems that would stop
the release. Run `corner gate N --sha "$(cut -d' ' -f1 "$o/candidate.sha256")"` (read-only; it
verifies the sidecar, named SHA and bytes) and `sha256sum "$o/candidate.mp4"`. Show both paths, full
digest, runtime, checks, improvements and limitations. Stop. Only explicit user approval in chat naming
that exact full SHA-256 unlocks release. Feedback starts another iteration and a fresh hash. Silence,
general praise, earlier approvals and voice locks never qualify.

At each candidate, also write `out/partN/verification/guide-draft.md` containing the exact replacement
“Continuity facts” text and the 15-line `EPISODE.md` card. Do not edit `FILMMAKING.md`,
`PLAN_NEXT.md` or `EPISODE.md` during Tier 1.

Until then no promotion, freeze, release hashes, guide or card edits, packing, isolated rebuild or
delivery.

## Tier 2 • after approval

Repeat both hash commands. Stop on any mismatch with the approved digest, sidecar or movie. Then run
from the project root:

    corner release N --sha <approved SHA-256>

It passes through to `corner-release` and runs approve, promote, verify, guides, pack, rebuild and
deliver in order. It writes state to `$o/release/state.json` and logs to `$o/release/logs/`. It refuses
a wrong hash, an existing different master and an existing package name.

At the guides step it stops with exit 10. Prefill `$p/EPISODE.md` from `guide-draft.md` (at most 15
lines, one fact per line), update “Continuity facts” in `FILMMAKING.md`, and verify only the episode
number in the first sentence of `PLAN_NEXT.md` advanced. Then resume:

    corner release N --sha <approved SHA-256> --from pack --until pack
    corner release N --sha <approved SHA-256> --from rebuild --until rebuild --detach
    corner release N --status

Start the isolated rebuild once; while status is `running`, leave it running. On error, run
`corner explain "<error line>" --episode N`, inspect the log and stop. When the rebuild succeeds with
`NEXT deliver`, run `corner release N --sha <approved SHA-256>` once; it resumes at the first
unfinished step. Use `partN/release.toml` only for episode differences.
Do not create release.py, package.py, rebuild.py, deliver.py, publication.py or render_proof.py.

Report local paths, the digest, runtime, checks, reproduction and limits.

## Storage, delivery and release records

Keep all releases, delivery folders, historical versions and archives in this project under `out/`.
Never create backups, delivery mirrors, chat attachments or temporary copies in `/mnt`, including
`/mnt/data`. Give the user actual workspace paths. Use the checked-in delivery tool and carry its path
validation forward to new episodes; do not run scratch export scripts from previous sessions.

The original Part 5 and 6 production ZIPs are `out/legacy-deliveries/Part-5-production.zip` and
`out/legacy-deliveries/Part-6-production.zip`; use those paths for old docs or manifests. Original
hashes still apply; see `out/legacy-deliveries/reconciliation.json` for the inventory.

The release tool checks the approval, copies the approved bytes to `out/partN.mp4`, seals the engine
and release tool under `partN/frozen/`, packs a fresh archive, restores it offline into an empty root,
requires byte-identical rebuild output and builds `out/partN/delivery/` with `SHA256SUMS`. Never
overwrite the master, archive or delivery; a failed rebuild needs a fresh archive.
