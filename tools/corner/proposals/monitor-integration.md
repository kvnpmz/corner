# Monitor integration (proposal; do not apply in Phase 2)

Checked 2026-12-14: `/workspace/tools/session-monitor/collect.py` has `poll()`/`digest()` JSON and a
`state.json`, but no Corner episode data, and recall has no `--json` API yet. Do not parse rollouts a
second time; call the Corner CLI for Corner rows only.

- Map each Corner production Codex row to N from the thread/kickoff or `session_index.jsonl`.
- Once per changed row (cache keyed by session id + last activity + candidate mtime), run
  `/workspace/tools/corner/corner status N --json` (read-only, ~0.5 s, cap 5 s). The object carries:
  `stage`; `candidate` ({path, sha256, verified}); `master` ({path, sha256, bytes, verified, source});
  `delivery`; `package`; `media` ({frames, duration}); `agent` ({waiting, turns, calls, input_M,
  compactions, assistant_lines, last_tool_call}); `processes`; `next_hint`.
- Add one board line per Corner card: `Part N • <stage> • candidate <sha12|none> • master <verified|none>`,
  plus `NEXT <next_hint>` when `agent.waiting` is true. Keep recall tallies and verdict lines; check
  verdicts stay in the monitor verdict or digest.
- Cache the JSON under the monitor cache and invalidate on candidate/sidecar/events mtime. `corner status`
  is read-only and honours `corner.toml`; pass `--project` when needed. If recall later gains `--json`,
  reuse its structured session lookup instead of text parsing.
- Done when the board shows episode stage and candidate SHA for an active Corner session with no extra
  LLM call and no second rollout scan.
