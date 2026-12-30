# Production audit · The Corner Parts 29 to 31

Written 2026-12-25 from local records. Production began late on Dec 24 and finished early on Dec 25, Chicago time. These were the first three releases after the changes measured on replays in [EFFICIENCY-26-28.md](EFFICIENCY-26-28.md). The comparison uses [AUDIT-26-28.md](AUDIT-26-28.md), its definitions and its report layout.

Scope runs from each “Make The Corner Part N” message through the reply confirming release. Three Goose conversations, three Codex threads, eight turns. Planning, helpers, the monitor, stabilization, audits and the separate 50–60 second rule session are excluded. Nothing in production, the archive or the metrics registry was changed.

## In short

* **153.8 active minutes, down 40% from 256.0. Input fell 47% from 176.79M to 93.93M, output 51% from 339,893 to 167,300.** Uncached input fell only 21%, to 1.49M. Goose's unverified cost estimates fell from $39.88 to $28.28. The ledger does not establish a price for each kind of token.
* **Fewer revisions explain 97.1 of the 102.3 minutes saved.** Parts 29 and 30 went straight from first review to approval. Part 31 had two wardrobe rounds. All three briefs already had the owner's script. Round 1 across the batch improved by just 3.5 minutes, from 136.4 to 132.9. Its input fell 13%, from 93.55M to 81.26M.
* **First reviews were all ready within 59 minutes of the first kickoff.** The last release came 5 h 11 min after kickoff, including 3 h 51 min with all three waiting for the owner. No sleep was evident inside a turn. The first step back in each conversation accounted for 406,406 uncached tokens together, 27% of the batch.
* **Every first candidate failed after rendering.** The early cut had already named the exact shot in all three cases. The screen rejected eye colour in `labour`, `promotion` and `desk`, at check 10 of 12. Those copies cost 507 s. Before, none of the 17 candidate attempts failed after rendering. Part 29 also had four failed workprints, 615 s.
* **The build changes paid off.** Four passing candidates with no competing workprint or candidate took 142–177 s, median 155, against the old quiet reference of 268. The last two Part 31 builds took 142 s each. Its first passing build took 272 s alongside other films. Reusing five checks, keeping Blender and transcription answers and overlapping independent checks all show up in the records. Every changed cut still went through a full render.
* **The agents spent fewer steps watching jobs, but those steps still drew 26.35M input.** There were 177 pure looks against 317, a similar share of total input. File reads contributed 41.3M of the estimated 71.5M carried through later steps. Pictures contributed 15.2M, down from 39.0M despite almost the same image count.
* **For Part 32 onward**, check the flagged eyes in encoded frames before committing to a candidate, catch workprint failures earlier, match wardrobe to a specific film and check captions with it, shorten what gets read and resumed, and combine short waits. The estimates and their limits are [ranked at the end](#ranked-savings).

## The three sessions at a glance

| | Part 29 · Hazard Pay | Part 30 · Intelligence Gathering | Part 31 · Scheduling Conflicts |
|---|---|---|---|
| Goose session | `20261225_8` | `20261225_10` | `20261225_9` |
| Codex thread | `01a2ab8f-7066` | `01a2ab9b-0245` | `01a2ab96-6a1d` |
| Kickoff Dec 24 → release reply Dec 25 | 22:57:14 → 03:49:04, **4 h 52 min** | 23:09:52 → 03:49:39, **4 h 40 min** | 23:04:51 → 04:08:47, **5 h 04 min** |
| Agent active | **52.9 min** | **47.4 min** | **53.4 min** |
| Laptop asleep inside a round | 0 observed | 0 observed | 0 observed |
| Waiting for you between rounds | 239.0 min | 232.4 min | 250.5 min in gaps of 248.5, 0.6 and 1.4 |
| Your messages | 2, kickoff and approval | 2, kickoff and approval | 4, kickoff, shirts, correct shirts, approval |
| Agent turns | 2 | 2 | 4 |
| Model steps | 221 | 256 | 232 |
| Tool calls | 218, 178 cells and 40 waits | 253, 219 cells and 34 waits | 227, 226 cells and 1 wait |
| Input tokens | 32,529,973 | 33,472,417 | 27,931,612 |
| Of which cached | 32,199,299 · 98.98% | 32,930,085 · 98.38% | 27,312,944 · 97.79% |
| Uncached input | 330,674 | 542,332 | 618,668 |
| Output tokens | 52,445 including 7,287 reasoning | 60,495 including 9,035 | 54,360 including 9,306 |
| Context per step, mean / peak | 147,194 / 243,272 | 130,752 / 246,022 | 120,395 / 245,682 |
| Compactions | 1, 71.4 s | 1, 114.4 s | 1, 83.9 s |
| Images viewed | 48 | 79 | 101 |
| CLI run time without release, summed | 26.0 min | 22.0 min | 22.8 min |
| Release command | 6.94 s | 8.44 s | 7.92 s |
| Goose cost estimate | $7.83 | $10.72 | $9.73 |
| Weekly Codex meter, shared | 41% at first kickoff | 44% by the last first review | 45% by last release |

All three used Goose `codex-acp`, model `gpt-6.3-astra`, maximum reasoning effort. Part 31 started second, 7 min 37 s after Part 29. Part 30 followed 5 min 1 s later. No production thread switched models or replayed another thread. The meter includes other use of the account, including listening. It cannot price an individual film.

### Rounds

Each row is one user turn through the final answer. Wall time inside each round agreed with active time to within milliseconds. The gap is wall time **before** the turn. R1 ends when the owner gets the review copy, including any work after the first pass.

| Film · round | Local start → end | Gap min | Active min | Steps | Input | Cached | Uncached | Output (reasoning) | Mean / peak context k | Compactions | Images |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 29 R1 · first review | 22:57:14 → 23:49:22 | — | 52.14 | 214 | 32,133,017 | 31,851,213 | 281,804 | 51,527 (7,274) | 150 / 243 | 1 | 48 |
| 29 R2 · release | 03:48:20 → 03:49:04 | 238.95 | 0.74 | 7 | 396,956 | 348,086 | 48,870 | 918 (13) | 57 / 59 | 0 | 0 |
| 30 R1 · first review | 23:09:52 → 23:56:14 | — | 46.36 | 248 | 32,197,296 | 31,807,640 | 389,656 | 59,608 (8,980) | 130 / 246 | 1 | 79 |
| 30 R2 · release | 03:48:35 → 03:49:39 | 232.36 | 1.06 | 8 | 1,275,121 | 1,122,445 | 152,676 | 887 (55) | 159 / 162 | 0 | 0 |
| 31 R1 · first review | 23:04:51 → 23:39:17 | — | 34.44 | 129 | 16,933,587 | 16,717,216 | 216,371 | 31,479 (4,702) | 131 / 225 | 0 | 46 |
| 31 R2 · “No Plans Today” shirts | 03:47:46 → 03:57:59 | 248.48 | 10.22 | 56 | 4,527,344 | 4,205,019 | 322,325 | 13,954 (2,572) | 81 / 246 | 1 | 26 |
| 31 R3 · Part 26 black and white | 03:58:35 → 04:06:44 | 0.60 | 8.14 | 42 | 5,607,735 | 5,530,601 | 77,134 | 8,346 (2,026) | 134 / 171 | 0 | 29 |
| 31 R4 · release | 04:08:09 → 04:08:47 | 1.42 | 0.64 | 5 | 862,946 | 860,108 | 2,838 | 581 (6) | 173 / 174 | 0 | 0 |

Part 31 started changing the episode about 57 s after the first note and 104 s after the correction. The second time it checked Part 26's released frames and costume sources first. The two notes together used 18.37 active min, 98 steps, 10.14M input, 22,300 output and 55 images.

### Timelines, local time

**Part 29, Dec 24 → 25.** 22:57 kickoff · 22:58–23:00 two tests of Marv rising from the chair, as requested in the brief · 23:00 voices, 44 takes · 23:03 take lock · 23:07 first rehearsal has no direction file, prep lacks `sin`, fix and retry · 23:08 first pre-check · 23:09 workprint stops on the seven black frames · 23:10 allow intentional black in the scene check, run a check by hand · 23:11–23:15 the movie check rejects the same seven frames · 23:16–23:21 shorten the ending, fix the hand, desk and trouser contacts · 23:21 third workprint stops on a saved probe beyond the new end · 23:22 check again · 23:23–23:27 fourth fails when rendering frame 0 a second time · 23:28 give the walls and props their own texture binding · 23:29–23:34 fifth passes, 334 s, two eye warnings · 23:35–23:37 candidate fails on Marv's eyes · 23:38–23:40 change framing and test full-quality clips · 23:40–23:44 second passes, 237 s · 23:45–23:46 compaction during final listening · 23:48 gate · 23:49 ready at 51.733 s · *waiting 239 min* · 03:48 approval, release commit `97d3dea` · 03:49 confirmed.

**Part 30, Dec 24 → 25.** 23:09 kickoff · 23:10 voices, 47 takes · 23:14 take lock · 23:17 two rehearsals fail before the first compile · 23:18–23:23 stage the salute, handover, wallet and card · 23:23–23:27 repair duplicate IDs, an overlong subtitle and the shrinking seated trousers · 23:26 and 23:27 pre-checks take 73 and 62 s · 23:28–23:31 workprint fails on frame 1605 · 23:32–23:35 adjust the card, window and mix · 23:35 pre-check fails on a read-only array · 23:36 retry · 23:37–23:39 workprint passes, 26 eye warnings · 23:40–23:42 candidate fails on eye colour · 23:42–23:44 compaction · 23:44–23:47 check lighting, wallet motion and the pistol angle · 23:47–23:50 candidate passes, 177 s · 23:50 adjust subtitle positions and two cuts, rebuild for 167 s · 23:53–23:56 review, listen and gate · 23:56 ready at 56.633 s · *waiting 232 min* · 03:48 approval · 03:49 gate again, release commit `aff7112`, confirmed.

**Part 31, Dec 24 → 25.** 23:04 kickoff · 23:05 voices, 43 takes · 23:07 three more, 43 reused · 23:08 take lock · 23:10 resolve a repeated ID and which “eight” to time against · 23:11 prep before staging exists · 23:12 fix and retry · 23:16–23:19 workprint passes first time, 145 s, warnings on `desk` and `file` · 23:20 move the camera to uncover the schedule · 23:22 trial catches an eyeline at frame 816 · 23:24–23:28 candidate fails on Gus's eyes · 23:30 change the desk angle and handoff · 23:31–23:36 second passes, 272 s · 23:39 ready at 57.567 s · *waiting 248 min* · 03:47 shirts requested · 03:48 picks Part 28's green and red · 03:49–03:50 compaction · 03:51–03:53 print and caption fitting · 03:53–03:56 candidate passes in 142 s · 03:57 ready · 03:58 “wrong shirts, the black and white ones from 26” · 04:00–04:02 eight rehearsals and a preview · 04:03–04:05 corrected candidate, 142 s · 04:06 ready · 04:08 approval and release commit `d923bba`.

## Where the active time went

| Activity, minutes | Part 29 | Part 30 | Part 31 |
|---|---:|---:|---:|
| Agent thinking and writing its next step | **28.24 · 53%** | **34.02 · 72%** | **30.71 · 57%** |
| Of that, compaction | 1.19 | 1.91 | 1.40 |
| Waiting on candidates that failed | 1.63 | 1.03 | 4.40 |
| Waiting on candidates that passed | 3.82 | 1.88 | 8.18 |
| Waiting on quick pre-checks | 0.25 | 1.18 | 0.02 |
| Waiting on standalone scene checks | 0.64 | 0 | 0 |
| Waiting on repeated full verification | 0 | 0 | 0 |
| Waiting on failed workprints | 6.91 | 0.76 | 0 |
| Waiting on passing workprints | 5.10 | 2.29 | 1.81 |
| Waiting on previews, rehearsals and compiles | 0.15 | 1.12 | 2.20 |
| Waiting on voices, prep and take lock | 1.24 | 1.49 | 1.76 |
| Waiting on the listener | 0.44 | 0.72 | 0.94 |
| Waiting on scene trials outside the event log | 0.75 | 0.44 | 1.20 |
| Waiting on gate and release | 0.28 | 0.20 | 0.26 |
| Other tools, including the agent's own scripts, frames and reads | 3.43 | 2.29 | 1.96 |
| **Total** | **52.89** | **47.43** | **53.44** |

“Thinking” is elapsed work outside a tool call, including writing, model latency, compaction and the final reply. “Waiting” is call to result, even if another job was also making progress. A long command can therefore cost many minutes of machine time and little blocked time. Whole batch, **93.0 min thinking and 60.8 min blocked**, against 189.2 and 66.8. In R1 alone, blocking **rose** from 32.3 to 54.8 min while thinking fell from 104.1 to 78.2.

**Blocked seconds by round.** For workprints and candidates the first number is failed, the second passed. The voice column separates recording, take approval and prep in that order. Scene is a standalone `corner check`. Trial is `direct trial`. Verification inside a build belongs to that build.

| Round | Active s | Think s | Blocked s | Voices / lock / prep | Pre-check | Scene | Workprint | Preview etc. | Candidate | Listen | Trial | Gate | Release | Other |
|---|---:|---:|---:|---|---:|---:|---|---:|---|---:|---:|---:|---:|---:|
| 29 R1 | 3,128.6 | 1,660.5 | 1,468.1 | 43.1 / 2.3 / 29.3 | 14.8 | 38.6 | 414.7 / 306.0 | 9.3 | 97.9 / 229.3 | 26.2 | 44.9 | 9.7 | 0 | 202.1 |
| 29 R2 | 44.5 | 33.9 | 10.6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6.9 | 3.7 |
| 30 R1 | 2,781.8 | 1,991.8 | 790.1 | 84.3 / 4.8 / 0 | 70.8 | 0 | 45.4 / 137.7 | 67.3 | 62.0 / 112.6 | 43.2 | 26.5 | 1.8 | 0 | 133.4 |
| 30 R2 | 63.8 | 49.5 | 14.3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.9 | 8.4 | 3.9 |
| 31 R1 | 2,066.3 | 1,037.3 | 1,029.0 | 80.1 / 2.4 / 23.4 | 1.2 | 0 | 0 / 108.3 | 84.1 | 264.1 / 267.6 | 52.7 | 63.3 | 3.9 | 0 | 77.9 |
| 31 R2 | 613.3 | 456.6 | 156.7 | 0 | 0 | 0 | 0 | 20.5 | 0 / 106.1 | 1.4 | 7.0 | 1.7 | 0 | 20.1 |
| 31 R3 | 488.7 | 321.6 | 167.1 | 0 | 0 | 0 | 0 | 27.5 | 0 / 117.4 | 2.2 | 1.8 | 1.9 | 0 | 16.3 |
| 31 R4 | 38.4 | 26.9 | 11.5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 7.9 | 3.6 |

**Background work.** The first three columns below cover the event log. The remaining columns isolate workprints and candidates. “Background” is time the job ran while the agent was outside a blocking tool call. This includes thinking about the job. No release round had a logged build or a command left running from the prior round.

| Round | Logged s summed | Logged s on clock | Of which blocked / background | Build s on clock | Of which blocked / background | Steps during builds | Input during builds |
|---|---:|---:|---|---:|---|---:|---:|
| 29 R1 | 1,558.7 | 1,553.7 | 1,185.2 / 368.5 | 1,300.7 | 1,047.9 / 252.8 | 45 | 8.00M |
| 30 R1 | 1,321.7 | 1,268.5 | 585.1 / 683.4 | 761.9 | 357.8 / 404.1 | 64 | 8.64M |
| 31 R1 | 1,012.2 | 996.9 | 831.2 / 165.7 | 692.5 | 640.0 / 52.5 | 11 | 1.61M |
| 31 R2 | 174.7 | 174.7 | 126.6 / 48.1 | 142.3 | 106.1 / 36.2 | 5 | 0.29M |
| 31 R3 | 183.6 | 183.4 | 144.9 / 38.5 | 142.3 | 117.4 / 24.9 | 4 | 0.58M |

Builds occupied **21.7, 12.7 and 16.3 min** of the three films, 41%, 27% and 30% of active time. The agents were blocked for 17.5, 6.0 and 14.4 of those minutes. The other 12.8 minutes across the batch were spent working through builds. The 129 steps during builds used 19.12M, 20% of input, down from 485 steps and 70.1M, 40%. Steps *during* a build and steps *after* a poll answer different questions.

How long the agent took from a result to the next call, including the first call from turn start, excluding the final answer from this histogram.

| Step length | Part 29 steps · minutes | Part 30 | Part 31 |
|---|---:|---:|---:|
| Under 10 s | 191 · 17.2 | 219 · 19.5 | 187 · 16.6 |
| 10 to 30 s | 21 · 5.5 | 25 · 7.1 | 35 · 8.9 |
| 30 to 60 s | 4 · 2.9 | 8 · 5.1 | 3 · 2.1 |
| 1 to 3 min | 2 · 2.4 | 1 · 1.9 | 2 · 2.6 |
| Over 3 min | 0 | 0 | 0 |
| Median | 5.6 s | 5.4 s | 5.5 s |
| Median below 80k / above 160k input | 5.3 / 5.7 s | 4.8 / 5.8 s | 4.9 / 5.5 s |

Twenty calls with at least 30 s of thinking wrote 34,522 tokens, 21% of output. Three of the five longest gaps include the compactions. Large context is much clearer as a cost per step than as a delay per step.

**What the steps were for.** Each call has one main purpose. “Also looked” overlaps the work columns. Cells and waits are the outer Codex tools. Shell commands are nested, and a single cell can run several. A model step with no tool is a compaction or final answer.

| Round | Cells + waits | Reads | Pure looks | Corner | Probes | Frames | Listen | Edits, other | Also looked | Shell commands / nonzero |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 29 R1 | 172 + 40 | 36 | 63 | 37 | 35 | 23 | 9 | 9 | 8 | 221 / 12 |
| 29 R2 | 6 + 0 | 3 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 8 / 1 |
| **29** | **178 + 40** | **39** | **63** | **40** | **35** | **23** | **9** | **9** | **8** | **229 / 13** |
| 30 R1 | 212 + 34 | 56 | 70 | 35 | 27 | 32 | 6 | 20 | 31 | 294 / 28 |
| 30 R2 | 7 + 0 | 3 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 8 / 1 |
| **30** | **219 + 34** | **59** | **70** | **39** | **27** | **32** | **6** | **20** | **31** | **302 / 29** |
| 31 R1 | 127 + 1 | 26 | 33 | 27 | 12 | 23 | 6 | 1 | 6 | 99 / 5 |
| 31 R2 | 54 + 0 | 17 | 7 | 10 | 4 | 13 | 2 | 1 | 2 | 37 / 2 |
| 31 R3 | 41 + 0 | 8 | 4 | 11 | 1 | 14 | 1 | 2 | 1 | 31 / 0 |
| 31 R4 | 4 + 0 | 1 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 6 / 1 |
| **31** | **226 + 1** | **52** | **44** | **51** | **17** | **50** | **9** | **4** | **9** | **173 / 8** |

There were 71, 101 and 53 calls with a look of either kind, 1.34, 2.13 and 0.99 per active minute. Within the same build, median gaps between looks including carried looks were 19, 12 and 35 s. The distribution matters. Part 29 looked 14 times without other work during its 271 s workprint, then just three times during its 334 s one. Part 30 kept tailing the log while working. Part 31 used a 241 s call, then rejoined once for 30 s. The longest waits were 121, 121 and 241 s, with 14, 3 and 13 waits of at least 30 s, against a maximum of 65 s last time.

### Phases

Minutes are active. CLI here means **blocked during logged commands**, other tools include listening, trials, gate and release. Boundaries are the first logged voices, first logged prep/compile/rehearsal after lock, first pre-check or workprint, first candidate and end of the last R1 candidate. The voice phase therefore includes scene writing after take approval. Steps fall where their usage records landed.

**Part 29**

| Phase | Active | Thinking | CLI | Other tools | Steps | Input | Images | CLI runs |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| R1 setup and rise test | 3.1 | 2.8 | 0 | 0.2 | 16 | 0.79M | 4 | |
| R1 voices and take lock | 7.1 | 5.9 | 0.8 | 0.4 | 28 | 3.08M | 0 | 1 voices, 1 approve |
| R1 directing and previews | 1.3 | 0.9 | 0.2 | 0.2 | 10 | 1.39M | 2 | 2 prep, 1 failed, 2 rehearsals |
| R1 pre-checks and workprint | 26.6 | 11.3 | 13.1 | 2.2 | 106 | 18.74M | 14 | 4 pre-checks, 2 checks, 1 rehearsal, 1 prep, 5 workprints, 4 failed |
| R1 candidates and review | 9.4 | 2.7 | 5.7 | 1.0 | 26 | 5.67M | 5 | 1 prep, 2 candidates, 1 failed |
| R1 notes, gate and report | 4.7 | 4.0 | 0 | 0.6 | 28 | 2.46M | 23 | |
| R2 release | 0.7 | 0.6 | 0 | 0.2 | 7 | 0.40M | 0 | release |

**Part 30**

| Phase | Active | Thinking | CLI | Other tools | Steps | Input | Images | CLI runs |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| R1 setup and reading | 1.0 | 1.0 | 0 | 0 | 8 | 0.25M | 0 | |
| R1 voices and take lock | 6.9 | 4.9 | 1.5 | 0.4 | 30 | 2.54M | 6 | 1 voices, 1 approve |
| R1 directing and previews | 8.4 | 7.2 | 0.3 | 0.9 | 44 | 6.23M | 11 | 1 compile, 4 rehearsals |
| R1 pre-checks and workprint | 14.0 | 8.2 | 4.8 | 1.0 | 67 | 12.72M | 13 | 4 pre-checks, 1 failed, 2 rehearsals, 2 workprints, 1 failed |
| R1 candidates and review | 13.4 | 10.0 | 3.1 | 0.3 | 83 | 8.08M | 41 | 3 candidates, 1 failed, 4 rehearsals |
| R1 notes, gate and report | 2.7 | 1.9 | 0 | 0.7 | 16 | 2.37M | 8 | |
| R2 release | 1.1 | 0.8 | 0 | 0.2 | 8 | 1.28M | 0 | gate, release |

**Part 31**

| Phase | Active | Thinking | CLI | Other tools | Steps | Input | Images | CLI runs |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| R1 setup and reading | 0.7 | 0.7 | 0 | 0 | 4 | 0.08M | 0 | |
| R1 voices and take lock | 5.5 | 3.7 | 1.4 | 0.4 | 27 | 1.82M | 2 | 2 voices, 1 approve |
| R1 directing and previews | 5.8 | 4.4 | 0.7 | 0.7 | 28 | 3.12M | 8 | 2 prep, 1 failed, 1 rehearsal |
| R1 workprint and more directing | 7.6 | 4.4 | 2.4 | 0.9 | 39 | 5.95M | 13 | 1 pre-check, 1 workprint, 4 rehearsals, 1 preview |
| R1 candidates and review | 12.2 | 2.3 | 9.4 | 0.5 | 19 | 3.49M | 6 | 2 candidates, 1 failed, 1 rehearsal, 1 preview |
| R1 notes, gate and report | 2.8 | 1.9 | 0 | 0.8 | 12 | 2.48M | 17 | |
| R2 first shirts | 10.2 | 7.6 | 2.1 | 0.5 | 56 | 4.53M | 26 | 5 rehearsals, 1 preview, 1 candidate |
| R3 Part 26 shirts | 8.1 | 5.4 | 2.4 | 0.4 | 42 | 5.61M | 29 | 8 rehearsals, 1 preview, 1 candidate |
| R4 release | 0.6 | 0.4 | 0 | 0.2 | 5 | 0.86M | 0 | release |

First workprint starts were 12.5, 19.1 and 12.0 min from kickoff, first candidates 38.1, 30.3 and 19.5. Parts 26–28 reached those points at 13.0, 10.8, 7.4 and 23.3, 22.4, 28.1 min respectively. The spread opened up before the large render.

### CLI commands, from each episode's `checks/cli/events.jsonl`

Entries give runs / failed / summed minutes. Rejoining a job counts as a tool call. The job is counted once. Rows below the total are from nested `RESULT` lines and are outside it.

| Command | Part 29 | Part 30 | Part 31 |
|---|---:|---:|---:|
| `prepare N`, quick pre-check | 4 / 0 / 0.45 | 4 / 1 / 3.14 | 1 / 0 / 0.08 |
| `prepare N --candidate` | 2 / 1 / 5.86 | 3 / 1 / 7.67 | 4 / 1 / 13.87 |
| Full `verify` repeated after a pass | 0 | 0 | 0 |
| Standalone `check N` | 2 / 0 / 1.13 | 0 | 0 |
| `build workprint` | 5 / 4 / 15.82 | 2 / 1 / 5.03 | 1 / 0 / 2.41 |
| `direct preview` and `rehearse` | 3 / 0 / 0.34 | 10 / 0 / 3.36 | 23 / 0 / 3.57 |
| `direct compile` | 0 | 1 / 0 / 0.07 | 0 |
| `build voices`, `approve`, `prep` | 6 / 1 / 2.38 | 2 / 0 / 2.77 | 5 / 1 / 2.92 |
| **All logged runs** | **22 / 6 / 25.98** | **22 / 3 / 22.03** | **34 / 2 / 22.84** |
| `direct trial` | 3 / 1 / 1.68 | 4 / 4 / 1.73 | 6 / 1 / 2.95 |
| `listen` and `review --listen` | 23 / 1 / 3.71 | 13 / 0 / 2.04 | 26 / 1 / 3.52 |
| `gate` | 1 / 0 / 0.16 | 2 / 0 / 0.06 | 3 / 0 / 0.13 |
| `release` delivery | 1 / 0 / 0.12 | 1 / 0 / 0.14 | 1 / 0 / 0.13 |

Part 31's logged rounds were 17 runs with 2 failures, then 7 and 10 clean runs. It ran 4, 1 and 1 trials, 18, 4 and 4 listening commands and a gate per review. The other two films did all logged work, trials and listening in R1. There were **seven additional failed or refused rehearsals** outside the event log, one, five and one respectively. So the 36 logged previews and rehearsals include only the successful sheets and previews.

**What repeated inside verification.** Each `verify-*.json` is a group of checks inside a build. “Before” includes a group that stopped early. Each “movie” group reused five results. Durations are the records' own `secs`, which can differ from elapsed time. They are part of CLI time.

| Round | Before / movie groups | Failed groups | Reused steps | Verify s | Video normal + deep s | Models s | Screen s |
|---|---:|---:|---:|---:|---:|---:|---:|
| 29 R1 | 6 / 2 | 4 | 10 | 982.2 | 608.2 | 113.4 | 49.5 |
| 30 R1 | 4 / 3 | 1 | 15 | 453.3 | 101.0 | 73.5 | 87.8 |
| 31 R1 | 3 / 2 | 1 | 10 | 453.2 | 68.1 | 80.9 | 127.7 |
| 31 R2 | 1 / 1 | 0 | 5 | 97.5 | 14.2 | 17.9 | 22.4 |
| 31 R3 | 1 / 1 | 0 | 5 | 96.0 | 14.3 | 14.6 | 23.6 |

No release turn ran another verification group. Part 31 totals 646.8 s. The 24 records total **2,082 s against 4,972** for Parts 26–28. The two exposure failures happened after successful scene groups, so counting just failed verify records would miss them. Five results per movie came from direction verification, normal and deep video, gates and models. No `changed` flag was true and the three `verify-inputs.toml` files still have empty `[checks]` tables.

There is also genuine reuse across builds. The first candidates of Parts 29 and 30 printed `PASS reuse pre-render checks`. They went to drawing in 9.5 and 13.0 s, borrowing evidence from workprints whose six checks took 202 and 79 s. That avoided two full runs on those exact sources. Both candidates still failed the movie screen. Changes before the next attempts triggered fresh scene checks. The approval, release and final-file checks are separate from these counts.

## Top time sinks, with evidence

1. **A warning became a late failure in every first review.** All three failed in `review-production-screen` with “check series colour in each eye”. The failed commands consumed 8.45 min of which 7.07 were blocked. From starting the rejected copy through starting its replacement was 20.17 min and 12.69M input across the three. This includes useful fixes, review, a compaction and other work. Only a fraction is recoverable.

   | Film | Last workprint's warning, local end time | First failed candidate | To next launch | Input over that interval | What changed |
   |---|---|---:|---:|---:|---|
   | 29 | 23:34:45 · Marv in `labour`, frames 683, 706, 729, plus Gus in `erase` | 114.7 s | 5.41 min | 5.22M | Closer, more frontal framing, then encoded tests of three shots |
   | 30 | 23:39:51 · Marv in `promotion`, frames 34, 48, 62, one of 26 warnings | 116.8 s | 7.14 min | 4.18M | Restore eye lighting, test decoded colour, handle two distant profiles separately, also repair wallet motion |
   | 31 | 23:19:17 · Gus in `desk`, frames 46, 72, 104, also `file` | 275.5 s | 7.62 min | 3.29M | Replace the distant profile with an over-shoulder view and adjust the handoff |

   The failed logs are `prepare-20261225T053521Z.log`, `...T054008Z.log` and `...T052423Z.log` under each archive's `checks/cli/`. The preceding warnings are in `build-...T052911Z.log`, `...T053717Z.log` and `...T051652Z.log`. [screening.py](../engine/screening.py) samples open eyes at delivery resolution in `early`, catches the exception and emits an advisory. It evaluates the encoded movie later. [The trial](../../tools/corner/cornerctl/measure.py) checks geometry and open-eye coverage, so a clean trial does not settle encoded colour. The earlier archives also contain this warning, three times in Part 27's later workprint and 22 in Part 28's. Neither had a post-render failure. A warning identifies a shot to investigate. Changing its severity blindly would create refusals without proving a defect.

2. **Workprint retries.** Five failed workprints cost **12.72 min** across 29 and 30, versus 6.10 across the previous batch. Part 29 spent 26.6 min and 18.74M input between its first pre-check and first candidate. From the first workprint launch to the one that passed was 19.41 min and 15.92M. Part 30's equivalent was 8.37 min and 8.95M. Both agents used some of that interval to improve staging.

   | Film · local start | Seconds | Finding, retry and evidence |
   |---|---:|---|
   | 29 · 23:09:46 | 26.3 | `video-normal` rejects solid frame 1552. Commit `315bc9e` adds `allow_solid` for a seven-frame ending. |
   | 29 · 23:11:10 | 271.0 | The six scene checks pass. Decoded exposure rejects 1552–1558. The agent removes the black tail, from 1,559 frames to 1,552. |
   | 29 · 23:21:18 | 43.0 | `invalid probe frame=1552 frames=1552`. The previous saved failure is now one frame past the end. The agent moves the cache file aside and reruns the normal check. See [render_probes](../../tools/video_check.py), where a saved frame joins the new frame set. |
   | 29 · 23:22:59 | 274.6 | The sixth check detects “0: random access changed the image”. The next source change binds the cloth texture explicitly for both walls and props, `b07ddcd` → `dbcd211`. The 334 s retry passes. |
   | 30 · 23:28:55 | 148.4 | The scene test already says `low_contrast=1 inspect=1605`. Decoded exposure rejects frame 1605 after the card leaves the shot. Reframe and retry, 153 s. |

   Part 29's verification groups alone logged 608 s of normal and deep video checks. Its deep runs took 135, 91, 103 and 43 s, versus 9–19 s for 30 and 31 with comparable sample counts. No other film was building a workprint or candidate during the first 135 s run. Sharing the machine cannot by itself explain that difference. Two additional normal checks took 28.5 and 39.4 s and were followed by the normal check inside each next build.

3. **Wardrobe and captions.** The first two briefs specify the Part 26 shirts, right down to the colours. [Part 31's brief](../../archive/corner/part31/PROMPT.md) suggests the usual outfits at line 88. The first owner note changed those outfits. The agent chose the Part 28 design without confirming which version was meant. The next message corrected it. Both wardrobe cuts changed 1,653 of 1,727 frames in 26 of 26 shots, with identical sound. The first wardrobe round involved real design work. The second is the clearest avoidable owner round, **8.14 min and 5.61M**.

   Part 30 alone rebuilt a passing R1 candidate. Several subtitles covered shirt lettering. Between the first pass at 23:50:13 and the next at 23:53:35 it spent **3.37 min, 23 steps and 2.62M**. Git `e31fee1` → `a77de31` changes only `cues.json`, three subtitle heights and two cut starts by two frames. The packet counts 750 changed frames in 12 of 31 shots, sound unchanged. Part 31 checked print placement first and both wardrobe candidates passed once. It still inspected the lips manually when a subtitle margin prevented one automatic comparison, recorded in `checks/review-notes.txt`.

4. **Many small calls and the work the event log misses.** R1 thinking was 27.7, 33.2 and 17.3 min. Part 30 made the most calls, including 70 pure looks and 31 carried ones. Its four trials all failed, first on IDs and text and then twice on degenerate costume geometry. Its engine probes traced the latter to a seated pose narrowing the trousers repeatedly. Its four “quick” pre-checks took 72.6, 61.8, 33.0 and 21.2 s. The third hit `mix.py:68`, “output array is read-only”. They cost 189 s combined against **39 s for all five** pre-checks last batch.

5. **Compaction and recovery.** Three compactions occupied 4.49 min against 10.60 for seven before. They ended at 23:46:34, 23:44:39 and 03:50:46. Each next cell ran `status --resume`, and each agent soon reopened both brief and contract. Part 29's 71 s compaction overlapped a listening command until 23:46:16. Part 30's 114 s one overlapped a lens test until 23:43:02. Part 31's 84 s one landed in a small wardrobe round. Counting the full 4.49 min as recoverable would overstate the delay.

6. **Contention and smaller failures.** The largest measured difference for comparable builds was about 130 s per Part 31 candidate under load, detailed below. Separately, early prep failed on an unavailable `sin` in 29 and a missing `staging` module in 31. Parts 29 and 30 tried rehearsing without `direction.json` three times between them. Both then got a suggested frame-review command that refused the failed workprint. Part 31 hit duplicate `knew`, an ambiguous `eight` and a 13.3° eyeline miss against a 9° limit. Its new take pass measured only three more recordings in 28 s. Parts 30 and 31 requested sheets of 20 and 19 pictures against a limit of 16. One listener call in 29 compared identical recordings, one in 31 referenced a clip that had failed to build. All three release turns looked for `EPISODE.md` in the archive after the card had moved to `films/partN.md`. The deliveries themselves succeeded.

### Per film, the biggest sinks

**Part 29, 52.9 min.** The most expensive workprint sequence, 15.82 min in five builds. Four failed, two for the same ending. A 5.4 min interval between launching the first and second candidates. The highest mean context, 147k. Just the steps following pure looks used 11.09M.

**Part 30, 47.4 min.** Fastest to release in active time, most input and output. The long pre-checks, four failed trials, an exposure failure, the eye correction and another passing candidate for caption placement. Its 41 candidate-phase images and 83 steps contrast with 6 and 19 for Part 31.

**Part 31, 53.4 min.** Fastest R1 in the series measured here, 34.4 min and 16.93M. Only 11 model steps during R1 builds. The two wardrobe rounds then cost 18.37 min, longer than all four candidates combined, 13.87 min. It had the lowest input total and the highest uncached input. The first step after review alone needed 215,552 uncached tokens.

## Top token sinks, with evidence

There were **709 steps × 132,488 mean input = 93.93M input**, of which 92.44M was cached. An extra poll can be expensive even if its answer is one line. An early, long answer can be expensive even if the agent never opens that file again. These are two views of the same input and must not be added.

**What each step was reacting to**

| Trigger | Part 29 | Part 30 | Part 31 |
|---|---:|---:|---:|
| A look at a running command, nothing else | 11.09M · 34% | 10.14M · 30% | 5.12M · 18% |
| A file read | 4.17M · 13% | 6.74M · 20% | 5.41M · 19% |
| A Corner command result | 5.91M · 18% | 4.99M · 15% | 6.21M · 22% |
| An ad hoc probe | 5.79M · 18% | 3.91M · 12% | 2.40M · 9% |
| Frames viewed | 3.16M · 10% | 4.26M · 13% | 6.75M · 24% |
| A listening answer | 1.32M · 4% | 0.75M · 2% | 1.07M · 4% |
| Edits, other, your message or a fresh summary | 1.09M | 2.68M | 0.98M |

Another 1.04M, 3.73M and 1.17M followed work carrying a look. Removing the look alone would generally save no step there. For Part 31, pure looks were 4.20M in R1, 0.34M and 0.58M in revisions, zero in release. For Parts 29 and 30 all were in R1. Only **9.73M of the 26.35M** followed pure looks issued while a workprint or candidate was actually running. The balance includes voices, previews, listening, probes and collecting finished results. Waiting less often only on candidates misses much of the opportunity.

**What filled the conversation.** Each tool result's estimated added tokens multiplied by how many times they were carried through to the next compaction or end of thread. Earlier columns come from the previous audit. The totals below reproduce its carry calculation. This estimate leaves out the starting context, summaries, user messages and the agent's own output.

| Content | Part 29 | Part 30 | Part 31 | Part 26 | Part 27 | Part 28 |
|---|---:|---:|---:|---:|---:|---:|
| File reads, guides and code | 13.60M · 56% | 15.96M · 63% | 11.74M · 54% | 13.4M | 25.8M | 14.7M |
| Images and text returned with them | 3.99M · 16% | 5.53M · 22% | 5.70M · 26% | 18.3M | 14.2M | 6.5M |
| Probe output | 0.93M | 1.05M | 0.62M | 6.4M | 7.0M | 1.5M |
| Corner command output | 4.36M | 1.77M | 2.15M | 3.9M | 2.8M | 2.5M |
| Output of looks at running commands | 1.13M | 0.91M | 0.87M | 1.2M | 6.0M | 1.4M |
| Listening, edits, other | 0.49M | 0.24M | 0.47M | 1.9M | 1.7M | 1.9M |
| **Total carried** | **24.49M** | **25.46M** | **21.55M** | **45.1M** | **57.5M** | **28.4M** |
| Tokens added once | 225,123 | 323,595 | 340,271 | 641,000 | 556,000 | 292,000 |
| Added per active minute | 4,257 | 6,823 | 6,367 | 6,900 | 5,100 | 5,400 |

* **Early reading dominates.** Reads among the first 20 steps alone account for 10.36M, 9.85M and 5.66M carried. Part 29's seventh call read Part 26 material and added 10,461 tokens, worth 1.95M over the thread. Its 30th bundled three take lookups with options and source reads, returned 33,556 characters and added 12,855 tokens, worth 2.10M. Part 30's tenth call into the guide and associated files added 9,706, worth 1.48M. Part 31's sixth, opening earlier staging, added 9,121, worth 1.20M.
* **Context at voices** was already 78k, 45k and 34k. The first compactions completed at 49.3, 34.8 and 37.4 active minutes, the last 3.0 minutes into R2. The first post-compaction inputs were only 15–18k. Yet within 28 seconds of each compaction, cells reopening the brief or guides with other material returned roughly 40k, 51k and 26k characters. All three opened `DIRECTING.md` repeatedly. Calls containing that name numbered 10, 11 and 11. Those mentioning `engine/` numbered 40, 37 and 50 and `tools/corner` 3, 9 and 6. These are source references, including searches.
* **Pictures got smaller.** With fewer than 400 text characters alongside the images, median added tokens per image were about 1,110, 1,250 and 1,155, against 3,090, 1,620 and 2,310. The biggest nearly text-free results still cost 2,070, 4,579 and 4,495 per image. Part 31's two wide wardrobe sheets each added 4,495. All three also made their own frame grids. The 61% fall in image carry includes shorter threads as well as smaller sheets.
* **The overnight return was expensive.** The first inputs after the gap were 53,955, 156,355 and 225,280 tokens. All three had exactly 9,728 cached. The uncached balances were 44,227, 146,627 and 215,552. The next Part 31 turns started with just 398 and 406 uncached. A 38 s release used 0.86M input but only 2,838 uncached in total. Cutting large first reads and starting a delayed approval with a small verified handoff can matter more to cost than deleting cached polls. The records show the cache misses without identifying a cache expiry policy. Goose assigns $5.74 of Part 31's $9.73 estimate to R2 and $0.95 to R3, even though R3 used another 1.08M input. The two rounds also differed in output volume.
* **Output.** 52,445, 60,495 and 54,360, including 25,628 reasoning tokens across all three. There were 22, 24 and 26 progress messages, about 5.6k, 6.5k and 6.3k characters. They were a small share. Most output savings came from fewer revision steps.
* **Listener usage is separate.** Its CLI summaries report 34,177, 20,399 and 25,208 tokens, 79,784 combined. The new questions were all in R1. The archives hold 31, 18 and 43 `listening.jsonl` rows, including reused answers. Part 31's two revisions with identical sound each report 29 reused, zero asked and zero tokens. Their four calls per round took 4.8 and 7.0 s. The equivalent four R1 queries took about 106 s together, including the two line reviews. These are command seconds and can overlap.

## Differences across Parts 29 to 31

**What was the same.** Same model, effort, shared tooling, 30 fps and 720 × 1280 delivery. Each had an owner-written script, a passing workprint with an eye warning, a first candidate rejected on that warning, one compaction and a clean release. Each of the five review handoffs ended with the correct film and SHA.

**What differed, and why.**

| | Part 29 | Part 30 | Part 31 | Why it matters |
|---|---|---|---|---|
| Film | 25 shots, 20 lines, 51.733 s | 31 shots, 22 lines, 56.633 s | 26 shots, 20 lines, 57.567 s | The longest was quickest to first review |
| Scene code | 755 Python and shader lines, 726 cue lines | 1,341 and 358 | 874 and 1,136 | Office and rise, salute and handover, schedule and gaze |
| Brief | 10.7 KB | 18.8 KB | 11.3 KB | Older briefs were 5.3–7.0 KB at kickoff |
| First workprint | Fifth passed | Second passed | First passed | 15.82, 5.03, 2.41 min of workprints |
| First review | 52.1 min | 46.4 min | 34.4 min | Part 29 spent 38.1 min just reaching its first candidate |
| Owner notes after R1 | None | None | Shirts, then Part 26 shirts | 0, 0 and 18.4 min |
| Candidates | 1 of 2 passed | 2 of 3 passed | 3 of 4 passed | Only 30 replaced a passing copy before review |
| Failed logged runs | 6 of 22 | 3 of 22 | 2 of 34 | Trials and failed stills are additional |
| Looks, alone and carried | 63 and 8 | 70 and 31 | 44 and 9 | Part 31 usually blocked through builds |
| Images / listening commands | 48 / 23 | 79 / 13 | 101 / 26 | 55 of 31's images came after R1 |
| Totals | 52.9 min, 221 steps, 32.53M | 47.4 min, 256 steps, 33.47M | 53.4 min, 232 steps, 27.93M | Similar totals conceal different causes |

## Against Parts 26 to 28

### Did the fixes save time?

**Yes on passing builds, but most of the overall gain came from fewer notes.** The agents spent 102.29 fewer active minutes. Of those, 97.09 came from the creative and house-style rounds, 3.47 from first reviews, 1.35 from releases and 0.37 from the absence of a wrong-SHA turn. Here are like-for-like sums from the six rollouts.

| Measure across three films | 26–28 | 29–31 | Change |
|---|---:|---:|---:|
| Active min | 256.05 | 153.76 | −40% |
| R1 min / mean per film | 136.42 / 45.47 | 132.95 / 44.32 | −2.5% |
| R1 steps / input / output | 667 / 93.55M / 188,558 | 591 / 81.26M / 142,614 | −76 steps, −12.28M, −45,944 |
| R1 candidate minutes | 44.49 | 22.66 | −21.83 |
| R1 workprint minutes | 11.73 | 23.26 | +11.53 |
| R1 all logged minutes | 68.69 | 64.88 | −3.81 |
| Creative / style notes, min | 6 / 115.46 | 2 / 18.37 | −97.09 |
| Input in those rounds | 78.94M | 10.14M | −68.80M |
| Release min / input | 3.79 / 3.76M | 2.44 / 2.54M | −1.35 / −1.22M |
| Steps / tool calls | 1,257 / 1,237 | 709 / 698 | −44% / −44% |
| Input / cached | 176.79M / 174.90M | 93.93M / 92.44M | −47% / −47% |
| Uncached input | 1,893,317 | 1,491,674 | −21% |
| Output / reasoning within it | 339,893 / 63,446 | 167,300 / 25,628 | −51% / −60% |
| Steps / active min, input / active min | 4.91 / 0.69M | 4.61 / 0.61M | −6% / −12% |
| Total images / R1 images | 234 / 137 | 228 / 173 | −6 overall, +36 in R1 |
| Compactions / minutes | 7 / 10.60 | 3 / 4.49 | −6.10 min |
| All CLI minutes / failed events | 129.18 / 15 of 121 | 70.85 / 11 of 78 | Fewer failures, rate up from 12.4% to 14.1% |
| Workprint + candidate minutes | 107.27 | 50.66 | −56.61 |
| Failed workprint + candidate minutes | 10.94 | 21.17 | +10.23 |
| Candidates, failed after rendering | 0 of 17 | 3 of 9 | A late failure in every R1 |
| Pure looks / input after them | 317 / 45.8M | 177 / 26.35M | −140 / about −19.45M, share up from 26% to 28% |
| Looks carried with work | 224 | 48 | −176 |
| First kickoff to last release | 2 h 29 min | 5 h 11 min | Overnight review gap |

The older batch also spent 0.37 min and 0.55M input on Part 28's mistaken approval, separate from notes and release. The number of **passing** R1 candidates fell from six to four, but total R1 candidate attempts only fell from eight to seven. The new failures used up much of the gain. Part 29 took slightly longer than the previous slowest R1 in this comparison, 52.1 against 52.0 min. Part 31 beat the previous fastest R1 by 5.8 min.

### Did the recommended fixes land?

Numbering follows [the previous ranked list](AUDIT-26-28.md#ranked-savings). The main tool change was `f3183ce` on Dec 24 at 18:03. `8765547` added cue-driven performance, `1fc1186` protected kept results and `2d5e393` adjusted cue timing and diagnostics at 22:29, before the first kickoff. Planning and story difficulty also differed.

| # | Earlier recommendation | In place? | Evidence and saving |
|---|---|---|---|
| 1 | Show script early, settle music and house style | Partly. The planning change was deferred. [The planner](../PLAN_NEXT.md) still asks conditionally about music. [The subtitle check](../engine/subtitles.py) rejects dashes. | All briefs arrived with the owner's lines. No line, music, dash or street note and no separate script handoff. The 97.1 min drop in notes cannot be credited to a planning change. |
| 2 | Look at full size first, stop known bad builds | Means available. `rehearse`, `trial`, `--until movie`, `stop` | 32 logged rehearsal sheets, 13 trials, one use of `--until movie` in 30, no stop. Only 30 replaced a passing R1 movie, 3.4 min between passes against 8.9 + 5.2 + 4.7 before. Three early warnings still became late failures. |
| 3 | Rebuild and re-check only changes | Partial. Kept answers, pre-render proof and concurrent checks, still full picture renders | Two whole scene groups reused, 45 reused steps in nine movie groups. Passing quiet candidates about 113 s faster at the median. Part 31's repeated listening took 5–7 s against 106 s of original commands per set. |
| 4 | Slow context growth | Smaller sheets, richer resume and help shipped | Median picture cost fell in every film, image carry down 23.8M. First compactions averaged 40.5 active min against 31.1. Parts 30 and 31 still added over 6,300 tokens/min. All three reopened guides. |
| 5 | One look per build stage | Longer waits work. The agents used them unevenly. | Part 31's 272 s pass took one long cell and one rejoin. Pure looks per active minute fell only from 1.24 to 1.15. Part 30 still looked about every 12 s within builds counting carried looks. |
| 6 | Keep tool work out of production, stabilize flaky check | No competing suite found. [The harness](../../tools/video_check.py) names unstable cases. | No FlakyFailure, resource, ownership or shared-edit refusal. The Part 29 repeat-frame failure was reproducible and fixed in the scene. No avoided minutes assigned. |
| 7 | Share the owner's music | Yes, [input roots](../../tools/corner/cornerctl/inputs.py) and [guide](../DIRECTING.md) | No music-path refusal. No request for an owner track in production, so savings untested. |
| 8 | Revise a brief in production | `prompt save … --replace SHA` supported | No production brief rewrite, no measured saving. |
| 9 | Remove Goose-only tool note | No | All eight turns still carry the 799-character context block and start with tool discovery. Several bundle it with useful work. No measured delay attributed to the whole call. |
| 10 | Include the film number in approval | Yes, [gate](../../tools/corner/cornerctl/commands/gate.py) | All five handoffs gave `approve partN SHA`. All three actual replies supplied a correct SHA without the part number. No repeat of the 4.6 min mix-up. |
| 11 | Fix metrics | Partial. Registry through 28, rollout totals correct | Discovery included this audit for 29 and the parser missed many of 31's looks. See below. |

**Where the build gains are visible.** The six passing candidates took 142–272 s, median 172, against 336 for all 13 earlier passes. For quieter builds the old screen alone cost 75–116 s. The four new quiet passes spent 22–26 s on it. Their model checks took 12–18 s against 21–55. The verify logs show that the transcriber processed zero new sounds out of 21, 23 and 21 on the recorded repeat screens. Blender reused 92 of 92 poses in Part 29 and 89 of 100 on each Part 31 wardrobe pass. Part 30 reused 105 or 106 of 114 late in production. Timing cannot isolate each optimization. The controlled Part 28 replays in [the efficiency report](EFFICIENCY-26-28.md#builds) saved 63–74 s, a better estimate of the tool change alone.

### Overlap costs

All candidate launches, including failures. Stage seconds are start to drawing / drawing to movie / movie to result. “Overlap” is seconds with another film's workprint or candidate, measured by intersection. Other activity in the final column is additional context.

| Local start | Film · round | Result | Seconds | Stages s | Overlap s | What else ran |
|---|---|---|---:|---|---:|---|
| 23:24:22 | 31 R1 | eye fail | 275.5 | 113 / 66 / 97 | 194 | 29's fourth workprint, 30's pre-checks and start of its workprint |
| 23:31:59 | 31 R1 | pass | 272.1 | 105 / 72 / 95 | 236 | 29's fifth workprint then its candidate, 30 rehearsing and preparing |
| 23:35:21 | 29 R1 | eye fail | 114.7 | 10 / 57 / 48 | 71 | 31's passing candidate, 30 preparing |
| 23:40:08 | 30 R1 | eye fail | 116.8 | 13 / 49 / 55 | 79 | 29's passing candidate |
| 23:40:45 | 29 R1 | pass | 237.1 | 156 / 40 / 42 | 79 | 30's failing candidate |
| 23:47:16 | 30 R1 | pass | 176.5 | 80 / 44 / 53 | 0 | 29 reviewing and listening |
| 23:50:48 | 30 R1 | pass | 167.0 | 77 / 42 / 48 | 0 | No other film active |
| 03:53:58 | 31 R2 | pass | 142.3 | 63 / 37 / 43 | 0 | No other film active |
| 04:03:05 | 31 R3 | pass | 142.3 | 57 / 41 / 45 | 0 | No other film active |

* **Contention was real, but smaller.** The four passes with no competing build had a median of 154.7 s. The two with a competing build had a median of 254.6 s. Against that reference the excess on passing candidates is roughly 82 s for 29 and 117 s for 31. Both passes for 30 were quiet. Its failed copy and 29's failed copy reused the entire pre-render group, so benchmarking them against a full solo pass would mislead.
* **The closest same-film comparison is 31.** The first pass took 130 s longer than either shirt revision. About 45 s of the difference preceded drawing, 34 went on drawing and 51 followed it. The screen alone took 48.5 s against 22–24 s. Later passes also had warmer caches and different costumes. The logs cannot isolate the share attributable to CPU competition. For 29 the 334 s workprint overlapped other builds for 298 s. There is no quiet passing workprint of that scene for a comparison.
* **Avoid double-counting.** The 50.66 film-minutes of workprints and candidates occupied 39.97 actual minutes. Two ran together for 10.69 min. There was no three-way overlap of those jobs. Previously three candidates ran for 587–589 s together. No new tool suite or shared-code change like `20261224_21` appeared in this window.
* **Parallel starts still helped the review schedule.** The three R1 turns used 132.95 active minutes in 59.00 minutes on the clock. Across the whole 311.56 min window, at least one agent was active for 78.01 min. All three were between turns from 23:56:14 until 03:47:46. Treating that interval as build latency would dwarf every real improvement.

## Discrepancies found while checking

1. **Discovery adds this audit to Part 29.** `corner metrics --discover 29` included `20261225_11` under planning and its Codex thread `01a2acad-89cf-7252-9dd1-f33d16959a15` under production. It started after all three releases. Discovery for 30 and 31 gave the right production matches. Goose planning sessions `20261225_4`, `_5`, `_6` and their Claude threads, stabilization `20261225_3`, monitor `20261224_33`, earlier audit `20261224_27`, tool and helper work, and length-rule session `20261224_21` are excluded. No other live or resumed production thread matched the kickoffs and approval trail.
2. **The Goose number follows UTC.** All three kickoff files are under Codex's local Dec 24 directory, even though the Goose IDs start with Dec 25. Each rollout continues through Dec 25. Goose often records whole blocks together at the end of a turn. Timing individual calls from those messages would put much of each film in the final minute.
3. **The usage ledger omits compaction usage.** Its accumulated input is 330,554, 541,368 and 617,864, the ordinary uncached input. Its output is 49,185, 54,970 and 50,380. The missing three compaction records add 734,976 input including 733,088 cached, and 12,765 output. The separate `token_count` stream gives zero input at each compaction and repeats a Part 31 count at 03:59:52. Summing it would also repeat 119,919 input and 198 output. The per-response usage records reconcile. Goose's dollar figures are ledger estimates with no validation of rates or listener billing.
4. **Metrics still guesses polls by spelling.** The read-only rollout parser in [sources/codex.py](../../tools/corner/cornerctl/sources/codex.py) gets the same input totals but reports 68, 86 and 11 looks, worth 11.55M, 12.10M and 1.51M. Part 31's own helper was called `wait`. It made 44 pure looks and 9 carried ones by action. A long requested yield on a new command can also look like a poll to the parser.
5. **Event timestamps mean two different things.** [job.py](../../tools/corner/cornerctl/job.py) writes `ts` at the end. [direct.py](../../tools/corner/cornerctl/commands/direct.py) writes it at the beginning for a successful rehearsal. Treating the 58 s Part 30 wide rehearsal as ending at 23:27:59 moves it almost a minute early. The actual run extended to about 23:28:57. Events also omit trials, failed stills, some other direct calls, listening, gate and release.
6. **A nonzero shell exit can mean several things.** Part 30 alone had 11 unsuccessful existence tests before writes. In 29 a shell ended with exit 143 while the detached workprint continued and was rejoined. A log lookup, a failed helper, an attached wait and a failed build can describe the same incident. There were also two failed JavaScript cells in 29 and one in 30. The event counts use distinct jobs. Previews suggested by both exposure errors refused to read the failed movie, forcing direct inspection of the workprint.
7. **A clean release can still involve an uncovered measurement.** The `verify` groups report zero skipped checks on the passing candidates. That does not mean every frame, mouth or pair of eyes was measured. For example Part 29's packet names two shots without eye measurements. Part 31's notes describe a separate lip comparison. Preserve that manual coverage when shortening review.
8. **Storage and approval.** The episode's `approved.json` records voice takes. The movie approval lives under `approval.approved_sha256` in `corner/films/partN.checks.json`. For each film the owner message, review handoff, last successful event, archived sidecar, release approval and recomputed MP4 SHA agree. None needed a release render.

## Baseline for comparing later films

Round 1 ends at the first owner handoff. Older rows follow the earlier audit. Previews include rehearsals in the event log. The two extra `check` calls on 29 are shown separately from its four quick pre-checks.

| Film | Active min | Round 1 min | Steps | Input M | Output k | Images | CLI min | Failed candidates | Pre-checks | Previews | Your messages |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|---:|---:|
| Part 20 | 177.7 | 106.6 | 522 | 74.8 | 155 | 173 | 73.0 | 4 of 6 | 19 | 34 | 3 |
| Part 21 | 100.8 | 49.4 | 384 | 57.5 | 114 | 90 | 40.1 | 2 of 4 | 8 | 11 | 3 |
| Part 22 | 81.8 | 54.1 | 285 | 36.9 | 77 | 56 | 32.6 | 1 of 3 | 13 | 3 | 3 |
| Part 23 | 153.2 | 77.4 | 416 | 54.5 | 127 | 91 | 74.5 | 1 of 4 | 9 | 8 | 4 |
| Part 24 | 178.0 | 64.9 | 527 | 72.1 | 151 | 168 | 97.9 | 1 of 5 | 11 | 9 | 6 |
| Part 25, Claude | 251.2 | 170.6 | 701 | 147.3 | 824 | 90 | 61.1 | 1 of 4 | 0 by hand | 5 | 5 |
| Part 26 | 93.4 | 40.3 | 438 | 58.6 | 128 | 82 | 43.5 | 1 of 6 before render | 2 | 13 | 5 |
| Part 27 | 108.2 | 52.0 | 547 | 79.5 | 142 | 103 | 57.8 | 3 of 8 before render | 2 | 8 | 4 |
| Part 28 | 54.4 | 44.1 | 272 | 38.8 | 70 | 49 | 27.8 | 0 of 3 | 1 | 4 | 4 |
| **Part 29** | **52.9** | **52.1** | **221** | **32.5** | **52** | **48** | **26.0** | 1 of 2 after render | 4 + 2 checks | 3 | 2 |
| **Part 30** | **47.4** | **46.4** | **256** | **33.5** | **60** | **79** | **22.0** | 1 of 3 after render | 4 | 10 | 2 |
| **Part 31** | **53.4** | **34.4** | **232** | **27.9** | **54** | **101** | **22.8** | 1 of 4 after render | 1 | 23 | 4 |

| Film | Steps / active min | Input / active min | Min with build running | Looks alone / carried | First compaction after | Passing candidate alone / overlapped | Notes min |
|---|---:|---:|---:|---:|---:|---|---:|
| Part 26 | 4.7 | 0.63M | 36.2 | 84 / 84 | 25.0 min | 232 / 323–588 s | 52.4 |
| Part 27 | 5.1 | 0.73M | 49.0 | 143 / 104 | 25.9 min | 295, 338 / 261–592 s | 54.0 |
| Part 28 | 5.0 | 0.71M | 21.9 | 90 / 36 | 42.7 min | 261, 268 / 589 s | 9.1 |
| Part 29 | 4.2 | 0.62M | 21.7 | 63 / 8 | 49.3 min | — / 237 s | 0 |
| Part 30 | 5.4 | 0.71M | 12.7 | 70 / 31 | 34.8 min | 167, 177 / — | 0 |
| Part 31 | 4.3 | 0.52M | 16.3 | 44 / 9 | 37.4 min | 142, 142 / 272 s | 18.4 |

Keep R1 input, uncached tokens on the first response after a gap, failed builds after rendering and the names of warned shots that later fail. They expose changes that the total per release hides.

## Method and caveats

* **Read-only sources.** Recall `recent`, then `show` and `codex-live` by Goose ID. Cross-checked all three `corner metrics --discover N` results against kickoff text, raw Goose `sessions`, `messages` and `usage_ledger` in `~/.local/share/goose/sessions/sessions.db` opened read-only, and the local Dec 24–25 Codex rollouts. Checked the film cards, release records, git source changes and [Part 29](../../archive/corner/part29/), [Part 30](../../archive/corner/part30/) and [Part 31](../../archive/corner/part31/) including briefs, scripts, cues, `checks/cli/events.jsonl`, build, check, prepare and verify logs, review packets, notes and listening rows. No metrics write or episode sweep, replay, render, verification job or change outside this report.
* **Exact matches.** The files below are under `~/.codex/sessions/2026/12/24/`. The last SHA column is abbreviated. The full value can be read from each archived `candidate.sha256`.

| Film | Goose | Rollout filename | Released SHA prefix |
|---|---|---|---|
| 29 | `20261225_8` | `rollout-2026-12-24T22-57-14-01a2ab8f-7066-7a52-8f41-d1ed94f008b9.jsonl` | `7636661281df` |
| 30 | `20261225_10` | `rollout-2026-12-24T23-09-52-01a2ab9b-0245-71a1-9055-7c848454ec07.jsonl` | `7bff1d607b15` |
| 31 | `20261225_9` | `rollout-2026-12-24T23-04-51-01a2ab96-6a1d-7773-a92a-c2685e91b244.jsonl` | `0f804471df47` |

* **Calibration.** Re-read the three earlier production rollouts named in `AUDIT-26-28.md`. The same counting reproduces the prior steps, calls, images, token totals, thinking minutes, step histogram and 45.1M / 57.5M / 28.4M carried totals to reported precision. The historical look and content categories in the comparison are the published estimates. Their classification involves judgment.
* **Clocks and sleep.** Active is the sum of Codex `task_complete.duration_ms`. Wall is first `task_started` to last `task_complete`. Per-turn elapsed and duration agree within milliseconds. Long internal gaps coincide with code writing, recorded tools or compaction. No deliberate sleep or machine-wide pause is evident during production. The long overnight silence in Goose, including the monitor from about 00:10 to 03:47, is entirely between turns. Machine power state then is unknown. All recorded shell commands completed within their turn.
* **Thinking and waiting.** Pair each outer tool call with its output by `call_id`. Sum that interval once. Attribute overlapping seconds to a logged candidate or workprint first, then other logged runs, then nested gate, release, listen or trial, then other. Split time at job boundaries. Nested command windows use the shell clock and `RESULT secs`, working backwards through chained results. This is an estimate of which job occupied the wait, especially when a different tool blocked during a build. Thinking is the rest of active time. Compaction duration comes from `ContextCompaction` start and completion. Seconds can differ slightly with timestamp resolution and rounding.
* **Builds and overlap.** Use the union of workprint and candidate intervals inside turns. Count steps by usage timestamp, independent of whether they blocked. Intersect with other films' logged intervals for overlap. Candidate comparisons distinguish reuse, failure and pass. “Alone” here means no other workprint or candidate. The earlier quiet reference allowed brief overlap. Samples are small and source, machine load and cache state differ.
* **Steps and tools.** One `token_usage_record.usage` per model step, including summaries. Reasoning is inside output. Count `input_image` blocks on returned tool outputs, including grids and repeated views. Ignore replacement histories. The 709 steps reconcile to 698 outer calls, three compactions and eight final answers. Classify the observable work in a cell and its nested commands once, in order of a substantive Corner command, pure look, frames, listening, probe, edit or read. Help and source inspection count as reading. Looking alone includes an empty session poll, a cell wait, a rejoin of the same job or a status-only log peek. Mark real work with a look separately. Never infer an extra job from a helper's name.
* **Tokens.** Assign a step's full input to the preceding result, with a new turn or summary starting its own context. For result `i`, take the positive part of `input[i+1] − input[i] − output[i]` and multiply by the number of later steps through the next compaction response or thread end. Only tool steps add content. Give mixed image results to images in the carry table. Per-image medians divide each lightly annotated result's growth by its image count. These estimates describe how often input was repeated.
* **Comparability.** Source lines count top-level Python and GLSL and separately the lines of `cues.json`. Command times can overlap. Trigger, carry, failure, overlap, compaction and revision costs intersect. The estimates below are separate scenarios.

## Ranked savings

Ranked by recoverable active time and input on a similar three-film batch, weighting repeatability and effort. Rows 1–3 address delays, 4–5 address cost. Savings are for the batch unless a row names a specific incident. Do not sum them. A prevented retry also removes its waits and some of its reads.

| # | Change for Parts 32+ | Where | Evidence and potential saving | Effort |
|---|---|---|---|---|
| 1 | Resolve flagged eye colour before rendering the whole candidate | Workprint result, `screening.py`, rehearsal | All three first candidates failed. 8.45 build min, 7.07 blocked. Target **5–6 active min per batch** after a small diagnostic. | Small to medium |
| 2 | Check exposure, saved probe bounds and repeatability earlier | Scene checks, workprint, video harness | Five failed workprints, 12.72 run min and 7.67 blocked. Recovering half the blocking is **3.8 active min per batch**, mostly on a film like 29. | Medium |
| 3 | Name the exact wardrobe reference and check prints with subtitles | Brief, asset lookup, first rehearsal | Avoid **8.1 min and 5.61M** when a reference is misidentified. Catching 30's caption issue earlier targets a separate 167 s rebuild. | Small |
| 4 | Trim first reads and use a compact handoff after a long gap | Guide and help output, `status --resume`, review handoff | **6.5M repeated input per batch** if first-20 read carry falls by a quarter. Separately, about **0.35M uncached** at stake on delayed turns. | Small for reads, medium for handoff |
| 5 | Combine short polls, including for smaller commands | CLI wrapper, production instructions | **About 6.4M input per batch** if half the non-image looks under 5 s disappear. Little guaranteed wall saving. | Small |
| 6 | Stagger large checks when another film can use the interval | Session scheduling | 3.3 min excess on the two overlapping passes versus quiet median. Benchmark before changing concurrency. | Small experiment |
| 7 | Reuse identical scene proofs and report all direct failures | Check runner, CLI telemetry | Up to 68 s of duplicate standalone checks on 29 and better accounting for seven failed rehearsals. | Medium |
| 8 | Tighten discovery, approval follow-up and tool instructions | Metrics, guide, Goose integration | Three stale card lookups, eight tool-discovery starts, one false thread. Small production saving, better measurement. | Small |

**1. Follow the warning to the same measurement that can fail.** Surface flagged shot IDs and frames at the end of the workprint even if the job passes. Run a short delivery-resolution encode with the final colour conversion on representative open-eye frames. Apply the same eye statistics, with the same coverage requirements as the final screen. Group repeated warnings by camera and lighting. For Part 30, test one common lighting setup before inspecting 26 shots individually. Keep the full movie check and allow a documented inspection of ambiguous profiles. An advisory sample alone can give a false alarm. If the extra step costs 20–40 s per film and prevents the same three failures, the 424 s of blocked time becomes a net 304–364 s saving. Fixing the picture is still necessary.

Suggested production text

> Before the first candidate, read the workprint's eye and exposure warnings. Check the named frames at delivery size, including the encoded colour and subtitles. If the same camera repeats, check the setup first. Rehearse the fix before starting the full movie.

**2. Move cheap rejection ahead of expensive verification.** Share one definition of intentional black between sampled and decoded checks. If delivery forbids it, say so at the first scene check. Revalidate saved failure frames against the new cut length and map obsolete frames to a valid boundary for a fresh check. Preserve the old evidence. Run the frame 0 → later scene → frame 0 repeat test before deep checks for a new set or shader. Feed `low_contrast inspect=…` into the same exposure test on the sampled frame. Make the offered frame viewer work on failed workprints. The first three failures on 29 alone cost 340 s around a seven-frame tail. The fourth ran for 275 s before finding leaked texture state. Those failures need different tests.

**3. Resolve the asset identity before fitting it.** The briefs for 29 and 30 point to Part 26, with Gus at 1.8–4.2 s and Marv at 28.4–32.4 s. Keep a labelled thumbnail and source path for each “No Plans Today” variant. If a note names only the slogan and two designs fit, show the choices before rendering. Check the print against captions in each close view and at the adjacent cut, including later shots. The 8.1 min estimate removes only the correction, leaving the originally requested change in the budget. It also avoids a review. Part 30's 3.37 min pass-to-pass interval is an upper bound because some review work remains.

**4. Pay once for facts the agent will keep using.** Preserve required brief and contract reading. Start with section lookups for the rest, short symbol listings, one reference shot and selected take fields. Avoid dumping full audition JSON alongside the take summary. On resume, request just the current SHA, fixed choices, outstanding warnings and relevant source paths. A quarter of 25.87M first-20 read carry is 6.47M. Track both input and compaction count, since delaying a compaction can itself prolong a large context.

For delayed approvals or small notes, test a separate short continuation carrying the owner message verbatim, episode number, approved or pending SHA, review findings and authoritative status. Keep the existing approval checks. Verify thread-to-film linkage before using it in production. At a budget of 20k uncached per return versus the observed 406,406 for three opening steps, the difference is 346,406. This is a scenario, with no automatic reset during an active review. A short return was already cheap when the cache was warm.

**5. Spend fewer steps collecting results.** There were 32, 34 and 23 pure looks under 5 s with no returned image. The steps after those 89 looks cost 5.24M, 5.20M and 2.43M. Some collected necessary answers. Let the initial call wait through short work, collect several related answers together, and use a long wait for a build when there is no independent work. Part 31 demonstrates that a four-minute wait can work. Its second R1 candidate occupied 272 s but only one usage record landed inside it. Preserve stage changes, errors and the option to stop. Do not sacrifice useful parallel work for a lower poll count.

**6. Keep the parallel starts.** If a workprint is near the end of its deep check, use the time for another film's audio, caption or frame review before starting its next large job. Compare both per-film active minutes and the batch's time to all three first reviews against 59 min. A queue could just move the wait. A clean trial would replay the same cut under controlled load, outside production.

**7. Make repeats easy to distinguish.** Print the proof identity and the checks reused when a build starts. If a standalone check has just passed, reuse it only with complete matching dependencies and identical settings. Otherwise go straight to the build's own check. Record failed stills, trials and result status with explicit start and end times. Keep full release validation and manual coverage of packet exceptions.

**8. Keep the next audit cheap.** Match kickoffs and approval turns, exclude the requesting session and count real rejoins independently of helper spelling. Retain the production IDs in this report for a future authorized registry update. Make the release reply point to `films/partN.md` and avoid the Goose discovery note in sessions that already have their own tools. For Part 32, compare first-review minutes and uncached input first. They are the two measures least improved by the headline reduction in total work.
