# The Corner · specification review

**Keep the production pipeline and improve it in small, verified steps.** The strongest reasons are the explicit scene clock, replaceable episode hooks, independent checks and recovery of an exact approved movie. The first priorities are source recoverability, reliable previews and cache correctness. The [findings and proposed sequence](findings.md) explain the evidence and trade-offs.

This is a review draft dated 24 December 2026. It describes the implementation recorded in `d1a3b16`, including post-Part 28 changes that were committed separately during this review. It adds no release rules and changes no production code. The existing [owner contract](../corner/CONTRACT.md) and the owner's current instructions remain authoritative.

## Where to start

| Question | Read |
|---|---|
| What does making a film involve? | [Complete journeys](features/00_journeys.feature) and [lifecycle](behavior.md#episode-lifecycle) |
| Which guarantees must survive a change? | [Identity, timing, media and recovery](behavior.md) and the scenarios below |
| Which module owns a decision? | [Architecture and extension points](architecture.md) and [workspace boundaries](workspace.md) |
| How would we compare another implementation? | [Evaluation procedure](verification.md), [scene vectors](vectors/scene.json) and [evidence from this review](evidence.md) |
| What should we do first? | [Confirmed gaps and proposed next steps](findings.md) |
| Which decisions are still open? | [Review questions](features/11_review_questions.feature) and [trade-offs](findings.md#what-the-implementation-cannot-decide) |

## Scenario index

132 scenarios and outlines expand to 227 examples. IDs stay with a behavior when a file moves. These are Gherkin documents, with the existing tests serving as evidence. The feature files do not execute the application.

| IDs | Subject |
|---|---|
| [J01–J04](features/00_journeys.feature) | Idea to delivery, corrections, shared faults and creative obligations |
| [P01–P12](features/01_planning.feature) | Interview, briefs, revision conflicts, number claims and recovery |
| [T01–T15](features/02_performance.feature) | Voices, locks, samples, edits, gestures, holds and cameras |
| [S01–S11](features/03_sound_and_subtitles.feature) | Mix, speech, script fidelity, overlap and decoded captions |
| [C01–C13](features/04_scene_checks.feature) | Properties, retiming, constraints, replay, geometry and poses |
| [B01–B14](features/05_build_and_picture.feature) | Preparation, rendering, media profile, stillness, equivalence and reuse |
| [V01–V11](features/06_verification.feature) | Verification scope, evidence, review packet, notes, card and gate |
| [R01–R12](features/07_review.feature) | Inspection, comparisons, listening, privacy and owner review |
| [L01–L12](features/08_release.feature) | Approval, withdrawal, delivery, interruption and conflict handling |
| [O01–O13](features/09_operations.feature) | CLI, jobs, concurrency, context recovery, help and diagnostics |
| [W01–W07](features/10_workspace.feature) | Selected independent file, session and model utilities |
| [Q01–Q08](features/11_review_questions.feature) | Hypotheses and proposed changes awaiting review |

### How to read an example

Each scenario has exactly one evidence classification. A separate `@post28` marker highlights selected changes since the Part 28 release. Test names in comments are searchable as `test_module.test_method`. See [the verification record](evidence.md#checks-run) for paths, scope, skips and limitations.

| Classification | Meaning |
|---|---|
| `@tested` | Existing behavior supported by passing tests identified above the scenario. A scenario may synthesize several tests or illustrate the same boundary with different values |
| `@observed` | Traced in source or artifacts. No claim that this exact path was exercised end to end |
| `@policy` | Explicit written expectation for people or agents. Software cannot verify every step |
| `@inferred` | Plausible intent. Seek confirmation before treating it as a compatibility rule |
| `@proposed` | Future acceptance example. It may fail today and has no current authority |

## Working with this specification

1. Find the scenario and its evidence before changing a behavior. Check [the baseline](evidence.md#baseline-and-limits) and any newer owner decisions. A historical result, benchmark target or passing test alone cannot establish product intent.
2. If intent and code differ, record the discrepancy, its actual effect and a minimal example. Classify a possible correction as proposed. Keep an open decision out of mandatory compatibility checks.
3. After approval, pair the changed example with a positive test and a counterexample. Check the old reader or episode where the contract is versioned. Keep link, ID and test-reference checks current. New documentation belongs beside the behavior it explains.
4. Review observable effects as well as results. Compare files, evidence, recovery and resource use. Report untested conditions and manual judgments. Use the existing guides for production commands. Never run a release to validate a specification.

A useful first review is to decide how complete a brief must be, what edits need another workprint and whether future automation should continue to rely on the current trusted operator for owner confirmation.
