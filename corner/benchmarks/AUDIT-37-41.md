# Production audit · The Corner Parts 37 to 41

Written 2026-12-25 from local records, with the tables filled in by `corner metrics --audit 37-41`. Production ran Dec 25 17:21 to Dec 25 20:11, local time. It is compared with Parts 32 to 36, [AUDIT-32-36.md](AUDIT-32-36.md). Every measure is defined in [AUDITING.md](../AUDITING.md).

Scope runs from kickoff through the reply confirming release. The five chats and their nine backend records are listed below. Planning, helpers, audits and other development are excluded. The [scope check](#discrepancies-found-while-checking) required a correction to `tools/corner/metrics/sessions.toml`. No film or source record changed.

Times beside findings refer to the local clock in `/dev/shm/corner-cache/audit-37-41/partN.txt`. A part number and filename refer to `archive/corner/partN/`. Batch changes below use [the comparison under common rules](#against-parts-32-to-36), even where the previous hand count differs.

## In short

* **A film took 73.3 active minutes, up from 64.7.** First review rose from 59.4 to 63.7. Of the extra 43.1 minutes across the batch, 21.3 came before review and 22.1 in note rounds, with releases slightly quicker (comparison, active and round rows).
* **The Deluxe changed the average.** Parts 37–40 averaged 56.1 active minutes and 51.1 to review. Part 41 alone took 141.9 and 113.9. Its moving wash, hand contacts and difficult shout took time well before the owner asked for a natural reading and a different last gesture (Glance, Rounds and 41 at 18:45–19:11, 19:43).
* **At one rate, cost doubled from $5.00 to $10.42 a film.** Parts 37–40 still averaged $5.00. Part 41 accounted for $32.09 of $52.09 (Glance, uncached and output at the [audit rates](../AUDITING.md)). Goose shows $0 for that film. Its falling estimate gives a misleading picture.
* **Heavy jobs ran faster and agents asked for progress less often.** First auditions fell from 6.3 to 1.6 seconds per second of speech. A passing copy beside another build took a median 309 seconds against 551. Progress-only calls fell from 472 to 320, yet still prompted 51.55M input (comparison).
* **Late checks ate into those gains.** Failed or stopped drafts rose from 3.3 to 21.6 run minutes. Sound alone accounts for 13.9 this time. Agents also replaced three passing full copies before review, as many as before (Drafts and full copies, comparison).
* **Corner can now time part of a camera move and compare poses.** It also handled the phone grips in 37 and the two-handed hold in 39. Reaching from the wheel, landing a fist on glass and checking the distance still took code. Programming touched 53% of output against 32%, with a counting caveat for 41 ([crew](#the-virtual-film-crew), [discrepancies](#discrepancies-found-while-checking)).
* **First, test the encoded soundtrack before drawing.** Then compare natural voice performances early and give directors a way to ask for a hand on a car control or window. The [estimates below](#ranked-savings) distinguish work the machine could skip from time a director could get back.

## The films at a glance

|  | Part 37 | Part 38 | Part 39 | Part 40 | Part 41 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Film | Reply All | The Step Challenge | Seventy-Two Hours | Above and Beyond | The Deluxe |
| Goose session | `20261225_68` | `20261225_70` | `20261225_72` | `20261225_73` | `20261225_74` |
| Thread | Codex `01a2af81-f3bb`, Codex `01a2af82-f653` | Codex `01a2af83-37a8`, Codex `01a2afb0-40d7` | Codex `01a2af83-adcb`, Codex `01a2afb5-704d` | Codex `01a2af84-0df2`, Codex `01a2afbb-65cb` | Claude `43d9de51-5b00` |
| Kickoff | Dec 25, 17:21:06 | Dec 25, 17:22:26 | Dec 25, 17:22:57 | Dec 25, 17:23:19 | Dec 25, 17:24:00 |
| Release reply | Dec 25, 18:57:01 | Dec 25, 18:15:16 | Dec 25, 18:18:08 | Dec 25, 18:24:53 | Dec 25, 20:11:26 |
| From kickoff to release, min | 96 | 53 | 55 | 62 | 167 |
| **Agent active, min** | **73.5** | **43.8** | **50.2** | **57.0** | **141.9** |
| Waiting for you between rounds, min | 22.4 | 9.0 | 5.0 | 4.6 | 25.5 |
| Rounds / your messages | 4 / 4 | 2 / 2 | 2 / 2 | 2 / 2 | 4 / 4 |
| Model | gpt-6.3-astra | gpt-6.3-astra | gpt-6.3-astra | gpt-6.3-astra | opus |
| Model steps | 339 | 202 | 226 | 235 | 324 |
| Tool calls, of them waits | 334, 78 | 199, 38 | 223, 59 | 232, 24 | 531, 0 |
| Input tokens | 45,584,033 | 27,668,615 | 35,316,953 | 32,414,036 | 68,901,120 |
| Of which cached | 99.10% | 98.88% | 99.04% | 98.68% | 97.68% |
| Uncached input | 410,327 | 309,592 | 339,636 | 426,260 | 1,595,763 |
| Output tokens, of them reasoning | 59,340, 9,631 | 44,008, 5,226 | 44,941, 6,098 | 54,519, 7,381 | 483,043, 257,114 |
| Context per step, mean / peak | 134,466 / 244,551 | 136,973 / 240,827 | 156,270 / 245,448 | 137,932 / 241,917 | 212,658 / 365,667 |
| Compactions, seconds | 64 | 64 | 59 | 76 | 126, 131, 87, 102, 49, 48 |
| Images viewed | 62 | 36 | 32 | 56 | 96 |
| Logged commands, min | 38.0 | 17.9 | 30.3 | 25.1 | 53.9 |
| Queued for a free slot, min | 16.7 | 14.8 | 4.7 | 19.8 | 1.2 |
| Goose's cost estimate | $0.04 | $0.20 | $4.43 | $9.33 | $0.00 |

The weekly Codex meter read 0% at the start and 7% at the end. It counts all other use of the account too.

### Rounds

The gap is the wait for you before the round. Round one ends with the first review.

| Film · round | Local start → end | Gap min | Active min | Thinking min | Min with a build running | Steps | Input | Uncached | Output (reasoning) | Mean / peak context k | Compactions | Images |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 37 R1 · first review | 17:21:06 → 18:18:04 | — | 56.97 | 32.21 | 19.6 | 263 | 37.82M | 261,206 | 44,194 (7,094) | 144 / 245 | 1 | 38 |
| 37 R2 · Implement Part 37 Reply All from its saved episode plan at … | 18:30:14 → 18:46:07 | 12.2 | 15.88 | 8.90 | 5.5 | 72 | 7.14M | 147,390 | 14,608 (2,537) | 99 / 157 | 0 | 24 |
| 37 R3 · Implement Part 37 Reply All from its saved episode plan at … | 18:55:24 → 18:55:37 | 9.3 | 0.23 | 0.23 | 0 | 1 | 157,079 | 558 | 239 (0) | 157 / 157 | 0 | 0 |
| 37 R4 · release | 18:56:35 → 18:57:01 | 1.0 | 0.43 | 0.24 | 0 | 3 | 473,842 | 1,173 | 299 (0) | 158 / 158 | 0 | 0 |
| 38 R1 · first review | 17:22:26 → 18:04:42 | — | 42.27 | 26.92 | 13.0 | 194 | 27.47M | 289,421 | 43,083 (5,209) | 142 / 241 | 1 | 36 |
| 38 R2 · release | 18:13:42 → 18:15:16 | 9.0 | 1.57 | 0.69 | 0 | 8 | 200,141 | 20,171 | 925 (17) | 25 / 30 | 0 | 0 |
| 39 R1 · first review | 17:22:57 → 18:12:18 | — | 49.35 | 29.93 | 22.5 | 220 | 34.82M | 262,016 | 44,206 (6,067) | 158 / 245 | 1 | 32 |
| 39 R2 · release | 18:17:18 → 18:18:08 | 5.0 | 0.82 | 0.49 | 0 | 6 | 500,727 | 77,620 | 735 (31) | 83 / 87 | 0 | 0 |
| 40 R1 · first review | 17:23:19 → 18:19:15 | — | 55.94 | 30.51 | 17.1 | 229 | 31.96M | 357,048 | 53,903 (7,381) | 140 / 242 | 1 | 56 |
| 40 R2 · release | 18:23:51 → 18:24:53 | 4.6 | 1.03 | 0.52 | 0 | 6 | 452,452 | 69,212 | 616 (0) | 75 / 79 | 0 | 0 |
| 41 R1 · first review | 17:24:00 → 19:17:53 | — | 113.88 | 59.39 | 27.2 | 257 | 56.61M | 1.33M | 388,798 (207,216) | 220 / 366 | 3 | 83 |
| 41 R2 · the only thing i have to say is that the part where gus … | 19:25:31 → 19:26:54 | 7.6 | 1.38 | 1.38 | 0 | 4 | 1.21M | 21,448 | 9,298 (7,098) | 303 / 311 | 0 | 0 |
| 41 R3 · I would just use his real voice. no tricks. and just add a … | 19:43:11 → 20:09:13 | 16.3 | 26.03 | 12.66 | 4.3 | 58 | 10.07M | 238,125 | 82,267 (42,351) | 174 / 363 | 1 | 13 |
| 41 R4 · release | 20:10:48 → 20:11:26 | 1.6 | 0.63 | 0.37 | 0 | 5 | 1.01M | 9,896 | 2,680 (449) | 201 / 205 | 2 | 0 |

### Timelines, local time

**Part 37.** 17:21 **kickoff** · 17:22–17:24 voices 171 s · 17:25–17:34 voices 36 s after 477 s queued · 17:31–17:31 rehearsal 25 s · 17:31–17:32 rehearsal 34 s · 17:33–17:33 rehearsal 33 s · 17:35–17:36 rehearsal 26 s · 17:36–17:37 prep 60 s · 17:39–17:41 draft 136 s **clearance frames 0-50: thread and G's clothes overlap 27.0 mm, 176 edge crossings, …** · 17:42–17:42 rehearsal 24 s · 17:44–17:44 pre-check 29 s · 17:45–17:53 draft 299 s after 225 s queued · 17:50–17:51 rehearsal 28 s · 17:54–17:57 full copy 85 s after 126 s queued **ValueError gestures.py:31 workers: cannot safely start movie workers (multiple live …** · 17:58–17:59 check 36 s · 17:59–18:08 full copy 369 s after 176 s queued · 18:08–18:13 full copy 289 s · 18:14 compaction 64 s · 18:18 ready for you · 18:30 **Implement Part 37 Reply All from its saved episode plan at …** · 18:31–18:31 voices 20 s · 18:37–18:43 full copy 330 s · 18:46 ready for you · 18:55 **Implement Part 37 Reply All from its saved episode plan at …** · 18:55 ready for you · 18:56 **release**

**Part 38.** 17:22 **kickoff** · 17:23–17:38 voices 220 s after 670 s queued · 17:39–17:39 draft 3 s **direction: direction.json: stale direction, run corner build N prep** · 17:39–17:39 pre-check 25 s · 17:39–17:48 draft 440 s after 99 s queued · 17:49–17:50 rehearsal 40 s · 17:51–17:59 full copy 338 s after 117 s queued · 17:59 compaction 64 s · 18:04 ready for you · 18:13 **release**

**Part 39.** 17:22 **kickoff** · 17:23–17:26 voices 112 s after 59 s queued · 17:28–17:28 rehearsal 26 s · 17:33–17:33 rehearsal 30 s · 17:34–17:34 pre-check 23 s **hands and feet: grab: G's left hand stops 736 mm short of binder on frame 1480, bring …** · 17:35–17:37 draft 159 s **stopped** · 17:37–17:37 rehearsal 26 s · 17:39–17:46 draft 393 s **Loudness or peak headroom -14.3 LUFS (-16.5 to -13.8), -0.7 dBTP (max -1)** · 17:47–17:48 pre-check 54 s · 17:47–17:48 rehearsal 42 s · 17:48–17:49 full copy 0 s after 14 s queued **stopped** · 17:49–17:56 draft 276 s after 150 s queued **episodes/part39/work/early/night/workprint.mp4: speech versus pause level** · 17:58–18:04 draft 292 s after 58 s queued · 18:04–18:08 full copy 227 s · 18:08 compaction 59 s · 18:12 ready for you · 18:17 **release**

**Part 40.** 17:23 **kickoff** · 17:24–17:29 voices 146 s after 133 s queued · 17:29–17:38 voices 6 s after 548 s queued **disabled: use a new repair name for new processing** · 17:39–17:40 voices 58 s · 17:41–17:41 pre-check 12 s **NameError: name 'cast' is not defined** · 17:42–17:42 pre-check 32 s · 17:42–17:51 draft 339 s after 196 s queued · 17:43–17:44 rehearsal 22 s · 17:53–18:02 full copy 258 s after 282 s queued **medal: check visible jaw and mouth pixels** · 18:01 compaction 76 s · 18:04–18:05 voices 82 s · 18:07–18:07 pre-check 35 s · 18:07–18:11 draft 215 s after 29 s queued · 18:12–18:16 full copy 213 s · 18:19 ready for you · 18:23 **release**

**Part 41.** 17:24 **kickoff** · 17:28–17:33 voices 284 s after 21 s queued · 17:31 compaction 126 s · 17:37–17:38 voices 39 s after 54 s queued · 17:48–17:49 voices 55 s · 17:56–17:57 voices 61 s · 18:00–18:01 rehearsal 24 s · 18:01 compaction 131 s · 18:06–18:06 rehearsal 21 s · 18:10–18:10 rehearsal 27 s · 18:10–18:11 rehearsal 49 s · 18:23–18:23 draft 11 s **ValueError episodes/part41/mix.py: stale direction, run corner build N prep** · 18:23–18:24 draft 19 s **ValueError shot=triple frame=606 ValueError wheel grip R out of reach by 0.0077 m** · 18:25–18:28 draft 137 s **no reason in its log** · 18:28–18:31 draft 164 s **episodes/part41/work/early/night/workprint.mp4: speech versus pause level** · 18:32–18:34 draft 156 s · 18:37–18:43 draft 325 s · 18:50–18:50 full copy 38 s **stopped** · 18:50–18:55 full copy 262 s · 18:50 compaction 87 s · 19:01–19:05 full copy 235 s · 19:08–19:08 prep 5 s **shout: only 6.6 dB above everything else** · 19:10–19:15 full copy 283 s · 19:17 ready for you · 19:25 **the only thing i have to say is that the part where gus …** · 19:26 ready for you · 19:43 **I would just use his real voice. no tricks. and just add a …** · 19:48–19:48 rehearsal 43 s · 19:48–19:48 rehearsal 48 s · 19:49–19:49 rehearsal 28 s · 19:50 compaction 102 s · 20:03–20:07 full copy 258 s · 20:09 ready for you · 20:10 **release** · 20:11 compaction 49 s · 21:05 compaction 48 s

## Where the active time went

| Activity, minutes | Part 37 | Part 38 | Part 39 | Part 40 | Part 41 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Agent thinking and writing its next step | **41.6 · 57%** | **27.6 · 63%** | **30.4 · 61%** | **31.0 · 54%** | **73.8 · 52%** |
| Of that, compaction | 1.1 | 1.1 | 1.0 | 1.3 | 9.1 |
| Waiting on full copies that failed | 1.4 | 0 | 0 | 3.8 | 0.2 |
| Waiting on full copies that passed | 11.3 | 4.5 | 1.8 | 2.6 | 11.7 |
| Waiting on quick pre-checks | 0 | 0.2 | 0.3 | 0.7 | 0.8 |
| Waiting on standalone scene checks | 0.8 | 0 | 0 | 0 | 0 |
| Waiting on drafts that failed or were stopped | 0.1 | 0 | 6.1 | 0 | 4.6 |
| Waiting on drafts that passed | 2.3 | 3.1 | 4.2 | 6.2 | 6.6 |
| Waiting on previews and rehearsals | 2.7 | 0.5 | 1.0 | 0.7 | 10.5 |
| Waiting on voices, take lock and prep | 1.7 | 1.0 | 0.6 | 2.1 | 5.1 |
| Waiting on the queue for a free slot | 6.0 | 3.2 | 2.3 | 6.3 | 0.1 |
| Waiting on the listener | 2.3 | 0.4 | 0.3 | 0.7 | 5.9 |
| Waiting on scene trials and eye checks | 0.6 | 1.1 | 0 | 0.2 | 5.5 |
| Waiting on the gate | 0.1 | 0.2 | 0.2 | 0.1 | 0.1 |
| Waiting on the release | 0.2 | 0.4 | 0.2 | 0.3 | 0.2 |
| Waiting on everything else: own scripts, frames, reads, short looks | 2.5 | 1.7 | 2.8 | 2.2 | 16.8 |
| **Total** | **73.5** | **43.8** | **50.2** | **57.0** | **141.9** |
| Steps while a draft or full copy ran | 90 · 14.87M | 48 · 9.90M | 89 · 16.25M | 52 · 8.48M | 57 · 12.24M |

Thinking is time outside a tool call, including writing, model latency and compaction. Waiting is time inside one, charged to the job it was for, builds first.

**What the calls were for.** Labels come from a rule. On the two hand-labelled batches it agreed on 94.0% and 98.5% of calls.

| Calls by main purpose | Part 37 | Part 38 | Part 39 | Part 40 | Part 41 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Reads | 77 | 78 | 53 | 71 | 237 |
| Pure looks | 119 | 47 | 82 | 63 | 9 |
| Corner commands | 68 | 23 | 38 | 32 | 135 |
| The agent's own checks | 24 | 16 | 28 | 15 | 47 |
| Frames | 20 | 20 | 8 | 30 | 96 |
| Listening | 16 | 11 | 8 | 14 | 7 |
| Edits and other | 10 | 4 | 6 | 7 | 0 |
| Shell commands / ended with an error | 269 / 22 | 202 / 9 | 220 / 21 | 238 / 26 | 434 / 4 |

### Phases

Active minutes · of them thinking · steps · input.

| Phase | Part 37 | Part 38 | Part 39 | Part 40 | Part 41 |
| --- | ---: | ---: | ---: | ---: | ---: |
| R1, setup and reading | 1.0 · 0.9 · 7 · 156,190 | 0.9 · 0.9 · 7 · 145,301 | 1.0 · 0.9 · 6 · 161,525 | 1.2 · 1.1 · 7 · 221,977 | 4.9 · 4.4 · 14 · 1.88M |
| R1, voices and take lock | 5.4 · 3.6 · 23 · 1.66M | 26.5 · 19.4 · 133 · 20.67M | 4.3 · 3.2 · 15 · 1.27M | 19.1 · 15.6 · 88 · 13.10M | 31.1 · 18.9 · 43 · 10.53M |
| R1, directing and previews | 11.5 · 8.4 · 62 · 7.11M | 2.0 · 1.0 · 6 · 1.32M | 6.0 · 4.9 · 24 · 2.85M | 23.4 · 9.7 · 82 · 14.07M | 23.5 · 15.5 · 61 · 10.37M |
| R1, drafts and more directing | 15.2 · 11.8 · 106 · 17.36M |  | 14.7 · 10.8 · 89 · 14.52M | 5.4 · 0.5 · 18 · 1.19M | 26.6 · 7.3 · 67 · 20.61M |
| R1, full copies and review | 19.1 · 4.0 · 40 · 8.54M | 7.6 · 1.5 · 16 · 3.66M | 19.3 · 6.9 · 66 · 14.01M | 3.5 · 0.9 · 11 · 863,334 | 25.6 · 11.7 · 63 · 10.71M |
| R1, notes, gate and report | 4.7 · 3.4 · 25 · 2.99M | 5.3 · 4.2 · 32 · 1.67M | 4.1 · 3.2 · 20 · 2.01M | 3.3 · 2.6 · 23 · 2.52M | 2.2 · 1.6 · 9 · 2.50M |
| R2 | 15.9 · 8.9 · 72 · 7.14M | 1.6 · 0.7 · 8 · 200,141 | 0.8 · 0.5 · 6 · 500,727 | 1.0 · 0.5 · 6 · 452,452 | 1.4 · 1.4 · 4 · 1.21M |
| R3 | 0.2 · 0.2 · 1 · 157,079 |  |  |  | 26.0 · 12.7 · 58 · 10.07M |
| R4 | 0.4 · 0.2 · 3 · 473,842 |  |  |  | 0.6 · 0.4 · 5 · 1.01M |

### Commands

| Runs / failed or stopped / minutes | Part 37 | Part 38 | Part 39 | Part 40 | Part 41 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `prepare N`, quick pre-check | 2 / 0 / 0.7 | 1 / 0 / 0.4 | 4 / 1 / 1.8 | 3 / 1 / 1.3 | 5 / 0 / 0.8 |
| `prepare N --candidate`, full copy | 4 / 1 / 17.9 | 1 / 0 / 5.6 | 2 / 1 / 3.8 | 2 / 1 / 7.8 | 5 / 1 / 17.9 |
| `check N` | 2 / 0 / 0.9 | 0 | 0 | 0 | 0 |
| `build N workprint`, draft | 2 / 1 / 7.3 | 2 / 1 / 7.4 | 4 / 3 / 18.7 | 2 / 0 / 9.2 | 6 / 4 / 13.5 |
| `direct N` preview, rehearse, compile | 22 / 0 / 5.7 | 1 / 0 / 0.7 | 12 / 0 / 3.9 | 6 / 0 / 1.5 | 65 / 0 / 11.8 |
| `build N` voices, approve, prep | 9 / 0 / 5.6 | 2 / 0 / 3.8 | 3 / 0 / 2.1 | 6 / 1 / 5.2 | 27 / 1 / 9.9 |
| **All in the event log** | **41 / 2 / 38.0** | **7 / 1 / 17.9** | **25 / 5 / 30.3** | **19 / 3 / 25.1** | **108 / 6 / 53.9** |
| `direct N trial`, outside the log | 1 / 0 / 0.5 | 2 / 0 / 1.8 | 1 / 1 / 1.3 | 1 / 0 / 0.3 | 12 / 5 / 4.8 |
| `direct N eyes`, outside the log | 2 / 0 / 1.0 | 0 | 1 / 0 / 0.7 | 2 / 0 / 1.0 | 14 / 5 / 3.2 |
| `direct N check`, outside the log | 3 / 0 / 0.4 | 1 / 0 / 0.1 | 3 / 2 / 0.2 | 1 / 0 / 0.1 | 18 / 5 / 2.0 |
| `listen`, `review --listen`, outside the log | 25 / 0 / 5.9 | 12 / 0 / 3.7 | 17 / 0 / 3.0 | 28 / 1 / 4.8 | 57 / 0 / 10.5 |
| `review N`, outside the log | 0 | 0 | 0 | 0 | 5 / 0 / 0.5 |
| `gate N`, outside the log | 2 / 0 / 0.1 | 2 / 0 / 0.2 | 2 / 0 / 0.2 | 2 / 0 / 0.1 | 2 / 0 / 0.1 |
| `release N`, outside the log | 1 / 0 / 0.2 | 1 / 0 / 0.5 | 1 / 0 / 0.2 | 1 / 0 / 0.3 | 1 / 0 / 0.2 |

| Checks inside builds | Part 37 | Part 38 | Part 39 | Part 40 | Part 41 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Groups before the movie / with it | 6 / 3 | 2 / 1 | 4 / 1 | 4 / 2 | 11 / 4 |
| Groups that failed | 2 | 0 | 0 | 1 | 2 |
| Steps reused from an earlier group | 15 | 5 | 5 | 10 | 20 |
| Minutes in all | 18.3 | 8.6 | 11.8 | 9.4 | 17.0 |
| Slowest three, s | production-gates 316, production-screen 233, production-models 136 | production-gates 136, production-models 125, video-deep 106 | video-deep 183, production-models 161, production-gates 158 | production-models 139, production-gates 102, video-deep 89 | production-gates 248, production-screen 228, production-models 153 |

## Top time sinks, with evidence

These are overlapping views of production. Round times include work alongside jobs. Run times exclude the queue. Only the waiting rows above estimate how long a tool held the agent up.

1. **Starting the first draft of the wash took 59.4 active minutes** (Differences, 41). The agent read prior interiors and rig code at 17:24–17:31, heard an ordinary speaking voice at 17:36:45, tried processing and lead-ins through 17:47, then built Terry, the moving wash and its light (17:50–17:56). It adjusted the wave, eyes, card and foam before starting the draft at 18:23:24. The 31.1-minute voices phase above includes set work. The first voice job itself ran 284 seconds.
2. **Notes took 43.5 active minutes** (Rounds). In 41 a question took 1.38 minutes at 19:25. The 26.03-minute change at 19:43 coupled a new reading and longer pause to a turn and forehead slap. The agent reported 192 trial recordings at 19:50:32, alongside palm tests. In 37 the phone reveal, new lines and framing took 15.88 minutes from 18:30. Repeating the answer at 18:55 took 0.23. Neither film had a sound-only revision.
3. **Passing the checks still left 22.6 minutes to hand-over in 41 and 9.9 in 37** (Differences). At 18:55:47 the wash had passed. The agent improved framing, panic and foam at 18:58, then tried a gasp and another shout at 19:02–19:10, adjusting timing and echo. Two passing versions were superseded. In 37 a dark patch covered part of Marv's face as the window moved at 18:07:45. The agent reported it only at full resolution, fixed the pane and ran another 289-second copy. A blanket request to look harder at the draft would miss that distinction.
4. **Queueing blocked agents for about 17.9 minutes** (sum of Activity queue row) across 57.2 minutes in line (comparison). Part 38 used its 670-second voice queue for the watch, runners and handshake (17:23–17:34). Part 40 waited 548 seconds for a voice repair that failed in 6 seconds because the repair name was already used (17:29:44). Its 17:53:02 copy then queued for 282 seconds. Checking that name before joining the queue would have exposed the error sooner.
5. **Sound failures occupied 13.9 draft minutes** (393 + 276 + 164 seconds in the table below). Part 39's gunshots broke the encoded peak limit, then the speech-to-pause test even after the peak passed (17:47:03, 17:49:19, 17:57:16). In 41 the loud radio ending counted as a pause (18:28:24, 18:31:23 and `craft.py:16–37`). The film set a different overall limit and added checks on speech and the switch itself. A loud ending and buried words need different diagnoses.
6. **Part 40's failed copy took 9 minutes from request to result** (17:53:02–18:02:02, including the queue above). The job itself ran for 4.3 minutes, during which the agent spent 3.8 minutes blocked (Activity). The cut left Gus's mouth visible for just one frame of his opening line (18:04:13). The agent moved the cut and also replaced uncertain readings. The whole subsequent rebuild cannot be charged to the mouth test.

**Drafts and full copies.** A result in words is the first reason in the job's own log.

| Asked for | Film · round | Result | Seconds | To drawing / to movie / to result, s | Shared with one / two others, s | Other films building |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| 17:35:18 | 39 R1 draft | stopped | 159 | no movie | 0 / 0 | — |
| 17:39:12 | 37 R1 draft | clearance frames 0-50: thread and G's clothes overlap 27.0 mm, 176 edge crossings, deepest at (1.193, 1.057, -0.117), worst at 21 | 136 | no movie | 120 / 0 | 38 draft, 39 draft |
| 17:39:12 | 38 R1 draft | direction: direction.json: stale direction, run corner build N prep | 3 | no movie | 3 / 0 | 37 draft |
| 17:39:30 | 39 R1 draft | Loudness or peak headroom -14.3 LUFS (-16.5 to -13.8), -0.7 dBTP (max -1) | 393 | 300 / 84 / 9 | 393 / 0 | 37 draft, 38 draft |
| 17:39:48 | 38 R1 draft | pass | 440 after 99 queued | 292 / 46 / 102 | 440 / 0 | 37 draft, 39 draft, 40 draft |
| 17:42:48 | 40 R1 draft | pass | 339 after 196 queued | 175 / 36 / 128 | 339 / 0 | 37 draft, 38 draft, 39 copy, 39 draft |
| 17:45:02 | 37 R1 draft | pass | 299 after 225 queued | 192 / 28 / 79 | 299 / 0 | 38 draft, 39 copy, 39 draft, 40 draft |
| 17:48:57 | 39 R1 full copy | stopped | 0 after 14 queued | no movie | 0 / 0 | 37 draft, 40 draft |
| 17:49:12 | 39 R1 draft | episodes/part39/work/early/night/workprint.mp4: speech versus pause level | 276 after 150 queued | 167 / 34 / 75 | 276 / 0 | 37 draft, 38 copy, 40 draft |
| 17:51:50 | 38 R1 full copy | pass, handed over 5.3 min later | 338 after 117 queued | 165 / 83 / 90 | 338 / 0 | 37 copy, 39 draft, 40 copy |
| 17:53:02 | 40 R1 full copy | medal: check visible jaw and mouth pixels | 258 after 282 queued | 146 / 44 / 68 | 257 / 0 | 37 copy, 38 copy, 39 draft |
| 17:54:13 | 37 R1 full copy | ValueError gestures.py:31 workers: cannot safely start movie workers (multiple live threads) | 85 after 126 queued | no movie | 85 / 0 | 38 copy |
| 17:58:27 | 39 R1 draft | pass | 292 after 58 queued | 168 / 30 / 94 | 292 / 0 | 37 copy, 40 copy |
| 17:59:05 | 37 R1 full copy | pass, replaced, next started 0.4 min later | 369 after 176 queued | 163 / 102 / 104 | 362 / 0 | 39 draft, 39 copy, 40 copy |
| 18:04:25 | 39 R1 full copy | pass, handed over 4.1 min later | 227 | 18 / 112 / 98 | 227 / 0 | 37 copy, 40 draft |
| 18:07:42 | 40 R1 draft | pass | 215 after 29 queued | 79 / 42 / 94 | 196 / 0 | 37 copy, 39 copy |
| 18:08:32 | 37 R1 full copy | pass, handed over 4.7 min later | 289 | 149 / 70 / 71 | 248 / 0 | 40 draft, 40 copy |
| 18:12:27 | 40 R1 full copy | pass, handed over 3.3 min later | 213 | 100 / 49 / 64 | 54 / 0 | 37 copy |
| 18:23:24 | 41 R1 draft | ValueError episodes/part41/mix.py: stale direction, run corner build N prep | 11 | no movie | 0 / 0 | — |
| 18:23:48 | 41 R1 draft | ValueError shot=triple frame=606 ValueError wheel grip R out of reach by 0.0077 m | 19 | no movie | 0 / 0 | — |
| 18:25:47 | 41 R1 draft | no reason in its log | 137 | no movie | 0 / 0 | — |
| 18:28:24 | 41 R1 draft | episodes/part41/work/early/night/workprint.mp4: speech versus pause level | 164 | 72 / 41 / 50 | 0 / 0 | — |
| 18:32:23 | 41 R1 draft | pass | 156 | 80 / 46 / 30 | 0 / 0 | — |
| 18:37:51 | 41 R1 draft | pass | 325 | 117 / 92 / 117 | 323 / 0 | 37 copy |
| 18:37:54 | 37 R2 full copy | pass, handed over 2.7 min later | 330 | 111 / 61 / 159 | 323 / 0 | 41 draft |
| 18:50:02 | 41 R1 full copy | stopped | 38 | no movie | 0 / 0 | — |
| 18:50:56 | 41 R1 full copy | pass, replaced, next started 5.9 min later | 262 | 76 / 100 / 85 | 0 / 0 | — |
| 19:01:09 | 41 R1 full copy | pass, replaced, next started 5.9 min later | 235 | 80 / 85 / 70 | 0 / 0 | — |
| 19:10:58 | 41 R1 full copy | pass, handed over 2.2 min later | 283 | 88 / 86 / 108 | 0 / 0 | — |
| 20:03:20 | 41 R3 full copy | pass, handed over 1.6 min later | 258 | 82 / 87 / 89 | 0 / 0 | — |

**First voice jobs.**

| First voice job | Asked for | Queued, s | Seconds | Speech recorded, s | Seconds per second of speech | Recording at the same time |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Part 37 | 17:22:03 | 0 | 171 | 123.6 | 1.4 | Part 39 |
| Part 38 | 17:23:22 | 670 | 220 | 96.6 | 2.3 | Part 41 |
| Part 39 | 17:23:55 | 59 | 112 | 82.8 | 1.4 | Part 37, Part 40 |
| Part 40 | 17:24:33 | 133 | 146 | 98.4 | 1.5 | Part 39 |
| Part 41 | 17:28:51 | 21 | 284 | 177.5 | 1.6 | — |

**Thinking before each call.**

| Before each call, calls · minutes | Part 37 | Part 38 | Part 39 | Part 40 | Part 41 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Under 10 s | 290 · 27.4 | 166 · 15.5 | 188 · 18.1 | 187 · 18.5 | 430 · 14.8 |
| 10 to 30 s | 38 · 9.2 | 28 · 7.8 | 28 · 6.5 | 38 · 8.6 | 66 · 19.0 |
| 30 to 60 s | 5 · 3.3 | 4 · 2.9 | 4 · 2.5 | 4 · 2.9 | 22 · 15.6 |
| 1 to 3 min | 1 · 1.1 | 1 · 1.1 | 3 · 3.1 | 3 · 3.5 | 13 · 21.0 |
| Median, s | 5.6 | 5.8 | 6.0 | 6.3 | 1.9 |
| Median before short answers with 0 / 1 / 2 / 3+ jobs of the batch running, s | 3.8 / 4.6 / 5.0 / 5.5 | — / 4.2 / 4.8 / 4.7 | 4.1 / 4.7 / 5.1 / 5.2 | 4.0 / 5.1 / 5.1 / 5.9 | 1.3 / — / 1.3 / — |

## Top token sinks, with evidence

1. **Reading prompted 54.19M input** (sum of file-read row below). Part 41 alone used 18.60M after reads. At 17:25:04 and 17:25:10 it opened much of the cast library and an earlier film. Those steps added about 29k and 27k respectively (41, Carried longest, calls 22 and 25). It reopened its own files after compaction at 18:03:58. The carry estimate for Claude runs past summaries, so use the step totals for comparisons.
2. **Checking progress prompted 51.55M** (comparison and pure looks below). Of that, 19.47M followed still-running answers across 37–40. Part 37 alone used 17.53M after looks. See the one-second requests at 17:32:13 and 17:32:29 and the longer wait at 17:55:25. A look that finally collected a result had a purpose.
3. **Corner results prompted 49.32M** (sum of command row), including 28.64M in 41. At 18:58:36–39 one step launched a trial and several rehearsal strips. Images, long command output and source already in the conversation get read together. The carry table describes that same input from the other side.
4. **Output matters most to the price change.** Part 41 alone wrote 483,043 tokens including 257,114 of reasoning, against 272,666 total output for the whole earlier batch (Glance and comparison). At the fixed rate its output alone represents $19.32. The 388,798 in its first round preceded any owner notes (Rounds).

| What each step was answering, input | Part 37 | Part 38 | Part 39 | Part 40 | Part 41 |
| --- | ---: | ---: | ---: | ---: | ---: |
| A look at a running command, nothing else | 17.53M · 38% | 7.84M · 28% | 14.99M · 42% | 9.94M · 31% | 1.25M · 2% |
| A file read | 9.78M · 21% | 10.43M · 38% | 6.71M · 19% | 8.67M · 27% | 18.60M · 27% |
| The answer of a Corner command | 8.46M · 19% | 2.92M · 11% | 5.24M · 15% | 4.06M · 13% | 28.64M · 42% |
| A check of the agent's own | 3.11M · 7% | 2.12M · 8% | 4.62M · 13% | 2.29M · 7% | 7.14M · 10% |
| Frames viewed | 3.04M · 7% | 2.46M · 9% | 1.51M · 4% | 4.39M · 14% | 11.43M · 17% |
| A listening answer | 2.00M · 4% | 1.39M · 5% | 1.33M · 4% | 1.93M · 6% | 1.01M · 1% |
| An edit, your message or a fresh summary | 1.66M · 4% | 513,058 · 2% | 914,831 · 3% | 1.14M · 4% | 826,015 · 1% |

| What filled the conversation, tokens × steps that carried them | Part 37 | Part 38 | Part 39 | Part 40 | Part 41 |
| --- | ---: | ---: | ---: | ---: | ---: |
| File reads, guides and code | 18.65M · 53% | 15.43M · 72% | 13.63M · 51% | 16.92M · 68% | 139.75M · 66% |
| Pictures and what came with them | 7.03M · 20% | 1.99M · 9% | 5.53M · 21% | 3.96M · 16% | 36.30M · 17% |
| Output of the agent's own checks | 2.23M · 6% | 87,915 · 0% | 944,639 · 4% | 501,459 · 2% | 4.76M · 2% |
| Output of Corner commands | 4.12M · 12% | 3.40M · 16% | 4.05M · 15% | 2.05M · 8% | 29.18M · 14% |
| Output of looks at running commands | 2.73M · 8% | 503,900 · 2% | 1.51M · 6% | 1.09M · 4% | 420,447 · 0% |
| Listening, edits, other | 286,265 · 1% | 40,188 · 0% | 1.23M · 5% | 329,656 · 1% | 2.04M · 1% |
| **All carried** | **35.05M** | **21.45M** | **26.90M** | **24.86M** | **212.45M** |
| Of it, reads in the first 20 steps | 10.24M | 8.98M | 9.07M | 11.47M | 73.73M |
| Tokens added once / per active minute | 338,741 / 4,608 | 254,932 / 5,815 | 221,298 / 4,410 | 300,028 / 5,267 | 983,404 / 6,929 |
| Context when the first voice job began / ended | 37k / 78k | 35k / 169k | 48k / 96k | 61k / 117k | 279k / 55k |
| Context when the first draft began / ended | 134k / 153k | 172k / 172k | 139k / 154k | 194k / 222k | 248k / 251k |
| First step after each pause, input / uncached | 12k / 2.4k, 157k / 0.6k, 158k / 0.4k | 12k / 2.4k | 75k / 65.8k | 71k / 61.6k | 293k / 3.6k, 312k / 1.1k, 196k / 1.1k |

| Pure looks · input of the step after them | Part 37 | Part 38 | Part 39 | Part 40 | Part 41 |
| --- | ---: | ---: | ---: | ---: | ---: |
| The command was still running | 42 · 6.90M | 14 · 2.74M | 34 · 6.36M | 19 · 3.47M | 0 · 0 |
| Its answer had already been there | 46 · 6.59M | 19 · 2.90M | 37 · 6.70M | 15 · 2.14M | 2 · 577,817 |
| The look waited until the answer came | 31 · 4.04M | 14 · 2.21M | 11 · 1.93M | 29 · 4.32M | 7 · 1.52M |
| **All pure looks** | **119 · 17.53M** | **47 · 7.84M** | **82 · 14.99M** | **63 · 9.94M** | **9 · 1.25M** |
| Of them, back within 5 s with the job still running | 31 | 7 | 15 | 6 | 0 |
| Work that also looked | 40 | 49 | 32 | 50 | 23 |

## The virtual film crew

Corner should let an agent direct, and take the technical filmmaking off its hands. Custom code is no fault in itself. A new place, prop or joke may well need some, and less code never makes up for a weaker film.

**Hands are a useful test of what changed.** The [previous crew review](AUDIT-32-36.md#the-same-jobs-built-again) found a phone and pistol programmed from scratch in 33. Part 37 read the handset settings at 17:22:22 and assigned both phones to hands in `cues.json:209–210`. Part 39 opened the worked example at 17:23:22 and used `pistol` and `brace` for the two hands (`cues.json:169–170`). Those cues held the prop in place. Getting fingers past the bench on the way there still took a programmed path (39, 17:38:37 and `staging.py:24`).

**A cut, a camera move and a sound can now share a cue.** In 40 the camera starts moving as a line ends (`catch` in `cues.json`). In 41 it moves just before Terry turns away (`moment.bye-2`). The remaining custom view follows the position and rotation of a moving phone in 37 (`blocking.py:camera`). The unused camera hook in 41 just raises an error. Every `mix.py` calls the new effects kit. Parts 37 and 41 also shortened pauses in individual takes through `voices.json`.

**One film explains most of the fall in named timing.** Part 39 saved all its cuts and most actions as frame numbers, even though its final reach uses line names. It chose takes before filling in the cut (17:27:52–17:32:50). The record gives no reason for choosing frame numbers. Leaving 39 aside gives 103 of 115 shot starts and 170 of 187 action starts on named moments (Said in cues). That is about 90% and 91%, against the previous 96% and 87%.

**The missing direction is often “touch this, then let go.”** The `in_car` helper seats the riders and puts hands on the wheel or lap. The films then solve the arm again. Part 40 explicitly looked up pinch and pistol grips at 17:24:45–55 and used them inside `riders.py` to preserve an elbow planted on the armrest and a precise aim. Part 41 consulted holds at 17:25:12 and 17:39:11 but still wrote `knob.py` to learn that the fingers stopped short (18:46:48–18:47:11). [Rehearsal contacts](../../tools/corner/cornerctl/previews.py#L138) report overlap. Zero overlap can mean a perfect touch or a miss.

For the verdicts I checked `corner help` for helpers, phone ear, wheel grip, motion keys, through_glass, shadow stage, camera move, sound knock, radio and check_stems against those reads and the archived bodies. The verdict applies to the repeated job in this batch. The same function name or a shared maths call alone is weak evidence.

**Said in cues.** Counted from each film's saved cues and voices.

| Said in cues | Part 37 | Part 38 | Part 39 | Part 40 | Part 41 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shots / starting at a named moment | 25 / 23 | 33 / 25 | 33 / 0 | 30 / 29 | 27 / 26 |
| Cameras fixed / built-in move / own code | 23 / 1 / 1 | 31 / 2 / 0 | 27 / 6 / 0 | 26 / 4 / 0 | 20 / 7 / 0 |
| Cues / at a named moment | 29 / 24 | 38 / 33 | 64 / 9 | 49 / 48 | 71 / 65 |
| Kinds of cue | look 14, feel 11, hand 2, nod 2 | feel 18, look 17, almost 1, blink 1, lean 1 | feel 23, look 19, hand 12, blink 4, nod 2, lean 2, move 1, walk 1 | look 25, feel 18, blink 3, nod 2, almost 1 | look 43, feel 14, nod 5, lean 3, settle 3, almost 1, expression 1, blink 1 |
| Cues with settings of their own | 23 | 38 | 63 | 49 | 56 |
| Actors / placed by the engine / with idle life | 2 / 2 / 2 | 7 / 0 / 3 | 2 / 2 / 2 | 2 / 0 / 2 | 3 / 1 / 3 |
| Named moments, marks, surfaces, props | moments 4, props 2 | moments 2 | moments 1, marks 2, props 2 | moments 2, marks 2 | moments 21, marks 8 |
| Lines / takes tried | 23 / 60 | 20 / 46 | 27 / 57 | 21 / 59 | 20 / 69 |
| Engine and kit modules its code uses | business, directions, model, motion, sound | directions, footsteps, look, marv_pistol, mesh_checks, model, motion, screening, sound | directions, marv_pistol, model, motion, sound, street | business, directions, look, marv_pistol, model, motion, pistol_aim, sound | business, directions, look, model, motion, paint, sound, street_life |

**Left to the film.** Counted lines in the functions through which the engine lets a film do more than it does by itself.

| Counted lines in the engine's hooks | Part 37 | Part 38 | Part 39 | Part 40 | Part 41 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Movement and pose | 30 (base, pose) | 17 (base, pose) | 42 (pose) | 7 (base, pose) | 14 (base, pose) |
| Contact and things in hands | 2 (floor) | 19 (crossings, floor, details) | 18 (details) | 19 (crossings) | 3 (details) |
| Costume and cast | 0 | 41 (paint, cast, dress) | 0 | 0 | 56 (paint, cast, dress) |
| Camera | 6 (camera) | 0 | 0 | 0 | 2 (camera) |
| Stage, light and drawing | 38 (inputs, stage, prepare, draw) | 63 (inputs, prepare, stage, draw) | 53 (inputs, stage, prepare, draw) | 57 (inputs, stage, prepare, draw) | 51 (inputs, prepare, stage, draw) |
| Sound | 63 (levels, reflection, design) | 50 (levels, design) | 55 (levels, reflection, design) | 46 (repair, levels, reflection, design) | 72 (repair, levels, reflection, design) |
| Own checks | 30 (check) | 49 (check, check_stems) | 48 (check, check_stems) | 48 (check, check_stems) | 70 (check_stems, check) |

**Own code.** Lines and copies are counted. The split by purpose is an estimate that agreed with hand labels on 95% of lines.

| Own code, counted lines | Part 37 | Part 38 | Part 39 | Part 40 | Part 41 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Files / physical lines | 4 / 551 | 7 / 821 | 6 / 703 | 9 / 648 | 10 / 1,547 |
| **Counted lines, Python + shader files** | **458 + 0** | **658 + 67** | **550 + 73** | **529 + 38** | **1158 + 179** |
| Of them, also in an earlier film | 5 (Part 29) | 150 (Part 19, Part 21, Part 30, Part 31) | 154 (Part 31, Part 38) | 0 | 132 (Part 31, Part 39) |
| Estimate: scenery and props | 148 | 260, 149 new | 275, 171 new | 234 | 490, 365 new |
| Estimate: costume and cast | 0 | 20 | 0 | 0 | 41 |
| Estimate: light and shaders | 46, 41 new | 67, 28 new | 73, 23 new | 38 | 179, 172 new |
| Estimate: movement | 29 | 44 | 33 | 61 | 168 |
| Estimate: handling | 27 | 79 | 50 | 17 | 98 |
| Estimate: camera | 6 | 28 | 0 | 17 | 2 |
| Estimate: sound | 69 | 58 | 63 | 47 | 152 |
| Estimate: stage setup | 69 | 90 | 72 | 69 | 106 |
| Estimate: checks | 64 | 79 | 57 | 84 | 101 |

**Writing code.** Counted by the rule used since Part 26. These calls also contain planning, looking and testing, so their share is what programming touched, not what it cost.

| Writing code | Part 37 | Part 38 | Part 39 | Part 40 | Part 41 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Calls that changed film code + other calls with Python | 17 + 25 | 12 + 12 | 11 + 20 | 13 + 26 | 0 + 121 |
| **Their output tokens, share of all output** | **19,908 · 34%** | **17,605 · 40%** | **19,266 · 43%** | **22,291 · 41%** | **287,540 · 60%** |
| In round one | 14,169 of 44,194 | 17,605 of 43,083 | 19,266 of 44,206 | 22,291 of 53,903 | 236,490 of 388,798 |
| Minutes before those calls | 9.1 | 7.3 | 8.3 | 9.8 | 32.2 |
| Calls that changed only the script, cues or voices, output | 8 · 5,012 | 3 · 3,923 | 3 · 1,598 | 7 · 4,696 | 0 · 0 |

**Helpers more than one film wrote for itself,** since Part 26. Small ones count as the same when they wrap the same calls, whatever a film named them. Verdicts are *missing from the engine*, *in the engine but hard to find*, *in the engine and needlessly rebuilt*, or *right to be the film's own*.

| Helper | Films | Lines in all | What makes them the same | Engine function of that name | Verdict |
| --- | ---: | ---: | --- | ---: | --- |
| `bed`, `brush`, `fx`, `hit`, `place`, `spot` | 26, 31, 32, 33, 36, 41 | 16 | `session.add` | `acting.place`, `footwork.place`, `footwork.spot`, `pistol_aim.place`, `players.brush`, `street.place`, `street_life.place`, `subtitles.place` | Right to be the film's own. In 41, `mix.py:117` rounds the frame and supplies local fade and stem defaults to `Session.add`. The other namesakes in the engine place people or objects. |
| `at` | 26, 28, 40 | 6 | same name | `directions.at` | Right to be the film's own. A case coordinate in 26, a curve in 28, a shorthand for `when` on shot starts in 40 (`craft.py:35`). |
| `brush`, `folder`, `wave` | 26, 32, 40 | 13 | `np.sin` | `players.brush` | Right to be the film's own. A sound wave, a rustle and the slight drift of a citation folder (40, `riders.py:12`) share only a sine. |
| `car`, `parked` | 31, 39, 41 | 19 | `coupe.layers, scope.upload` | — | Missing from the engine. A reusable pair of already uploaded car layers with and without windows. `through_glass` builds fresh layers. Compare 39's copy of 31 (17:24:13) and 41's extra foam binding after reading the engine (17:24:50). |
| `e` | 26, 29, 41 | 7 | same name | — | Right to be the film's own. In 41 this is just a short spelling of `motion.ease` (`blocking.py:40`, guide read 17:24:10). The earlier polynomial in 29 is gone. |
| `fists`, `hawk`, `knock`, `tap`, `yelling` | 26, 32, 41 | 23 | `np.exp` | `sound.knock` | Right to be the film's own. A nose, an impact decay, a tapping sound and a changing jaw share maths. `sound.knock` is wood. The heavier glass impact won the comparison in 41 at 18:50:35. |
| `gus` | 26, 29, 41 | 68 | same name | — | Right to be the film's own. In 41 he traces the page and slaps his forehead. The agent looked up the palm at 19:44:29. Neither the case in 26 nor the report in 29 follows his brow. |
| `marv` | 26, 29, 41 | 44 | same name | — | Missing from the engine. The names alone prove little. The repeated job is going from wheel to radio and back in 38 and 41 (`blocking.py:121` and `:234`). Both construct the starting wrist again after `in_car`. |
| `fx` | 27, 39 | 4 | `s.add` | — | Right to be the film's own. Both abbreviate placing custom samples. Part 39 uses `s.fx` too (`mix.py:26–61`). Its local call supplies a waveform, the kit takes an effect name. |
| `keys` | 27, 41 | 11 | same name | `motion.keys` | In the engine and needlessly rebuilt. Part 41 saw the `motion.keys` import in 17's `acting.py` at 17:25:10. Its scalar version (`blocking.py:44`) repeats the easing loop. A thin adapter could select the first value. The earlier read preceded compaction. |
| `machine` | 40, 41 | 45 | same name | — | Right to be the film's own. A tipping scooter mesh in 40 (`scooter.py:93`) and wash machinery sound in 41 (`mix.py:86`) have different jobs. |
| `prop` | 27, 37 | 30 | same name | — | Right to be the film's own. Part 27 makes meshes for checks. Part 37 times a handset lift, scroll and vibration while using shared grips (`blocking.py:12`, `cues.json:209–210`). |
| `radio` | 37, 41 | 33 | same name | — | Missing from the engine. Both filter music to sound like a dashboard speaker and change its level at a cue (37 `mix.py:41` and 41 `mix.py:60`). Leave the dip on the buzz and the track change to the director. |
| `solve` | 27, 38 | 47 | same name | `seat_fit.solve` | Right to be the film's own. Part 38 read the fittings and 27's pistol work at 17:23:45–17:24:15. It combines runners, starter and offered hand with `in_car`. A seat fit alone cannot choose those poses. |

**The largest new pieces that are not scenery.** Same verdicts.

| Piece | New lines | Where | Estimated purpose | Verdict |
| --- | ---: | --- | --- | --- |
| `design` | 250 | Part 37 [58](../../archive/corner/part37/mix.py#L19) · Part 38 [48](../../archive/corner/part38/mix.py#L16) · Part 39 [47](../../archive/corner/part39/mix.py#L24) · Part 40 [35](../../archive/corner/part40/mix.py#L20) · Part 41 [62](../../archive/corner/part41/mix.py#L112) | sound | Right to be the film's own. All use the effects kit. The motor, starter, range, scooter and wash still need their own sound and timing. Separate out the recurring radio treatment above. |
| `check` | 191 | Part 37 [30](../../archive/corner/part37/craft.py#L45) · Part 38 [39](../../archive/corner/part38/craft.py#L42) · Part 39 [36](../../archive/corner/part39/craft.py#L12) · Part 40 [35](../../archive/corner/part40/craft.py#L26) · Part 41 [51](../../archive/corner/part41/craft.py#L60) | checks | Right to be the film's own. The point of the tests differs, from keeping a reply hidden in 37 to proving the elbow clears its support in 40 and Terry's wave clears the page in 41. Share the distance measurement. |
| `wash.glsl` | 172 | Part 41 [172](../../archive/corner/part41/wash.glsl#L1) | light and shaders | Right to be the film's own. The wash has to shut off the view, change the cabin light and clear again. Part 41 studied the standard glass and light at 17:39:19–21 and refined the coverage at 18:31–18:32. |
| `prepare` | 100 | Part 37 [9](../../archive/corner/part37/staging.py#L314) · Part 38 [34](../../archive/corner/part38/staging.py#L103) · Part 39 [18](../../archive/corner/part39/staging.py#L298) · Part 40 [22](../../archive/corner/part40/staging.py#L48) · Part 41 [17](../../archive/corner/part41/staging.py#L72) | stage setup | Right to be the film's own. A moving race, changing targets, a falling scooter and a moving gantry exceed the fixed set in `studio.scene`. Parts 38 and 39 used its shadow helpers separately. |
| `stage` | 95 | Part 37 [17](../../archive/corner/part37/staging.py#L295) · Part 38 [12](../../archive/corner/part38/staging.py#L139) · Part 39 [23](../../archive/corner/part39/staging.py#L273) · Part 40 [24](../../archive/corner/part40/staging.py#L21) · Part 41 [19](../../archive/corner/part41/staging.py#L95) | stage setup | Missing from the engine. The recurring part is setting up a live cast, coupe materials and reusable glass passes together. `studio.scene` covers a fixed set. Keep the mirror removal in 40 and foam in 41 local. |
| `pose` | 79 | Part 37 [27](../../archive/corner/part37/staging.py#L13) · Part 38 [2](../../archive/corner/part38/staging.py#L20) · Part 39 [42](../../archive/corner/part39/staging.py#L24) · Part 40 [2](../../archive/corner/part40/staging.py#L17) · Part 41 [6](../../archive/corner/part41/staging.py#L24) | handling, movement | Missing from the engine. Both 37 and 41 solve a fist meeting a side window, and 38 and 41 leave the wheel. The hooks also contain unique thumb, watch and earmuff work that should stay. |
| `check_stems` | 54 | Part 38 [10](../../archive/corner/part38/craft.py#L86) · Part 39 [12](../../archive/corner/part39/craft.py#L52) · Part 40 [13](../../archive/corner/part40/craft.py#L66) · Part 41 [19](../../archive/corner/part41/craft.py#L19) | checks | Missing from the engine. Parts 38–41 each test silence or level over a span and impact timing. `direct levels` reports levels. It cannot assert the first hit against a named frame. Keep the thresholds local. |
| `draw` | 51 | Part 37 [10](../../archive/corner/part37/staging.py#L325) · Part 38 [13](../../archive/corner/part38/staging.py#L153) · Part 39 [10](../../archive/corner/part39/staging.py#L318) · Part 40 [9](../../archive/corner/part40/staging.py#L72) · Part 41 [9](../../archive/corner/part41/staging.py#L117) | stage setup | Right to be the film's own. Part 38 uses `through_glass` where it fits. The rising edge in 37, range flash in 39 and wash light in 41 need different passes even if the car setup is shared. |

## Differences between the films

|  | Part 37 | Part 38 | Part 39 | Part 40 | Part 41 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shots, lines, seconds | 25, 23, 59.1 | 33, 20, 54.5 | 33, 27, 53.6 | 30, 21, 54.4 | 27, 20, 59.9 |
| New lines of own code | 453 | 575 | 469 | 567 | 1205 |
| Round one, min | 57.0 | 42.3 | 49.4 | 55.9 | 113.9 |
| Kickoff to first draft / first full copy, min | 18.1 / 33.1 | 16.8 / 29.4 | 12.3 / 26.0 | 19.5 / 29.7 | 59.4 / 86.0 |
| Drafts failed or stopped | 1 of 2 | 1 of 2 | 3 of 4 | 0 of 2 | 4 of 6 |
| Full copies failed or stopped | 1 of 4 | 0 of 1 | 1 of 2 | 1 of 2 | 1 of 5 |
| Passing copies replaced in round one | 1 | 0 | 0 | 0 | 2 |
| First passing copy to hand-over, min | 9.9 | 5.3 | 4.1 | 3.3 | 22.6 |
| Your notes, rounds and min | 2, 16.1 | 0, 0 | 0, 0 | 0, 0 | 2, 27.4 |
| Pure looks / work that also looked | 119 / 40 | 47 / 49 | 82 / 32 | 63 / 50 | 9 / 23 |

**The Step Challenge and The Deluxe each had 20 lines.** The faster film had more shots. Part 38 sketched the runners and tested the watch while voices waited (17:28:39–17:32:19). It corrected a stale preparation in seconds, caught reversed finish lettering and a hard-to-see starter in the draft (17:49:26), then needed one full copy and no note. Its first review was ready in 42.3 minutes, before 41 had even asked for a draft at 59.4 (Differences).

**The 98.1-minute spread in active work began with the first cut.** From Rounds, about 71.6 minutes of it came before feedback. The moving foam had to hide and reveal the same view, the brushes had to clear the car, and hands had to hit glass and turn a knob (41, `PROMPT.md`, 18:45:17–18:48:33). Stale direction, a wheel reach, a mid-build edit and the audio test cost early attempts. Later copies were chiefly refinements. The 27.4 minutes of notes included a real change of ending. Release was quicker in 41. It lost just 0.1 minute to the queue against 3.2 in 38, and all its full copies ran alone (Activity, Drafts and full copies). The records cannot separate the effects of the story, the agent's choices and a different model.

## Against Parts 32 to 36

Both batches were measured by the same rules. They differ in size, stories, load and tools, so read the last column with the first five rows.

| Measure | Parts 32 to 36, 5 films | Parts 37 to 41, 5 films | Per film |
| --- | ---: | ---: | ---: |
| Note rounds between review and release | 2 | 4 | 0.4 → 0.8, +100% |
| Shots | 114 | 148 | 22.8 → 29.6, +30% |
| Spoken lines | 105 | 111 | 21.0 → 22.2, +6% |
| Film seconds | 266.7 | 281.5 | 53.3 → 56.3, +6% |
| Build time shared with another film | 83% | 70% |  |
| **Active min** | 323.3 | 366.4 | 64.7 → 73.3, +13% |
| Thinking min | 203.2 | 204.4 | 40.6 → 40.9, +1% |
| Blocked min | 120.1 | 162.0 | 24.0 → 32.4, +35% |
| **Round one min** | 297.1 | 318.4 | 59.4 → 63.7, +7% |
| Round one steps | 1,239 | 1,163 | 248 → 233, -6% |
| Round one input | 171.97M | 188.67M | 34.39M → 37.73M, +10% |
| Round one output | 249,532 | 574,184 | 49,906 → 114,837, +130% |
| Kickoff to first draft, min | mean 20.6 | mean 25.2 | 20.6 → 25.2, +22% |
| Kickoff to first full copy, min | mean 39.4 | mean 40.9 | 39.4 → 40.9, +4% |
| First voice job, seconds per second of speech | 6.3 | 1.6 |  |
| Voices, take lock and prep, run min | 67.1 | 26.6 | 13.4 → 5.3, -60% |
| Runs queued for a free slot, min | 0.0 | 57.2 | 0.0 → 11.4 |
| Drafts, run min | 53.0 | 56.1 | 10.6 → 11.2, +6% |
| Drafts failed or stopped, of all | 29% | 56% |  |
| Their run min | 3.3 | 21.6 | 0.7 → 4.3, +554% |
| Full copies, run min | 77.6 | 53.1 | 15.5 → 10.6, -32% |
| Full copies failed or stopped, of all | 23% | 29% |  |
| Their run min | 13.0 | 6.4 | 2.6 → 1.3, -51% |
| Failed only after the movie was drawn | 1 | 1 | 0.2 → 0.2, +0% |
| Passing copies replaced in round one | 3 | 3 | 0.6 → 0.6, +0% |
| First passing copy to hand-over, min | mean 8.6 | mean 9.0 | 8.6 → 9.0, +5% |
| Previews and rehearsals, run min | 20.4 | 23.5 | 4.1 → 4.7, +15% |
| Checks inside builds, min | 88.0 | 65.2 | 17.6 → 13.0, -26% |
| Note rounds, min | 21.4 | 43.5 | 4.3 → 8.7, +104% |
| Release rounds, min | 4.9 | 4.5 | 1.0 → 0.9, -8% |
| Steps | 1,359 | 1,326 | 272 → 265, -2% |
| Tool calls | 1,343 | 1,519 | 269 → 304, +13% |
| **Input** | 186.04M | 209.88M | 37.21M → 41.98M, +13% |
| Uncached input | 1.76M | 3.08M | 351,800 → 616,316, +75% |
| Uncached on the first step after a pause | mean 20,794 | mean 26,557 | 20,794 → 26,557, +28% |
| **Output** | 272,666 | 685,851 | 54,533 → 137,170, +152% |
| Reasoning within it | 46,858 | 285,450 | 9,372 → 57,090, +509% |
| Images | 278 | 282 | 55.6 → 56.4, +1% |
| Compactions | 4 | 10 | 0.8 → 2.0, +150% |
| Logged commands, min | 222.9 | 165.2 | 44.6 → 33.0, -26% |
| Logged commands failed or stopped, of all | 6% | 8% |  |
| Pure looks | 472 | 320 | 94.4 → 64.0, -32% |
| Of them, job still running | 238 | 109 | 47.6 → 21.8, -54% |
| Input after pure looks | 68.20M | 51.55M | 13.64M → 10.31M, -24% |
| Work that also looked | 191 | 194 | 38.2 → 38.8, +2% |
| Goose's estimate, $ | 35.06 | 13.99 | 7.01 → 2.80, -60% |
| Same tokens at one fixed rate, $ | 24.98 | 52.09 | 5.00 → 10.42, +109% |
| **Own code, counted lines** | 2,483 | 3,710 | 497 → 742, +49% |
| Of them new | 2,483 | 3,269 | 497 → 654, +32% |
| **Programming share of output** | 32% | 53% |  |
| Programming min | 40.8 | 66.7 | 8.2 → 13.3, +63% |
| Shots starting at a named moment | 96% | 70% |  |
| Cues at a named moment | 87% | 71% |  |
| Shots with a camera in own code | 2% | 1% |  |
| First kickoff to the last first review, clock min | 79 | 117 |  |
| First kickoff to the last release, clock min | 154 | 170 |  |
| Clock min with 1+ / 2+ / 3+ builds of the batch running | 58.7 / 36.1 / 25.4 | 71.0 / 38.1 / 0.0 |  |
| Median passing full copy with no other build / with company, s | 198 / 551 | 260 / 309 |  |

**Waiting accounts for almost the entire increase.** Blocked time grew by 41.9 minutes across the batch while thinking grew by 1.2 (comparison). These are the same minutes split by round in the summary. More shots, a little more dialogue and longer films added work. Note rounds doubled, but only 37 and 41 needed a new cut after review. The first four reviews were ready by 18:19:15, about 58 minutes from the first kickoff. The last came at 19:17:53 (Rounds). This explains why the wall clock worsened more than the mean.

**The new limits visibly changed concurrency.** Time with at least three simultaneous builds went from 25.4 minutes to zero. The median for a passing copy sharing the machine fell, while the solo median rose from 198 to 260 seconds. All current solo passes belong to 41 (build table). Logged running time fell 57.7 minutes while queues added 57.2 (comparison). Agents could work during a queue, and late failures still occupied the machine. The two batches cannot establish an optimal slot count or a net saving from the caps alone.

**The mix of agents matters.** The previous films all used Codex ([previous scope](AUDIT-32-36.md#in-short)). The four Codex films here averaged 35.25M input and about 39% of their combined output touched programming (Glance and Writing code), against 37.21M and 32% previously. Even these films did more custom work around cars and props. The one Claude film accounts for 1.60M of 3.08M uncached input and most of the output. The four-film comparison shows how sensitive the average is to one production.

### Did the recommended changes land?

| # | Earlier recommendation | What it promised | In place? | What happened |
| --- | --- | ---: | --- | --- |
| 1 | Let commands finish before asking about them | 191 looks came back within 5 s with the job still running, 24.6M. Another 147 collected results late, 22.4M and up to 15.1 min. Target **25M input and 8–15 active min** | Partly. `6a46e31` added long-wait instructions, rejoin and exit 5. The calling tool can still yield early. | Pure looks fell 472 → 320, after-look input 68.20M → 51.55M (comparison). Fast misses fell to 59 (pure looks table). Shorter builds and 41's nine looks help explain it. Parts 37 and 39 still asked after a second (17:32:13, 17:31:32). No isolated time gain. |
| 2 | One voice job at a time, sized to 8 threads. Then test a cap on builds | Replay gives **about 3 active min per film, 15 per batch**, from voices alone. Up to 37 min of slower steps may shrink too. Build cap unproven | Slots yes. `6a46e31` tested and set one voice and two render slots (`corner.toml`). No general worker resizing in that change. | The caps changed concurrency. Speech cost fell 6.3 → 1.6 seconds per second, voice/prep jobs 67.1 → 26.6 minutes. With 57.2 minutes queued across both pools and different workloads, the promised active saving is unproven (comparison). |
| 3 | Look through the whole draft before the first full-quality copy | 33 and 36 took 28 min longer than a clean hand-over. Two flaws were visible in the drafts. Target **12–20 min on a batch like this** | Partial practice. The guide offers a workprint review. `CONTRACT.md` calls for watching the whole review copy. | 38 caught lettering and prop problems at 17:49:26. 40 sampled every shot at 17:51:46 and still missed the mouth. Replacements stayed at three and mean hand-over rose 8.6 → 9.0 minutes (comparison). No batch gain. |
| 4 | Test late changes in motion, check every frame, retry the start-up fault | Part 32 lost 11.3 min and Part 33 4.9. Target **about 12 min on a batch like this** | Partial. `299a033` added `rehearse --motion`. `measure.trial` can survey declared crossings across the film. Automatic reach and grip checks still sample. No worker retry in `scene_trials.py`. | 41 scanned changed shots at 20:00:16 and 20:02:30. Failed copies cost 13.0 → 6.4 run minutes, but two stops cost only 0 and 38 seconds and one late failure remains (build table). The worker fault returned in 37 at 17:54:13. No clean attribution. |
| 5 | Start notes and late releases from a short summary | Part 33's note, 9.37M against about 4.0M from a 30k start, and **about 200k uncached**. Two releases, another 1.3M | Partial. `6a46e31` supplies `status --resume --brief`. It cannot choose how much history the host sends. | 37 R2 and 38 R2 opened at 12k and used 7.14M and 0.20M. Releases in 39 and 40 opened at 75k and 71k, and 41's edit at 312k (Rounds, first steps after pauses). Average uncached restart grew 20,794 → 26,557. Fresh threads and very different notes confound the comparison. |
| 6 | Give agents a short list of helpers instead of the source | A quarter of 54.7M first-20 read carry is **13.7M input** | Yes. `corner help helpers` in `6a46e31`, extended in `299a033`. Parts 39 and 40 opened it at 17:23:12 and 17:23:39. | First-20 read carry for 37–40 sums to 39.76M, about 9.94M each against 10.94M before (carry table, previous promise). They also opened source. The 73.73M estimate for 41 is unreliable across compactions. No demonstrated batch saving. |
| 7 | Keep the picture when only the sound changes, recognise each take once | **About 3 min per sound-only note.** Part 32's took 364 s for no changed frame. Voice share to be measured | No general picture reuse. `voicebank.py:195–196` still runs `words.listen` and `sound.hear` on pending takes. | No comparable sound-only note. Both edits changed picture, with 330 and 258 seconds for the new copies (37 R2 and 41 R3, build table). The shorter voice runs coincide with the queue. No evidence that recognition was eliminated. |
| 8 | Log what is missing, drop the Goose note, fix discovery | 53 min of commands outside the log, twelve tool searches, one false thread. Small production saving, better measurement | Partial. `510715b` links backends and classifies calls. The event gaps and Goose prompt remain. | The Commands table still puts trials, eyes and listening outside the log. Tool searches persist (37 at 17:21:09, 38 at 17:22:30). Discovery missed all five productions this time (scope check below). Better coverage after mapping, no production saving shown. |
| 9 | Show agents worked examples of holds where they already look | Six of the eight films since hand cues exist built holds by hand. Part 33's pistol pose cost 5.5 min and 6.9M input, its phone hold 4.9 min. Target **about 8 min and 5M input on a batch like this** | Yes. `299a033` added examples and brief guidance. See `corner help holds` and the saved briefs of 37–40. | 37 and 39 used the example grips. But 38, 40 and 41 still handled things without hand cues, three films as before (Said in cues and previous baseline notes). Different contacts and custom paths make the promised time saving unproven. |
| 10 | Compare versions of a pose, grip or cue side by side | Five of five films, 42 private scripts, 9.5 min with their runs. Perhaps half, **4–5 min on a batch like this** | Yes after audition. `299a033` added `--try`, `--draft` and `--contacts`. `previews.audition` still needs the voice bank. | 37 tested gaze alternatives at 17:49:38. 39 and 40 requested contacts at 17:34:18 and 17:53:55. Private tests remained for pre-audition frames (38 at 17:30:13) and gaps (41 at 18:46:48). Preview time rose 20.4 → 23.5 minutes. No comparable count of private variants. |
| 11 | A small sound kit | 10 of 11 films, 53 lines and half a minute each this time. **2–3 min on a batch like this**, steadier sound | Yes. `299a033` added `Session.fx` and per-read `shorten`. | All five used effects. Estimated sound code totals 389 lines against the previous 267 ([previous crew](AUDIT-32-36.md#the-same-jobs-built-again)). 41 alone has 152 (Own code), including bespoke effects. Clear adoption, no measured time saving. |
| 12 | Let a camera move start or end on a word | 4 of 11 films programmed a move for part of a shot. Part 32's failed a full-quality copy after 394 s. Little time in most films, **more to direct with** | Yes. `299a033` added `at` and `over` on camera moves. | 40 and 41 actually used partial moves (crew examples). Shots needing camera code fell 2% → 1% (comparison). The only one follows a phone. The new control served these shots. Different camera choices preclude assigning minutes. |
| 13 | Getting up and sitting down as cues | 3 of the 8 films since Part 29. Little time, **more physical comedy** | Yes. Timed `place` with `sit` or `stand` in `299a033` and `DIRECTING.md`. | No `place` among the cue kinds. Starting in a seat or cutting to the car did not test a continuous rise. No saving to claim. |
| 14 | A ready stage with soft shadows under feet, furniture and props | 11 and 8 of 11 films, 48 lines each. **About 1 min on a batch like this**, less engine source to read | Yes for fixed sets. `299a033` added `studio.scene` and optional contact shadows. | 38 and 39 used `under` and `shadow` in `staging.py`. All five still supplied stage, prepare and draw. Estimated stage setup totals 406 lines against 238 before (Own code and [previous crew](AUDIT-32-36.md#the-same-jobs-built-again)). Cars and moving sets limit the comparison. |
| 15 | Clothes for extras, words on props | 5 of 11 films each. Little time, **more varied crowds and props** | No general extra wardrobe or prop lettering helper in these changes. `model.Mesh` still takes prepared textures. | 38 and 41 wrote 41 and 56 costume-hook lines for runners and Terry (hooks, `characters/team.py` and `characters/terry.py`). Text still came from film code, e.g. 37 `staging.py:60` and 41 `paper.py:37`. No saving shown. |

Changes to the engine, tools and guides between the two batches:

* Dec 25 12:38 `6a46e31` Coordinate Corner voice and render jobs and keep revisions small
* Dec 25 13:04 `510715b` Audit batches of released films with one command and one guide
* Dec 25 14:38 `299a033` Let directors rehearse grips, time camera moves and stage seated actions

## Discrepancies found while checking

1. Part 37: it was made in 2 threads.
2. Part 38: 1 round after the release left out.
3. Part 38: it was made in 2 threads.
4. Part 39: it was made in 2 threads.
5. Part 40: it was made in 2 threads.
6. Left out on purpose, planning sessions: `20261225_63`, `20261225_64`, `20261225_65`, `20261225_66`, `20261225_67`.
7. **Included, despite the helper label in discovery.** The first `--draft` found no readable production for any part. `corner metrics --discover N` for each of 37–41 put `20261225_68`, `20261225_70`, `20261225_72`, `20261225_73` and `20261225_74` and their backend records under helpers. Each opens “Implement Part N” with the matching episode plan. [The classifier](../../tools/corner/cornerctl/commands/metrics.py#L279) expects “Corner” before “Part”. [The discrepancy list](../../tools/corner/cornerctl/auditreport.py#L568) prints the discovery labels again even when the registry supplied the measurements. Its original “left out” line was false.

8. **Scope verified after correction.** I matched the owner messages in those Goose sessions to the production threads and approved hashes, entered only the production links in [sessions.toml](../../tools/corner/metrics/sessions.toml), then reran `corner metrics --audit 37-41 --draft`. The two-thread entries above are continuations. Part 37 resumed for the note and release, 38–40 for release, and 41 stayed in one Claude transcript. Glance now gives 4 + 2 + 2 + 2 + 4 = 14 rounds and 14 owner messages, with one successful release per film (Commands). Each delivered MP4's SHA-256 matched the approval, the verified entry in `archive/corner-releases/partN.jsonl` and the card. The record table gives the prefixes.
9. **Some round labels repeat the kickoff.** Goose supplied earlier messages on restart. The 18:30 and 18:55 messages in 37 are the ending note and a request to repeat the answer. The similar repeat in 38 at 18:55 came after release and is correctly excluded (Goose `20261225_68`, `20261225_70`). In 41 the question at 19:25 and the instruction at 19:43 are separate rounds. The totals count four intervening messages and two actual edits.
10. **One failed draft has a reason.** The last line of [41's job log](../../archive/corner/part41/checks/cli/build-20261226T002548Z.log) reports stale `blocking.py`. Calls 231 and 233 changed the fist and pane during the 18:25:47–18:28:04 job. The summary skips lines beginning `FAIL movie:` ([reason](../../tools/corner/cornerctl/audit.py#L80)). Keep the 137 seconds as a failed run.
11. **Voice handoffs look like overlaps.** The first-voice table estimates starts from event durations and whole-second queue stamps. The [waiting log for 38](../../archive/corner/part38/checks/cli/build-20261225T232322Z.log) shows the slot changing hands at 17:24:55, 17:26:47, 17:29:13, 17:33:56 and 17:34:32 local. These boundaries explain the apparent neighbours. There is no evidence here of sustained simultaneous Corner voice jobs. Queue order was not arrival order.
12. **Claude's summary boundaries distort two estimates.** The last two compactions in 41 start at 20:11:53 and 21:05:26, after the 20:11:26 reply. [The reader](../../tools/corner/cornerctl/sources/claude.py#L146) associates them with the last round. Leave the generated rows for comparison, but 49 + 48 seconds of the 9.1 minutes shown fall outside active production. The reply still ends the clock. Claude records compactions separately, while [the carry calculation](../../tools/corner/cornerctl/audit.py#L250) stops at a step labelled `fold`. This explains how the 212.45M carry estimate can exceed 68.90M actual input.
13. **Calls and steps differ.** Claude can attach several calls to a step (41, 18:58:36–39). Look subrows count steps containing such calls, while the total assigns a single main purpose. [Programming output](../../tools/corner/cornerctl/auditreport.py#L221) credits a step per qualifying call, so a shared step can receive repeated credit. Shell writes can also disappear into reads, as with `wash.glsl` at 17:54:12. The 60% share is approximate. The 69 takes for 41 describe the saved bank, excluding the separate scratch search at 19:44–19:50.
14. **Use one yardstick.** The earlier summary's 481 looks and $4.88 per film become 472 and $5.00 in Corner's remeasurement ([previous summary](AUDIT-32-36.md#in-short), comparison). I used the latter pair. The Goose ledger shows very little cost in 37 and 38 and none in 41 despite the recorded tokens. The records do not explain the pricing gap.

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
| **Part 37** | **73.5** | **57.0** | **339** | **45.6** | **59** | **62** | **38.0** | **1 of 4** | **2 + 2 checks** | **22** | **4** |
| **Part 38** | **43.8** | **42.3** | **202** | **27.7** | **44** | **36** | **17.9** | **0 of 1** | **1** | **1** | **2** |
| **Part 39** | **50.2** | **49.4** | **226** | **35.3** | **45** | **32** | **30.3** | **1 of 2** | **4** | **12** | **2** |
| **Part 40** | **57.0** | **55.9** | **235** | **32.4** | **55** | **56** | **25.1** | **1 of 2, 1 after render** | **3** | **6** | **2** |
| **Part 41** | **141.9** | **113.9** | **324** | **68.9** | **483** | **96** | **53.9** | **1 of 5** | **5** | **65** | **4** |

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
| **Part 37** | **4.6** | **0.62M** | **25.1** | **119 / 40** | **54.9 min** | **— / 289, 330, 369 s** | **16.1** |
| **Part 38** | **4.6** | **0.63M** | **13.0** | **47 / 49** | **38.3 min** | **— / 338 s** | **0** |
| **Part 39** | **4.5** | **0.70M** | **22.5** | **82 / 32** | **47.0 min** | **— / 227 s** | **0** |
| **Part 40** | **4.1** | **0.57M** | **17.1** | **63 / 50** | **39.7 min** | **— / 213 s** | **0** |
| **Part 41** | **2.3** | **0.49M** | **31.5** | **9 / 23** | **9.4 min** | **235, 258, 262, 283 / — s** | **27.4** |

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
| **Part 37** | **458** | **453** | **42** | **19,908** | **34%** | **9.1** | **23 of 25** | **24 of 29** | **1** | **23 / 60** |
| **Part 38** | **725** | **575** | **24** | **17,605** | **40%** | **7.3** | **25 of 33** | **33 of 38** | **0** | **20 / 46** |
| **Part 39** | **623** | **469** | **31** | **19,266** | **43%** | **8.3** | **0 of 33** | **9 of 64** | **0** | **27 / 57** |
| **Part 40** | **567** | **567** | **39** | **22,291** | **41%** | **9.8** | **29 of 30** | **48 of 49** | **0** | **21 / 59** |
| **Part 41** | **1337** | **1205** | **121** | **287,540** | **60%** | **32.2** | **26 of 27** | **65 of 71** | **0** | **20 / 69** |

**Watch from Part 42.** Track time to first review by model (51.1 minutes for 37–40, 113.9 for 41, Rounds), failed or stopped draft time (4.3 run minutes per film, comparison), input after pure looks (10.31M per film, comparison), and films handling objects without a hand cue (three of five, 38, 40 and 41 in Said in cues). For that last measure, record which contacts the cue could actually express.

## Method and caveats

* **Sources.** Goose's session database, the backend records below, each film's archive under `archive/corner/`, its card, and Git. All were read, none was written.
* **Counts.** Rounds, steps, tokens, images, compactions, jobs, code lines and cues are read directly. Goose's cost is its own estimate and doubles for long rounds, so the comparison adds one fixed rate.
* **Estimates.** Which job a wait was for, what a call was for, what a block of code is for, and how often text was carried along. [AUDITING.md](../AUDITING.md) gives the known error of each.
* **Limits.** Trials, eye checks, listening, gates and releases are timed from their result lines, because the event log leaves them out. Python written through shell edits without a patch counts as programming only if the call imports something.

| Film | Record | Released SHA-256 |
| --- | --- | --- |
| Part 37 | `rollout-2026-12-25T17-20-59-01a2af81-f3bb-7d01-b45d-c5b438124b23.jsonl`, `rollout-2026-12-25T17-22-05-01a2af82-f653-7053-a4c0-c20945db5746.jsonl` | `a3a494692d30` |
| Part 38 | `rollout-2026-12-25T17-22-22-01a2af83-37a8-78a2-a83c-a2a80725b15b.jsonl`, `rollout-2026-12-25T18-11-33-01a2afb0-40d7-75d1-a340-ed1cf742b011.jsonl` | `a2edbdfcb4f5` |
| Part 39 | `rollout-2026-12-25T17-22-52-01a2af83-adcb-7632-b763-513649cb4032.jsonl`, `rollout-2026-12-25T18-17-13-01a2afb5-704d-7a13-b891-49a2b904906c.jsonl` | `444c32ef3417` |
| Part 40 | `rollout-2026-12-25T17-23-16-01a2af84-0df2-7481-b596-9f69fd18c00c.jsonl`, `rollout-2026-12-25T18-23-43-01a2afbb-65cb-71e2-a180-de28bf8b7ef5.jsonl` | `3193866df50b` |
| Part 41 | `43d9de51-5b00-45a9-bd25-10e8496687e1.jsonl` | `4a9dd0e530b3` |

## Ranked savings

Ranked by what a similar batch would get back, how sure that is, and the effort. The savings overlap, so do not add them.

| # | Change for Parts 42+ | Where | Evidence and potential saving | Effort |
|---|---|---|---|---|
| 1 | Check the encoded mix before the picture | Sound checks during prep | Three late failures cost 13.9 run minutes. Aim for **3–5 active minutes** on a similar batch (39 and 41, waits below). | Medium |
| 2 | Audition a natural shout before altering the voice | Voice choices, listening guide | One fewer interim full copy in 41 would free **about 4 render minutes** (19:01:09, 235 seconds). No guaranteed reduction in notes. | Small for guidance, medium for controls |
| 3 | Let a rider reach a window or control, then return | Coupe fittings, hand cues, rehearsal | 37 and 41 measured glass, 38 and 41 reached for the radio. Aim to save **about 1 active minute** on the observed knob and pane tests alone, plus a reusable action. | Medium |
| 4 | Keep short waits inside the original call | Agent command runner and production prompt | Even a quarter of the 19.47M input after still-running answers would save **about 4.9M input** (pure looks table). | Small |
| 5 | Catch a line barely visible across a cut | Scene trial and screening | 40 lost 3.8 minutes blocked on a failed copy (Activity). An early warning could save **up to that much** when this recurs. | Small |
| 6 | Recognise production restarts and respect summary boundaries | Metrics discovery and Claude reader | Avoid **five manual session lookups** here and exclude **97 seconds** of post-release compaction from that measure (discrepancies 7–12). No production minutes claimed. | Small |

**1. Cheaper production.** Run the same audio encode and decode settings early, checking peak, loudness and speech against pauses together. [Stem levels](../../tools/corner/cornerctl/measure.py#L134) cannot tell how the codec changes a peak. Use the existing [movie limits](../engine/check.py#L459) and [line mask](../engine/soundstage.py#L205), showing the loudest gaps and any film-specific threshold. Keep the final checks. Calls 147, 150 and 152 in 39 waited 96, 61 and 46 seconds on the second sound failure. Call 242 in 41 waited 142 seconds. That is about 5.75 minutes exposed to delay. The target allows for the extra test and some useful picture work. It gives no credit for the 17:39:30 draft in 39, during which the agent was still solving poses (17:41–17:44).

**2. More control over performance.** The listener heard the intended urgency in the processed voice (41, 17:47:20 and 19:02:53). The owner disliked the result at 19:25. The [released reading](../../archive/corner/part41/yell.py) kept Gus's natural pitch and pause after a lead-in. Make that option available in the ordinary audition bank with a way to keep just the chosen phrase. Settle the performance before ordering the next full copy. The agent was still trying voices during the 19:01 copy, so removing that copy frees a slot without necessarily shortening the round. The facepalm still needed its own work.

> For a shout, compare a plain reading with an emphatic one in the character's own voice. Try a short lead-in and listen to the chosen phrase over the scene. Check that it still sounds like the same person.

**3. More control over hands.** Start with the side pane and radio. Let the director choose hand, contact, arrival and release, with the other hand staying put. Report both the gap and any penetration at the point of contact. The [wheel pose](../engine/pink_coupe/fittings.py#L41) already exists. The knob test through the fix took 105 seconds in 41 (18:46:48–18:48:33), the final glass adjustment another 28 (18:27:39–18:28:07). Recovering roughly half leaves time to judge the lean and timing. Keep the custom thumb animation, the facepalm and the foam. The gain is being able to direct a new beat without measuring wrists.

**4. Cheaper production.** A prompt alone did not stop one-second waits. Set the default where the agent waits on the tool, including the outer call that can return while Corner is still working. Part 37 set a one-second default at 17:23:56. A quarter is a scenario, well below the share of still-running calls that came back within five seconds (59 of 109, pure looks). Context varies and a shorter transcript mainly saves cached input. Do not book the underlying job time as saved.

> Let a short command return its result in this call. If a build is running, work on something independent or wait on the same job for the remaining time. Leave the input files alone while it runs.

**5. Cheaper production.** In [screening](../engine/screening.py#L569) the ordinary mouth test needs at least eight samples. Compare the line span with the speaker's visible shots during trial and flag a sliver like 40's “Medal” (18:04:13). Show the cut and overlap. Respect intentional offscreen lines, covered mouths and custom checks. The saving is conditional on moving the cut before the full run. I excluded queue time and the independent dialogue fixes.

**6. Cheaper audits only.** Test the exact opening “Implement Part N … from its saved episode plan” and its shorter variant against the matching episode path, keeping plans and audits out. Subtract mapped production IDs from the exclusions. For Claude, stop carry at actual summary boundaries and exclude events after the release reply. Verify against the chats and hashes above. None of these measurement changes should affect a movie.
