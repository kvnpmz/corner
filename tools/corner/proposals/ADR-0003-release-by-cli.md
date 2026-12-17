# ADR-0003: Release is a deterministic CLI, not an agent turn

Status: proposed (adopted for Part 11 via `release/corner-release`; wire through `corner release`).
## Context
Tier 2 took Part 9 24 minutes / 94 calls and Part 10 29 minutes / 111 calls / 20.9M input tokens,
although it is deterministic work: verify, pack, isolated rebuild, deliver. Part 11 dropped the
per-episode release scripts, so recreating them by hand is both expensive and error-prone. The
only human authorization is the exact candidate SHA-256 in chat.

## Decision
- Keep the sole gate on the exact full SHA-256 named in chat. `corner gate N --sha SHA` is a
  read-only check of named SHA, `candidate.sha256` and candidate bytes; any mismatch refuses.
- Keep the generic release tool `/workspace/tools/corner/release/corner-release` (stdlib only)
  sealed into each package. Steps are `approve, promote, verify, guides, pack, rebuild, deliver`,
  idempotent and resumable through `out/partN/release/state.json`; lock is
  `/dev/shm/corner-locks/partN.lock`. Never edit files under `release/`.
- `corner release` is a thin pass-through. Long steps use `--detach` (own session, returns pid and
  log) and `--status` (one call). `--from` resumes; `--dry-run` checks without writing. If a tool
  call is cut at five minutes, rerunning resumes at the first unfinished step; the lock prevents a
  double run and a second rebuild.
- The guides step stops with exit 10: the release agent only applies the drafted card and
  “Continuity facts” update, then resumes at `--from pack`. Tier 1 writes
  `out/partN/verification/guide-draft.md`; it edits neither guide.
- The package preserves the approved bytes exactly: isolated restore, hash verification, rebuild
  with the frozen engine, byte equality check, then delivery with `SHA256SUMS`.
## Consequences
- Release costs no LLM calls when driven by the CLI (about 15 minutes of compute, balancing older
  turns). Wrong hashes, existing masters and existing packages fail closed.
- The release tool is frozen into each package, so later tool fixes cannot alter old releases.
- `corner-release` tests (19) and the CLI passthrough tests are the regression guard.
