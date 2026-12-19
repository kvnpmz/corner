# The Corner

Start at the [latest card](films/part18.md) for **Hard Boiled**. See [release history](history/README.md) for the source locations, verified deliveries, gaps and old references in [series state](films/series-state.md).

## Between films

Use `corner ratchet` to review the latest delivery. The optional `corner prompt keep 18` session reviews the notes and compares the same shots against [style-1](STYLE.md). Keep existing films immutable. Use [the planning guide](PLAN_NEXT.md) in a separate session, with the [brief template](PROMPT_TEMPLATE.md).

## Making an episode

Work from `/workspace/corner` with the workspace venv first on PATH. Substitute the chosen number for N. Each slot under `episodes/partN/` has its own prompt, stamp, sources and outputs. Leave the shared engine, kit and library unchanged during production.

1. Read [Filmmaking](FILMMAKING.md), the [production contract and hooks](CONTRACT.md) and [directing guide](DIRECTING.md). Inspect [the source map](REPO_MAP.txt). Check Git and run `corner doctor`.
2. Preview the first bridge with `corner fork 19 --from 18 --dry-run`. Use `corner status N --brief` to follow a claimed production. See [CLI help](../tools/corner/README.md).
3. Review the full candidate, run `corner ratchet N` and record improvements and limitations in the slot’s `checks/review-notes.txt`. Stop for explicit approval of that exact full SHA-256.

[Films and cards](films/) · [Benchmarks](benchmarks/BENCHMARKS.md) · [Cast and assets](library/) · [Engine](engine/) · [Video checks](../tools/video_check.md)
