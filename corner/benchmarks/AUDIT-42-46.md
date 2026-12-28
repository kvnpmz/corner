# Production audit · The Corner Parts 42 to 46

Written 2026-12-26 from local records, with the tables filled in by `corner metrics --audit 42-46`. Production ran Dec 26 06:12 to Dec 26 08:19, local time. It is compared with Parts 37 to 41, [AUDIT-37-41.md](AUDIT-37-41.md). Every measure is defined in [AUDITING.md](../AUDITING.md).

Scope runs from each kickoff through the reply confirming release. The five chats and their five Codex records are listed below. Planning, helpers, audits and other development are excluded. The [scope check](#discrepancies-found-while-checking) required a correction to `tools/corner/metrics/sessions.toml`. No film or source record changed.

Times beside findings refer to the local clock in `/dev/shm/corner-cache/audit-42-46/partN.txt`. A part number and filename refer to `archive/corner/partN/`. All five films used the model of Parts 37 to 40. Part 41 was the one Claude film and took 141.9 active minutes, so where it matters the batch is also set against those four comparable films. Such figures are means of the per-film rows in the two reports.

## In short

* **A film took 73.0 active minutes, level with 73.3, but the comparable films took 56.1.** The last average carried one long Claude film. Against Parts 37–40, made with the same model, a film now needed 16.9 minutes more and reached first review after 64.9 minutes against 51.1 (comparison, both baseline tables).
* **Four of the five films were released under Part 40's title.** Every kickoff said “Implement Part N Above and Beyond”, the line used for Part 40 the day before with only the number changed. Parts 42, 44, 45 and 46 carry that title on their cards and scripts. Their briefs say Two Plates of Shrimp, Bus Fare, Last Seen and The Enchanted Room. Each agent saw the conflict in its first minute. Four followed the message, and only 43 kept the brief's title ([discrepancies](#discrepancies-found-while-checking)).
* **The extra time came after the first draft.** Kickoff to first draft took 18.8 minutes against 16.7 for Parts 37–40, and from there to review 46.1 against 34.4 (Differences in both reports). Three full copies failed only after the whole movie was drawn, three passing copies were replaced, and three more were redrawn for captions or one syllable (Drafts and full copies).
* **The early sound test paid off.** It stopped three films in 7, 11 and 17 seconds, before any picture was drawn (44, 45 and 43). No draft or copy failed on sound, against three late failures and 13.9 run minutes last time. Failed or stopped drafts fell from 21.6 to 14.5 run minutes (comparison).
* **At one rate a film cost $5.53, against $10.42 for the last batch and $5.00 for its four comparable films.** Output fell by half because no film wrote like Part 41 (comparison). Goose's own estimate tripled to $43.40 for almost the same input, so use the fixed rate.
* **Agents asked “is it done yet” more than ever.** Calls that only looked at a running command rose from 320 to 463, and the input after them from 51.55M to 72.68M (comparison). Part 44 kept its waits inside the call, made 34 such calls against 81 to 124, and was the quickest film with the most shots.
* **Directors said more in cues.** 90% of shots and 85% of cues start at a named moment, against 70% and 71%. Code touched 34% of output against 53%, and 39% for Parts 37–40 (comparison). Plates, a phone, a pistol and a poster were held by hand cues in 42, 44 and 45. A hand on a radio knob, a car window or a switch still took code in 43 and 46, and every film built the same car radio sound ([crew](#the-virtual-film-crew)).
* **First, stop a film taking the wrong title.** Then test for jumps and half-seen mouths before the full copy is drawn, and write down how subtitles show times and money, which cost Part 43 two note rounds. The [estimates below](#ranked-savings) say which changes make the crew more capable and which only make production cheaper.

## The films at a glance

|  | Part 42 | Part 43 | Part 44 | Part 45 | Part 46 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Film | Above and Beyond | Twelve Oh Six | Above and Beyond | Above and Beyond | Above and Beyond |
| Goose session | `20261226_20` | `20261226_19` | `20261226_17` | `20261226_16` | `20261226_18` |
| Thread | Codex `01a2b273-c742` | Codex `01a2b24d-8e6d` | Codex `01a2b244-de49` | Codex `01a2b244-601e` | Codex `01a2b245-4055` |
| Kickoff | Dec 26, 07:04:23 | Dec 26, 06:22:41 | Dec 26, 06:13:09 | Dec 26, 06:12:36 | Dec 26, 06:13:35 |
| Release reply | Dec 26, 08:19:20 | Dec 26, 07:48:52 | Dec 26, 07:18:02 | Dec 26, 07:32:42 | Dec 26, 07:50:08 |
| From kickoff to release, min | 75 | 86 | 65 | 80 | 97 |
| **Agent active, min** | **73.2** | **78.8** | **56.4** | **78.0** | **78.7** |
| Waiting for you between rounds, min | 1.8 | 7.3 | 8.5 | 2.0 | 17.9 |
| Rounds / your messages | 2 / 2 | 4 / 4 | 2 / 2 | 2 / 2 | 7 / 7 |
| Model | gpt-6.3-astra | gpt-6.3-astra | gpt-6.3-astra | gpt-6.3-astra | gpt-6.3-astra |
| Model steps | 352 | 279 | 223 | 357 | 393 |
| Tool calls, of them waits | 349, 75 | 274, 62 | 220, 0 | 354, 109 | 385, 117 |
| Input tokens | 50,826,200 | 37,624,213 | 31,170,064 | 51,493,106 | 57,360,671 |
| Of which cached | 99.17% | 99.13% | 98.93% | 99.31% | 99.25% |
| Uncached input | 422,905 | 326,087 | 333,826 | 353,544 | 429,168 |
| Output tokens, of them reasoning | 75,738, 16,229 | 53,091, 7,597 | 57,452, 9,392 | 62,858, 11,986 | 68,906, 12,476 |
| Context per step, mean / peak | 144,393 / 245,242 | 134,854 / 245,420 | 139,776 / 244,871 | 144,238 / 244,037 | 145,956 / 242,309 |
| Compactions, seconds | 139 | 96 | 110 | 95 | 100 |
| Images viewed | 92 | 50 | 47 | 46 | 65 |
| Logged commands, min | 44.7 | 43.9 | 30.4 | 48.4 | 50.5 |
| Queued for a free slot, min | 0 | 16.2 | 16.4 | 12.1 | 14.2 |
| Goose's cost estimate | $10.97 | $4.58 | $8.52 | $9.19 | $10.14 |

The weekly Codex meter read 11% at the start and 20% at the end. It counts all other use of the account too.

### Rounds

The gap is the wait for you before the round. Round one ends with the first review.

| Film · round | Local start → end | Gap min | Active min | Thinking min | Min with a build running | Steps | Input | Uncached | Output (reasoning) | Mean / peak context k | Compactions | Images |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 42 R1 · first review | 07:04:23 → 08:16:32 | — | 72.16 | 54.35 | 24.4 | 345 | 49.49M | 419,106 | 74,929 (16,135) | 143 / 245 | 1 | 92 |
| 42 R2 · release | 08:18:18 → 08:19:20 | 1.8 | 1.02 | 0.78 | 0 | 7 | 1.34M | 3,799 | 809 (94) | 191 / 193 | 0 | 0 |
| 43 R1 · first review | 06:22:41 → 07:18:56 | — | 56.25 | 28.60 | 16.4 | 205 | 32.49M | 228,736 | 39,954 (6,628) | 158 / 237 | 0 | 35 |
| 43 R2 · can you make the times show like as times in the … | 07:23:05 → 07:35:29 | 4.1 | 12.40 | 6.21 | 5.8 | 47 | 2.93M | 73,481 | 9,703 (669) | 62 / 245 | 1 | 8 |
| 43 R3 · okay but if it says 12 grand, it should show 12 grand, not … | 07:36:24 → 07:45:56 | 0.9 | 9.55 | 2.25 | 5.8 | 21 | 1.64M | 21,649 | 2,738 (282) | 78 / 92 | 0 | 7 |
| 43 R4 · release | 07:48:13 → 07:48:52 | 2.3 | 0.64 | 0.47 | 0 | 6 | 562,072 | 2,221 | 696 (18) | 94 / 95 | 0 | 0 |
| 44 R1 · first review | 06:13:09 → 07:08:46 | — | 55.62 | 36.93 | 22.0 | 218 | 30.66M | 330,794 | 56,863 (9,357) | 141 / 245 | 1 | 47 |
| 44 R2 · release | 07:17:18 → 07:18:02 | 8.5 | 0.74 | 0.49 | 0 | 5 | 505,155 | 3,032 | 589 (35) | 101 / 102 | 0 | 0 |
| 45 R1 · first review | 06:12:36 → 07:29:15 | — | 76.65 | 49.75 | 27.7 | 351 | 50.74M | 349,805 | 62,177 (11,977) | 145 / 244 | 1 | 46 |
| 45 R2 · release | 07:31:18 → 07:32:42 | 2.0 | 1.40 | 0.72 | 0 | 6 | 752,888 | 3,739 | 681 (9) | 125 / 127 | 0 | 0 |
| 46 R1 · first review | 06:13:35 → 07:17:35 | — | 64.00 | 45.52 | 26.8 | 325 | 45.47M | 368,087 | 60,544 (10,457) | 140 / 242 | 1 | 52 |
| 46 R2 · idont understand the part where he says, "You made me … | 07:21:04 → 07:21:12 | 3.5 | 0.14 | 0.14 | 0 | 1 | 140,497 | 632 | 145 (80) | 140 / 140 | 0 | 0 |
| 46 R3 · if my channel is getting monetized by youtube soon, can i … | 07:26:09 → 07:26:39 | 4.9 | 0.50 | 0.43 | 0 | 4 | 586,039 | 10,718 | 450 (7) | 147 / 151 | 0 | 0 |
| 46 R4 · okay. i just want to clarify the line " made me promise … | 07:27:38 → 07:40:40 | 1.0 | 13.03 | 6.80 | 5.4 | 55 | 9.55M | 46,013 | 6,852 (1,773) | 174 / 199 | 0 | 13 |
| 46 R5 · Okay. Great. I just have one question. What is the reason … | 07:46:17 → 07:46:26 | 5.6 | 0.15 | 0.15 | 0 | 1 | 199,769 | 369 | 143 (57) | 200 / 200 | 0 | 0 |
| 46 R6 · ok i approve, give me the hash | 07:48:32 → 07:48:38 | 2.1 | 0.10 | 0.10 | 0 | 1 | 200,087 | 321 | 114 (55) | 200 / 200 | 0 | 0 |
| 46 R7 · release | 07:49:21 → 07:50:08 | 0.7 | 0.79 | 0.57 | 0 | 6 | 1.21M | 3,028 | 658 (47) | 202 / 203 | 0 | 0 |

### Timelines, local time

**Part 42.** 07:04 **kickoff** · 07:05–07:13 voices 449 s · 07:13–07:14 voices 40 s · 07:13–07:14 rehearsal 33 s · 07:20–07:21 trial 62 s **no reason in its log** · 07:22–07:23 trial 78 s **no reason in its log** · 07:25–07:25 pre-check 24 s · 07:25–07:29 draft 215 s **clearance frame 1375: G.L and far overlap 9.5 mm, 53 edge crossings, deepest at (-0.098, …** · 07:26–07:27 rehearsal 21 s · 07:30–07:30 pre-check 27 s · 07:30–07:30 rehearsal 21 s · 07:30–07:34 draft 249 s **KeyError 'D'** · 07:31–07:32 rehearsal 24 s · 07:35–07:43 draft 479 s · 07:38–07:38 eyes 26 s · 07:42–07:43 rehearsal 21 s · 07:43–07:43 rehearsal 26 s · 07:46 compaction 139 s · 07:52–07:56 full copy 246 s · 08:07–08:12 full copy 274 s · 08:16 ready for you · 08:18 **release**

**Part 43.** 06:22 **kickoff** · 06:24–06:30 voices 206 s after 167 s queued · 06:31–06:31 rehearsal 1 s **no reason in its log** · 06:31–06:31 rehearsal 1 s **no reason in its log** · 06:32–06:32 rehearsal 2 s **no reason in its log** · 06:32–06:33 prep 3 s **direction: [Errno 2] No such file or directory: 'episodes/part43/assets.json'** · 06:33–06:34 rehearsal 37 s · 06:34–06:34 prep 17 s **encoded mix: speech versus pause level 8.263 dB (need > 10 dB, speech -17.785, pauses …** · 06:35–06:35 rehearsal 26 s · 06:35–06:36 prep 43 s · 06:35–06:36 trial 86 s **no reason in its log** · 06:37–06:38 pre-check 59 s · 06:38–06:44 draft 325 s after 13 s queued **suspect_exposure the picture is almost flat, or mostly crushed to black or white, frames …** · 06:45–06:45 rehearsal 37 s · 06:46–06:47 eyes 33 s · 06:47–06:47 rehearsal 23 s · 06:47–06:48 eyes 30 s · 06:47–06:48 prep 26 s · 06:50–07:02 draft 371 s after 301 s queued · 07:02–07:14 full copy 287 s after 458 s queued · 07:18 ready for you · 07:23 **can you make the times show like as times in the …** · 07:23 compaction 96 s · 07:26–07:27 voices 66 s · 07:28–07:33 full copy 346 s · 07:35 ready for you · 07:36 **okay but if it says 12 grand, it should show 12 grand, not …** · 07:37–07:38 pre-check 45 s · 07:38–07:45 full copy 346 s after 35 s queued · 07:45 ready for you · 07:48 **release**

**Part 44.** 06:13 **kickoff** · 06:15–06:23 voices 243 s after 246 s queued · 06:24–06:30 voices 21 s after 388 s queued · 06:31–06:31 prep 7 s **encoded mix: speech versus pause level 7.125 dB (need > 10 dB, speech -17.981, pauses …** · 06:31–06:31 pre-check 22 s · 06:31–06:33 draft 84 s **stopped** · 06:33–06:34 pre-check 45 s · 06:34–06:36 draft 0 s after 127 s queued **stopped** · 06:36–06:37 pre-check 41 s · 06:37–06:49 draft 584 s after 132 s queued · 06:37–06:38 eyes 49 s · 06:38–06:38 rehearsal 22 s · 06:51–07:03 full copy 649 s after 91 s queued · 06:51–06:52 eyes 15 s **no reason in its log** · 06:52–06:52 rehearsal 9 s **no reason in its log** · 06:52 compaction 110 s · 07:08 ready for you · 07:17 **release**

**Part 45.** 06:12 **kickoff** · 06:14–06:19 voices 300 s · 06:25–06:25 rehearsal 12 s **no reason in its log** · 06:26–06:26 rehearsal 14 s **no reason in its log** · 06:26–06:26 rehearsal 20 s **no reason in its log** · 06:27–06:27 rehearsal 23 s · 06:27–06:28 trial 69 s **no reason in its log** · 06:30–06:30 trial 20 s · 06:31–06:31 pre-check 11 s **encoded mix: speech versus pause level 8.382 dB (need > 10 dB, speech -17.271, pauses …** · 06:32–06:38 draft 403 s · 06:33–06:33 rehearsal 21 s · 06:39–06:39 voices 30 s · 06:40–06:41 eyes 63 s · 06:40–06:40 trial 25 s · 06:42–06:43 eyes 27 s · 06:43–06:45 full copy 0 s after 101 s queued **stopped** · 06:46–06:46 rehearsal 32 s · 06:46–06:46 trial 20 s · 06:47–06:52 full copy 292 s after 56 s queued **large_changes the picture jumps inside a shot, frames 1525 to 1526. See corner review 45 …** · 06:54–06:55 voices 46 s · 06:56–07:09 full copy 466 s after 361 s queued **bill: check visible jaw and mouth pixels** · 07:07 compaction 95 s · 07:11–07:12 eyes 90 s · 07:11–07:11 rehearsal 34 s **no reason in its log** · 07:11–07:12 trial 67 s · 07:12–07:13 rehearsal 40 s · 07:13–07:17 full copy 232 s after 13 s queued · 07:20–07:21 prep 26 s · 07:21–07:25 full copy 268 s · 07:29 ready for you · 07:31 **release**

**Part 46.** 06:13 **kickoff** · 06:15–06:26 voices 199 s after 473 s queued · 06:31–06:31 approve 1 s **P: add an adapter to craft.CAST** · 06:32–06:39 draft 417 s after 41 s queued · 06:32–06:32 eyes 5 s **no reason in its log** · 06:32–06:34 trial 69 s · 06:33–06:34 eyes 61 s · 06:40–06:41 rehearsal 41 s · 06:40–06:41 eyes 46 s · 06:40–06:41 trial 65 s · 06:42–06:48 full copy 237 s after 104 s queued **large_changes the picture jumps inside a shot, frames 905 to 907. See corner review 46 …** · 06:42–06:42 eyes 23 s · 06:42–06:42 rehearsal 22 s · 06:42–06:43 trial 55 s · 06:48–06:49 rehearsal 52 s · 06:49–06:56 full copy 367 s · 06:54 compaction 100 s · 06:58–06:59 voices 59 s · 07:01–07:02 trial 90 s · 07:01–07:02 rehearsal 44 s · 07:03–07:13 full copy 588 s after 22 s queued · 07:17 ready for you · 07:21 **idont understand the part where he says, "You made me …** · 07:21 ready for you · 07:26 **if my channel is getting monetized by youtube soon, can i …** · 07:26 ready for you · 07:27 **okay. i just want to clarify the line " made me promise …** · 07:28–07:29 voices 60 s · 07:30–07:30 rehearsal 28 s · 07:31–07:32 rehearsal 41 s · 07:32–07:39 full copy 324 s after 83 s queued · 07:40 ready for you · 07:46 **Okay. Great. I just have one question. What is the reason …** · 07:46 ready for you · 07:48 **ok i approve, give me the hash** · 07:48 ready for you · 07:49 **release**

## Where the active time went

| Activity, minutes | Part 42 | Part 43 | Part 44 | Part 45 | Part 46 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Agent thinking and writing its next step | **55.1 · 75%** | **37.5 · 48%** | **37.4 · 66%** | **50.5 · 65%** | **53.7 · 68%** |
| Of that, compaction | 2.3 | 1.6 | 1.8 | 1.6 | 1.7 |
| Waiting on full copies that failed | 0 | 0 | 0 | 6.9 | 3.0 |
| Waiting on full copies that passed | 5.3 | 14.2 | 5.5 | 6.3 | 11.2 |
| Waiting on quick pre-checks | 0.1 | 1.1 | 1.1 | 0 | 0 |
| Waiting on drafts that failed or were stopped | 0.8 | 0.8 | 0.3 | 0 | 0 |
| Waiting on drafts that passed | 2.4 | 5.2 | 3.9 | 0.6 | 0.4 |
| Waiting on previews and rehearsals | 3.2 | 1.9 | 0.6 | 1.7 | 2.2 |
| Waiting on voices, take lock and prep | 2.0 | 1.2 | 0.6 | 1.6 | 1.4 |
| Waiting on the queue for a free slot | 0 | 11.2 | 3.4 | 5.8 | 2.1 |
| Waiting on the listener | 0.9 | 2.0 | 1.0 | 1.4 | 1.8 |
| Waiting on scene trials and eye checks | 0.9 | 0.3 | 0.3 | 0.6 | 0.7 |
| Waiting on the gate | 0.1 | 0.2 | 0.3 | 0.1 | 0.2 |
| Waiting on the release | 0.1 | 0.1 | 0.2 | 0.5 | 0.1 |
| Waiting on everything else: own scripts, frames, reads, short looks | 2.2 | 3.1 | 1.8 | 1.9 | 1.7 |
| **Total** | **73.2** | **78.8** | **56.4** | **78.0** | **78.7** |
| Steps while a draft or full copy ran | 122 · 21.01M | 63 · 9.32M | 81 · 11.97M | 101 · 15.72M | 133 · 21.45M |

Thinking is time outside a tool call, including writing, model latency and compaction. Waiting is time inside one, charged to the job it was for, builds first.

**What the calls were for.** Labels come from a rule. On the two hand-labelled batches it agreed on 94.0% and 98.5% of calls.

| Calls by main purpose | Part 42 | Part 43 | Part 44 | Part 45 | Part 46 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Reads | 113 | 92 | 76 | 100 | 98 |
| Pure looks | 101 | 81 | 34 | 123 | 124 |
| Corner commands | 67 | 49 | 51 | 46 | 53 |
| The agent's own checks | 19 | 17 | 25 | 18 | 17 |
| Frames | 19 | 20 | 22 | 29 | 46 |
| Listening | 15 | 9 | 4 | 20 | 33 |
| Edits and other | 15 | 6 | 8 | 18 | 14 |
| Shell commands / ended with an error | 364 / 26 | 294 / 26 | 272 / 29 | 263 / 24 | 419 / 26 |

### Phases

Active minutes · of them thinking · steps · input.

| Phase | Part 42 | Part 43 | Part 44 | Part 45 | Part 46 |
| --- | ---: | ---: | ---: | ---: | ---: |
| R1, setup and reading | 1.3 · 1.2 · 7 · 192,362 | 1.4 · 1.3 · 7 · 202,402 | 1.9 · 1.7 · 9 · 272,044 | 1.6 · 1.4 · 7 · 236,168 | 2.1 · 1.9 · 8 · 245,352 |
| R1, voices and take lock | 8.2 · 6.7 · 37 · 3.42M | 7.4 · 6.8 · 33 · 3.07M | 16.0 · 13.2 · 67 · 8.30M | 11.2 · 9.3 · 39 · 4.21M | 16.4 · 14.5 · 80 · 10.84M |
| R1, directing and previews | 11.5 · 9.4 · 52 · 7.31M | 5.9 · 4.1 · 34 · 4.46M | 0.2 · 0.1 · 2 · 334,147 | 5.9 · 5.5 · 34 · 4.82M | 0.3 · 0.3 · 4 · 691,753 |
| R1, drafts and more directing | 27.0 · 21.8 · 141 · 25.42M | 25.0 · 12.3 · 95 · 16.78M | 20.2 · 12.6 · 85 · 17.32M | 12.2 · 11.0 · 81 · 14.74M | 10.0 · 9.4 · 70 · 13.76M |
| R1, full copies and review | 20.0 · 11.6 · 80 · 8.28M | 12.4 · 1.8 · 16 · 3.38M | 12.3 · 6.2 · 36 · 2.78M | 42.5 · 20.4 · 172 · 24.59M | 31.2 · 17.1 · 143 · 17.21M |
| R1, notes, gate and report | 4.1 · 3.7 · 28 · 4.87M | 4.2 · 2.3 · 20 · 4.60M | 5.0 · 3.0 · 19 · 1.65M | 3.3 · 2.2 · 18 · 2.15M | 4.0 · 2.3 · 20 · 2.71M |
| R2 | 1.0 · 0.8 · 7 · 1.34M | 12.4 · 6.2 · 47 · 2.93M | 0.7 · 0.5 · 5 · 505,155 | 1.4 · 0.7 · 6 · 752,888 | 0.1 · 0.1 · 1 · 140,497 |
| R3 |  | 9.5 · 2.2 · 21 · 1.64M |  |  | 0.5 · 0.4 · 4 · 586,039 |
| R4 |  | 0.6 · 0.5 · 6 · 562,072 |  |  | 13.0 · 6.8 · 55 · 9.55M |
| R5 |  |  |  |  | 0.1 · 0.1 · 1 · 199,769 |
| R6 |  |  |  |  | 0.1 · 0.1 · 1 · 200,087 |
| R7 |  |  |  |  | 0.8 · 0.6 · 6 · 1.21M |

### Commands

| Runs / failed or stopped / minutes | Part 42 | Part 43 | Part 44 | Part 45 | Part 46 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `prepare N`, quick pre-check | 3 / 0 / 1.1 | 4 / 0 / 2.2 | 3 / 0 / 1.8 | 2 / 1 / 0.4 | 1 / 0 / 0.3 |
| `prepare N --candidate`, full copy | 2 / 0 / 8.7 | 3 / 0 / 16.3 | 1 / 0 / 10.8 | 5 / 3 / 21.0 | 4 / 1 / 25.3 |
| `build N workprint`, draft | 3 / 2 / 15.7 | 2 / 1 / 11.6 | 3 / 2 / 11.1 | 1 / 0 / 6.7 | 1 / 0 / 6.9 |
| `direct N` preview, rehearse, compile | 38 / 0 / 7.1 | 15 / 3 / 4.1 | 5 / 1 / 1.0 | 23 / 4 / 6.5 | 12 / 0 / 5.2 |
| `build N` voices, approve, prep | 7 / 0 / 8.7 | 12 / 2 / 6.9 | 4 / 1 / 4.6 | 8 / 0 / 7.3 | 8 / 1 / 5.9 |
| `direct N` trial, eyes, where, levels | 6 / 2 / 3.3 | 5 / 1 / 2.8 | 2 / 1 / 1.1 | 9 / 1 / 6.6 | 8 / 1 / 6.9 |
| **All in the event log** | **59 / 4 / 44.7** | **41 / 7 / 43.9** | **18 / 5 / 30.4** | **48 / 9 / 48.4** | **34 / 3 / 50.5** |
| `direct N check`, outside the log | 4 / 1 / 0.2 | 1 / 1 / 0 | 1 / 0 / 0.2 | 1 / 1 / 0.1 | 4 / 1 / 0.3 |
| `listen`, `review --listen`, outside the log | 25 / 0 / 12.6 | 16 / 0 / 4.1 | 10 / 1 / 3.5 | 24 / 0 / 8.6 | 34 / 1 / 11.0 |
| `review N`, outside the log | 0 | 3 / 0 / 0.1 | 7 / 0 / 1.7 | 1 / 1 / 0 | 1 / 1 / 0 |
| `gate N`, outside the log | 2 / 0 / 0.1 | 3 / 0 / 0.2 | 1 / 0 / 0.3 | 1 / 0 / 0.1 | 3 / 0 / 0.2 |
| `release N`, outside the log | 1 / 0 / 0.1 | 1 / 0 / 0.1 | 1 / 0 / 0.2 | 1 / 0 / 0.5 | 1 / 0 / 0.1 |

| Checks inside builds | Part 42 | Part 43 | Part 44 | Part 45 | Part 46 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Groups before the movie / with it | 5 / 2 | 4 / 3 | 2 / 1 | 5 / 4 | 5 / 4 |
| Groups that failed | 2 | 0 | 0 | 2 | 1 |
| Steps reused from an earlier group | 10 | 15 | 5 | 18 | 18 |
| Minutes in all | 19.4 | 17.4 | 16.1 | 17.6 | 22.9 |
| Slowest three, s | video-deep 447, video-normal 246, production-gates 219 | video-deep 227, video-normal 172, production-models 171 | video-deep 304, video-normal 202, production-models 153 | production-screen 252, production-gates 227, production-models 186 | production-screen 406, production-gates 262, production-models 225 |

## Top time sinks, with evidence

These are overlapping views of production. Round times include work alongside jobs. Run times exclude the queue. Only the waiting rows above estimate how long a tool held the agent up.

1. **Three films kept working for 53.4 minutes after a copy had passed** (Differences: 20.0 in 42, 11.8 in 45, 21.6 in 46). The mean from first pass to hand-over is 12.5 minutes, against 5.7 for Parts 37–40 (same row in both reports). In 42 the full-size picture showed Gus's fingers barely catching the plate rims (07:57:21). Eleven rehearsals followed (07:57:53–08:06:12) and a second copy of 274 seconds. In 46 the sound-only listener twice took the sailor for the volunteer (06:58:15). Two lines were rewritten and recorded, and a 588-second copy replaced the passing one. In 45 one syllable was too quiet (07:20:21), and a 268-second copy redrew a picture that came out identical (07:26:16). Parts 43 and 44 handed over 4.2 and 5.0 minutes after their first pass. Each fix made the film better. Each also cost a whole new copy.
2. **Notes took 35.9 active minutes** (Rounds). Part 43 spent 21.9 of them on how subtitles show figures. It took 12.40 minutes to show “12:06” and “$6000” (07:23:05), then 9.55 because “12 grand” had become “12000” (07:36:24). Each round ran a 346-second full copy although only caption text had changed. The agent found the sound identical both times (07:33:34 and 07:45:26). Part 46 spent 13.03 minutes on one line the owner found unclear, with a new take and a 324-second copy (07:27:38). Its four other messages were questions, answered in 0.9 minutes together.
3. **Three full copies failed only after the movie was drawn, 25.3 minutes from request to result** (16.6 run and 8.7 queued, build table). Agents were blocked on them for 9.9 minutes (Activity). In 46 Mom rose too fast and the picture jumped at frames 905–907 (06:42:24, read at 06:49:34). In 45 a new close-up camera was fixed to the poster and turned with the paper, frames 1525–1526 (06:47:09, read at 06:54:00). Both changes came after the draft. Neither agent scanned the changed shot in motion until the copy had failed (46 at 06:48:36, 45 at 06:56:24). Then 45's next copy failed because a cut left Gus's mouth in view for seven frames of “Your treat” (06:56:10–07:09:57, explained at 07:11:47). Part 40 failed the same way on “Medal” in the last batch.
4. **Queueing blocked agents for 22.5 minutes** (sum of Activity queue row) out of 59.0 in line (comparison). Part 43 lost 11.2. Its second draft waited 301 seconds from 06:50:59 while Part 44's later request took the slot that came free at 06:52:58. Its full copy waited 458 seconds from 07:02:18 while Part 46's later request started at 07:03:47. Meanwhile the two drawing slots spent 16.6 minutes on copies that failed after drawing, 14.1 on passing copies that were then replaced, and 16.0 on copies redrawn for captions or one syllable (build table, sinks 1 to 3).
5. **Part 42 started into a busy machine and lost two drafts** (Glance: kickoff at 07:04, 51 minutes after the others). Its first voice job took 449 seconds for 84.8 seconds of speech, 5.3 seconds per second against 1.4 to 3.1, while two other films' full copies were drawing (First voice jobs, build table). A grip change at 07:24:05 was not tried again, and the next draft failed after 215 seconds with Gus's left hand through a plate rim (07:25:48). The one after failed after 249 seconds because a dance pose was applied to the host while he was out of the scene (`KeyError 'D'` at 07:30:41, explained at 07:36:09). Its first passing draft began 31.3 minutes after kickoff and its first full copy 48.0, the latest of the five (Differences).
6. **The other failed and stopped drafts ran 6.8 minutes and held agents up very little** (build table: 325 + 84 + 0 seconds). All failed drafts together blocked agents for 1.9 minutes (Activity). Part 43's draft ran 325 seconds before the exposure test caught three dark frames of the radio before it lights (06:38:29, frames 282–284). The agent understood it by 06:40:26, while that draft still ran. Part 44 stopped two drafts itself, one after 84 seconds and one before it started, when it saw a cuff through the phone and a pistol out of reach (06:31:38 and 06:34:28, explained at 06:36:42).

**Drafts and full copies.** A result in words is the first reason in the job's own log.

| Asked for | Film · round | Result | Seconds | To drawing / to movie / to result, s | Shared with one / two others, s | Other films building |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| 06:31:38 | 44 R1 draft | stopped | 84 | no movie | 62 / 0 | 45 draft |
| 06:32:00 | 45 R1 draft | pass | 403 | 206 / 84 / 114 | 403 / 0 | 44 draft, 46 draft |
| 06:32:21 | 46 R1 draft | pass | 417 after 41 queued | 246 / 83 / 88 | 417 / 0 | 43 draft, 44 draft, 45 draft |
| 06:34:28 | 44 R1 draft | stopped | 0 after 127 queued | no movie | 0 / 0 | 45 draft, 46 draft |
| 06:37:46 | 44 R1 draft | pass | 584 after 132 queued | 459 / 35 / 91 | 584 / 0 | 43 draft, 45 copy, 46 copy |
| 06:38:29 | 43 R1 draft | suspect_exposure the picture is almost flat, or mostly crushed to black or white, frames 282 to 284. See corner review 43 --frames 282:285:1 --sheet … | 325 after 13 queued | 274 / 42 / 9 | 325 / 0 | 44 draft, 46 draft |
| 06:42:24 | 46 R1 full copy | large_changes the picture jumps inside a shot, frames 905 to 907. See corner review 46 --frames 904,905,906,907 --sheet | 237 after 104 queued | 144 / 64 / 29 | 237 / 0 | 44 draft, 45 copy |
| 06:43:28 | 45 R1 full copy | stopped | 0 after 101 queued | no movie | 0 / 0 | 44 draft, 46 copy |
| 06:47:09 | 45 R1 full copy | large_changes the picture jumps inside a shot, frames 1525 to 1526. See corner review 45 --frames 1524,1525,1526 --sheet | 292 after 56 queued | 192 / 78 / 23 | 282 / 0 | 44 draft, 46 copy |
| 06:49:53 | 46 R1 full copy | pass, replaced, next started 7.4 min later | 367 | 181 / 62 / 123 | 367 / 0 | 44 copy, 45 copy |
| 06:50:59 | 43 R1 draft | pass | 371 after 301 queued | 181 / 50 / 140 | 371 / 0 | 44 copy |
| 06:51:27 | 44 R1 full copy | pass, handed over 5.0 min later | 649 after 91 queued | 403 / 70 / 176 | 649 / 0 | 43 draft, 45 copy, 46 copy |
| 06:56:10 | 45 R1 full copy | bill: check visible jaw and mouth pixels | 466 after 361 queued | 179 / 97 / 190 | 465 / 0 | 44 copy, 46 copy |
| 07:02:18 | 43 R1 full copy | pass, handed over 4.2 min later | 287 after 458 queued | 30 / 165 / 92 | 287 / 0 | 45 copy, 46 copy |
| 07:03:25 | 46 R1 full copy | pass, handed over 4.0 min later | 588 after 22 queued | 206 / 87 / 296 | 588 / 0 | 43 copy, 45 copy |
| 07:13:22 | 45 R1 full copy | pass, replaced, next started 4.0 min later | 232 after 13 queued | 128 / 50 / 55 | 68 / 0 | 43 copy |
| 07:21:29 | 45 R1 full copy | pass, handed over 3.3 min later | 268 | 120 / 50 / 98 | 9 / 0 | 42 draft |
| 07:25:48 | 42 R1 draft | clearance frame 1375: G.L and far overlap 9.5 mm, 53 edge crossings, deepest at (-0.098, 1.211, -0.172), over the 4.0 mm allowed | 215 | no movie | 86 / 0 | 43 copy, 45 copy |
| 07:28:05 | 43 R2 full copy | pass, handed over 1.6 min later | 346 | 183 / 71 / 92 | 268 / 0 | 42 draft |
| 07:30:41 | 42 R1 draft | KeyError 'D' | 249 | no movie | 249 / 0 | 43 copy, 46 copy |
| 07:32:28 | 46 R4 full copy | pass, handed over 1.4 min later | 324 after 83 queued | 133 / 52 / 139 | 273 / 0 | 42 draft |
| 07:35:41 | 42 R1 draft | pass | 479 | 324 / 61 / 94 | 479 / 0 | 43 copy, 46 copy |
| 07:38:40 | 43 R3 full copy | pass, handed over 0.9 min later | 346 after 35 queued | 198 / 88 / 60 | 265 / 0 | 42 draft |
| 07:52:24 | 42 R1 full copy | pass, replaced, next started 11.3 min later | 246 | 142 / 52 / 52 | 0 / 0 | — |
| 08:07:49 | 42 R1 full copy | pass, handed over 4.1 min later | 274 | 145 / 50 / 79 | 0 / 0 | — |

**First voice jobs.**

| First voice job | Asked for | Queued, s | Seconds | Speech recorded, s | Seconds per second of speech | Recording at the same time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Part 42 | 07:05:39 | 0 | 449 | 84.8 | 5.3 | — |
| Part 43 | 06:24:04 | 167 | 206 | 107.8 | 1.9 | — |
| Part 44 | 06:15:04 | 246 | 243 | 96.6 | 2.5 | — |
| Part 45 | 06:14:10 | 0 | 300 | 97.3 | 3.1 | — |
| Part 46 | 06:15:39 | 473 | 199 | 146.1 | 1.4 | — |

**Thinking before each call.**

| Before each call, calls · minutes | Part 42 | Part 43 | Part 44 | Part 45 | Part 46 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Under 10 s | 259 · 26.5 | 233 · 23.3 | 168 · 17.8 | 292 · 28.6 | 322 · 32.3 |
| 10 to 30 s | 79 · 19.1 | 35 · 8.7 | 43 · 10.5 | 52 · 12.5 | 56 · 13.8 |
| 30 to 60 s | 9 · 5.6 | 5 · 3.4 | 6 · 4.5 | 6 · 3.9 | 5 · 3.8 |
| 1 to 3 min | 2 · 3.6 | 1 · 1.7 | 3 · 4.3 | 4 · 5.1 | 2 · 2.8 |
| Median, s | 6.8 | 6.2 | 7.1 | 6.1 | 6.3 |
| Median before short answers with 0 / 1 / 2 / 3+ jobs of the batch running, s | 5.4 / 4.6 / 5.1 / 6.3 | 3.7 / 5.1 / 4.8 / 5.8 | 5.4 / 5.4 / 4.9 / 6.3 | 4.0 / 5.1 / 4.8 / 6.2 | 4.7 / 4.7 / 5.3 / 5.9 |

## Top token sinks, with evidence

The first table says what each step was answering. The second says what filled the conversation. They describe the same input and must not be added.

1. **Checking progress prompted 72.68M input, more than reading** (comparison, pure looks table). 30.90M followed looks that found the job still running, and 28.55M looks whose answer was already waiting. 89 looks were back within five seconds with the job still running, against 59. Four agents launched commands with a wait of 10 ms or less, 183 times in all (43 in 42, 34 in 43, 47 in 45, 59 in 46, counted in the Codex records), and stored polling helpers of their own (42 at 07:06:29, 43 at 06:30:01). Part 44 stored a 30-second wait at 06:17:37, made no separate wait call, and used 5.76M after looks against 12.16M to 18.99M in the others.
2. **Reading prompted 63.13M** (sum of file-read row). Reads in the first 20 steps were carried along for 57.98M, 11.60M a film against 9.94M for Parts 37–40 (carry table, last report). Every agent opened engine source and earlier films before its first voice job. Part 44 read Parts 33 and 37 and a worked example at 06:14:08–06:14:24. Part 42 read the hand and pose source and Parts 15 and 38 at 07:06:29–07:07:42. They opened `corner help` as well, not instead.
3. **Corner answers prompted 38.38M, and pictures were carried for 33.88M** (sum of command row, carry table). These are two sides of the same work. Part 46 looked at frames in 46 calls and carried pictures for 11.39M, 26% of its conversation. Part 42 viewed 92 images, the most (Glance).
4. **Output fell by more than half and no longer drives the price.** The batch wrote 318,045 tokens against 685,851, with reasoning at 57,680 against 285,450 (comparison). Against the four comparable films a film wrote 63,609 tokens against 50,702, a quarter more, in 28% more steps (Glance in both reports). At the fixed rate output is $12.72 of the $27.65.

| What each step was answering, input | Part 42 | Part 43 | Part 44 | Part 45 | Part 46 |
| --- | ---: | ---: | ---: | ---: | ---: |
| A look at a running command, nothing else | 17.07M · 34% | 12.16M · 32% | 5.76M · 18% | 18.70M · 36% | 18.99M · 33% |
| A file read | 14.53M · 29% | 11.03M · 29% | 9.83M · 32% | 14.09M · 27% | 13.65M · 24% |
| The answer of a Corner command | 8.87M · 17% | 6.64M · 18% | 7.22M · 23% | 7.41M · 14% | 8.24M · 14% |
| A check of the agent's own | 3.27M · 6% | 2.39M · 6% | 3.73M · 12% | 2.45M · 5% | 2.76M · 5% |
| Frames viewed | 2.60M · 5% | 3.02M · 8% | 2.94M · 9% | 3.89M · 8% | 6.19M · 11% |
| A listening answer | 1.96M · 4% | 1.39M · 4% | 421,445 · 1% | 2.55M · 5% | 4.72M · 8% |
| An edit, your message or a fresh summary | 2.52M · 5% | 997,583 · 3% | 1.26M · 4% | 2.38M · 5% | 2.81M · 5% |

| What filled the conversation, tokens × steps that carried them | Part 42 | Part 43 | Part 44 | Part 45 | Part 46 |
| --- | ---: | ---: | ---: | ---: | ---: |
| File reads, guides and code | 25.09M · 65% | 18.99M · 67% | 15.86M · 66% | 21.30M · 55% | 23.52M · 53% |
| Pictures and what came with them | 8.90M · 23% | 3.51M · 12% | 2.72M · 11% | 7.36M · 19% | 11.39M · 26% |
| Output of the agent's own checks | 217,568 · 1% | 1.04M · 4% | 457,787 · 2% | 725,893 · 2% | 666,989 · 2% |
| Output of Corner commands | 1.83M · 5% | 3.34M · 12% | 4.07M · 17% | 4.67M · 12% | 5.48M · 12% |
| Output of looks at running commands | 1.24M · 3% | 1.41M · 5% | 595,989 · 2% | 2.45M · 6% | 2.02M · 5% |
| Listening, edits, other | 1.29M · 3% | 178,558 · 1% | 244,546 · 1% | 2.57M · 7% | 1.29M · 3% |
| **All carried** | **38.57M** | **28.47M** | **23.95M** | **39.07M** | **44.37M** |
| Of it, reads in the first 20 steps | 12.79M | 12.95M | 9.34M | 11.29M | 11.61M |
| Tokens added once / per active minute | 337,944 / 4,618 | 262,106 / 3,325 | 265,574 / 4,713 | 283,988 / 3,639 | 351,311 / 4,463 |
| Context when the first voice job began / ended | 47k / 114k | 42k / 112k | 51k / 128k | 60k / 104k | 58k / 149k |
| Context when the first draft began / ended | 167k / 180k | 146k / 174k | 168k / 178k | 159k / 191k | 174k / 210k |
| First step after each pause, input / uncached | 189k / 0.5k | 238k / 0.5k, 71k / 0.4k, 93k / 0.3k | 100k / 0.5k | 124k / 0.5k | 140k / 0.6k, 141k / 0.3k, 151k / 0.3k, 200k / 0.4k, 200k / 0.3k, 200k / 0.3k |

| Pure looks · input of the step after them | Part 42 | Part 43 | Part 44 | Part 45 | Part 46 |
| --- | ---: | ---: | ---: | ---: | ---: |
| The command was still running | 46 · 7.35M | 30 · 4.71M | 10 · 1.89M | 54 · 8.31M | 57 · 8.64M |
| Its answer had already been there | 38 · 6.87M | 27 · 4.04M | 7 · 1.16M | 51 · 7.73M | 56 · 8.75M |
| The look waited until the answer came | 17 · 2.86M | 24 · 3.40M | 17 · 2.71M | 18 · 2.66M | 11 · 1.60M |
| **All pure looks** | **101 · 17.07M** | **81 · 12.16M** | **34 · 5.76M** | **123 · 18.70M** | **124 · 18.99M** |
| Of them, back within 5 s with the job still running | 24 | 6 | 0 | 29 | 30 |
| Work that also looked | 52 | 60 | 84 | 52 | 66 |

## The virtual film crew

Corner should let an agent direct, and take the technical filmmaking off its hands. Custom code is no fault in itself. A new place, prop or joke may well need some, and less code never makes up for a weaker film.

**Holding things is now mostly said in cues.** Part 42 carried two plates on `tray` hand cues. Part 44 held its phone with `handset`. Part 45 held a pistol in both hands and pinched a poster in eleven hand cues (`pistol`, `brace`, `pinch`, `open`, `hang`). Parts 42 and 44 opened the worked examples before they started (`corner help holds` at 07:06:04 and 06:15:11). In the last batch three of five films handled objects without a hand cue. Here it is two, 43 and 46 (Said in cues, kinds of cue).

**Those two show where cues stop.** Everything in 43 happens in the coupe: a key in the lock, a reach from the wheel to the radio knob, a phone lifted while it buzzes, a switch that raises the window, a bottle held up. `in_car` seats the riders again after the cues have run, so the film solved each arm in `blocking.py`, 131 lines, and copied the knob reach from Part 41 at 06:27:07. In 46 the interviewer rests his hands on the table and presses a recorder switch twice. Cues have a `tap` grip and a `table` rest. The agent read the hand solver's source at 06:16:34–06:16:46 and had written `interview.py` by 06:21:31. It first opened the guide's section on hands at 06:58:41.

**Timing by name is back.** 147 of 164 shots and 291 of 343 cues start at a named moment, 90% and 85% against 70% and 71% (Said in cues, comparison). No film saved its cut as frame numbers this time. Part 42 is lowest at 24 of 33 and 32 of 57, because its opening has no lines. The arrival and the walk in are timed by frame (`cues.json`, shots at 0, 50 and 84, walks at 119).

**Eight shots needed a programmed camera, for two jobs.** Parts 43 and 45 fix the camera to a thing in a hand, the phone (43 `blocking.py:53`) and the poster (45 `blocking.py:65`, four shots), as 37 did with its phone. Part 44 follows the coupe as it drives (`blocking.py:17` and `:26`). The poster camera first turned with the paper and failed a full copy (time sink 3). A camera that rides on a held thing is missing from the engine.

**Every film built the same car radio.** All five play one of the owner's songs through the coupe's speaker, filter it and lower it under the lines, each in its own code (42 `mix.py:14`, 43 `mix.py:19`, 44 `mix.py:90`, 45 `mix.py:38`, 46 `mix.py:41`). Two of the three early sound failures were the radio too loud between lines (43 at 06:35:25, 44 at 06:31:50). All five also used the effects kit. It offers room, traffic, knock, cloth and paper ([sound.py](../engine/sound.py#L261)). So 43 and 46 made their own switch click, as 37 and 39 had, and 44 made gravel steps without opening the ready-made footsteps.

**The stage is still set by hand.** Every `stage` joins the same shader sources, makes the look and uploads the coupe and its palette. Every `prepare` has the same loop that turns the visible cast into layers. It is the loop inside [`studio.scene`](../engine/ensemble/studio.py#L66), which serves one fixed set without the car. Parts 42, 43 and 45 opened that file and still wrote their own. The three hooks come to 198 lines over the five films (largest pieces).

For the verdicts I compared the archived bodies with `corner help holds`, `corner help studio.scene`, the grips and rests that cues accept, the effects in `sound.py` and what each agent had opened. A verdict applies to the repeated job in this batch. A shared name or maths call alone is weak evidence.

**Said in cues.** Counted from each film's saved cues and voices.

| Said in cues | Part 42 | Part 43 | Part 44 | Part 45 | Part 46 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shots / starting at a named moment | 33 / 24 | 31 / 29 | 37 / 35 | 36 / 34 | 27 / 25 |
| Cameras fixed / built-in move / own code | 27 / 6 / 0 | 28 / 1 / 2 | 34 / 1 / 2 | 30 / 2 / 4 | 24 / 3 / 0 |
| Cues / at a named moment | 57 / 32 | 52 / 48 | 81 / 68 | 70 / 64 | 83 / 79 |
| Kinds of cue | look 19, feel 14, hand 6, move 4, walk 3, place 3, nod 3, expression 2, glance 1, blink 1, phrase 1 | feel 22, look 17, walk 3, nod 3, blink 3, place 2, lean 1, almost 1 | look 33, feel 25, walk 5, nod 3, place 3, blink 3, settle 3, move 3, hand 2, lean 1 | feel 26, look 23, hand 11, nod 4, blink 4, lean 1, settle 1 | feel 34, look 16, lean 8, phrase 8, place 6, nod 5, blink 5, almost 1 |
| Cues with settings of their own | 53 | 38 | 78 | 70 | 83 |
| Actors / placed by the engine / with idle life | 4 / 4 / 4 | 2 / 2 / 2 | 4 / 4 / 4 | 2 / 2 / 2 | 4 / 4 / 4 |
| Named moments, marks, surfaces, props | moments 4, props 2 | moments 8 | moments 6, props 1 | moments 3, marks 1, props 2 | moments 2, marks 2 |
| Lines / takes tried | 21 / 53 | 26 / 54 | 27 / 57 | 26 / 59 | 22 / 58 |
| Engine and kit modules its code uses | business, directions, look, model, motion, sound | business, directions, look, model, motion, sound, street | business, directions, marv_pistol, model, motion, registry, screening, sound | directions, look, marv_pistol, model, motion, sound | art, business, directions, look, model, sound |

**Left to the film.** Counted lines in the functions through which the engine lets a film do more than it does by itself.

| Counted lines in the engine's hooks | Part 42 | Part 43 | Part 44 | Part 45 | Part 46 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Movement and pose | 12 (pose) | 19 (base, pose) | 19 (pose) | 12 (pose) | 5 (pose) |
| Contact and things in hands | 22 (details) | 3 (floor) | 2 (floor) | 25 (details) | 0 |
| Costume and cast | 29 (paint, cast, dress) | 0 | 41 (paint, cast, dress) | 0 | 60 (paint, cast, dress, fit) |
| Camera | 0 | 3 (camera) | 5 (camera) | 12 (camera) | 0 |
| Stage, light and drawing | 46 (inputs, prepare, stage, draw) | 55 (inputs, stage, prepare, draw) | 49 (inputs, stage, prepare, draw) | 38 (inputs, stage, prepare, draw) | 28 (stage, prepare, draw) |
| Sound | 39 (reflection, design) | 59 (repair, levels, reflection, design) | 77 (levels, reflection, design) | 51 (levels, process, design) | 31 (repair, levels, reflection, design) |
| Own checks | 75 (check_stems, check) | 67 (check, check_stems) | 71 (check, check_stems, check_eyes, review) | 51 (check, check_stems) | 66 (check, check_stems) |

**Own code.** Lines and copies are counted. The split by purpose is an estimate that agreed with hand labels on 95% of lines.

| Own code, counted lines | Part 42 | Part 43 | Part 44 | Part 45 | Part 46 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Files / physical lines | 9 / 746 | 7 / 772 | 7 / 749 | 7 / 628 | 8 / 679 |
| **Counted lines, Python + shader files** | **620 + 32** | **570 + 89** | **639 + 0** | **511 + 35** | **540 + 46** |
| Of them, also in an earlier film | 0 | 132 (Part 37, Part 41) | 20 (Part 23) | 0 | 47 (Part 34) |
| Estimate: scenery and props | 277 | 212, 130 new | 194 | 257 | 258, 211 new |
| Estimate: costume and cast | 31 | 0 | 20 | 0 | 44 |
| Estimate: light and shaders | 32 | 89 | 25 | 35 | 46 |
| Estimate: movement | 27 | 38 | 22 | 51 | 25 |
| Estimate: handling | 98 | 71, 61 new | 84 | 16 | 42 |
| Estimate: camera | 0 | 3 | 5 | 12 | 0 |
| Estimate: sound | 44 | 74, 63 new | 83 | 59 | 50 |
| Estimate: stage setup | 59 | 91, 62 new | 71 | 53 | 44 |
| Estimate: checks | 84 | 81 | 135, 115 new | 63 | 77 |

**Writing code.** Counted by the rule used since Part 26. These calls also contain planning, looking and testing, so their share is what programming touched, not what it cost.

| Writing code | Part 42 | Part 43 | Part 44 | Part 45 | Part 46 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Calls that changed film code + other calls with Python | 23 + 21 | 12 + 16 | 12 + 24 | 16 + 18 | 14 + 18 |
| **Their output tokens, share of all output** | **24,381 · 32%** | **16,637 · 31%** | **25,270 · 44%** | **19,596 · 31%** | **23,594 · 34%** |
| In round one | 24,381 of 74,929 | 15,476 of 39,954 | 25,270 of 56,863 | 19,596 of 62,177 | 23,379 of 60,544 |
| Minutes before those calls | 11.8 | 7.4 | 11.3 | 10.6 | 10.3 |
| Calls that changed only the script, cues or voices, output | 16 · 7,825 | 7 · 4,830 | 7 · 4,688 | 11 · 5,965 | 10 · 2,722 |

**Helpers more than one film wrote for itself,** since Part 26. Small ones count as the same when they wrap the same calls, whatever a film named them. Verdicts are *missing from the engine*, *in the engine but hard to find*, *in the engine and needlessly rebuilt*, or *right to be the film's own*.

| Helper | Films | Lines in all | What makes them the same | Engine function of that name | Verdict |
| --- | ---: | ---: | --- | ---: | --- |
| `brush`, `folder`, `phone`, `wave` | 26, 32, 40, 43 | 19 | `np.sin` | `players.brush` | Right to be the film's own. They share only a sine. In 43 it is the phone trembling in the hand as it buzzes (`blocking.py:45`). The repeated job is the camera that rides on that phone, see above. |
| `air`, `noise` | 37, 43, 44 | 6 | `sound.air` | `sound.air`, `texel_tex.noise`, `textures.noise` | Right to be the film's own. Two-line shorthands that call the engine's `sound.air` with the film's own length and colour (43 `mix.py:42`, 44 `mix.py:20`). |
| `button`, `foot` | 37, 43, 44 | 14 | `np.exp, np.sin, s.add, sound.clock` | — | Missing from the engine. 43 makes the click of a pressed button from scratch (`mix.py:78`), as 37 did, and the kit has no click. 44's gravel step (`mix.py:33`) is a different case. `footsteps` exists under Ready-made pieces, and the agent never opened that section. |
| `prop` | 27, 37, 45 | 48 | same name | — | Right to be the film's own. In 45 it moves the sidearm and the poster along the story's path (`blocking.py:23`) while eleven hand cues hold them. The hook is doing its job. |
| `radio` | 37, 41, 43 | 65 | same name | — | Missing from the engine. Second audit with this verdict. All five films here filter a song to a dashboard speaker and lower it under lines, whatever they call it (42 `mix.py:14`, 43 `mix.py:19`, 44 `mix.py:90`, 45 `mix.py:38`, 46 `mix.py:41`). Leave the song, the level and the moment to the director. |
| `arm`, `support` | 36, 44 | 6 | `hands.spec` | `gate.support`, `street_life.arm`, `wardrobe.arm` | Right to be the film's own. In 44 it is a shorthand inside the hug that turns a hand target by the actor's rotation (`staging.py:40` in `rescue`). A two-person embrace belongs to this story. |
| `brace`, `tap` | 26, 42 | 10 | `hands.touching` | — | Right to be the film's own. In 42 it plants the palms on the knees in the dance (`blocking.py:19`). Only the call to `hands.touching` matches 26. |
| `button` | 32, 46 | 6 | same name | — | Right to be the film's own. In 46 it is the travel of the recorder's switch cap (`interview.py:125`), in 32 a prop mesh. The finger that presses it is under `pose` below. |
| `finger`, `tip` | 42, 43 | 5 | `hands.drawn, hands.rig.tip` | — | Missing from the engine. Both ask where the drawn fingertip is, so a check can prove it stays on the plate rim or the knob (42 `craft.py:37`, 43 `craft.py:62`). The last audit asked for this shared distance. `rehearse --contacts` reports overlap only, and zero can mean a gap. |
| `metal`, `switch` | 39, 46 | 12 | `np.exp, np.sin, sound.air, sound.clock` | — | Missing from the engine. A short metallic click (46 `mix.py:25`), the same job as `button` in 43 above. Four films since Part 37 have made one by hand (37, 39, 43, 46). |
| `pane` | 37, 43 | 4 | same name | — | Missing from the engine. Both say how far the coupe's side window is up at a frame (43 `blocking.py:31`). It belongs with `raised_glass` below, as a window that opens on a cue. |
| `pistol` | 40, 44 | 20 | same name | — | Right to be the film's own. In 44 it is the path of a guest's pistol through a warning shot, the lift and the kick (`blocking.py:33`). The two-handed hold beside it is built in code from the cue grips `pistol` and `brace` (`staging.py:100`), which 45 said in cues. The record does not say why. |
| `raised_glass` | 37, 43 | 42 | same name | — | Missing from the engine. 43 took Part 37's way of drawing the cabin through a partly raised window (`staging.py:28`). 132 of its lines are also in 37 and 41 (Own code). A window fitting would remove this and `pane`. |

**The largest new pieces that are not scenery.** Same verdicts.

| Piece | New lines | Where | Estimated purpose | Verdict |
| --- | ---: | --- | --- | --- |
| `check` | 244 | Part 42 [67](../../archive/corner/part42/craft.py#L24) · Part 43 [57](../../archive/corner/part43/craft.py#L22) · Part 44 [36](../../archive/corner/part44/craft.py#L21) · Part 45 [37](../../archive/corner/part45/craft.py#L15) · Part 46 [47](../../archive/corner/part46/craft.py#L17) | checks | Right to be the film's own. Each asserts its own story order and contacts: fingers on the plate rims in 42, a fingertip on the knob in 43, both hands on the pistol in 45, the finger on the switch in 46. Share the fingertip distance (`finger`, `tip` above). |
| `design` | 199 | Part 42 [36](../../archive/corner/part42/mix.py#L14) · Part 43 [38](../../archive/corner/part43/mix.py#L36) · Part 44 [73](../../archive/corner/part44/mix.py#L18) · Part 45 [35](../../archive/corner/part45/mix.py#L34) · Part 46 [17](../../archive/corner/part46/mix.py#L50) | sound | Right to be the film's own. All five use the effects kit. The arrival, the shot, the steps and the recorder are each film's own sound and timing. Separate out the car radio and the click above. |
| `prepare` | 98 | Part 42 [21](../../archive/corner/part42/staging.py#L57) · Part 43 [21](../../archive/corner/part43/staging.py#L72) · Part 44 [30](../../archive/corner/part44/staging.py#L204) · Part 45 [15](../../archive/corner/part45/staging.py#L118) · Part 46 [11](../../archive/corner/part46/staging.py#L36) | stage setup | Missing from the engine. All five repeat the cast loop of `studio.scene` almost word for word, with shadows under the feet in 42, 43 and 45. Around it sit the film's own props, such as 43's handset and 44's pistol and keys, which should stay. A cast loop a film can call would cover nearly all of 46's eleven lines. |
| `midnight.glsl` | 89 | Part 43 [89](../../archive/corner/part43/midnight.glsl#L1) | light and shaders | Right to be the film's own. The night of this story: fireworks as broad pools of reflected light, the glow of the phone, the raised window (`midnight.glsl:1–12`). |
| `check_stems` | 57 | Part 42 [8](../../archive/corner/part42/craft.py#L15) · Part 43 [10](../../archive/corner/part43/craft.py#L84) · Part 44 [6](../../archive/corner/part44/craft.py#L59) · Part 45 [14](../../archive/corner/part45/craft.py#L55) · Part 46 [19](../../archive/corner/part46/craft.py#L70) | checks | Missing from the engine. Second audit with this verdict, and now every film from 38 to 46 has one. Each tests silence or level over a span and a hit on a named frame. `direct levels` reports levels and cannot assert. Keep the thresholds local. |
| `pose` | 56 | Part 42 [12](../../archive/corner/part42/staging.py#L17) · Part 43 [8](../../archive/corner/part43/staging.py#L18) · Part 44 [19](../../archive/corner/part44/staging.py#L173) · Part 45 [12](../../archive/corner/part45/staging.py#L13) · Part 46 [5](../../archive/corner/part46/staging.py#L16) | handling | Missing from the engine. 43's hook sends the riders through the in-car reaches of `blocking.py` (`staging.py:18`). 46's seated press is the one case in the engine but hard to find, a `tap` cue with a `table` rest. The dance in 42 and the hug in 44 should stay. |
| `stage` | 54 | Part 42 [13](../../archive/corner/part42/staging.py#L80) · Part 43 [9](../../archive/corner/part43/staging.py#L53) · Part 44 [8](../../archive/corner/part44/staging.py#L194) · Part 45 [13](../../archive/corner/part45/staging.py#L103) · Part 46 [11](../../archive/corner/part46/staging.py#L23) | stage setup | Missing from the engine. Same verdict as the last audit. Each one joins the coupe, people and shadow shaders with the film's own, makes the look and uploads the coupe and palette. 44 wraps that in its own `lighting`. `studio.scene` does it for a set without the car. The sets and lettering after that are the film's. |
| `draw` | 46 | Part 42 [10](../../archive/corner/part42/staging.py#L95) · Part 43 [13](../../archive/corner/part43/staging.py#L95) · Part 44 [9](../../archive/corner/part44/staging.py#L236) · Part 45 [8](../../archive/corner/part45/staging.py#L135) · Part 46 [6](../../archive/corner/part46/staging.py#L49) | stage setup | Right to be the film's own. Six to thirteen lines that pick the shot's set and pass the film's own lights: the phone glow and window pass in 43, the drive in 44, the muzzle flash in 45, the recording lamp in 46. |

## Differences between the films

|  | Part 42 | Part 43 | Part 44 | Part 45 | Part 46 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shots, lines, seconds | 33, 21, 57.8 | 31, 26, 59.9 | 37, 27, 59.3 | 36, 26, 56.4 | 27, 22, 59.9 |
| New lines of own code | 652 | 527 | 619 | 546 | 539 |
| Round one, min | 72.2 | 56.3 | 55.6 | 76.7 | 64.0 |
| Kickoff to first draft / first full copy, min | 21.4 / 48.0 | 15.8 / 39.6 | 18.5 / 38.3 | 19.4 / 30.9 | 18.8 / 28.8 |
| Drafts failed or stopped | 2 of 3 | 1 of 2 | 2 of 3 | 0 of 1 | 0 of 1 |
| Full copies failed or stopped | 0 of 2 | 0 of 3 | 0 of 1 | 3 of 5 | 1 of 4 |
| Passing copies replaced in round one | 1 | 0 | 0 | 1 | 1 |
| First passing copy to hand-over, min | 20.0 | 4.2 | 5.0 | 11.8 | 21.6 |
| Your notes, rounds and min | 0, 0 | 2, 21.9 | 0, 0 | 0, 0 | 5, 13.9 |
| Pure looks / work that also looked | 101 / 52 | 81 / 60 | 34 / 84 | 123 / 52 | 124 / 66 |

**The quickest film had the most shots.** Part 44 took 56.4 active minutes for 37 shots, 27 lines and four actors. Parts 43, 45 and 46 each took about 78 (Glance). The stories do not explain 22 minutes. Bus Fare has a hug, a warning shot and a car driving off.

**Failures explain most of it.** Part 44 stopped two bad drafts itself within 84 seconds. It looked through its passing draft, changed the opening, the watch and the overhead angle, and then ordered one full copy, which passed (06:51:27). Part 45 lost three of five copies and spent 42.5 minutes in its full-copy phase (Phases). Part 46 lost one copy and replaced another. Part 42 lost two drafts and replaced a copy (time sinks 1, 3 and 5).

**Notes explain the rest for two films.** Part 43 reached review in 56.3 minutes, level with 44, then spent 21.9 on two notes about figures in subtitles. Part 46 added 13.9, nearly all on one unclear line. Parts 42, 44 and 45 had no notes.

**Load fell unevenly.** Part 43 lost 11.2 minutes to the queue, the others 0 to 5.8 (Activity). Part 42 started 51 minutes late beside two running copies, and its first voices took 449 seconds.

**The way of waiting differed too.** Part 44 waited inside its calls and made 34 pure looks in 223 steps. The others made 81 to 124 in 279 to 393. The records cannot say how much of its lead that explains, because it also had the fewest failures.

## Against Parts 37 to 41

Both batches were measured by the same rules. They differ in size, stories, load and tools, so read the last column with the first five rows.

| Measure | Parts 37 to 41, 5 films | Parts 42 to 46, 5 films | Per film |
| --- | ---: | ---: | ---: |
| Note rounds between review and release | 4 | 7 | 0.8 → 1.4, +75% |
| Shots | 148 | 164 | 29.6 → 32.8, +11% |
| Spoken lines | 111 | 122 | 22.2 → 24.4, +10% |
| Film seconds | 281.5 | 293.3 | 56.3 → 58.7, +4% |
| Build time shared with another film | 70% | 84% |  |
| **Active min** | 366.4 | 365.1 | 73.3 → 73.0, -0% |
| Thinking min | 204.4 | 234.3 | 40.9 → 46.9, +15% |
| Blocked min | 162.0 | 130.9 | 32.4 → 26.2, -19% |
| **Round one min** | 318.4 | 324.7 | 63.7 → 64.9, +2% |
| Round one steps | 1,163 | 1,444 | 233 → 289, +24% |
| Round one input | 188.67M | 208.86M | 37.73M → 41.77M, +11% |
| Round one output | 574,184 | 294,467 | 114,837 → 58,893, -49% |
| Kickoff to first draft, min | mean 25.2 | mean 18.8 | 25.2 → 18.8, -26% |
| Kickoff to first full copy, min | mean 40.9 | mean 37.1 | 40.9 → 37.1, -9% |
| First voice job, seconds per second of speech | 1.6 | 2.6 |  |
| Voices, take lock and prep, run min | 26.6 | 33.3 | 5.3 → 6.7, +25% |
| Runs queued for a free slot, min | 57.2 | 59.0 | 11.4 → 11.8, +3% |
| Drafts, run min | 56.1 | 52.1 | 11.2 → 10.4, -7% |
| Drafts failed or stopped, of all | 56% | 50% |  |
| Their run min | 21.6 | 14.5 | 4.3 → 2.9, -33% |
| Full copies, run min | 53.1 | 82.0 | 10.6 → 16.4, +54% |
| Full copies failed or stopped, of all | 29% | 27% |  |
| Their run min | 6.4 | 16.6 | 1.3 → 3.3, +161% |
| Failed only after the movie was drawn | 1 | 3 | 0.2 → 0.6, +200% |
| Passing copies replaced in round one | 3 | 3 | 0.6 → 0.6, +0% |
| First passing copy to hand-over, min | mean 9.0 | mean 12.5 | 9.0 → 12.5, +39% |
| Previews and rehearsals, run min | 23.5 | 24.0 | 4.7 → 4.8, +2% |
| Checks inside builds, min | 65.2 | 93.4 | 13.0 → 18.7, +43% |
| Note rounds, min | 43.5 | 35.9 | 8.7 → 7.2, -18% |
| Release rounds, min | 4.5 | 4.6 | 0.9 → 0.9, +2% |
| Steps | 1,326 | 1,604 | 265 → 321, +21% |
| Tool calls | 1,519 | 1,582 | 304 → 316, +4% |
| **Input** | 209.88M | 228.47M | 41.98M → 45.69M, +9% |
| Uncached input | 3.08M | 1.87M | 616,316 → 373,106, -39% |
| Uncached on the first step after a pause | mean 26,557 | mean 467 | 26,557 → 467, -98% |
| **Output** | 685,851 | 318,045 | 137,170 → 63,609, -54% |
| Reasoning within it | 285,450 | 57,680 | 57,090 → 11,536, -80% |
| Images | 282 | 300 | 56.4 → 60.0, +6% |
| Compactions | 10 | 5 | 2.0 → 1.0, -50% |
| Logged commands, min | 165.2 | 217.9 | 33.0 → 43.6, +32% |
| Logged commands failed or stopped, of all | 8% | 14% |  |
| Pure looks | 320 | 463 | 64.0 → 92.6, +45% |
| Of them, job still running | 109 | 197 | 21.8 → 39.4, +81% |
| Input after pure looks | 51.55M | 72.68M | 10.31M → 14.54M, +41% |
| Work that also looked | 194 | 314 | 38.8 → 62.8, +62% |
| Goose's estimate, $ | 13.99 | 43.40 | 2.80 → 8.68, +210% |
| Same tokens at one fixed rate, $ | 52.09 | 27.65 | 10.42 → 5.53, -47% |
| **Own code, counted lines** | 3,710 | 3,082 | 742 → 616, -17% |
| Of them new | 3,269 | 2,883 | 654 → 577, -12% |
| **Programming share of output** | 53% | 34% |  |
| Programming min | 66.7 | 51.4 | 13.3 → 10.3, -23% |
| Shots starting at a named moment | 70% | 90% |  |
| Cues at a named moment | 71% | 85% |  |
| Shots with a camera in own code | 1% | 5% |  |
| First kickoff to the last first review, clock min | 117 | 124 |  |
| First kickoff to the last release, clock min | 170 | 127 |  |
| Clock min with 1+ / 2+ / 3+ builds of the batch running | 71.0 / 38.1 / 0.0 | 78.0 / 56.1 / 0 |  |
| Median passing full copy with no other build / with company, s | 260 / 309 | 260 / 346 |  |

**The level average hides a rise of 16.9 minutes a film.** Part 41 was a Claude film of 141.9 active minutes. Parts 37–40 used this batch's model and averaged 56.1 active minutes, 51.1 to review, 250.5 steps and 35.25M input (baseline rows). This batch averaged 73.0, 64.9, 320.8 and 45.69M. Thinking grew from 32.7 to 46.9 minutes a film and blocked time from 23.5 to 26.2 (Activity in both reports). So the growth lies in the agents' own steps more than in the machine. A film made 95.8 reads against 69.8, 53.2 Corner commands against 40.3, and 27.2 frame calls against 19.5 (Calls in both reports).

**From the films.** Shots rose 11% and lines 10%. The five films hold 343 cues against 251, so they were directed in finer detail (Said in cues in both reports). Three of the five had four actors.

**From the notes.** Seven note rounds against four, yet 35.9 minutes against 43.5. Three needed a new copy and four were questions (Rounds).

**From the load.** All five ran together. 84% of build time was shared against 70%, and two builds ran side by side for 56.1 clock minutes against 38.1. A passing copy with company took a median 346 seconds against 309, and the first voice job 2.6 seconds per second of speech against 1.6. Full copies ran 82.0 minutes against 53.1 with 15 copies against 14, and checks inside builds 93.4 against 65.2. The two copies that ran alone took 246 and 274 seconds, against 235 to 283 last time (build tables). That points to load and more drawing, not to a slower tool.

**From changed tools.** One change reached the engine between the batches, the early sound test in `d3b7ef0`. Its effect is clear: no late sound failure, and failed drafts down from 21.6 to 14.5 run minutes. Everything else the agents used was as on Dec 25, so the other differences are not tool effects.

**Cost.** At the fixed rate a film cost $5.53 against $5.00 for Parts 37–40. Uncached input per film is the same, 373k against 371k (Glance in both reports). Output is a quarter higher. The first step after a pause carried 467 uncached tokens against 26,557, because every film stayed in one thread and the owner answered within minutes.

### Did the recommended changes land?

| # | Earlier recommendation | What it promised | In place? | What happened |
| --- | --- | --- | --- | --- |
| 1 | Check the encoded mix before the picture | Three late failures cost 13.9 run minutes. Aim for **3–5 active minutes** on a similar batch (39 and 41, waits below). | Yes. `d3b7ef0` tests the encoded levels during prep and the quick pre-check. | It paid off. The test stopped 44, 45 and 43 in 7, 11 and 17 seconds (06:31:01, 06:31:15, 06:34:20), each before a draft. No draft or copy failed on sound, against three and 13.9 run minutes. Failed or stopped drafts fell 21.6 → 14.5 run minutes (comparison). Nothing else changed that could explain it. |
| 2 | Audition a natural shout before altering the voice | One fewer interim full copy in 41 would free **about 4 render minutes** (19:01:09, 235 seconds). No guaranteed reduction in notes. | No. The listening guide and the audition bank are unchanged since Dec 25 (changes below). | Not tested. No film in this batch had a shout or an altered voice. Three passing copies were replaced again, for other reasons (comparison, time sink 1). |
| 3 | Let a rider reach a window or control, then return | 37 and 41 measured glass, 38 and 41 reached for the radio. Aim to save **about 1 active minute** on the observed knob and pane tests alone, plus a reusable action. | No. Coupe fittings and hand cues are unchanged since `299a033`. | The same work came back. Part 43 copied 41's knob reach at 06:27:07, rebuilt 37's window (`pane`, `raised_glass`), added a key, a switch and a phone in 131 lines of `blocking.py`, and ran private grip tests for 3.6 minutes (06:39:17–06:42:53). |
| 4 | Keep short waits inside the original call | Even a quarter of the 19.47M input after still-running answers would save **about 4.9M input** (pure looks table). | No. [The guide](../DIRECTING.md#L43) already says to let the call finish. Nothing sets the wait of the agent's own tool. | Worse. Pure looks rose 320 → 463 and still-running ones 109 → 197. Input after those was 30.90M over five films against 19.47M over four. Fast misses rose 59 → 89 (pure looks). Four agents launched 183 commands with a wait of 10 ms or less. Part 44 chose 30 seconds by itself and made 34 pure looks. |
| 5 | Catch a line barely visible across a cut | 40 lost 3.8 minutes blocked on a failed copy (Activity). An early warning could save **up to that much** when this recurs. | No. `screening.py` is unchanged. | It recurred. Part 45's third copy failed on “bill: check visible jaw and mouth pixels” after 466 seconds and 361 queued, 13.8 minutes from request to result (06:56:10–07:09:57). Seven frames of “Your treat” were in view (07:11:47). |
| 6 | Recognise production restarts and respect summary boundaries | Avoid **five manual session lookups** here and exclude **97 seconds** of post-release compaction from that measure (discrepancies 7–12). No production minutes claimed. | No. The classifier and the discrepancy list are unchanged. | Discovery missed all five productions again and the first `--draft` found nothing to measure. That meant five manual lookups again, and a false “left out” line again (discrepancies 3 and 4). No Claude film, so summary boundaries were not tested. |

Changes to the engine, tools and guides between the two batches:

* Dec 25 21:10 `c5e047b` Point notes at the new commit IDs after removing old pictures
* Dec 26 04:05 `d3b7ef0` Check Corner AAC levels early and measure shared recognition and mesh work
* Dec 26 04:38 `5038bf7` Record The Corner production audit and session mappings for Parts 37–41

## Discrepancies found while checking

1. Part 44: 1 round after the release left out.
2. Left out on purpose, planning sessions: `20261226_11`, `20261226_12`, `20261226_13`, `20261226_14`, `20261226_15`.
3. **Included, despite the helper label in discovery.** The first `--draft` stopped with “nothing to measure”. `corner metrics --discover N` for each of 42–46 put `20261226_20`, `20261226_19`, `20261226_17`, `20261226_16` and `20261226_18` and their Codex threads under helpers, as in the last audit. Each opens “Implement Part N Above and Beyond from its episode plan at” the matching `PROMPT.md`. [The classifier](../../tools/corner/cornerctl/commands/metrics.py#L279) expects “Corner” before “Part”. [The discrepancy list](../../tools/corner/cornerctl/auditreport.py#L587) prints the discovery labels again even when the registry supplied the measurements. The draft said here that these five sessions were left out on purpose. That line was false and this one replaces it.

4. **Scope verified after correction.** I read the opening and the owner's messages of each chat, checked that no other Goose, Codex or Claude thread of Dec 26 opened with these films, entered the five production links in [sessions.toml](../../tools/corner/metrics/sessions.toml) and reran `corner metrics --audit 42-46 --draft`. Each film has one chat and one thread, with no restart. Glance now gives 2 + 4 + 2 + 2 + 7 = 17 rounds and 17 owner messages, with one successful release per film (Commands). Each delivered MP4's SHA-256 matches the approval, the verified entry in `archive/corner-releases/partN.jsonl` and the card. The record table gives the prefixes. The correction is in the working tree and not committed.
5. **Four films carry Part 40's title.** All five kickoffs reuse the wording that started Part 40 on Dec 25 (Goose `20261225_73` at 17:23:19), with the number changed. Part 40 is Above and Beyond. The briefs and the owner's draft scripts name these films Two Plates of Shrimp (42), Twelve Oh Six (43), Bus Fare (44), Last Seen (45) and The Enchanted Room (46) (`PROMPT.md` in each archive, `corner/scripts/partN.md`). Parts 42, 44, 45 and 46 were released as Above and Beyond on the card, in `SCRIPT.md` and in `cues.json`. The agents saw the conflict and said they would use the title in the message (42 at 07:04:45, 44 at 06:13:38, 45 at 06:13:00, 46 at 06:14:06). Part 43 noticed at 06:23:05, kept Twelve Oh Six at 06:23:34 and told the owner at review (07:18:56). The Film row in Glance shows the released titles. The MP4s carry no title tag, and I found no title drawn in the picture. [The card check](../../tools/corner/cornerctl/card.py#L35) tests only the form of the heading. Renaming four released films is the owner's decision and no part of an audit.
6. **The round left out of Part 44 is a stray approval.** Its chat received “i approve” at 07:31:00, 13 minutes after its release, and answered that the film was already released. Part 45 was approved in its own chat at 07:31:18 (Rounds). The message probably went to the wrong chat first. Nothing was released twice.
7. **“No reason in its log” is not always true.** The timelines mark 14 trials, rehearsals and eye checks this way. Part 42's two trials did print their reasons to the agent: faces, eyelines and clearance at 07:20:26 and 07:22:22. [The reader](../../tools/corner/cornerctl/audit.py#L106) looks for an error line in the job's own log. I did not check the other twelve.
8. **Queue order was not arrival order.** Twice a later request passed Part 43 (time sink 4). [The queue](../../tools/corner/cornerctl/resources.py#L79) lets every waiting job try for a free slot four times a second, so the one that asks first after a slot frees gets it. The batch total is unaffected, but the split between films is partly luck. The two overtakes lengthened 43's waits by about 9 minutes (06:52:58–06:56:00 and 07:03:47–07:09:56).
9. **Goose's estimate and the fixed rate point opposite ways.** Goose shows $43.40 against $13.99, the fixed rate $27.65 against $52.09 (comparison). Goose priced the Claude film at $0 last time and prices these five between $4.58 and $10.97 (Glance). Use the fixed rate.
10. **The phase rule is rough here.** Parts 44 and 46 show 0.2 and 0.3 minutes of directing and previews and 16 minutes of voices (Phases), because they directed while their voices queued for 246 and 473 seconds (First voice jobs). Read the phases as clock order, not as kinds of work.

## Baseline for comparing later films

These rows travel from report to report. This batch is in bold.

| Film | Active min | Round 1 min | Steps | Input M | Output k | Images | CLI min | Failed candidates | Pre-checks | Previews | Your messages |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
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
| Part 32 | 74.8 | 65.1 | 213 | 26.5 | 55 | 40 | 49.7 | 2 of 4, one after render | 2 + 1 check | 3 | 3 |
| Part 33 | 91.6 | 78.7 | 456 | 67.6 | 89 | 108 | 51.9 | 1 of 5 before render | 1 | 15 | 3 |
| Part 34 | 45.8 | 44.5 | 207 | 26.2 | 38 | 38 | 34.9 | 0 of 1 | 1 | 3 | 2 |
| Part 35 | 52.0 | 50.5 | 224 | 30.4 | 38 | 38 | 39.4 | 0 of 1 | 1 | 10 | 2 |
| Part 36 | 59.1 | 58.3 | 259 | 35.3 | 52 | 54 | 47.2 | 0 of 2 | 2 | 11 | 2 |
| Part 37 | 73.5 | 57.0 | 339 | 45.6 | 59 | 62 | 38.0 | 1 of 4 | 2 + 2 checks | 22 | 4 |
| Part 38 | 43.8 | 42.3 | 202 | 27.7 | 44 | 36 | 17.9 | 0 of 1 | 1 | 1 | 2 |
| Part 39 | 50.2 | 49.4 | 226 | 35.3 | 45 | 32 | 30.3 | 1 of 2 | 4 | 12 | 2 |
| Part 40 | 57.0 | 55.9 | 235 | 32.4 | 55 | 56 | 25.1 | 1 of 2, 1 after render | 3 | 6 | 2 |
| Part 41 | 141.9 | 113.9 | 324 | 68.9 | 483 | 96 | 53.9 | 1 of 5 | 5 | 65 | 4 |
| **Part 42** | **73.2** | **72.2** | **352** | **50.8** | **76** | **92** | **44.7** | **0 of 2** | **3** | **38** | **2** |
| **Part 43** | **78.8** | **56.3** | **279** | **37.6** | **53** | **50** | **43.9** | **0 of 3** | **4** | **15** | **4** |
| **Part 44** | **56.4** | **55.6** | **223** | **31.2** | **57** | **47** | **30.4** | **0 of 1** | **3** | **5** | **2** |
| **Part 45** | **78.0** | **76.7** | **357** | **51.5** | **63** | **46** | **48.4** | **3 of 5, 2 after render** | **2** | **23** | **2** |
| **Part 46** | **78.7** | **64.0** | **393** | **57.4** | **69** | **65** | **50.5** | **1 of 4, 1 after render** | **1** | **12** | **7** |

| Film | Steps / active min | Input / active min | Min with build running | Looks alone / carried | First compaction after | Passing candidate alone / overlapped | Notes min |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Part 26 | 4.7 | 0.63M | 36.2 | 84 / 84 | 25.0 min | 232 / 323–588 s | 52.4 |
| Part 27 | 5.1 | 0.73M | 49.0 | 143 / 104 | 25.9 min | 295, 338 / 261–592 s | 54.0 |
| Part 28 | 5.0 | 0.71M | 21.9 | 90 / 36 | 42.7 min | 261, 268 / 589 s | 9.1 |
| Part 29 | 4.2 | 0.62M | 21.7 | 63 / 8 | 49.3 min | — / 237 s | 0 |
| Part 30 | 5.4 | 0.71M | 12.7 | 70 / 31 | 34.8 min | 167, 177 / — | 0 |
| Part 31 | 4.3 | 0.52M | 16.3 | 44 / 9 | 37.4 min | 142, 142 / 272 s | 18.4 |
| Part 32 | 2.8 | 0.35M | 35.9 | 51 / 59 | 64.0 min | 264, 364 / — | 9.1 |
| Part 33 | 5.0 | 0.74M | 29.4 | 155 / 37 | 47.7 min | 192, 195, 198 / 461 s | 12.3 |
| Part 34 | 4.5 | 0.57M | 16.4 | 78 / 34 | none | — / 551 s | 0 |
| Part 35 | 4.3 | 0.59M | 19.6 | 89 / 24 | none | — / 599 s | 0 |
| Part 36 | 4.4 | 0.60M | 29.4 | 108 / 30 | 55.4 min | — / 466, 584 s | 0 |
| Part 37 | 4.6 | 0.62M | 25.1 | 119 / 40 | 54.9 min | — / 289, 330, 369 s | 16.1 |
| Part 38 | 4.6 | 0.63M | 13.0 | 47 / 49 | 38.3 min | — / 338 s | 0 |
| Part 39 | 4.5 | 0.70M | 22.5 | 82 / 32 | 47.0 min | — / 227 s | 0 |
| Part 40 | 4.1 | 0.57M | 17.1 | 63 / 50 | 39.7 min | — / 213 s | 0 |
| Part 41 | 2.3 | 0.49M | 31.5 | 9 / 23 | 9.4 min | 235, 258, 262, 283 / — s | 27.4 |
| **Part 42** | **4.8** | **0.69M** | **24.4** | **101 / 52** | **44.1 min** | **246, 274 / — s** | **0** |
| **Part 43** | **3.5** | **0.48M** | **27.9** | **81 / 60** | **after round one** | **— / 287, 346, 346 s** | **21.9** |
| **Part 44** | **4.0** | **0.55M** | **22.0** | **34 / 84** | **41.5 min** | **— / 649 s** | **0** |
| **Part 45** | **4.6** | **0.66M** | **27.7** | **123 / 52** | **56.1 min** | **— / 232, 268 s** | **0** |
| **Part 46** | **5.0** | **0.73M** | **32.2** | **124 / 66** | **42.8 min** | **— / 324, 367, 588 s** | **13.9** |

| Film | Own code | Of it new | Programming calls | Programming output | Share of output | Programming min | Named shot starts | Named cue times | Own cameras | Lines / takes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Part 26 | 1139 | 991 | 101 | 57,376 | 45% | 24.9 | 0 of 29 | 0 of 0 | 5 | 16 / 39 |
| Part 27 | 660 | 660 | 96 | 58,909 | 42% | 24.5 | 0 of 28 | 0 of 37 | 0 | 22 / 50 |
| Part 28 | 664 | 664 | 41 | 35,555 | 50% | 14.1 | 4 of 27 | 2 of 53 | 3 | 16 / 45 |
| Part 29 | 511 | 485 | 35 | 20,866 | 40% | 8.5 | 24 of 25 | 36 of 39 | 1 | 20 / 44 |
| Part 30 | 1043 | 781 | 35 | 25,621 | 42% | 10.1 | 3 of 31 | 2 of 32 | 1 | 22 / 47 |
| Part 31 | 643 | 343 | 36 | 24,311 | 45% | 10.1 | 24 of 26 | 44 of 48 | 0 | 20 / 46 |
| Part 32 | 591 | 591 | 30 | 20,914 | 38% | 9.2 | 17 of 18 | 46 of 53 | 2 | 16 / 36 |
| Part 33 | 644 | 644 | 57 | 32,627 | 37% | 15.5 | 21 of 22 | 55 of 71 | 0 | 21 / 52 |
| Part 34 | 398 | 398 | 12 | 8,176 | 22% | 3.8 | 30 of 31 | 58 of 62 | 0 | 23 / 59 |
| Part 35 | 282 | 282 | 24 | 11,961 | 31% | 5.8 | 19 of 20 | 37 of 41 | 0 | 26 / 60 |
| Part 36 | 568 | 568 | 21 | 13,989 | 27% | 6.5 | 22 of 23 | 25 of 27 | 0 | 19 / 43 |
| Part 37 | 458 | 453 | 42 | 19,908 | 34% | 9.1 | 23 of 25 | 24 of 29 | 1 | 23 / 60 |
| Part 38 | 725 | 575 | 24 | 17,605 | 40% | 7.3 | 25 of 33 | 33 of 38 | 0 | 20 / 46 |
| Part 39 | 623 | 469 | 31 | 19,266 | 43% | 8.3 | 0 of 33 | 9 of 64 | 0 | 27 / 57 |
| Part 40 | 567 | 567 | 39 | 22,291 | 41% | 9.8 | 29 of 30 | 48 of 49 | 0 | 21 / 59 |
| Part 41 | 1337 | 1205 | 121 | 287,540 | 60% | 32.2 | 26 of 27 | 65 of 71 | 0 | 20 / 69 |
| **Part 42** | **652** | **652** | **44** | **24,381** | **32%** | **11.8** | **24 of 33** | **32 of 57** | **0** | **21 / 53** |
| **Part 43** | **659** | **527** | **28** | **16,637** | **31%** | **7.4** | **29 of 31** | **48 of 52** | **2** | **26 / 54** |
| **Part 44** | **639** | **619** | **36** | **25,270** | **44%** | **11.3** | **35 of 37** | **68 of 81** | **2** | **27 / 57** |
| **Part 45** | **546** | **546** | **34** | **19,596** | **31%** | **10.6** | **34 of 36** | **64 of 70** | **4** | **26 / 59** |
| **Part 46** | **586** | **539** | **32** | **23,594** | **34%** | **10.3** | **25 of 27** | **79 of 83** | **0** | **22 / 58** |

**Watch from Part 47.** Track minutes to first review (64.9 a film here, 51.1 for Parts 37–40, Rounds). Track full copies that fail after the movie is drawn or are redrawn with the scene unchanged (three and three, 16.6 and 16.0 run minutes, build table). Track pure looks (92.6 a film and 14.54M input after them, comparison). Track films that handle objects without a hand cue (two of five, 43 and 46, Said in cues). And check that each card's title matches its brief, which held for one film of five.

## Method and caveats

* **Sources.** Goose's session database, the backend records below, each film's archive under `archive/corner/`, its card, and Git. All were read, none was written.
* **Counts.** Rounds, steps, tokens, images, compactions, jobs, code lines and cues are read directly. Goose's cost is its own estimate and doubles for long rounds, so the comparison adds one fixed rate.
* **Estimates.** Which job a wait was for, what a call was for, what a block of code is for, and how often text was carried along. [AUDITING.md](../AUDITING.md) gives the known error of each.
* **Limits.** Trials, eye checks, listening, gates and releases are timed from their result lines, because the event log leaves them out. Python written through shell edits without a patch counts as programming only if the call imports something.

| Film | Record | Released SHA-256 |
| --- | --- | --- |
| Part 42 | `rollout-2026-12-26T07-04-21-01a2b273-c742-7f90-99f0-11e848c2d710.jsonl` | `e1feedfb8fa3` |
| Part 43 | `rollout-2026-12-26T06-22-36-01a2b24d-8e6d-7732-add9-b48867f08c11.jsonl` | `42ee7b994763` |
| Part 44 | `rollout-2026-12-26T06-13-07-01a2b244-de49-7740-9ae4-969b1e660171.jsonl` | `96bd91477a88` |
| Part 45 | `rollout-2026-12-26T06-12-35-01a2b244-601e-77e3-918f-8d0998e1af82.jsonl` | `a8e6fa4257a9` |
| Part 46 | `rollout-2026-12-26T06-13-32-01a2b245-4055-7943-9234-fcf93f4b8e91.jsonl` | `db12e1465ecf` |

## Ranked savings

Ranked by what a similar batch would get back, how sure that is, and the effort. The savings overlap, so do not add them.

| # | Change for Parts 47+ | Where | Evidence and potential saving | Effort |
|---|---|---|---|---|
| 1 | Stop a film taking another film's title | Fork, gate and release checks, kickoff prompt | Four of five films were released as Above and Beyond where their briefs name other titles (discrepancy 5). Aim for **no mistitled film** and **five fewer manual session lookups** in each audit. No production minutes claimed. | Small |
| 2 | Test for jumps and half-seen mouths before the full copy is drawn | Pre-check, scene trial, screening | Three copies failed after drawing in 45 and 46: 16.6 run minutes, 8.7 queued, 9.9 blocked (build table, Activity). Aim for **6–8 active minutes** and about 15 free slot minutes on a similar batch. | Medium |
| 3 | Say how subtitles show times and money | `CONTRACT.md`, writing and planning prompts | Part 43 spent two note rounds and 21.9 active minutes on it (Rounds). Saves **a note round of 10–12 minutes** whenever a script has times or amounts. | Small |
| 4 | Keep the scene checks when only captions or sound change, and the picture when only sound does | Full-copy build | Three copies were redrawn for captions or one syllable: 960 seconds, 470 of them scene checks with nothing reused (43 at 07:28:05 and 07:38:40, 45 at 07:21:29). **About 3 minutes for each such copy, 8 on a batch like this.** | Medium |
| 5 | Let a rider reach a control, key or phone from the wheel and return, and let the side window open on a cue | Coupe fittings, hand cues, rehearsal | 43 rebuilt what 37, 38 and 41 had built: 131 lines, a knob reach copied from 41, private grip tests for 3.6 minutes (06:39:17–06:42:53). Aim for **2–4 active minutes** in a film like it, plus an action every car scene can use. | Medium |
| 6 | Let a camera ride on a thing in a hand | Camera cues | 37, 43 and 45 programmed it, six shots in this batch. 45's version turned with the poster and failed a 292-second copy after 56 queued (06:47:09). **One failed copy avoided here**, little time elsewhere. | Small to medium |
| 7 | A car radio and a click in the sound kit | Sound kit | Five of five films, and 37 and 41 before them, filtered a song to the dashboard speaker and lowered it under lines by hand. Two early sound failures were the radio too loud (43, 44). Four films since 37 made a click by hand. **Little time, steadier sound**, 7 to 17 fewer lines a film. | Small |
| 8 | Keep short waits inside the call | Production prompt, agent's command runner | Pure looks rose to 463 and 72.68M input. Part 44 waited 30 seconds inside its calls and made 34 looks against 81–124. A quarter of the 30.90M after still-running looks is **about 7.7M input** (pure looks table). No minutes claimed. | Small, but a guide line alone has not held |

**1. A right record, and cheaper audits.** Compare the title on the card with the title in the brief when the film is forked, at the gate and at release. Stop on a mismatch unless the owner has confirmed the new title in so many words. [The card check](../../tools/corner/cornerctl/card.py#L35) tests only the form of the heading today. Start productions from `corner prompt produce N`. [Its line](../../tools/corner/templates/produce.txt) names no title, so there is none to copy wrong, and the audit's search recognises it. Part 43 shows the behaviour to ask for. It kept the brief's title, said so, and the owner approved. This makes no film cheaper. It keeps four cards from being wrong.

> If the kickoff message and the brief disagree about the title, keep the brief's title. Say so in your first reply and again with the review movie.

**2. Cheaper production.** Both jumps came from a change made after the draft, a new close-up camera in 45 and a faster rise in 46. `rehearse --motion` finds such a jump in under a minute, and both agents ran it only after the copy had failed. Run [the same jump test](../engine/check.py#L403) at draft size on every shot whose cues or code changed since the last passing draft, in the pre-check or as the first step of the full copy. In the same place compare each line with the shots where its speaker's mouth is in view and flag a sliver of a few frames, as the last audit asked after Part 40. [The mouth test](../engine/screening.py#L579) and the final checks stay. Agents were blocked for 9.9 minutes. The aim leaves room for the test itself and for work they did alongside.

**3. Fewer notes.** The contract has a rule for dashes in subtitles and none for figures ([CONTRACT.md](../CONTRACT.md#L18)). The wording below comes from the owner's two notes on Part 43.

> **Figures in subtitles.** Show clock times and amounts in figures, `12:06` and `$6000`. Keep slang as it is spoken, `12 grand`. The voice reading can spell them out.

**4. Cheaper production.** When only caption text changes, the people, props and cameras are where they were. The clearance, eye and contact results of the last passing copy of that scene still hold. When only the sound changes, the picture holds too. Part 43's two caption copies spent 171 and 187 seconds on scene checks, and 45's syllable 113, with nothing reused each time (job logs of the three copies). Keep the checks on the finished movie. The audit of Parts 32–36 asked for the sound half of this, and it was not built.

**5. A more capable crew.** This renews the last audit's third recommendation with a second batch of evidence. Start with what 43 needed: from the wheel to the radio knob, the window switch, the ignition key and a phone, then back, with the other hand staying put. Add a side window that opens by an amount on a cue (`pane` and `raised_glass` above). Let these survive `in_car`, which seats the riders after the cues have run. Report the gap at the contact as well as any overlap. Keep the phone's buzz and the bottle local.

**6. A more capable crew.** Let a camera cue name a prop or a hand to stay on, with an offset and a choice of whether the view turns with it. Part 45's director wanted to stay on the poster without spinning with it and had to find that out from a failed copy. Parts 37 and 43 did the same for a phone.

**7. A more capable crew, and steadier sound.** Add a radio to the effects kit. It takes one of the owner's songs, starts and stops on a cue, sounds like the dashboard speaker inside the car and like a car radio from outside, and steps back under lines by a set amount. Add a click with a few materials. The director still picks the song, the level and the moment. The early sound test would then start from a balance that already passes.

**8. Cheaper production.** Part 44 shows that it works. It stored one helper with a 30-second wait at 06:17:37, made no separate wait call, and made 34 pure looks. [The guide's line](../DIRECTING.md#L43) has not been enough in two batches, so put a number where the agent sets the wait. A quarter is a scenario, not a measurement. A shorter conversation mainly saves cached input, and the job itself takes as long as before.

> Give every Corner command at least 30 seconds before the tool returns, and four minutes for a build. If it is still running, wait on that same call. Do not ask again every few seconds.
