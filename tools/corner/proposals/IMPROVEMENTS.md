# IMPROVEMENTS — ranked backlog for the ratchet protocol

Take at most one unblocked engineering item per episode as a fixed planning decision (creatively heavy
episodes take none). Each move needs the seam test plus matched RGB frames, one ADR, a test, and an
expected metric change. After release compare KPIs with the prior three episodes; a regression above
20% needs a one-line ADR reason or reverts next episode.

| # | Item | Evidence | ROI | Risk | Phase | Status 2026-12-14 |
|---|---|---|---|---|---|---|
| 1 | `corner metrics` + baseline | needed to prove any gain | high | none | 1 | done (reproduces P5-P10 within 2%) |
| 2 | `corner status --json` (stage, SHA, agent digest) | recall lacks Corner state | medium | none | 2 | done (read-only; monitor proposal) |
| 3 | `corner prompt` kickoffs | 162 prompt-drafting messages | high | none | 2 | done (proposal wiring pending) |
| 4 | Blocking `corner build`/`check` runners + waiting rule | 39-48% of tokens follow polls | very high | very low | 2/3 | tool done; rule for Phase 3 |
| 5 | `PRODUCTION_RULES.md` by reference; slim PROMPT.md | P10 prompt 44k chars, P11 18.5k | high | low | 3 | proposal written |
| 6 | FILMMAKING diet (<=12 KB) + card continuity | 33.5 KB read 21 times | high | low-medium | 3 | proposal written |
| 7 | Guide draft at Tier 1, release N+1 overlaps N | 24-29 min release turns | high | low | 3 | proposal written |
| 8 | Generic release toolchain + `corner release` | 94-111 calls per release | high | medium (safety) | 4 | tool built; passthrough done |
| 9 | `library/` + `corner new` (stop copy-forward) | 82% lines carried, 6 identical modules | high | medium | 4 | ADR-0002 proposed |
| 10 | Legacy actor adapter (one dispatch path) | two code paths | medium | medium (RGB) | 5 | ADR-0002 proposed |
| 11 | Promote shared review/check tooling | 0.84-0.96 similar | medium | low-medium | 5 | pending |
| 12 | Action library + timeline data for acting | `acting.py` rewritten each episode | high long-term | medium-high | 5 | pending |
| 13 | Series state + planning continuity lint | 102 late story-QA messages | medium | low | 5 | pending |
| 14 | Pre-render checks parallel with render | ~5 of 10-min build | medium | medium (determinism) | 6 | pending |
| 15 | Incremental preview renders | 3-min full render per note | low-medium | medium | 6 | pending |
| 16 | Headless `codex exec --json -o`, output schema | turn-context noise, prompt drift | low-medium | low | 6 | pending |

Immediate Post-Phase-2 actions (with user OK; do while no production is mid-build):
1. Link `corner` into `/workspace/venv/bin` and apply the instruction diff/templates.
2. Wire `corner status N --json` into Session Monitor per `monitor-integration.md`.
3. Run `corner metrics --write` before planning the next episode and `corner lint`.

Unblocked next ratchet candidates: #5 and #6 (docs, low risk) once Part 12 is delivered; #9 after that.
