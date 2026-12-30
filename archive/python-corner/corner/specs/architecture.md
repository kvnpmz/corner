# Architecture review

**Recommendation for review — keep the local production pipeline and improve it incrementally.** Its strongest abstractions are already the ones the scenarios need. A timed scene can be evaluated without a movie, a movie can be checked apart from the process that produced it, and a delivery can be recovered without creating a new performance. Preserve those boundaries.

## What runs today

The [root README](../../README.md) leads to one active film system inside a wider production workspace. A film is both a program and data. A numbered episode supplies creative choices and code. A shared Python engine, native mesh helper, GPU shaders, media tools and the `corner` command turn those choices into a movie and evidence. Git records small, reproducible inputs and decisions. The filesystem also holds irreplaceable material.

```mermaid
flowchart TD
  owner[Owner and operator] --> cli[corner commands]
  cli --> query[Status, help, inspection and recovery advice]
  cli --> job[Episode job and lock]
  job --> run[Stamped episode runner]
  scene[Script, readings, cues, hooks, assets] --> run
  run --> clock[Takes, word times and resolved scene]
  clock --> acting[Placement, acting and episode hooks]
  acting --> board[Timed performance, mix and receipts]
  board --> render[Render and encode]
  board --> scenecheck[Scene checks and episode tests]
  render --> movie[Candidate and render record]
  movie --> screen[Decode, measure and screen]
  scenecheck --> proof[Verification evidence]
  screen --> proof
  proof --> review[Packet, notes, card and gate]
  review --> owner
  owner -->|explicit approval via operator| release[Resumable release]
  proof --> release
  movie --> release
  release --> outputs[Local film, Git records, archive and discard]
  outputs --> query
```

This diagram shows data dependencies. It omits retries, overlapping jobs and optional advisory listening. The [behavioral model](behavior.md) gives the actual conditions.

| Boundary | Current implementation and reason to keep it | Pressure from the scenarios |
|---|---|---|
| Operator surface | [CLI](../../tools/corner/cornerctl/cli.py), [explicit lazy registry](../../tools/corner/cornerctl/commands/__init__.py), [result](../../tools/corner/cornerctl/contract.py), repair catalogue and status. One command per module keeps most questions cheap | O01–O10. Status, recovery and release each derive parts of readiness. A caller must distinguish successful dispatch from finished work |
| Number and identity | [series](../../tools/corner/cornerctl/series.py), [contracts](../../tools/corner/cornerctl/contracts.py), [fitness](../../tools/corner/cornerctl/fitness.py). Number reservation, stamp validation, static checks and historical readers are separate concerns | P06–P12. A default path named `next` survives in helpers and argument substitution. Explicit selection and correct working directory matter |
| Scheduling and commits | [runner](../../tools/corner/cornerctl/runner.py), [job](../../tools/corner/cornerctl/job.py), [repository](../../tools/corner/cornerctl/repository.py), [saves](../../tools/corner/cornerctl/saves.py). Durable work survives the client. Path-limited Git commits and short shared locks support independent episodes | B02, O03–O06, L11. Process identity, stage progress, last result and persistent proof have different lifetimes |
| Scene and sound | [directions](../engine/directions.py), [gestures](../engine/gestures.py), [directed](../engine/directed.py), [voicebank](../engine/voicebank.py), [soundstage](../engine/soundstage.py), [subtitles](../engine/subtitles.py). Data-driven timing and separate speech channels withstand revisions | T01–T21, S01–S11. JSON shapes and clock rules are distributed. Pure timeline work is easy to test. Importing production components often needs an installed slot |
| Picture | [movie](../engine/movie.py), [packed](../engine/packed.py), [look](../engine/look.py), [render_cut](../engine/render_cut.py), [presets](../engine/presets.py). Separate geometry, drawing, readback and encoding preserve order while overlapping work | B04–B13. The current proof pins particular pipeline settings. A different worker strategy could produce a correct movie and still fail this profile |
| Checking | [video_check](../../tools/video_check.py), [scene checks](../engine/scene_checks.py), [clearance](../engine/mesh_checks.py), [engine checks](../engine/check.py), [screening](../engine/screening.py). Generated inputs, independent decodes and live comparisons catch different failures | C01–C18, B09–B13. Sampled visual comparisons and measured geometry leave real coverage gaps. Reporting those gaps is useful |
| Evidence | [plan](../../tools/corner/cornerctl/verifyplan.py), [execution](../../tools/corner/cornerctl/verifyrun.py), [proof](../../tools/corner/cornerctl/production.py), [packet](../../tools/corner/cornerctl/packet.py), [attempts](../../tools/corner/cornerctl/attempts.py). Development reuse and certifying proof are distinct | V01–V11. Names and required scopes also appear in the template and release code. Consumers share assumptions with producers |
| Delivery | [preflight](../../tools/corner/cornerctl/preflight.py), [steps](../../tools/corner/release/cornerrelease/steps.py), [selection](../../tools/corner/release/cornerrelease/selection.py), [durability](../../tools/corner/cornerctl/durable.py). Rechecks exact inputs under locks, handles partial delivery and keeps an auditable trail | L01–L15. Historical source resolution can change the checkout ID while the record stays fixed. Preflight predicts. The writer must re-read mutable facts. A journal, live state and published files can temporarily disagree |
| Audits | [Session readers](../../tools/corner/cornerctl/sources/), [measurement](../../tools/corner/cornerctl/audit.py), [report layout](../../tools/corner/cornerctl/auditreport.py) and [the auditor's guide](../AUDITING.md). They only read, and no build, check or release depends on them | O10, O18–O23. What a call or a block of code was for comes from rules with a known error. Another agent runtime needs a reader that fills the same fields |

### How a cue becomes a pose

The [directing guide](../DIRECTING.md#looks-hands-props-and-walks) now describes a shared performance system inside scene v1. It adds optional vocabulary to the existing format. An episode can adopt one action, retain a custom pose or keep its original gesture-only edit. A reader predating these fields can still reject a newer v1 file. Check capability before sending an edit to another tool.

1. **Measure the selected reading.** [Voicebank](../engine/voicebank.py) measures new auditions. [Words](../engine/words.py) aligns written tokens with local recognition, adjusts around pauses and supplies a waveform estimate for a word reference without measurements. The options fingerprint binds the selection. Existing reusable options can predate word times. Keep take-relative seconds, placed samples and picture indices distinct.
2. **Resolve the edit once.** [Directions](../engine/directions.py) expands compact rows, dispatches gestures and six scene verbs, and resolves the reference graph. The board can include stage and moment data. Beats identify actor or prop, timing and additional action data. [Directed](../engine/directed.py) publishes the edit and tracks. `directions.when` reads from the active compilation or loaded playback. A base, camera, prop or sound hook can refer to the same moment as an action.
3. **Build motion tracks.** [Footwork](../engine/footwork.py) plans routes, foot placements and body motion. [Business](../engine/business.py) supplies starting hand positions. Then come the optional base row or offsets, rest values and recorded mouth channels. [Acting](../engine/acting.py) adds moods and idle motion. After additive gestures, the engine adjusts reach, aims the gaze, applies tilt and finishes blinks. This order lets a head nod while the eyes continue to follow a target. Looks, moods and idle motion require the standard rig columns.
4. **Solve and draw.** During playback, [ensemble.Staged](../engine/ensemble/__init__.py) wraps the character pose. Business resolves hands, feet, contact and prop transforms. [Hands](../engine/ensemble/hands.py) adjusts the rig, [furniture](../engine/ensemble/furniture.py) applies nearby oriented surfaces and seats, and [perform](../engine/ensemble/perform.py) supplies single poses and track geometry. The filmmaker owns the drawn mesh. A solid for gripping, a named spot and the rendered shape are separate inputs.
5. **Check the result.** [Scene checks](../engine/scene_checks.py) re-read anchors and compare the real board and beats. Generated retimes skip final reach and aim. [Production](../engine/production.py) combines episode checks with sampled reach and mesh contacts. [Screening](../engine/screening.py) merges declared sightlines with eligible automatic looks. See the [actual coverage](behavior.md#what-is-examined) and [A01–A19](features/12_scene_cues.feature).

**Ownership matters.** A hand can follow a moving prop or the prop can follow the hand. [Part 27](../../test/virtual_crew/part27/cues.json) uses a phone and [Part 28](../../test/virtual_crew/part28/cues.json) a passing dish. [Part 26](../../test/virtual_crew/part26/blocking.py) keeps the drive in Python. Separate control of pose, prop geometry and camera is useful here. It also means a check that reuses the same target calculation can share a mistake with the motion. Use independently chosen points on the drawn object for critical contacts.

**State lifetime.** The current plan stack, resolved-time cache and loaded crew are process-local. Some caches use the identity of the board object. Resolve a new edit after a change, keep hooks deterministic and ask for a pose inside a function after loading. Assume neither safe mutation of a loaded board nor concurrent compilation of unrelated scenes in one interpreter.

### How episodes extend the system

Start with [the authoring guide](../DIRECTING.md) and [starter bundle](../../tools/corner/templates/directed-v1/). Treat the following as strategy choices already available to a filmmaker.

| Need | Existing seam | Compatibility check |
|---|---|---|
| Express timing and motion | `cues.json` with line, shot, cue, word and moment anchors. Local manners, moods, idles, grips, poses and gaits refine the built-ins. `blocking.base` can leave, offset or replace a row. `blocking.camera` supplies custom lenses | Equivalent timing, first and last camera pictures, peaks, conflicts, return to rest, speech ownership and seek order |
| Handle a new object | Define its starting transform, solid and spots. Use `blocking.prop` for a Python transform, `staging.PROPS` for the drawing and `business.draw` to place it. A custom `staging.pose` can start from `business.pose` | Probe handoff, occlusion, set and owner visibility, reach and clearance on both sides of a cut |
| Add an actor or costume | `craft.CAST` and [registry](../engine/registry.py). An adapter provides paint, cast, pose, build and dress. [Ensemble](../engine/ensemble/__init__.py) has default roles. Staging can adjust fit, poses and detail | Valid module location, signatures, unique ID, dressed geometry, visible frame coverage, material bindings and independent pose import |
| Stage a special effect | `staging.stage` creates the graphics context. `prepare` builds layers, `draw` passes final readback through. [Library](../library/) supplies shared people, props and versioned vehicle data | Context after worker creation, stable frame order, final composite including glass and captions. See [drawing conventions](../DIRECTING.md#drawing-the-scene) |
| Adjust a recording or mix | `craft.repair`, `mix.design` and optional levels, processing and reflection. Declare extra dependencies through input hooks | Immutable selected takes, named repairs, exact sample clock, layer sum, speech, sync and silence rules |
| Specify a story fact | `craft` checks on the scene, stems or movie, declared gaze, floor, contact and face exceptions. `preflight.py` properties, constraints and additional picture probes | Demonstrate a passing and deliberately broken observation. Measure the actual pose, audio or image. Expose exclusions |
| Add production checks | Top-level `test_*.py`, required local reviews in `release.toml` and optional deterministic declarations in `verify-inputs.toml` | Preview the plan, remove a required script, change one dependency and compare development and full runs |
| Add shared behavior | [Maintenance](../MAINTENANCE.md) calls for a second use, tests, a short module description and regeneration of the shared map when definitions change | Verify discoverability, preserved callers, guide examples and old episode support. The whole starter tree is fingerprinted, including editable starter defaults |

The normal path includes two different components named `production.py`. The engine module actually runs stages. The CLI module verifies receipts and suggests next steps. Likewise the episode's `preflight.py` tests scene properties, while the CLI's preflight forecasts delivery. Confusing either pair can lead an agent to change the wrong guarantee.

### Shared decisions and preserved identities

* [Brief eligibility](../../tools/corner/cornerctl/briefs.py) serves preview and write. A write checks again while holding the claim lock. This is a useful pattern for the other command surfaces. Preview confers no reservation.
* [Measurement reuse](../engine/kept.py) keys results by program and input. A batch retains its own answers in request order. On a write, up to 2,000 other entries survive alongside the current distinct keys. This is an allowance for unused entries. A fresh check bypasses reuse for the requested inputs. Do not rely on a strict total size or a particular eviction order.
* [Source lookup](../../tools/corner/cornerctl/repository.py) resolves an old ID through [commits.json](../history/commits.json) and checks that Git has the resulting commit. [Archive verification](../../tools/corner/cornerctl/durable.py) first compares the original record and manifest, then verifies each source blob at the resolved revision. [Evidence](../../tools/corner/cornerctl/commands/evidence.py) reports that revision to the operator. Rehearsal uses the same lookup for the original sound module. Keep this translation separate from writing or approving a release.

### Constraints and implicit trust

* **Local process model.** The runner sets `CORNER_SLOT`, working directory, import roots and caches. CLI selection uses context-local state. Multiple engine modules call `current()` at import. Registry state, GPU objects and module caches are process-bound. Keep episode code in its own process. Never import it into a long-lived multi-episode server for convenience.
* **Trusted code.** Paths, imports, managed bytes and checks are guarded. Episode Python still has the privileges of its process. Static analysis and declared input lists cannot prove all possible dynamic reads, writes or network effects. The operator verifies consent, origin and editorial intent. Treat untrusted third-party episode code as outside this model.
* **Host dependencies.** Linux file locks, hard links, rename behavior, `/proc`, `/dev/shm`, same-filesystem destinations, Git ancestry, workspace paths, Python packages, fonts, FFmpeg/x264, EGL, Blender and local voice assets all matter. [Configuration](../../tools/corner/corner.toml) relocates many paths. The runner and some checker paths are absolute. Passing doctor covers a subset.
* **Concurrency.** Claiming numbers, writing an episode and committing shared Git changes use different locks. A long wait may detach. Stage progress in this revision is derived from log markers. Volatile job data can disappear on restart. Reconstruct from actual files and release records. No claim of transactional isolation across every manual edit or power failure.
* **Identity and backups.** A selected take can be unique. Git, the ignored media, the archived inputs and the local delivered MP4 serve different purposes. A rebuild may vary at pixel level and is never a replacement master. A global engine edit may invalidate all live candidates. Tooling fingerprints exclude some reporting-only modules by name. Review that exclusion when a module acquires decision-making behavior.

## If designed today

I would still choose a single local application with isolated workers and a file-based episode format. The important change would be explicit inputs and outputs at each decision point. The design below is a proposal for review. Current production policy remains in effect.

| Today | Target and practical benefit | Cost and guardrail |
|---|---|---|
| Several readers independently infer state from paths, receipts and jobs | A read-only episode snapshot holds identity, job, evidence status, approval, journal and delivery facts. A pure decision returns allowed actions, reason codes and who acts. Status, explain and preflight can present the same decision | A stale snapshot must never authorize a write. Refresh under the current locks, keep independent delivery checks and test disagreement states |
| Selected episode can be implicit, configuration reaches into runtime imports | Pass a small explicit project and episode value into newly touched readers and planning functions. Keep environment translation in the existing runner | Adapt at the boundary. Avoid switching every engine API or weakening the fixed-slot guard |
| Templates, definition, plan, proof and release carry overlapping review lists | First compare them with independent contract tests. For a later profile, define stable check IDs, scope, inputs, outputs and required status in one versioned policy. Have readers reject unknown compulsory checks | Shared definitions can hide shared errors. Keep independent negative fixtures and a minimum required set checked by release |
| Expensive operations and reuse are interleaved with evidence writing | A plan can show why each result is fresh, rerun, unavailable or advisory. Extend reuse one measured operation at a time, starting with pure byte-dependent measurements | Hashing and storage also cost time. Require cold versus warm parity, missed-input tests and full bypass. No cached owner decision |
| Scene cues now share timing, motion and targets. Hooks remain useful for distinctive shots | Keep the current cue vocabulary and hooks. Resolve public edges on the visible interval and preserve full motion timing in the cue settings. Compare the four overlays and a previously unseen revision before adding primitives | A helper that decides both motion and correctness can certify itself. Compare two unrelated scenes and a surprise revision before generalizing |
| Text and JSON expose slightly different details across commands | Preserve compact text, document a stable machine subset and add explicit completion and decision fields compatibly. Emit structured stage events at the source if log drift becomes material | Keep old clients and release-specific fields. Test raw CLI calls across versions before changing output |

**What to leave alone.** Keep the renderer's native and portable paths, the human gate, the separation between development and release proof, the v1 file layout, restartable delivery and the ability to hand-code a shot. There is no current need for a service fleet, database, generic plug-in system, distributed queue or replacement scene language. A second host, untrusted contributors or a different approval authority would require revisiting those choices.

## Test the design before adopting it

Q09–Q11 cover clipped edges, initial placement and word inspection. The graph clips edges before applying dependent offsets. The playback checker still reads the saved beat independently. Take inspection uses the same script order and placement function as conform, with the audition data already on disk.

For state consolidation, collect actual command results on the same synthetic states. Require parity on refusals, permitted effects and recovery decisions before replacing any reader. Keep human-facing explanations adaptable. For a renderer optimization, run [the separate performance experiment](verification.md#performance-and-agent-work). A full rewrite would put the most expensive guarantees, especially local recovery and undocumented episode interfaces, at risk at the same time.
