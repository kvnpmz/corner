# corner — The Corner production CLI

The entry point `/workspace/tools/corner/corner` runs with `/workspace/venv/bin/python3 -B`. Use the workspace venv for NumPy, OpenCV and Pillow in the picture tools.
Config is `/workspace/tools/corner/corner.toml` (override with `CORNER_CONFIG` or `--project DIR`).

Use the installed command from the project directory.

    cd /workspace/corner
    export PATH=/workspace/venv/bin:$PATH

## Commands

    corner doctor                              environment, tools, disk, live-production guard
    corner status [N] [--brief | --resume]     stage, current SHA and recovery context
    corner metrics --episodes A-B [--write]    KPIs versus baseline; --discover N finds sessions
    corner prompt plan|produce|iterate|release N ...   paste-ready kickoffs (release checks SHA)
    corner fork N [--from M] [--dry-run]         copy M's build/test/release wiring only, renumbered
    corner direct actions                        list reusable gestures and camera options
    corner direct N check|actor ID|shot ID         inspect a resolved scene without writing
    corner direct N takes|take ID               audition digest or one line's alternate takes
    corner direct N compile|preview ID             compile, or prep and render a beat
    corner direct N rehearse 0,14,55              inspect sparse compiled frames without a mix
    corner build N MODE [ARGS...]              voices, approve, prep, models, workprint, candidate
    corner prepare N [--candidate]             commit this slot, prepare and optionally build the candidate
    corner check N [--deep]                    run video_check on the selected slot --force as a job
    corner check N --replay                    diagnose saved check cases without certifying
    corner inspect FILE.py [--symbol NAME]     bounded static source, outline, calls or diff
    corner verify N [--full | --changed]       validate or refresh checks, --only GROUPS for a subset
    corner review N [--shot ID] [--sheet]      find existing pages or extract selected frames
    corner listen FILE... --ask QUESTION       hear a clip, compare takes or judge a whole mix
    corner evidence N [--check-audio]          measured results and optional snapshots
    corner ratchet [N]                         check the baseline or compare the next candidate
    corner gate N --sha SHA                    verify named SHA, sidecar and candidate bytes
    corner release N --preflight [--sha SHA]   read-only: predict every corner-release refusal
    corner release N --sha SHA ...             pass-through to release/corner-release
    corner explain ERROR|KEY [--episode N]     known cause and the exact repair commands
    corner lint [N]                            report-only fitness functions and doc budgets
    corner help [COMMAND] [--json]             catalogue (JSON <= 2 KB); COMMAND shows examples

Every command accepts `--json`, `--quiet` and `--project DIR` anywhere; mutating commands accept `--dry-run`.
`corner help COMMAND` prints the usage and worked examples of one command.

## Output contract

Default output is at most 15 lines (status 20, metrics 25). The last line is always:
`RESULT <ok|fail|refused|error> cmd=<name> ep=<N> secs=<t> [log=<path>] [key=value...]`.
`--json` prints one object: `{ok, result, cmd, episode, secs, summary[<=15], artifacts, errors, next, log}` plus command data.
Exit codes: 0 ok, 1 build/check failed, 2 usage, 3 refused by a guard, 4 environment error.

## Five-minute tool timeout (Goose execute_javascript)

`corner prepare`, `corner build`, `corner check` and `corner verify` run the work in a detached job (new session, inherited
flock on `/dev/shm/corner-locks/partN.lock`) and wait at most `--wait SECS`. Default is 240 s; maximum is
280 s, enforced so a call always returns before the 300 s tool timeout. If the job is still running the CLI
prints `state=running` and a log path, exit 0. Rerun the same command to attach and keep waiting, or run
`corner status N --brief`; use `--detach` to return immediately. If the tool kills the waiting CLI, the job
keeps running and the next call collects its result once instead of starting it again. Logs are in
`episodes/partN/checks/cli/` (or `/dev/shm/corner-logs/`), and one event per command is appended to `events.jsonl`.
Only the digest and, on failure, a short excerpt are printed; full logs stay on disk.
`corner release` is a thin pass-through: for long tier-2 steps use the `--detach` and `--status` flags
to monitor progress. If a call is cut, rerun the same command to resume from unfinished state.

## Production defaults under directed-v1

Start with [the production guide](../../corner/CONTRACT.md). The CLI checks the shared
entry points, forced probes and required reviews. `corner status N --brief` suggests the
next step from the actual receipts. Set the cast, readings and timing in the scene and voice
bank. Audition the takes and record picks and reasons before locking. Write the episode's
blocking, staging, sound design, test cases and special review targets in the hooks.

Review the slot changes, then use `corner prepare N` before the workprint. It commits the episode's
sources before final prep and records changed conform outputs separately. It leaves other slots
and their staged work alone. Use `corner build N prep` for uncommitted drafts.
After reviewing the workprint, run `corner prepare N --candidate`. Use the same command after
local corrections or an interrupted review. Re-audition and lock changed takes first.

A workprint, look or candidate runs missing or stale forced checks under the existing job
lock. The candidate requires a checked early edit and preserves previous encodes by SHA.
A successful candidate includes full verification and an evidence index. Check job completion,
then run `corner evidence N --check-audio`. The index binds the source, takes, assets, stems,
Blender imports, review reports, comparison sheets and decoded frames. Evidence, gate,
release prompt and preflight refuse missing or stale proof. Approval remains a separate
human decision. From the workspace root, `venv/bin/python -B tools/corner/tests/production_cycle.py 22`
rehearses prep, workprint, candidate and unchanged retries in a disposable checkout. It
uses the recorded trimmer for the archived takes and checks that retries preserve the movie,
sidecar and verification record. See [earlier production benchmarks](PRODUCTION_TESTS.md).

## Verify in one call

`corner verify N` checks the current movie in one detached job and stops at the first failure.
It reuses valid results only when the inputs, runtime, commands and evidence still match.
Readiness and release preflight run again. Use `--full` to force a new pass across all three groups.

* `standard` covers the normal and deep `video_check` probes and the episode scripts in
  `[verify] standard_tests` in `corner.toml`.
* `episode` covers other `episodes/partN/test_*.py` files and the declared reviews.
  Use `{master}` as the movie argument for reviews that need the encode.
* `release` includes the candidate decode and release preflight.

Directed episodes check readiness first. Full verification runs the engine decode before the
movie reviews and the release preflight last. The pre-render subset excludes movie-dependent
reviews even with an old candidate on disk. Optional absent scripts are skipped. Required
shared checks and supplied tests run automatically. A step passes on exit 0,
and the video checks also need their PASS line in the first 4 KB. Failures show the step,
command, `file:line`, error, repair commands and log when available.
`--only standard,episode` suits mid-iteration work before a candidate exists.
`--dry-run` prints the plan. The JSON report sits next to
the job log, and `corner status N --brief` shows the last verdict.

### Shared scene checks and optional episode constraints

Under directed-v1, both checks automatically exercise generated scenes, the episode's
timing and gestures, cameras, mouth shapes and mix. Deep adds movie worker and
pixel comparisons. Look for `scenes` and `retimed` on the PASS line even without
an episode preflight file. See [the field guide](../video_check.md#automatic-checks-for-directed-episodes).

Both forced probes run the episode's `preflight.constraints(play, c)` hook automatically
when present. See [the checker contract](../video_check.md#optional-production-constraints)
for contact, Foley, ownership, clearance, dialogue retiming, eyelines and cut continuity.
Keep existing properties and frame checks. Look for `constraints=N` on the checker PASS
line and `property=...` with a case on failure. The checker remains self-contained.
Use the workspace checker.

After a failed `corner check N` or `corner check N --deep`, run `corner check N --replay`
with the same project and cache to diagnose saved cases. A replay neither generates
fresh cases nor certifies a pass. It can fail if there are no saved cases. The
episode wrapper and `verify --changed` can use different cache directories. For
a verification failure, repeat its printed command using `--replay` in place of
`--force` in that same environment, or reproduce it with `corner check` first.
After fixing the cause, resume the build to refresh affected checks.

### Short development passes

`corner verify N --changed` runs the standard and episode groups. Preview with `--dry-run`.
For the shared checker’s standard invocation it validates separate normal and deep passes
using the checker's own dependency, environment and GPU checks. Custom checker invocations,
and undeclared scripts run fresh. Directed development passes omit movie reviews and never certify a render. `--changed` refuses
release groups and episodes in release. A development pass cannot certify a candidate.
The renderer obtains production checks automatically. After a successful candidate, continue to evidence review.

An episode may opt deterministic scripts into reuse in `episodes/partN/verify-inputs.toml`. Use the
group and name from `corner verify N --dry-run --json`. For example, a test reading an
external asset tree and writing a report could declare

    [checks."episode/test_props"]
    inputs = ["episodes/partN/media/props"]
    outputs = ["episodes/partN/checks/props.json"]
    gpu = true

Use project-relative files or directories, one or more inputs, and `outputs = []` for a
test without outputs. Include every external dependency. The CLI adds `episodes/partN/`, `engine/`,
`episodes/partN/build.sh`, command, interpreter and environment, plus EGL identity when requested.
Missing or linked inputs, changed reports and unknown declarations cause a rerun. Receipts
in the configured cache are written only after a stable pass. Revisit declarations when
changing dependencies and omit tests with live or untracked inputs. Review the inherited `verify-inputs.toml` after each fork.

### Read source in small pieces

    corner inspect engine/wardrobe.py --outline
    corner inspect engine/wardrobe.py --symbol hand
    corner inspect engine/wardrobe.py --callers hand
    corner inspect engine/wardrobe.py --changed

Paths are project-relative. Inspection parses Python without importing it. Use `--summary`,
`--imports`, qualified names, `--page 2` or `--budget 400` as needed. Budgets approximate
three characters per token, with up to 12 source lines per text page. For longer functions
`--json` puts the entire budgeted page in `content` without the line limit. Diffs use Git HEAD
or `--base FILE.py`. Supply a previously seen `--if-sha PREFIX` (12–64 hex digits) to suppress
unchanged source.

`--callers NAME` lists the calls of a function, class or `Class.method` defined in the file. It
searches the root scripts, `engine/`, `kit/glb.py`, this folder and the episodes, without their
output folders, and resolves imports as the episode runner does: tools/corner, engine, episode,
project root. It follows aliases, from-imports, star imports and `getattr(module, "NAME")`, and
skips other definitions with the same name. An episode's definition is searched in that episode
only. `~` marks a call matched by name alone: a method on an object it cannot trace, or an engine
parameter named after the episode module, such as `mix.design(...)`. For a name the file only
imports, the search moves to its definition and says so. Other names fall back to call sites in
this file.

### Review and preserve evidence

    corner review N --speech --listen
    corner review N --line ID
    corner review N --frame 105
    corner review N --frames 90:111:2 --sheet
    corner review N --jitter --sheet
    corner evidence N --check-audio
    corner review N --shot ID --sheet
    corner review N --frames 0,1,2 --crop 60,120,240,240
    corner evidence N --archive-iteration first
    corner review N --changes --compare previous --sheet
    corner evidence N --snapshot second

The default movie is `episodes/partN/candidate.mp4`. Candidate bytes must match its sidecar.
Both commands accept `--movie` under the same episode output, `--board` instead of
`episodes/partN/shots.json`, and `--checks` for a different engine report. Use the board for that
edit, with contiguous zero-based `[start,end)` frames and unique shot IDs. Evidence
requires a passing full decode for the movie SHA, shot count and frame count. Only review
of an explicit preview can work without checks. A report describes recorded measurements.
`--check-audio` evaluates loudness, peak and all three sync windows. `--check-delivery`
checks the released MP4 against its recorded approval, measurements and verification.

`--speech` reads the matching `audio-review.json` beside the checks. It builds a local
HTML listening page and stereo WAVs in `work/comparisons/`. Each clip pairs the exact
line with a second version including up to half a second on either side. Use `--line ID`
for a specific delivery, including an unflagged one. The list includes internal
pauses of 350 ms or more. It never vetoes a take. `--listen` adds advice to each line. A transcript
difference is judged alone and against the locked take, low correlation is checked for a broken
word and a long pause for a broken phrase. Without a backend the review still finishes and says so.
The [measurement notes](../../corner/benchmarks/TOOLS-BASELINE.md) explain what Parakeet, signal
measurements and listening can establish.

`--frame F` writes an unlabelled native-size PNG. Frame ranges use an exclusive end.
`--jitter` decodes the movie once for optical flow, restarting at cuts. A shot summary
includes the mean of per-frame 90th percentile speeds and the peak 95th percentile
reversal count across grid points over half a second. Coordinates and displacement
use a 720 px wide picture. The screen includes camera motion, props and effects.
Review the suggested moments in context. The full breakdown is in `--json`.

Review lists matching pages beside `checks.json`. `--overview` samples shot midpoints,
`--motion` uses recorded extrema and neighbors, and `--contacts --events FILE` accepts
an array such as `[{"id":"touch","frame":12}]` or a JSON object with an `events` array.
Add `--sheet` or `--crop X,Y,W,H` for a numbered PNG in `comparisons/`, 12 frames per
`--page`. Extraction and comparison require FFmpeg, with ffprobe for crops.
`--compare previous` selects the most recent distinct archived candidate by file time.
Specify an explicit movie for another baseline. Comparison uses decoded frame hashes
and timestamps at each index, with a separate audio difference flag. The CLI caches
hash lists under `limits.cache_dir/review` by movie bytes, FFmpeg binary and options.
It recomputes shot membership from the selected board. A retimed cut can change every
later frame. `--json` includes ranges and shot IDs. Always inspect
the whole movie and listen through the encode.

Reports are read-only by default. `--snapshot LABEL` stores report text, JSON, board
and checks in `episodes/partN/checks/evidence/LABEL/`. Use `--archive-iteration LABEL` for a
single comparison movie at `episodes/partN/versions/LABEL.mp4`.
Both commands refuse existing labels.
Preserve production inputs, creative notes and other evidence separately. Use `--dry-run`
to preview paths without writes or decoding. These tools never approve or release.

### Ask what something sounds like

    corner listen take.wav --ask "Is there a long pause? After which word?"
    corner listen old.wav new.wav --ask "Which recording ends more like ee than oo?"
    corner listen line.wav --ask "Is this sung or spoken?" --choices sung,spoken
    corner listen old.mp4@12:14.5 new.mp4@12:14.5 --ask "Which has a dropout?"
    corner listen films/part25.mp4 --ask "List each spoken line with its start time."

Any file FFmpeg can decode works, up to six takes and three minutes in total. `@START:END` is in
seconds. Leave a quarter second around a word, since a hard cut can sound like a fault.

Takes are A, B, C in the order listed and a question can name them that way. The model never sees file
names, so “the old one” means nothing to it. A question containing “which” gets a verdict. Every take is
heard in every position and all the answers must match. The result can also be `no audible difference`
or `inconclusive`, and both exit 0. Other questions return one description per order. `--choices` asks
about one recording with the options both ways round.

The command starts `codex app-server` with the existing ChatGPT sign-in and no API key. Its throwaway
home links to the login, which this code never opens. The clips go to OpenAI, each question in a new
thread without tools. All agents together share three places. Codex waits out rate limits itself,
often for half a minute. `week=` shows how much of the weekly Codex allowance is used. Finished
answers stay in `.listening/`, so the same question about the same samples is free and a rerun
continues after a timeout. `--fresh` asks again. If Codex, the sign-in or the allowance is missing
the command exits 4. No build, gate or release step calls it.

### Compare with the last delivered episode

Run `corner ratchet` from anywhere in the workspace. It verifies the latest completed
delivery and compares the next candidate if one exists. With no candidate it points
to planning or production. Add `--json` for the measurements. Production and iteration
prompts use `corner ratchet N` and the usual review notes. No extra ledger is required.

Use `corner review N --changes` for a comparison with the previous saved version.
See the [comparison reference](../../corner/benchmarks/BENCHMARKS.md).
Review and release approval remain separate.

## release --preflight and explain: diagnose before the approval gate

`corner release N --preflight [--sha SHA]` is read-only. It imports corner-release's own library and
predicts its refusals for the current bytes: candidate and sidecar format, named or approved SHA, the
live engine against `episodes/partN/checks/candidate-engine.json` (real source edits fail; bytecode
in `engine/` is only a warning), checker arguments, required scripts and delivery conflicts.
Each finding prints the repair command
with the real paths filled in, then `NEXT fix, then corner release N --preflight`.

`corner explain` maps an error text, a `RESULT` line or a catalogue key to its cause and repair commands.
With `--episode N` (or an episode found in the text) it checks the live project and prints only what is
wrong now. `corner explain` alone lists every key; `-` reads the text from stdin.

## status --brief and fork

After an interruption, `corner status N --resume` adds paths, shot IDs, any
SHA-matched dialogue flags and a short tail of the existing review notes.
Use the current files and owner message to resolve stale notes.

`corner status N --brief` is the three-line digest: stage and SHA, the running job or last verify and
agent activity, and NEXT. `--brief --json` stays under 1.5 KB.

`corner fork N` defaults to the latest released film. Use `--from M` to pick the source archive.
The first line of `episodes/partN/EPISODE.md` must start with `# Part N`. The fork creates the stub when absent.
Earlier forks adapt the previous wrapper and runner. Directed forks preserve the storage
guard, install the shared wrapper, runner, verification defaults and release reviews, and
retain additional episode reviews for inspection. They never overwrite existing files.
The fork supplies the directed player, board, prep, render, voice and roster entry points,
plus starters for cues, blocking, voice settings, mix and special checks. See [Directing](../../corner/DIRECTING.md) for the format,
worked example and episode hooks. Use `corner build N prep` after locking takes. For one change,
edit a cue and run `corner direct N preview ID`. Compile and preview share the job lock, waiting,
dry run and JSON contracts. Fresh verification checks the direction receipts. Prep saves
declared dependencies and approved recordings in the episode for isolated rebuilds.
`corner fork` and `corner new` rebuild `REPO_MAP.txt` for the highest numbered stamped slot.
If the rebuild fails the claim stands. From `corner/`, use `python3 -B repo_map.py N`
to print your live slot's map without changing the shared file, even during another fork.
For maintenance after a fork or archive, `python3 -B repo_map.py` atomically refreshes
the default map and `python3 -B repo_map.py --check` checks it.
Under directed-v1, the CLI routes beat previews, workprints, looks and candidates directly
to `engine/render_cut.py`. It runs the wrapper's setup checks and calls `engine/movie.py`.
The generated wrapper uses that same command. An episode's `table_render.py` cannot select
another renderer. Keep custom work in the staging hooks described in Directing. Production
stops if it cannot start the workers safely. Verification and read-only release preflight
require the pipeline evidence in the candidate report.
See the [Four Stars rehearsal](DIRECTING_TESTS.md) for tests, limits and reproduction steps.

## Shipping

After explicit approval of the full SHA, use `corner release N --sha SHA`. Release checks the
committed sources, approved movie and full verification evidence. At exit 10, review the
card copied from a matching guide draft or complete the fallback template. Update the shared
continuity facts, commit only your guide edits and resume with the same command.
Shipping commits the MP4, card and checks under `films/`, removes work and generated stills
and moves the remaining episode files to `../archive/corner/partN/`. It then regenerates
the repository map. Retry the same SHA after interruptions. Git keeps the source
revision. Shared assets live in `library/`.
To reproduce a release, use a separate checkout of the recorded commit with local assets.

## Examples

    corner fork 14 --from 13 --dry-run
    corner prompt produce 12
    corner prepare 12
    corner build 12 workprint --wait 240
    corner prepare 12 --candidate --wait 240
    corner evidence 12 --check-audio
    corner release 12 --preflight
    corner explain "the live engine changed after the candidate was reviewed" --episode 12
    corner gate 12 --sha "$(cut -d' ' -f1 episodes/part12/candidate.sha256)"
    corner status 12 --brief
    corner prompt release 12 --sha <approved SHA-256>
    corner release 12 --status
    corner metrics --episodes 20-25 --json
    corner metrics --discover 26

Review the discovery candidates before adding them to `metrics/sessions.toml`.
Include all production threads, including restarts. See [the baseline](../../corner/benchmarks/TOOLS-BASELINE.md)
for timing, cache accounting and verified sleep intervals.

Tabular data stays in `corner.toml`; command code lives in `cornerctl/commands/<name>.py`.
The repair catalogue is `cornerctl/repairs.py`; the preflight probes are `cornerctl/preflight.py`.
Tests: `/workspace/venv/bin/python3 -B -m unittest discover -s tests` (from this directory).

## Parallel production

Use `corner new` to claim the next free slot. `corner fork N --from M` claims exactly N. A conflicting claim fails. Each running job uses a separate per-episode lock. Rejoin with the exact arguments in the hint, including depth and subsets. Use `corner lint N --strict --json` for structural failures. Use `corner evidence N --check-archive` to check retained local bytes and `--check-delivery` for the tracked delivery. Milestone saves and reference comparisons have no approval authority.

Use `corner prompt keep N` after delivery, `corner reference render` in isolation and `corner reference compare` to inspect the same shots. See the [contract](../../corner/CONTRACT.md), [style](../../corner/STYLE.md) and [history](../../corner/history/README.md).
