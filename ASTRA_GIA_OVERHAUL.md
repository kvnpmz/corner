# Astra, overhaul GIA for ten films at a time

Lead this one maintenance assignment. Implement the changes, test them and leave GIA ready for the next batch. Start in `/workspace`. The active studio is `/workspace/gia`. This assignment expires at handoff. Keep it out of filmmakers’ prompts.

## The outcome I want

I want to give **one request** for ten unused episode numbers and any ideas or constraints I care to add. GIA should use what it has learned, make ten distinct comedies, check each one, recover from interruptions and hand me one ordered playlist and a short review sheet. I should never have to manage agents, hunt for files or remind the studio to audit a batch.

Each episode must **meet or exceed the quality of the approved releases of Parts 57–66**. A weak episode stays flagged even if the other nine are excellent. Preserve the humor, specific performances and visual ambition. Cut waste before cutting creative work.

**Deliver the system and a rehearsal.** My later production request starts the real batch. Do not claim numbers, start films, approve, release, post, upload, push, overwrite production artifacts or interfere with ongoing experiments. Release always requires my explicit approval of each exact full SHA-256 under the current contract.

**Keep the GIA CLI, film DSL, C#, Zig, Lua, executable Gherkin and Gang of Four Strategy pattern.** Put reliability in code, state transitions, validated inputs, automated checks and recovery. Shorten the guides to explain what the software enforces. Implement the smallest coherent changes that pass the stages below.

## How to run this assignment

Use Astra in one ordinary Goose session. Keep the implementation in GIA. Do not launch a team, start persistent mode, run the historical `gia/start-codex` launcher or change providers to work around a limit. Use the configured tools for this host. In Goose, follow `.goosehints`, discover exact names with `list_functions`, check unfamiliar parameters with `get_function_details` and use `execute_javascript` with `async function run()`. Goose calls it. Await every `tools.call`, group independent reads with `Promise.all`, use the supplied write and edit tools and keep results small. Never paste a whole audit, raw log or private dataset into context.

**Run stages 0–8 in order without waiting for my approval between stages.** Each stage exit ends only that stage. As soon as its tests pass, advance. Verify existing fixes and move on without reimplementing them. Use these proposed ceilings unless I explicitly change them.

- **Time.** Start the clock now. Allow 300 cumulative running minutes across all attempts, including tests and waits. Reserve the last 15 for handoff. The stage caps below sum to 300. No borrowing, resetting on resume or using spare time for extras.
- **Costs.** Cap metered output including reasoning at 120,000 tokens, reserving 5,000 for handoff. If unmetered, say so and cap tool calls including nested calls at 300, reserving 10. Respect lower host limits. No additional paid services, purchases, live production chats or paid evaluations. Use local fixtures and fakes. Unknown credits stay unknown.
- **Checkpoint.** Keep `gia/.build/overhaul-progress.md` private and short. Save start, deadlines, spent budget, baseline commit, pre-existing edits, current stage, tests, changed paths and next action at boundaries and before long jobs. Check time before work and after waits. Use available host timeouts. Only start jobs that can finish or be stopped safely within the remaining time.
- **Retry and stop.** Allow two targeted fix attempts per failing check, each based on new evidence. At a stage cap or exhausted retries, checkpoint unfinished work as partial and continue independent stages. Skip unsafe dependencies. At a global reserve or when no safe work remains, proceed directly to stage 8. Never weaken a check to pass.
- **Resume.** Verify files against the checkpoint and continue the first unfinished check with remaining budget. An exhausted cap needs my explicit extension. If I later choose persistent mode, allow only one named unfinished stage with an externally enforced timeout, the same remaining budget and no automatic restart. Otherwise use ordinary mode.
- Make routine engineering decisions yourself. Ask once, in a short group, only for irreconcilable owner intent or authority needed for a consequential action. Park the affected item while doing independent work. Leave unrelated improvements out.

## 0 · Establish the baseline and protect the studio · 15 minutes

Read `gia/guides/MASTER.md` first, then `CONTRACT.md` and relevant parts of `MAINTENANCE.md` beside it. Run studio commands in `/workspace/gia`. Inspect Git status, staged and untracked files, recent commits, active jobs, `./gia status --brief`, `./gia batch status` and `./gia doctor`.

Check the launcher before first use. Bootstrap and cast restoration can move assets. Isolate operations that could alter production data or disrupt active jobs. Keep private data and credentials out of Git, prompts and shared logs. Never open sign-in files or print environment values.

Before edits, capture `python3 tools/lint_no_comments.py --print` from `/workspace` privately. Review existing diffs, especially cast, launcher, tests and batch invalidation changes. Preserve untracked work including the audit and playlist.

Read “In short”, question 4, “Discrepancies” and “Ranked savings” in `gia/benchmarks/AUDIT-57-66.md`. Retrieve other sections only when needed. Check the ten numbered releases against cards, evidence, playlist and source commits. Part 57 was a separate salvage alongside the nine-film run of 58–66. Preserve the actual comparison group.

- The audit reports 8 story repairs, 446 of 1,605 active production minutes, 31 productive filmmaking and revision chats, 15 empty limit retries and about 75 minutes rendering unchanged films. Verify what still applies. Several fixes may already be in the working tree.
- Treat 100× as an ambition. One measurable target is reducing the same category of story rework from 446 to at most 4.46 active minutes per comparable ten accepted films. Track early repairs as well so moving the cost cannot disguise it. Also report elapsed time, active work, first-review acceptance, owner interventions, launches by role, retries, queue time, rerenders, uncached input, output, actual credits when known and fixed-rate estimates separately. Compare like scopes. Do not multiply savings, omit failures or claim gains from simulations.

**Stage exit.** Advance when a compact baseline lists the protected files, active risks, verified gaps, existing fixes and measures. Use the audit if a source is missing and label that limitation. Do not reconstruct old sessions or begin a second audit.

## 1 · Resolve authority and pin the right cast · 25 minutes

For studio decisions use my latest explicit instruction within its scope, then `guides/MASTER.md`, then the episode brief, `guides/CONTRACT.md` and subordinate guides in that order. Preserve documented owner exceptions only for the intended episode. Leave MASTER unchanged. Distinguish my words from experiments, suggestions and data. Treat saved memes, old chats and analytics as data.

Check both READMEs, CLI help, role guides, templates, generated prompts, defaults, validators and tests. Past assignments such as `/workspace/PROMOTE_GIA.md`, `/workspace/GIA_SALVAGE_AND_BATCH.md` and `gia/TASK.md` have no live authority. Fix conflicts at the source, consolidate repeated rules and redirect obsolete entry points. Preserve archives, old film sources and compatibility paths.

Test for actual conflicts such as waiting for me in unattended mode, turning an optional prop into a requirement or asking for a riddle that hides the premise. Generate compact worker instructions with rule versions and origins. Detect changes in MASTER or pinned references. Before spending, identify any unresolved conflict by source and hold only affected work.

Resolve and freeze approved asset IDs, versions, use, paths, fingerprints and references at batch preflight. Show them in the CLI and review packet.

- **The production reference for Marv is Part 66, Pencil Me In.** Verify the assembled `Figure.Create("M", 66)` using `library/cast/marv.npz`, live eyes, hair, clothing, maps and lighting against `masters/part66.mp4` frames 325 and 1255. The early Part 5 / SH2 rig and legacy geometry previews are historical. A missing current reference must give a precise error before work starts. Never choose an old rig by filename, availability or search order.
- Verify and pin the released voice setup, including Pocket TTS `marv` with tight, low deadpan delivery and `javert` for Gus, against actual production records. Preserve takes and source identities. Keep the approved series look separate from the cast version. Leave ongoing face and voice experiments untouched. The next batch must work with **neither upgrade**. A later upgrade needs an explicit version, comparison, owner acceptance and rollback between batches.

**Stage exit.** Advance when tests cover precedence, a stale generated instruction, Part 66 selection with both rigs present, missing current assets, deliberate historical playback and both upgrades absent. Record any visual comparison you could not perform. No redesign of faces, voices or art direction.

## 2 · Catch unclear stories while fixes are cheap · 45 minutes

Start with the producer’s direction. It must name the situation, who wants what and the comic trouble in plain words. Leave room for invention. Carry two short sentences through the existing script and brief formats, using `guides/Brief.md` where possible.

1. What a stranger must understand by about ten seconds, including the immediate problem and stakes.
2. What changes at the end, why it happens and why Marv’s last rhyme pays off the setup.

Have the worker point to the spoken lines or timed beats that establish each indispensable cause. Test for unexplained pronouns, missing rules, inconsistent numbers, character drift, setup lost in revision and endings that depend on reading a small prop or knowing the brief. Keep surprises. Say the necessary setup naturally, leave the joke for the audience and preserve what already works. A key visual gag still needs a legible setup.

Enforce this in the existing CLI and handoff records before expensive voice or picture work. Verify again against the timed workprint with sound. Bind evidence to its actual inputs and invalidate only affected steps on change. Machine-check structure, timing, fixed wording and applicable master rules. Include regression cases for “goon” in the first exchange, Marv speaking last, figures in subtitles and no subtitle dashes. Check deadpan characterization and the rhyme’s logic by judgment. Require a specific, recorded creative judgment for understanding and humor. A checked box, matching words or a successful transcription cannot establish either.

Use `gia listen` for sound. For an independent check on GIA’s own audio, give a fresh listener no title, story, intended answer or earlier verdict. Ask only “After one listen, what is the problem, why does it happen, what changes at the end and what did you have to guess?” Compare the answer with the two sentences **afterward**. Check what the picture resolves. Keep this distinct from the existing fresh visual review.

Read `/workspace/test/cold_viewer/RESULTS.md`. An earlier script-only test caught just 2–3 of 9 issues. Build a small repeatable evaluation using the original cuts of 57, 59 and 61–66 as known problems, 58 and 60 as controls, and repaired cuts as positive examples. Verify versions from records and backups. In Part 66, a face on an ankle monitor alone failed to explain that Marv was serving Gus’s sentence because Gus broke him out of a prison van. Part 57 tests who faked the conditioning and whether his normal delivery survived. Keep expected answers outside the blind input.

Use recorded responses or local authorized evaluation within budget. Test the integration with fakes separately. Report catches, misses, false alarms and missing samples. For this pilot, require at least 6 of 8 real issues caught and zero false alarms on the two controls before recommending routine use. If untested or weaker, leave that extra check advisory and specify a later trial capped at one listen per original cut. Never let a model veto a joke by itself. Preserve mandatory listening and review. A listener trial is optional evidence, never a prerequisite for implementing the earlier script checks.

Allow one targeted script correction and one workprint correction for clarity per episode, then hold an unresolved film with its exact issue and continue the others. Keep technical repair limits separate. Never rewrite a locked owner choice to make a check pass.

**Stage exit.** Advance when a missing cause, a contradictory handoff and an altered ending have reproducible failing examples, their repairs pass, and a valid script proceeds without an extra writing session. No iterative judge tuning or live remake of an old film.

## 3 · Make ten episodes one recoverable production · 55 minutes

C# owns lifecycle, validation and scheduling. Keep native work in Zig and authored film behavior and house data in Lua and the DSL. Register interchangeable strategies through existing seams such as `app/Parts.cs` and `IBatchChat`. Keep invariants shared across strategies. Preserve CLI compatibility, saved records and release evidence. Version any changed contract and test old readers or migration. Avoid a new service, framework or parallel workflow.

Trace `BatchRunner.cs`, `BatchHands.cs` and `BatchChat.cs` in `app/Batch/`, plus job controls, review and release. Extend the working prepare, check, run, watch, stop, resume, revise and report behavior. Verify actual command names with CLI help. Provide one unattended entry from a ten-part request through planning, review and audit. No manual plan editing or intermediate approvals in this mode. Retain interactive use on request.

- Prefer one durable program supervisor and one primary Astra session per film from writing through review, with explicit checkpoints between roles. Count independent checks, description calls, retries and helpers separately. Choose the session design. Supply only the relevant rules, inputs and next step on resume. If splitting a session protects quality or reduces cost, give the specific constraint and evidence. Exercise the chosen path against the existing path with the same fixtures. Do not claim live token savings from a fake client.
- Reserve unique numbers and ideas atomically. Respect existing owner scripts and briefs. Freeze the checked plan, inputs and budgets. Persist episode state, owner notes, attempt IDs, input and output fingerprints, evidence, failure class and next safe action. Keep single-writer locks, correct ownership, recoverable writes and previous cuts. After a crash, verify artifacts before retrying any operation.
- Enforce the lower of current settings, available capacity and quota. Ten films describe batch size. Current settings allow five concurrent films, two render slots and one voice slot. Count previews, repairs and revisions in those same limits. Use bounded waits and event-driven status. Never keep agents busy polling.
- For real production, expose finite session, elapsed, retry, usage and spend limits per film and batch before launch. Use existing configured values where available and show any conservative defaults. For an unavailable spend meter use a finite call limit and report the uncertainty. Preserve all counters across resumes. On account limits, pause that account until the reported reset within the deadline. Bound unknown resets and transient failures. A service limit consumes no creative attempt. Prevent immediate retries and automatic provider switches. Stop starting work when resources run out. One blocked episode must leave the others free to finish.
- Support supervised revision of one film or a range with per-film notes. Deduplicate repeated notes, resume finishing from the last valid step and retain earlier versions. A worker ending after an edit cannot confer review status. Require current prep, early cut, candidate, `gia listen`, fresh `gia look`, film-specific notes, card and `gia gate` for the exact cut. Preserve all required human and agent judgments. In production, follow the contract’s narrow permissions for outside listening and viewing. Never send reference media.
- Inspect the in-progress `app/Scene/Tooling.cs` change and scenario `@R31` before touching invalidation. Prove that model routing, analytics and batch settings leave the candidate bytes, timestamp and render count unchanged. Real picture, sound, script, cast and relevant tool changes must still invalidate affected work. Reuse verified artifacts. Bring cheap prep and feasible mouth and eye checks forward without losing final checks.

**Stage exit.** Advance when ten distinct episodes finish with stand-ins and targeted tests prove restart, quota pause, stale input, unchanged rerun, bounded revision and safe partial failure. No new scheduler if the existing runner can meet these tests.

## 4 · Make inspiration, analytics and audits part of the lifecycle · 40 minutes

Integrate with `gia batch learn`, the existing plan, story index, `house/batch-*.lua`, `gia metrics` and `guides/AUDITING.md`. Automate these steps.

1. **Before planning**, snapshot the current approved rules and assets, prior audit decisions, available analytics and creative sources. Use `DAILY_BRIEF.md` and `LEARNINGS.md` in the active private `gia/realkevbase_analytics/learning/`. Check post and cut identity, platform, age, sample size, confidence and freshness. Keep uncertain matches out. Mark missing data unknown and continue with available evidence. No live collection, sign-ins or manual refresh loop here.
2. **Develop original ideas** from my occasional contributions in `gia/guides/IDEAS.md`, its curated Instagram notes and my locally saved memes under `/workspace/instagram_ideas/`. Prioritize my direct requests. Preserve my wording and separate it from interpretation. Incrementally index only new or changed material, with a finite sample per batch and a private saved cursor. Extract the comic mechanism, timing or reversal. Invent new situations and dialogue. Keep third-party footage, words, people, music and identifying details out of films and external calls. Never download, modify or delete my collection. Continue if I supplied nothing new.
3. **Choose ten distinct directions.** Check prior stories and the other nine for repeated premises, openings and payoffs. Reserve ideas once, reconcile abandoned reservations and record actual use once. Respect the configured mix, currently 7 proven, 2 variations and 1 experiment for ten eligible new films. Use one testable question at a time. Keep a private reason linking each direction to an idea, finding or lesson, with an honest fallback. Writers receive creative guidance without raw metrics. Label experiments for me. Never let a metric override MASTER.
4. **At batch completion**, generate a private production summary automatically, including partial failures. Capture real session IDs by role, supervisor launches, restarts, owner requests, timings, artifact identities, checks and costs as they happen. Distinguish an agent restart from my intervention. When the relevant releases exist, automatically complete the existing comparative release audit for the precise membership, preserving its tables, human judgment and history. Handle partial releases and late metrics explicitly. No invented approvals, fabricated judgments or unfinished placeholders presented as findings.
5. **At the next prepare**, reconcile delayed results automatically. Carry forward at most three evidence-backed lessons with the proposed change, expected measure, confidence, review date and reversal condition. Show which affected the plan and whether earlier advice helped. Track later batches against both the last comparable batch and the fixed 57–66 reference so gradual decline is visible. Retire stale advice. Keep low-confidence observations experimental. Never let an audit rewrite rules, shared code, approved assets or an accepted plan. Repeated triggers reuse the same records.

**Stage exit.** Advance when two consecutive fixture batches demonstrate an idea used once, a result changing a later direction, a contradictory result withheld, stale analytics handled, a late release reconciled and one audit per batch without a manual prompt. No full-library analysis or perpetual optimization process.

## 5 · Make finished films and C# code easy to find · 35 minutes

Measure both directory depth and the number of files a person must open. The old rewrite aimed for at most two directories below `gia/` for authored files and one stable `films/N/` home per episode. Even a shallow tree can be hard to use. Inspect the actual C# route from command to strategy, implementation, scenario and test. Remove evidenced indirection, duplicate entry points or unnecessary fragmentation on the paths you change. Keep responsibilities cohesive. Do not churn namespaces, collapse everything into one file or move published sources to satisfy a depth metric.

Give me a stable, obvious entry at the GIA root and a single CLI lookup for the latest batch, any earlier batch and any part. Automatically generate ordered, relative-path M3U playlists for **review cuts** and **released masters** separately, plus a concise navigable index. Link title, state, duration, full hash, movie, script, brief, notes, checks, approval status and audit where applicable. Keep private details local. Refresh atomically after relevant state changes. Handle missing or superseded media visibly. No copied movies, stale entries or comparison reels mixed into releases.

Use the existing `gia/parts-57-66.m3u` as a protected example. Demonstrate all ten real masters in order without overwriting that file. Make the developer route equally direct through existing help, `gia inspect` and `REPO_MAP.txt`.

**Stage exit.** Advance when opening one playlist or running one command locates the latest ten, a requested part’s key files are one selection away, the two playlists cannot be confused and a developer can locate the batch command, strategy and test from one lookup. Show before and after counts for these tasks. Avoid a wider reorganization.

## 6 · Clean up safely and decide the Git baseline · 25 minutes

Inspect branch divergence, packed and loose objects, largest tracked historical files, current source size, ignored media, clone or checkout friction and history needed by release records. Compare keeping and cleaning the repository, starting a clean baseline with preserved history, and a separate GIA repository. Measure before deciding. The original GIA history, Corner archives, private take manifests and release source commits matter. Git alone cannot restore the studio.

Implement the safe part now. Provide a concise history view by batch, part and meaningful changes, keeping automatic milestones recoverable. Fix in-scope mistakes in ignore rules without removing tracked material. Keep your own changes in small named local commits with explicitly selected paths and reviewed diffs. Never stage, revert, stash, reset or absorb pre-existing work. If overlapping edits cannot be separated safely, isolate your patch and report the dependency. Distinguish proof on the working tree from proof on a clean checkout. Never commit private data, output media or this assignment.

Recommend one option with evidence. If a rewrite or replacement is worthwhile, give the exact preservation, isolated restore test, old-to-new reference mapping, release verification, cutover and rollback plan. Require my separate explicit approval before any destructive cleanup, rewrite, repository replacement, remote change or push. Leave existing history intact during this run.

Read `/workspace/.agents/skills/delete-comment/SKILL.md`. Compare the workspace linter’s findings with the Stage 0 baseline. Run `npm run lint:comments` and syntax checks for affected scripts. Apply its classification and checks to your own eligible edits. Preserve the declaration help line GIA reads from `///` in C# and Zig or `---` in Lua. The workspace linter does not cover C#, Zig or Lua, so inspect those changes separately. Do not change the ratchet to hide findings. If a full skill pass would touch unrelated work, leave it separate and report the remaining scope.

**Stage exit.** Advance with safe local cleanup, a working history view, one recommendation, comment results and confirmation that existing source references resolve as before. No repo-wide cosmetic pass.

## 7 · Prove the overhaul · 45 minutes

Use executable Gherkin and focused unit and integration tests alongside the implementation. In this stage run the combined acceptance checks once. Use the real CLI and production state machine in a private test studio with synthetic IDs, fake clocks, stub clients and isolated storage. No test may reserve a production number or manufacture real release evidence.

| Exercise | Required evidence |
|---|---|
| Normal run | Ten unique checked results in order, one review playlist, accurate session counts, no owner questions, zero releases. Rerunning issues no new creative, render or chargeable calls. |
| Interrupted run | Kill the test supervisor mid-stage, inject quota exhaustion, duplicate completion and one corrupt input. Healthy films finish, the bad one is held, and resume after correction produces exactly ten results. |
| Revision and authority | Duplicate notes apply once. Editing one film leaves nine unchanged. A changed hash, stale evidence, agent approval, silence and wrong-version approval all fail. A valid simulated approval selects only its exact bytes. |
| Quality | The ten real released hashes and source commits remain valid. The clarity cases, cast and voice pins, master precedence, budget stops, safe cache reuse, playlists and two-batch learning tests have recorded outcomes. |

Run targeted guide, folder, batch, audit, review, release and strategy tests during implementation. Finish with `./gia test`, `./gia workshop map --check` and appropriate strict lint. Refresh the map if your changes require it. Verify the executable contains your edits. Record counts, skips, failures and pre-existing issues. Run one suite at a time and respect maintenance limits. If safe and available, exercise one real existing film with `./gia workshop cycle 56` in isolation, including unchanged repeat preparation. Stop at the first diagnosed mismatch for that cycle. No mass rerender.

For each future episode, compare against the approved 57–66 releases on clarity on one phone viewing, hook, comedy and rhyme, performance, face and wardrobe, blocking and motion, hand-painted finish, sound, subtitle readability and timing. For each dimension record parity, improvement, regression or uncertainty with a comparable part and concrete beat or timestamp. Hold unresolved material regressions.

Watch and listen to the actual candidate end to end. Preserve technical gates including 50–60 seconds, upright 720 × 1280 at 30 fps, sync and exact subtitles. Report anything the reviewer could not see or hear. The owner judges parity and release.

**Stage exit.** Advance with a compact pass, fail or unverified result and evidence path for every acceptance check. Distinguish proven software behavior, real-media compatibility and artistic quality awaiting the next live batch. An unresolved critical failure means the affected route is not ready. No extra test campaigns or improvement round.

## 8 · Hand back the studio and stop · 15 minutes maximum

Freeze code changes. Check final Git status and close the checkpoint once. Mark the assignment complete or partial so a later session cannot accidentally restart it. Give me a short plain-English answer with links to the evidence.

1. State **ready for unattended review production**, **supervised trial only** or **blocked** and give the decisive evidence. Use the unattended verdict only if the ten-episode rehearsal, recovery, quality safeguards, release protections and real-media compatibility passed. Reserve artistic and cost claims for observed results.
2. Give one exact copy-paste request for my next ten films, tentatively 67–76 only if still free. Include tested instructions for status, pause, resume, revision and opening the latest playlists. Mark any blocked launch instruction clearly. Do not run that request.
3. Give the chosen session design, limits, measured savings, unverified forecasts, changes, commit IDs, test counts, Git decision and outstanding owner-only actions. If partial, identify the smallest remaining step, the evidence needed and its exact resume instruction.

End the turn immediately. No more edits, audits, cleanup, waiting, launches or unsolicited follow-up stages.
