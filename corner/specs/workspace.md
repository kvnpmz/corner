# Repository boundaries

The [workspace guide](../../README.md), [release history](../history/README.md), Git inventory and executable entry points agree on the center of gravity. This is a film workspace with a Python production system and a collection of independent tools. The root [package file](../../package.json) exposes a comment lint command. It is not the film build.

| Area | Role and how to verify it | Scope of this review |
|---|---|---|
| [corner](../README.md) | Product rules, art direction, planning, cards and production history. Live `episodes/partN` folders are transient. The workspace guide says movies are backed up separately. That backup was outside this review | Primary. J, P, T, A, S, C, B, V, R, L and O scenarios |
| [engine](../engine/), [kit](../kit/), [library](../library/) | Shared scene cues, word timing, rigging, motion, geometry, shaders, captions, sound, media checking and assets. GLB support lives in [kit/glb.py](../kit/glb.py). Cast variants, props, textures and cached voices have different historical users | Shared interfaces and measurable behavior. No claim to specify every mesh vertex, artistic choice or asset |
| [tools/corner](../../tools/corner/README.md) | CLI, templates, configuration, job control, verification, release, metrics and tests | Primary. Separate package and release suites. [Lock-in](../../tools/corner/lock_in.py) is a historical migration with pinned preconditions and its own transaction tests |
| [tools/video_check.py](../../tools/video_check.md) | Standalone checker, dependency and device fingerprinting, generated and replayable failures, episode constraints | Primary. C scenarios plus the two independent checker suites |
| [Pocket](../../tools/pocket-tts/README.md), [Phonon](../../tools/phonon/README.md), [Parakeet](../../tools/parakeet/README.md) | Local launcher, model and version boundaries for lead and guest voices and transcripts. Presence of launcher files cannot reproduce every old recording | Input and output contracts only. Separate [integration tests](../../tools/test_voices.py) require actual local providers |
| [films](../films/), [history](../history/), [benchmarks](../benchmarks/BENCHMARKS.md), [reference](../reference/manifest.json) | Approved outputs, pinned records, studies and cost comparisons. The series ledger stopped at Part 18. Current cards and verification records provide newer evidence | Verified local movies, [source translations](../history/commits.json) and durable archives. Historical audits describe earlier workloads |
| [test](../../test/README.md), [car](../car/), [evidence](../evidence/), [archive](../../archive/README.md), [discard](../../discard/README.md) | Look experiments, workshop evidence, old productions, backups and deferred disposal. `test/` contains visual studies. Active software tests live under `tools/` | Preserve as historical examples. No migration, deletion or adoption of study code. Local reference footage stays private |
| [Virtual crew](../../test/virtual_crew/README.md) | Changed files for private rehearsals of Parts 25–28. The remaining files come from each archived release. The [comment linter](../../tools/lint_no_comments.py) excludes the study directory | A01–A19 and [timing checks](evidence.md#cue-probes). These examples cannot be released |
| [move](../../tools/move.py), [unique files](../../tools/unique_files.py), [dedupe](../../tools/dedupe_media.py), [duplicate removal](../../tools/remove_duplicate_media.py) | Separate logged moves, inventory of independent copies, filesystem block sharing and destructive deletion with restoration | W01–W04 and temporary fixture suites. These operations are outside routine release |
| [Recall](../../tools/recall/recall.py), [session monitor](../../tools/session-monitor/server.py), [session maintenance](../../tools/session/), [compactions](../../tools/compactions.py) | Local session indexing, bounded retrieval, JSON-RPC dashboard, summaries and history maintenance. Private data has a different lifetime from film proof | W05–W06 and synthetic tests for retrieval and monitoring. No audit of private chats or mutation of actual session history |
| [Sculta checker](../../tools/sculta-check/README.md), [video launcher](../../tools/bin/rea-video), [Craft setup](../../tools/ensure_craft.py) | Standalone model diagnostics, media tooling and bootstrapping separate installations | W07 tests the tracked model checker. Installed runtimes, external projects and nested repositories have independent maintenance policies |
| [Links](../../tools/check_links.py), [comment lint](../../tools/lint_no_comments.py), [session verifiers](../../tools/session_verifiers.py), [subtitle index](../../tools/subtitles_index.py), [SRT conversion](../../tools/srt2txt.py) | Guide integrity, code convention, command dispatch and local transcript preparation | Inventory and targeted guide checks. The transcript utilities are separate from delivery captions |

## Command map

Use the [operator guide](../../tools/corner/README.md) for syntax. This map routes future edits to their cases. It covers the current registered command families.

| Commands | Main effects | Scenarios |
|---|---|---|
| `prompt`, `new`, `fork` | Print kickoffs, check or save a brief, install or restore numbered wiring. A printed release message grants nothing | J01–J04, P01–P12, Q05, L01 |
| `direct`, `build`, `prepare`, `save` | Inspect or change a scene, lock choices, compile, render, commit an episode or retry a local milestone | T, A, S, B, Q04, R01–R03, R13–R16, O11 |
| `check`, `verify`, `lint`, `doctor` | Exercise scene properties, collect proof, assess structure and report capabilities | C, V, O09 |
| `review`, `listen`, `evidence`, `ratchet` | Inspect frames, get advice on request, preserve comparison evidence, verify delivery and mapped sources or compare releases | R, V07–V08, L12–L15, O12 |
| `gate`, `release` | Readiness, preflight, status, authorized publication, withdrawal and recovery | V09–V11, L |
| `status`, `stop`, `explain`, `help`, `inspect`, `metrics`, `reference` | Recover context, stop ordinary jobs, inspect capabilities, estimate effort, [audit a batch](../AUDITING.md) and explain style governance | O, Q06 |

## Operational scope for an assistant

Start with the relevant scenario and [current guide](../README.md#which-document-to-read). For maintenance, identify live episodes and outstanding work first. Consult [the generated map](../REPO_MAP.txt) or static inspection before importing any engine module. Check the source and the counterexample together. During film production, stay inside the assigned episode. Work on shared code is a separate maintenance task.

A clone alone does not contain the installed runtimes, recordings, archived inputs or MP4s. Never interpret a missing local file as permission to regenerate an approved artifact. Use fixture roots for changes with effects. A root search across every ignored directory would mix the product with large separate installations and historical copies.
