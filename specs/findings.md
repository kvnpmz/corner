# Decisions and findings for review

## Recommended direction

Keep the application, file-based episode format and Python hooks. The new cue system lets a director share timing across eyes, hands, props, feet and sound. It is practical to adopt it for just one part of a scene. The next investment should be consistent timing and visible check coverage. Keep the separation between measured output, human judgment and explicit release approval.

The [review record](evidence.md) distinguishes this checkout's tests and measurements from the [crew study](../test/virtual_crew/README.md) and historical [filmmaking audit](../corner/benchmarks/FILMMAKING-AUDIT-19-28.md). The examples establish that scenes can be expressed with fewer lines of movement code. Savings in directing time and creative quality on unfamiliar films still need a controlled comparison.

## Confirmed discrepancies

The IDs from `b935fbf` remain stable. This table supersedes the initial diagnosis and the later note in `90e02a6`. Closed items are regression controls.

| ID | Status at `7230f8a` | Evidence and remaining boundary |
|---|---|---|
| **D1. Historical source lookup** | Resolved in `90e02a6` | Git history cleanup changed commit IDs. The original records still identify their original sources. [The map](../corner/history/commits.json) resolves Parts 17–25. All ten durable archives from 19–28 verified here. Parts 17–18 have no such manifest. [L13–L15](features/08_release.feature) separate commit existence, exact files and delivery. Backup restoration remains a separate exercise |
| **D2. A mixed cache request could lose its oldest hit** | Resolved in `080e38b` | [Kept answers](../corner/engine/kept.py) protects every current key when limiting unused entries. [Q04 and B14](features/05_build_and_picture.feature) cover reusable, fresh, duplicate, damaged and oversized cases. This does not promise a strict bound on the whole file |
| **D3. Stale brief preview succeeded** | Resolved in `080e38b` | [Preview](../tools/corner/cornerctl/commands/prompt.py) and [save](../tools/corner/cornerctl/briefs.py) both check replacement eligibility. The writer rechecks under lock. [Q05 and P06](features/01_planning.feature) cover refusal and revision conflicts. A successful preview cannot reserve a revision |
| **D4. Brief completeness** | Open product decision | [Planning](../corner/PLAN_NEXT.md) expects five headings. The unchanged [draft validator](../tools/corner/cornerctl/briefs.py) can accept missing or repeated headings. The current in-memory probes accepted a title with just `## This film` and a repeated Story with only the last body filled. Decide [Q03](features/11_review_questions.feature) before tightening. Keep older briefs readable |
| **D5. Incompatible rebuild flags** | Guide corrected in `080e38b` | [Maintenance](../corner/MAINTENANCE.md#rebuilding-an-old-film) uses `verify N --only standard,episode` for pre-render checks. `--full` covers all groups and still cannot be combined with `--only`. Retain a semantic guide check |
| **D6. Guide scope** | Partly corrected in `080e38b` | The [command guide](../tools/corner/README.md) now limits retained replaced briefs to production. Its earlier-film wording still omits [fallback to a later comparison](../tools/corner/cornerctl/series.py). [Fork repair](../tools/corner/cornerctl/commands/fork.py) restores managed entries and storage. Confirm scope before extending repair to author-owned starters. See P07, P10 and R05 |

## Stabilization

The [small reproductions](evidence.md#cue-probes) confirmed D7–D9. D10 was a compatibility risk and D11 was a limit of the existing checks.

| Finding | Result | Remaining boundary |
|---|---|---|
| **D7. Clipped cue references** | [Directions](../corner/engine/directions.py) clips public edges before offsets. The frame-2 look keeps its four-frame lead. The dependent nod now lands at 30 in the graph, hooks, saved edit and [checker](../corner/engine/scene_checks.py). The uncut control stays at 41 | The end remains exclusive. A cue can still determine the length of the film. [Q09](features/12_scene_cues.feature) |
| **D8. Ineffective placement** | [Footwork](../corner/engine/footwork.py) identifies the cue and actor and asks for an initial `sit` or `stand`. A position needs a heading and a chair height requires `sit` | Python can still drive an actor without a starting position. Switching from Python alone to automatic placement mid-scene remains unsupported. [Q10](features/12_scene_cues.feature) |
| **D9. Inconsistent word frames** | [Inspection](../tools/corner/cornerctl/measure.py) and [word cues](../corner/engine/words.py) share the pause estimate, sample conversion and final-frame cap. Inspection labels the source and shows the film frame for each occurrence on a placeable pick | Take frames remain available before selection. The preview uses current picks and audition lengths. It does not certify a take lock or recognition accuracy. [Q11](features/07_review.feature) |
| **D10. Action catalogue JSON** | [R16](features/07_review.feature) tests the current named gesture fields and cue choices through the actual CLI. No active positional consumer was found in the workspace | The [CLI guide](../tools/corner/README.md) shows how to read the names. Old positional readers would need updating. No second schema was added |
| **D11. Sampling** | The [guide](../corner/DIRECTING.md#looks-hands-props-and-walks), trial summary and [review packet](../tools/corner/cornerctl/packet.py) identify sampled checks. The frames and thresholds are unchanged | [Coverage limits](behavior.md#what-is-examined) still apply. Check a critical one-frame glance, transfer or landing explicitly |


## What the implementation cannot decide

* **Approval authority.** Today's explicit owner chat approval and trusted operator remain governing policy. [Recovery](../tools/corner/cornerctl/recovery.py) reads a recorded SHA. It cannot inspect the owner's conversation. Passing gate, printing a release prompt or possessing the hash cannot demonstrate consent. If autonomous agents need stronger separation, decide who can perform an independent confirmation and how it can be withdrawn before designing a mechanism.
* **Early cut freshness.** Q01 reflects current flexibility. [Screening](../corner/engine/screening.py) compares samples over the common duration. The available evidence does not require identical edits. Decide whether a major change needs another early cut. A blanket same-hash or same-edit requirement would invalidate ordinary iteration.
* **Visual equivalence.** Q02 keeps today's profile intact. Agree on the representative shots, tolerance analysis, viewing device and owner decision process before permitting a new backend. A rebuilt file never substitutes for an approved master.
* **Trust and privacy.** [Listening](../tools/corner/cornerctl/listening.py) recognizes particular resolved paths and relies on caller assertion for uncertain origin. That cannot certify provenance of copied or embedded material. The policy already excludes third-party references. Q07 asks whether future eligibility needs verifiable source records. Keep fixtures offline.
* **Compatibility scope.** This review prioritizes the active directed film and its tools. Retain existing historical readers. Decide explicitly whether a future implementation must rebuild any older production, run on another platform or support third-party episode code. Each changes the cost and trust model.

## Sequence after review

| Order | Work to consider | Exit evidence |
|---|---|---|
| 1. Make timing and placement predictable | Completed for D7 and D8 | Q09 and Q10 exercise clipped edges, ordinary timing and missing starting poses |
| 2. Stabilize agent-facing observations | Completed for D9–D11. D4 and D6 remain separate questions | Q11, R16 and V07 cover word timing, JSON shape and sampling guidance |
| 3. Bind a few specifications to tests | Start with T18, A09, C14, Q04, Q05 and L14. Use small fixtures, negative controls and independent expected values | A local or CI report separates parsed examples, executed cases, missing capabilities and human review |
| 4. Demonstrate useful coverage | Compare a scripted handoff, a new variant and a surprise retime. Measure motion and actual mesh contacts independently at critical frames | A deliberate one-frame fault can be detected. [Paired measures](verification.md#performance-and-agent-work) and blind review establish any claimed gains |
| 5. Keep recovery verifiable | Recheck source mapping and archived files after history changes. Exercise a private restore separately. Keep opt-in [Q08](features/11_review_questions.feature) distinct from today's source tests | Delivery, manifest, backup and rebuild outcomes are reported separately. No old record is changed |
| 6. Reassess larger changes | Consolidate other duplicated decisions incrementally where current readers disagree. Consider a new profile only for a demonstrated limitation | Preserve old readers, rehearse rollback, compare a complete film privately and obtain owner acceptance before switching |


**Change discipline.** Use new profile names beside the frozen v1 starter when the starter, episode promise or release guarantee changes. Work between films where possible. A pending episode can lose its verified inputs from an unrelated engine edit. Check active productions and disclose that cost before maintenance. Never combine shared repairs with a film release.

No recommendation here authorizes a release, implementation edit, migration, upload or deletion.
