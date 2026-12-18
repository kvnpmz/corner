# Decisions behind the Part 15 look

These examples explain what was tried and why. Later findings belong in each episode’s own review notes.

| Decision | Evidence | Scope and reason to revisit |
|---|---|---|
| Keep the longer lamp decay. | [First check](../../films/ps2/corner/out/part15/iterations/chandelier/candidate/checks.json) flagged frame 158. [Revised check](../../films/ps2/corner/out/part15/candidate/checks.json) cleared it. [Replay the pair](Benchmarks/BENCHMARKS.md). | Part 15 staging. Reuse the matched-frame review for fast light transitions. A light cue in another room needs its own timing. |
| Retain four painted-map samples. | [V6 study](../../test/v5_direct_720p/REPORT_V6.md) found stepping in the wood grain with one sample. Restoring four cost some speed and fixed the motion. [Part 15 settings](../../films/ps2/corner/out/part15/render.json) used four. | Reusable look. Reconsider only after a wide moving shot stays stable at the same delivery settings. |
| Keep delivery benchmarks on fast CRF 15. | The V5/V6 study measured 8.11 s and 5.13 s medians over 300 frames, but changed the encoder as well. The [preset rules](../../films/ps2/corner/PRODUCTION_RULES.md) separate iteration modes from delivery. | Compare timings at fixed settings before attributing a gain to a shader. |
| Leave the car in the study. | The [car report](../../films/ps2/corner/experiments/part15/car/REPORT.md) supersedes the earlier shape recipe and identifies its limitations. | No engine promotion or Part 16 casting decision. Revisit only if the new script calls for it. |

## Earlier material

[Episode cards](../../films/ps2/corner/episodes/README.md) and the [filmmaking archive](../../films/ps2/corner/episodes/FILMMAKING-ARCHIVE.md) preserve continuity. The [character plan](../../films/ps2/corner/PLAN-character-animation.md), [overcast proposal](../../films/ps2/corner/SPEC-overcast-rebuild.md) and [earlier organisation survey](../../films/ps2/corner/SERIES-ORGANISATION-PLAN.md) are historical. Old preservation manifests name their original paths. For tooling decisions see the [CLI proposals](../../tools/corner/proposals/README.md).
