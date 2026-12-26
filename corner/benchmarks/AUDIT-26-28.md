# Production audit · The Corner Parts 26 to 28

Written 2026-12-24 from local session data only. Nothing was changed while measuring. All three films were made that morning, with the fixes that followed `AUDIT-22-25.md` in place: the commits of Dec 23 between 15:33 and 16:58 and of Dec 24 between 00:51 and 08:58. So these films are the first measure of those fixes.

Scope is the single production session for each part, from the kickoff message through the release. Planning sessions, the Session Monitor, the two read-only archive audits and the session that added the 50 to 60 second rule are left out. That last one matters twice all the same: it ran test suites while two candidates were building, and its rule landed while Parts 26 and 27 were in production. All three films were made with Codex, like Parts 22 to 24, so the comparison below is mostly against those three. Part 25 was the Claude film.

The method, the definitions and the layout are those of `AUDIT-22-25.md`. Where a number is counted differently, the row or the method section says so.

## In short

* **Three films in one morning, each faster than the like films before.** Active time was 93.4 min for Part 26, 108.2 for Part 27 and 54.4 for Part 28, against 81.8, 153.2 and 178.0 for Parts 22 to 24. Round 1 took 40, 52 and 44 minutes, against 54, 77 and 65. Part 28 is the fastest film measured so far. From the first kickoff to the last release the three took 2 h 29 min of wall clock.
* **Most of the fixes landed, and they show.** No candidate failed after a full render, where every first candidate did before. No film drew a note about speech. Nothing failed on git ownership or on the process limit. Nobody ran the full verification a second time, and pre-checks by hand fell from 9 to 13 per film to 1 or 2. Releases took 0.7, 2.3 and 0.8 minutes, against 4.3 to 25.8.
* **The biggest cost is still the rounds after the first, and now they are about the film, not about defects.** They took 52.4, 54.0 and 9.1 minutes. Four of the six notes changed lines, story or staging, and two of those overturned things the brief had fixed. The other two were house style: an empty street in Part 26, a dash in a subtitle in Part 27. Two films also got a music note, because nobody had asked about music at planning.
* **Builds set the pace.** A workprint or candidate was running for 36, 49 and 22 of the active minutes, 39 to 45%. In round 1 of every film the agent built the review copy twice: it found one small thing in the finished movie and ran the whole 4 to 10 minute build again. Nothing is reused from one build to the next, so removing one dash from a subtitle took 8.2 minutes.
* **Sharing the laptop doubled the builds again.** A candidate took a median 268 s with nothing else building and 588 s when all three films built at once. A tools session ran test suites during two more. That cost each film about 10, 11 and 5 minutes. It was still far quicker than making the films one after another.
* **Tokens per minute went up.** The agents no longer sit and wait for a build. They look in on it every 16 to 21 seconds. Steps rose from about 3 to about 5 per active minute, and input from about 0.4M to about 0.7M tokens per active minute. Steps that followed a look at a running command, and nothing else, used 18, 26 and 37% of all input.
* **The conversations fill twice as fast.** The first compaction came after 25, 26 and 43 minutes, against 44 to 62. There were 3, 3 and 1, and after six of the seven the agent read the brief and the contract again. Part 26's pictures cost 3,090 tokens each, against 1,100 to 1,500 before.
* **Biggest savings:** show you the script before the expensive part and ask about music at planning, look at full size before the first candidate, rebuild and re-check only what changed, slow the fill of the conversation, and take one look per build stage instead of one every 20 seconds. The ranked list is at the end.

## The three sessions at a glance

| | Part 26 · Company Time | Part 27 · Sunday Dinner | Part 28 · No Plans Today |
|---|---|---|---|
| Goose session | `20261224_18` | `20261224_19` | `20261224_24` |
| Agent | Codex, one thread `01a2a8e6-30d8` | Codex, one thread `01a2a8e6-61f7` | Codex, one thread `01a2a933-f936` |
| Kickoff to release | Dec 24 10:33:08 → 12:44:00, **2 h 11 min** | Dec 24 10:33:20 → 12:56:02, **2 h 23 min** | Dec 24 11:58:05 → 13:02:30, **1 h 4 min** |
| Agent active | **93.4 min** | **108.2 min** | **54.4 min** |
| Laptop asleep inside a round | 0 | 0 | 0 |
| Waiting for you between rounds | 37.6 min: 25.3, 5.0, 1.4, 5.9 | 34.5 min: 29.3, 4.7, 0.5 | 9.9 min: 5.0, 0.7, 4.2 |
| Your messages | 5: kickoff, new lines with music and the length rule, drive off sooner, extras, approval | 4: kickoff, a new story, the dash, approval | 4: kickoff, a new line, an approval with Part 27's SHA, approval |
| Agent turns | 5 | 4 | 4 |
| Model steps | 438 | 547 | 272 |
| Tool calls | 430, all JavaScript cells | 540: 539 cells, 1 message to you | 267: 243 cells, 24 waits |
| Input tokens | 58.56M | 79.47M | 38.76M |
| of which cached | 57.76M, 98.6% | 78.75M, 99.1% | 38.39M, 99.0% |
| Uncached input | 0.79M | 0.73M | 0.37M |
| Output tokens | 127,600, of which 26,700 reported as reasoning | 141,800, of which 26,000 | 70,400, of which 10,800 |
| Context per step | average 134,000, peak 245,000 | average 145,000, peak 245,000 | average 143,000, peak 244,000 |
| Compactions | 3: 94, 76 and 103 s | 3: 118, 135 and 33 s | 1: 76 s |
| Images viewed | 82 | 103 | 49 |
| CLI command run time, without release | 43.5 min | 57.8 min | 27.8 min |
| Release command | 0.2 min | 0.8 min | 0.1 min |
| Weekly Codex meter | all sessions together moved it from 26% to 37% between 10:33 and 13:02. The three films used 176.8M of about 213M input tokens in that window, so roughly 9 points, or 2 to 4 per film | | |

All three used Codex with `gpt-6.3-astra` at maximum reasoning effort through Goose's `codex-acp` provider. Each stayed in one Codex thread for the whole film. There were no Goose replays, no Claude chats and no sleep. Parts 26 and 27 were started 12 seconds apart, and Part 28 85 minutes later, while both were in their second round.

### Rounds

| Round | Part 26 | Part 27 | Part 28 |
|---|---|---|---|
| 1 · build to first candidate | 40.3 min. 196 steps, 25.9M in, 59k out, 39 images | 52.0 min. 259 steps, 35.4M in, 70k out, 63 images | 44.1 min. 212 steps, 32.3M in, 60k out, 35 images |
| 2 | A longer answer for Marv, "Corporate wellness.", music on the pull-off and the new length rule. 14.1 min, 70 steps, 11.5M in | A new story: both pistols held two-handed, the call about the son, a new last line, music, 52 to 55 s. 45.8 min, 236 steps, 32.7M in | One more line for Marv. 9.1 min, 49 steps, 4.9M in |
| 3 | Drive off at 42 s and end on Gus smiling and Marv confused. 18.2 min, 82 steps, 11.9M in | The dash in a subtitle, and a rule against dashes. 8.2 min, 40 steps, 9.1M in | An approval that carried Part 27's SHA. 0.4 min, 4 steps, 0.6M in |
| 4 | Extras on the street. 20.1 min, 84 steps, 8.7M in | Release. 2.3 min, 12 steps, 2.2M in | Release. 0.8 min, 7 steps, 1.0M in |
| 5 | Release. 0.7 min, 6 steps, 0.5M in | | |

Time from your note to the first change in the episode files: 1.1 and 0.5 min in Part 26's rounds 2 and 3, 1.2 and 0.4 in Part 27, and 0.4 in Part 28. Part 26's extras round took 8.5 min to its first file change, after five test renders of walkers and a 103 s compaction.

### Timelines, local time

**Part 26, Dec 24.** 10:33 kickoff · 10:34 voices start while it is still reading · 10:36 take locked · 10:42 first compile · 10:46 workprint fails: the mix is 0.7 LU too loud and a camera move jumps at frames 180 to 188 · 10:50 workprint passes, 151 s · 10:56 first candidate starts · 10:56 compaction, 94 s, then it reads the brief, the film card, the contract, the skill and both guides again · 11:01 candidate passes, 323 s · 11:02 reviewing the finished movie, it lowers the engine under "dime" and "time" and holds the camera until "That's why" · 11:03 to 11:10 second candidate, 449 s, alongside Part 27's candidate and a tools session's test suites · 11:13 ready at 47.6 s · *waiting 25 min* · 11:38 your note: the new 50 to 60 second rule, two new lines, music on the pull-off · 11:45 candidate refused in 2 s because the music sits outside the episode · 11:46 candidate passes, 232 s, the quickest of the day · 11:49 compaction, 76 s, and the same re-reading · 11:52 ready at 51.1 s · *waiting 5 min* · 11:57 your note: the parked car is boring, drive off at 42 s · eight previews · 12:09 candidate passes, 336 s · 12:15 ready · 12:17 your note: extras on the street · five test renders of walkers · 12:23 compaction, 103 s · 12:26 to 12:36 candidate, 588 s, with all three films building · 12:37 ready · *waiting 6 min* · 12:43 approval · 12:44 released.

**Part 27, Dec 24.** 10:33 kickoff · 10:34 voices · 10:38 take locked · 10:43 the quick pre-check is refused: another session has an uncommitted change in the shared release tool · 10:44 workprint fails on a picture jump at frames 19 to 20 · 10:48 workprint passes, 156 s · 10:55 candidate fails after 78 s: the pistol slide cuts 4.5 mm into the holster · 10:57 compaction, 118 s, then the brief, the contract and the filmmaking guide again · 11:00 candidate fails after 116 s: Gus's eye leaves the frame for ten frames · 11:06 to 11:16 candidate passes, 592 s, alongside Part 26's candidate and the test suites · 11:14 at full size it spots a fingertip coming through the phone glass · 11:17 second candidate, 261 s · 11:25 ready at 49.9 s · *waiting 29 min* · 11:54 your note: a new story, music, 52 to 55 s · 11:55 `corner prompt save` refuses once production has begun, so it rebuilds the brief through the generator · 11:56 voices · 12:01 compaction, 135 s · 12:07 to 12:15 two of its own checks and three workprints fail: the music path, then finger against pistol and phone against cuff · 12:16 workprint passes · 12:19 candidate passes, 338 s · 12:24 it rebuilds for a clearer grip angle, and the candidate fails after 94 s on the flaky deep video check · 12:26 to 12:36 candidate passes, 587 s, with all three films building · 12:40 ready at 52.8 s · *waiting 5 min* · 12:45 your note: no dash in the subtitle, and a rule · 12:47 the rule is committed to `CONTRACT.md` and the candidate starts, 295 s · 12:53 ready · 12:53 approval · 12:55 compaction, 33 s, inside the release turn · 12:56 released.

**Part 28, Dec 24.** 11:58 kickoff · 11:59 voices, auditioned with the listener · 12:01 take locked · 12:05 workprint passes first time, 197 s, polled every 5 seconds · 12:09 to 12:26 directing on top of the workprint: a retake, seven compiles, sightline checks, a dressed room · 12:26 to 12:36 first candidate, 589 s, with all three films building · 12:33 it sees a curtain bow cross the embroidery in the last pan, and waits for the running build to finish · 12:36 second candidate, 261 s · 12:39 compaction, 76 s, then the brief, the contract, the review packet and the skill again · 12:42 ready at 50.3 s · *waiting 5 min* · 12:47 your note: one more line for Marv · 12:51 candidate passes, 268 s · 12:56 ready at 52.3 s · 12:57 an approval arrives with Part 27's SHA, and the agent holds the release · 13:01 approval · 13:02 released.

## Where the active time went

| Activity, minutes | Part 26 | Part 27 | Part 28 |
|---|---|---|---|
| Agent thinking and writing its next step | **70.6**, 76% | **79.3**, 73% | **39.3**, 72% |
| Compaction | inside thinking, 4.6 | inside thinking, 4.8 | inside thinking, 1.3 |
| Waiting on candidate builds that failed | 0.0 | 1.5 | 0 |
| Waiting on candidate builds that passed | 14.4 | 15.9 | 9.6 |
| Waiting on pre-checks | 0.1 | 0.0 | 0.0 |
| Waiting on the repeated full verification | none run | none run | none run |
| Waiting on workprints, failed and passed | 0.2 and 0.5 | 0.7 and 1.1 | 0 and 0.8 |
| Waiting on previews, rehearsals and compiles | 1.7 | 0.7 | 1.0 |
| Waiting on voices, prep and take lock | 0.4 | 1.2 | 0.9 |
| Waiting on the listener | 1.4 | 3.5 | 0.6 |
| Waiting on gate and release | 0.5 | 0.8 | 0.2 |
| Waiting on everything else: its own scripts, frames, reads, looks at running commands | 3.6 | 3.5 | 2.1 |
| **Total** | **93.4** | **108.2** | **54.4** |

"Waiting" counts only the time the agent sat blocked. That is why thinking looks so large here: 72 to 76%, against 44 to 50% in Parts 22 to 24. Builds now run detached, so the agent keeps stepping while they run instead of sitting in one long wait. The CLI's own run time was 43.5, 57.8 and 27.8 minutes, but the agents sat blocked on logged runs for only 17.3, 21.1 and 12.3 of them. A workprint or candidate was running for 36.2, 49.0 and 21.9 of the active minutes. In that time the agents took 151, 247 and 87 steps and used 18.2M, 36.4M and 15.5M input tokens, which is 31, 46 and 40% of each film.

How long the agent's steps took, measured from one tool result to the next call:

| Step length | Part 26 steps · minutes | Part 27 | Part 28 |
|---|---|---|---|
| under 10 s | 316 · 31.4 | 431 · 42.0 | 217 · 20.3 |
| 10 to 30 s | 97 · 24.6 | 94 · 22.3 | 39 · 9.7 |
| 30 to 60 s | 12 · 7.3 | 12 · 8.7 | 9 · 6.4 |
| 1 to 3 min | 5 · 6.8 | 3 · 5.9 | 2 · 2.5 |
| over 3 min | 0 | 0 | 0 |
| median | 6.8 s | 6.2 s | 5.8 s |

The steps of 1 to 3 minutes include the seven compactions. As before, context size barely changes step speed: the median step was 5.9 s under 80,000 tokens and 7.2 s above 160,000 in Part 26, 5.7 and 6.4 s in Part 27, and 5.4 and 6.2 s in Part 28. Steps with 30 seconds or more of thinking were few, 17, 15 and 11, and they wrote 19 to 30% of the output tokens. Those are the steps that write scene code.

What the steps were for:

| Step type | Part 26 | Part 27 | Part 28 |
|---|---|---|---|
| Reading files | 112 | 168 | 55 |
| Only looking in on a running command | 84 | 143 | 90 |
| Running a corner command | 61 | 55 | 39 |
| Ad-hoc Python probe | 73 | 90 | 34 |
| Looking at frames | 61 | 55 | 31 |
| Listening | 27 | 22 | 13 |
| Editing files, other | 12 | 7 | 5 |
| Of the rows above, steps that also looked in on a running command | 84 | 104 | 36 |

The second row counts steps that did nothing else: a poll, a `--wait` re-join, or a tail of the build log with a `date`. The last row counts real work that carried such a look along. Together that is 168, 247 and 126 calls, against 66, 102 and 123 poll calls in Parts 22 to 24. Per active minute the agents now look in about three times as often: 1.8 to 2.3 calls a minute against 0.7 to 0.8. During builds the median gap between two looks was 21, 19 and 16 seconds. Only 10, 9 and 7 waits lasted 30 seconds or more, and the longest single wait in any film was 65 seconds.

Each agent had its own way of looking in. Part 26 started builds with `--detach` and re-joined them with `--wait 22` to `--wait 48`. Part 27 tailed the build log beside almost every read. Part 28 polled every 5 seconds through its first workprint and used the built-in `wait` 24 times.

The agents read the CLI's own source 4, 31 and 2 times, against 8, 23 and 31 in Parts 22 to 24. Part 27's 31 came from rewriting its brief mid-film and from the flaky check. They read engine source in 73, 96 and 33 calls, against 42, 68 and 82 by the same count. They defined 51, 53 and 25 helpers of their own, against 24, 36 and 9 by the same count. Part 26 wrote its own contact sheet script, `dailies.py`, and ran it 39 times. Listening went from 2 to 4 steps a film to 13 to 27: the agents ran 52, 52 and 29 listening commands, and the episodes hold 80, 109 and 34 saved answers.

Every one of the 13 turns began with a step that checked for Goose's `list_functions` and `execute_javascript`. Goose appends about 800 characters to each of your messages telling the agent to use them, and a Codex session does not have them. Seven progress messages told you so.

### Phases

Phase boundaries come from the first CLI command of each kind, and minutes are active time. Round 1 is shown by phase, later rounds whole.

**Part 26**

| Phase | Active | Thinking | CLI | Other tools | Steps | Input | Images | CLI runs |
|---|---|---|---|---|---|---|---|---|
| R1 setup and reading | 1.0 | 1.0 | 0 | 0 | 5 | 0.1M | 2 | |
| R1 voices and take lock, still reading | 8.0 | 7.4 | 0.3 | 0.3 | 31 | 3.0M | 3 | 2 voices, 2 approve |
| R1 directing and previews | 4.0 | 3.4 | 0.0 | 0.6 | 21 | 3.1M | 4 | 5 compiles, 1 prep |
| R1 pre-checks and workprint | 10.3 | 9.1 | 0.8 | 0.4 | 55 | 11.1M | 9 | 2 pre-checks, 2 workprints, 1 failed, 2 compiles, 1 voices, 1 approve, 1 prep |
| R1 candidates and review | 14.3 | 9.7 | 4.4 | 0.1 | 70 | 6.5M | 21 | 2 candidates, 1 preview |
| R1 notes, gate and report | 2.8 | 2.2 | 0 | 0.6 | 14 | 2.1M | 0 | |
| R2 new lines, music, length | 14.1 | 11.1 | 1.8 | 1.1 | 70 | 11.5M | 12 | 1 voices, 1 approve, 1 prep, 2 previews, 2 candidates, 1 refused |
| R3 drive off sooner | 18.2 | 13.0 | 4.1 | 1.1 | 82 | 11.9M | 16 | 3 compiles, 8 previews, 1 failed, 1 candidate |
| R4 extras | 20.1 | 13.3 | 5.7 | 1.1 | 84 | 8.7M | 15 | 2 previews, 1 candidate |
| R5 release | 0.7 | 0.5 | 0 | 0.2 | 6 | 0.5M | 0 | release |

**Part 27**

| Phase | Active | Thinking | CLI | Other tools | Steps | Input | Images | CLI runs |
|---|---|---|---|---|---|---|---|---|
| R1 setup and reading | 1.5 | 1.5 | 0 | 0 | 8 | 0.3M | 0 | |
| R1 voices and take lock | 4.3 | 3.7 | 0.4 | 0.2 | 23 | 2.3M | 0 | 1 voices, 1 approve |
| R1 directing and previews | 4.6 | 4.2 | 0.1 | 0.3 | 19 | 2.7M | 2 | 2 compiles, 2 rehearsals, 1 prep |
| R1 pre-checks and workprint | 12.0 | 10.2 | 1.4 | 0.4 | 59 | 11.8M | 9 | 2 pre-checks, 1 refused, 2 workprints, 1 failed, 3 compiles, 3 rehearsals, 1 prep |
| R1 candidates and review | 25.7 | 16.3 | 8.6 | 0.8 | 126 | 14.0M | 35 | 4 candidates, 2 failed, 3 prep, 3 rehearsals |
| R1 notes, gate and report | 3.9 | 2.7 | 0 | 1.2 | 24 | 4.3M | 17 | |
| R2 a new story | 45.8 | 34.2 | 8.2 | 3.3 | 236 | 32.7M | 34 | 2 voices, 2 approve, 6 prep, 2 failed, 4 workprints, 3 failed, 3 candidates, 1 failed |
| R3 the dash | 8.2 | 4.9 | 2.5 | 0.8 | 40 | 9.1M | 6 | 1 voices, 1 approve, 1 candidate |
| R4 release | 2.3 | 1.6 | 0 | 0.7 | 12 | 2.2M | 0 | release |

**Part 28**

| Phase | Active | Thinking | CLI | Other tools | Steps | Input | Images | CLI runs |
|---|---|---|---|---|---|---|---|---|
| R1 setup and reading | 1.4 | 1.4 | 0 | 0 | 8 | 0.2M | 0 | |
| R1 voices and take lock | 3.0 | 2.5 | 0.5 | 0 | 16 | 1.3M | 0 | 1 voices, 1 approve |
| R1 directing and previews | 3.0 | 2.8 | 0.2 | 0 | 12 | 1.2M | 1 | 2 compiles, 1 rehearsal |
| R1 workprint, then more directing | 20.7 | 17.4 | 1.6 | 1.7 | 111 | 17.5M | 10 | 1 pre-check, 1 workprint, 1 voices, 1 approve, 7 compiles, 1 failed, 4 prep, 1 failed, 1 rehearsal, 1 preview |
| R1 candidates and review | 14.5 | 7.4 | 7.0 | 0 | 52 | 11.6M | 12 | 2 candidates |
| R1 notes, gate and report | 1.5 | 1.2 | 0 | 0.3 | 13 | 0.5M | 12 | |
| R2 one more line | 9.1 | 5.6 | 3.0 | 0.5 | 49 | 4.9M | 14 | 1 voices, 1 approve, 1 prep, 1 preview, 1 candidate |
| R3 approval with the wrong SHA | 0.4 | 0.3 | 0 | 0 | 4 | 0.6M | 0 | |
| R4 release | 0.8 | 0.6 | 0 | 0.2 | 7 | 1.0M | 0 | release |

The first workprint started 13.0, 10.8 and 7.4 minutes after kickoff, and the first candidate 23.3, 22.4 and 28.1 minutes after. Part 28 took its workprint early and did most of its directing after it, which is why that row is long.

### CLI commands, from each episode's `checks/cli/events.jsonl`

| Command | Part 26 runs, failed, minutes | Part 27 | Part 28 |
|---|---|---|---|
| `prepare N`, the quick pre-check | 2, 0 failed, 0.3 | 2, 1 refused, 0.3 | 1, 0 failed, 0.1 |
| `prepare N --candidate` | 6, 1 refused, 32.2 | 8, 3 failed, 39.4 | 3, 0 failed, 18.6 |
| `verify` full, run again after a passing candidate | 0 | 0 | 0 |
| `build workprint` | 2, 1 failed, 4.1 | 6, 4 failed, 9.8 | 1, 0 failed, 3.3 |
| `direct preview` and `rehearse` | 13, 1 failed, 4.4 | 8, 0 failed, 2.0 | 4, 0 failed, 1.9 |
| `direct compile` | 10, 0 failed, 0.4 | 5, 0 failed, 0.2 | 9, 1 failed, 0.6 |
| `build voices`, `approve`, `prep` | 11, 0 failed, 2.2 | 19, 2 failed, 6.3 | 11, 1 failed, 3.3 |
| **All logged runs** | **44, 3 failed, 43.5** | **48, 10 failed, 57.8** | **29, 2 failed, 27.8** |
| `listen` and `review --listen`, not in the event log | 52 commands, 10.7 | 52, 2 failed, 20.8 | 29, 3.6 |
| `gate`, not in the event log | 4 | 4 | 2 |
| `release` | 0.2 | 0.8 | 0.1 |

A candidate now does everything itself: six checks before the render, the render, twelve checks on the movie with five of them reused from a few minutes earlier, and the review packet. With little else running that took 232 to 338 s: 70 to 143 s of checks, 54 to 60 s for the render and the packet, and 103 to 139 s of checks on the movie. With all three films building it took 588 s: 156 to 227 s, 93 to 172 s and 260 to 320 s.

Inside the checks, the slowest step is still the face and eye screen, which runs only on candidates: 75 to 116 s with little else running and 154 to 225 s under load, 626, 632 and 391 s per film. Then come the model checks, 21 to 55 s and up to 116 s under load, and the gates with the clearance audit, 10 to 36 s and up to 46 s. The verify records add up to 1,595, 2,344 and 1,033 seconds, against 1,149 to 3,669. Reuse happens only inside one candidate. No step was reused from one build to the next, no run used `--changed`, and the `verify-inputs.toml` that would allow it is empty in all three episodes.

A workprint costs more than its name suggests. Part 28's took 197 s: 125 s for the same six checks, 16 s for the clearance audit, 17 s for the small render, and the rest for the review pages.

## Top time sinks, with evidence

1. **Rounds after the first, 52.4, 54.0 and 9.1 minutes.** Six notes, and none was about speech or clipping.
   * *Four changed the film itself.* Part 26's round 2 replaced "That's your case." with a longer question and added "Corporate wellness.", 14.1 min. Its round 3 put the car in motion at 42 s, 18.2 min. Both overturned lines under Fixed in the brief: the exact answer, and "Give NOPLNS a clean read before the rhyme's first subtitle or any movement of the coupe". Part 27's round 2 replaced the story, 45.8 min. Part 28's round 2 added one line, 9.1 min. Three of the four were about lines. You first saw the full script in the finished movie, because the brief quotes only the fixed lines and the agent drafts the rest.
   * *Two were house style.* Part 26's round 4 asked for walkers "so the city doesnt look lifeless", 20.1 min. `FILMMAKING.md` line 191 already says "An empty street feels unfinished", and the agent had read `engine/street_life.py` in round 1. By round 4 there were distant walkers in the drive, but the pavements were empty through the whole case scene. Part 27's round 3 removed a dash from one subtitle, 8.2 min. The rule against dashes did not exist until that note.
   * *Music and length rode along.* Parts 26 and 27 had no music in their briefs and both notes asked for it. The planner asks about music only "if the owner mentions music", `PLAN_NEXT.md` line 19. The 50 to 60 second rule was committed at 11:10 to 11:29, after both films' first cuts were built, so their 47.6 and 49.9 s cuts were under a limit their briefs never had.
   * *What was thrown away.* Part 27 spent 29.6 minutes, from its first candidate to its report, on a story the next note replaced. Part 26 spent 17.1 minutes the same way on a cut whose key line and ending then changed.
   * *A small note still costs a whole round.* One character in a subtitle took 8.2 min, 40 steps and 9.1M tokens. One added line took 9.1 min. That is better than the 18 to 31 minutes of Parts 23 and 24, but a round cannot be shorter than its candidate build, 4.4 to 9.8 min.
2. **Builds set the pace, and each round 1 built its review copy twice. 8.9, 17.1 and 4.7 minutes.** A workprint or candidate was running for 36.2, 49.0 and 21.9 of the active minutes. In every round 1 the first candidate passed all its checks, the agent looked through the finished movie at full size, found one small thing and ran the whole build again.
   * Part 26: the engine covered the ends of "dime" and "time" and an early camera pull made the parked car seem to move. Second candidate 449 s, 8.9 min from first pass to second.
   * Part 27: a fingertip came through the phone glass. Second candidate 261 s, 5.2 min. In round 2 it did it again for a clearer grip angle, after a candidate that had passed all 12 checks: 94 s lost to the flaky check, then 587 s, 11.9 min.
   * Part 28: a curtain bow crossed the embroidery in the last pan. The agent saw it at 12:33 and had to let the running build finish at 12:36 before starting over. Second candidate 261 s, 4.7 min.

   Each rebuild ran everything again. The review packet already knows what changed: "228 frames differ in shots marriage, wish, the sound is the same" for the dash, "278 frames differ in 9 of 29 shots, the sound is the same" for the extras. Five of the 13 passing candidates changed the picture only, with the sound byte for byte the same. Each still ran every check on the whole film, and the agents asked the listener again.
3. **Three films on one laptop, plus a tools session. About 10, 11 and 5 minutes per film.** See "Overlap costs" below. Candidates took a median 268 s with nothing else building and 588 s with all three building.
4. **Many small steps. 70.6, 79.3 and 39.3 minutes of thinking.** There were 438, 547 and 272 steps at a median of 6 to 7 seconds. 84, 143 and 90 of them only looked in on a running command, and the thinking after those looks came to 9.4, 18.7 and 11.7 minutes. Most of that fell inside builds, which take as long as they take, so this is first a token cost. The agent's own pace shows in the 49.7, 50.5 and 26.7 minutes with nothing logged running: reading, directing, probing and looking at frames, about 5 steps a minute.
5. **Compactions and the reading after them. About 10, 9 and 3 minutes.** The compactions themselves took 4.6, 4.8 and 1.3 minutes. After five of the seven the agent ran `corner status N --resume`, and after six it still opened the brief and the contract again, four times the skill and five times a guide as well: 18,000 to 63,000 characters each time, and one to two minutes before real work resumed. Part 28's came right after its second candidate, and it then repeated frame and listening checks it had just done. Part 27's third hit inside the release turn: 33 s of a 2.3 min release.
6. **Part 27's second round as a whole, 45.8 minutes.** From the note to the first candidate took 24.5 min: a brief rewrite that `corner prompt save` refused, new voices, a 135 s compaction, two failures of its own checks and three failed workprints. One workprint was refused in 6 s for the music path. Two were real catches by the clearance audit: supporting fingers 8.8 mm into the pistol against 8.0 allowed, then a costume join open 6.2 mm and the phone 46.1 mm into the shirt. Then came the second review copy, 11.9 min, and 3.8 min to report.
7. **Small frictions.**
   * The music path. Both films that added music were refused once with "input outside episode or shared roots audio/music/neon_drive_bed.wav". Part 26 cut a 2.9 s excerpt into its `media/` folder. Part 27 copied the 60 s file into the episode.
   * The approval mix-up. At 12:57 Part 27's SHA was pasted into Part 28's chat. The agent held the release, rightly, and the right approval came 4.6 min later.
   * The Goose tool note. 13 steps and about 1.5M tokens went on checking for tools a Codex session does not have.
   * Another session's uncommitted change. Part 27's first pre-check was refused because `tools/corner/release/cornerrelease/selection.py` had uncommitted changes. The agent told you and went on to the workprint, and the change was committed a minute later.
   * The flaky deep video check. It failed once, in Part 27 at 12:25 with three films building: "FlakyFailure Hypothesis generated(value=216)".

### Per film, the biggest sinks

**Part 26, 93.4 min.** Three rounds after the first, 52.4 min: two creative, one for the empty street. Five passing candidates, 32.2 min of build time, about 10 of it from overlap, and a second review copy in round 1. Three compactions, the first after 25 minutes. Tokens: its pictures carried 18.3M, 40% of what the conversation held, at 3,090 tokens each.

**Part 27, 108.2 min.** A second round that was a new film, 45.8 min. Eight candidates, three failed before rendering, 39.4 min of build time, about 11 from overlap. Two second review copies, 17.1 min. The most looks at running builds, 143 alone and 104 carried, and 20.8M tokens after them. A dash that cost 8.2 min and 9.1M tokens because the round ran at 206,000 to 242,000 tokens of context.

**Part 28, 54.4 min.** The cheapest film so far: a workprint that passed first time, no failed candidate, one short note. Its first candidate ran 589 s with the other two films, 5.4 min more than alone, and it waited 2.5 min on a build it already knew it would replace. 37% of its input came after looks at running commands. 4.6 min of your time went on the approval mix-up.

## Top token sinks, with evidence

Every step rereads the whole conversation, so tokens are roughly steps times context. Part 27's 79.5M is 547 steps at an average of 145,000 tokens. Almost all of it comes from cache.

**What each step was reacting to**

| Trigger | Part 26 | Part 27 | Part 28 |
|---|---|---|---|
| A look at a running command, and nothing else | 10.6M, 18% | 20.8M, 26% | 14.4M, 37% |
| A file read | 14.1M, 24% | 24.4M, 31% | 7.0M, 18% |
| A corner command result | 8.8M, 15% | 8.7M, 11% | 4.7M, 12% |
| An ad-hoc Python probe | 10.9M, 19% | 12.2M, 15% | 5.6M, 15% |
| Frames it looked at | 8.6M, 15% | 7.8M, 10% | 4.6M, 12% |
| A listening answer | 3.6M, 6% | 3.8M, 5% | 1.7M, 4% |
| Edits, your message | 2.1M | 1.8M | 0.7M |

Inside the read, probe and frame rows, another 11.9M, 16.1M and 5.0M came after work calls that also looked in on a build. The same count gives 8.1M, 12.3M and 16.5M after pure looks in Parts 22 to 24, 21 to 22%.

**What filled the conversation.** This is an estimate: the tokens each result added, times the later steps that reread it before the next compaction. The Parts 22 to 24 columns are recomputed with the same script, because I could not reproduce the totals printed in `AUDIT-22-25.md`. See the discrepancies.

| Content | Part 26 | Part 27 | Part 28 | Part 22 | Part 23 | Part 24 |
|---|---|---|---|---|---|---|
| File reads, guides and code | 13.4M, 29% | 25.8M, 44% | 14.7M, 51% | 9.2M | 18.9M | 22.4M |
| Images | 18.3M, 40% | 14.2M, 24% | 6.5M, 22% | 5.5M | 8.5M | 13.8M |
| Probe output | 6.4M | 7.0M | 1.5M | 6.4M | 6.4M | 7.5M |
| corner command output | 3.9M | 2.8M | 2.5M | 3.3M | 3.3M | 4.9M |
| Output of looks at running commands | 1.2M | 6.0M | 1.4M | 1.2M | 1.7M | 3.5M |
| Listening, edits, other | 1.9M | 1.7M | 1.9M | 0.7M | 0.3M | 0.6M |
| **Total carried** | **45.1M** | **57.5M** | **28.4M** | **26.4M** | **39.2M** | **52.7M** |
| Tokens added once | 641,000 | 556,000 | 292,000 | 283,000 | 436,000 | 568,000 |
| Added per active minute | 6,900 | 5,100 | 5,400 | 3,500 | 2,800 | 3,200 |

* **The conversation fills twice as fast.** Results added 5,100 to 6,900 tokens per active minute, against 2,800 to 3,500. The first compaction came after 25.0, 25.9 and 42.7 minutes, against 61.8, 43.5 and 58.8.
* **Images.** 82, 103 and 49 frames went into the conversation at a median of 3,090, 1,620 and 2,310 tokens each, against 1,490, 1,320 and 1,120 by the same count in Parts 22 to 24. Part 26's own `dailies.py` sheets ran up to 7,070 tokens.
* **Start-up reading.** The conversations held 37,000, 67,000 and 49,000 tokens at the first CLI command, against 57,000 to 60,000. But the agents now start voices before they finish reading. `CONTRACT.md`, `FILMMAKING.md`, `DIRECTING.md` and the skill are 78 KB together, about 20,000 tokens, and `DIRECTING.md` was opened in 25, 17 and 9 calls. The briefs were 7.0, 6.6 and 5.3 KB, against 9.6 to 14.4.
* **Reading after compactions.** 18,000 to 63,000 characters of brief, contract, skill and guides came back in after six of the seven compactions, about 70,000 tokens across the three films, each then reread by every later step.
* **Small rounds at a large context.** Part 27's dash round ran at 206,000 to 242,000 tokens a step and cost 9.1M, nearly twice Part 28's new-line round at 4.9M. Part 27's release cost 2.2M for 12 steps, against 0.5M for Part 26's, which started at 86,000.
* **Output.** 127,600, 141,800 and 70,400 tokens, against 77,100 to 151,000. The agents wrote 58, 68 and 32 progress messages, about 15,000, 16,000 and 7,000 characters. That is small.
* **The listener is not in these numbers.** Its model calls run on the same ChatGPT sign-in and leave no rollout. The episodes hold 80, 109 and 34 saved answers.

## Differences across Parts 26 to 28

**What was the same.** The same model and effort, CLI, engine, guides and brief template. In all three films no candidate failed after a render, the review copy of round 1 was built twice, the speech marks were listened to before review, nothing was reused between builds, a compaction was followed by re-reading, and every turn began by checking for Goose tools.

**What differed, and why.**

| | Part 26 | Part 27 | Part 28 | Why it matters |
|---|---|---|---|---|
| Film | 29 shots, 16 spoken lines, 51.1 s | 28 shots, 22 lines, 52.8 s | 27 shots, 16 lines, 52.3 s | Much alike this time |
| Scene code | 1,439 lines of Python and shader, 535 lines of cues | 937 and 339 | 908 and 967 | Part 26 built a street, two cases and its own sheet tool |
| Brief | 7.0 KB | 6.6 KB, rewritten to 5.0 KB in round 2 | 5.3 KB | All shorter than Parts 22 to 25 |
| Started | 10:33:08 | 10:33:20 | 11:58:05, with the length rule in the contract | Parts 26 and 27 ran side by side from the first second |
| Round 1 | 40.3 min | 52.0 min | 44.1 min | Part 27's two candidate failures and its 592 s build |
| First workprint | failed once, passed at 10:52 | failed once, passed at 10:50 | passed first time at 12:08 | |
| Your notes | new lines, music and length, then drive off sooner, then extras | a new story, then the dash | one new line | Each round cost 8 to 46 minutes |
| Later rounds, without release | 52.4 min | 54.0 min | 9.1 min | Still the biggest single difference between the films |
| Candidates | 6, 1 refused in 2 s | 8, 3 failed in 78 to 116 s | 3, none failed | Part 27's failures were clearance, a face out of view and the flaky check |
| Failed CLI runs | 3 of 44 | 10 of 48 | 2 of 29 | 11 of the 15 were real catches |
| Looks at running builds, alone and carried | 84 and 84 | 143 and 104 | 90 and 36 | Part 27 tailed the log beside nearly every read |
| Compactions | 3 | 3 | 1 | Parts 26 and 27 filled their first 245,000 tokens in 25 minutes |
| Images | 82, at 3,090 tokens | 103, at 1,620 | 49, at 2,310 | Part 26's sheets were twice the usual size |
| Listening commands | 52 | 52 | 29 | |
| Totals | 93.4 min, 438 steps, 58.6M in | 108.2 min, 547 steps, 79.5M in | 54.4 min, 272 steps, 38.8M in | |

Part 28 was cheap for the same reasons Part 22 was: one short note, a quick review, and a workprint that passed first time. Parts 26 and 27 each spent as long after round 1 as in it.

## Against Parts 22 to 25

### Did the fixes save time?

Yes, in round 1, in small rounds and at release. Not in tokens.

* **Round 1 fell by a third.** 40.3, 52.0 and 44.1 minutes against 54.1, 77.4 and 64.9 for the Codex films, a mean of 45.5 against 65.5. Setup took 1.0 to 1.5 minutes against 2.8 to 3.4. Nothing failed on the environment, which had cost Part 22 about 8 minutes. And no candidate failed after its render.
* **Late failures moved to the front.** Before, every first candidate failed on a late check after a 324 to 388 s render, 7 to 11 minutes each. Now the four candidate runs that stopped did so in 2, 78, 116 and 94 s, before any render, and the failure line named the cause and a `look:` command. The automatic clearance audit caught four real overlaps in Part 27, in three runs.
* **Checking once.** Nobody repeated the full verification, which had cost Parts 23 and 24 7.8 and 13.7 minutes of machine time. Pre-checks by hand fell from 13, 9 and 11 slow ones to 2, 2 and 1 quick ones, from 9.6 to 23.3 minutes of machine time to 0.1 to 0.3.
* **No defect rounds about speech.** The packet now lists "Lines to listen to", 5, 5 and 4 in the final cuts, and the agents asked the listener about them and much else. Parts 22, 24 and 25 each had a speech note.
* **Small notes got cheaper.** 8.2 and 9.1 minutes for the two smallest rounds, against 17.9 to 30.6 for one-line rounds before.
* **Release is nearly free.** 0.7, 2.3 and 0.8 minutes, against 4.3 and 5.2 clean, 14.6 under load and 25.8 with a re-render. `prepare` made 41 "Record Part N" commits on its own, so no release met uncommitted sources.
* **Tokens did not fall.** 58.6M, 79.5M and 38.8M, a mean of 59.0M against 54.5M. Steps per active minute rose from 3.5, 2.7 and 3.0 to 4.7, 5.1 and 5.0, and input per active minute from 0.45M, 0.36M and 0.41M to 0.63M, 0.73M and 0.71M.

### Did the recommended fixes land?

Mostly. The numbers are those of the ranked list in `AUDIT-22-25.md`.

| # | Recommendation | In place? | What Parts 26 to 28 show |
|---|---|---|---|
| 1 | Turn the speech check's marks into a listening list | Yes. `corner listen`, `fbe0421`, the timed clips of `82744cc`, and the packet's "Lines to listen to" | 52, 52 and 29 listening commands, and no speech note in any film |
| 2 | Stop the films competing for the laptop | No. No queue or limit, and the deep video check is still flaky | 588 s for three candidates at once against 268 s. One FlakyFailure. The process limit errors did not come back |
| 3 | Have Claude read less and keep later rounds in one chat | Not tested, no Claude film. `corner status N --resume` exists, `168b394` | The Codex agents ran it 11, 10 and 4 times and still read the brief and contract again after compactions |
| 4 | Run the late checks before the full render | Yes. `e8498a5`, `a4f4a9a`, `486f482` | No candidate failed after a render. Failure lines name the real cause |
| 5 | Check once, and give small notes a short path | Half. A candidate checks itself and reuses 5 of 12 steps inside one build. No reuse between builds and no short path | No repeat verification. A one-character fix still took 8.2 min |
| 6 | Commit before the final prep | Yes. `14cf7e0` | `prepare` commits the episode itself. No re-render at release |
| 7 | Fix git ownership and keep the laptop awake | Yes for git, `486f482`. The laptop did not sleep | No check failed on ownership. Part 26 still typed `safe.directory` 8 times from habit |
| 8 | Wait in the same step that starts a command | Half. Jobs detach and can be re-joined, and `DIRECTING.md` line 42 says there is no need to poll | The agents look in more often than before. No single wait passed 65 s |
| 9 | Give every preview a contact sheet and a motion summary | Yes. `4610c7e` | Rehearsal sheets were used. The agents still wrote 51, 53 and 25 helpers, and Part 26 its own sheet tool |
| 10 | Say in the brief what you want for music and strain | Half. The planner asks only if you mention music | Parts 26 and 27 had no music in the brief, and both drew a music note |
| 11 | Let `corner metrics` read Claude sessions and use Codex's clock | Yes. `9a8ff11`, `2befd9b` | Totals match the rollouts. Discovery is wrong for Part 26 and the poll count depends on a helper's name |
| 12 | Fix the stale help text | Yes. `4ffcb03` | The old board path is gone from the help. CLI source reads fell to 4 and 2 in Parts 26 and 28 |

### Overlap costs

| Candidate started | Film | Seconds | Also running |
|---|---|---|---|
| 10:56 | 26 | 323 | Part 27's two short failing candidates |
| 11:03 | 26 | 449 | Part 27's candidate and the tools session's test suites |
| 11:06 | 27 | 592 | Part 26's candidate and the test suites |
| 11:17 | 27 | 261 | the end of the test suites |
| 11:46 | 26 | 232 | nothing |
| 12:09 | 26 | 336 | Part 27's workprints, Part 28 directing |
| 12:19 | 27 | 338 | Part 28 directing |
| 12:26 | 26, 27 and 28 | 588, 587 and 589 | each other |
| 12:36 | 28 | 261 | nothing |
| 12:47 | 27 | 295 | Part 28's candidate for its last 45 s |
| 12:51 | 28 | 268 | Part 27's candidate for its first 45 s |

* **Builds.** The five candidates with no other build running took 232 to 338 s, median 268. The three that ran together took 588 s each, 2.2 times as long. Counting only the overlapped runs against that median, overlap added about 10, 11 and 5 minutes to Parts 26, 27 and 28.
* **It still pays to run films together.** Three candidates finished in 588 s side by side. One after another they would have taken about 800 s. The cost falls on each film's own clock, not on the morning as a whole: three films took 2 h 29 min of wall clock for 256 minutes of agent time.
* **The tools session did not pay.** Goose session `20261224_21` added the 50 to 60 second rule while Parts 26 and 27 were building. Between 11:03 and 11:18 it ran `test_direct` twice, 238 and 352 s, `test_video_check`, 160 s, and a production-cycle test, 779 s at low priority. Part 26's second candidate and Part 27's first passing one ran inside that window, at 449 and 592 s. Its rule then made both first cuts too short. It also used 17.9M tokens of the same weekly meter, and two read-only archive audits used 17.3M more.
* **Shared files.** Part 27's first pre-check was refused for another session's uncommitted change in the release tool.
* **Your side.** With three films in review within 20 minutes, one approval carried the wrong film's SHA.
* **No process limit errors.** "Cannot fork" and "Resource temporarily unavailable" broke about 14 runs in Parts 22 to 24. They do not appear in any log of these films.

So one old sink went, the rest shrank, and three took the lead: notes about the film itself, building the review copy twice, and the agents' new habit of watching their builds.

## Discrepancies found while checking

1. **Discovery is wrong for Part 26.** `corner metrics --discover 26` lists Goose `20261224_21`, the length-rule session, as production beside `20261224_18`, and its Codex thread `01a2a8fb` beside `01a2a8e6-30d8`. It also lists this audit's own Goose session under planning and this audit's Claude chat as a Claude production session. All of them mention "Part 26". `--discover 27` and `--discover 28` are right. `tools/corner/metrics/sessions.toml` has no entries after Part 25. The right ones are in the last recommendation. I did not write them.
2. **`corner metrics` undercounts Part 26's polls.** Its pattern looks for a helper called `poll`, `write_stdin` or a tail of `out/`. Part 26 named its helper `w` and re-joined builds with `--wait`, so it reports 14 poll calls, 2.6%, against 216 and 116, 40.7 and 45.8%, for Parts 27 and 28. My count for Part 26 is 168 calls that looked in on a running command.
3. **Thinking is not comparable with the earlier audits.** It is 72 to 76% here against 44 to 54% because the agents step through their builds instead of blocking on them. Compare the minutes with a build running, 36.2, 49.0 and 21.9.
4. **The "What filled the conversation" totals in `AUDIT-22-25.md` cannot be reproduced.** It prints 24.5M, 28.0M and 35.6M for Parts 22 to 24. The same definition gives me 26.4M, 39.2M and 52.7M. The other checks match that audit exactly: steps, tool calls, images, tokens, thinking minutes, the step-length table, and Part 24's 1,116 tokens per image. So the table above uses my numbers for both sets.
5. **Goose's usage ledger.** Its input column is still only the uncached part: 793,477, 724,722 and 373,504, exactly the rollouts' uncached input. Its output is 6 to 10% under. Its running totals, 57.9M, 78.9M and 38.6M, are now within 1.3% of the rollouts. Its cost estimates are $15.12, $15.68 and $9.08, and I did not check how they are priced.
6. **Part 27's archived brief is the rewritten one.** The archive holds "Sunday Dinner", 4,953 bytes. The brief the film was started from, "When I Nod", 6,649 bytes, is only in git, at `80979e0`.
7. **The length rule arrived mid-production.** Commits `cc05897` at 11:10, `0fc68b2` at 11:17 and `9b7e431` at 11:29, the last titled "Activate the 50–60 second Corner runtime checks after both candidate builds". Parts 26 and 27 were ready at 11:13 and 11:25 with 47.6 and 49.9 s.
8. **The flaky failure does not name its test.** The log says only "FlakyFailure Hypothesis generated(value=216) produces unreliable results". The harness in `tools/video_check.py` is already derandomized, so the instability is in what the test renders. Part 27's agent reproduced a differing pixel at the edge of a white shirt in the 180 pixel preview, while full-size renders of the same frames matched.
9. **Check reuse exists and is switched off.** `corner verify --changed` reuses a check whose declared inputs match, but builds never pass it, and `verify-inputs.toml` is empty in all three episodes.
10. **A size check counts saved cuts.** Part 27's agent reported that the source-size check counted 4,223 lines from saved workprints toward the episode's limit. I did not verify this.
11. **The guide's promise about waiting does not hold for Codex.** `DIRECTING.md` line 42 says a command "waits up to four minutes". No tool call in these films waited longer than 65 s, and no agent asked for more than 71 s, so the four-minute wait never happened in one step.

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
| Part 26 | 93.4 | 40.3 | 438 | 58.6 | 128 | 82 | 43.5 | 1 of 6, before the render | 2 quick | 13 | 5 |
| Part 27 | 108.2 | 52.0 | 547 | 79.5 | 142 | 103 | 57.8 | 3 of 8, before the render | 2 quick | 8 rehearsals | 4 |
| Part 28 | 54.4 | 44.1 | 272 | 38.8 | 70 | 49 | 27.8 | 0 of 3 | 1 quick | 4 | 4 |

The agents now work through their builds, so a few more measures are worth keeping from here on:

| Film | Steps per active min | Input per active min | Min with a build running | Looks at running commands, alone and carried | First compaction after | Candidate, alone and overlapped | Rounds after the first, min |
|---|---|---|---|---|---|---|---|
| Part 22 | 3.5 | 0.45M | not measured | 57 and 11 | 61.8 min | 203 s for Part 25, median 418 s overlapped | 23.4 |
| Part 23 | 2.7 | 0.36M | not measured | 89 and 12 | 43.5 min | | 61.1 |
| Part 24 | 3.0 | 0.41M | not measured | 117 and 11 | 58.8 min | | 108.0 |
| Part 26 | 4.7 | 0.63M | 36.2 | 84 and 84 | 25.0 min | 232 s, and 323 to 588 s | 52.4 |
| Part 27 | 5.1 | 0.73M | 49.0 | 143 and 104 | 25.9 min | 295 and 338 s, and 261 to 592 s | 54.0 |
| Part 28 | 5.0 | 0.71M | 21.9 | 90 and 36 | 42.7 min | 261 and 268 s, and 589 s | 9.1 |

Three cautions for measuring:

* **Check discovery by hand.** For Part 26 it named a session that only mentions the film, and the audit itself. Match on the kickoff text and the release turn.
* **Count looks at running commands by what the call does.** A helper's name says nothing. Count a poll with nothing typed, a `--wait` re-join, and a log tail or `date` while a job is running.
* **Compare like with like.** Parts 26 and 27 ran side by side for their whole length, and Part 28 joined for their second rounds. Part 26's 232 s candidate at 11:46 is the only clean solo timing, with Part 28's 261 s at 12:36 close to one. Both are slower than Part 25's 203 s because a candidate now carries the clearance audit and its own checks.

## Method and caveats

* **Sources, read-only.** Goose `sessions.db` for the sessions, your messages and their times. Codex rollouts in `~/.codex/sessions/2026/12/24/` for every model call, tool call, token count and compaction: `rollout-2026-12-24T10-33-07-01a2a8e6-30d8…`, `rollout-2026-12-24T10-33-20-01a2a8e6-61f7…` and `rollout-2026-12-24T11-58-05-01a2a933-f936…`. Each archived episode's `checks/cli/events.jsonl`, `build-*.log`, `prepare-*.log`, `verify-*.json`, `review-packet.md` and `listening.jsonl` for CLI timing, failures and listening. Git history for the fix commits, the rule commits and Part 27's first brief. Recall and `corner metrics --discover 26` to `28` to find the sessions. No `--write` and no `--episodes` run was made, and the only file written is this report.
* **Checked against the last audit.** The same scripts, run on Parts 22 to 24, give that audit's steps, tool calls, images, tokens, thinking minutes and step-length table exactly. The Parts 22 to 24 figures quoted "by the same count" come from those runs.
* **Active time.** The sum of Codex turn durations. No film slept, so this equals the wall clock of each turn.
* **Thinking against waiting.** The time from a tool result to the agent's next call is thinking and writing. The time from a call to its result is waiting, labelled by whichever CLI command the event log shows running, otherwise by the call's content. Listening, gate and release are not in the event log and are labelled from the nested commands.
* **Minutes with a build running** are the parts of each turn during which the event log shows a workprint or candidate in progress, whether or not the agent was blocked.
* **Step types.** One type per call, in this order: a corner command, only looking in on a running command, frames, listening, a probe, an edit, a read. A call that did real work and also looked in is counted under the work and flagged as "carried". Counts come from pattern matching on the Codex JavaScript and the shell commands inside it, so treat them as close, not exact.
* **Token triggers.** Each step's input is assigned to the kind of result just before it. "What filled the conversation" takes the rise in input from one step to the next, less that step's own output, and multiplies it by the steps left before the next compaction.
* **Overlap** compares candidates by what else the event logs and the other sessions' commands show running at the same time. It shows the direction, not an exact cost. Thirteen passing candidates are too few for more.
* **Savings below are estimates** from these three films: about 6 seconds and 130,000 to 160,000 input tokens per step, 4.4 to 9.8 minutes per candidate, and 8 to 46 minutes per extra round.
* **Rounding.** Totals can differ from their rows by 0.1 to 0.3 minutes.

## Ranked savings

Ranked by the active time each would save per film, with the token saving beside it. The estimates come from the measurements above.

| # | Change | Where | Saves per film | Effort |
|---|---|---|---|---|
| 1 | Show you the script before the expensive part, and settle music and house style up front | planning prompt, brief, contract | a notes round when it bites, 8 to 46 min and one of your reviews. 3 of 6 notes changed lines, 2 asked for music, 2 were house style | small |
| 2 | Look at full size before the first candidate | brief, skill, CLI | 5 to 9 min, the second review copy of round 1. 17 min in Part 27 | small |
| 3 | Rebuild and re-check only what changed | CLI, checks | 1.5 to 3 min per rebuild, 5 to 15 min per film. A one-character fix from 8 min to about 5 | medium |
| 4 | Slow the fill of the conversation | skill, previews, CLI | 3 to 8 min and 5 to 10M tokens: one or two compactions fewer and no re-reading after them | small |
| 5 | One look per build stage instead of one every 20 seconds | CLI, skill, guide | 7 to 14M tokens, an eighth to a quarter of the input, and 1 to 3 min | small |
| 6 | Keep tool work out of production windows, and fix the flaky deep check | session flow, checks | 2 to 5 min and a failed build when it bites | small |
| 7 | Make your music a shared input | CLI, guide | 1 to 3 min and a refused build per film with music | very small |
| 8 | Let a running film revise its brief | CLI | 1 to 2 min and about 30 reads of CLI source when a note rewrites the story | small |
| 9 | Drop the Goose tool note from Codex sessions | environment | half a minute and 0.5M tokens | trivial |
| 10 | Put the film's name in the approval line | brief, CLI | minutes of your time when films are in review together | trivial |
| 11 | Make `corner metrics` right for these films | CLI | no production time, but keeps every film measurable | small |

**1. Show you the script before the expensive part, and settle music and house style up front.** The rounds after the first cost 115.5 minutes across the three films, more than any other sink, and almost all of it traces to things you first learned from the finished movie.
   * *The script.* When the takes are locked, 3 to 5 minutes after kickoff, have the agent send you the whole script with each speaker and the running time, as a message that needs no reply, and carry on. A changed line then costs a retake, not a round. Part 27's agent already sent you one message mid-turn, so the channel works in a Codex session. Evidence: three of the six notes changed or added lines, 14.1, 45.8 and 9.1 min, and the same happened in Parts 23 and 24.
   * *Music.* Ask at planning every time. Today the planner asks only "if the owner mentions music". Parts 26 and 27 both drew a music note, and Part 24 did before them.
   * *House style.* A rule that lives only in prose gets missed. Put "a street has people in it" in the contract's list for "Before the owner sees a movie", and make the dash rule a shared subtitle check. Today it is one sentence in `CONTRACT.md` line 18 and a test Part 27 wrote for itself. Evidence: 20.1 and 8.2 min.
   * *Fixed means fixed, or say so.* Two of Part 26's notes overturned lines under Fixed. If a fixed staging is a guess, the planner can list it under Unresolved so the agent tries both.

   Paste-ready lines. For `PLAN_NEXT.md`:

   > Always ask about music: none, one of the owner's tracks in `audio/music`, or something new, and where it comes in. Write the answer under Fixed.

   For the shared "How to work" text of the brief:

   > When the takes are locked, send the owner the full script with each line's speaker and the running time, as a message that needs no reply. Keep working.

   For `CONTRACT.md`, under "Before the owner sees a movie":

   > A street or any other public place has at least two extras moving in it.

**2. Look at full size before the first candidate.** In every round 1 the agent found one small thing only after the candidate had passed, and built it again: 449, 261 and 261 s, and 94 plus 587 s more in Part 27's second round. Each thing could be seen on single frames or heard in the mix that already existed at workprint time: a fingertip through the phone glass, a bow over the embroidery as the camera settles, a camera pull on a parked car, the engine over "dime". A rehearsal of chosen frames takes about 15 seconds. Also give a running build a way to be stopped: Part 28 saw its problem at 12:33 and waited until 12:36 for a build it was going to replace, because nothing in the CLI cancels one. Evidence: 8.9, 17.1 and 4.7 min from the first passing candidate to its replacement. Paste-ready line for the brief or the skill:

   > Before the first candidate, look at one full-size frame of every shot and step through the last second of the film with subtitles on. Listen to the whole early cut once. Fix what you find, then build the candidate once.

**3. Rebuild and re-check only what changed.** Five of the 13 passing candidates changed the picture and left the sound byte for byte the same, and each ran all twelve checks on the whole film. The pieces are already there. `corner verify --changed` reuses a check whose declared inputs match, but builds never pass it and every episode's `verify-inputs.toml` is empty. The review packet works out which shots changed, but only after the build.
   * Declare inputs for the shared checks once, in the tool, so a build reuses the sound checks when the mix is unchanged and the model checks when the figures are.
   * Run the face and eye screen on the shots whose frames changed. It is the slowest step, 75 to 116 s a run and 626, 632 and 391 s per film.
   * When the packet says "the sound is the same", skip the listening. The listener already reuses a saved answer for the same question and sound, but after the dash and the extras the agents asked again in new words.
   * Keep it sound: a check is reused only when everything it reads is unchanged, and the approved movie still gets its full release check.

   Evidence: the dash took 295 s of build for 228 changed frames and no change in sound. The extras took 588 s. Verify records came to 1,595, 2,344 and 1,033 s.

**4. Slow the fill of the conversation.** The first 245,000 tokens were gone in 25 minutes in Parts 26 and 27.
   * Cap the pictures. A sheet 720 pixels wide costs about 1,100 to 1,500 tokens. Part 26's own sheets cost 3,090 at the median and up to 7,070, and its pictures made up 40% of what its conversation carried. Offer the built-in sheet at that size so no film writes its own.
   * After a compaction, read `corner status N --resume` and nothing else. Make it print the Fixed list and the open review findings so that is enough. Evidence: about 270,000 characters of brief, contract, skill and guides were read again after six compactions.
   * A note that arrives at a full conversation costs double. Part 27's dash round ran at 206,000 to 242,000 tokens a step. If you can, start a small note after a compaction, or let the agent's hand-off message say when the conversation is nearly full.

   Paste-ready line for the skill:

   > After a compaction, run `corner status N --resume` and go on from what it prints. Open the brief, the rules or a guide only for the one section you need.

**5. One look per build stage instead of one every 20 seconds.** The agents took 84, 143 and 90 steps that only looked in on a build, a median 16 to 21 seconds apart, and the steps after them used 10.6M, 20.8M and 14.4M tokens. Cutting those looks by two thirds saves about 7M, 14M and 10M. It saves little time, because a build takes as long as it takes.
   * Make the wait worth blocking on. Let `--wait 55` return early only when the stage changes, with one line: checks passed, movie written, movie checked, RESULT. Then nothing is gained by tailing the log.
   * Correct `DIRECTING.md` line 42 for Codex. It promises a four-minute wait, and no step in these films waited longer than 65 seconds.

   Paste-ready line for the skill:

   > While a build runs, do other work or wait with `--wait 55`. Do not tail the log, call `date` or poll more than once a minute. Four moments are worth a step: checks passed, movie written, movie checked, RESULT.

**6. Keep tool work out of production windows, and fix the flaky deep check.** Running three films side by side is worth its cost. Running test suites beside them is not: Part 26's and Part 27's candidates took 449 and 592 s during the tools session's tests, against 268. Its new length rule also turned two finished first cuts into short ones.
   * Run tool tests and rule changes before a batch of films starts or after it ends. If one must run, run all of it at low priority, as only the 779 s test was.
   * Let a new rule apply to films claimed after its commit.
   * Make the deep video check's failing property steady at preview size, and print the property's name. Evidence: one FlakyFailure in Part 27 under three-way load, 1.8 min, and three in Part 22.

**7. Make your music a shared input.** `tools/corner/cornerctl/inputs.py` line 44 allows inputs from the episode, `engine`, `kit` and `library`. Add `audio/music`, and say in `DIRECTING.md` how to lay one of your tracks under a scene. Evidence: both films with music were refused once. Part 26 saved an excerpt, and Part 27 copied the whole 11.5 MB file into its episode, where the archive now keeps it.

**8. Let a running film revise its brief.** `corner prompt save` refuses once production has begun. Part 27's agent read the CLI's source and called the brief generator from Python to honour "update the brief through Corner's prompt flow". Add a `corner prompt revise N` that rewrites the film half, keeps the shared half and keeps the old brief beside the new one. That also fixes the archive, which now holds only the rewritten brief.

**9. Drop the Goose tool note from Codex sessions.** Every message you send ends with about 800 characters about `list_functions` and `execute_javascript`. All 13 turns began with a step that looked for those tools, and seven progress messages told you they were missing. Paste-ready line for `.goosehints` or the shared half of the brief:

   > The note about Goose tools at the end of each message does not apply in this session. Use your own shell and do not check for those tools.

**10. Put the film's name in the approval line.** With three films in review, Part 27's SHA reached Part 28's chat, and the right approval took 4.6 more minutes. Have each review message end with the exact line to send back, film first:

   > To approve, reply: approve part28 496bf7011d3b9e49381d01bcbb852babef18c4d11d09f419945fef9667444a21

**11. Make `corner metrics` right for these films.**
   * Add the sessions. These are the correct ones for `tools/corner/metrics/sessions.toml`:

     ```toml
     [episodes.P26.sessions]
     goose.prod = ["20261224_18"]
     codex.prod = ["01a2a8e6-30d8-71f3-baa2-dfa66c97f598"]

     [episodes.P27.sessions]
     goose.prod = ["20261224_19"]
     codex.prod = ["01a2a8e6-61f7-7f42-8a88-cd7b2e539d58"]

     [episodes.P28.sessions]
     goose.prod = ["20261224_24"]
     codex.prod = ["01a2a933-f936-7f00-89ec-de8e015b121d"]
     ```
   * Make discovery match the kickoff text "Make The Corner Part N" and the release turn, not any mention of the part, and never list the session that is asking.
   * Count looks at running commands by what the call does, not by the helper's name.
   * Report steps per active minute, minutes with a build running and the time to the first compaction. They are the measures that moved most between Parts 22 to 24 and Parts 26 to 28.
