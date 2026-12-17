# corner-release

The Corner's standard tier-2 release. Python standard library only, no dependencies.
Run it with `/workspace/venv/bin/python3 -B`.

## Use

    /workspace/tools/corner/release/corner-release 10 --sha <sha> [--from STEP] [--until STEP] [--detach | --status] [--dry-run] [--json] [--scratch DIR]

Steps, in order: approve, promote, verify, guides, pack, rebuild, deliver.
Each step is idempotent and resumable through `out/partN/release/state.json`, which only a real release writes.
`--from` resumes, `--until` stops after a step, `--scratch` names the isolated restore root, `--package` names an archive, and `--compare-package ZIP` compares the pack selection with a built package without writing.
`--detach` starts the same run in its own session, prints the pid and log, and returns at once. `--status` reports the running pid, every step, the next step and the latest detached log in one call; add `--json` for one object.
Exit codes: 0 ok, 1 a check failed, 2 usage, 3 refused by a guard, 4 environment, 10 the guides stop.

One release per episode: the tool holds `/dev/shm/corner-locks/partN.lock` for a real run. A second release run while one is alive exits 3 with `another corner-release is running`, so a retry after a timed-out tool call cannot double-run. `--status` still reads the state and names the holder.

## Long calls

Part 10's measured release: approve and promote are seconds, verify 3m48s, guides stop immediately, pack about a minute, rebuild 11m15s, deliver about a minute.

Rebuild is the only step longer than a five minute tool call. Run pack on its own, then start rebuild detached:

    cd /workspace/films/ps2/corner
    /workspace/tools/corner/release/corner-release 11 --sha <sha> --from rebuild --until rebuild --detach

It prints `DETACHED`, the pid and the log path, and returns immediately; the process is in its own session so a tool timeout cannot reach it. Read it with:

    /workspace/tools/corner/release/corner-release 11 --status

`RESULT running` means the lock holder is still working. `RESULT incomplete` with `NEXT deliver` means the rebuild finished; run the plain command once to deliver. `RESULT guides` means the deliberate stop is waiting for the three edits. `RESULT released` means everything is complete. A failed detached run also leaves a `LAST ERROR` line. The step logs are in `out/partN/release/logs/`.

A step interrupted before its state record is redone from its start. Rebuild is the safe one to interrupt: it works in a scratch root and publishes nothing until it passes.

Omit `--until rebuild` when you do not need to look between the two: the same detached process then delivers straight after the rebuild instead of waiting for the next call.

Resume with the plain command, which starts at the first step without an ok record. `--from` forces a step to run again, so naming `pack` after it succeeded is refused as an existing package.

## What it does

1. approve: 64 hex SHA, `sha256sum -c`, the recomputed candidate hash and the named hash must agree.
2. promote: exclusive byte copy to `out/partN.mp4`, seals `partN/frozen/engine/` and `partN/frozen/release/` with manifests, records the approval and source hashes.
3. verify: frozen imports, both forced `video_check` runs, `engine/check.py`, the render proof, the configured reviews and every earlier master and package.
4. guides: writes the 13 factual lines of `partN/EPISODE.md`, bumps only the number in `PLAN_NEXT.md`, prints the FILMMAKING.md edits, then exits 10.
5. pack: a fresh ZIP with `input-manifest.json`, the frozen trees, the guides and a `RESTORE.md`; stream-verifies it and publishes it by exclusive link with a `.sha256`.
6. rebuild: restores the ZIP into an empty root, verifies every hash, rebuilds with the frozen engine and requires the approved master bytes exactly.
7. deliver: `out/partN/delivery/` with `SHA256SUMS`, `INDEX.md`, checked links and byte-equal packed guides.

## Episode differences

Optional `partN/release.toml`, or an override in `episodes/partN.toml`. Keys: `[verify]` review commands with a `{master}` placeholder, `[pack]` extra docs and directories, `[rebuild]` commands. A missing review script is reported, not fatal, unless `required = true`.

With neither file, the pack extra sources and the rebuild commands carry forward from the newest earlier episode's config, with its episode number replaced by this one. The run prints `CONFIG carried` and where it came from; verify assertions are not carried. Iterations are read from `out/partN/iterations`, the checker and reviews get `partN`, and checks use the scripts' own exit status. The defaults follow the current convention, not Part 10's hard-coded lists.

## Use it for Part 11

Paste this into the Part 11 production session when the candidate is approved, replacing the placeholder with the full approved SHA-256:

> I approve Part 11 for release, SHA-256 <approved SHA-256>. This replaces the release section of your prompt. Do not rebuild the candidate: these bytes are the approval. Do not create release.py, package.py, rebuild.py, deliver.py, publication.py or render_proof.py. From /workspace/films/ps2/corner run /workspace/tools/corner/release/corner-release 11 --sha <approved SHA-256>. It stops at the guides step with exit 10. Edit part11/EPISODE.md, FILMMAKING.md and PLAN_NEXT.md as it says, then run it with --from pack --until pack. Rebuild takes about eleven minutes, so start it with --detach: /workspace/tools/corner/release/corner-release 11 --sha <approved SHA-256> --from rebuild --until rebuild --detach. It prints the pid and the log and returns at once. Check it with /workspace/tools/corner/release/corner-release 11 --status at most three times, about four minutes apart (sleep 240 between checks): RESULT running means wait; RESULT incomplete with NEXT deliver means run the plain command once to deliver; any other incomplete, or a LAST ERROR line, means stop and report it and never start a second rebuild. If a call is cut by the five minute limit, rerun the plain command; it resumes at the first unfinished step. While you edit FILMMAKING.md, replace the Release gate's six wrapper steps and the executable map row that names release.py with the corner-release command so later episodes follow it. Report every local path, the digest, the checks and the reproduction result.

## Adoption

`PROMPT_TEMPLATE.md` Tier 2 now names `corner-release`, and `../proposals/PROMPT_TEMPLATE-tier2.diff` is kept as the record. The Part 11 release rewrites `FILMMAKING.md` lines 17 to 22 and 58. `SERIES-ORGANISATION-PLAN.md` line 225 still describes the old flow. `part11/PROMPT.md` is history and stays as used.

Tests: `cd /workspace/tools/corner/release && /workspace/venv/bin/python3 -B -m unittest discover -s tests`
