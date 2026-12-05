# Handoff — cleanup first, then one fresh film

Prepared 2026-12-03 15:12 local. Use a fresh AgentCraft port, not 7878/7879/7880/7881. Recommended port: 7883. Use `AGENTCRAFT_PORT=7883` for every CLI command.

> **Stale state (checked 2026-12-05).** `/root/.agentcraft` and `films/001-first-3d-film/`
> no longer exist, and no `agentcraft` CLI is installed. The goal/task snapshot and the
> worktree paths below are therefore unresolvable; the PolyFork section still holds
> (`tools/polyfork` exists).

## Current state (real status snapshot)

- Goals: g1:active 75%, g2:active 50%, g3:done 100%, g4:done 100%, g5:done 100%, g6:cancelled 0%.
- g1 tasks: t1 done, t2 done, t3 blocked, t4 cancelled, t5 done. Remaining worktree: /root/.agentcraft/film/worktrees/001-first-3d-film/kit-t3 at b79fcc7.
- g2 tasks: t6 blocked, t7 blocked, t8 done, t9 done. Remaining worktree: /root/.agentcraft/film/worktrees/fast-lane-002/kit-t7 at f2a1661.
- g3 is a passing CPU-rasterizer film: /workspace/films/001-first-3d-film/fast-lane-003/final.mp4, commit d1beea6.
- g4 is a passing raea-native film: /workspace/films/001-first-3d-film/fast-lane-004/final.mp4, commit 03a448a; g5 report later added commit 37d6be5.
- g5 honestly failed and has no MP4: /workspace/films/001-first-3d-film/fast-lane-004/FINAL_REPORT_g5.md and evidence/probe/speed_g5_quoted.json. Real values: preflight exit 0, probe exit 12, 34.383 s/frame, 31.86876 s/frame after one cut, 28,681.88 s projected for 900 frames vs a 75 min cap.
- Open decision d311 is stale bookkeeping: context says "Merge refused: worktree wren-t14 is merged"; t14 commit 3e6917e and merge b34b664 are already in fast-lane-003 master d1beea6. Do not answer merge decisions unless the user explicitly asks. If the CLI cannot clear it, document it.

## Hard rules

1. No rendering in the cleanup phase.
2. No threshold, gate, profile, renderer or film-content edits in cleanup.
3. No network installs, sudo, push, publish, or deploy.
4. No copied, extracted, stock, or reference frames as render inputs.
5. No writes outside the named repo/project unless the user explicitly authorizes them.
6. Do not use 7878, 7879, 7880, or 7881.
7. Poll every 2 minutes; do not sleep for 30 minutes.

## PolyFork asset source (new film only)

PolyFork is installed at `/workspace/tools/polyfork`. Use it for real, metre-scaled, palette-matched assets instead of asking the model to fabricate place/prop/character geometry.

- Place-building MCP: `https://polyfork.dev/mcp/world`
- Required calls when building the next film: `find_place`, `get_place`, `find_prop`, `get_character`.
- Offline catalog: `/workspace/tools/polyfork/catalog/catalog.json`
- CLI: `/workspace/tools/polyfork/node_modules/.bin/polyfork`
- Setup notes: `/workspace/tools/polyfork/SETUP.md`
- Record each used asset ID and SHA/hash in the evidence package. At minimum write `evidence/polyfork_assets.json` with `tool`, `query`, `asset_id`, `sha256_or_revision`, `source_url`, and where it was used.
- Free low-poly GLBs work without an account. If an API key is needed, request it from the user rather than inventing one.
- No copied reference frames: PolyFork assets are models/props, not reference video frames.

## Deterministic helper scripts (read-only / print-first)

These helpers already exist. Details: `films/_handoffs/reference/deterministic-scripts-implementation.md`.

- Compact status digest for old port 7880:
  `/workspace/venv/bin/python /workspace/tools/agentcraft_digest.py --port 7880 --json`
  - Read-only, fail-closed, writes no files.
  - If the port is down, it reports an error; it does not invent status.
- Safe decision watcher launcher:
  `/workspace/venv/bin/python /workspace/tools/agentcraft_watch.py --port 7880`
  - Default mode prints dry-run commands only; it does not connect, answer, or write.
  - It never builds answers for merge or question decisions; stale merge `d311` stays with the user.
  - `--execute`, `--apply`, and `--approved-ids` are for reviewed, explicit use only.
- Static verifier map:
  `/workspace/venv/bin/python /workspace/tools/session_verifiers.py --port 7880`
  - Prints the film verifier commands; `--self-test` checks mapped paths; `--run` executes only when explicitly requested.
  - It writes no files and does not connect to a Foreman port.

For the fresh 7883 session, use `AGENTCRAFT_PORT=7883 agentcraft status/decisions` directly unless the scripts are explicitly run with `--port 7883`; the helper script documentation was written around 7879-7882.

## Phase 1 — cleanup goal

Submit this goal on port 7883:

"Read /workspace/HANDOFF_CLEANUP_AND_NEXT_FILM.md. Perform only the cleanup phase. Do not render, edit thresholds/gates/profiles/renderer, change film content, or answer merge decisions. Cancel/close stale g1/g2 tasks t3, t6, t7 if the agent tooling supports it; document any CLI limitation. Record why g1/g2 should be considered closed and why d311 is stale. Write /workspace/films/001-first-3d-film/CLEANUP_REPORT.md with real status --json values, task IDs, commit SHAs, worktree paths, and the d311 explanation. Finish with a <=6-line plain report."

Acceptance for Phase 1:

- CLEANUP_REPORT.md exists and quotes real status values.
- No new frames, no new MP4, no gate/threshold/profile/renderer edits.
- d311 is documented, not answered, unless the user explicitly authorizes answering merge decisions.

## Phase 2 — fresh film project scaffold

Only after Phase 1 is reported complete or clearly blocked:

1. Create /workspace/films/001-first-3d-film/fast-lane-006 with the fixed wrapper:
   - `cd /workspace/films/001-first-3d-film && ./film-system/film --dry-run --topic "a lone traveller crossing an empty West Texas plain toward a low sunset" --style no-country --seconds 30 --out fast-lane-006`
2. Edit only the new project SPEC before freezing:
   - Engine: project-local CPU software 3D rasterizer (Python/NumPy/PIL), based on fast-lane-003 src/raster3d.py, src/shots.py, src/render_frame.py.
   - Forbidden: React Three Fiber, plain three.js/WebGL, Blender Cycles at high spp, copied/extracted frames.
   - Target: visibly better than the marginal 6.0 pass; still must meet mean >=6/10 and no axis <4.
   - Look: visible traveller, low warm sun, long shadow toward lens, ochre/cream sky, dark earth, sparse scrub, readable in 1 s; no sky-only proxy.
3. Freeze the SPEC in a commit, git init the new project, and register it with `AGENTCRAFT_PORT=7883 agentcraft repo add /workspace/films/001-first-3d-film/fast-lane-006`.

## Phase 3 — fresh film goal

Submit a new goal on port 7883:

"Read /workspace/HANDOFF_CLEANUP_AND_NEXT_FILM.md and the frozen fast-lane-006 SPEC.md. Deliver a 30.000 s, 30 fps, 900-frame generated MP4 with audio using the project-local CPU rasterizer only. First run an uncontended 10-frame probe and a subject-visible 5 s proxy; Root will visually review contact sheets. Then render in <=330 s chunks, mux with ffmpeg, run numeric/provenance checks, and get a fresh critic verdict. Gates remain mean >=6/10 with no axis <4, or honest did-not-meet. No threshold/profile/renderer edits, no copied frames, no network installs, sudo, push or publish. Keep <=10 tasks, <=5 look renders, <=3 critic rounds. Final report: <=6 plain lines with exact paths, exit codes, scores and ffprobe."

## Definition of done for the new film

- final.mp4: 1280x720, 30 fps, 900 frames, ~30.000 s, playable, audio present.
- Numeric audit: 900/900 generated frames, no gaps, no black/blank/frozen duplicates, provenance clean.
- Visual audit: real contact-sheet read by an independent reviewer; mean >=6/10, no axis <4, or honest stop.
- Residuals named honestly; no criteria lowered.

## Recommended command sequence to close current port and open a fresh one

Close current port 7880:

```bash
PID=$(python3 -c 'import json; print(json.load(open("/root/.agentcraft/film/foreman.json"))["pid"])')
echo "killing AgentCraft film foreman PID $PID"
kill -TERM "$PID"
sleep 2
ps -p "$PID" -o pid=,args= || true
```

Open fresh port 7883 in the background (no terminal needs to stay open):

```bash
cd /workspace/agentcraft/foreman
setsid nohup env AGENTCRAFT_BACKEND=goose node --import tsx src/main.ts \
  --profile film-clean --port 7883 \
  --goose-provider opencode_go \
  --goose-model deepseek-v4.1-flash \
  --goose-worker-model hy4-flash \
  --repo /workspace/films/001-first-3d-film \
  > /tmp/foreman-film-clean-7883.log 2>&1 < /dev/null &
echo $! > /tmp/foreman-film-clean-7883.pid
sleep 5
cat /tmp/foreman-film-clean-7883.pid
tail -20 /tmp/foreman-film-clean-7883.log
```

Verify from any terminal:

```bash
AGENTCRAFT_PORT=7883 agentcraft status
```

Expected: `backend: goose ... auth ok`, workers `hy4-flash`.

## One-sentence slash-command prompt for a new Goose chat

`/agentcraft Read /workspace/HANDOFF_CLEANUP_AND_NEXT_FILM.md and follow it exactly on port 7883; cleanup first, no rendering until the cleanup phase is complete.`
