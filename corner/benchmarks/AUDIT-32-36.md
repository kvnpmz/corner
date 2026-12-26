# Production audit · The Corner Parts 32 to 36

Written 2026-12-25 from local records. All five films were started within 34 seconds of each other on the morning of Dec 25, Chicago time, and released before 10:13 the same morning. They are the first releases after the fixes that followed [AUDIT-29-31.md](AUDIT-29-31.md), listed in [IMPROVEMENTS-29-31.md](IMPROVEMENTS-29-31.md). This report keeps that audit's method, definitions and layout.

Scope runs from each “Make The Corner Part N” message through the reply confirming release. Five Goose conversations, five Codex threads, twelve turns. Planning, helpers, the monitor, audits and the separate 50–60 second rule session are excluded. Nothing in production, the archive or the metrics registry was changed.

**Added later the same day.** The new [audit tools](../AUDITING.md) measured what the first version left out, how much of each film its agent had to program and how much it could say in cues. That is [the virtual film crew](#the-virtual-film-crew), a second [baseline table](#baseline-for-comparing-later-films) and rows 9 to 15 of the [ranked savings](#ranked-savings). One published row, the lines of new scene code, was too high. It is corrected where it stands and explained under [discrepancy 9](#discrepancies-found-while-checking). Apart from these additions the report is as first written.

## In short

* **323.3 active minutes for five films, 64.7 each, up 26% from 51.3.** Input rose 19% per film, from 31.3M to 37.2M. Uncached input fell 29% per film and output 2%. Goose's cost estimate fell from $9.43 to $7.01 a film. At one constant rate the fall is from $6.03 to $4.88.
* **First reviews got slower, 59.4 minutes against 44.3.** Of the extra 15.1 minutes per film, 6.7 went on more steps, 4.8 on slower steps and 3.6 on more waiting. Running five together still paid off on the clock. All five were ready 78.8 minutes after the first kickoff, 15.8 per film against 19.7.
* **Five films at once overloaded the laptop.** The first voice jobs all ran together and took 405–727 s, against 106–161 s before. While they ran, the workspace hit its processor limit in every one of 798 consecutive tenth-second windows. Up to five drafts and full-quality copies then ran at once. Passing full-quality copies took a median 551 s beside others and 198 s without.
* **Agents asked about running jobs far too often.** There were 481 pure looks, 96 per film against 59. The steps after them drew 69.6M input, 37% of the total. In 236 the job was still running, against 32 last time. In another 147 the result had already been sitting there. Four of the five agents kept asking for one-second waits.
* **The fixes that landed worked.** No full-quality copy failed on eye colour, against three of nine. No draft failed its checks, against five of eight. No wardrobe round was needed. Parts 34, 35 and 36 were approved without a note, and three of five first copies passed first time, against none.
* **Different late finds replaced them.** Parts 33 and 36 rebuilt copies that had already passed, to repair small flaws. That took 28 minutes longer than the other films needed. Two of the flaws can be seen in the drafts. Part 32 spent 15.7 minutes getting one pass out of three attempts.
* **One small note cost 9.37M input.** Part 33's pistol pose reopened a 209k conversation with almost nothing cached. Part 32's sound note started from 28k and cost 1.70M.
* **The film crew took over timing, looks and moods. Hands are still built by hand.** 109 of 114 shots and 221 of 254 cues start on a word or another cue, against 51 of 82 and 82 of 119. Programming fell from 42% to 32% of what the agents wrote, and own code from 732 to 497 lines a film, mostly because copying stopped. Parts 33, 34 and 36 programmed every hold, although the engine has grips for them. Tried afterwards, Part 33's two-handed pistol takes two cues.
* **For Part 37 onward**, let commands finish before asking about them, run voice jobs one at a time, look through the whole draft before the first full-quality copy, test late changes in motion, and start notes from a short summary. To make the film crew more capable, first put worked examples of holds where agents look. The estimates and their limits are [ranked at the end](#ranked-savings).

## The five sessions at a glance

| | Part 32 · A Few Words | Part 33 · The Emergency Code | Part 34 · The Polygraph | Part 35 · The Photo Package | Part 36 · Moving Day |
|---|---|---|---|---|---|
| Goose session | `20261225_22` | `20261225_23` | `20261225_24` | `20261225_25` | `20261225_26` |
| Codex thread | `01a2ad6c-e5d0` | `01a2ad6c-f907` | `01a2ad6d-14a2` | `01a2ad6d-45d3` | `01a2ad6d-6c80` |
| Kickoff → release reply, Dec 25 | 07:38:45 → 10:00:48, **2 h 22 min** | 07:38:49 → 10:12:39, **2 h 34 min** | 07:38:57 → 09:55:59, **2 h 17 min** | 07:39:09 → 09:57:37, **2 h 18 min** | 07:39:19 → 09:58:18, **2 h 19 min** |
| Agent active | **74.8 min** | **91.6 min** | **45.8 min** | **52.0 min** | **59.1 min** |
| Laptop asleep inside a round | 0 observed | 0 observed | 0 observed | 0 observed | 0 observed |
| Waiting for you between rounds | 67.2 min in gaps of 66.0 and 1.2 | 62.2 min in gaps of 55.6 and 6.6 | 91.2 min | 86.5 min | 79.9 min |
| Your messages | 3, kickoff, echo note, approval | 3, kickoff, pistol note, approval | 2, kickoff and approval | 2, kickoff and approval | 2, kickoff and approval |
| Agent turns | 3 | 3 | 2 | 2 | 2 |
| Model steps | 213 | 456 | 207 | 224 | 259 |
| Tool calls | 209, 197 cells and 12 waits | 451, 311 cells and 140 waits | 205, 136 cells and 69 waits | 222, 149 cells and 73 waits | 256, 164 cells and 92 waits |
| Input tokens | 26,465,330 | 67,612,273 | 26,248,463 | 30,448,865 | 35,261,108 |
| Of which cached | 26,162,223 · 98.85% | 66,878,608 · 98.91% | 26,040,438 · 99.21% | 30,224,121 · 99.26% | 34,971,650 · 99.18% |
| Uncached input | 303,107 | 733,665 | 208,025 | 224,744 | 289,458 |
| Output tokens | 54,980 including 7,875 reasoning | 89,306 including 15,968 | 37,997 including 6,136 | 37,998 including 6,355 | 52,385 including 10,524 |
| Context per step, mean / peak | 124,250 / 244,909 | 148,273 / 244,909 | 126,804 / 216,429 | 135,932 / 233,426 | 136,143 / 243,766 |
| Compactions | 1, 70.8 s | 2, 127.8 and 80.1 s | 0 | 0 | 1, 81.6 s |
| Images viewed | 40 | 108 | 38 | 38 | 54 |
| CLI run time without release, summed | 49.7 min | 51.9 min | 34.9 min | 39.4 min | 47.2 min |
| Release command | 14.1 s | 8.1 s | 24.9 s | 21.6 s | 9.8 s |
| Goose cost estimate | $4.50 | $16.55 | $3.18 | $3.32 | $7.52 |

All five used Goose `codex-acp`, model `gpt-6.3-astra`, maximum reasoning effort. No production thread switched models or replayed another thread. The weekly Codex meter read 48% at the first kickoff, 55% by the last first review and 56% at the last release. It includes other use of the account, including listening, and cannot price an individual film.

### Rounds

Each row is one user turn through the final answer. Wall time inside each round agreed with active time to within milliseconds. The gap is wall time **before** the turn. R1 ends when the owner gets the review copy, including any work after the first pass.

| Film · round | Local start → end | Gap min | Active min | Steps | Input | Cached | Uncached | Output (reasoning) | Mean / peak context k | Compactions | Images |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 32 R1 · first review | 07:38:45 → 08:43:48 | — | 65.06 | 174 | 24,426,720 | 24,168,144 | 258,576 | 48,956 (7,267) | 140 / 245 | 1 | 35 |
| 32 R2 · no echo on Gus's voice | 09:49:49 → 09:58:53 | 66.02 | 9.06 | 34 | 1,699,825 | 1,659,061 | 40,764 | 5,503 (599) | 50 / 66 | 0 | 5 |
| 32 R3 · release | 10:00:06 → 10:00:48 | 1.23 | 0.70 | 5 | 338,785 | 335,018 | 3,767 | 521 (9) | 68 / 69 | 0 | 0 |
| 33 R1 · first review | 07:38:49 → 08:57:33 | — | 78.72 | 390 | 57,936,571 | 57,495,475 | 441,096 | 74,214 (14,066) | 149 / 245 | 1 | 87 |
| 33 R2 · pistol in both hands | 09:53:10 → 10:05:29 | 55.63 | 12.31 | 61 | 9,365,806 | 9,076,467 | 289,339 | 14,563 (1,902) | 154 / 245 | 1 | 21 |
| 33 R3 · release | 10:12:03 → 10:12:39 | 6.57 | 0.59 | 5 | 309,896 | 306,666 | 3,230 | 529 (0) | 62 / 63 | 0 | 0 |
| 34 R1 · first review | 07:38:57 → 08:23:26 | — | 44.49 | 202 | 25,172,537 | 24,967,833 | 204,704 | 37,310 (6,113) | 125 / 213 | 0 | 38 |
| 34 R2 · release | 09:54:41 → 09:55:59 | 91.24 | 1.31 | 5 | 1,075,926 | 1,072,605 | 3,321 | 687 (23) | 215 / 216 | 0 | 0 |
| 35 R1 · first review | 07:39:09 → 08:29:39 | — | 50.50 | 220 | 29,519,297 | 29,297,588 | 221,709 | 37,364 (6,346) | 134 / 230 | 0 | 38 |
| 35 R2 · release | 09:56:10 → 09:57:37 | 86.52 | 1.45 | 4 | 929,568 | 926,533 | 3,035 | 634 (9) | 232 / 233 | 0 | 0 |
| 36 R1 · first review | 07:39:19 → 08:37:38 | — | 58.31 | 253 | 34,916,076 | 34,631,876 | 284,200 | 51,688 (10,470) | 138 / 244 | 1 | 54 |
| 36 R2 · release | 09:57:29 → 09:58:18 | 79.85 | 0.82 | 6 | 345,032 | 339,774 | 5,258 | 697 (54) | 58 / 59 | 0 | 0 |

The two notes together used 21.37 active min, 95 steps, 11.07M input, 20,066 output and 26 images.

### Timelines, local time

**Part 32.** 07:38 kickoff · 07:39–07:46 voices, 36 takes in 405 s, while the agent builds the chapel and the van · 07:43 asks for the takes too early, refused · 07:48 take lock · 07:49–07:51 the direction check rejects repeated IDs, an ambiguous “Marv” and files that changed under it · 07:51 first rehearsal · 07:53 trial finds the program 45 mm inside a mourner's clothes · 07:57–07:59 first draft stopped after 94 s, the camera sits inside the van wall · 08:00–08:15 second draft passes, 858 s, beside four others · 08:16–08:24 eye framing, button and program contacts, three preps · 08:25–08:31 first full-quality copy fails on a camera jump in the opening · 08:32–08:35 second stops on a worker start-up fault · 08:35 scene check passes with nothing changed · 08:36–08:40 third passes, 264 s · 08:41–08:42 compaction · 08:43 ready at 54.633 s · *waiting 66 min* · 09:49 “remove the echo from Gus” · 09:51–09:57 sound-only rebuild, 364 s · 09:58 ready · 10:00 approval, release commit `230c78f`.

**Part 33.** 07:38 kickoff · 07:39–07:49 voices, 43 takes in 602 s · 07:51 five more takes with the new line “I picked it”, 97 s · 07:53 take lock · 07:55–07:59 three rehearsals catch a fingertip, a clipped palm and a subtitle over the pistol · 08:00–08:08 draft passes, 508 s · 08:02 the mask's eye opening is opaque, rebuilt while the draft draws · 08:09–08:12 apology shortened, nine takes measured again in 106 s, lock · 08:13–08:22 five rehearsals, three trials and three eye checks · 08:23–08:27 first full-quality copy fails before drawing, fingers 4.5 mm inside the phone · 08:24–08:26 compaction · 08:28–08:36 second passes, 461 s · 08:38–08:40 Gus's hand comes away from his cuff as he waves · 08:42–08:45 third passes, 198 s · 08:47–08:49 a thumb tip in three close-ups, two replies that end abruptly · 08:50–08:54 fourth passes, 192 s · 08:57 ready at 50.733 s · *waiting 56 min* · 09:53 “hold the gun with both hands beside her head, like Part 27” · 10:00–10:02 compaction · 10:00–10:03 rebuild, 195 s · 10:05 ready · 10:12 approval, release commit `ba7df34`.

**Part 34.** 07:38 kickoff · 07:40–07:51 voices, 54 takes in 710 s · 07:52 five more, fifteen measured, 110 s · 07:55 take lock · 07:56 rehearsal · 07:58–08:05 draft passes, 435 s · 08:06 three takes measured again in 81 s to change the cuff line · 08:08 lock · 08:09–08:12 two rehearsals, new overhead view of the pad · 08:11–08:20 the only full-quality copy passes, 551 s · 08:23 ready at 56.233 s · *waiting 91 min* · 09:54 approval, release commit `f212c6b` · 09:55 confirmed.

**Part 35.** 07:39 kickoff · 07:40–07:52 voices, 58 takes in 727 s, the longest · 07:53 two pauses trimmed, thirteen takes measured again, 103 s · 07:55 take lock · 07:55–08:02 a trial and five rehearsals for the phone grip and camera angles · 08:03–08:12 draft passes, 575 s · 08:13 lock with a flatter take · 08:13–08:16 three rehearsals · 08:16–08:26 the only full-quality copy passes, 599 s · 08:29 ready at 52.200 s · *waiting 87 min* · 09:56 approval, release commit `306e42c` · 09:57 confirmed.

**Part 36.** 07:39 kickoff · 07:40–07:51 voices, 43 takes in 668 s · 07:52 three measured again · 07:53 take lock · 07:54–07:55 two rehearsals, six agents on the stairs · 07:58–07:59 first draft stopped after 105 s for loudness and framing · 08:00–08:11 second draft passes, 607 s · 08:01–08:05 hands pass through the carton, fixed, and new camera angles · 08:12–08:14 three rehearsals · 08:15–08:25 first full-quality copy passes, 584 s · 08:26–08:27 the end of the hoist rope shows in the window and a creak covers “we've” · 08:28–08:35 second passes, 466 s · 08:33–08:34 compaction · 08:37 ready at 52.900 s · *waiting 80 min* · 09:57 approval, release commit `832f9a9` · 09:58 confirmed.

## Where the active time went

“Draft” means the workprint, “full-quality copy” or “candidate” means `prepare N --candidate`.

| Activity, minutes | Part 32 | Part 33 | Part 34 | Part 35 | Part 36 |
|---|---:|---:|---:|---:|---:|
| Agent thinking and writing its next step | **34.33 · 46%** | **65.96 · 72%** | **30.85 · 67%** | **32.38 · 62%** | **39.68 · 67%** |
| Of that, compaction | 1.18 | 3.47 | 0 | 0 | 1.36 |
| Waiting on candidates that failed | 8.37 | 0.32 | 0 | 0 | 0 |
| Waiting on candidates that passed | 8.38 | 14.04 | 5.91 | 6.90 | 12.14 |
| Waiting on quick pre-checks | 0.65 | 0.02 | 0.03 | 0.34 | 0.19 |
| Waiting on standalone scene checks | 0.69 | 0 | 0 | 0 | 0 |
| Waiting on repeated full verification | 0 | 0 | 0 | 0 | 0 |
| Waiting on workprints that were stopped | 0.95 | 0 | 0 | 0 | 0.26 |
| Waiting on passing workprints | 9.84 | 0.85 | 1.88 | 3.36 | 0.92 |
| Waiting on previews, rehearsals and compiles | 0.62 | 0.93 | 1.00 | 1.90 | 1.85 |
| Waiting on voices, prep and take lock | 3.48 | 2.29 | 3.00 | 4.57 | 2.10 |
| Waiting on the listener | 0.26 | 2.89 | 0.11 | 0.08 | 0.51 |
| Waiting on scene trials outside the event log | 0.90 | 0.17 | 0.02 | 0.26 | 0.09 |
| Waiting on gate and release | 0.34 | 0.19 | 0.90 | 0.47 | 0.24 |
| Other tools, including eye checks, the agent's own scripts, frames and reads | 6.00 | 3.96 | 2.10 | 1.69 | 1.16 |
| **Total** | **74.82** | **91.63** | **45.80** | **51.95** | **59.13** |

“Thinking” is elapsed work outside a tool call, including writing, model latency, compaction and the final reply. “Waiting” is call to result, even if another job was also making progress. Whole batch, **203.2 min thinking and 120.2 min blocked**. Per film that is 40.6 and 24.0, against 31.0 and 20.3.

**Blocked seconds by round.** For workprints the first number is stopped, the second passed. For candidates it is failed, then passed. The voice column separates recording, take approval and prep in that order. Scene is a standalone `corner check`. Trial counts plain `direct trial` calls. Trials with a frame list and `direct eyes` fall under Other. Verification inside a build belongs to that build.

| Round | Active s | Think s | Blocked s | Voices / lock / prep | Pre-check | Scene | Workprint | Preview etc. | Candidate | Listen | Trial | Gate | Release | Other |
|---|---:|---:|---:|---|---:|---:|---|---:|---|---:|---:|---:|---:|---:|
| 32 R1 | 3,903.5 | 1,837.8 | 2,065.7 | 117.2 / 10.1 / 75.3 | 39.2 | 41.3 | 57.2 / 590.4 | 18.7 | 502.0 / 225.6 | 3.8 | 54.0 | 4.2 | 0 | 326.8 |
| 32 R2 | 543.6 | 198.9 | 344.7 | 0 / 0 / 6.4 | 0 | 0 | 0 | 18.5 | 0 / 277.1 | 11.7 | 0 | 1.9 | 0 | 29.2 |
| 32 R3 | 41.9 | 23.4 | 18.5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 14.1 | 4.3 |
| 33 R1 | 4,723.3 | 3,382.4 | 1,340.9 | 102.9 / 10.9 / 23.3 | 1.4 | 0 | 0 / 51.2 | 52.5 | 19.1 / 789.3 | 169.9 | 10.3 | 1.7 | 0 | 108.5 |
| 33 R2 | 738.7 | 550.8 | 187.8 | 0 / 0 / 0.2 | 0 | 0 | 0 | 3.2 | 0 / 53.2 | 3.6 | 0 | 1.8 | 0 | 125.9 |
| 33 R3 | 35.6 | 24.2 | 11.4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8.0 | 3.3 |
| 34 R1 | 2,669.5 | 1,811.5 | 858.0 | 159.8 / 20.0 / 0 | 1.8 | 0 | 0 / 113.0 | 60.0 | 0 / 354.6 | 6.6 | 1.2 | 29.3 | 0 | 111.8 |
| 34 R2 | 78.8 | 39.4 | 39.4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 24.9 | 14.5 |
| 35 R1 | 3,029.8 | 1,901.3 | 1,128.6 | 249.3 / 5.7 / 19.2 | 20.1 | 0 | 0 / 201.6 | 114.2 | 0 / 414.2 | 4.7 | 15.7 | 6.5 | 0 | 77.3 |
| 35 R2 | 87.3 | 41.4 | 45.8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 21.6 | 24.2 |
| 36 R1 | 3,498.8 | 2,347.8 | 1,151.0 | 102.1 / 9.5 / 14.5 | 11.2 | 0 | 15.4 / 55.4 | 111.0 | 0 / 728.3 | 30.4 | 5.2 | 2.5 | 0 | 65.5 |
| 36 R2 | 49.2 | 33.1 | 16.1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2.0 | 9.8 | 4.3 |

**Background work.** The first three columns below cover the event log. The remaining columns isolate workprints and candidates. “Background” is time the job ran while the agent was outside a blocking tool call. This includes thinking about the job. No release round had a logged build or a command left running from the prior round.

| Round | Logged s summed | Logged s on clock | Of which blocked / background | Build s on clock | Of which blocked / background | Steps during builds | Input during builds |
|---|---:|---:|---|---:|---|---:|---:|
| 32 R1 | 2,590.3 | 2,538.6 | 1,676.9 / 861.7 | 1,788.3 | 1,375.2 / 413.1 | 42 | 7.53M |
| 32 R2 | 388.9 | 388.9 | 301.9 / 87.0 | 363.8 | 277.1 / 86.8 | 17 | 0.89M |
| 33 R1 | 2,883.9 | 2,787.8 | 1,050.5 / 1,737.2 | 1,568.9 | 859.6 / 709.3 | 71 | 11.15M |
| 33 R2 | 228.4 | 228.4 | 56.5 / 171.9 | 194.8 | 53.2 / 141.6 | 11 | 0.69M |
| 34 R1 | 2,093.2 | 2,037.3 | 709.2 / 1,328.2 | 985.9 | 467.6 / 518.2 | 63 | 9.80M |
| 35 R1 | 2,362.4 | 2,289.0 | 1,024.3 / 1,264.7 | 1,173.8 | 615.8 / 557.9 | 58 | 10.03M |
| 36 R1 | 2,829.2 | 2,726.3 | 1,047.5 / 1,678.9 | 1,761.2 | 799.1 / 962.1 | 105 | 17.69M |

Builds occupied **35.9, 29.4, 16.4, 19.6 and 29.4 min** of the five films, 48%, 32%, 36%, 38% and 50% of active time, against 41%, 27% and 30%. The agents were blocked for 74.1 of those 130.6 minutes. The 367 steps during builds used 57.78M, 31% of input, up from 129 steps and 20%.

How long the agent took from a result to the next call, including the first call from turn start, excluding the final answer.

| Step length | Part 32 steps · minutes | Part 33 | Part 34 | Part 35 | Part 36 |
|---|---:|---:|---:|---:|---:|
| Under 10 s | 162 · 17.5 | 364 · 36.6 | 166 · 17.7 | 177 · 19.1 | 207 · 21.8 |
| 10 to 30 s | 35 · 8.5 | 79 · 20.6 | 34 · 8.9 | 38 · 8.6 | 42 · 11.8 |
| 30 to 60 s | 11 · 7.2 | 5 · 3.5 | 4 · 2.6 | 7 · 4.3 | 5 · 3.3 |
| 1 to 3 min | 1 · 1.2 | 3 · 4.9 | 1 · 1.2 | 0 | 2 · 2.6 |
| Over 3 min | 0 | 0 | 0 | 0 | 0 |
| Median | 7.2 s | 6.6 s | 6.9 s | 7.2 s | 6.8 s |
| Median below 80k / above 160k input | 5.3 / 7.2 s | 4.6 / 7.3 s | 5.9 / 7.4 s | 4.9 / 7.8 s | 5.0 / 7.6 s |

The median step was 5.4–5.6 s last time. Thirty-nine calls with at least 30 s of thinking wrote 61,006 tokens, 22% of output.

**What the steps were for.** Each call has one main purpose. “Also looked” overlaps the work columns. Cells and waits are the outer Codex tools. Shell commands are nested, and a single cell can run several. A model step with no tool is a compaction or final answer.

| Round | Cells + waits | Reads | Pure looks | Corner | Probes | Frames | Listen | Edits, other | Also looked | Shell commands / nonzero |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 32 R1 | 168 + 4 | 57 | 41 | 28 | 12 | 15 | 11 | 8 | 58 | 156 / 10 |
| 32 R2 | 25 + 8 | 6 | 10 | 6 | 3 | 3 | 5 | 0 | 1 | 40 / 2 |
| 32 R3 | 4 + 0 | 1 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 5 / 0 |
| **32** | **197 + 12** | **64** | **51** | **37** | **15** | **18** | **16** | **8** | **59** | **201 / 12** |
| 33 R1 | 260 + 128 | 98 | 143 | 38 | 40 | 30 | 18 | 21 | 37 | 301 / 22 |
| 33 R2 | 47 + 12 | 9 | 12 | 11 | 10 | 10 | 1 | 6 | 0 | 48 / 2 |
| 33 R3 | 4 + 0 | 1 | 0 | 2 | 1 | 0 | 0 | 0 | 0 | 5 / 0 |
| **33** | **311 + 140** | **108** | **155** | **51** | **51** | **40** | **19** | **27** | **37** | **354 / 24** |
| 34 R1 | 132 + 69 | 50 | 78 | 15 | 13 | 11 | 12 | 22 | 34 | 144 / 8 |
| 34 R2 | 4 + 0 | 1 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 5 / 1 |
| **34** | **136 + 69** | **51** | **78** | **18** | **13** | **11** | **12** | **22** | **34** | **149 / 9** |
| 35 R1 | 146 + 73 | 52 | 89 | 24 | 11 | 14 | 12 | 17 | 24 | 196 / 12 |
| 35 R2 | 3 + 0 | 1 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 5 / 0 |
| **35** | **149 + 73** | **53** | **89** | **26** | **11** | **14** | **12** | **17** | **24** | **201 / 12** |
| 36 R1 | 159 + 92 | 62 | 108 | 30 | 13 | 16 | 8 | 14 | 30 | 215 / 9 |
| 36 R2 | 5 + 0 | 2 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 9 / 1 |
| **36** | **164 + 92** | **64** | **108** | **33** | **13** | **16** | **8** | **14** | **30** | **224 / 10** |

There were 110, 192, 112, 113 and 138 calls with a look of either kind, 1.47, 2.10, 2.45, 2.18 and 2.33 per active minute, against 1.34, 2.13 and 0.99. The longest waits were 224, 216, 181, 180 and 241 s, with 20, 8, 11, 8 and 4 waits of at least 30 s. Long waits work. Most agents rarely used them.

### Phases

Minutes are active. CLI here means **blocked during logged commands**, other tools include listening, trials, eye checks, gate and release. Boundaries are the first logged voices, first logged prep or rehearsal after lock, first pre-check or workprint, first candidate and end of the last R1 candidate. The voice phase therefore includes scene writing while the takes record. Steps fall where their usage records landed.

**Part 32**

| Phase | Active | Thinking | CLI | Other tools | Steps | Input | Images | CLI runs |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| R1 setup and reading | 1.1 | 1.1 | 0 | 0 | 7 | 0.17M | 0 | |
| R1 voices and take lock | 11.5 | 8.6 | 2.1 | 0.8 | 42 | 3.52M | 3 | 1 voices, 1 approve |
| R1 directing and previews | 5.4 | 3.9 | 0.4 | 1.1 | 23 | 2.82M | 6 | 1 rehearsal, 1 prep |
| R1 pre-checks and workprint | 28.3 | 11.8 | 12.6 | 3.9 | 67 | 11.72M | 11 | 2 pre-checks, 1 rehearsal, 2 workprints, 1 stopped, 3 preps |
| R1 candidates and review | 15.7 | 2.6 | 12.8 | 0.2 | 20 | 4.35M | 9 | 3 candidates, 2 failed, 1 check |
| R1 notes, gate and report | 3.1 | 2.7 | 0 | 0.4 | 15 | 1.86M | 6 | |
| R2 no echo on Gus's voice | 9.1 | 3.3 | 5.0 | 0.7 | 34 | 1.70M | 5 | 1 prep, 1 preview, 1 candidate |
| R3 release | 0.7 | 0.4 | 0 | 0.3 | 5 | 0.34M | 0 | release |

**Part 33**

| Phase | Active | Thinking | CLI | Other tools | Steps | Input | Images | CLI runs |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| R1 setup and reading | 1.1 | 1.1 | 0 | 0 | 8 | 0.21M | 3 | |
| R1 voices and take lock | 15.1 | 13.0 | 1.6 | 0.5 | 71 | 7.36M | 0 | 2 voices, 1 approve |
| R1 directing and previews | 5.1 | 4.7 | 0.2 | 0.2 | 37 | 5.41M | 3 | 3 rehearsals |
| R1 workprint and more directing | 23.5 | 21.0 | 1.7 | 0.8 | 136 | 27.98M | 28 | 1 pre-check, 1 workprint, 1 voices, 1 approve, 3 preps, 1 failed, 5 rehearsals |
| R1 candidates and review | 30.4 | 14.3 | 14.0 | 2.1 | 117 | 12.82M | 41 | 4 candidates, 1 failed, 5 rehearsals, 2 preps, 1 voices, 1 approve |
| R1 notes, gate and report | 3.5 | 2.3 | 0 | 1.2 | 21 | 4.17M | 12 | |
| R2 pistol in both hands | 12.3 | 9.2 | 0.9 | 2.2 | 61 | 9.37M | 21 | 2 rehearsals, 2 preps, 1 candidate |
| R3 release | 0.6 | 0.4 | 0 | 0.2 | 5 | 0.31M | 0 | release |

**Part 34**

| Phase | Active | Thinking | CLI | Other tools | Steps | Input | Images | CLI runs |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| R1 setup and reading | 1.1 | 1.0 | 0 | 0 | 9 | 0.26M | 0 | |
| R1 voices and take lock | 16.3 | 14.4 | 1.5 | 0.4 | 87 | 8.13M | 6 | 3 voices, 1 approve |
| R1 directing and previews | 1.3 | 0.7 | 0.6 | 0 | 7 | 0.85M | 1 | 1 rehearsal |
| R1 workprint and more directing | 13.7 | 8.8 | 3.8 | 1.2 | 60 | 8.64M | 7 | 1 pre-check, 1 workprint, 1 voices, 1 approve, 1 rehearsal |
| R1 candidate and review | 9.2 | 3.3 | 5.9 | 0 | 27 | 4.79M | 21 | 1 candidate, 1 rehearsal |
| R1 notes, gate and report | 2.9 | 2.0 | 0 | 0.9 | 12 | 2.50M | 3 | |
| R2 release | 1.3 | 0.7 | 0 | 0.7 | 5 | 1.08M | 0 | release |

**Part 35**

| Phase | Active | Thinking | CLI | Other tools | Steps | Input | Images | CLI runs |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| R1 setup and reading | 1.1 | 1.1 | 0 | 0 | 8 | 0.22M | 0 | |
| R1 voices and take lock | 15.4 | 10.8 | 4.2 | 0.4 | 78 | 6.74M | 3 | 2 voices, 1 approve |
| R1 directing and previews | 6.7 | 5.1 | 1.2 | 0.4 | 37 | 4.91M | 5 | 5 rehearsals, 1 prep |
| R1 workprint and more directing | 14.2 | 9.1 | 4.8 | 0.4 | 58 | 9.57M | 10 | 1 pre-check, 5 rehearsals, 1 workprint, 1 approve |
| R1 candidate and review | 10.0 | 3.1 | 6.9 | 0 | 21 | 4.09M | 13 | 1 candidate |
| R1 notes, gate and report | 3.0 | 2.5 | 0 | 0.5 | 18 | 3.99M | 7 | |
| R2 release | 1.5 | 0.7 | 0 | 0.8 | 4 | 0.93M | 0 | release |

**Part 36**

| Phase | Active | Thinking | CLI | Other tools | Steps | Input | Images | CLI runs |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| R1 setup and reading | 1.0 | 1.0 | 0 | 0 | 7 | 0.19M | 0 | |
| R1 voices and take lock | 14.1 | 11.9 | 1.9 | 0.4 | 66 | 5.91M | 3 | 2 voices, 1 approve |
| R1 directing and previews | 3.1 | 2.5 | 0.5 | 0.1 | 17 | 2.16M | 2 | 2 rehearsals |
| R1 pre-checks and workprint | 17.7 | 14.9 | 2.7 | 0.1 | 100 | 16.79M | 16 | 2 pre-checks, 2 workprints, 1 stopped, 8 rehearsals |
| R1 candidates and review | 20.5 | 7.3 | 12.4 | 0.8 | 47 | 9.20M | 25 | 2 candidates, 1 rehearsal, 1 prep |
| R1 notes, gate and report | 1.9 | 1.6 | 0 | 0.3 | 16 | 0.68M | 8 | |
| R2 release | 0.8 | 0.6 | 0 | 0.3 | 6 | 0.35M | 0 | release |

First workprint starts were 18.9, 21.7, 19.5, 24.2 and 18.9 min from kickoff, against 12.5, 19.1 and 12.0. First candidates were at 46.3, 44.8, 32.4, 37.5 and 36.0, against 38.1, 30.3 and 19.5. The voice phase alone averaged 14.5 min against 6.5, which accounts for the whole of the later start.

### CLI commands, from each episode's `checks/cli/events.jsonl`

Entries give runs / failed or stopped / summed minutes. Rejoining a job counts as a tool call. The job is counted once. Rows below the total are from nested `RESULT` lines and are outside it.

| Command | Part 32 | Part 33 | Part 34 | Part 35 | Part 36 |
|---|---:|---:|---:|---:|---:|
| `prepare N`, quick pre-check | 2 / 0 / 1.39 | 1 / 0 / 0.31 | 1 / 0 / 0.54 | 1 / 0 / 0.81 | 2 / 0 / 0.98 |
| `prepare N --candidate` | 4 / 2 / 20.00 | 5 / 1 / 20.92 | 1 / 0 / 9.19 | 1 / 0 / 9.99 | 2 / 0 / 17.49 |
| Full `verify` repeated after a pass | 0 | 0 | 0 | 0 | 0 |
| Standalone `check N` | 1 / 0 / 0.79 | 0 | 0 | 0 | 0 |
| `build workprint` | 2 / 1 / 15.87 | 1 / 0 / 8.47 | 1 / 0 / 7.24 | 1 / 0 / 9.58 | 2 / 1 / 11.86 |
| `direct preview` and `rehearse` | 3 / 0 / 2.19 | 15 / 0 / 6.63 | 3 / 0 / 2.39 | 10 / 0 / 4.29 | 11 / 0 / 4.87 |
| `build voices`, `approve`, `prep` | 7 / 0 / 9.41 | 14 / 1 / 15.54 | 6 / 0 / 15.53 | 5 / 0 / 14.71 | 4 / 0 / 11.96 |
| **All logged runs** | **19 / 3 / 49.65** | **36 / 2 / 51.87** | **12 / 0 / 34.89** | **18 / 0 / 39.37** | **21 / 1 / 47.15** |
| `direct trial` | 1 / 1 / 2.07 | 7 / 2 / 5.16 | 1 / 0 / 0.99 | 1 / 1 / 1.85 | 2 / 0 / 2.15 |
| `direct eyes`, new | 3 / 0 / 3.38 | 5 / 1 / 2.50 | 1 / 0 / 1.05 | 0 | 2 / 0 / 1.93 |
| `direct check` | 3 / 3 / 1.04 | 2 / 1 / 0.36 | 1 / 1 / 0.16 | 2 / 0 / 0.40 | 1 / 1 / 0.22 |
| `listen` and `review --listen` | 19 / 0 / 2.76 | 44 / 0 / 11.72 | 16 / 0 / 2.89 | 24 / 0 / 5.26 | 19 / 0 / 4.73 |
| `gate` | 2 / 0 / 0.10 | 2 / 0 / 0.06 | 1 / 0 / 0.52 | 1 / 0 / 0.11 | 2 / 0 / 0.08 |
| `release` delivery | 1 / 0 / 0.24 | 1 / 0 / 0.14 | 1 / 0 / 0.42 | 1 / 0 / 0.36 | 1 / 0 / 0.16 |

Altogether 106 logged runs, 6 failed or stopped, 222.9 min. Last time it was 78, 11 and 70.9. There were also three failed rehearsals in Part 33 and ten refused requests for takes, across all five films, outside the log.

**What repeated inside verification.** Each `verify-*.json` is a group of checks inside a build. “Before” includes a group that stopped early. A full “movie” group reused five results. Durations are the records' own `secs`, which can differ from elapsed time. They are part of CLI time.

| Round | Before / movie groups | Failed groups | Reused steps | Verify s | Video normal + deep s | Models s | Screen s |
|---|---:|---:|---:|---:|---:|---:|---:|
| 32 R1 | 5 / 2 | 2 | 8 | 1,321.1 | 779.0 | 152.2 | 57.5 |
| 32 R2 | 1 / 1 | 0 | 5 | 284.6 | 77.7 | 14.6 | 100.9 |
| 33 R1 | 5 / 3 | 1 | 15 | 1,067.1 | 206.7 | 211.7 | 182.1 |
| 33 R2 | 1 / 1 | 0 | 5 | 143.2 | 17.4 | 13.2 | 28.8 |
| 34 R1 | 2 / 1 | 0 | 5 | 557.2 | 118.8 | 95.8 | 116.3 |
| 35 R1 | 2 / 1 | 0 | 5 | 749.7 | 198.1 | 153.0 | 90.3 |
| 36 R1 | 4 / 2 | 0 | 10 | 1,155.0 | 246.2 | 264.9 | 274.2 |

The 31 records total **5,278 s against 2,082**, 1,056 s per film against 694. No release turn ran another group. The same checks simply took longer. Part 33's model check took 76–105 s beside other films and 13–16 s alone. The movie screen took 82 s against 29–53 s. Part 32's draft spent 483 s in the two video checks. The same two took 74 s when its last R1 copy had the laptop to itself.

## Top time sinks, with evidence

1. **Everything heavy ran at once.** The five kickoffs landed within 34 s, so the films stayed in step. All five recorded voices together, then all five built drafts together, then the full-quality copies overlapped.

   | Film | Speech recorded | First voice job | Seconds per second of speech | Ready, as it happened | Ready if they had taken turns |
   |---|---:|---:|---:|---|---|
   | 32 | 99.2 s | 405 s | 4.1 | 07:46:37 | 07:41:45 |
   | 33 | 111.5 s | 602 s | 5.4 | 07:49:58 | 07:43:52 |
   | 34 | 93.0 s | 710 s | 7.6 | 07:51:51 | 07:45:38 |
   | 35 | 96.3 s | 727 s | 7.6 | 07:52:24 | 07:47:28 |
   | 36 | 96.5 s | 668 s | 6.9 | 07:51:27 | 07:49:18 |

   Alone, Parts 29 and 31 needed 1.14 and 1.13 s per second of speech, which gives the last column. One after another would have taken 566 s in all, less than the 752 s they shared, and every film would have had its takes sooner, by 4.9 min on average. The workspace may use **8 of the laptop's 12 processor threads** (`/sys/fs/cgroup/cpu.max` reads `800000 100000`). Part 33 read the counters at 07:49:10 and Part 35 at 07:50:30. In between the limit was hit in all 798 of 798 windows. The load average was 46, then 62. Three speech recognisers with 28–30 threads each were running. Tools still size themselves from all 12 threads, for example [mesh_checks.py](../engine/mesh_checks.py) line 508. Every take is also recognised twice, at [voicebank.py](../engine/voicebank.py) lines 179–180. Part 33's second pass took between three and four of its ten minutes.

   The later voice jobs were slow for the same reason. Five of them, 81–110 s each and 497 s together, produced 12.7 s of new speech. The rest was measuring 9 to 15 takes again. With nothing else running, Part 33 measured two in 8 s at 08:49.

   Drafts and full-quality copies then took over. They add up to 130.6 film-minutes inside 58.7 minutes on the clock. Three or more ran together for 25.4 of those minutes, and five for 2.4. Last time there was never a third. The [overlap table](#overlap-costs) shows each run.

2. **Two films rebuilt copies that had already passed.** Parts 32, 34 and 35 handed over about 3 min after their first pass. Part 33 took 21.4 and Part 36 took 12.6, together **28 min longer**. The three extra full-quality copies ran from launch to next launch or hand-over for 24.4 min, 94 steps, 13.61M input and 44 images.

   | Film · local start | Seconds | Why it was rebuilt | Was it in the draft? | What changed |
   |---|---:|---|---|---|
   | 33 · 08:42:40 | 198.5 | Gus's hand separates from his cuff for a few frames, traffic too loud, palm lighting | Yes. Visible in the kept draft around frames 968–978, written 08:08, noticed 08:38 | 583 frames in 10 of 22 shots |
   | 33 · 08:50:48 | 192.2 | Marv's thumb tip in three close-ups, “Well?” and “Oh” end abruptly | Not in the ten draft frames I sampled. The two takes had been locked since 07:53 | 1,128 frames in 18 of 22, because his hands moved out in every shot |
   | 36 · 08:28:00 | 465.5 | End of the hoist rope in the window, creak over “we've” | Yes. Visible at draft frame 884, written 08:08, noticed 08:26 | 42 frames in one shot |

   The first look at each draft covered 51 to 91 frames out of about 1,600. The full-quality copies of 33 and 36 were then paged through frame by frame, three times and twice. That is where the flaws were found. All these repairs were improvements. They were found one stage late, one at a time.

3. **Late changes failed after launch.** Part 32 needed 15.7 min, from 08:25:00 to 08:40:40, for a pass that took 4.4 when it came.

   | Film · local start | Seconds | Finding and evidence |
   |---|---:|---|
   | 32 · 08:25:00 | 394.4 | Check 6 of 12, after rendering. `large_changes`, frames 76–80. Motion 27.7 against a limit of 25 in [check.py](../engine/check.py) line 397. The draft had a still camera there. The fast pull-back came later and nobody had watched it move. |
   | 32 · 08:32:18 | 177.8 | Before rendering, `video-deep`. “cannot safely start movie workers (multiple live threads)” from [scene_trials.py](../engine/scene_trials.py) line 94. The same scene passed the check three minutes later, then the third copy. A start-up fault in the tools, not in the film. |
   | 33 · 08:23:36 | 208.7 | Before rendering, the film's own check. Fingers 4.5 mm inside the phone against 2.0 allowed, worst at frame 808. The trials had tested 19–27 chosen frames and missed it. It took 4.9 min to relaunch. |

   The logs are `prepare-20261225T142501Z.log`, `...T143218Z.log` and `...T142336Z.log` under each archive's `checks/cli/`.

4. **Asking too early, and collecting late.** Pure looks fall into three groups.

   | Pure looks | 29–31 | 32–36 | Input of the next step, 32–36 |
   |---|---:|---:|---:|
   | Job still running when the look returned | 32 | **236** | 31.4M |
   | Result had already arrived | 51 | **147** | 22.4M |
   | Look waited until the result came | 94 | 98 | 15.4M |

   Of the 236, 191 had waited under 5 s. The usual pattern is a cell started with `yield_time_ms` of 1 to 100, so the command goes to the background at once, then `wait` with `yield_time_ms: 1000`. Parts 33 to 36 made 109, 47, 39 and 69 such one-second waits, Part 32 made one. The 147 late collections followed 15.1 min of thinking, an upper limit on how long finished results sat unread. The instruction printed by [fork.py](../../tools/corner/cornerctl/commands/fork.py) line 104, “Let short calls finish. For builds, give the calling tool 240 s or do independent work and rejoin once”, was in place and did not change the habit.

5. **More steps, and slower ones.** First reviews averaged 248 steps against 197, and 36 of the 51 extra were pure looks. Thinking per step rose from 7.9 to 9.1 s. Short answers of under 120 tokens took a median 4.2 s with no job running anywhere, 4.7 with one, 5.9 with two and 6.1–6.7 with three to five. Holding output size and context fixed, each extra running job goes with 0.39 s per step, about **37 min of thinking across the batch**. That is an association. A busy laptop slows the agent program too, but the service may also have been slower at that hour.

6. **Compaction and recovery.** Four compactions took 6.0 min. They ended at 08:42:47, 08:26:31, 10:02:01 and 08:34:45. Afterwards the agents reopened the brief, contract or skill file. Parts 34 and 35 finished without one, at 213k and 230k of context.

7. **Smaller delays.** `build voices` returns after four minutes with `RESULT ok … state=running`, so commands chained after it ran too early. Most of the ten refused takes requests came from that or from not waiting. `direct check` failed six times on names, timing words and changed files. `direct trial` stopped on “supply craft.landmarks” in both 32 and 33. Both stopped drafts were launched before the pictures from the rehearsal had come back, and cost 198.5 s. All twelve turns began by looking for the Goose functions that the injected note mentions and Codex does not have.

### Per film, the biggest sinks

**Part 32, 74.8 min.** Mostly waiting. It was blocked for 34.4 min in R1, the only film where waiting exceeded thinking. The draft took 858 s, more than half of it in two video checks. The candidate stage needed three attempts. It polled least and used the second lowest input, 26.5M.

**Part 33, 91.6 min.** 28% of the batch's active time, 36% of its input and 47% of Goose's estimate. 155 pure looks, four full-quality copies in R1, 108 images, 44 listening commands with 252 questions, 51 probes. Its pose note alone used 9.37M input.

**Part 34, 45.8 min.** The fastest, in spite of having the most shots and the longest running time. Draft and full-quality copy both passed first time. The biggest single block is the 16.3 min voice phase, with 13.7 min of voice jobs inside it.

**Part 35, 52.0 min.** The same clean path. The slowest voice job, 727 s, and the slowest full-quality copy, 599 s. Both were caused by overlap.

**Part 36, 59.1 min.** 108 pure looks took 15.52M, 44% of its input. A second full-quality copy of 465.5 s for a flaw in 42 frames.

## Top token sinks, with evidence

There were **1,359 steps × 136,892 mean input = 186.04M input**, of which 184.28M was cached. An extra poll can be expensive even if its answer is one line. An early, long answer can be expensive even if the agent never opens that file again. These are two views of the same input and must not be added.

**What each step was reacting to**

| Trigger | Part 32 | Part 33 | Part 34 | Part 35 | Part 36 |
|---|---:|---:|---:|---:|---:|
| A look at a running command, nothing else | 7.30M · 28% | 24.67M · 36% | 10.53M · 40% | 11.56M · 38% | 15.52M · 44% |
| A file read | 6.93M · 26% | 14.40M · 21% | 5.70M · 22% | 6.49M · 21% | 7.41M · 21% |
| A Corner command result | 4.57M · 17% | 8.20M · 12% | 2.46M · 9% | 3.93M · 13% | 4.56M · 13% |
| An ad hoc probe | 2.15M · 8% | 8.54M · 13% | 1.48M · 6% | 1.69M · 6% | 2.18M · 6% |
| Frames viewed | 2.68M · 10% | 4.65M · 7% | 1.81M · 7% | 2.55M · 8% | 2.22M · 6% |
| A listening answer | 1.96M · 7% | 2.31M · 3% | 1.43M · 5% | 1.64M · 5% | 1.37M · 4% |
| Edits, other, your message or a fresh summary | 0.87M | 4.85M | 2.83M | 2.60M | 2.00M |

Another 8.28M, 5.94M, 3.74M, 3.25M and 4.30M followed work carrying a look. Removing the look alone would generally save no step there. Of the 481 pure looks, 195 came while the film had no voice job, draft or candidate of its own running. Those took 32.3M. Mostly they collected short commands that had been sent to the background.

**What filled the conversation.** Each tool result's estimated added tokens multiplied by how many times they were carried through to the next compaction or end of thread. Earlier columns come from the previous audit. This estimate leaves out the starting context, summaries, user messages and the agent's own output.

| Content | Part 32 | Part 33 | Part 34 | Part 35 | Part 36 | Part 29 | Part 30 | Part 31 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| File reads, guides and code | 13.79M · 71% | 31.00M · 59% | 14.28M · 74% | 16.33M · 70% | 18.81M · 72% | 13.60M | 15.96M | 11.74M |
| Images and text returned with them | 2.11M · 11% | 13.84M · 27% | 2.33M · 12% | 2.92M · 13% | 3.69M · 14% | 3.99M | 5.53M | 5.70M |
| Probe output | 0.29M | 2.38M | 0.94M | 0.84M | 0.40M | 0.93M | 1.05M | 0.62M |
| Corner command output | 1.19M | 1.58M | 0.56M | 1.34M | 1.33M | 4.36M | 1.77M | 2.15M |
| Output of looks at running commands | 0.49M | 2.74M | 1.01M | 1.25M | 1.74M | 1.13M | 0.91M | 0.87M |
| Listening, edits, other | 1.64M | 0.64M | 0.23M | 0.63M | 0.19M | 0.49M | 0.24M | 0.47M |
| **Total carried** | **19.52M** | **52.18M** | **19.35M** | **23.32M** | **26.15M** | **24.49M** | **25.46M** | **21.55M** |
| Tokens added once | 234,763 | 426,994 | 166,296 | 183,301 | 226,396 | 225,123 | 323,595 | 340,271 |
| Added per active minute | 3,138 | 4,660 | 3,631 | 3,528 | 3,829 | 4,257 | 6,823 | 6,367 |

* **Early reading still dominates.** Reads among the first 20 steps alone account for 8.73M, 16.32M, 9.24M, 8.86M and 11.51M carried, 54.7M or 29% of all input. Per film that is 10.9M against 8.6M. Before their first draft all five opened the same thirteen guide sections. The guide is not the bulk of it, 33–48k characters per film. Engine and project source came to 147–244k characters and earlier films to 18–79k. The five agents between them opened [business.py](../engine/business.py) in 35 commands, [directions.py](../engine/directions.py) in 23, [acting.py](../engine/acting.py) in 18, `model.py` in 17 and `hands.py` in 17. They were looking up which helpers exist and what to pass them.
* **Context at the first voice job** was 34–40k. By the end of that job it was 96–117k, against 58–99k, because the longer voices ran, the more the agents read and checked. They made 28, 56, 58, 62 and 52 steps while the voices ran, 21.7M input, against 10, 13 and 9 steps and 2.2M. By the first workprint the context was 126–162k.
* **Pictures.** With fewer than 400 text characters alongside, median added tokens per image were 1,159, 1,631, 1,155, 1,224 and 1,262, about the same as before except in Part 33. Images per film fell from 76 to 56. Part 33 viewed 108, and they were still in the conversation when its note arrived.
* **The return after your review was cheap except once.** The first inputs after the gap were 28,438, 208,977, 213,469, 230,774 and 55,513 tokens. Four were almost entirely cached after 66 to 91 min. Part 33, with the shortest gap, 56 min, had only 9,728 cached and paid for 199,249. The records do not say why. Its pose note then ran 36 steps between 209k and 245k, compacted, and finished in 25 more. Part 32's note came right after a compaction and started from 28k.
* **Releases carry the whole film.** Parts 34 and 35 released from 213k and 231k, 1.08M and 0.93M input for four or five steps. The other three released from 55–66k for 0.31–0.35M.
* **Output.** 272,666 tokens including 46,858 reasoning. There were 28, 31, 15, 17 and 21 messages to the owner. They were a small share.
* **Listener usage is separate.** Its summaries report 19,908, 107,238, 22,676, 24,087 and 26,186 tokens, 200,095 combined against 79,784. Part 33 asked 252 of the 410 questions. Its pose note reused 76 answers and asked nothing.
* **Goose's dollar figure jumps.** The ledger reproduces exactly as $8 per million uncached input plus $40 per million output, with cached input free. Once a round passes a threshold somewhere between 258k and 282k uncached, the whole round is priced at double. Part 33 R1 and R2 and Part 36 R1 crossed it, which added $10.68 of the $35.06. At the single rate the batch is $24.38, $4.88 a film against $6.03. These are estimates, not bills.

## The virtual film crew

*Added later on Dec 25 with `corner metrics --audit 32-36`. [How this was measured](#how-the-film-crew-was-measured) is at the end of the section.*

Corner should let an agent direct, and take the technical filmmaking off its hands. Custom code is no fault in itself. A new place, prop or joke may well need some, and less code never makes up for a weaker film.

**The film crew now handles timing, looks and moods. Hands, sound and the stage are still programmed film by film, and much of the work on hands wasn't needed.**

* **Timing.** 109 of 114 shots start on a word or another cue, against 51 of 82 in Parts 29–31 and 4 of 84 in Parts 26–28. The other five are the opening shots. The same goes for 221 of 254 cues, against 82 of 119 and 2 of 90. Agents have almost stopped counting frames.
* **Acting.** Looks and moods make up 187 of the 254 cues. Hands, props and walks make up 19, twelve in Part 32 and seven in Part 35. Parts 33, 34 and 36 have none, although their people hold a phone, a pistol, a folder, a couch and a carton.
* **Code.** Each film needed 497 lines of its own, against 732. Most of that fall is copying that stopped. The last batch took 27% of its lines word for word from earlier films and this one took none. New code fell only from 536 lines to 497. Scenery grew from 167 to 209 lines for five new places, and everything else fell from 369 to 288.
* **Effort.** Programming took 32% of what the agents wrote, against 42% and 45%, and 8.2 of 64.7 active minutes. So less code alone won't make films much faster. Avoiding the trials, failed copies and repairs around it will.
* **The clearest waste.** Three films programmed every hold by hand, although the engine has grips and poses for them. I tried Part 33's two holds again as cues and both work. In production the pistol pose took 5.5 minutes and 6.9M input to fit, and the phone hold failed a full-quality copy.

### What was said in cues, and what was left to the film

**Said in cues.** Counted from each film's saved cues and voices.

| Said in cues | Part 32 | Part 33 | Part 34 | Part 35 | Part 36 |
|---|---:|---:|---:|---:|---:|
| Shots / starting at a named moment | 18 / 17 | 22 / 21 | 31 / 30 | 20 / 19 | 23 / 22 |
| Cameras fixed / built-in move / own code | 14 / 2 / 2 | 19 / 3 / 0 | 28 / 3 / 0 | 19 / 1 / 0 | 19 / 4 / 0 |
| Cues / at a named moment | 53 / 46 | 71 / 55 | 62 / 58 | 41 / 37 | 27 / 25 |
| Kinds of cue | look 19, feel 14, hand 7, move 3, walk 2, turn 2, lean 2, blink 2, nod 2 | look 33, feel 25, blink 9, nod 3, turn 1 | feel 25, look 19, lean 9, nod 5, blink 3, almost 1 | look 23, feel 11, move 6, hand 1 | look 13, nod 5, feel 5, expression 2, lean 2 |
| Cues with settings of their own | 42 | 69 | 61 | 41 | 25 |
| Actors / placed by the engine / with idle life | 6 / 6 / 4 | 5 / 5 / 5 | 2 / 2 / 2 | 2 / 2 / 2 | 8 / 2 / 2 |
| Named moments, marks, surfaces, props | moments 3, props 3 | moments 2 | moments 1, marks 4, surfaces 1 | moments 4, surfaces 1, props 1 | moments 1, marks 3 |
| Lines / takes tried | 16 / 36 | 21 / 52 | 23 / 59 | 26 / 60 | 19 / 43 |
| Engine and kit modules its code uses | art, directions, look, model, sound, street_life | directions, marv_pistol, mesh_checks, model, sound | business, directions, look, model, sound | business, directions, look, model, sound | directions, footsteps, model, sound |

Agents pick from the engine's lists and adjust numbers in the cue. 72 of 107 looks name a manner, against 16 of 30 last time. 69 of 80 moods are named, all but the eleven in Part 35, which typed values for the face instead. 15 of the 17 people Corner placed have idle life. In the eight films since Part 29 nobody has named a manner, mood, grip or pose of their own in `cues.json`, which is how a film could keep its own style without code.

**Left to the film.** Counted lines in the functions through which a film can do more than the engine does by itself.

| Counted lines in the engine's hooks | Part 32 | Part 33 | Part 34 | Part 35 | Part 36 |
|---|---:|---:|---:|---:|---:|
| Movement and pose | 19 (base) | 35 (base, pose) | 36 (pose) | 15 (pose) | 42 (base, pose) |
| Contact and things in hands | 0 | 26 (crossings) | 4 (details) | 0 | 5 (floor) |
| Costume and cast | 62 (paint, cast, dress) | 56 (paint, cast, dress, fit) | 0 | 0 | 38 (paint, cast, dress) |
| Camera | 13 (camera) | 0 | 0 | 0 | 0 |
| Stage, light and drawing | 41 (inputs, stage, prepare, draw) | 37 (inputs, stage, prepare, draw) | 24 (inputs, stage, prepare, draw) | 17 (stage, prepare, draw) | 36 (inputs, stage, prepare, draw) |
| Sound | 49 (levels, design) | 57 (repair, levels, design) | 50 (levels, reflection, design) | 53 (repair, levels, reflection, design) | 45 (reflection, design) |
| Own checks | 17 (check) | 72 (check_eyes, check, review) | 19 (check) | 41 (check) | 30 (check) |

**Own code.** Lines are counted. What they are for is an estimate.

| Own code, counted lines | Part 32 | Part 33 | Part 34 | Part 35 | Part 36 |
|---|---:|---:|---:|---:|---:|
| Files / physical lines | 7 / 642 | 8 / 722 | 4 / 451 | 3 / 330 | 5 / 626 |
| **Counted lines, Python + shader files** | **557 + 34** | **581 + 63** | **398 + 0** | **282 + 0** | **568 + 0** |
| Estimate: scenery and props | 332 | 240 | 182 | 79 | 210 |
| Estimate: costume and cast | 26 | 30 | 0 | 0 | 29 |
| Estimate: light and shaders | 34 | 63 | 31 | 41 | 49 |
| Estimate: movement | 31 | 19 | 18 | 16 | 89 |
| Estimate: acting | 23 | 0 | 0 | 0 | 0 |
| Estimate: handling | 0 | 70 | 36 | 15 | 46 |
| Estimate: camera | 13 | 0 | 0 | 0 | 0 |
| Estimate: sound | 57 | 50 | 56 | 52 | 52 |
| Estimate: stage setup | 54 | 57 | 47 | 29 | 51 |
| Estimate: checks | 21 | 115 | 28 | 50 | 42 |

**Writing code.** These calls also contain planning, looking and testing, so their share says how much of the work programming touched, not what it cost.

| Writing code | Part 32 | Part 33 | Part 34 | Part 35 | Part 36 |
|---|---:|---:|---:|---:|---:|
| Calls that changed film code + other calls with Python | 10 + 20 | 19 + 38 | 5 + 7 | 10 + 14 | 7 + 14 |
| **Their output tokens, share of all output** | **20,914 · 38%** | **32,627 · 37%** | **8,176 · 22%** | **11,961 · 31%** | **13,989 · 27%** |
| In round one | 19,506 of 48,956 | 27,292 of 74,214 | 8,176 of 37,310 | 11,961 of 37,364 | 13,989 of 51,688 |
| Minutes before those calls | 9.2 | 15.5 | 3.8 | 5.8 | 6.5 |
| Calls that changed only the script, cues or voices, output | 4 · 2,032 | 5 · 2,136 | 5 · 2,426 | 3 · 1,700 | 3 · 1,656 |

### Against Parts 26 to 31

Hands, looks, props and walks could be said in cues from Part 29 on. Rows are per film unless they give a count.

| | 26–28 | 29–31 | 32–36 |
|---|---:|---:|---:|
| Films | 3 | 3 | 5 |
| Own code, lines | 821 | 732 | 497 |
| Of it copied word for word from an earlier film | 49 · 6% | 196 · 27% | 0 |
| **Genuinely new code, lines** | **772** | **536** | **497** |
| New scenery and props / everything else new, estimate | 156 / 616 | 167 / 369 | 209 / 288 |
| Lines an earlier film also has if numbers are ignored | 18% | 37% | 18% |
| Programming calls | 79 | 35 | 29 |
| **Programming output, tokens and share of all output** | **50,613 · 45%** | **23,599 · 42%** | **17,533 · 32%** |
| Its share in round one alone | 53% | 45% | 32% |
| Minutes before those calls, share of active time | 21.2 · 25% | 9.6 · 19% | 8.2 · 13% |
| **Shots starting at a named moment, count** | 4 of 84 | 51 of 82 | **109 of 114** |
| **Cues at a named moment, count** | 2 of 90 | 82 of 119 | **221 of 254** |
| Looks and moods among the cues, count | not possible yet | 86 · 72% | 187 · 74% |
| Hand, prop and walk cues, count | not possible yet | 6 | 19 |
| Shots with a fixed camera / built-in move / own camera code, count | 66 / 10 / 8 | 71 / 9 / 2 | 99 / 13 / 2 |

The agents repeated the same jobs, not the same text. With numbers ignored, 6% of the lines inside functions closely follow a function from an earlier film, against 33% last time, and most of those set up the stage. That is why [the table of repeated work](#the-same-jobs-built-again) goes by job.

**Where the programming went.** An estimate, share of programming output and minutes per film.

| Kind of work | 26–28 | 29–31 | 32–36 |
|---|---:|---:|---:|
| Measuring and trying things out | 40% · 9.7 | 37% · 3.9 | 27% · 2.6 |
| Scenery and props | 11% · 2.0 | 19% · 1.6 | 26% · 1.8 |
| Cues written in the same call | 9% · 1.7 | 6% · 0.5 | 12% · 0.9 |
| Sound | 4% · 0.9 | 6% · 0.6 | 7% · 0.5 |
| The film's own checks | 9% · 1.7 | 6% · 0.6 | 6% · 0.5 |
| Hands and what they hold | 5% · 0.9 | 6% · 0.5 | 6% · 0.5 |
| Light | 3% · 0.6 | 8% · 0.7 | 4% · 0.3 |
| Movement | 11% · 2.0 | 4% · 0.3 | 4% · 0.3 |
| Stage set-up | 3% · 0.6 | 5% · 0.4 | 4% · 0.3 |
| Costume and cast | 2% · 0.4 | 3% · 0.3 | 3% · 0.2 |
| Voices, camera, film card and the rest | 3% · 0.6 | 2% · 0.2 | 3% · 0.3 |

Movement is the clearest gain. It cost two minutes and 11% per film before cues existed and 0.3 minutes since. The largest share still goes into private scripts that try something out and are thrown away.

### The same jobs, built again

| Job | Who built it for themselves | What Corner has | Verdict |
|---|---|---|---|
| Hands that hold, carry, push or rise | 33, 34 and 36 for every hand, 29 and 30 before them. 167 lines this time with Part 35's finger | `hand` and `move` cues with [14 grips and 6 poses](../engine/business.py#L33), and [four films rebuilt with them](../../test/virtual_crew/README.md) | **In the engine and needlessly rebuilt.** Proven for Part 33, likely for 36, open for 34 |
| Comparing versions of a pose, grip or camera angle before choosing | 5 of 5. 42 private scripts, 15,092 output tokens, 8 min of thinking | `rehearse` compares camera angles. It shows only one version of a pose, and only once the takes are locked | **Missing from the engine** |
| Room tone, knocks, cloth, paper, passing traffic | 10 of 11 since Part 26, 267 lines this time. Part 27 cut its own from the sound of Parts 20, 23 and 25 | Filters, levels and mixing, footsteps, the pistol shot | **Missing from the engine.** Choosing, placing and balancing sounds is the film's own |
| Setting up the stage and the layers of a frame | 11 of 11, 238 lines this time | An example in the guide | **Missing from the engine** as a default |
| Soft shadows where one thing rests on another | 8 of 11. On floors and stairs in 27, 29, 31, 33 and 36, on desks, tables and seats in 29, 30, 31, 33, 34 and 35 | A sample in Part 18 | **Missing from the engine** |
| A camera move that takes up only part of a shot | 4 of 11, Parts 28, 29, 30 and 32. Only Part 32 timed its two to words. Part 26's five were shots of the moving car | [Moves that last the whole shot](../engine/directions.py#L330) | **Missing from the engine** |
| Getting up or sitting down in view | 29, 32 and 33, three of the eight films since Part 29 | `place`, which switches at once, for a cut | **Missing from the engine** |
| Hair, clothes and headwear for extras | 27, 28, 32, 33 and 36. The last three made hats, caps, helmets or dark glasses | One formal outfit to recolour | **Missing from the engine.** The design is the film's own |
| Words and numbers on props | 26, 29, 30, 31 and 36 | Subtitles and the two shirts | **Missing from the engine,** small |
| A shorter pause inside a take | 21, 25, 26 and 35 | [`sound.rest_edits`](../engine/sound.py#L79), in no guide, last used in Part 16 | **In the engine but hard to find** |
| The curve for a soft start and stop | 7 of 11 typed the formula, 32, 33 and 35 this time | `motion.ease`, `model.ease`, `hands.smooth` | **Needlessly rebuilt** in 32 and 33, **hard to find** in 35. Three lines each |
| Feet on stairs while carrying | 36, and 23 before it | Walks on level ground | **Missing,** but rare. Wait for a third film |

### Would cues have done it?

I loaded Parts 33, 34 and 36 from the archive in a private folder, with the engine as it was that morning. Unchanged, all three gave the released acting exactly. Then I swapped the hand code for cues and measured poses and contacts. Nothing was drawn.

| Hold | As cues | Result |
|---|---|---|
| 33, the pistol in both hands beside her head | 2 cues and 1 prop, with the numbers [Gus has in the rebuilt Part 27](../../test/virtual_crew/part27/cues.json#L70) | Passes the engine's contact check on all 38 frames. The barrel stands upright, clear of both heads. Her wrists sit about 45 pixels higher than in the release |
| 33, the phone at Gus's ear | 1 cue and 1 prop, from [the same film](../../test/virtual_crew/part27/cues.json#L112) | Fingers, ear and head are clean on 156 sampled frames. The phone touches his shirt, 4.4 mm deep. The released one does too, 4.8 mm, where no check looks |
| 36, six people carrying the couch | 12 cues on one prop, while the film's own code moves the people | All twelve hands arrive. Eight are clean. The four at the corners run into the couch's legs, up to 25 mm, and need to move a few centimetres |
| 34, the folder, the pad and the oath | 5 cues and 2 props, a first draft | All hands arrive and the raised palm faces Gus. The folder still cuts through his clothes and the pad through his fingers, which the released film avoids. It needs tuning I didn't do |

**What it cost to do without.**

* **Part 33's pistol note.** Fitting [the pose](../../archive/corner/part33/staging.py#L30) took 29 of the note's 61 steps, 5.5 of its 12.3 minutes and 6.9M of its 9.4M input.
* **Part 33's first full-quality copy.** It failed because hand-set fingers went 4.5 mm into the phone, 4.9 minutes. A hand moved by a cue is kept on the surface of what it holds.
* **Checks of their own.** The standard contact check follows only hands moved by cues. A film that programs its hands has to check them itself. Part 33 needed 26 lines just to keep fingers out of the phone and the pistol.

Cues aren't free either. Part 32 pressed its button and held its program with cues, and both needed contact repairs before the first full-quality copy. Part 34 programmed every hand and was approved without a note.

### Why they went unused

* **They saw names, not examples.** All five listed the actions between 07:40 and 07:43. The list has `handset`, `pistol`, `brace` and `under` in it, but doesn't show that two cues make a two-handed pistol pose. The audit guide counts that as needlessly rebuilt, because the agents knew the names. What none of them had seen was an example.
* **The briefs stopped pointing to one.** The briefs of Parts 29, 30 and 31 each named the cue file of a rebuilt film for one action, and each agent opened it. Two of the three then used cues for that action, the walk through the door in Part 29 and the schedule pushed across the desk in Part 31. The references in the briefs of Parts 32–36 are about how Marv delivers a rhyme. None names a hold or a prop.
* **Nobody opened the list of places to copy from.** All five looked up the guide one heading at a time. [That list](../DIRECTING.md#places-to-copy-from) mentions the rebuilt films in its last lines. Five of the six agents before them had read it, because they read the guide straight through. This may be a side effect of advice in earlier audits to trim the first reads.
* **Searching doesn't help.** `corner help` doesn't look into the rebuilt films. “phone ear”, “two hands pistol”, “hand over a box” and “open a folder” still find no example of the hold.
* **They looked at the newest film and the engine's source instead.** Four of the five opened Part 31's scene, which has only two hand cues. For your note, Part 33's agent opened the released Part 27, not the rebuilt one.
* **The guide leaves a gap.** It doesn't say that hand cues also work on people whom the film moves with its own code. Part 36 needed that for its six carriers.
* **An example alone doesn't settle it.** Part 30's agent had two of the rebuilt films open and still programmed the folder, the wallet and the pistol salute. Parts 32 and 35 used hand cues without any example. No agent said why it chose code. It may be habit, or cues may give too little control over a hand that has to read well on a phone.

### Small helpers and large pieces

**Helpers more than one film wrote for itself,** since Part 26, matched by the calls they wrap. Verdicts are mine.

| Helper | Films | Lines in all | What makes them the same | Engine function of that name | Verdict |
|---|---:|---:|---|---|---|
| `axis`, `clock`, `span`, `time`, `timebase` | 26, 29, 31, 32, 33, 35, 36 | 14 | `np.arange` | — | Missing from the engine, part of a sound kit |
| `bed`, `brush`, `hit`, `place`, `spot` | 26, 31, 32, 33, 36 | 14 | `session.add` | `acting.place`, `footwork.place`, `footwork.spot`, `pistol_aim.place`, `players.brush`, `street.place`, `street_life.place`, `subtitles.place` | Right to be the film's own. One line that adds a sound |
| `air`, `noise` | 31, 32, 33, 35 | 8 | `rng.normal, sound.filt` | `texel_tex.noise`, `textures.noise` | Missing from the engine, part of a sound kit |
| `ease` | 28, 32, 35 | 9 | same name | `model.ease`, `motion.ease` | In the engine. Needlessly rebuilt in 32, hard to find in 35 |
| `brush`, `wave` | 26, 32 | 6 | `np.sin` | `players.brush` | A chance match, a rustle and a tone. A sound kit would cover both |
| `contact` | 26, 36 | 46 | same name | — | Same name, two jobs. Part 26 came before hand cues. Part 36's check comes free once the hold is a cue |
| `gun`, `sidearm` | 31, 33 | 6 | `marv_pistol.draw` | — | Right to be the film's own. One line around the ready-made pistol |
| `hawk`, `knock` | 26, 32 | 7 | `np.exp` | — | A chance match, the shape of a nose and a knock |

**The largest new pieces that are not scenery.**

| Piece | New lines | Where | Estimated purpose | Verdict |
|---|---:|---|---|---|
| `design` | 214 | Part 32 [47](../../archive/corner/part32/mix.py#L14) · Part 33 [41](../../archive/corner/part33/mix.py#L13) · Part 34 [45](../../archive/corner/part34/mix.py#L19) · Part 35 [40](../../archive/corner/part35/mix.py#L21) · Part 36 [41](../../archive/corner/part36/mix.py#L16) | sound | Its sources of sound are missing from the engine, the mix is the film's own |
| `check` | 151 | Part 32 [17](../../archive/corner/part32/craft.py#L6) · Part 33 [44](../../archive/corner/part33/craft.py#L36) · Part 34 [19](../../archive/corner/part34/craft.py#L12) · Part 35 [41](../../archive/corner/part35/craft.py#L14) · Part 36 [30](../../archive/corner/part36/craft.py#L15) | checks | Right to be the film's own. The part about hands goes away once holds are cues |
| `pose` | 118 | Part 33 [30](../../archive/corner/part33/staging.py#L86) · Part 34 [36](../../archive/corner/part34/staging.py#L288) · Part 35 [15](../../archive/corner/part35/staging.py#L166) · Part 36 [37](../../archive/corner/part36/staging.py#L300) | handling | In the engine and needlessly rebuilt in 33 and probably 36, open in 34. The film's own in 35, a finger on the glass |
| `PAINT` | 80 | Part 34 [31](../../archive/corner/part34/staging.py#L16) · Part 36 [49](../../archive/corner/part36/staging.py#L15) | light and shaders | The film's own light. The soft shadows in it are missing from the engine |
| `prepare` | 80 | Part 32 [18](../../archive/corner/part32/staging.py#L52) · Part 33 [23](../../archive/corner/part33/staging.py#L128) · Part 34 [13](../../archive/corner/part34/staging.py#L336) · Part 35 [7](../../archive/corner/part35/staging.py#L191) · Part 36 [19](../../archive/corner/part36/staging.py#L339) | stage setup | Missing from the engine as a default |
| `morning.glsl` | 63 | Part 33 [63](../../archive/corner/part33/morning.glsl#L1) | light and shaders | The film's own light. The soft shadows in it are missing from the engine |
| `stage` | 48 | Part 32 [16](../../archive/corner/part32/staging.py#L34) · Part 33 [9](../../archive/corner/part33/staging.py#L118) · Part 34 [7](../../archive/corner/part34/staging.py#L327) · Part 35 [7](../../archive/corner/part35/staging.py#L183) · Part 36 [9](../../archive/corner/part36/staging.py#L279) | stage setup | Missing from the engine as a default |
| `LIGHT` | 41 | Part 35 [41](../../archive/corner/part35/staging.py#L14) | light and shaders | The film's own light. The soft shadows in it are missing from the engine |

### Rightly the films' own

The chapel, the van and the street of Part 32. The kitchen and the sunroom of Part 33. Part 34's polygraph with its two lights, the cuff and its wire. Part 35's café and the pictures on the phone. Part 36's stairwell, couch, piano and hoist. So are the moustache stroke that stops halfway, the finger that swipes back, the woman in the balaclava, Gus's lazy wave, and the moment each sound lands. The five places and their props alone are 1,043 of the 2,483 lines. None of this should be standardized to save code.

### How the film crew was measured

* **Counted.** Lines, copies, cues, calls and tokens. [Own code](../AUDITING.md#what-the-numbers-mean) leaves out blank lines, whole-line comments and starter files a film never changed. Copied means at least five lines in a row that an earlier film since Part 19 has word for word. A programming call is a finished change to film code, or another call that imports something in Python, the definition used since [the filmmaking audit](FILMMAKING-AUDIT-19-28.md).
* **Estimated.** What a line is for, by a rule that agreed with hand labels on 95% of them. Where the programming went, by matching what was written to the finished film. A call that edits code stored as text can land under trying things out. The 42 private scripts are calls that used Corner's pose, contact, lens or scene modules and left nothing in the film.
* **Minutes** are the thinking before those calls. Waiting for them to run isn't included.
* **Verdicts are judgments.** The trials cover poses and contacts, not how the shot looks. Nothing was tried for sound, light or cameras.
* **Five films with five new places.** A film with more action needs more of everything. The number of cues or lines says nothing about how good a film is.

## Differences across Parts 32 to 36

**What was the same.** Same model, effort, shared tooling, 30 fps and 720 × 1280 delivery. Each had an owner-approved script and a brief of 7.0–8.4 KB, a draft that passed its checks and a clean release. Each review handoff ended with the correct film and SHA. All five were heavily overlapped until about 08:36.

**What differed, and why.**

| | Part 32 | Part 33 | Part 34 | Part 35 | Part 36 | Why it matters |
|---|---|---|---|---|---|---|
| Film | 18 shots, 16 lines, 54.633 s | 22 shots, 21 lines, 50.733 s | 31 shots, 23 lines, 56.233 s | 20 shots, 26 lines, 52.200 s | 23 shots, 19 lines, 52.900 s | The longest, with the most cuts, was quickest to first review |
| New scene code, lines, **corrected** | 591 | 644 | 398 | 282 | 568 | The two shortest were the two fastest. First published as 744, 797, 551, 437 and 721, see [discrepancy 9](#discrepancies-found-while-checking) |
| First review | 65.1 min | 78.7 min | 44.5 min | 50.5 min | 58.3 min | Clean drafts and one copy, 44–51 min even under load |
| First workprint | Stopped, second passed | First passed | First passed | First passed | Stopped, second passed | None failed its checks |
| Candidates in R1 | 1 of 3 passed | 3 of 4 passed | 1 of 1 | 1 of 1 | 2 of 2 passed | 33 and 36 replaced copies that had passed |
| Owner notes after R1 | Echo on Gus's voice | Two-handed pistol pose | None | None | None | 9.1 and 12.3 min |
| Looks, alone and carried | 51 and 59 | 155 and 37 | 78 and 34 | 89 and 24 | 108 and 30 | Part 32 made 12 waits, the others 69–140 |
| Images / listening commands | 40 / 19 | 108 / 44 | 38 / 16 | 38 / 24 | 54 / 19 | |
| Totals | 74.8 min, 213 steps, 26.47M | 91.6 min, 456 steps, 67.61M | 45.8 min, 207 steps, 26.25M | 52.0 min, 224 steps, 30.45M | 59.1 min, 259 steps, 35.26M | Part 33 alone used as much input as 34 and 36 together with room to spare |

## Against Parts 29 to 31

### Did the fixes save time?

**Yes, on failures and notes. More was lost to overlap, polling and late rebuilds.** The batches have three and five films, so the last column is per film.

| Measure | 29–31, three films | 32–36, five films | Per film |
|---|---:|---:|---|
| Active min | 153.76 | 323.33 | 51.3 → 64.7, +26% |
| Thinking / blocked min | 92.97 / 60.79 | 203.20 / 120.19 | 31.0 → 40.6 / 20.3 → 24.0 |
| R1 min | 132.95 | 297.08 | 44.3 → 59.4, +34% |
| R1 steps / input / output | 591 / 81.26M / 142,614 | 1,239 / 171.97M / 249,532 | 197 → 248 / 27.1 → 34.4M / 47.5k → 49.9k |
| Kickoff to first draft / first candidate, mean min | 14.5 / 29.3 | 20.6 / 39.4 | +6.1 / +10.1 |
| Voices, lock and prep, run min | 8.06 | 67.14 | 2.7 → 13.4 |
| Workprint min, failed or stopped | 23.26, 12.72 | 53.02, 3.31 | 7.8 → 10.6, 4.2 → 0.7 |
| Candidate min, failed | 27.41, 8.45 | 77.59, 13.01 | 9.1 → 15.5, 2.8 → 2.6 |
| Candidates failed / after rendering | 3 of 9 / 3 | 3 of 13 / 1 | |
| Previews and rehearsals, min | 7.32 | 20.37 | 2.4 → 4.1 |
| Creative / style notes, min | 2 / 18.37 | 2 / 21.37 | 6.1 → 4.3 |
| Release min / input | 2.44 / 2.54M | 4.88 / 3.00M | 0.8 → 1.0 / 0.85 → 0.60M |
| Steps / tool calls | 709 / 698 | 1,359 / 1,343 | 236 → 272 / 233 → 269 |
| Input / cached | 93.93M / 92.44M | 186.04M / 184.28M | 31.3 → 37.2M, +19% |
| Uncached input | 1,491,674 | 1,758,999 | 497k → 352k, −29% |
| Output / reasoning within it | 167,300 / 25,628 | 272,666 / 46,858 | 55.8k → 54.5k / 8.5k → 9.4k |
| Steps / active min, input / active min | 4.61 / 0.61M | 4.20 / 0.58M | |
| Total images / R1 images | 228 / 173 | 278 / 252 | 76 → 56 / 58 → 50 |
| Compactions / minutes | 3 / 4.49 | 4 / 6.01 | 1.0 → 0.8 / 1.5 → 1.2 |
| All CLI minutes / failed events | 70.85 / 11 of 78 | 222.94 / 6 of 106 | 23.6 → 44.6, failure rate 14.1% → 5.7% |
| Pure looks / input after them | 177 / 26.35M | 481 / 69.58M | 59 → 96 / 8.8 → 13.9M |
| Looks carried with work | 48 | 184 | 16 → 37 |
| Goose estimate, as recorded / at one rate | $28.28 / $18.10 | $35.06 / $24.38 | $9.43 → $7.01 / $6.03 → $4.88 |
| First kickoff to all first reviews | 59.0 min | 78.8 min | 19.7 → 15.8 on the clock |
| First kickoff to last release | 5 h 11 min overnight | 2 h 34 min | 52.3 min with all five waiting for you |

The film-by-film range matters. Parts 34 and 35 are close to the last batch's average even with ten-minute voice jobs and nine-minute builds. On a quiet laptop they would probably have beaten it.

### Did the recommended fixes land?

Numbering follows [the previous ranked list](AUDIT-29-31.md#ranked-savings). The main tool change was `e1d7d66` at 05:13 on Dec 25, then `7faf6b2` for the shirts at 05:49. `1991a2d` and `76931a6` changed how planning and production treat a script and its ending.

| # | Earlier recommendation | In place? | Evidence and saving |
|---|---|---|---|
| 1 | Resolve flagged eye colour before the full copy | Yes. Flagged live samples go through the delivery encoder, `corner direct N eyes` | Nothing failed on eyes, 0 of 13 copies against 3 of 9. Those failures had blocked 7.07 min over three films. The new checks blocked at most 3.7 min over five. **About 1.6 min per film net** in waiting alone. The whole detour, from launching a rejected copy to launching its replacement, was 6.7 min per film last time |
| 2 | Check exposure, saved probe bounds and repeatability earlier | Yes, same commit | No draft failed, against 5 of 8. **About 2.6 blocked min per film.** Two were stopped by their agents instead, 1.2 blocked min in all |
| 3 | Name the exact wardrobe reference | Yes, the shirts are now the default | No wardrobe question and no round. Last time 18.4 min and 10.14M for the two, 8.1 and 5.61M of it plainly avoidable |
| 4 | Trim first reads, compact handoff after a gap | Partly. Shorter guide index, timing and resume output | First-20 read carry rose from 8.6M to 10.9M per film. Cold returns fell from three of three to one of five because the service's cache survived. No change here caused that |
| 5 | Combine short polls | Instruction only | **Worse.** 96 pure looks per film against 59. Looks that found the job still running rose from 11 to 47 per film |
| 6 | Stagger large checks | No. “The evidence does not warrant a queue” | Now it does. No three-way overlap last time, 25.4 min of it this time, on top of five voice jobs at once |
| 7 | Reuse identical proofs, report all direct failures | Deferred | Part 32's standalone check, 47.5 s, was followed at once by the scene checks inside the copy, 123.6 s. Trials, eye checks and listening are still outside the event log |
| 8 | Discovery, approval follow-up, tool note | No | Discovery listed this audit again. All twelve turns still carry the Goose note and start by looking for its functions |

**What the fixes saved, in short.** About 4 blocked minutes per film on failures that no longer happen, the repair work around them, and the wardrobe rounds. First reviews would have been slower still without them.

### Overlap costs

All drafts and full-quality launches, including failures. Stage seconds are start to drawing / drawing to movie / movie to result. “Overlap” is seconds with at least one other film's workprint or candidate, then with at least two. Other activity in the final column is additional context.

| Local start | Film · round | Result | Seconds | Stages s | Overlap s, one / two others | What else ran |
|---|---|---|---:|---|---:|---|
| 07:57:37 | 32 R1 draft | stopped | 93.8 | — | 59 / 44 | First drafts of 34 and 36, rehearsals |
| 07:58:12 | 36 R1 draft | stopped | 104.8 | — | 105 / 44 | Drafts of 32 and 34 |
| 07:58:27 | 34 R1 draft | pass | 434.6 | 179 / 104 / 151 | 401 / 326 | Drafts of 33, 36, 32, 35 |
| 08:00:30 | 33 R1 draft | pass | 508.4 | 292 / 56 / 161 | 508 / 480 | Four drafts, 34's voices |
| 08:00:59 | 36 R1 draft | pass | 606.8 | 324 / 140 / 143 | 607 / 607 | Four drafts, voices of 33 and 34 |
| 08:00:59 | 32 R1 draft | pass | 858.5 | 724 / 45 / 90 | 858 / 699 | Four drafts, voices, 34's candidate |
| 08:03:20 | 35 R1 draft | pass | 574.6 | 330 / 55 / 190 | 575 / 558 | Four drafts, voices, 34's candidate |
| 08:11:22 | 34 R1 | pass | 551.2 | 261 / 82 / 209 | 551 / 326 | End of the drafts, candidates of 36 and 35 |
| 08:15:17 | 36 R1 | pass | 584.2 | 278 / 106 / 200 | 584 / 319 | Candidates of 34, 35 and 33 |
| 08:16:40 | 35 R1 | pass | 599.2 | 324 / 103 / 172 | 599 / 417 | Candidates of 34, 36, 33 and 32 |
| 08:23:36 | 33 R1 | contact fail | 208.7 | not reached | 209 / 184 | Candidates of 36, 35 and 32 |
| 08:25:00 | 32 R1 | camera jump | 394.4 | 277 / 83 / 34 | 339 / 287 | Candidates of 35, 33 and 36 |
| 08:28:00 | 36 R1 | pass | 465.5 | 187 / 72 / 206 | 466 / 365 | Candidates of 32 and 33 |
| 08:28:27 | 33 R1 | pass | 461.2 | 240 / 87 / 134 | 438 / 365 | Candidates of 32 and 36 |
| 08:32:18 | 32 R1 | start-up fault | 177.8 | not reached | 178 / 178 | Candidates of 36 and 33 |
| 08:36:16 | 32 R1 | pass | 263.8 | 131 / 51 / 82 | 0 / 0 | 33 reviewing |
| 08:42:40 | 33 R1 | pass | 198.5 | 80 / 42 / 77 | 0 / 0 | No other film building |
| 08:50:48 | 33 R1 | pass | 192.2 | 83 / 41 / 69 | 0 / 0 | No other film active |
| 09:51:27 | 32 R2 | pass, sound only | 363.9 | 151 / 67 / 146 | 0 / 0 | Releases of 34, 35 and 36, 33 previewing |
| 10:00:22 | 33 R2 | pass | 194.8 | 99 / 41 / 56 | 0 / 0 | 32's release |

* **Overlap now costs more than half of every build.** Five passing candidates with company took 461–599 s, median 551. Five without took 192–364 s, median 198. Last time the medians were 255 and 155. Part 33 is the closest same-film comparison, 461 s in company and 198 and 192 s alone.
* **The laptop does little extra work in return.** From quiet and busy runs of comparable builds, about 2.7 at once finish roughly 1.25 times the work of one, and 4.5 at once about 1.1 times. Five voice jobs together finished three quarters of what one at a time would. All of these are rough.
* **What a queue would have saved.** I replayed the logged jobs through that model, keeping each agent's own pauses. With voices one at a time and nothing else changed, first reviews come **3.1 min sooner on average**, from 6.2 sooner to no change, and the last film 2.4 min sooner. That barely moves with the assumptions. Adding a cap on builds is less certain. A cap of three gives 2.7 to 3.7 min in total. A cap of two gives anything from half a minute worse to 5.7 min better, depending on how well two builds share the laptop. Nobody has measured that.
* **Parallel starts still helped the review schedule.** The five R1 turns used 297.1 active minutes in 78.8 minutes on the clock. Keep starting together. It is the heavy jobs that should take turns.

## Discrepancies found while checking

1. **Discovery adds this audit to Part 32.** `corner metrics --discover 32` lists the production thread correctly, and also Goose `20261225_29`, the session writing this report. Discovery for 33, 34, 35 and 36 gave only the right production threads. Goose planning sessions `20261225_16` to `_20`, monitor `20261224_33`, git audit `20261225_27`, writing session `20261225_14`, helpers and length-rule session `20261224_21` are excluded. The git audit ran read-only from 08:00 to 08:16 and the writing session ended by 07:54. Neither ran a heavy job.
2. **A running job can report success.** `build N voices` prints `RESULT ok … state=running` after 240 s. A shell reads that as finished, so `corner build 33 voices && corner direct 33 takes` asked for takes that did not exist yet.
3. **The usage ledger omits compaction usage.** Its output for the affected rounds is lower than the Codex records by exactly the four compactions, 3,103, 4,752, 3,641 and 3,272 tokens. The Codex records are used throughout.
4. **Goose costs are not comparable between rounds.** See the doubling rule above. Part 32 R1 with 258,214 uncached was priced at the single rate. Part 29 R1 with 281,684 was priced double.
5. **Metrics still guesses polls by spelling.** The read-only parser in [sources/codex.py](../../tools/corner/cornerctl/sources/codex.py) reports 85, 158, 86, 89 and 101 looks worth 74.3M. By action there were 51, 155, 78, 89 and 108 pure looks and 59, 37, 34, 24 and 30 carried with work. The totals look close. The calls counted are different.
6. **The event log misses real work.** Twelve trials, eleven eye checks, nine direction checks, 122 listening commands, gates and releases are only visible in the conversation. That is 53 min of command time.
7. **“Frames changed” includes compression noise.** Part 33's pose note lists 68 changed frames in two shots. The agent compared them and found the pose on frames 1367–1404. The other 30, just before, differed only through compression. Allow for that when reviewing only what changed.
8. **My own polling split has limits.** A look counts as “result had already arrived” if it returned a finished command within half a second. The time the result had been waiting is not recorded, so the 15.1 min is an upper limit.
9. **This report first counted too much scene code.** Corrected later on Dec 25. The row under [differences](#differences-across-parts-32-to-36) had 744, 797, 551, 437 and 721 lines. It should be 591, 644, 398, 282 and 568. The first count included starter files that Corner puts into every new film and these films never changed. That is 153 lines in eight files, and 155 in Part 35, which also left its `blocking.py` as it came. No conclusion changes, since the two shortest are still the two fastest. The same row in [Parts 26 to 28](AUDIT-26-28.md) says 1,439, 937 and 908 and in [Parts 29 to 31](AUDIT-29-31.md) 755, 1,341 and 874. Those count every line, with blanks, comments and starter files, so the three reports never compared like with like. By one rule the six films have 1,139, 660, 664, 511, 1,043 and 643. Both older reports are left as they are.

## Baseline for comparing later films

Round 1 ends at the first owner handoff. Older rows follow the earlier audits. Previews include rehearsals in the event log. Stopped workprints are not counted as failed candidates.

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
| Part 29 | 52.9 | 52.1 | 221 | 32.5 | 52 | 48 | 26.0 | 1 of 2 after render | 4 + 2 checks | 3 | 2 |
| Part 30 | 47.4 | 46.4 | 256 | 33.5 | 60 | 79 | 22.0 | 1 of 3 after render | 4 | 10 | 2 |
| Part 31 | 53.4 | 34.4 | 232 | 27.9 | 54 | 101 | 22.8 | 1 of 4 after render | 1 | 23 | 4 |
| **Part 32** | **74.8** | **65.1** | **213** | **26.5** | **55** | **40** | **49.7** | 2 of 4, one after render | 2 + 1 check | 3 | 3 |
| **Part 33** | **91.6** | **78.7** | **456** | **67.6** | **89** | **108** | **51.9** | 1 of 5 before render | 1 | 15 | 3 |
| **Part 34** | **45.8** | **44.5** | **207** | **26.2** | **38** | **38** | **34.9** | 0 of 1 | 1 | 3 | 2 |
| **Part 35** | **52.0** | **50.5** | **224** | **30.4** | **38** | **38** | **39.4** | 0 of 1 | 1 | 10 | 2 |
| **Part 36** | **59.1** | **58.3** | **259** | **35.3** | **52** | **54** | **47.2** | 0 of 2 | 2 | 11 | 2 |

| Film | Steps / active min | Input / active min | Min with build running | Looks alone / carried | First compaction after | Passing candidate alone / overlapped | Notes min |
|---|---:|---:|---:|---:|---:|---|---:|
| Part 26 | 4.7 | 0.63M | 36.2 | 84 / 84 | 25.0 min | 232 / 323–588 s | 52.4 |
| Part 27 | 5.1 | 0.73M | 49.0 | 143 / 104 | 25.9 min | 295, 338 / 261–592 s | 54.0 |
| Part 28 | 5.0 | 0.71M | 21.9 | 90 / 36 | 42.7 min | 261, 268 / 589 s | 9.1 |
| Part 29 | 4.2 | 0.62M | 21.7 | 63 / 8 | 49.3 min | — / 237 s | 0 |
| Part 30 | 5.4 | 0.71M | 12.7 | 70 / 31 | 34.8 min | 167, 177 / — | 0 |
| Part 31 | 4.3 | 0.52M | 16.3 | 44 / 9 | 37.4 min | 142, 142 / 272 s | 18.4 |
| **Part 32** | **2.8** | **0.35M** | **35.9** | **51 / 59** | **64.0 min** | 264, 364 / — | **9.1** |
| **Part 33** | **5.0** | **0.74M** | **29.4** | **155 / 37** | **47.7 min** | 192, 195, 198 / 461 s | **12.3** |
| **Part 34** | **4.5** | **0.57M** | **16.4** | **78 / 34** | none | — / 551 s | **0** |
| **Part 35** | **4.3** | **0.59M** | **19.6** | **89 / 24** | none | — / 599 s | **0** |
| **Part 36** | **4.4** | **0.60M** | **29.4** | **108 / 30** | **55.4 min** | — / 466, 584 s | **0** |

**The film crew.** The same measurements for the films since Part 26, defined in [the audit guide](../AUDITING.md#what-the-numbers-mean).

| Film | Own code | Of it new | Programming calls | Programming output | Share of output | Programming min | Named shot starts | Named cue times | Own cameras | Lines / takes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Part 26 | 1139 | 991 | 101 | 57,376 | 45% | 24.9 | 0 of 29 | 0 of 0 | 5 | 16 / 39 |
| Part 27 | 660 | 660 | 96 | 58,909 | 42% | 24.5 | 0 of 28 | 0 of 37 | 0 | 22 / 50 |
| Part 28 | 664 | 664 | 41 | 35,555 | 50% | 14.1 | 4 of 27 | 2 of 53 | 3 | 16 / 45 |
| Part 29 | 511 | 485 | 35 | 20,866 | 40% | 8.5 | 24 of 25 | 36 of 39 | 1 | 20 / 44 |
| Part 30 | 1043 | 781 | 35 | 25,621 | 42% | 10.1 | 3 of 31 | 2 of 32 | 1 | 22 / 47 |
| Part 31 | 643 | 343 | 36 | 24,311 | 45% | 10.1 | 24 of 26 | 44 of 48 | 0 | 20 / 46 |
| **Part 32** | **591** | **591** | **30** | **20,914** | **38%** | **9.2** | **17 of 18** | **46 of 53** | **2** | **16 / 36** |
| **Part 33** | **644** | **644** | **57** | **32,627** | **37%** | **15.5** | **21 of 22** | **55 of 71** | **0** | **21 / 52** |
| **Part 34** | **398** | **398** | **12** | **8,176** | **22%** | **3.8** | **30 of 31** | **58 of 62** | **0** | **23 / 59** |
| **Part 35** | **282** | **282** | **24** | **11,961** | **31%** | **5.8** | **19 of 20** | **37 of 41** | **0** | **26 / 60** |
| **Part 36** | **568** | **568** | **21** | **13,989** | **27%** | **6.5** | **22 of 23** | **25 of 27** | **0** | **19 / 43** |

For Part 37, watch four numbers first. Seconds per second of speech in the first voice job, 1.1 when it runs alone. Looks that find a job still running, 11 per film in 29–31 and 47 here. Minutes from the first passing copy to hand-over, about 3 on a clean film. Uncached tokens on the first response after a gap.

For the film crew, watch three. Films with things in people's hands but no hand cue, three of five here. Private scripts that try out a pose, a grip or an angle, 42 here. New code outside scenery, 288 lines per film.

## Method and caveats

* **Read-only sources.** Recall `recent`, then `show` and `codex-live` by Goose ID. Cross-checked all five `corner metrics --discover N` results against kickoff text, raw Goose `sessions`, `messages` and `usage_ledger` in `~/.local/share/goose/sessions/sessions.db` opened read-only, and the local Dec 25 Codex rollouts. Checked the film cards, release records, git source changes and [Part 32](../../archive/corner/part32/), [Part 33](../../archive/corner/part33/), [Part 34](../../archive/corner/part34/), [Part 35](../../archive/corner/part35/) and [Part 36](../../archive/corner/part36/) including briefs, cues, `checks/cli/events.jsonl`, build, check, prepare and verify logs, review packets and notes. Two kept drafts under `discard/corner/partN/work/early/night/` were sampled by eye for the flaws in the rebuild table. No metrics write or episode sweep, replay, render, verification job or change outside this report.
* **Exact matches.** The files below are under `~/.codex/sessions/2026/12/25/`. The last SHA column is abbreviated. For every film the released MP4, `candidate.sha256`, the last passing candidate and the approved SHA agree.

| Film | Goose | Rollout filename | Released SHA prefix |
|---|---|---|---|
| 32 | `20261225_22` | `rollout-2026-12-25T07-38-44-01a2ad6c-e5d0-77b0-8123-f62af1bea645.jsonl` | `9843d02e4427` |
| 33 | `20261225_23` | `rollout-2026-12-25T07-38-49-01a2ad6c-f907-78d0-91ea-fcab33455905.jsonl` | `f1f6def538ad` |
| 34 | `20261225_24` | `rollout-2026-12-25T07-38-56-01a2ad6d-14a2-7332-98b4-c839f88b59a3.jsonl` | `47be6f5f4e24` |
| 35 | `20261225_25` | `rollout-2026-12-25T07-39-09-01a2ad6d-45d3-7952-ab1f-75ab56237165.jsonl` | `6592a26705cf` |
| 36 | `20261225_26` | `rollout-2026-12-25T07-39-19-01a2ad6d-6c80-75a2-8fd8-f3070704256b.jsonl` | `110c5ff91b2a` |

* **Calibration.** Re-read the three production rollouts named in `AUDIT-29-31.md`. The same counting reproduces that audit's rounds, steps, calls, token totals, blocked seconds, histogram, trigger and carry tables exactly. Its published purposes of each call are used unchanged for 29–31. For 32–36 a rule labelled each call and the doubtful ones were corrected by reading them. On the earlier batch the rule alone agrees with the published labels on 653 of 698 calls, 93.6%, and gives 12, 30 and 12 carried looks against 8, 31 and 9.
* **Clocks and sleep.** Active is the sum of Codex `task_complete.duration_ms`. Wall is first `task_started` to last `task_complete`. Per-turn elapsed and duration agree within milliseconds. No deliberate sleep or machine-wide pause is evident during production.
* **Thinking and waiting.** Pair each outer tool call with its output by `call_id`. Sum that interval once. Attribute overlapping seconds to a logged candidate or workprint first, then other logged runs, then nested gate, release, listen or trial, then other. Split time at job boundaries. This is an estimate of which job occupied the wait. Thinking is the rest of active time. Compaction duration comes from `ContextCompaction` start and completion.
* **Builds and overlap.** Use the union of workprint and candidate intervals inside turns. Intersect with other films' logged intervals for overlap. “Alone” here means no other workprint or candidate. Samples are small and source, machine load and cache state differ.
* **The queue replay.** Jobs share the laptop equally. Total output relative to one job is 1.2 with two, 1.25 with 2.7, 1.1 with 4.5, and 0.75 for five voice jobs. The figure for two is a guess, tested from 1.0 to 1.3. Each film keeps its own pauses between jobs. It ignores any change in what agents would do while waiting, and any speed-up of their steps.
* **Steps and tools.** One `token_usage_record.usage` per model step, including summaries. Reasoning is inside output. Count `input_image` blocks on returned tool outputs, including grids and repeated views. The 1,359 steps reconcile to 1,343 outer calls, four compactions and twelve final answers. Looking alone includes an empty session poll, a cell wait, a rejoin of the same job or a status-only log peek. Mark real work with a look separately.
* **Tokens.** Assign a step's full input to the preceding result, with a new turn or summary starting its own context. For result `i`, take the positive part of `input[i+1] − input[i] − output[i]` and multiply by the number of later steps through the next compaction response or thread end. Give mixed image results to images in the carry table. These estimates describe how often input was repeated.
* **The film crew.** Added with `corner metrics --audit 26-28`, `29-31` and `32-36`, which read the archive and the chats and change neither. The holds were tried in a private folder outside the workspace, without drawing.
* **Comparability.** The batches differ in size, stories, tools, hour of day and load. Source lines count top-level and character Python and GLSL without blanks and whole-line comments, and since the correction without untouched starter files. Trigger, carry, failure, overlap, compaction and revision costs intersect. The estimates below are separate scenarios.

## Ranked savings

Ranked by recoverable active time and input on a similar five-film batch, weighting repeatability and effort. Savings are for the batch unless a row says otherwise. Do not sum them. A shorter queue also removes polls, and a prevented rebuild removes its waits and reads.

Rows 9 to 15 came with [the film crew](#the-virtual-film-crew). They are ranked among themselves, by how often the job came back, what it would bring and what it takes to build. Rows 9, 11, 12, 13 and 15 give a director more to say in cues. Rows 10 and 14, like 1 to 8, mostly make production cheaper. Their minutes are small and rough. Rows 1, 2, 5, 6 and 8 have been worked on since these films were made, in `6a46e31` and `510715b`. Whether that pays off is for the next audit.

| # | Change for Parts 37+ | Where | Evidence and potential saving | Effort |
|---|---|---|---|---|
| 1 | Let commands finish before asking about them | Production instructions, fork text, `build` exit status | 191 looks came back within 5 s with the job still running, 24.6M. Another 147 collected results late, 22.4M and up to 15.1 min. Target **25M input and 8–15 active min** | Small |
| 2 | One voice job at a time, sized to 8 threads. Then test a cap on builds | Voice build, `hear`, `words.py`, `mesh_checks.py`, job runner | Replay gives **about 3 active min per film, 15 per batch**, from voices alone. Up to 37 min of slower steps may shrink too. Build cap unproven | Medium |
| 3 | Look through the whole draft before the first full-quality copy | Guide, brief, `corner review` on drafts | 33 and 36 took 28 min longer than a clean hand-over. Two flaws were visible in the drafts. Target **12–20 min on a batch like this** | Small |
| 4 | Test late changes in motion, check every frame, retry the start-up fault | Pre-check, `direct trial`, worker start | Part 32 lost 11.3 min and Part 33 4.9. Target **about 12 min on a batch like this** | Medium |
| 5 | Start notes and late releases from a short summary | Review handoff, `status --resume`, Goose session | Part 33's note, 9.37M against about 4.0M from a 30k start, and **about 200k uncached**. Two releases, another 1.3M | Medium |
| 6 | Give agents a short list of helpers instead of the source | `corner help`, guide | A quarter of 54.7M first-20 read carry is **13.7M input** | Medium |
| 7 | Keep the picture when only the sound changes, recognise each take once | Candidate build, voice bank | **About 3 min per sound-only note.** Part 32's took 364 s for no changed frame. Voice share to be measured | Medium |
| 8 | Log what is missing, drop the Goose note, fix discovery | CLI events, Goose integration, metrics | 53 min of commands outside the log, twelve tool searches, one false thread. Small production saving, better measurement | Small |
| 9 | Show agents worked examples of holds where they already look | Briefs through [the planning guide](../PLAN_NEXT.md), `corner direct actions`, `corner help`, guide | Six of the eight films since hand cues exist built holds by hand. Part 33's pistol pose cost 5.5 min and 6.9M input, its phone hold 4.9 min. Target **about 8 min and 5M input on a batch like this** | Small |
| 10 | Compare versions of a pose, grip or cue side by side | `corner direct N rehearse` | Five of five films, 42 private scripts, 9.5 min with their runs. Perhaps half, **4–5 min on a batch like this** | Medium |
| 11 | A small sound kit | `engine/sound.py`, guide | 10 of 11 films, 53 lines and half a minute each this time. **2–3 min on a batch like this**, steadier sound | Medium |
| 12 | Let a camera move start or end on a word | Cameras in `cues.json` | 4 of 11 films programmed a move for part of a shot. Part 32's failed a full-quality copy after 394 s. Little time in most films, **more to direct with** | Small |
| 13 | Getting up and sitting down as cues | Placing people, `engine/footwork.py` | 3 of the 8 films since Part 29. Little time, **more physical comedy** | Medium |
| 14 | A ready stage with soft shadows under feet, furniture and props | Starter files, `engine/look.py` | 11 and 8 of 11 films, 48 lines each. **About 1 min on a batch like this**, less engine source to read | Medium |
| 15 | Clothes for extras, words on props | Cast, `engine/model.py` | 5 of 11 films each. Little time, **more varied crowds and props** | Medium |

**1. Let commands finish.** The instruction exists and four agents ignored it, so make the default do the work. A command expected to take under a minute should not be sent to the background at all. The result then arrives in the same call, and the extra step disappears. For a build, one wait of up to 240 s costs the same input as a one-second wait. Part 32 worked this way and made 12 waits where the others made 69 to 140. Make `corner build N voices` return a different exit status while the job is still running, so a chained command cannot start early. The time saved is limited to results that sat unread. Most of the gain is tokens.

Suggested production text

> Do not send a command to the background if it should finish within a minute. Wait for it in the same call. After starting a build, either do other work or wait for up to 240 seconds in one call. Never wait one second at a time. Ask again only when a stage should have changed.

**2. Let heavy jobs take turns.** Give the laptop one lock for voice recording and recognition, held across films, and print who holds it. The agent can write its scene while it waits, as all five did. Size recognisers and check workers from the workspace's 8 threads, not the laptop's 12. If the laptop stays comfortable, raising that limit is your decision and would help too. Then measure one, two and three builds at once on the same finished film, outside production, before capping them. The replay shows that a wrong cap can cost as much as it saves. Compare the mean time to first review with 59.4 min, not just build times, because a queue can simply move the wait.

**3. Look once at everything, early.** The draft shows the same shots and was ready 4 to 15 min before each film launched its first full-quality copy. Page through every frame of it in sheets, then open each hand contact, each window and each frame edge at full size. Play each chosen take to its last sound before the lock. Write all findings down, fix them together and launch once. After a rebuild, `corner review N --changes --compare previous` already names the shots that changed. Look at those and leave the rest. For Part 33 this would not have caught everything. I did not find the thumb in the draft frames I sampled.

Suggested production text

> Before the first candidate, look at every frame of the workprint and listen to every chosen take to its end. List the flaws, fix them together, then start the candidate. After a rebuild, review only the shots that `corner review N --changes --compare previous` lists.

**4. Stop doomed copies sooner.** Part 32's camera move was added after the draft and first seen in motion six and a half minutes into the full render. Render the changed shots small and whole, not as stills, and apply the same motion limit of 25 there. Run a film's own contact checks on every frame in the pre-check. Part 33's trials had sampled 27 frames at most and missed the worst one. “Multiple live threads” is a tool fault. Try the start again after a second, and say plainly that the film is not to blame.

**5. Start small notes small.** Write the handoff summary at the end of round one, while the facts are fresh. It needs the approved or pending SHA, fixed choices, open warnings and the files that matter. Then continue the note or the release in a short conversation that starts from it, carrying your message word for word and all existing approval checks. Rerunning Part 33's note with its own growth per step from a 30k start gives 4.0M instead of 9.37M, and avoids its compaction. The cache survived most gaps this time. It survived none of them last time, so do not count on it. Staying under about 258k uncached in a round also avoids the doubled price in Goose's estimate.

**6. Shorten the search for helpers.** The five agents opened the same handful of engine files to find function names, arguments and units. One printed page per topic, such as hands and grips, looks and walks, props and paper, with each call's arguments and one working example, would answer most of that. Generate it from the code so it cannot go stale. Track the read carry of the first 20 steps, 10.9M per film.

**7. Do not redraw an unchanged picture.** When the scene, cues and subtitles are identical, reuse the encoded picture from the last passing copy, replace the sound, and run the sound checks and the final decode. Drawing and movie took 218 s of Part 32's 364. For voices, time the two recognition passes on a quiet laptop first. If one can serve both purposes, every voice job gets shorter, alone or in a queue.

**8. Keep the next audit cheap.** Log trials, eye checks, direction checks and listening with explicit start and end times. Count looks by what they do. Exclude the asking session from discovery. Remove the Goose function note from sessions that have their own tools. Retain the production IDs in this report for a future authorized registry update.

**9. Show the holds that already work.** The rebuilt films have a phone at the ear, a pistol in both hands, a dish handed over, a lid opened, a phone taken from a pocket and a cake carried in. Give each a short entry with its two or three cues, and show it beside the grip's name in `corner direct actions`. Let `corner help` search those films, so that “phone ear” finds the hold. When a scene has something in someone's hands, have the brief name the matching example, as the briefs of Parts 29–31 did. Say in the guide that hand cues also work on people a film moves itself, and name `motion.ease` in `corner help helpers`. The saving comes almost entirely from Part 33 and overlaps with row 4. It isn't certain, because an example led to cues in two of the three earlier films that were given one. If the next film with a hold still programs it, ask its agent why before building more cues.

**10. Compare before choosing.** The agents' own scripts did three things `rehearse` can't. They drew two versions of a pose side by side without saving either, worked before the takes were locked, and said how many millimetres deep a contact was. Let `rehearse` take a few alternative settings for one cue, draw them on the same frame and print the contact below each. If row 9 works, fewer comparisons will be needed, so do that first.

**11. Give every film the same sound cupboard.** A quiet room, a knock, cloth, paper and a passing vehicle, each with a level and a length, and a documented way to shorten a pause inside a take. `sound.rest_edits` may already do the last. The film still chooses, places and balances. Part 27 shows where the kit could start. It cut its room, footsteps and cloth from the sound of released films. Leave echo on voices out unless a script asks for it, because Part 32's cost a note.

**12. Time a camera move like a cue.** Moves run from one cut to the next today. Let them start on a word and take a number of frames, as props do. Test the speed against the motion limit of 25 before the full-quality copy, as in row 4.

**13. Let people get up.** `place` changes sitting to standing in one frame, which only works across a cut. A cue that shifts the weight forward, plants the feet and rises over a second or so would have served the desk in Part 29, the pew in Part 32 and the two officers in Part 33.

**14. Start with a stage that works.** A film that needs nothing special could leave out `stage`, `prepare` and `draw`, and get soft shadows under feet, furniture and things on a table. The shadows change how films look, so you should see a released frame with and without them first.

**15. Dress the extras.** Parts 32, 33 and 36 recoloured the same formal outfit and then built hats, caps, helmets or dark glasses themselves. Offer those as choices, and one function that prints a word on a flat side of a prop. Marv and Gus stay as they are.

**What to leave alone.** Steps on stairs while carrying, until a third film needs them. The finger on the glass, the cuff with its wire, the wave, the piano and every new place are the films' own. If the next session has room for only three changes, take 9, 10 and 11.
