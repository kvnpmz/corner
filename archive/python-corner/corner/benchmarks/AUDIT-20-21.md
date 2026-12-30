# Production audit · The Corner Parts 20 and 21

Written 2026-12-22 from local session data only. Nothing was changed while measuring. Parts 20 and 21 were made before the shared-engine refactor, so treat these numbers as the pre-refactor baseline.

Scope is the single production session for each part, from the kickoff message through the release commit. Planning, helper and investigation sessions are left out.

## In short

* **Most of the agent's working time went on its own small steps, not on rendering.** Part 20 was active for 2 h 58 min and Part 21 for 1 h 41 min. The agent spent 58% and 63% of that time thinking and writing. Each step is quick, about 6 seconds, but Part 20 took 522 of them and Part 21 took 384. The CLI's builds and checks blocked the agent for 29% and 25%.
* **The biggest avoidable cost was the clipping round.** Both first candidates passed every check, then you found clipping in both. The fix round cost another 65 min of agent time on Part 20 and 44 min on Part 21, plus a second review. The shared checks have no general test for geometry crossing. Each agent wrote its own clearance tests and 40 and 50 one-off probes, and still missed what you saw.
* **Some checks only run on the full candidate, so problems surfaced late.** 5 of the 6 failed candidate builds failed on checks that previews and pre-checks don't run. Three were the near-freeze test and two were the face screen. The sixth was the memory guard.
* **Every passing candidate was verified twice.** The candidate build already runs a fresh full verification, and the agent ran it again all four times. The rules in `CONTRACT.md` read as if they ask for that.
* **Waiting for a command usually took two steps.** The agent started a long command, took a step, then waited for it in another step. That second step rereads the whole conversation. Steps taken right after a poll used 25% and 22% of all input tokens.
* **The environment cost hours on Part 20.** The laptop slept for 5 h 54 min in the middle of the first round, with a command still being polled. The Blender memory guard then failed checks and one candidate while other sessions were running. It has since been fixed, at 19:05 on Dec 21. Both films also tripped once on git refusing the root user in `/workspace`.
* **Tokens grew with the number of steps.** On average each step reread about 145,000 tokens of conversation, 99% of them from cache. Part 20 used 74.8M input tokens and Part 21 57.5M. Both used far less output: 155,000 and 114,000 tokens.
* **Part 21 was the cheaper film because it was smaller and failed less.** It had half the shots and a third of the lines, built less code, needed fewer previews and pre-checks, and had no sleep or memory trouble. Its token saving was smaller than its time saving, because Goose replayed about 60,000 tokens of old conversation into every step of its fix round.

## The two sessions at a glance

| | Part 20 · Standing Anywhere | Part 21 · Wait for the Flush |
|---|---|---|
| Goose session | `20261221_12` | `20261221_15` |
| Codex threads used | `01a2973f` rounds 1 and 2, `01a298ac-212a` release | `01a298c4` rounds 1 and release, `01a29b4b` round 2 |
| Kickoff to release | Dec 21 00:17:40 → 20:58:42, **20 h 41 min** | Dec 21 07:22:55 → 20:59:34, **13 h 37 min** |
| Agent active | **177.7 min** | **100.8 min** |
| Laptop asleep inside a round | 353.9 min | 0 |
| Waiting for you between rounds | 709.4 min, 11 h 49 min | 715.9 min, 11 h 56 min |
| Your messages (rounds) | 3: kickoff, clipping note, approval | 3: same |
| Model steps | 522 | 384 |
| Tool calls | 516: 511 JavaScript cells, 5 waits | 379: 365 JavaScript cells, 14 waits |
| Input tokens | 74.79M | 57.49M |
| of which cached | 73.76M, 98.6% | 56.77M, 98.7% |
| Uncached input | 1.03M | 0.72M |
| Output tokens | 155,300, of which 22,700 reported as reasoning | 113,800, of which 14,300 reasoning |
| Context per step | average 143,000, peak 244,700 | average 150,000, peak 247,000 |
| Compactions | 3 | 2 |
| Images viewed | 173 | 90 |
| CLI command run time | 73.0 min | 40.1 min |
| Weekly Codex meter | both films together, plus a few small sessions, moved it from 3% to 10% | |

Both sessions used Codex 0.177.3 with `gpt-6.3-astra` at maximum reasoning effort, through Goose. Each JavaScript cell often ran several shell commands. You reviewed both films together: both clipping notes arrived at 19:11 and both approvals at 20:52, so the waiting time follows your schedule, not the pipeline's.

### Rounds

| Round | Part 20 | Part 21 |
|---|---|---|
| 1 · build to first candidate | 106.6 min active, 460.5 min on the wall clock with the sleep. 307 steps, 46.0M in, 100k out, 94 images | 49.4 min. 192 steps, 27.1M in, 57k out, 38 images |
| 2 · clipping fix | 64.8 min. 188 steps, 26.2M in, 51k out, 78 images | 44.0 min. 166 steps, 28.7M in, 51k out, 48 images |
| 3 · approval to release | 6.3 min. 27 steps, 2.6M in | 7.4 min. 26 steps, 1.7M in |

### Timelines, Dec 21, local time

**Part 20.** 00:17 kickoff · 00:20 voices · 00:22 directing · **00:42 laptop asleep until 06:36** · 06:41 first workprint fails on near-freeze · 06:50 the workprint check crashes on a missing loudness entry · 06:54 workprint passes · 07:16 candidate fails on near-freeze · 07:26 candidate fails on the memory guard · 07:31 candidate fails the face screen, jaw and mouth pixels · 07:45 candidate passes · 07:52 full verification repeated · 07:58 ready for review · *waiting* · 19:11 clipping note · 19:18 first reply after 7 minutes, then a 2-minute compaction · 19:35 first preview · 19:58 candidate fails on near-freeze · 20:05 candidate passes · 20:11 verification repeated · 20:16 ready · *waiting* · 20:52 approval · 20:58 released.

**Part 21.** 07:22 kickoff · 07:25 voices, the first run fails on an invalid number in `cues.json` · 07:27 directing · 07:46 workprint fails on a large change · 07:50 workprint passes · 07:58 candidate fails on near-freeze · 08:03 candidate passes · 08:07 verification repeated · 08:12 ready · *waiting* · 19:11 clipping note, handled in a new Codex thread that replayed old conversation · 19:27 first fix check · 19:34 candidate fails the face screen, lost iris colour · 19:44 candidate passes · 19:50 verification repeated · 19:55 ready · *waiting* · 20:52 approval · 20:59 released.

## Where the active time went

| Activity, minutes | Part 20 | Part 21 |
|---|---|---|
| Agent thinking and writing its next step | **103.0**, 58% | **63.9**, 63% |
| Waiting on candidate builds that failed | 13.7 | 3.8 |
| Waiting on candidate builds that passed | 9.4 | 6.2 |
| Waiting on pre-checks, failed and passed | 9.4 and 9.9 | 1.4 and 6.3 |
| Waiting on the repeated full verification | 3.9 | 2.6 |
| Waiting on previews | 3.3 | 2.2 |
| Waiting on workprints | 1.5 | 1.7 |
| Waiting on voices, prep and take lock | 0.6 | 0.7 |
| Waiting on everything else: chained commands, agent scripts, status, release | 23.0 | 12.0 |
| **Total** | **177.7** | **100.8** |

"Waiting" counts only the time the agent sat blocked. Some CLI runs went on in the background while the agent worked, so the CLI's own run time is longer: 73.0 and 40.1 minutes.

How long the agent's steps took:

| Step length | Part 20 steps · minutes | Part 21 steps · minutes |
|---|---|---|
| under 10 s | 387 · 37.7 | 279 · 27.5 |
| 10 to 30 s | 106 · 28.7 | 80 · 20.1 |
| 30 to 60 s | 13 · 9.7 | 15 · 9.4 |
| 1 to 3 min | 8 · 13.7 | 5 · 6.4 |
| over 3 min | 2 · 12.7 | 0 |

The median step took 6 seconds, whether the conversation was small or near full. In Part 20 it was 5.4 s under 80,000 tokens and 6.4 s above 160,000. Speed comes from taking fewer steps. A shorter conversation saves tokens, but it barely changes speed.

What the steps were for:

| Step type | Part 20 | Part 21 |
|---|---|---|
| Reading files | 127 | 85 |
| Polling or waiting on a running command | 119 | 78 |
| Running a corner command | 103 | 67 |
| Ad-hoc Python probe | 91 | 89 |
| Looking at frames | 58 | 44 |
| Editing files, other | 18 | 16 |

Reads hit the episode's own files most, then the engine, git, logs and checks, the guides, and the CLI's own source code. That was 28 reads of CLI source in Part 20 and 21 in Part 21, mostly to learn how `ratchet` and `release` behave. Probes were mostly clearance and contact geometry, 40 and 50, then sound, eyes and faces. Part 20 defined 15 custom helpers and Part 21 defined 28, re-creating contact sheets, frame viewers, eye statistics and waiters in every session.

### Phases

Phase boundaries come from the first CLI command of each kind. Minutes are active time.

**Part 20**

| Phase | Active | Thinking | CLI | Other tools | Steps | Input | Images | CLI runs |
|---|---|---|---|---|---|---|---|---|
| R1 setup and reading | 2.3 | 2.2 | 0.0 | 0.1 | 13 | 0.5M | 13 | |
| R1 voices and take lock | 2.1 | 1.7 | 0.2 | 0.2 | 13 | 1.0M | 0 | 2 voices, 1 approve |
| R1 directing and previews | 25.1, plus 353.9 asleep | 21.9 | 1.4 | 1.8 | 77 | 12.0M | 11 | 11 previews, 3 pre-checks, 2 prep |
| R1 pre-checks and workprint | 35.1 | 18.1 | 11.1 | 5.8 | 128 | 17.3M | 38 | 14 previews, 8 pre-checks, 3 workprints, voices again |
| R1 candidates and evidence | 41.1 | 10.3 | 24.1 | 6.7 | 72 | 14.2M | 32 | 4 candidates, 3 pre-checks, 2 previews, repeat verification |
| R1 report | 1.0 | 0.6 | 0 | 0.4 | 4 | 1.0M | 0 | |
| R2 find the clipping | 23.9 | 23.3 | 0 | 0.6 | 48 | 4.0M | 13 | |
| R2 fix, previews and pre-checks | 22.8 | 14.4 | 5.7 | 2.7 | 87 | 13.7M | 20 | 6 previews, 4 pre-checks, 2 prep |
| R2 candidates and evidence | 16.7 | 6.7 | 9.3 | 0.8 | 41 | 8.0M | 35 | 2 candidates, 1 preview, 1 pre-check, repeat verification |
| R2 report | 1.4 | 1.1 | 0 | 0.3 | 12 | 0.4M | 10 | |
| R3 release | 6.3 | 2.8 | 0 | 3.5 | 27 | 2.6M | 1 | release |

**Part 21**

| Phase | Active | Thinking | CLI | Other tools | Steps | Input | Images | CLI runs |
|---|---|---|---|---|---|---|---|---|
| R1 setup and reading | 2.4 | 2.2 | 0 | 0.2 | 17 | 0.6M | 4 | |
| R1 voices and take lock | 2.0 | 1.2 | 0.6 | 0.2 | 12 | 0.8M | 0 | 3 voices, 1 failed, 1 approve |
| R1 directing and previews | 18.6 | 14.2 | 2.5 | 1.9 | 70 | 9.6M | 14 | 5 previews, 2 prep, 2 pre-checks |
| R1 pre-checks and workprint | 12.7 | 6.9 | 3.8 | 2.0 | 46 | 9.1M | 6 | 3 previews, 2 workprints, 2 pre-checks |
| R1 candidates and evidence | 11.3 | 4.7 | 5.8 | 0.7 | 34 | 6.7M | 9 | 2 candidates, 2 previews, 1 pre-check, repeat verification |
| R1 report | 2.4 | 2.0 | 0 | 0.5 | 13 | 0.4M | 5 | |
| R2 find the clipping | 15.9 | 14.5 | 0 | 1.5 | 67 | 11.9M | 19 | |
| R2 fix, previews and pre-checks | 6.4 | 3.8 | 2.3 | 0.3 | 23 | 4.8M | 5 | 2 prep, 2 pre-checks, 1 workprint |
| R2 candidates and evidence | 20.1 | 9.4 | 9.9 | 0.8 | 70 | 10.7M | 24 | 2 candidates, 1 workprint, 1 preview, 1 pre-check, repeat verification |
| R2 report | 1.6 | 1.1 | 0 | 0.5 | 6 | 1.2M | 0 | |
| R3 release | 7.4 | 4.0 | 0 | 3.4 | 26 | 1.7M | 4 | release |

### CLI commands, from each episode's `checks/cli/events.jsonl`

| Command | Part 20 runs, failed, minutes | Part 21 runs, failed, minutes |
|---|---|---|
| `verify --only standard,episode` pre-checks | 19, 9 failed, 26.6 | 8, 2 failed, 10.1 |
| `build candidate` | 6, 4 failed, 25.4 | 4, 2 failed, 14.7 |
| `direct preview` | 34, 2 failed, 8.4 | 11, 0 failed, 3.5 |
| `verify` full, run again after a passing candidate | 2, 8.1 | 2, 5.9 |
| `build workprint` | 3, 2 failed, 2.5 | 4, 1 failed, 4.6 |
| `build voices`, `approve`, `prep` | 10, 1.9 | 8, 1 failed, 1.3 |
| `release`, logged under `checks/release/` | about 3.4 | about 2.7 |

Inside the checks, the slowest steps over all runs were the Blender pose import (`review-production-models`, 725 s in Part 20 across 28 runs), the episode test (`test_standing`, 550 s), the face and eye screen (`review-production-screen`, about 65 s a run, candidates only) and the deep video check (about 17 s a run). No verify run reused a cached step, and the agent never used `--changed`.

## Top time sinks, with evidence

1. **The clipping round. Part 20: 64.8 min. Part 21: 44.0 min.** Both round 1 reports said "All 14 candidate checks passed" and named no crossings. Your note sent each agent hunting for crossings by eye and with probes: 23.9 and 15.9 minutes before the first fix check. Then each ran a second full cycle of candidate, evidence and repeated verification, 16.7 and 20.1 minutes. The commits name what was fixed: "Keep Part 20 hands, wardrobe, street traffic and shoulder contacts clear" and "Keep Part 21 hands, paper, luggage and footwork clear through the moving shots".
2. **Many small steps. 103.0 and 63.9 minutes of thinking time.** Most steps took under 10 seconds, but there were hundreds. Reads and polls alone were 246 of Part 20's 516 tool calls and 163 of Part 21's 379.
3. **Failed candidate builds, 15.0 and 6.1 minutes of CLI time plus the agent's reaction.** Part 20 failed on near-freeze at frames 909 to 921 (`build-20261221T131610Z.log`), on the memory guard, on the face screen ("foryou: check visible jaw and mouth pixels") and on near-freeze again in round 2. Part 21 failed on near-freeze at frames 471 to 486 and 497 to 518, and in round 2 on the face screen ("warning: lost iris colour"). The near-freeze test is step 5 of 14 and runs after the 55-second render. The face screen is step 11 or 12, several minutes in.
4. **Pre-checks after every change, 26.6 and 10.1 minutes.** Part 20 ran 19 pre-checks. Of its 9 failures, 4 were real catches: a code error, a sightline assertion, a wing clearance test and a pose import. The other 5 were avoidable: three from the environment (one git ownership, two memory guard, each memory wait 100 s) and two because the direction was stale and prep had not been run first.
5. **The repeated full verification, 8.1 and 5.9 minutes of CLI time, 3.9 and 2.6 minutes blocked.** After every passing build, whose log ends with "VERIFY ok passed=14", the agent ran `corner verify N` again on the same bytes. The SHA was identical each time: `be6f69f7`, `c28caebe`, `b39e2e72`, `de29c5c6`. `CONTRACT.md` says the candidate "includes a fresh full verification" and, in the same paragraph, "run `corner verify N` for a fresh repeat after fixes". The CLI's own NEXT line pointed to `corner evidence N --check-audio` instead.
6. **The laptop slept for 5 h 54 min in Part 20, round 1.** One poll call spanned 00:41:59 to 06:36:09 and reported only 12.7 seconds of its own waiting time. Codex's clock, which stops during suspend, gave the round 106.6 minutes against 460.5 on the wall clock. No CLI command ran in that gap.
7. **The memory guard, Part 20 only, now fixed.** Two pre-checks and one candidate build each waited 100 s for memory, at 07:03, 07:19 and 07:28, then failed: "waiting for memory headroom (22827 MiB / 24576 MiB)". The candidate failed at step 10. The agent wrote `uncache.py` to release file cache before each check. Since 19:05 on Dec 21 the guard in `tools/blender/current/blender` discounts reclaimable cache, and Part 20's round 2 did not hit it.
8. **A slow restart of Part 20's round 2, 9 minutes.** Round 1 ended at about 243,000 tokens of context, near the 258,400 window. The first reply of round 2 took 7.1 minutes, then Codex compacted the conversation for 2 more minutes before the first action.
9. **The release read tool internals. 6.3 and 7.4 minutes.** The release pauses at exit 10 so the agent can write the card and the continuity block. Both agents read the release tool's source to learn the format and order: `steps.py`, and in Part 20 also `selection.py`. That took 6 steps in Part 20 and 3 in Part 21, plus several status checks. The release check itself re-verifies the approved bytes for about 3 minutes. Both releases ran at the same moment and edited `FILMMAKING.md` at the same time.

## Top token sinks, with evidence

Every step rereads the whole conversation, so tokens are roughly steps times context. Almost all of it comes from cache.

**What each step was reacting to**

| Trigger | Part 20 | Part 21 |
|---|---|---|
| A poll result for a running command | 18.3M, 25%, 120 steps | 12.8M, 22%, 78 steps |
| A file read | 17.0M, 23% | 11.2M, 19% |
| A corner command result | 15.1M, 20% | 9.3M, 16% |
| An ad-hoc Python probe | 13.0M, 17% | 14.7M, 26% |
| Frames it looked at | 8.7M, 12% | 6.6M, 12% |
| Edits, other, your message | 2.5M | 2.9M |

**What filled the conversation.** This is an estimate: the tokens each result added, times the later steps that reread it before the next compaction.

| Content | Part 20 | Part 21 |
|---|---|---|
| File reads, guides and code | 22.6M | 13.8M |
| Images, about 1,100 to 1,500 tokens each | 13.0M | 8.1M |
| Probe output | 6.1M | 5.7M |
| corner command output | 5.2M | 2.5M |
| Poll output | 4.7M | 3.9M |
| Edits | 1.0M | 0.1M |

The rest is the fixed system prompt, about 10,000 tokens per step (5.1M and 3.8M), plus the agent's own code and messages and the Goose replays:

* **Goose replays.** When Goose opens a fresh Codex thread for a session, it pastes old conversation in as one message: "Conversation context from goose before this ACP provider session was created". In Part 21 round 2 that was 198,221 characters, about 60,000 tokens. Compaction keeps it, because it is a user message, so all 166 steps of that round carried it: about **10M tokens, over a third of the round**. Part 20's release thread carried a 194,558-character replay over 27 steps, about 1.7M tokens.
* **Start-up reading.** After setup the conversation was already about 55,000 tokens in both films: the brief, `FILMMAKING.md`, `REPO_MAP.txt`, the skill, `DIRECTING.md`, `CONTRACT.md` and `PRODUCTION.md`. It rides along until the first compaction, about 140 to 170 steps. Part 20's brief was 27,338 bytes at production time and Part 21's was 12,162. `CONTRACT.md` was 20,423 and is mostly needed only at release.
* **Images.** 173 and 90 frames went into the conversation, mostly custom contact sheets and full frames. The single most expensive result was five full frames at the start of Part 20's round 2: 8,100 tokens reread 164 times, 1.3M.

Goose's own cost ledger recorded only 2 of the model calls in each session, marked "estimated" at $8.03 and $13.01, so it cannot be used for these films.

## Part 21 against Part 20

**What was the same.** Both used the same model, effort, CLI and kickoff wording. Both ran three rounds. In both, the first candidate failed on near-freeze, every passing candidate was verified twice, the first pre-check tripped on git ownership, the report missed the clipping, and the release paused for a hand-written card.

**What differed, and why.**

| | Part 20 | Part 21 | Why it matters |
|---|---|---|---|
| Film size | 31 shots, 17 lines, about 2,000 lines of scene code in 22 files | 17 shots, 6 lines, about 1,500 lines in 23 files | Part 20 had three places, crowds, traffic, two phones and the pistol insert. More code means more previews and more things to fail |
| Brief | 27 KB, with a long list of required proofs | 12 KB | More reading at start-up and more custom checks to write |
| Round 1 active | 106.6 min | 49.4 min, 54% less | Part 20 also lost 6 hours of wall time to the sleep |
| Previews | 34 | 11 | Part 20's three locations needed more passes |
| Pre-checks | 19, 9 failed | 8, 2 failed | Part 20 added the memory guard and stale-direction failures |
| Candidate builds | 6, 4 failed | 4, 2 failed | Part 20 added one memory-guard failure and one more late check |
| Images | 173 | 90 | Part 20's sheets were bigger and more frequent |
| Round 2 start | old thread near full: 7.1 min first reply, then a compaction | new thread: 8 s first reply, but a replay of about 60,000 tokens on every step | Two different hand-off costs: time for Part 20, tokens for Part 21 |
| Probes | 91 | 89 | Part 21 wrote as many custom checks on a smaller film, 50 of them for clearance |
| Totals | 177.7 min, 522 steps, 74.8M in | 100.8 min, 384 steps, 57.5M in | Part 21 was 43% faster but only 23% lighter in tokens, because of the replay |

For context, measured the same way in December, Part 10 took 110 active minutes and 93M input tokens, Part 11 took 159 and 108M, and Part 12 took 185 and 120M.

## Ranked savings

Ranked by the active time each would save per film. The estimates come from the measurements above: about 6 to 10 seconds and 145,000 input tokens per step.

| # | Change | Where | Saves per film | Effort |
|---|---|---|---|---|
| 1 | Catch clipping before the first candidate | checks, prompt | 30 to 40 min, about 20M tokens, and your second review, whenever a film has clipping | medium |
| 2 | Run the late checks at preview and workprint time | checks, previews | 5 to 10 min | medium |
| 3 | Make pre-checks smarter | CLI | 5 to 10 min on a Part 20-sized film | medium |
| 4 | Wait for a command in the same step that starts it | prompt and skill | 3 to 5 min, 3 to 5M tokens | small |
| 5 | Give previews a ready contact sheet | previews, CLI | 3 to 5 min, about 5M tokens | medium |
| 6 | Stop repeating the full verification | prompt, CLI | 3 to 4 min of blocking, 6 to 8 min of machine time, 1 to 2M tokens | very small |
| 7 | Start later rounds small | session flow | up to 9 min, or about 10M tokens, in a round where it bites | small |
| 8 | Fix git ownership and keep the laptop awake | session flow, environment | 2 to 4 min, and hours when the laptop sleeps | very small |
| 9 | Let the release write its own card | CLI | 2 to 3 min, 3 to 6 source-reading steps plus status checks | small |
| 10 | Read less at start-up | prompts | 3 to 4M tokens, little time | small |

**1. Catch clipping before the first candidate.** Make the shared crossing audit part of `corner verify N --only standard,episode` and the workprint, for every visible character, handled prop and vehicle, over every frame. The audit is `engine/mesh_checks.audit`, added after Part 21 in `ef42ebd`, and today it is opt-in through one line in `CONTRACT.md`. A failure should print the frame, the two meshes and the depth. Add one line to the brief template asking the round 1 report to list any crossings found and fixed. Evidence: both rounds 1 passed every check, both films then needed a 44 to 65 minute round with 90 clearance probes between them, and both round 2 commits were clearance fixes. The fix work itself would remain, but the hunt, the second candidate cycle and the slow restart would go.

**2. Run the late checks at preview and workprint time.** Run the near-freeze and large-change detectors on the frame range of every `corner direct N preview ID`. Run the face screen, which checks jaw and mouth pixels and iris colour, on the workprint. Move the cheap engine check to straight after encoding, ahead of the other 13 steps. Evidence: 5 of 6 failed candidates came from these checks after a full render, costing 11.0 and 6.1 minutes of CLI time plus a fix-and-rebuild loop each.

**3. Make pre-checks smarter.**
* When the direction is stale, `verify` should run `build N prep` itself instead of failing. That happened twice in Part 20's round 2.
* `verify` should re-run only the steps whose inputs changed. The `--changed` flag that `FILMMAKING.md` recommends was never used, and none of the 27 pre-check runs reused a cached step.
* The candidate's post-render verification should reuse the 7 pre-render results when its input fingerprint matches, saving about 60 to 80 seconds per candidate build.

**4. Wait for a command in the same step that starts it.** Put one ready helper in the make-the-film skill: start the command, then keep waiting inside the same JavaScript cell, which can wait up to 300 seconds. Tell the agent never to start a command with a 5 ms wait and then poll in a separate step. Evidence: Part 21 started 27 corner commands in the background, and the steps right after those starts cost 3.8 minutes and 4.1M tokens. 30 commands in Part 20 and 20 in Part 21 ran longer than 30 seconds and needed a second step.

**5. Give previews a ready contact sheet.** Have `corner direct N preview ID` write one numbered contact sheet at a size the agent can read, about 12 frames with frame numbers, and print its path with a one-line motion and eye summary. Let `corner review` accept a preview clip. Today it needs a shot list covering the whole movie, so the agent built its own viewers: 4 image helpers in Part 20 and about 10 in Part 21. Evidence: 58 and 44 look-at-frames steps, 173 and 90 images, 13.0M and 8.1M tokens. A small fix for the same command: the help text for `corner review` and `corner evidence` still names the old `next/shots.json` as the default board, though the code reads `episodes/partN/shots.json`.

**6. Stop repeating the full verification.** In `CONTRACT.md`, replace "run `corner verify N` for a fresh repeat after fixes" with a plain rule: after a passing candidate, go straight to evidence, and run `corner verify N` only after you change something. Let `corner verify N` say "already verified for this SHA" when nothing changed. Evidence: four out of four passing candidates were verified again on identical bytes.

**7. Start later rounds small.** At each stop, have the agent finish with a short hand-off note under `checks/`: SHA, state, open issues, helper code. Have the next round start from that note. Either start each later round in a fresh Codex chat with a one-line prompt pointing at the note, or make sure the stop happens well below the context limit. Evidence: Part 20's round 2 began at 243,000 tokens and took 9 minutes to act. Part 21's round 2 began with a Goose replay of about 60,000 tokens that rode along on all 166 steps. Running the clipping round or the release in a fresh chat would break the one-session-per-film habit, so treat this as your call.

**8. Fix git ownership and keep the laptop awake.**
* Set `safe.directory=/workspace` once for root, or have the CLI pass it to its own git calls. Both films tripped on it in their first pre-check. 13 and 10 calls dealt with it, including git wrappers improvised at release.
* Keep the laptop awake while a film is in production. Part 20's candidate was ready about 6 hours later than it could have been.
* When two films run at once, stagger their candidate builds and releases. The memory guard is already fixed.

**9. Let the release write its own card.** At exit 10, have `corner release` fill the 15-line card and the continuity block from `checks/guide-draft.md`, or print the exact edit it expects. Evidence: both agents read release source code to work this out, and both releases edited `FILMMAKING.md` together. Optional, and your call on safety: let the release reuse the candidate's hash-bound verification when the SHA, sources and engine fingerprint match. That saves about 3 more minutes.

**10. Read less at start-up.** Keep briefs near Part 21's 12 KB and move long proof lists into episode tests rather than prose. Move the release-only part of `CONTRACT.md`, Tier 2, into a file read at release. Evidence: about 55,000 tokens of guides and brief rode along on the first 140 to 170 steps of each film.

The reasoning effort is not the bottleneck. Only 10 steps in Part 20 and 5 in Part 21 took over a minute. Lowering the effort is an experiment, not a measured saving.

## Baseline for comparing later films

Measure Part 22 onwards the same way and set it against these rows. Active time uses Codex's own clock, so it excludes laptop sleep. Round 1 runs from kickoff to the first candidate ready for review.

| Film | Active min | Round 1 min | Steps | Input M | Output k | Images | CLI min | Failed candidates | Pre-checks | Previews | Rounds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Part 20 | 177.7 | 106.6 | 522 | 74.8 | 155 | 173 | 73.0 | 4 of 6 | 19 | 34 | 3 |
| Part 21 | 100.8 | 49.4 | 384 | 57.5 | 114 | 90 | 40.1 | 2 of 4 | 8 | 11 | 3 |

Two cautions for measuring:

* **Discovery needs checking.** `corner metrics --discover 21` named the wrong Codex thread as production: `01a29c39`, "Verify and share film engine code". It also listed a hidden step-labelling session, `20261222_9`, as production. For Part 20 it found only the first thread, so the release thread was missing. It also listed Part 21's round 2 thread as planning for both films. `corner metrics` itself reads one thread per film, but these films spread over two each. Match threads to the Goose session by the times of your messages, as in the table at the top.
* **Compare like with like.** These two films were made back to back on a shared laptop, with other sessions running. Render times stayed within the laptop's normal swing, 54 to 65 seconds for the full render, so the overlap cost little render time. Its clear costs were the memory guard and the simultaneous releases.

## Method and caveats

* **Sources, read-only.** Goose `sessions.db` for the sessions, your messages and their times. Codex rollouts in `~/.codex/sessions/2026/12/21/` for every model call, tool call, token count and compaction. Each archived episode's `checks/cli/events.jsonl`, `build-*.log` and `verify-*.json` for CLI timing and failures. Recall and `corner metrics --discover 20` and `21` were used to find the sessions.
* **Rollouts used.** Part 20: `rollout-2026-12-21T00-17-29-01a2973f…`, both turns, and `rollout-2026-12-21T06-55-47-01a298ac-212a…`. Part 21: `rollout-2026-12-21T07-22-55-01a298c4…`, both turns, and `rollout-2026-12-21T19-08-43-01a29b4b…`.
* **Active time** is the sum of Codex turn durations, as in `tools/corner/PLAN.md` section 8. For Part 20's round 1, Codex's own clock gave 106.6 minutes against 460.5 on the wall clock. The 353.9-minute difference sits inside one poll call and is counted as sleep.
* **Thinking against waiting.** The time from a tool result to the agent's next call is thinking and writing. The time from a call to its result is waiting, labelled by whichever CLI command the event log shows running, otherwise by the call's content.
* **Token triggers** follow `PLAN.md` section 8: each step's input is assigned to the kind of result just before it. "What filled the conversation" is an estimate from the rise in input between steps.
* **Counts depend on reading the agent's JavaScript.** Step types come from pattern matching, and a cell can do several things, so treat them as close, not exact. Phases start at the first CLI command of each kind, so evidence review that ran during the repeated verification sits in "candidates and evidence".
* **The weekly Codex meter** is shared by every session on the account and moves in whole percent, so it gives only a rough share per film.
