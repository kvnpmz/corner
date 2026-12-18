# Experiments

| Study | State | Next use |
|---|---|---|
| [Part 16 hand contact](part16/hand-contact/STUDY.md) | Proposed, with twelve Part 15 comparison frames | Choose an equivalent action once the board exists. |
| [Part 15 asset and script lanes](part15/README.md) | Historical | See the [car report](part15/car/REPORT.md) for the hand-built mesh, the earlier recipe and the limitations. No car is committed to the Part 16 story. |
| [Light and performance](../../../../test/README.md) | Independent controls | Look up the V4 character reference and V5/V6 findings. The working paths stay fixed. |

Use one folder per question under `experiments/partN/`. Start from [the study form](STUDY.md). Keep original inputs intact, avoid imports into live code, and store any local study output in the study's ignored `out/`. Once episode preservation starts, keep evolving work under `out/partN/verification/` and save production inputs with the episode.

Compare against the [baseline](../benchmarks/BASELINE.md), retain the failed cases and add the result to the [decision history](../history/DECISIONS.md) when the episode closes. A useful shot-specific change stays with that episode. Move a reusable fix to the live engine only with evidence and a test that fails on the old behavior.
