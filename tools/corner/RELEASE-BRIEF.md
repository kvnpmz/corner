# Standard release tool: build brief

You are a fresh session. Build one standard tool that performs The Corner's tier-2 release for any episode. A release should become one command with a short report.

Today it is an agent turn. Part 10's took 29 minutes, 112 model calls and 20.9M tokens; Part 9's took 24 minutes. Background is in `/workspace/tools/corner/PLAN.md` (sections 1, 2.5 and 7.2). This brief pulls that plan's Phase 4 item 1 forward.

**Generalise the proven Part 10 code. Do not invent new release logic.** Keep every fail-closed check and every exclusive-create (never overwrite) rule.

## 1. Read first (ranges only, no whole-file dumps)

1. `/workspace/films/ps2/corner/FILMMAKING.md`: the "Release gate" section only. Use `rg -n '^## ' FILMMAKING.md`, then `sed -n`.
2. `/workspace/films/ps2/corner/build_part10.sh`: the `promote`, `verify`, `pack` and `deliver` cases and the `gate()` function.
3. `part10/{release,publication,package,rebuild,deliver,storage,render_proof}.py`, about 550 lines. They are correct for Part 10 but hard-code the episode about 40 times: `APPROVED`, `ENGINE_LIST`, `out/part10`, `part10/`, `Part-10`, and fixed lists such as `DOCS`.
4. `part11/PROMPT.md`: the "Tier 2" section only (read-only). Part 11 dropped those scripts, and its wrapper has no `promote`, `verify`, `pack` or `deliver` modes.

## 2. Guardrails

- **Part 11 production may be running.** Check with:

  ```bash
  python3 /workspace/tools/recall/recall.py --budget 1500 codex-recent -l 5 --within 30
  pgrep -af 'build_part|/play.py|/print.py|video_check|blender -b'
  ```

  The tool you build must never interfere with a running session.
- **Write only** under `/workspace/tools/corner/release/` and scratch directories (`/dev/shm/corner-release-work/`, or `mktemp -d` under `/var/tmp`). Other sessions own the rest of `/workspace/tools/corner/`, so leave `PLAN.md`, the baseline JSON, `cornerctl/`, `metrics/` and `proposals/` alone. The exception is your one proposal file in section 5.
- **Never modify** any of these:
  - `engine/`
  - `FILMMAKING.md`, `PLAN_NEXT.md` and `PROMPT_TEMPLATE.md`
  - `part11/**`, `build_part11.sh` and `out/part11/**`
  - anything released: `out/partN.mp4`, packages, deliveries, `partN/frozen/` and `episodes/`
- **Run nothing real.** Do not run any `build_partN.sh` mode or `partN/*.py` release script for real.
- **Part 10 is read-only.** You may read its files and open its ZIP in read mode.
- **No commits, pushes, network or `/mnt`.**
- **Waiting rule.** If a command runs over 30 s, wait with the longest permitted yield (Codex: `write_stdin` with empty chars and `yield_time_ms: 300000`). Never poll with `tail` or `sleep` loops.

## 3. Design

**Entry point.** `/workspace/tools/corner/release/corner-release N --sha SHA [--from STEP] [--until STEP] [--dry-run] [--json] [--scratch DIR]`. Python standard library only. Run it with `/workspace/venv/bin/python3 -B`.

**Steps, in order.** Each is idempotent and resumable through `out/partN/release/state.json`, which is written only during a real release:

1. **approve.** The SHA must be 64 hex characters, `sha256sum -c out/partN/candidate.sha256` must pass, and the recomputed candidate hash must match. Refuse with exit 3 unless all three agree.
2. **promote.**
   - Exclusively create `out/partN.mp4` as a byte copy, never a re-encode. Refuse if it exists and differs.
   - Seal the exact candidate engine into `partN/frozen/engine/` and a copy of this tool into `partN/frozen/release/`, each with a manifest, so restores work offline.
   - Record the approval and the source hashes, generalising `release.py` `promote` and `record`.
3. **verify.** Run these against the promoted bytes:
   - frozen imports resolve inside `partN/frozen/`
   - both forced `video_check` runs, through the episode's `run` wrapper
   - `engine/check.py` on the master
   - the render proof (frozen against live raw RGB on a few frames), generalising `render_proof.py`
   - the episode's own review commands from its config
   - a check that every earlier master and package is unchanged
4. **guides.** This is a deliberate stop.
   - Print exactly what must change:
     - the `partN/EPISODE.md` card: at most 15 lines, one fact per line, covering title, master, SHA-256, frames, duration, script, package, delivery, cast, wardrobe, objects and owners, ending, and continuation
     - FILMMAKING.md "Continuity facts"
     - the number in the first sentence of `PLAN_NEXT.md`
   - The tool may bump the PLAN_NEXT number itself. Verify by diff that only that number changed.
   - It may also pre-fill the card's factual lines: title from SCRIPT.md, master path, SHA, frames and duration from ffprobe, and the package and delivery paths.
   - Then exit 10 with `next: edit …, then corner-release N --sha SHA --from pack`.
   - On resume, validate: the card is at most 15 lines and contains the SHA, FILMMAKING.md mentions the new SHA and script path, and PLAN_NEXT says N+1.
5. **pack.**
   - Use a fresh ZIP name (default `out/partN/Part-N-production.zip`). Refuse if it exists.
   - Write an input manifest with every packed file's SHA-256. The ZIP holds the guides, frozen engine, frozen release tool, sources, assets, takes, checker, evidence and restore instructions.
   - Generate the delivery map deterministically. Generalise the selection in `publication.py` and `package.py`.
   - Stream-verify the ZIP, publish it by exclusive link, and write the `.sha256` sidecar.
6. **rebuild.**
   - Do an isolated offline restore from the ZIP into a fresh root and verify every hash.
   - Rebuild with packaged inputs and the frozen engine only, and require the approved master bytes exactly.
   - Write `reproduction.json`.
   - Real releases keep Part 10's behaviour (a scratch root under `out/partN/`). Tests use `--scratch`.
7. **deliver.** Build `out/partN/delivery/` with `SHA256SUMS`, `INDEX.md` and links. Run `sha256sum --check --quiet SHA256SUMS`, and confirm the packed guides are byte-equal to the live ones.

**Per-episode differences.** These live in optional TOML: `partN/release.toml`, owned by that episode's session, or an override at `/workspace/tools/corner/release/episodes/partN.toml`.
- Keys: the review commands for verify (with a `{master}` placeholder), extra docs and directories to pack, and the render-proof frames.
- Defaults reproduce Part 10's lists.
- A missing optional review script is reported, not fatal, unless it is marked required.

**Output.** Follow PLAN.md section 7.2: at most 15 lines per step, a final `RESULT …` line, a `--json` option, and exit codes 0 (ok), 1 (a check failed), 2 (usage), 3 (refused by a guard), 4 (environment) and 10 (guides stop). Full logs go to `out/partN/release/logs/` in real runs, or the scratch directory otherwise.

## 4. Acceptance tests (all must pass before you stop)

1. **Unit tests.** `cd /workspace/tools/corner/release && /workspace/venv/bin/python3 -B -m unittest discover -s tests`. Build a synthetic mini-episode in a temp dir (a tiny candidate file, a fake `run` wrapper and fake review commands) and run all seven steps end to end. Also test the guards:
   - a wrong SHA exits 3
   - an existing, different master exits 3
   - an existing ZIP name exits 3
   - resuming after the guides stop works
   - a tampered packed file makes `rebuild` fail

   The suite must finish in under 30 s.
2. **Part 10 equivalence, read-only.** `corner-release 10 --sha 95df0b345d82a5a6d42dc4ee152ba9c6a6c66299fc0c571b4ef33b92933f1dac --dry-run --compare-package out/part10/Part-10-production.zip` computes the file selection and hashes that `pack` would use. It compares them with the ZIP's `input-manifest.json`.
   - The path sets must match exactly.
   - Hash differences are allowed only for files edited after the Part 10 release. Check `git log` for each, and expect FILMMAKING.md and PLAN_NEXT.md. List every difference.
3. **Dry runs.**
   - `corner-release 10 --sha 95df…1dac --dry-run` reports "already released" and changes nothing.
   - `corner-release 11 --sha` followed by 64 zeros and `--dry-run` refuses at approve and lists what Part 11 still lacks.
4. **Optional full rebuild.** Only when no other build, render or checker is running, do a full isolated rebuild of Part 10 from its ZIP into a `--scratch` root outside `out/part10/`, reproducing `95df0b34…` byte for byte. If you skip it, say so and give the exact command.
5. **Protected files unchanged.** Record SHA-256s of `engine/`, `part10/`, the guides and `out/part10.mp4` before you start, and verify them at the end.

## 5. Deliverables

- `/workspace/tools/corner/release/`: the tool, its tests and a `README.md` of at most 60 lines.
- A README section, "Use it for Part 11". It holds the exact approval message to paste into the Part 11 production session once its candidate is approved. The message tells that session to write `part11/release.toml` if needed and to run `corner-release` instead of re-creating release scripts. Write it in plain sentences with no dashes or semicolons.
- `/workspace/tools/corner/proposals/PROMPT_TEMPLATE-tier2.diff`, which replaces the template's Tier 2 section with the `corner-release` command. Do not apply it.

## 6. Report, then stop (at most 25 lines)

Report:
- the files created
- test results with timings
- the Part 10 equivalence result (path match and listed hash differences)
- any skipped tests and why
- confirmation that the protected files are unchanged
- the paste-ready Part 11 approval message
