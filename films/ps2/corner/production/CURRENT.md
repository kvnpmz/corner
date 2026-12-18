# The Corner · Part 16

**Stage · Ready for the creative interview.** The latest delivery is [Part 15, Open Channel](../part15/EPISODE.md). Part 16 has no story brief, fork or candidate yet. The [contact study](../experiments/part16/hand-contact/STUDY.md) is optional and makes no story decision.

**Plan** in a dedicated session with `corner prompt plan 16`. Follow [PLAN_NEXT.md](../PLAN_NEXT.md). Read only the latest episode card before the first creative question. After the interview, save the brief at `part16/PROMPT.md` using the [template](../PROMPT_TEMPLATE.md).

**Produce** in a separate session with `corner prompt produce 16` once that brief exists. Read the brief and [FILMMAKING.md](../FILMMAKING.md), then [REPO_MAP.txt](../REPO_MAP.txt) before other files. Follow [PRODUCTION_RULES.md](../PRODUCTION_RULES.md). Return here for the comparisons.

## Begin from Part 15

```sh
cd /workspace/films/ps2/corner
export PATH=/workspace/venv/bin:$PATH OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 MESA_SHADER_CACHE_DISABLE=true
corner ratchet
corner fork 16 --from 15 --dry-run
```

Both commands are read-only. Check the [look and sound reference](../benchmarks/BASELINE.md). Pick one [improvement](IMPROVEMENTS.md) that matters to this script and define what would count as a regression. Preserve the control before changing it.

## Where the work belongs

| Work | Path from the project root |
|---|---|
| Reusable rendering, movement and sound | [engine/](../engine/) only for live imports. Keep episode-specific work with its episode. |
| Brief, script, board, acting, sets and tests | `part16/` with `build_part16.sh` beside it |
| Artwork, recordings and mix | `media/cast_part16/`, `media/part16/`, `audio/part16/` and `audio/mix_part16.py`. Reuse selected takes by hash. |
| Evidence | `out/part16/verification/` for reviews, `out/part16/iterations/` for prior candidates and `out/part16/comparisons/` for matched views |
| Studies and prior decisions | [Experiments](../experiments/README.md) · [History](../history/DECISIONS.md) · [Episode index](../episodes/README.md) |

The fork supplies seven wiring items. Adapt the cast assertion in `build_part16.sh`, the inherited `channel` names in workprint and look paths, and the checker, captions and take decisions in `part16/release.toml`. Keep the rebuild checker path consistent with the packaged copy. The fork lists 18 referenced scripts to adapt and omits the 40 old WAV paths. Add the new take list to `[pack].extra_sources`. The list of script references is not exhaustive. The mixer, artwork, staging and tests still need episode-specific work.

## Review and hand off

1. Save matching evidence for the early version and the change. Use the [benchmark procedure](../benchmarks/BENCHMARKS.md). Keep all in-progress notes under `out/part16/verification/` once preservation begins.
2. After the usual candidate checks, run `corner ratchet 16`. Check motion and audio in context, log limitations and link the comparison in `review-notes.txt`. Complete the existing verification and preflight.
3. **Stop at the checked candidate for explicit approval of its full SHA-256.** The comparison grants no release authority.
4. After approved delivery, preserve the new benchmark, record the decision and its test, and advance this page and the queue to the next episode. Retain the Part 15 record. See [the project map](../README.md) for the original implementation files.
