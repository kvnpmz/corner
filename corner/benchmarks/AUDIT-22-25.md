# Production audit · The Corner Parts 22 to 25

Written 2026-12-23 from local session data only. Nothing was changed while measuring. All four films were made after the shared-engine refactor, which landed on Dec 21 between 23:00 and 23:49. None of the fixes recommended in `AUDIT-20-21.md` were in place. That audit was written at 13:26 on Dec 22, about an hour after Parts 22 to 24 started, and nothing in the CLI, engine, kit, skill or guides changed after it. So these four films measure the refactor alone, against the same old habits.

Scope is the single production session for each part, from the kickoff message through the release commit. Planning sessions are left out. Parts 22 to 24 were made with Codex, like Parts 20 and 21. Part 25 was the first film made with Claude, so its numbers come from Claude Code's own records and a few rows are not directly comparable. Those rows say so.

## In short

* **Part 22 was the fastest film measured so far. The other three were not faster than the baseline.** Active time was 81.8 min for Part 22, 153.2 for Part 23, 178.0 for Part 24 and 251.2 for Part 25, against 177.7 and 100.8 for Parts 20 and 21. Round 1 took 54, 77, 65 and 171 minutes, against 107 and 49. The refactor shrank the scene code of Parts 22 and 24 to about 1,070 lines, but round 1 did not get faster.
* **The clipping round is gone.** No film drew a clipping note. Parts 22 to 24 used the shared crossing audit in their own tests although no brief asked for it. That removes the 44 to 65 minute fix round both baseline films needed.
* **Extra rounds of notes took its place, and most were about defects.** Rounds after the first cost 23, 61, 108 and 54 minutes of agent time. Your new lines in Parts 23 and 24 were creative choices. The meatball line, "What drop?", "she's", the missing music, the crackle, the wallet, the squat, the jitter and the sung "you" were defects that reached you.
* **The speech check had already flagged three of the four lines you complained about.** It marked "meat" in Part 22 and "what" and "budget" in Part 24, all in the lines you later named, and the films went to review anyway. The agents wrote the marks off as monitoring limits. It also marked 14 words that drew no complaint, and it missed the sung "you".
* **The old sinks are still there, at the same rates.** Steps still take about 6 seconds and there are hundreds of them. In the Codex films the steps after a poll still use a quarter of the input tokens. Every first candidate failed on a late check that the workprint had not caught. Part 24 verified every passing candidate twice. Git ownership failed the first check of every film.
* **Three films at once on one laptop cost real time.** Parts 22 to 24 started within 20 minutes of each other, and the night rounds of 23, 24 and 25 overlapped. A candidate build took 203 s alone and a median 418 s with other films running. The process limit broke about 14 runs with "Cannot fork" and "Resource temporarily unavailable". Part 23's release verification took 10.7 min.
* **Part 25, on Claude, used twice the tokens and 40% more active time than any Codex film.** It made 358 read calls, and steps after a read used 44% of its input tokens. Its conversation held 292,000 tokens after setup, against about 60,000 for Codex. It wrote 3,018 lines of scene code, three times Parts 22 and 24, and 823,500 output tokens, 524,000 of them thinking. The laptop slept 4 h 16 min in its first round. Its notes round started in a fresh chat with no memory of round 1. Its release had to re-render because the sources were committed only after your approval.
* **Biggest savings:** make the speech check's marks a listening list before review, stop the films competing for the laptop, have Claude read less and keep later rounds in one chat, run the late checks before the full render, and check once instead of twice. The ranked list is at the end.

## The four sessions at a glance

| | Part 22 · Use the Voice | Part 23 · Keep Your Distance | Part 24 · The Drop | Part 25 · Feel the Burn |
|---|---|---|---|---|
| Goose session | `20261222_12` | `20261222_13` | `20261222_15` | `20261222_20` |
| Agent | Codex, one thread `01a29ef7-8d56` | Codex, one thread `01a29ef7-a4f3` | Codex, one thread `01a29f09-2513` | Claude, two chats: `7fcf2582` round 1, `00312cf5` notes and release |
| Kickoff to release | Dec 22 12:15:53 → 13:57:16, **1 h 41 min** | Dec 22 12:15:59 → Dec 23 04:06:26, **15 h 50 min** | Dec 22 12:35:07 → Dec 23 04:54:24, **16 h 19 min** | Dec 22 14:12:23 → Dec 23 04:46:50, **14 h 34 min** |
| Agent active | **81.8 min** | **153.2 min** | **178.0 min** | **251.2 min** |
| Laptop asleep inside a round | 0 | 0 | 0 | 256.1 min |
| Waiting for you between rounds | 19.5 min | 797 min, 13 h 17 min | 801 min, 13 h 21 min | 367 min, 6 h 7 min |
| Your messages | 3: kickoff, notes, approval | 4: kickoff, new lines, last line, approval | 6: kickoff, clearer lines, notes, a question, "can you fix that?", approval | 5: kickoff, notes, approval, two "continue?" |
| Agent turns | 3 | 4 | 6 | 5, one a 13-second background notice |
| Model steps | 285 | 416 | 527 | 701 |
| Tool calls | 281: 271 JavaScript cells, 10 waits | 410: 405 cells, 5 waits | 518: 511 cells, 7 waits | 727: 596 shell, 92 file reads, 27 writes, 12 edits |
| Input tokens | 36.90M | 54.45M | 72.13M | 147.28M |
| of which cached | 36.53M, 99.0% | 53.65M, 98.5% | 71.21M, 98.7% | 145.10M read from cache, 98.5%, plus 2.18M written to cache |
| Uncached input | 0.37M | 0.80M | 0.92M | about 1,000 tokens |
| Output tokens | 77,100, of which 9,400 reported as reasoning | 127,100, of which 18,600 | 151,000, of which 20,000 | 823,500, of which 523,700 thinking |
| Context per step | average 129,000, peak 244,000 | average 131,000, peak 245,000 | average 137,000, peak 245,000 | average 210,000, peak 366,000 |
| Compactions | 1, 116 s | 2, 88 and 115 s | 3, 76, 135 and 73 s | 3, 127, 146 and 116 s |
| Images viewed | 56 | 91 | 168 | 90 |
| CLI command run time, without release | 32.6 min | 74.5 min | 97.9 min | 61.1 min |
| Release, under `checks/release/` | about 2.9 min | about 12.5 min | about 3.6 min | about 2.9 min |
| Weekly Codex meter | the three Codex films together, plus a few small sessions, moved it from 12% to 20% | | | not on this meter |

Parts 22 to 24 used Codex with `gpt-6.3-astra` at maximum reasoning effort through Goose's `codex-acp` provider. Each stayed in one Codex thread for the whole film, so there were no Goose replays this time. Part 25 used Goose's `claude-acp` provider with Claude Opus 5.5 at maximum effort. Goose opened a fresh Claude chat for your notes at 03:20, and it began with only the kickoff and your note, 1,009 characters.

### Rounds

| Round | Part 22 | Part 23 | Part 24 | Part 25 |
|---|---|---|---|---|
| 1 · build to first candidate | 54.1 min. 188 steps, 28.0M in, 52k out, 31 images | 77.4 min. 239 steps, 30.4M in, 73k out, 48 images | 64.9 min. 219 steps, 29.4M in, 60k out, 85 images | 170.6 min active, 426.6 on the wall clock with the sleep. 540 steps, 111.7M in, 689k out, 82 images |
| 2 | Notes on the meatball line and the squat. 23.4 min, 84 steps, 7.1M in | Four new comedy lines. 30.5 min, 91 steps, 15.8M in | Two clearer lines. 24.0 min, 77 steps, 9.9M in | Jitter and the sung "you". 54.4 min, 104 steps, 18.2M in |
| 3 | Release. 4.3 min, 13 steps, 1.7M in | A funny last line. 30.6 min, 65 steps, 6.1M in | "Drop", the crackle, the music, the wallet and a new line. 65.3 min, 161 steps, 20.7M in | Release with a re-render. 25.8 min, 53 steps, 16.0M in |
| 4 | | Release. 14.6 min, 21 steps, 2.2M in | Your question about "he's". 0.8 min | "continue?". 0.2 min |
| 5 | | | "she's". 17.9 min, 45 steps, 9.4M in | |
| 6 | | | Release. 5.2 min, 21 steps, 2.1M in | |

Time from your note to the first fix: 3.6 min in Part 22, 0.9 and 2.2 in Part 23, 0.8, 2.0 and 2.0 in Part 24, and 12.1 in Part 25, whose fresh chat had to find out where round 1 had left the film.

### Timelines, local time

**Part 22, Dec 22.** 12:15 kickoff · 12:19 voices, two of five runs fail · 12:26 take locked, directing · 12:37 first pre-check fails on git ownership · 12:38 to 12:44 eight more pre-checks fail in seven minutes: four on the process limit, three on a flaky property test in the deep video check, one real episode test failure · 12:45 pre-check passes · 12:46 workprint fails · 12:51 workprint passes · 12:54 candidate fails near-freeze at frames 1252 to 1264 · 12:59 pre-check passes · 13:01 candidate passes, 365 s · 13:10 ready · *waiting 5 min* · 13:15 your notes on the meatball line and the squat · 13:30 candidate passes · 13:38 ready · *waiting 14 min* · 13:52 approval · 13:57 released.

**Part 23, Dec 22 to 23.** 12:15 kickoff · 12:18 voices · 12:21 directing · 12:43 first pre-check fails on git ownership · 12:47 workprint fails · 12:54 workprint passes · 13:04 candidate fails the face screen, a sightline of 13.24° against a 13° limit, after a 388 s render · 13:15 candidate passes, 421 s · 13:24 full verification repeated, 465 s · 13:33 ready · *waiting 25 min* · 13:58 four new comedy lines · 14:07 a pre-check catches a silent mouth move inside another character's speech · 14:18 candidate passes · 14:29 ready · *waiting overnight, 12 h 48 min* · 03:17 a funny last line · 03:33 candidate passes after 659 s, with two other films running · 03:47 ready · 03:51 approval · 04:06 released, after a 10.7 min release verification.

**Part 24, Dec 22 to 23.** 12:35 kickoff · 12:38 voices, three of six runs fail · 12:44 directing · 12:56 first pre-check fails on git ownership · 12:59 workprint passes · 13:10 to 13:14 three more pre-checks pass · 13:16 candidate fails the eye screen, `rail` showing an eye only 1.0 px open, after 324 s · 13:25 pre-check passes · 13:27 candidate passes, 376 s · 13:34 full verification repeated · 13:39 ready · *waiting 28 min* · 14:07 two clearer lines · 14:21 candidate passes · 14:28 verification repeated · 14:31 ready · *waiting overnight, 12 h 44 min* · 03:15 notes on "drop", the crackle, the music and the wallet · 03:33 a pre-check runs 185 s before reporting a stale direction · 04:02 candidate passes, 524 s · 04:15 verification repeated · 04:21 ready · 04:24 your question about "he's" · 04:26 "can you fix that?" · 04:33 candidate passes · 04:40 verification repeated · 04:44 ready · 04:49 approval · 04:54 released.

**Part 25, Dec 22 to 23.** 14:12 kickoff · 14:25 voices, after 13.4 min of reading · 14:33 directing · 14:39, 15:08 and 15:46 compactions, each followed by re-reading the contract, the guides and Part 22's sources · 15:52 its own rehearsal renderer starts · **15:53 to 20:09 laptop asleep, inside that call** · 20:17 first workprint fails on git ownership · 20:17 to 21:07 nine of thirteen workprints fail: two crashes inside the shared checks, the overwrite guard, exposure, near-freeze, a large change and a stale mix · 20:38 finds that one of its own commands removed `/dev/null`, and replaces it with a guarded stand-in file · 21:00 candidate fails near-freeze at frames 1094 to 1105 · 21:10 candidate passes, 203 s with no other film building · 21:18 ready · *waiting 6 h* · 02:33 a background job from round 1 reports in, a 13-second turn · 03:20 your notes on the jitter and the sung "you", in a fresh chat · 03:32 first fix after 12.1 min of finding its place · 03:53 candidate passes, 774 s with two other films running · 04:14 ready · 04:21 approval · 04:22 the episode sources are committed for the first time · the release check fails on "direction.json: stale, rerun prep" · 04:29 you ask "continue?" · 04:32 prep recorded and committed · 04:33 re-render, 461 s, byte-identical to the approved file · 04:46 released · 04:48 you ask "continue?" again.

## Where the active time went

| Activity, minutes | Part 22 | Part 23 | Part 24 | Part 25 |
|---|---|---|---|---|
| Agent thinking and writing its next step | **41.0**, 50% | **66.8**, 44% | **82.9**, 47% | **135.1**, 54% |
| Compaction | inside thinking, 1.9 | inside thinking, 3.4 | inside thinking, 4.7 | 6.5 |
| Waiting on candidate builds that failed | 2.9 | 5.5 | 4.3 | 1.8 |
| Waiting on candidate builds that passed | 9.9 | 21.7 | 22.2 | 15.6 |
| Waiting on pre-checks, failed and passed | 2.3 and 5.8 | 1.2 and 17.4 | 3.0 and 15.8 | none run by hand |
| Waiting on the repeated full verification | 0 | 5.0 | 8.3 | 0 |
| Waiting on workprints, failed and passed | 0.7 and 1.6 | 0.9 and 6.2 | 0 and 9.3 | 12.5 and 15.3 |
| Waiting on previews | 0.5 | 1.4 | 2.2 | 1.3 |
| Waiting on voices, prep and take lock | 3.3 | 2.0 | 9.2 | 4.9 |
| Waiting on commands left running in the background | | | | 15.7 |
| Waiting on everything else: polls outside logged runs, unlogged and chained commands, agent scripts, frames, release | 13.9 | 25.0 | 20.8 | 42.8 |
| **Total** | **81.8** | **153.2** | **178.0** | **251.2** |

"Waiting" counts only the time the agent sat blocked. Some CLI runs went on in the background while the agent worked, so the CLI's own run time is longer: 32.6, 74.5, 97.9 and 61.1 minutes. In Part 23 the "everything else" row holds the 10.7 min release verification. In Part 25 it holds 28 minutes of corner commands that the event log does not record, such as take auditions, `gate`, `evidence` and `status`, and of time around logged runs inside the same call. Part 25's "background" row is the release round, where Claude handed the re-render and the release to the background and waited for them to finish.

How long the agent's steps took, measured from one tool result to the next call:

| Step length | Part 22 steps · minutes | Part 23 | Part 24 | Part 25 |
|---|---|---|---|---|
| under 10 s | 224 · 19.9 | 306 · 28.1 | 391 · 36.5 | 518 · 34.3 |
| 10 to 30 s | 49 · 13.0 | 85 · 21.9 | 110 · 29.9 | 132 · 36.1 |
| 30 to 60 s | 5 · 3.2 | 16 · 11.4 | 13 · 9.0 | 48 · 30.5 |
| 1 to 3 min | 3 · 4.6 | 3 · 4.9 | 4 · 6.6 | 27 · 42.8 |
| over 3 min | 0 | 0 | 0 | 2 · 12.5 |
| median | 5.5 s | 6.1 s | 6.2 s | 5.3 s |

Part 25's column includes its 6.5 min of compaction and its 15.7 min of background waits. Both of its steps over 3 minutes were such waits. The rest of its long steps were long thinking: several times it thought for 2.5 minutes or more before a simple `grep` or a small edit. As in the baseline, context size barely changes step speed. The median step was 6.0 s under 80,000 tokens and 5.3 s above 160,000 in Part 22, and 4.3 and 5.5 s in Part 25. Speed comes from taking fewer steps.

What the steps were for:

| Step type | Part 22 | Part 23 | Part 24 | Part 25 |
|---|---|---|---|---|
| Reading files | 43 | 80 | 106 | 358 |
| Polling or waiting on a running command | 66 | 102 | 123 | 0 |
| Running a corner command | 62 | 96 | 122 | 72 |
| Ad-hoc Python probe | 71 | 75 | 99 | 129 |
| Looking at frames | 31 | 50 | 55 | 90 |
| Listening | 2 | 2 | 4 | 8 |
| Editing files, other | 6 | 5 | 9 | 70 |

Reads and polls alone were 109 of Part 22's 281 tool calls, 182 of Part 23's 410 and 229 of Part 24's 518. Part 25 never polled, because Claude's shell call blocks until the command ends or its timeout passes, then moves the command to the background and reports when it finishes. It read instead: 358 read calls, four times Part 24's. The agents read the CLI's own source code 8, 23, 31 and 19 times, against 28 and 21 in the baseline. The Codex agents defined about 40, 40 and 12 helpers of their own, re-creating waiters, contact sheets and frame viewers. Part 25 built its own rehearsal renderer.

### Phases

Phase boundaries come from the first CLI command of each kind, and minutes are active time. Round 1 is shown by phase, later rounds whole.

**Part 22**

| Phase | Active | Thinking | CLI | Other tools | Steps | Input | Images | CLI runs |
|---|---|---|---|---|---|---|---|---|
| R1 setup and reading | 3.4 | 2.5 | 0 | 0.9 | 17 | 0.7M | 4 | |
| R1 voices and take lock | 7.0 | 4.0 | 2.7 | 0.3 | 30 | 2.6M | 3 | 5 voices, 2 failed, 1 approve |
| R1 directing and previews | 11.0 | 9.6 | 0.4 | 1.0 | 46 | 6.6M | 5 | 8 prep, 3 failed, 1 preview |
| R1 pre-checks and workprint | 17.5 | 7.4 | 6.9 | 3.1 | 68 | 12.3M | 6 | 11 pre-checks, 9 failed, 2 workprints, 1 failed, 2 replay checks, both failed, 3 prep |
| R1 candidates and evidence | 12.8 | 1.5 | 10.5 | 0.7 | 15 | 3.2M | 2 | 2 candidates, 1 failed, 1 pre-check, 1 prep |
| R1 report | 2.5 | 1.8 | 0 | 0.7 | 12 | 2.7M | 11 | |
| R2 meatball line and squat | 23.4 | 12.2 | 6.7 | 4.5 | 84 | 7.1M | 17 | 1 voices, 1 approve, 2 prep, 2 previews, 1 pre-check, 1 candidate |
| R3 release | 4.3 | 2.0 | 0 | 2.3 | 13 | 1.7M | 8 | release |

**Part 23**

| Phase | Active | Thinking | CLI | Other tools | Steps | Input | Images | CLI runs |
|---|---|---|---|---|---|---|---|---|
| R1 setup and reading | 2.8 | 2.3 | 0 | 0.4 | 16 | 0.6M | 12 | |
| R1 voices and take lock | 2.2 | 1.6 | 0.2 | 0.4 | 16 | 1.5M | 0 | 1 voices, 1 approve |
| R1 directing and previews | 22.1 | 18.1 | 0.8 | 3.2 | 89 | 15.3M | 9 | 12 prep, 2 failed, 3 previews, 2 failed |
| R1 pre-checks and workprint | 21.1 | 6.2 | 12.5 | 2.4 | 44 | 7.2M | 7 | 4 pre-checks, 1 failed, 2 workprints, 1 failed, 2 prep |
| R1 candidates and evidence | 28.0 | 7.8 | 19.3 | 0.9 | 69 | 5.2M | 20 | 2 candidates, 1 failed, 1 pre-check, 1 prep, repeat verification |
| R1 report | 1.3 | 0.7 | 0 | 0.6 | 5 | 0.6M | 0 | |
| R2 four new lines | 30.5 | 14.6 | 13.1 | 2.9 | 91 | 15.8M | 19 | 2 voices, 1 approve, 4 prep, 3 previews, 1 failed, 3 pre-checks, 1 failed, 1 workprint, 1 candidate |
| R3 a funny last line | 30.6 | 11.6 | 15.3 | 3.7 | 65 | 6.1M | 23 | 1 voices, 1 approve, 2 prep, 2 previews, 1 pre-check, 1 workprint, 1 candidate |
| R4 release | 14.6 | 4.0 | 0 | 10.7 | 21 | 2.2M | 1 | release, its verification 10.7 min |

**Part 24**

| Phase | Active | Thinking | CLI | Other tools | Steps | Input | Images | CLI runs |
|---|---|---|---|---|---|---|---|---|
| R1 setup and reading | 2.9 | 2.4 | 0 | 0.5 | 16 | 0.6M | 13 | |
| R1 voices and take lock | 6.2 | 2.6 | 3.2 | 0.4 | 30 | 2.5M | 0 | 6 voices, 3 failed, 1 approve |
| R1 directing and previews | 12.4 | 9.5 | 1.4 | 1.5 | 46 | 6.2M | 7 | 6 prep, 1 failed, 1 preview |
| R1 pre-checks and workprint | 20.3 | 8.4 | 8.7 | 3.2 | 57 | 10.9M | 19 | 5 pre-checks, 1 failed, 1 workprint, 5 prep |
| R1 candidates and evidence | 21.0 | 7.8 | 12.6 | 0.7 | 58 | 8.3M | 44 | 2 candidates, 1 failed, 1 pre-check, 1 prep, repeat verification |
| R1 report | 2.0 | 1.8 | 0 | 0.3 | 12 | 0.9M | 2 | |
| R2 two clearer lines | 24.0 | 10.6 | 10.2 | 3.1 | 77 | 9.9M | 22 | 4 voices, 1 approve, 2 prep, 3 previews, 1 failed, 1 pre-check, 1 workprint, 1 candidate, repeat verification |
| R3 drop, crackle, music, wallet | 65.3 | 27.6 | 30.0 | 7.7 | 161 | 20.7M | 39 | 3 voices, 2 approve, 4 prep, 4 previews, 3 pre-checks, 1 failed, 2 workprints, 1 candidate, repeat verification |
| R4 your question | 0.8 | 0.8 | 0 | 0.1 | 4 | 0.7M | 0 | |
| R5 "she's" | 17.9 | 7.4 | 8.2 | 2.2 | 45 | 9.4M | 21 | 1 voices, 1 approve, 1 prep, 1 preview, 1 pre-check, 1 workprint, 1 candidate, repeat verification |
| R6 release | 5.2 | 3.9 | 0 | 1.3 | 21 | 2.1M | 1 | release |

**Part 25.** Here "Thinking" is the model's own working time from Claude's request records.

| Phase | Active | Thinking | CLI | Other tools | Steps | Input | Images | CLI runs |
|---|---|---|---|---|---|---|---|---|
| R1 setup and reading | 13.4 | 12.7 | 0 | 0.7 | 65 | 10.6M | 11 | |
| R1 voices and take lock | 7.7 | 4.6 | 2.5 | 0.6 | 16 | 5.1M | 1 | 2 voices, 1 approve |
| R1 directing and previews | 87.7, plus 256.0 asleep | 79.7, of it 6.5 compaction | 0.9 | 7.1 | 291 | 53.3M | 46 | 3 prep, 1 failed, 4 previews |
| R1 workprints | 43.8 | 18.4 | 17.1 | 8.3 | 128 | 29.2M | 23 | 10 workprints, 7 failed, 7 prep |
| R1 candidates and evidence | 14.0 | 1.4 | 9.9 | 2.7 | 19 | 6.2M | 0 | 2 candidates, 1 failed, 3 workprints, 2 failed, 3 prep, 1 failed, 1 check |
| R1 report | 4.0 | 3.3 | 0 | 0.7 | 21 | 7.3M | 1 | |
| R2 jitter and sung "you" | 54.4 | 14.0 | 22.0 | 18.3 | 104 | 18.2M | 8 | 1 voices, 1 approve, 1 prep, 1 preview, 1 workprint, 1 candidate, 1 check |
| R3 release with a re-render | 25.8 | 7.3, plus 15.2 waiting on background runs | 0.2 | 3.2 | 53 | 16.0M | 0 | prep, candidate re-render, release twice |

Part 25 ran no pre-check by hand. Its workprints and candidates ran the pre-render checks themselves, 16 times in all, as `CONTRACT.md` line 60 allows. So its workprints became its check loop, and 9 of 14 failed.

### CLI commands, from each episode's `checks/cli/events.jsonl`

| Command | Part 22 runs, failed, minutes | Part 23 | Part 24 | Part 25 |
|---|---|---|---|---|
| `verify --only standard,episode` pre-checks | 13, 9 failed, 9.6 | 9, 2 failed, 19.8 | 11, 2 failed, 23.3 | none by hand |
| `build candidate` | 3, 1 failed, 13.9 | 4, 1 failed, 31.4 | 5, 1 failed, 31.3 | 4, 1 failed, 25.7 |
| `verify` full, run again after a passing candidate | 0 | 1, 7.8 | 4, 13.7 | 0 |
| `build workprint` | 2, 1 failed, 2.3 | 4, 1 failed, 8.4 | 5, 0 failed, 11.4 | 14, 9 failed, 28.1 |
| `direct preview` | 3, 0 failed, 0.6 | 8, 3 failed, 2.1 | 9, 1 failed, 3.2 | 5, 0 failed, 1.3 |
| `build voices`, `approve`, `prep` | 22, 5 failed, 6.0 | 28, 2 failed, 5.1 | 38, 4 failed, 15.0 | 20, 2 failed, 4.9 |
| other checks | 2 replay checks, both failed, 0.2 | | | 2 normal checks, 1.3 |
| **All logged runs** | **45, 18 failed, 32.6** | **54, 9 failed, 74.5** | **72, 8 failed, 97.9** | **45, 12 failed, 61.1** |
| `release`, logged under `checks/release/` | about 2.9 | about 12.5 | about 3.6 | about 2.9 |

Inside the checks, the slowest steps per run were the face and eye screen, 90 to 170 s a run and only on candidates, then the Blender pose import, 10 to 46 s, and the two video checks, 9 to 34 s each. The verify records add up to 1,149, 3,064, 3,669 and 2,050 seconds. All 66 verify records show no reused step, and no run used `--changed`.

## Top time sinks, with evidence

1. **Notes rounds about defects, 23 to 84 minutes per film.** The defect rounds were Part 22's round 2, 23.4 min, Part 24's rounds 3 to 5, 84.0 min, and Part 25's round 2, 54.4 min. That is 162 minutes of agent time and four extra reviews for you. Of the defects you named, three were in lines the speech check had already marked: "meat" in "Where's Daddy's little meatball?", "what" in "What drop?" and "budget" in the line where "she's" came out as "he's". The music came from the brief, which said to keep music out of the film, while your note asked for the two songs in `audio/music`. The jitter came from a brief that asked for "arms trembling". No check covers the rest: the squat, the crackle, the wallet and the sung "you". The creative rounds, your new lines in Parts 23 and 24, cost another 85 minutes, and even a one-line change took 18 to 31 minutes of agent time.
2. **Many small steps. 41.0, 66.8, 82.9 and 135.1 minutes of thinking time.** Most steps took under 10 seconds, but there were 285 to 701 of them. In the Codex films, reads and polls alone were 39 to 44% of all tool calls. In Part 25, reads alone were half.
3. **Three films on one laptop.** Candidate builds took 203 s alone and a median 418 s with other films running, up to 774 s in Part 25's round 2 and 659 s in Part 23's round 3. Pre-checks took 77 s alone and 124 s overlapped. The container's limit of about 1,024 processes broke runs with "Cannot fork", "Resource temporarily unavailable" and "pthread_create() failed": about 7 in Part 22, 3 in Part 23 and 4 in Part 24. The agents then sampled `pids.current` 80, 56 and 68 times and pinned CPUs with `taskset`. A property test in the deep video check also failed three times in Part 22 with Hypothesis's "FlakyFailure", falsified on the first call but not on the next. Part 23's release verification took 10.7 min against 3 for a clean release. Part 24 also noticed that Part 23 had no release record yet, which muddled its own comparison.
4. **Every first candidate failed on a late check, 7 to 11 minutes each from the failed build to the next try.** Part 22 failed near-freeze at frames 1252 to 1264 and Part 25 at frames 1094 to 1105, both after their workprints had passed. Part 23 failed the face screen on a sightline of 13.24° against a 13° limit. Part 24 failed the eye screen on `rail`, an eye only 1.0 px open. The near-freeze test sits in the engine check after the full render, and the face and eye screen only runs on candidates. The failed builds alone blocked the agent for 2.9, 5.5, 4.3 and 1.8 minutes.
5. **Checking twice. Up to 13.7 minutes of machine time per film.** Part 24 ran `corner verify N` again after all four of its passing candidates, 13.7 min of CLI time and 8.3 blocked. Part 23 did it once, 7.8 and 5.0. Part 22 and Part 25 never did. On top of that, a pre-check passed within 10 minutes before every candidate in the Codex films, 5.2, 10.8 and 10.7 minutes of machine time, and each candidate then ran those steps again. A stale direction is found late: Part 24's pre-check ran 185 s before failing at step 4 of 6 on "direction.json: stale, rerun prep".
6. **Polling in the Codex films. 66, 102 and 123 poll calls.** 33, 62 and 64 corner commands were started with a tiny wait and polled in later steps. Polls outside the logged runs blocked the agent for 7.4, 18.2 and 13.9 minutes, Part 23's including about 10 minutes of waiting on its release, and every poll step rereads the whole conversation. Part 24 wrote its own start-and-wait helper, `runJob`, and used it 26 times. Part 22's `build` helper waited up to 300 s in the same cell.
7. **Part 25's own sinks.**
   * Start-up: 13.4 min and 65 steps before the first command, against 2.8 to 3.4 min in the Codex films. Three compactions in round 1, each followed by re-reading `CONTRACT.md`, the guides and Part 22's sources.
   * Directing: 87.7 active minutes, 291 steps and 449,000 output tokens. It wrote 24 files and 3,018 lines of scene code and built its own rehearsal renderer.
   * The workprint loop: 14 workprints, 9 failed, 28.1 min of CLI time and 12.5 min blocked on the failures. Two failures were crashes inside the shared checks, `KeyError 'Loudness or peak headroom'` and an `AttributeError`.
   * The cold start of round 2: 12.1 min and 51 calls to find its place, because the fresh chat held only your note.
   * The release: its sources were first committed at 04:22, after your approval, so the release check refused the direction receipt. A prep, a commit and a 461 s re-render followed, all but 4 minutes of it waiting on background runs, and you had to ask "continue?" twice.
   * The sleep: 4 h 16 min inside one call to its rehearsal renderer, 15:52:53 to 20:09:06. Every session on the machine was silent in that gap. The film was ready 4 hours later than it could have been.
8. **The environment, in every film.** The first check of every film failed on git ownership: "git config --global --add safe.directory /workspace". Part 25 spent 18 calls on it, built a git wrapper in `/tmp/p25/gitbin`, and carried a `PATH` override on every corner command after that. Part 25 also removed `/dev/null` with one of its own commands at about 20:38 and ran a background guard on a stand-in file for the rest of the round. Calls that dealt with the environment numbered 107, 72, 82 and 65.
9. **Misleading failure excerpts.** The verify record shows the first line of a failing step, not the failing line. Part 22's and Part 25's near-freeze failures showed "verification_seconds 19.16" and "verification_seconds 8.04". Part 23's and Part 24's screen failures showed "PASS decoded speech …". Each agent had to open the build log to learn what failed.

### Per film, the biggest sinks

**Part 22, 81.8 min.** Environment failures at the first checks: 9 failed pre-checks in 7 minutes, only one of them a real catch in `test_meatball`. The late near-freeze failure of the first candidate. A 23.4 min notes round for a line the speech check had marked. Tokens: steps after polls 8.7M, 24%, and file reads carried 9.8M, 40%.

**Part 23, 153.2 min.** Two creative rounds, 61.1 min. Builds under load: candidates of 388 to 659 s and a 10.7 min release verification. The sightline failure of the first candidate. A 7.8 min repeat verification. 102 polls, 18.2 min blocked outside logged runs and 13.5M tokens, 25%. Its 35 shots made round 1's directing the longest of the Codex films: 22.1 min, 89 steps, 15.3M tokens.

**Part 24, 178.0 min.** Four rounds after the first, 108 min. Two of its five defects had been marked by the speech check, and the music note contradicted the brief. Every passing candidate verified again, 13.7 min of machine time. Round 3's fix phase alone took 44.8 min and 117 steps: retakes, the foley, adding your two songs, the wallet staging and a new line. The most images, 168, and the most polls, 123, with 17.7M tokens after polls.

**Part 25, 251.2 min.** The model's own time, 135.1 min and 823,500 output tokens. Reading: 358 read calls, 64.5M input tokens after reads, and reads making up 76% of what the conversation carried. The workprint loop, the cold start of round 2, the re-render at release and the 4 h 16 min sleep.

## Top token sinks, with evidence

Every step rereads the whole conversation, so tokens are roughly steps times context. Almost all of it comes from cache. Part 25's 147.3M is 701 steps at an average of 210,000 tokens.

**What each step was reacting to**

| Trigger | Part 22 | Part 23 | Part 24 | Part 25 |
|---|---|---|---|---|
| A poll result for a running command | 8.7M, 24% | 13.5M, 25% | 17.7M, 25% | none |
| A file read | 5.3M, 14% | 9.9M, 18% | 13.3M, 18% | 64.5M, 44% |
| A corner command result | 8.8M, 24% | 12.3M, 23% | 17.1M, 24% | 17.9M, 12% |
| An ad-hoc Python probe | 8.2M, 22% | 10.6M, 20% | 14.6M, 20% | 30.0M, 20% |
| Frames it looked at | 4.3M, 12% | 6.7M, 12% | 6.9M, 10% | 17.9M, 12% |
| Edits, listening, other, your message | 1.7M | 1.3M | 2.5M | 17.0M |

**What filled the conversation.** This is an estimate: the tokens each result added, times the later steps that reread it before the next compaction.

| Content | Part 22 | Part 23 | Part 24 | Part 25 |
|---|---|---|---|---|
| File reads, guides and code | 9.8M, 40% | 12.8M, 46% | 17.3M, 48% | 50.2M, 76% |
| Images | 4.9M | 5.1M | 7.0M | 10.1M |
| Probe output | 4.2M | 4.0M | 3.4M | 3.6M |
| corner command output | 4.1M | 4.4M | 4.7M | 1.7M |
| Poll output | 1.1M | 1.5M | 2.8M | none |
| Listening, edits, other | 0.4M | 0.2M | 0.4M | 0.6M |
| **Total carried** | **24.5M** | **28.0M** | **35.6M** | **66.3M** |

The rest is the fixed system prompt and the agent's own code and messages, which it rereads on every step.

* **Start-up reading.** After setup the Codex conversations held about 60,000 tokens, close to the baseline's 55,000, and that rode along until the first compaction. Part 25's held 292,000, and after each of its three compactions it read the contract, guides and Part 22's code again. The briefs were 9,828, 10,641, 9,587 and 14,393 bytes, against 27,338 and 12,162 in the baseline.
* **Output.** The Codex films wrote 77,000 to 151,000 output tokens, Part 25 wrote 823,500, of which 523,700 were thinking.
* **Images.** 56, 91, 168 and 90 frames went into the conversation, at a median of 1,776, 1,400, 1,116 and 1,514 tokens each.
* **No replays.** Each Codex film stayed in one thread, so the Goose replay that cost Part 21 about 10M tokens did not recur. Part 25's second chat had the opposite problem: it started with too little.
* **Small turns at a large context.** Part 25's late background notice and the final "continue?" each reread more than 340,000 tokens twice, 1.4M together, for no work. Its release round averaged 301,000 tokens a step.

Goose's own usage ledger cannot be used for these films. See the discrepancies below.

## Differences across Parts 22 to 25

**What was the same.** The same kickoff wording, CLI, engine and guides. In all four films the first check failed on git ownership, the first candidate failed on a late check, no verify run reused a cached step, nobody drew a clipping note, and the speech check marked words that nobody listened to before review.

**What differed, and why.**

| | Part 22 | Part 23 | Part 24 | Part 25 | Why it matters |
|---|---|---|---|---|---|
| Agent | Codex | Codex | Codex | Claude Opus 5.5 | Claude read, wrote and thought far more |
| Film | 13 shots, 20 lines, 52.1 s | 35 shots, 21 lines, 60.0 s | 16 shots, 10 lines, 56.2 s | 18 shots, 14 lines, 51.0 s | Part 23 had the most shots yet |
| Scene code | 18 files, 1,081 lines | 21 files, 1,651 lines | 17 files, 1,065 lines | 24 files, 3,018 lines | Part 25 wrote three times as much as 22 and 24 |
| Brief | 9.8 KB | 10.6 KB | 9.6 KB | 14.4 KB | All shorter than Part 20's 27 KB |
| Round 1 | 54.1 min | 77.4 min | 64.9 min | 170.6 min | Part 25's reading, workprint loop and long thinking |
| Your notes | meatball line, squat | four new lines, then a last line | two clearer lines, then drop, crackle, music, wallet and a new line, then "she's" | jitter, sung "you" | Each extra round cost 18 to 65 minutes |
| Later rounds, without release | 23.4 min | 61.1 min | 108.0 min | 54.4 min | The biggest single difference between the films |
| Failed CLI runs | 18 of 45 | 9 of 54 | 8 of 72 | 12 of 45 | Part 22's were mostly the environment, Part 25's mostly workprints |
| Repeat verification | 0 of 2 | 1 of 3 | 4 of 4 | 0 of 3 | Left to the agent, and the contract invites it |
| Polls | 66 | 102 | 123 | 0 | Claude waits in place |
| Images | 56 | 91 | 168 | 90 | Part 24 checked staging and eyes by eye |
| Totals | 81.8 min, 285 steps, 36.9M in | 153.2 min, 416 steps, 54.5M in | 178.0 min, 527 steps, 72.1M in | 251.2 min, 701 steps, 147.3M in | |

Part 22 was cheap because it was small, had one short notes round, and you reviewed it within 5 minutes. Parts 23 and 24 spent 61 and 108 minutes after round 1, not counting the release, against Part 22's 23, because of their extra rounds. Part 25's round 1 alone took nearly as long as all of Part 24.

## Against the Parts 20 and 21 baseline

### Did the refactor save time?

Partly, and not in round 1.

* **Less code and fewer previews.** Parts 22 and 24 needed about 1,070 lines of scene code in 17 or 18 files, against 1,620 to 2,128 lines in 22 or 23 files for Parts 20 and 21. Part 23 had 35 shots and still needed only 1,651 lines. Previews fell from 34 and 11 to 3, 8, 9 and 5.
* **No clipping round.** That is worth the 44 to 65 minutes each baseline film spent on it. Parts 22 to 24 used `engine/mesh_checks` in their own tests and checks: `test_meatball.py`, `test_move.py`, and `craft.py`, which runs `mesh_checks.audit` on 13 frames. None of the four briefs asked for it, and the contract offered it only as an option. Part 25 never used it and drew no clipping note either, so the shared models and the films' staging deserve some of the credit.
* **Fewer failed candidates.** One per film, against four of six and two of four.
* **Round 1 was not faster.** 54.1, 77.4 and 64.9 minutes for the Codex films against 106.6 and 49.4. Steps still took a median of about 6 seconds, polls still drove a quarter of the input tokens, and the first candidate still failed late. Environment failures added about 8 minutes to Part 22's first checks, and builds ran about twice as slow while the films overlapped.
* **Tokens fell for the smaller films.** Part 22 used 36.9M input tokens, the lowest yet. Parts 23 and 24 used 54.5M and 72.1M, against 57.5M and 74.8M, on films with more rounds.
* **The closest pair, Part 22 against Part 21.** 81.8 against 100.8 active minutes and 36.9M against 57.5M tokens. Round 1 took 54.1 against 49.4. The whole saving came after round 1: Part 22's notes round took 23.4 minutes, against Part 21's 44.0-minute clipping round and its replay.

### Did the recommended fixes land?

No. None of the ten were in place for any of these films. `AUDIT-20-21.md` was written at 13:26 on Dec 22. Parts 22 to 24 had started at 12:15 to 12:35, and Part 25 started at 14:12 with the same tools.

| # | Baseline recommendation | In place? | What Parts 22 to 25 show |
|---|---|---|---|
| 1 | Catch clipping before the first candidate | No. The crossing audit was opt-in in `CONTRACT.md` line 19. Work to make it automatic began at 05:57 on Dec 23, after these films | Three agents used it on their own, and no film drew a clipping note |
| 2 | Run the late checks at preview and workprint time | No | All four first candidates failed late: near-freeze twice after passing workprints, the sightline screen, the eye screen |
| 3 | Make pre-checks smarter | No | No step reused in 66 verify records. A stale direction still took 185 s to report |
| 4 | Wait for a command in the same step that starts it | No. The skill is unchanged since Dec 10 | Polls still drove 24 to 25% of input in the Codex films. Part 24 wrote its own helper |
| 5 | Give previews a ready contact sheet | No | About 40, 40 and 12 home-made helpers, and Part 25's own rehearsal renderer |
| 6 | Stop repeating the full verification | No. `CONTRACT.md` line 164 is unchanged | 0 of 2, 1 of 3, 4 of 4 and 0 of 3 passing candidates verified again |
| 7 | Start later rounds small | No | Codex films kept one thread, so no replays. Part 25's notes round started with no context and spent 12.1 min finding its place |
| 8 | Fix git ownership and keep the laptop awake | No | Git failed the first check of all four films. The laptop slept 4 h 16 min in Part 25 |
| 9 | Let the release write its own card | No | Clean releases took 4.3 and 5.2 min. Part 23's took 14.6 under load, Part 25's 25.8 with a re-render |
| 10 | Read less at start-up | Partly. The briefs were shorter | Briefs of 9.6 to 14.4 KB. About 60,000 tokens after setup for Codex and 292,000 for Claude |

So the same sinks are still there. The clipping round went away, and three new costs took its place: speech defects that the checks had marked, films competing for the laptop, and Part 25's habits on a new agent.

## Discrepancies found while checking

1. **The baseline's fixes are not in these films.** The audit came out after Parts 22 to 24 began. Nothing in `tools/corner`, `corner/engine`, `corner/kit`, the make-the-film skill, `CONTRACT.md`, `DIRECTING.md`, `PLAN_NEXT.md` or `PROMPT_TEMPLATE.md` changed after it. Only `FILMMAKING.md` changed, through the releases. The uncommitted changes now in the working tree date from 05:43 to 05:57 on Dec 23, after the last release, so no film used them. They come from another session that was working while this audit ran: it is making the clearance sweep automatic in `engine/mesh_checks.py`, `engine/production.py`, `CONTRACT.md` and `PROMPT_TEMPLATE.md`, which is the baseline's first recommendation. Contract line numbers in this report refer to the committed `CONTRACT.md` that the films used.
2. **Discovery was right this time.** `corner metrics --discover 22`, `23` and `24` each named the right Goose session and its one Codex thread. `--discover 25` reports "no matching Codex sessions". That is true, but `corner metrics` cannot read Claude transcripts at all, so it cannot measure Part 25. The baseline's warning that one Goose session spans several Codex threads did not apply to these films.
3. **`corner metrics` counts sleep as active time.** Its rollout parser matches my totals for Parts 22 to 24 exactly: 285 steps, 36.90M and 81.8 min; 416, 54.45M and 153.2; 527, 72.13M and 178.0. It measures active time on the task's wall clock, though, so for Part 20 it would report 531.7 active minutes instead of 177.7. `tools/corner/metrics/sessions.toml` has no entries from Part 20 on.
4. **Goose's usage ledger is still unusable.** It now has one row per turn, not the two rows per session the baseline found, but it records only uncached input: 0.37M, 0.80M and 0.92M, exactly the rollouts' uncached input. Its output totals are 5 to 9% under the rollouts. For Part 25 it shows 296 input and 123,824 output tokens, against 147.3M and 823,500 in Claude's own records. Its "estimated" costs, $5.89, $18.16 and $20.72, rest on those partial counts, and Part 25 has none.
5. **Failure excerpts point at the wrong line,** as shown in sink 9.
6. **The contract still contradicts itself on verification.** In the committed `CONTRACT.md`, line 60 says "Candidate includes a fresh full verification", line 164 still says "run `corner verify N` for a fresh repeat after fixes", and line 19 makes the crossing audit opt-in. The working copy being edited now makes clearance automatic but keeps the repeat sentence, at line 168.
7. **The help text is still stale.** The help for `corner review` and `corner evidence` still names `next/shots.json` as the default board.
8. **The review notes misjudge the speech marks.** Parts 22 and 24 wrote the marks off in `review-notes.txt` as monitoring limits, but "meat", "what" and "budget" sat in lines you later complained about.
9. **A Part 20 crash is back.** The workprint check crash on a missing loudness entry, seen in Part 20's first round, hit Part 25 too as `KeyError 'Loudness or peak headroom'`.

## Baseline for comparing later films

Active time uses Codex's own clock for Codex films, and the wall clock minus sleep for Claude. Round 1 runs from kickoff to the first candidate ready for review.

| Film | Active min | Round 1 min | Steps | Input M | Output k | Images | CLI min | Failed candidates | Pre-checks | Previews | Your messages |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Part 20 | 177.7 | 106.6 | 522 | 74.8 | 155 | 173 | 73.0 | 4 of 6 | 19 | 34 | 3 |
| Part 21 | 100.8 | 49.4 | 384 | 57.5 | 114 | 90 | 40.1 | 2 of 4 | 8 | 11 | 3 |
| Part 22 | 81.8 | 54.1 | 285 | 36.9 | 77 | 56 | 32.6 | 1 of 3 | 13 | 3 | 3 |
| Part 23 | 153.2 | 77.4 | 416 | 54.5 | 127 | 91 | 74.5 | 1 of 4 | 9 | 8 | 4 |
| Part 24 | 178.0 | 64.9 | 527 | 72.1 | 151 | 168 | 97.9 | 1 of 5 | 11 | 9 | 6 |
| Part 25, Claude | 251.2 | 170.6 | 701 | 147.3 | 824 | 90 | 61.1 | 1 of 4 | 0 by hand | 5 | 5 |

Two cautions for measuring:

* **Claude films need their own reader.** Until `corner metrics` reads Claude transcripts, measure them from `~/.claude/projects/-workspace/*.jsonl`. Deduplicate model calls by message id, count cache reads and cache writes as input, and take model time from the request records. A Claude chat waits in place, so a gap between steps can be a background command, a compaction or a sleep. Separate them before calling it thinking.
* **Compare like with like.** Parts 22 to 24 ran at the same time, and the night rounds of Parts 23, 24 and 25 overlapped. Builds ran about twice as slow when they overlapped. Part 25's round 1 candidate is the only clean solo timing: 203 s.

## Method and caveats

* **Sources, read-only.** Goose `sessions.db` for the sessions, your messages and their times. Codex rollouts in `~/.codex/sessions/2026/12/22/` for every model call, tool call, token count and compaction: `rollout-2026-12-22T12-15-53-01a29ef7-8d56…`, `rollout-2026-12-22T12-15-59-01a29ef7-a4f3…` and `rollout-2026-12-22T12-35-06-01a29f09-2513…`. Claude Code transcripts `7fcf2582-…-3aea81bbb43d.jsonl` and `00312cf5-…-9a3ad1309065.jsonl` for Part 25. Each archived episode's `checks/cli/events.jsonl`, `build-*.log`, `verify-*.json` and `checks/release/` for CLI timing and failures. Recall and `corner metrics --discover 22` to `25` to find the sessions. Nothing was written to the metrics files or `sessions.toml`, and `corner metrics --episodes` was not run because it writes a cache.
* **Active time.** For Codex, the sum of turn durations, as in `tools/corner/PLAN.md` section 8. No Codex film slept, so this equals the wall clock. For Claude, the wall time of each round minus the 256.1-minute sleep inside one tool call, from 15:52:53 to 20:09:06, when every session on the machine was silent. Claude's time is split into model time from its request records, foreground tool calls, compaction records, and gaps while a background command ran.
* **Thinking against waiting.** The time from a tool result to the agent's next call is thinking and writing. The time from a call to its result is waiting, labelled by whichever CLI command the event log shows running, otherwise by the call's content.
* **Token triggers** follow `PLAN.md` section 8: each step's input is assigned to the kind of result just before it. Claude's input counts uncached input, cache reads and cache writes. "What filled the conversation" is an estimate from the rise in input between steps.
* **Counts depend on reading the agent's commands.** Step types come from pattern matching on the Codex JavaScript and on Claude's shell commands and their descriptions. A call can do several things, so treat the counts as close, not exact. Phases start at the first CLI command of each kind.
* **Solo against overlapped timings** compare runs with and without another film's heavy command running at the same moment. They show the direction, not an exact cost.
* **Rounding.** Totals can differ from their rows by 0.1 to 0.3 minutes. Part 25's time split comes from two methods that agree to within 0.3 minutes.

## Ranked savings

Ranked by the active time each would save per film. The estimates come from the measurements above: about 6 to 12 seconds and 130,000 to 210,000 input tokens per step, and 18 to 65 minutes for each extra notes round.

| # | Change | Where | Saves per film | Effort |
|---|---|---|---|---|
| 1 | Turn the speech check's marks into a listening list before review | checks, prompt | a notes round when it bites, 18 to 65 min and one of your reviews. The check had already marked 3 of your 4 speech complaints | small |
| 2 | Stop the films competing for the laptop | session flow, environment, CLI | 10 to 20 min when three films overlap, plus about 4 failed runs | small to medium |
| 3 | Have Claude read less and keep later rounds in one chat | prompt, session flow | 20 to 40 min and about 50M tokens per Claude film | small |
| 4 | Run the late checks before the full render | checks, previews | 5 to 10 min, the failed first candidate and its fix loop | medium |
| 5 | Check once, and give small notes a short path | prompt, CLI | 3 to 10 min blocked, 5 to 25 min of machine time, 3 to 5 min more per small round | very small to medium |
| 6 | Commit before the final prep | prompt, CLI | about 15 min and a re-render when it bites | very small |
| 7 | Fix git ownership and keep the laptop awake | environment, CLI | 2 to 5 min, and hours when the laptop sleeps | very small |
| 8 | Wait for a command in the same step that starts it | skill | 3 to 5 min and 8 to 17M tokens per Codex film | small |
| 9 | Give every preview a contact sheet and a motion summary | previews, CLI | 3 to 5 min, about 5M tokens, and a notes round when motion shakes | medium |
| 10 | Say in the brief what you want for music and strain | planning prompt | a notes round when it bites | very small |
| 11 | Let `corner metrics` read Claude sessions and use Codex's clock | CLI | no production time, but makes every film measurable | small |
| 12 | Fix the stale help text | CLI | seconds, fewer source reads | trivial |

**1. Turn the speech check's marks into a listening list before review.** Today the speech check marks words "inspect" and still passes, and the agents treat the marks as limits of the tool. Make each mark a required step: the check prints the line, its time and a short clip path for every marked word, and the candidate's NEXT line lists them. The agent listens to each one and either retakes or retrims the line, or names it in the review message. Keep a small margin at both ends of each trimmed line so soft consonants survive: "she's" lost its "sh", and Part 24 needed commit `cf5d7b7`, "Keep Preston's quiet final consonant", for the same reason. Don't make the marks block the build. 14 of the 17 marked words drew no complaint, so the marks need a listen, not a hard stop. Evidence: "meat", "what" and "budget" were marked in the lines you later sent back, and the "she's" round alone cost 17.9 min. Paste-ready line for the brief template:

   > Before asking for my approval, listen to every line the speech check marks. Retake or retrim each one, or tell me which you kept and why.

**2. Stop the films competing for the laptop.** Either run one film at a time through the heavy steps, or put candidates, workprints, full verifications and releases through one machine-wide queue so each runs at solo speed. Raise the container's process limit above about 1,024, or cap the Blender and ffmpeg threads per run. Make the deep video check's property test deterministic. It failed three times in Part 22 as flaky. Evidence: candidates ran 203 s alone and a median 418 s overlapped, about 14 runs failed on the process limit, Part 22 lost about 8 minutes to failed first checks, and Part 23's release verification took 10.7 min.

**3. Have Claude read less and keep later rounds in one chat.** For Claude films:
   * Start from `REPO_MAP.txt` and outlines such as function lists, then read only the parts needed. Leave the release part of `CONTRACT.md` until release.
   * Keep a short working note under `checks/` with the SHA, the state, open issues and helper paths. After a compaction, read that note instead of the guides and Part 22's code.
   * Keep notes rounds in the same Claude chat. If Goose opens a fresh one, start it from the note. Part 25's round 2 spent 12.1 min finding its place.
   * Try high instead of maximum effort on one film and compare. Part 25 thought for 2.5 minutes or more before simple greps and wrote 523,700 thinking tokens. This is an experiment, not a measured saving.

   Evidence: 13.4 min of setup against about 3, 292,000 tokens after setup against about 60,000, 358 read calls, reads 44% of input and 76% of what the conversation carried. Paste-ready lines for a Claude kickoff:

   > Read REPO_MAP.txt and outlines first, then only the parts you need. Keep a short note in checks with the SHA, state and open issues. After a compaction, reread that note, not the guides.

**4. Run the late checks before the full render.**
   * Make the workprint's near-freeze test predict the candidate's. Parts 22 and 25 both passed their workprints, then failed near-freeze on the full render at frames 1252 to 1264 and 1094 to 1105.
   * Run the face and eye screen, sightlines included, on the workprint. Part 23 failed at 13.24° against 13°, and Part 24 on an eye 1.0 px open.
   * Order verify steps cheapest first: git, staleness and direction before the episode tests and video checks. Part 24 waited 185 s to learn its direction was stale.
   * Print the failing line in the verify excerpt, not "verification_seconds" or "PASS decoded speech".
   * Fix the missing loudness entry crash, which hit Part 20 and Part 25.

   Evidence: every first candidate failed on one of these, 7 to 11 minutes each from the failed build to the next try.

**5. Check once, and give small notes a short path.**
   * In `CONTRACT.md`, replace "run `corner verify N` for a fresh repeat after fixes" with a plain rule: after a passing candidate, go straight to evidence. Let `corner verify N` say "already verified for this SHA" when nothing changed.
   * Let the candidate reuse a passing pre-check with the same input fingerprint, or tell the agent not to run a pre-check right before a candidate, because the candidate runs it anyway.
   * For a note that changes only a line or a cue, the path is voices, approve, candidate, evidence. Part 24's "she's" round ran voices, approve, prep, a preview, a pre-check, a workprint, a candidate and a repeat verification for one word.

   Evidence: Part 24 verified 4 of 4 passing candidates again, 13.7 min of machine time. Pre-checks right before candidates took 5.2, 10.8 and 10.7 min. No verify record reused a step.

**6. Commit before the final prep.** Have `corner build N prep` and `candidate` warn when the episode's sources are uncommitted, and have the NEXT line before review say to commit first. Evidence: Part 25 committed its sources after your approval, the release refused the stale direction receipt, and a prep, a commit and a 461 s re-render followed. Paste-ready line for the brief template:

   > Commit the episode sources before the last prep and candidate.

**7. Fix git ownership and keep the laptop awake.** Have the CLI pass `safe.directory=/workspace` to its own git calls in its clean environment, so agents stop building wrappers. All four first checks failed on it, and Part 25 spent 18 calls and a git wrapper on it. Keep the laptop awake while a film is in production. Part 25 slept 4 h 16 min, and Part 20 slept 5 h 54 min.

**8. Wait for a command in the same step that starts it.** Put one start-and-wait helper in the make-the-film skill, like the `runJob` helper Part 24 wrote for itself, and tell Codex agents not to start a corner command with a tiny wait and poll it in later steps. Evidence: 33, 62 and 64 such starts, 66 to 123 poll calls, and poll steps drove 24 to 25% of input tokens, 8.7M to 17.7M per film. Claude does not need this. Paste-ready line for the skill:

   > Start each long corner command and wait for it in the same cell. Never start one with a tiny wait and poll it later.

**9. Give every preview a contact sheet and a motion summary.** Have `corner direct N preview ID` write one numbered sheet of about 12 frames at a readable size, print its path, and add a one-line motion summary per character: how often limbs reverse direction per second, with a warning for fast tremble. Evidence: about 40, 40 and 12 home-made helpers, Part 25's own rehearsal renderer, 56 to 168 images per film, and Part 25's jitter reached you. Part 25's own fix note says its body swung at 11 Hz against 30 fps, the head jumping about 10 px every frame, which a reversal count would flag at once.

**10. Say in the brief what you want for music and strain.** Name the music in every brief: which songs from `audio/music`, or none. Part 24's brief said to keep music out, and your note asked for your two songs. Describe effort in motion terms rather than "trembling": slow, small strain in the limbs, with hands and feet planted. Part 25's brief asked for "arms trembling" and you saw jitter. Paste-ready lines for planning:

   > Music: say which songs from audio/music to use, or say none. Strain stays slow and small in the limbs, with hands and feet planted.

**11. Let `corner metrics` read Claude sessions and use Codex's clock.** Add a Claude transcript reader using the method above, and take Codex active time from turn durations instead of the wall clock. Today it cannot measure Part 25, and it would give Part 20 531.7 active minutes instead of 177.7.

**12. Fix the stale help text.** The help for `corner review` and `corner evidence` should name `episodes/partN/shots.json`, which the code reads, instead of `next/shots.json`.

As in the baseline, the reasoning effort of the Codex films is not the bottleneck: only 3 or 4 Codex steps per film took over a minute. The time goes on the number of steps, the extra rounds, and checks that run late or twice.
