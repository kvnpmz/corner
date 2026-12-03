# Deterministic Scripts: Implementation Summary

Scope: This report summarizes work already done by four prior subagents.
This report is a new file. No existing file was changed.

## 1. Files created

| File | Owner | Purpose |
| --- | --- | --- |
| `/workspace/reports/deterministic-scripts-baseline.md` | Baseline and reuse subagent | Record foreman reachability, status facts, status byte sizes, the 7880 dry run, and exact measurement queries. Reference only. |
| `/workspace/reports/deterministic-scripts-chunk-reuse.md` | Baseline and reuse subagent | Record bunker chunk-driver rules and the choice to reuse the existing driver. |
| `/workspace/tools/agentcraft_digest.py` | Digest subagent | Print a small status digest for one or more ports. It is read-only and fail-closed. It writes no files. |
| `/workspace/tools/README_digest.md` | Digest subagent | Explain digest commands, printed fields, fail-closed rules, and the no-write guarantee. |
| `/workspace/tools/agentcraft_watch.py` | Watcher subagent | Build safe command lines for the existing decision watcher. Default mode prints only. Apply needs `--execute` and reviewed ids. |
| `/workspace/reports/deterministic-scripts-watcher-audit.md` | Watcher subagent | Record watcher facts, the 7880 dry run, skip reasons, and fixed launcher rules. |
| `/workspace/tools/session_verifiers.py` | Verifier subagent | Print or run a static verifier command map by port. `--self-test` checks mapped paths. It writes no files. |
| `/workspace/reports/deterministic-scripts-verifier-map.md` | Verifier subagent | List exact commands by port, human gates, guard items, and the no-universal-gate rule. |

## 2. What was deliberately not built

| Item not built | Decision | Reason |
| --- | --- | --- |
| Duplicate chunk driver for 7882 | Not built. | Bunker already has `render_chunks.py`. The existing driver is reused. |
| Truth-board updater | Not built. | No new script updates a truth board. |
| New watcher rewrite | Not built. | The existing `tools/agentcraft_decisions.py` stays unchanged. The new launcher only builds command lines. |
| Universal gate command | Not built. | Keep one port per command set. Use the exact mapped commands. Do not add init, force, or edit modes. |

## 3. Watcher status

- The dry run on port 7880 was: `python3 tools/agentcraft_decisions.py --dry-run --once --port 7880 --log /tmp/rev-plan-dryrun-7880.log`.
- The result was `DONE answered=0`. The dry run answered zero decisions.
- `d311` has kind `merge`. It stays with the user.
- `d504` through `d510` were skipped. Reason: `cwd outside worktrees: /workspace/films/001-first-3d-film/fast-lane-005`.
- No apply has been run. No answer was sent by the new scripts.
- `--approved-ids` is a gate, not an id filter. The existing watcher has no id filter. The user must review the dry-run log before apply.
- Adding `/workspace/films/001-first-3d-film` as a worktree root needs user approval.

## 4. No-interference statement

- No agentcraft state-changing command was run.
- No live foreman was contacted by the new scripts during verification.
- Nothing under `/root/.agentcraft/**` was read or written.
- No existing file was edited.
- No git state changed.

## 5. Acceptance results and next user action

### Post-write verification results

- `agentcraft_digest.py --help`: exit code `0`. It prints a usage line. No connection was made.
- `agentcraft_watch.py --help`: exit code `0`. It prints the fixed rules. No connection was made.
- `session_verifiers.py --self-test`: exit code `0`. It prints `SELFTEST OK checked=17`.

### Acceptance and next action by script

| Script | Acceptance result | Next user action |
| --- | --- | --- |
| `agentcraft_digest.py` | Help passes. The code calls only `agentcraft status --json`. It writes no files. It checks required keys, list types, item fields, exit code, JSON validity, and timeouts. | Run it with no arguments for ports 7879-7882. Use repeated `--port` flags for a smaller list. Use `--json` for one compact object. Review the output. |
| `agentcraft_watch.py` | Help passes and prints the fixed rules. The first command for each port is a dry run. Apply needs `--execute` and `--approved-ids`. Port 7882 always gets the bunker-rebuild root. Merge and question decisions are left to the watcher and the user. | Run the print-only launcher for 7880. Add `--extra-root /workspace/films/001-first-3d-film` only after approval. Read the new dry-run log and the ids. Answer `d311` by hand. Apply only after review with `--execute --apply --approved-ids <reviewed ids>`. |
| `session_verifiers.py` | Self-test passes with `SELFTEST OK checked=17`. It checks mapped path existence only. It does not run verifiers and does not connect to a port. | Run the print-only map first. Select ports with `--port`. Run mapped commands only when ready to collect results. Use `--run` only for that purpose. Let a human decide eye PASS for `picture_gate.py` and `gate_stills.py`. Keep `visual_contract.py` in `check` mode. |
