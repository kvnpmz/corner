# What to carry forward

Each entry names the decision, evidence, scope and reason to revisit it. Add new entries after delivery. Keep rejected approaches here so a later episode can tell what was already tried.

| Decision | Evidence | Scope and reason to revisit |
|---|---|---|
| Keep the longer lamp decay. | [First check](../out/part15/iterations/chandelier/candidate/checks.json) flagged frame 158. [Revised check](../out/part15/candidate/checks.json) cleared it. [Replay the pair](../benchmarks/BENCHMARKS.md). | Part 15 staging. Reuse the matched-frame review for fast light transitions. A light cue in another room needs its own timing. |
| Retain four painted-map samples. | [V6 study](../../../../test/v5_direct_720p/REPORT_V6.md) found stepping in the wood grain with one sample. Restoring four cost some speed and fixed the motion. [Part 15 settings](../out/part15/render.json) used four. | Reusable look. Reconsider only after a wide moving shot stays stable at the same delivery settings. |
| Keep delivery benchmarks on fast CRF 15. | The V5/V6 study measured 8.11 s and 5.13 s medians over 300 frames, but changed the encoder as well. The [preset rules](../PRODUCTION_RULES.md) separate iteration modes from delivery. | Compare timings at fixed settings before attributing a gain to a shader. |
| Leave the car in the study. | The [car report](../experiments/part15/car/REPORT.md) supersedes the earlier shape recipe and identifies its limitations. | No engine promotion or Part 16 casting decision. Revisit only if the new script calls for it. |

## Record a new decision

Use one row per decision. Include episode and shot, the old and new hashes or evidence paths, the measured and observed result, any cost, the chosen destination and the test that protects it. For a rejection, state what would justify another attempt.

## Earlier material

[Episode cards](../episodes/README.md) and the [filmmaking archive](../episodes/FILMMAKING-ARCHIVE.md) preserve continuity. The [character plan](../PLAN-character-animation.md), [overcast proposal](../SPEC-overcast-rebuild.md) and [earlier organisation survey](../SERIES-ORGANISATION-PLAN.md) are historical. Old preservation manifests name their original paths. For tooling decisions see the [CLI proposals](../../../../tools/corner/proposals/README.md).
