# Production audit · Goon Intelligence Agency Parts 57 to 66

Written 2026-12-30 from local records, with the tables filled in by `gia metrics --audit 57-66`. Production ran Dec 29 22:05 to Dec 30 11:41, local time. The owner approved all ten films at 12:11 and they were released between 12:16 and 12:21. It is compared with Parts 42 to 46, [AUDIT-42-46.md](../../archive/python-corner/corner/benchmarks/AUDIT-42-46.md), and where the records allow with the earlier hands-off batch, Parts 54 to 56. Every measure is defined in [AUDITING.md](../guides/AUDITING.md).

Scope of the tables is every film-making and revision chat that did real work on these 10 films, 31 chats in all. The writing, planning and describing chats and the chat that supervised the night are measured separately under [The eight extra questions](#the-eight-extra-questions). No film, record, setting or metric was changed. The audit's range was given by hand, because the automatic range would have been Parts 47 to 66.

Every finding below is marked by how sure it is. **Measured** comes straight from the records. **Read** is a judgment from reading scripts, notes and films. **Estimate** is arithmetic on measured numbers. **Not established** means the records do not settle it.

## In short

* **Eight of the ten films came back because the story or its ending was not clear on first viewing, and that cost more than anything technical.** (Measured) Only Hand Luggage and Arms Deal went through without a story note. The eight salvage passes took 446 of the batch's 1,605 active agent minutes, 28%. In all eight the missing piece was the same: one cause the story needed was left to a prop, a sign or a guess. Each fix added 1 to 4 spoken lines and kept the jokes. Scripts stayed within 23 words of their old length.
* **Nothing in the chain checks whether a stranger can follow the story.** (Measured) Every cut passed all of its 14 to 28 technical checks and a fresh look for broken bodies. None of the nine batch films asked a fresh listener to retell the story before the owner saw it. The six salvage chats of Parts 61 to 66 did, because their notes told them to, and all eight salvaged films were approved at the next viewing. Whether such a retelling would have caught the fault before the owner did is not established, so the first step is a trial on the eight first cuts, which are all kept. The earlier hands-off batch had the same fault in 2 of 3 films, and the rule against it has been in WRITING.md since.
* **A film cost 160 active agent minutes against 73 in Parts 42 to 46, and about six times the tokens at one fixed rate.** (Measured) Input rose from 45.7M to 84.9M a film, output from 64k to 448k, and the fixed-rate comparison from $5.53 to $31.86. Three things made the difference: the salvage round, Claude's usage limit, and Opus writing four to six times as much as Astra for the same job.
* **Claude's five-hour limit stopped the batch twice.** (Measured) Five Opus chats at once used a whole five-hour allowance in about two hours, at 05:46 and again at 08:05. 13 of the 15 Opus film-making chats were cut off from outside and only one handed over a checked review movie by itself. The supervisor retried within seconds, which made 15 empty chats, and then gave up on six films. A supervising Astra chat finished four of those films by hand.
* **Astra finished every chat that nothing outside stopped, at about a quarter of Opus's token cost.** (Measured) Astra's four first cuts took 41 to 61 minutes and $4.09 to $5.42 at the fixed rate. The one Opus first cut the limit did not reach, Part 57, had its last full copy after 104 minutes. The others were cut by the limit after 55 to 72 minutes and $19 to $23. The owner found films from both funny and films from both unclear, so the records do not show that either model tells a clearer story.
* **About 75 minutes of full-quality rendering went into movies that had not changed.** (Measured) Switching the batch to Astra at 08:45 edited a settings file that counts as part of every movie, so six finished movies were drawn and checked again, 67 minutes, while the new films queued. Two more were redrawn after a source tidy-up.
* **Nano made transcription seven to nine times faster a clip and moved it off the processor, but the processor is still the limit.** (Measured) Recognition fell from a median of 375 to 458 seconds a film to 82. That is 5 to 6 minutes a film. With six films at once the same full-quality job took 344 seconds instead of 138, the load reached 71 on a machine allowed 8 cores, and jobs queued for 52 minutes. Five at once is the ceiling on this laptop and the chat allowances run out first.
* **GIA took over more of the craft, and the agents still wrote 1,618 lines a film.** (Measured) Cues, the car radio, the sound kit, the pistol prop, guest actors and idle life all came from the engine. By hand the films still cut the gunshot sound (9 of 10 films), animated the draw, aim and holster of the gun (6 films), copied the same three timing helpers (6 or 7 films) and made knocks, horns and sirens. First change: [a story check before the review movie](#ranked-savings). Then let the supervisor wait out a usage limit, and keep chat settings out of the movie's fingerprint.

## How the records were found

The configured records folder, `metrics/`, still holds only Parts 37 to 46. A plain `gia metrics --discover 57` answers "no matching goose/codex/claude sessions". (Measured) The records of this batch exist only in the live stores: Goose's session database, Codex's rollout files and Claude's project files under the home folder.

**What was done.** The live stores were read in place. Nothing was copied into `metrics/` and `gia.toml` and `metrics/sessions.toml` are unchanged. The audit tool ran against a scratch copy of the studio's settings in `/tmp` whose three record paths point at the live stores and whose registry adds the block below. Its evidence logs were then copied to `.cache/audit-57-66/`, the tool's usual place, so the references in this report hold. A plain `gia metrics --audit 57-66` will still fail until the owner decides where these records should live.

**How the chats were verified.** Every Goose session since Dec 29 18:00 was listed with its first message, and every Claude and Codex record with its times, steps, model and last error, 187 records in all. Each was matched to a film by its kickoff, to the supervisor's own step logs in `realkevbase_analytics/learning/hands_off/partN/log.txt`, and to the job log of the film. The tool's own discovery then found no chat for these films that the list had missed. (Measured) What the supervising chat had been asked to do that night is in the owner's task note, `GIA_SALVAGE_AND_BATCH.md` in the workspace root, and in the owner's messages in that chat.

**What the ten films used.** (Measured) 91 film chats: 75 did work and 16 did none.

| Job | Chats that did work | Of them cut off from outside | Empty chats |
| --- | ---: | ---: | ---: |
| Write | 10 Opus, 1 Fable, 1 Astra | 2 | 6 |
| Plan | 9 Opus, 2 Astra | 1 | 4 |
| Make | 15 Opus, 4 Astra | 13 | 5 |
| Continue, the revisions and salvages | 1 Opus, 11 Astra | 5 | 1 |
| Describe | 3 Opus, 18 Astra | 0 | 0 |

**What counts as production here.** The 31 Make and Continue chats that did work are registered as production, so retries, revisions and salvage are all inside the tables. The tool by itself files a "Continue … Part N" kickoff under helpers, so a plain run would have left every salvage out. The 16 empty chats are left out and listed here instead. 15 are Claude refusals of one line, "You've hit your 5-hour limit", and one is an Astra chat stopped after 5 seconds with no step. No zero stands in for a missing record. Where Goose has no figure the table says so.

**Still missing.** (Measured) Goose records no model and no cost for chats that ran through Claude. In [the films at a glance](#the-films-at-a-glance), "—" under Model and "$0.00" under Goose's cost estimate mean not recorded for the Opus chats, not free. The fixed-rate row is complete for all ten. Two messages the owner called outdated at 08:39 are not in any record, so what they asked for is unknown.

**The registry block.** If the owner wants a plain audit to work, these are the verified entries. They belong in `metrics/sessions.toml`, with the three record paths in `gia.toml` pointing at the live stores or the records copied into `metrics/`.

```toml
[episodes.P57.sessions]
goose.prod = ["20261230_8", "20261230_20"]
claude.prod = ["95fd8b68-a0a3-4afb-af3f-94614ee8e7e4", "ca9859f7-17d8-45ca-b940-02096c16bcd1"]
[episodes.P58.sessions]
goose.prod = ["20261230_35", "20261230_49"]
claude.prod = ["094f8ca8-fd63-4198-bdb5-8b6611e70f83", "ed2d4229-cf0b-4945-b643-935798aa7ab6"]
[episodes.P59.sessions]
goose.prod = ["20261230_33", "20261230_53", "20261230_82"]
claude.prod = ["f59bd45c-04c7-49d2-8fc1-1b74d3c65712", "8caf3c3c-d3bb-4d01-ab92-ffb8e1c68e53"]
codex.prod = ["01a2c79f-3556-7781-9159-bba5b222b98c"]
[episodes.P60.sessions]
goose.prod = ["20261230_36", "20261230_54"]
claude.prod = ["3c0e5df1-0e15-457d-997f-cd8e771bc3f3", "4f1efeb3-8dab-43aa-acf6-f8b44268ff3f"]
[episodes.P61.sessions]
goose.prod = ["20261230_34", "20261230_52", "20261230_90", "20261230_97"]
claude.prod = ["53dd5117-f40e-44e6-af55-961dd3f022ee", "8d290948-5bcc-42ef-ab68-f906838bff84"]
codex.prod = ["01a2c7cb-0b39-7111-8500-b635c05f3e42", "01a2c7d3-ae69-77c1-83d2-09e8d4e5e5fa"]
[episodes.P62.sessions]
goose.prod = ["20261230_37", "20261230_55", "20261230_91", "20261230_99"]
claude.prod = ["c2a3fef8-74b5-4f19-a0b4-e16c23daf6d0", "2c730d57-5e75-4b8e-ba50-4391c336895f"]
codex.prod = ["01a2c7cc-1321-7d23-8f92-9e10f33a51ae", "01a2c7d9-926d-7642-a3ac-37ffdc623d60"]
[episodes.P63.sessions]
goose.prod = ["20261230_56", "20261230_62", "20261230_73", "20261230_92"]
claude.prod = ["a8f70e9f-5e0f-4608-b1df-e355875f8eab", "f1c80996-c778-4911-a43d-a746bf697cf8"]
codex.prod = ["01a2c76a-74f9-7d02-8239-1a022282d153", "01a2c7cc-c3e2-7e30-8277-077f5c794b32"]
[episodes.P64.sessions]
goose.prod = ["20261230_59", "20261230_61", "20261230_72", "20261230_93", "20261230_101"]
claude.prod = ["422c7cc4-2a72-40fa-bfc8-094f87039e16", "4b8b99e4-f2a5-41dc-872b-ae12024d2f54"]
codex.prod = ["01a2c76a-7401-75e1-ba16-0d48713836a1", "01a2c7cd-5670-7900-95cc-948214b9da6f", "01a2c7e5-d7ba-77d0-86e3-012e9053c383"]
[episodes.P65.sessions]
goose.prod = ["20261230_77", "20261230_94", "20261230_98"]
codex.prod = ["01a2c777-3fbb-7693-87fc-fa9745ad6fd8", "01a2c7ce-1106-7fb0-a9dd-ff58640be621", "01a2c7d9-8c18-72f1-a062-7b884eb8c717"]
[episodes.P66.sessions]
goose.prod = ["20261230_79", "20261230_95"]
codex.prod = ["01a2c780-d53b-7453-a3c3-265247165955", "01a2c7ce-c74b-7073-931f-19faaf2d2f62"]
```

## The films at a glance

|  | Part 57 | Part 58 | Part 59 | Part 60 | Part 61 | Part 62 | Part 63 | Part 64 | Part 65 | Part 66 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Film | Sleeper Agent | Hand Luggage | Inside Job | Arms Deal | Occupied | Gooners Anonymous | Question 2 | Most Wanted | Going Twice | Pencil Me In |
| Goose session | `20261230_8`, `20261230_20` | `20261230_35`, `20261230_49` | `20261230_33`, `20261230_53`, `20261230_82` | `20261230_36`, `20261230_54` | `20261230_34`, `20261230_52`, `20261230_90`, `20261230_97` | `20261230_37`, `20261230_55`, `20261230_91`, `20261230_99` | `20261230_56`, `20261230_62`, `20261230_73`, `20261230_92` | `20261230_59`, `20261230_61`, `20261230_72`, `20261230_93`, `20261230_101` | `20261230_77`, `20261230_94`, `20261230_98` | `20261230_79`, `20261230_95` |
| Thread | Claude `95fd8b68-a0a3`, Claude `ca9859f7-17d8` | Claude `094f8ca8-fd63`, Claude `ed2d4229-cf0b` | Codex `01a2c79f-3556`, Claude `f59bd45c-04c7`, Claude `8caf3c3c-d3bb` | Claude `3c0e5df1-0e15`, Claude `4f1efeb3-8dab` | Codex `01a2c7cb-0b39`, Codex `01a2c7d3-ae69`, Claude `53dd5117-f40e`, Claude `8d290948-5bcc` | Codex `01a2c7cc-1321`, Codex `01a2c7d9-926d`, Claude `c2a3fef8-74b5`, Claude `2c730d57-5e75` | Codex `01a2c76a-74f9`, Codex `01a2c7cc-c3e2`, Claude `a8f70e9f-5e0f`, Claude `f1c80996-c778` | Codex `01a2c76a-7401`, Codex `01a2c7cd-5670`, Codex `01a2c7e5-d7ba`, Claude `422c7cc4-2a72`, Claude `4b8b99e4-f2a5` | Codex `01a2c777-3fbb`, Codex `01a2c7ce-1106`, Codex `01a2c7d9-8c18` | Codex `01a2c780-d53b`, Codex `01a2c7ce-c74b` |
| Kickoff | Dec 29, 22:05:57 | Dec 30, 04:39:44 | Dec 30, 04:34:25 | Dec 30, 04:49:47 | Dec 30, 04:39:03 | Dec 30, 04:52:26 | Dec 30, 07:08:23 | Dec 30, 07:42:18 | Dec 30, 09:00:14 | Dec 30, 09:10:40 |
| Release reply | **no release found** | **no release found** | **no release found** | **no release found** | **no release found** | **no release found** | **no release found** | **no release found** | **no release found** | **no release found** |
| From kickoff to release, min | 389 | 199 | 353 | 198 | 400 | 405 | 267 | 230 | 161 | 149 |
| **Agent active, min** | **169.7** | **183.9** | **171.0** | **164.3** | **179.4** | **217.1** | **174.9** | **130.8** | **105.3** | **108.2** |
| Waiting for you between rounds, min | 218.8 | 15.3 | 182.2 | 34.2 | 221.0 | 187.8 | 91.8 | 99.1 | 55.9 | 41.3 |
| Rounds / your messages | 3 / 2 | 2 / 2 | 3 / 3 | 2 / 2 | 4 / 4 | 4 / 4 | 4 / 4 | 5 / 5 | 3 / 3 | 2 / 2 |
| Model | — | — | gpt-6.3-astra, opus | — | gpt-6.3-astra, opus | gpt-6.3-astra | gpt-6.3-astra | gpt-6.3-astra | gpt-6.3-astra | gpt-6.3-astra |
| Model steps | 476 | 397 | 575 | 353 | 532 | 609 | 638 | 526 | 401 | 489 |
| Tool calls, of them waits | 875, 0 | 660, 0 | 865, 0 | 760, 0 | 823, 0 | 976, 0 | 841, 52 | 611, 0 | 397, 1 | 485, 1 |
| Input tokens | 100,978,722 | 84,030,550 | 103,604,994 | 75,632,448 | 95,738,027 | 102,244,604 | 93,795,413 | 71,573,181 | 54,478,713 | 66,618,666 |
| Of which cached | 97.89% | 97.76% | 98.07% | 97.25% | 97.99% | 97.60% | 97.85% | 97.79% | 98.83% | 98.90% |
| Uncached input | 2,126,633 | 1,878,451 | 1,997,764 | 2,081,811 | 1,928,285 | 2,453,917 | 2,018,282 | 1,581,376 | 638,168 | 730,238 |
| Output tokens, of them reasoning | 675,182, 367,681 | 606,569, 318,766 | 588,608, 327,764 | 603,088, 344,070 | 564,834, 314,574 | 667,581, 366,250 | 375,944, 191,687 | 182,637, 62,584 | 100,865, 16,532 | 111,613, 21,887 |
| Context per step, mean / peak | 212,140 / 366,592 | 211,664 / 366,531 | 180,183 / 365,842 | 214,256 / 365,583 | 179,959 / 364,798 | 167,889 / 366,720 | 147,015 / 365,752 | 136,071 / 365,971 | 135,857 / 244,129 | 136,234 / 244,914 |
| Compactions, seconds | 168, 126, 116, 99, 127 | 130, 157, 115, 111 | 158, 157, 104, 76 | 164, 156, 133, 139, 114 | 153, 99, 105 | 141, 151, 127, 108, 99 | 149, 138, 84, 82 | 133, 102, 101 | 51, 76 | 64, 95 |
| Images viewed | 193 | 177 | 224 | 153 | 250 | 231 | 249 | 174 | 94 | 149 |
| Logged commands, min | 55.5 | 94.7 | 71.8 | 63.7 | 101.0 | 85.5 | 83.8 | 64.7 | 52.9 | 54.0 |
| Queued for a free slot, min | 0 | 5.5 | 0.3 | 0.3 | 6.2 | 15.0 | 16.4 | 21.1 | 20.3 | 15.0 |
| Goose's cost estimate | $0.00 | $0.00 | $9.01 | $0.00 | $2.61 | $7.50 | $18.83 | $16.68 | $7.36 | $17.93 |

The weekly Codex meter read 8% at the start and 32% at the end. It counts all other use of the account too.

**How to read four rows of this table.** (Measured) The tool's labels assume one chat per film and an owner who writes every message. In this batch that was not so.

* **Release reply.** "No release found" is right for the film chats. The owner approved all ten at 12:11 and the supervising chat released them between 12:16 and 12:21.
* **Waiting for you between rounds.** Most of this was not waiting for the owner. It includes the waits for Claude's limit to reset, 15 to 41 minutes at a time, and the hours a finished cut sat until the owner watched it.
* **Rounds / your messages.** Nearly all of these messages were kickoffs and restarts sent by the supervisor. The owner sent one note for Part 57, one for Part 59 and one for Parts 61 to 66 together.
* **Model and Goose's cost estimate.** Goose keeps neither for chats that ran through Claude. "—" and "$0.00" mean not recorded. Parts 57, 58 and 60 were made entirely by Opus, and Opus did the first rounds of 59 and 61 to 64.

**Minutes until the owner's first review movie.** (Measured) Clock minutes from the first film-making kickoff to the first checked review movie, waits for Claude's limit included.

|  | Part 57 | Part 58 | Part 59 | Part 60 | Part 61 | Part 62 | Part 63 | Part 64 | Part 65 | Part 66 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| First cut made by | Opus | Opus, finished by the supervising chat | Opus | Opus, finished by the supervising chat | Opus, finished by the supervising chat | Opus, finished by the supervising chat | Opus began, Astra made it | Opus began, Astra made it | Astra | Astra |
| Kickoff to first review movie, min | 104 | 228 | 157 | 217 | 157 | 211 | 156 | 121 | 38 | 41 |
| Film-making chats that did work before it | 1 | 2 | 2 | 2 | 2 | 2 | 3 | 3 | 1 | 1 |
| Owner's story notes | 1 | 0 | 1 | 0 | 1 | 1 | 1 | 1 | 1 | 1 |
| Kickoff to the released movie, min | 396 | 228 | 351 | 217 | 397 | 401 | 263 | 224 | 155 | 147 |

### Rounds

The gap is the wait for you before the round. Round one ends with the first review.

In this batch round one did not end with a first review for Parts 58 to 64. (Measured) It ended when Claude's limit or a connection error cut the chat, at 05:46 for Parts 58 to 62 and near 08:00 for Parts 63 and 64. The rows that start with "Make Goon Intelligence Agency Part N" are restarts by the supervisor, not notes. The rows that start with "RESUME", "Continue this IN-PROGRESS" or "Resume" are restarts of salvage chats that were cut off. Real notes from the owner are the rows that start with "Salvage" or "The owner".

| Film · round | Local start → end | Gap min | Active min | Thinking min | Min with a build running | Steps | Input | Uncached | Output (reasoning) | Mean / peak context k | Compactions | Images |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 57 R1 · first review | 22:05:57 → 00:05:46 | — | 119.81 | 78.53 | 11.9 | 338 | 75.28M | 1.58M | 484,955 (265,079) | 223 / 367 | 4 | 173 |
| 57 R2 · Salvage Sleeper Agent on the existing cut. The owner's new … | 03:44:35 → 04:34:29 | 218.8 | 49.91 | 28.90 | 8.5 | 138 | 25.70M | 542,103 | 190,227 (102,602) | 186 / 364 | 1 | 20 |
| 57 R3 · [Request interrupted by user for tool use] | 04:34:29 → 04:34:29 | 0.0 | 0 | 0.00 | 0 | 0 | 0 | 0 | 0 (0) | 0 / 0 | 0 | 0 |
| 58 R1 · first review | 04:39:44 → 05:46:26 | — | 66.71 | 51.94 | 0.0 | 158 | 35.91M | 1.01M | 347,540 (172,281) | 227 / 355 | 2 | 42 |
| 58 R2 · Make Goon Intelligence Agency Part 58 from the brief in … | 06:01:42 → 07:58:56 | 15.3 | 117.24 | 42.38 | 34.9 | 239 | 48.12M | 863,470 | 259,029 (146,485) | 201 / 367 | 2 | 135 |
| 59 R1 · first review | 04:34:25 → 05:46:27 | — | 72.02 | 58.52 | 3.3 | 176 | 39.80M | 1.04M | 373,238 (229,054) | 226 / 362 | 2 | 74 |
| 59 R2 · Make Goon Intelligence Agency Part 59 from the brief in … | 06:20:05 → 07:15:18 | 33.6 | 55.21 | 24.52 | 19.7 | 145 | 27.51M | 580,037 | 161,205 (88,719) | 190 / 366 | 1 | 92 |
| 59 R3 · The owner says “Salvage Part 59 the way you salvaged Part … | 09:43:49 → 10:27:34 | 148.5 | 43.74 | 31.69 | 13.6 | 254 | 36.29M | 373,895 | 54,165 (9,991) | 143 / 243 | 1 | 58 |
| 60 R1 · first review | 04:49:47 → 05:46:41 | — | 56.91 | 50.25 | 0 | 117 | 26.08M | 1.11M | 314,253 (181,379) | 223 / 364 | 3 | 24 |
| 60 R2 · Make Goon Intelligence Agency Part 60 from the brief in … | 06:20:53 → 08:08:16 | 34.2 | 107.38 | 53.37 | 11.4 | 236 | 49.55M | 972,184 | 288,835 (162,691) | 210 / 366 | 2 | 129 |
| 61 R1 · first review | 04:39:03 → 05:46:24 | — | 67.35 | 47.14 | 7.2 | 179 | 38.31M | 912,933 | 306,731 (174,550) | 214 / 365 | 2 | 84 |
| 61 R2 · Make Goon Intelligence Agency Part 61 from the brief in … | 06:01:52 → 07:08:02 | 15.5 | 66.16 | 33.76 | 12.1 | 164 | 35.12M | 683,713 | 223,781 (133,389) | 214 / 364 | 1 | 131 |
| 61 R3 · The owner wants a real salvage of the existing film like … | 10:31:42 → 10:39:19 | 203.7 | 7.61 | 6.95 | 0 | 49 | 4.32M | 110,557 | 13,286 (1,711) | 88 / 120 | 0 | 3 |
| 61 R4 · RESUME the in-progress revision. Execution stopped during … | 10:41:08 → 11:19:26 | 1.8 | 38.30 | 19.32 | 17.4 | 140 | 17.99M | 221,082 | 21,036 (4,924) | 128 / 229 | 0 | 32 |
| 62 R1 · first review | 04:52:26 → 05:47:07 | — | 54.68 | 45.06 | 0 | 113 | 23.50M | 996,007 | 292,854 (171,258) | 208 / 364 | 2 | 34 |
| 62 R2 · Make Goon Intelligence Agency Part 62 from the brief in … | 06:28:07 → 08:08:09 | 41.0 | 100.02 | 57.26 | 11.6 | 205 | 43.22M | 986,506 | 317,888 (184,602) | 211 / 367 | 2 | 104 |
| 62 R3 · The owner wants a real salvage of the existing film like … | 10:32:50 → 10:45:28 | 144.7 | 12.64 | 10.94 | 0 | 66 | 6.85M | 127,681 | 18,661 (2,912) | 104 / 137 | 0 | 4 |
| 62 R4 · Continue this IN-PROGRESS salvage. The previous execution … | 10:47:37 → 11:37:23 | 2.1 | 49.77 | 30.35 | 13.1 | 225 | 28.67M | 343,723 | 38,178 (7,478) | 127 / 245 | 1 | 89 |
| 63 R1 · first review | 07:08:23 → 07:58:16 | — | 49.89 | 43.25 | 0 | 98 | 20.65M | 1.04M | 273,284 (170,491) | 211 / 366 | 2 | 26 |
| 63 R2 · Make Goon Intelligence Agency Part 63 from the brief in … | 08:05:25 → 08:07:30 | 7.1 | 2.09 | 1.90 | 0 | 8 | 592,946 | 147,812 | 3,176 (407) | 74 / 159 | 0 | 3 |
| 63 R3 · Make Goon Intelligence Agency Part 63 from the brief in … | 08:46:14 → 09:47:38 | 38.7 | 61.41 | 38.43 | 17.8 | 258 | 37.22M | 432,021 | 48,996 (9,577) | 144 / 243 | 1 | 120 |
| 63 R4 · The owner wants a real salvage of the existing film like … | 10:33:35 → 11:35:03 | 45.9 | 61.47 | 36.08 | 23.1 | 274 | 35.33M | 401,833 | 50,488 (11,212) | 129 / 244 | 1 | 100 |
| 64 R1 · first review | 07:42:18 → 07:55:43 | — | 13.40 | 11.11 | 0 | 40 | 6.57M | 528,961 | 64,444 (41,560) | 164 / 366 | 1 | 2 |
| 64 R2 · Make Goon Intelligence Agency Part 64 from the brief in … | 08:05:10 → 08:07:28 | 9.5 | 2.30 | 1.57 | 0 | 13 | 1.42M | 220,643 | 6,618 (1,670) | 109 / 231 | 0 | 0 |
| 64 R3 · Make Goon Intelligence Agency Part 64 from the brief in … | 08:46:13 → 09:47:08 | 38.8 | 60.92 | 42.64 | 8.2 | 252 | 36.94M | 429,782 | 66,210 (11,606) | 147 / 245 | 1 | 83 |
| 64 R4 · The owner wants a real salvage of the existing film like … | 10:34:13 → 10:57:07 | 47.1 | 22.91 | 13.72 | 0.4 | 82 | 7.35M | 107,745 | 16,909 (2,746) | 90 / 117 | 0 | 4 |
| 64 R5 · RESUME the existing revision after a supervisory process … | 11:00:59 → 11:32:15 | 3.9 | 31.26 | 20.37 | 6.9 | 139 | 19.30M | 294,245 | 28,456 (5,002) | 139 / 243 | 1 | 85 |
| 65 R1 · first review | 09:00:14 → 09:41:15 | — | 41.02 | 30.41 | 9.0 | 182 | 27.97M | 263,954 | 49,453 (5,167) | 154 / 244 | 1 | 34 |
| 65 R2 · The owner wants a real salvage of the existing film like … | 10:35:00 → 10:45:28 | 53.7 | 10.46 | 8.80 | 0 | 53 | 4.65M | 108,885 | 16,639 (3,481) | 88 / 118 | 0 | 3 |
| 65 R3 · Resume the existing revision after the command was … | 10:47:36 → 11:41:28 | 2.1 | 53.85 | 25.00 | 14.6 | 166 | 21.86M | 265,329 | 34,773 (7,884) | 132 / 241 | 1 | 57 |
| 66 R1 · first review | 09:10:40 → 09:54:31 | — | 43.84 | 34.57 | 10.7 | 218 | 31.83M | 350,560 | 57,418 (9,403) | 146 / 242 | 1 | 72 |
| 66 R2 · The owner wants a real salvage of the existing film like … | 10:35:47 → 11:40:10 | 41.3 | 64.38 | 37.51 | 13.3 | 271 | 34.78M | 379,678 | 54,195 (12,484) | 128 / 245 | 1 | 77 |

### Timelines, local time

**Part 57.** 22:05 **kickoff** · 22:09–22:12 voices 141 s · 22:11 compaction 168 s · 22:18–22:18 timing 0 s **no reason in its log** · 22:25–22:25 rehearsal 0 s **no reason in its log** · 22:34–22:34 rehearsal 0 s **no reason in its log** · 22:34–22:34 rehearsal 0 s **no reason in its log** · 22:36–22:36 rehearsal 0 s **no reason in its log** · 22:36–22:36 rehearsal 0 s **no reason in its log** · 22:36–22:36 rehearsal 0 s **no reason in its log** · 22:39 compaction 126 s · 22:41–22:41 preview 2 s **sound.lua: supply a design function** · 22:44–22:44 preview 2 s **Lua ErrRun: house/audio.lua:10: audio: temporary sample memory limit reached** · 22:47–22:47 rehearsal 0 s **no reason in its log** · 22:52–22:52 trial 18 s **no reason in its log** · 22:54–22:54 check 0 s **blocking.lua: stale direction, run gia build 57 prep** · 22:54–22:54 prep 6 s **encoded mix: speech versus pause level 9.707 dB (need > 10 dB, speech -16.65, pauses …** · 22:55–22:55 prep 7 s **checks.test_bottles: Lua ErrRun: house.drawing.lua:128: Use fewer poses in one call** · 22:55–22:55 prep 6 s **checks.test_reach_first: Lua ErrRun: checks.lua:170: a hand is 160 mm short, G left at 402** · 22:56–22:56 prep 8 s **checks.test_reach_first: Lua ErrRun: checks.lua:180: a hand falls short, M left 0 to 86 …** · 22:56–22:56 prep 7 s **checks.test_reach_first: Lua ErrRun: checks.lua:180: a hand falls short, G.R 386 to 394 …** · 22:57–22:57 prep 7 s **checks.test_reach_second: Lua ErrRun: checks.lua:180: a hand falls short, G.L 1131 to …** · 22:58–22:58 prep 7 s **checks.test_reach_second: Lua ErrRun: checks.lua:180: a hand falls short, G.L 1165 to …** · 22:59–22:59 prep 7 s **checks.test_reach_second: Lua ErrRun: checks.lua:180: a hand falls short, G.R 1291 to …** · 22:59–23:00 trial 19 s **no reason in its log** · 23:00–23:00 trial 19 s **no reason in its log** · 23:01–23:01 trial 19 s **no reason in its log** · 23:02–23:02 prep 6 s **checks.test_reach_first: Lua ErrRun: checks.lua:181: a hand falls short, G.R 394 to 396 …** · 23:02–23:02 prep 8 s **checks.test_reach_second: Lua ErrRun: checks.lua:181: a hand falls short, G.R 1341 to …** · 23:02–23:02 prep 8 s **checks.test_reach_second: Lua ErrRun: checks.lua:181: a hand falls short, G.R 1341 to …** · 23:02–23:03 trial 19 s **no reason in its log** · 23:03–23:05 draft 103 s · 23:10–23:12 draft 98 s · 23:14–23:14 rehearsal 2 s **no reason in its log** · 23:16–23:18 full copy 138 s · 23:17 compaction 116 s · 23:25–23:25 prep 22 s · 23:32–23:32 prep 10 s **checks.test_sleeves_first: Lua ErrRun: Lua instruction limit reached** · 23:32–23:32 prep 11 s **checks.test_sleeves_1: Lua ErrRun: checks.lua:227: G.L through number 1 M 1735 to 1735 …** · 23:32–23:32 prep 11 s **checks.test_sleeves_5: Lua ErrRun: checks.lua:228: M.R through number 5 G 408 to 409 at …** · 23:35–23:36 prep 7 s **checks.test_reach_first: Lua ErrRun: checks.lua:178: a hand falls short, G.L 398 to 404 …** · 23:36–23:36 prep 9 s **checks.test_sleeves_5: Lua ErrRun: checks.lua:228: M.R through number 5 M 472 to 473 at …** · 23:36–23:36 prep 11 s **checks.test_sleeves_6: Lua ErrRun: checks.lua:228: M.R through number 6 M 848 to 851 at …** · 23:39–23:40 trial 24 s · 23:40–23:43 full copy 211 s · 23:47–23:47 trial 21 s · 23:47–23:50 full copy 166 s · 23:55 compaction 99 s · 00:01–00:01 prep 7 s **checks.test_probe: Lua ErrRun: Lua instruction limit reached** · 00:01–00:02 prep 8 s **checks.test_sleeves_6: Lua ErrRun: checks.lua:228: M.R through number 6 G 803 to 805 at …** · 00:02–00:03 prep 7 s **checks.test_probe: Lua ErrRun: -6: R shirt 39 (3-2) band 12 (3-4) neck 172 / L shirt 37 …** · 00:03–00:03 prep 7 s **checks.test_probe: Lua ErrRun: -6:39,12,172/37,12,178 3:40,14,172/37,16,178 …** · 00:03–00:03 prep 6 s **checks.test_only_the_collar: Lua ErrRun: checks.lua:181: his L finger 1 at 812 is -1 mm …** · 00:04–00:04 prep 7 s **checks.test_only_the_collar: Lua ErrRun: checks.lua:181: his L finger 1 at 811 is -2 mm …** · 00:04–00:04 prep 5 s **checks.test_a_probe: Lua ErrRun: 804R top 43 31 137 low 68 16 143 shirt 77 3 138 tips 53 …** · 00:04–00:05 prep 6 s **checks.test_only_the_collar: Lua ErrRun: checks.lua:183: his L finger 1 at 816 is -1 mm …** · 00:05–00:05 prep 6 s **checks.test_collar: Lua ErrRun: checks.lua:119: finger 2 of R is 82 mm from the middle …** · 00:05 ready for you · 03:44 **Salvage Sleeper Agent on the existing cut. The owner's new …** · 03:45–03:46 rehearsal 10 s **no reason in its log** · 03:46–03:46 rehearsal 34 s · 03:51–03:51 voices 3 s **pocket_tts exited 1: Traceback (most recent call last):** · 03:53–03:57 voices 280 s · 04:02–04:02 approve 0 s **where: this take changed, audition and approve again** · 04:02–04:03 prep 11 s **checks.test_collar: Lua ErrRun: checks.lua:154: finger 2 of R is 82 mm from the middle …** · 04:04–04:05 trial 5 s **no reason in its log** · 04:05–04:05 trial 3 s **no reason in its log** · 04:05 compaction 127 s · 04:07–04:08 trial 3 s **no reason in its log** · 04:08–04:08 trial 4 s **no reason in its log** · 04:08–04:08 trial 3 s **no reason in its log** · 04:08–04:09 trial 2 s **no reason in its log** · 04:09–04:09 trial 2 s **no reason in its log** · 04:10–04:10 trial 3 s **no reason in its log** · 04:10–04:10 trial 3 s **no reason in its log** · 04:10–04:10 trial 4 s **no reason in its log** · 04:11–04:11 trial 5 s **no reason in its log** · 04:11–04:11 trial 5 s **no reason in its log** · 04:11–04:11 trial 6 s **no reason in its log** · 04:11–04:11 trial 5 s **no reason in its log** · 04:11–04:11 trial 5 s **no reason in its log** · 04:11–04:12 trial 6 s **no reason in its log** · 04:12–04:12 trial 6 s **no reason in its log** · 04:12–04:12 trial 5 s **no reason in its log** · 04:12–04:12 trial 5 s **no reason in its log** · 04:12–04:12 trial 6 s **no reason in its log** · 04:12–04:12 trial 5 s **no reason in its log** · 04:13–04:13 rehearsal 1 s **no reason in its log** · 04:14–04:14 rehearsal 0 s **no reason in its log** · 04:15–04:15 pre-check 21 s · 04:15–04:18 draft 144 s **frame 199: M looks past G, sightline error 15.65 degrees, limit 8** · 04:19–04:20 prep 36 s · 04:20–04:20 models 9 s **frame 1217: M looks past G, sightline error 26.01 degrees, limit 8** · 04:20–04:21 prep 28 s · 04:21–04:21 models 8 s **frame 1217: M looks past G, sightline error 19.47 degrees, limit 8** · 04:21–04:22 prep 21 s · 04:22–04:23 models 81 s · 04:24–04:30 full copy 367 s **window: check series colour in each eye** · 04:32–04:33 rehearsal 20 s · 04:34 ready for you · 04:34 **[Request interrupted by user for tool use]** · 04:34 ready for you

**Part 58.** 04:39 **kickoff** · 04:43–04:51 voices 199 s after 241 s queued · 04:49 compaction 130 s · 05:05–05:05 timing 0 s **no reason in its log** · 05:06–05:06 timing 0 s **no reason in its log** · 05:06–05:06 voices 0 s **voices.lua: match script.md line IDs exactly** · 05:16–05:16 rehearsal 15 s **no reason in its log** · 05:16–05:16 rehearsal 3 s **no reason in its log** · 05:19 compaction 157 s · 05:23–05:23 rehearsal 2 s **no reason in its log** · 05:23–05:23 rehearsal 2 s **no reason in its log** · 05:23–05:23 rehearsal 2 s **no reason in its log** · 05:24–05:24 rehearsal 6 s **no reason in its log** · 05:26–05:26 rehearsal 5 s **no reason in its log** · 05:26–05:26 rehearsal 4 s **no reason in its log** · 05:26–05:26 rehearsal 3 s **no reason in its log** · 05:29–05:29 rehearsal 7 s **no reason in its log** · 05:30–05:30 rehearsal 26 s · 05:31–05:31 rehearsal 7 s **no reason in its log** · 05:38–05:38 prep 17 s **Lua ErrRun: house/audio.lua:47: knock: start inside the film** · 05:38–05:39 prep 26 s **encoded mix: speech versus pause level 7.691 dB (need > 10 dB, speech -16.753, pauses …** · 05:39–05:39 prep 27 s · 05:40–05:40 trial 10 s **no reason in its log** · 05:40–05:40 trial 12 s **no reason in its log** · 05:40–05:40 trial 10 s **no reason in its log** · 05:41–05:41 trial 14 s **no reason in its log** · 05:41–05:41 trial 13 s **no reason in its log** · 05:41–05:41 trial 13 s **no reason in its log** · 05:41–05:42 trial 23 s **no reason in its log** · 05:41–05:42 trial 25 s **no reason in its log** · 05:41–05:42 trial 25 s **no reason in its log** · 05:42–05:42 trial 19 s **no reason in its log** · 05:42–05:43 trial 24 s **no reason in its log** · 05:43–05:43 pre-check 19 s **checks.test_hands: Lua ErrRun: checks.lua:67: a hand misses the other by 64.1 mm on …** · 05:43–05:43 draft 2 s **mix: stale, run gia build 58 prep** · 05:43–05:43 trial 12 s **no reason in its log** · 05:43–05:44 trial 12 s **no reason in its log** · 05:44–05:44 trial 18 s **no reason in its log** · 05:45–05:45 trial 7 s **no reason in its log** · 05:45–05:45 trial 10 s **no reason in its log** · 05:45–05:46 trial 8 s **no reason in its log** · 05:46 ready for you · 06:01 **Make Goon Intelligence Agency Part 58 from the brief in …** · 06:02–06:03 draft 35 s **Lua ErrRun: blocking.lua:212: attempt to index a nil value (local 'h')** · 06:03–06:04 models 42 s · 06:03–06:04 trial 24 s · 06:04–06:04 eyes 1 s **no reason in its log** · 06:06–06:07 draft 77 s **large_changes the picture jumps inside a shot, frames 897 to 903. See gia review 58 …** · 06:11–06:12 rehearsal 37 s · 06:11–06:12 rehearsal 36 s · 06:14–06:15 eyes 23 s · 06:14–06:15 rehearsal 21 s · 06:14–06:15 rehearsal 22 s · 06:14–06:15 rehearsal 23 s · 06:14–06:15 rehearsal 22 s · 06:14–06:15 rehearsal 21 s · 06:15–06:16 pre-check 22 s · 06:16–06:17 draft 104 s **blocking.lua: stale direction, run gia build 58 prep** · 06:18–06:19 rehearsal 23 s · 06:18–06:19 rehearsal 23 s · 06:19–06:19 pre-check 17 s **checks.test_folder: Lua ErrRun: checks.lua:119: his hand is 14 mm from the folder** · 06:19–06:19 draft 2 s **mix: stale, run gia build 58 prep** · 06:19–06:20 trial 26 s **no reason in its log** · 06:19–06:19 eyes 3 s **no reason in its log** · 06:20–06:20 prep 18 s **checks.test_folder: Lua ErrRun: checks.lua:122: his hand is 14 mm from the folder on …** · 06:20–06:20 test 1 s **mix: stale, run gia build 58 prep** · 06:20–06:20 test 2 s **mix: stale, run gia build 58 prep** · 06:20–06:21 prep 24 s · 06:21–06:23 draft 115 s · 06:26 compaction 115 s · 06:31–06:32 trial 24 s · 06:32–06:33 trial 48 s · 06:33–06:33 eyes 21 s · 06:33–06:33 eyes 13 s **no reason in its log** · 06:33–06:33 eyes 21 s · 06:33–06:34 pre-check 35 s · 06:34–06:37 draft 161 s · 06:40–06:40 trial 30 s · 06:41–06:43 draft 133 s · 06:45–06:48 full copy 163 s **rhyme: check visible jaw and mouth pixels** · 06:50–06:51 trial 62 s · 06:51–06:52 pre-check 28 s · 06:52–06:55 draft 208 s · 06:55–06:58 full copy 177 s · 07:04–07:05 trial 60 s · 07:08–07:08 rehearsal 28 s · 07:08–07:08 rehearsal 28 s · 07:08–07:08 rehearsal 28 s · 07:09–07:10 trial 61 s · 07:09–07:09 rehearsal 23 s · 07:09–07:09 rehearsal 22 s · 07:10–07:11 pre-check 42 s · 07:11–07:15 draft 186 s after 86 s queued · 07:20–07:23 full copy 183 s · 07:26–07:27 trial 41 s · 07:27–07:28 pre-check 30 s · 07:28–07:30 draft 117 s · 07:30–07:32 full copy 138 s · 07:34–07:35 trial 36 s · 07:35–07:36 pre-check 28 s · 07:37 compaction 111 s · 07:41–07:41 trial 36 s · 07:41–07:42 pre-check 13 s **encoded mix: speech versus pause level 9.902 dB (need > 10 dB, speech -16.756, pauses …** · 07:42–07:42 pre-check 12 s **encoded mix: speech versus pause level 9.971 dB (need > 10 dB, speech -16.761, pauses …** · 07:43–07:43 pre-check 30 s · 07:43–07:43 where 0 s **no reason in its log** · 07:44–07:45 pre-check 23 s · 07:46–07:47 pre-check 49 s · 07:47–07:48 pre-check 32 s · 07:49–07:52 draft 160 s · 07:52–07:54 full copy 136 s · 07:57–07:58 trial 78 s · 07:58 ready for you

**Part 59.** 04:34 **kickoff** · 04:39–04:44 voices 302 s · 04:47 compaction 158 s · 04:51–04:51 rehearsal 0 s **no reason in its log** · 04:55–04:55 rehearsal 0 s **no reason in its log** · 04:55–04:55 rehearsal 0 s **no reason in its log** · 04:55–04:55 timing 0 s **no reason in its log** · 05:04–05:04 rehearsal 1 s **no reason in its log** · 05:10–05:10 rehearsal 2 s **no reason in its log** · 05:14 compaction 157 s · 05:24–05:24 rehearsal 0 s **no reason in its log** · 05:24–05:24 rehearsal 0 s **no reason in its log** · 05:24–05:24 rehearsal 0 s **no reason in its log** · 05:24–05:24 rehearsal 0 s **no reason in its log** · 05:24–05:24 rehearsal 0 s **no reason in its log** · 05:24–05:24 rehearsal 0 s **no reason in its log** · 05:24–05:24 rehearsal 0 s **no reason in its log** · 05:24–05:24 rehearsal 0 s **no reason in its log** · 05:24–05:24 rehearsal 0 s **no reason in its log** · 05:24–05:24 rehearsal 0 s **no reason in its log** · 05:24–05:24 rehearsal 1 s **no reason in its log** · 05:24–05:24 rehearsal 1 s **no reason in its log** · 05:24–05:24 rehearsal 1 s **no reason in its log** · 05:24–05:24 rehearsal 1 s **no reason in its log** · 05:24–05:24 rehearsal 1 s **no reason in its log** · 05:28–05:28 prep 2 s **Lua ErrRun: house/audio.lua:10: resample: provide a positive ratio and complete sample …** · 05:28–05:28 prep 6 s **encoded mix: speech versus pause level 9.552 dB (need > 10 dB, speech -16.81, pauses …** · 05:28–05:28 prep 7 s **hands and feet: M's left foot is 424 mm off its step on frame 1243, give the walk more …** · 05:29–05:29 draft 19 s **frame 172: M looks past G, sightline error 8.51 degrees, limit 8** · 05:30–05:30 prep 6 s **music: almost nothing at frame 1700** · 05:30–05:30 models 1 s **mix: stale, run gia build 59 prep** · 05:30–05:30 prep 6 s **Lua ErrRun: checks.lua:243: the shot belongs on its flash** · 05:30–05:30 models 1 s **mix: stale, run gia build 59 prep** · 05:30–05:30 prep 12 s **checks.test_line_of_fire: Lua ErrRun: house.drawing.lua:128: Use fewer poses in one call** · 05:30–05:30 models 1 s **mix: stale, run gia build 59 prep** · 05:30–05:30 prep 5 s **checks.test_reach_first: Lua ErrRun: checks.lua:218: bad argument #1 to 'for iterator' …** · 05:30–05:30 models 1 s **mix: stale, run gia build 59 prep** · 05:31–05:31 prep 5 s **checks.test_reach_first: Lua ErrRun: checks.lua:232: a hand falls short, M.R 0 to 28 by …** · 05:31–05:31 models 1 s **mix: stale, run gia build 59 prep** · 05:31–05:31 prep 6 s **checks.test_reach_second: Lua ErrRun: checks.lua:232: a hand falls short, M.R 1000 to …** · 05:31–05:31 models 1 s **mix: stale, run gia build 59 prep** · 05:31–05:32 prep 17 s **checks.test_reach_second: Lua ErrRun: checks.lua:232: a hand falls short, M.R 1048 to …** · 05:32–05:32 models 1 s **mix: stale, run gia build 59 prep** · 05:32–05:32 models 2 s **frame 416: M looks past a fixed point, sightline error 24.86 degrees, limit 8** · 05:33–05:33 models 8 s **wife: M's mouth in wife outside the picture on frames 1205 to 1217** · 05:34–05:34 rehearsal 1 s **no reason in its log** · 05:34–05:34 prep 18 s **checks.test_reach_second: Lua ErrRun: checks.lua:232: a hand falls short, M.R 1042 to …** · 05:34–05:34 models 1 s **mix: stale, run gia build 59 prep** · 05:35–05:35 models 33 s · 05:36–05:36 draft 5 s **scene.lua: stale direction, run gia build 59 prep** · 05:37–05:38 draft 75 s **large_changes the picture jumps inside a shot, frames 1271, 1282, 1286, 1430. See gia …** · 05:39–05:39 prep 20 s · 05:39–05:41 draft 97 s · 05:44–05:44 models 26 s · 05:45–05:45 prep 1 s **end: got 1801 frames, the film must be 1500..1800 frames (50–60 seconds at 30 fps)** · 05:45–05:45 rehearsal 1 s **no reason in its log** · 05:45–05:45 rehearsal 1 s **no reason in its log** · 05:45–05:45 prep 9 s **checks.test_coupe: Lua ErrRun: checks.lua:201: it comes back faster than it left** · 05:46 ready for you · 06:20 **Make Goon Intelligence Agency Part 59 from the brief in …** · 06:20–06:23 draft 135 s · 06:32–06:32 prep 25 s · 06:32–06:35 draft 156 s · 06:37–06:39 draft 94 s · 06:39–06:40 full copy 104 s **thanks: check series colour in each eye** · 06:39 compaction 104 s · 06:42–06:42 eyes 2 s **no reason in its log** · 06:42–06:42 eyes 1 s **no reason in its log** · 06:42–06:42 rehearsal 1 s **no reason in its log** · 06:46–06:46 eyes 3 s **no reason in its log** · 06:46–06:46 rehearsal 2 s **no reason in its log** · 06:47–06:47 eyes 21 s · 06:50–06:52 draft 143 s · 06:52–06:55 full copy 157 s · 07:00–07:01 prep 64 s · 07:04–07:07 draft 199 s · 07:07–07:11 full copy 194 s · 07:15 ready for you · 09:43 **The owner says “Salvage Part 59 the way you salvaged Part …** · 09:45–09:47 voices 136 s · 09:53–09:53 rehearsal 2 s **no reason in its log** · 09:54–09:54 rehearsal 1 s **no reason in its log** · 09:56–09:57 prep 25 s **checks.test_code: Lua ErrRun: blocking.lua:11: word.digits: measure or estimate the word …** · 09:57–09:57 prep 16 s **hands and feet: M's left foot is 1759 mm off its step on frame 1095, give the walk more …** · 09:58–09:58 draft 7 s **large_changes play: the picture jumps inside the shot, frames 326 to 326. See gia direct …** · 09:58–10:00 draft 95 s · 10:02–10:02 where 0 s **no reason in its log** · 10:02–10:02 trial 4 s **no reason in its log** · 10:03–10:03 trial 4 s **no reason in its log** · 10:05–10:06 draft 92 s · 10:07–10:11 draft 241 s · 10:12–10:16 full copy 222 s · 10:16 compaction 76 s · 10:21–10:21 rehearsal 0 s **no reason in its log** · 10:22–10:23 draft 71 s · 10:23–10:25 full copy 88 s · 10:27 ready for you

**Part 60.** 04:49 **kickoff** · 04:52 compaction 164 s · 04:58–05:01 voices 164 s · 05:04–05:04 voices 21 s · 05:10–05:10 rehearsal 0 s **no reason in its log** · 05:10–05:10 rehearsal 0 s **no reason in its log** · 05:10–05:10 rehearsal 5 s **no reason in its log** · 05:11–05:11 rehearsal 4 s **no reason in its log** · 05:13 compaction 156 s · 05:19–05:19 where 0 s **no reason in its log** · 05:19–05:19 where 0 s **no reason in its log** · 05:23–05:23 rehearsal 0 s **no reason in its log** · 05:34–05:34 rehearsal 1 s **no reason in its log** · 05:43 compaction 133 s · 05:46 ready for you · 06:20 **Make Goon Intelligence Agency Part 60 from the brief in …** · 06:21–06:22 rehearsal 3 s **no reason in its log** · 06:22–06:22 rehearsal 3 s **no reason in its log** · 06:38 compaction 139 s · 06:46–06:46 rehearsal 28 s · 06:46–06:46 rehearsal 27 s · 06:49–06:49 prep 10 s **encoded mix: speech versus pause level 6.418 dB (need > 10 dB, speech -16.89, pauses …** · 06:50–06:51 prep 52 s **encoded mix: speech versus pause level 8.388 dB (need > 10 dB, speech -16.898, pauses …** · 06:51–06:51 prep 21 s · 06:52–06:53 prep 34 s **encoded mix: speech versus pause level 9.529 dB (need > 10 dB, speech -16.898, pauses …** · 06:53–06:54 check 46 s **/workspace/gia/films/60/out/prepared.json: mix or direction changed, run gia build 60 prep** · 06:54–06:54 prep 30 s **encoded mix: speech versus pause level 9.958 dB (need > 10 dB, speech -16.898, pauses …** · 06:54–06:55 prep 34 s · 06:55–06:56 draft 5 s **tracker: mouth in tuck at frame 183: face outside view** · 06:56–06:57 trial 41 s **no reason in its log** · 06:57–06:58 trial 46 s **no reason in its log** · 06:59–06:59 where 20 s · 06:59–07:00 trial 30 s **no reason in its log** · 07:00–07:01 trial 86 s **no reason in its log** · 07:00–07:00 rehearsal 21 s · 07:02–07:02 trial 35 s **no reason in its log** · 07:02–07:03 trial 18 s **no reason in its log** · 07:03–07:04 trial 34 s **no reason in its log** · 07:05–07:05 trial 29 s **no reason in its log** · 07:06–07:07 trial 61 s **no reason in its log** · 07:07–07:07 trial 49 s **no reason in its log** · 07:08–07:09 trial 86 s · 07:09–07:10 prep 31 s **music: almost nothing at frame 1170** · 07:10–07:10 prep 42 s · 07:10–07:13 draft 160 s after 14 s queued · 07:18–07:18 eyes 3 s **no reason in its log** · 07:18–07:19 trial 27 s **no reason in its log** · 07:19–07:19 eyes 4 s **no reason in its log** · 07:19–07:20 trial 29 s **no reason in its log** · 07:20–07:21 eyes 25 s · 07:21–07:22 trial 55 s · 07:23–07:23 eyes 6 s **no reason in its log** · 07:24–07:25 trial 40 s · 07:25–07:25 prep 39 s · 07:25–07:28 draft 164 s after 2 s queued · 07:25 compaction 114 s · 07:30–07:30 rehearsal 10 s **no reason in its log** · 07:30–07:30 rehearsal 8 s **no reason in its log** · 07:34–07:34 trial 15 s **no reason in its log** · 07:34–07:34 prep 9 s **checks.test_own_feet: Lua ErrRun: checks.lua:124: the barrel passes 0.09 m from his own …** · 07:34–07:35 trial 34 s **no reason in its log** · 07:35–07:35 trial 21 s · 07:36–07:36 rehearsal 0 s **no reason in its log** · 07:36–07:36 rehearsal 0 s **no reason in its log** · 07:36–07:36 rehearsal 0 s **no reason in its log** · 07:36–07:36 rehearsal 0 s **no reason in its log** · 07:36–07:36 rehearsal 0 s **no reason in its log** · 07:36–07:38 draft 98 s · 07:38–07:39 trial 16 s **no reason in its log** · 07:39–07:39 trial 19 s **no reason in its log** · 07:39–07:40 trial 18 s **no reason in its log** · 07:40–07:40 trial 17 s **no reason in its log** · 07:40–07:40 trial 24 s **no reason in its log** · 07:43–07:44 trial 19 s **no reason in its log** · 07:44–07:44 prep 18 s **checks.test_reach: Lua ErrRun: checks.lua:217: a hand stops 83 mm short at 1328. In mm, …** · 07:44–07:44 rehearsal 1 s **no reason in its log** · 07:45–07:46 trial 56 s · 07:46–07:46 rehearsal 20 s · 07:46–07:47 prep 26 s · 07:52–07:53 trial 40 s · 07:55–07:55 trial 23 s · 07:56–08:00 full copy 255 s **neither: check visible jaw and mouth pixels** · 08:07–08:07 trial 31 s · 08:07–08:08 prep 21 s · 08:08 ready for you

**Part 61.** 04:39 **kickoff** · 04:42–04:47 voices 187 s after 126 s queued · 04:52 compaction 153 s · 05:00–05:00 rehearsal 1 s **no reason in its log** · 05:00–05:00 rehearsal 4 s **no reason in its log** · 05:01–05:02 rehearsal 33 s · 05:12–05:12 prep 7 s **encoded mix: speech versus pause level 8.488 dB (need > 10 dB, speech -16.811, pauses …** · 05:14–05:14 prep 7 s **encoded mix: speech versus pause level 9.467 dB (need > 10 dB, speech -16.824, pauses …** · 05:15–05:15 trial 11 s **no reason in its log** · 05:16–05:16 trial 16 s **no reason in its log** · 05:17–05:18 trial 19 s **no reason in its log** · 05:18–05:18 draft 0 s **blocking.lua: stale direction, run gia build 61 prep** · 05:18–05:18 prep 5 s **Lua ErrRun: checks.lua:174: something at -43.7 dB before his knock** · 05:18–05:18 draft 1 s **mix: stale, run gia build 61 prep** · 05:19–05:21 draft 83 s **large_changes the picture jumps inside a shot, frames 824. See gia review 61 --frames …** · 05:22–05:22 eyes 22 s · 05:22–05:22 prep 8 s **encoded mix: speech versus pause level 9.543 dB (need > 10 dB, speech -16.614, pauses …** · 05:22–05:22 draft 1 s **mix: stale, run gia build 61 prep** · 05:23–05:23 prep 7 s **encoded mix: speech versus pause level 9.706 dB (need > 10 dB, speech -16.616, pauses …** · 05:23–05:23 draft 1 s **mix: stale, run gia build 61 prep** · 05:24–05:24 prep 13 s **encoded mix: speech versus pause level 9.953 dB (need > 10 dB, speech -16.616, pauses …** · 05:24–05:24 draft 1 s **mix: stale, run gia build 61 prep** · 05:24–05:25 draft 80 s · 05:26 compaction 99 s · 05:33–05:33 rehearsal 4 s **no reason in its log** · 05:33–05:33 rehearsal 2 s **no reason in its log** · 05:35–05:36 rehearsal 27 s · 05:37–05:37 trial 27 s **no reason in its log** · 05:37–05:37 prep 26 s · 05:38–05:38 trial 23 s · 05:38–05:38 prep 22 s · 05:38–05:40 draft 115 s **suspect_exposure the picture is almost flat, or mostly crushed to black or white, frames …** · 05:41–05:42 prep 26 s · 05:42–05:44 draft 152 s · 05:46 ready for you · 06:01 **Make Goon Intelligence Agency Part 61 from the brief in …** · 06:03–06:03 rehearsal 0 s **no reason in its log** · 06:03–06:03 rehearsal 0 s **no reason in its log** · 06:03–06:03 rehearsal 0 s **no reason in its log** · 06:11–06:11 prep 13 s **Lua ErrRun: checks.lua:170: the answer is too light, 6.7 dB** · 06:11–06:12 prep 13 s **Lua ErrRun: checks.lua:170: the answer is too light, 8.6 dB** · 06:13–06:13 eyes 2 s **no reason in its log** · 06:13–06:13 rehearsal 1 s **no reason in its log** · 06:13–06:13 rehearsal 1 s **no reason in its log** · 06:14–06:14 draft 0 s **blocking.lua: stale direction, run gia build 61 prep** · 06:14–06:16 draft 137 s · 06:17–06:20 full copy 175 s · 06:24 compaction 105 s · 06:26–06:26 rehearsal 0 s **no reason in its log** · 06:26–06:26 rehearsal 0 s **no reason in its log** · 06:29–06:30 trial 35 s · 06:32–06:32 trial 23 s · 06:33–06:33 trial 33 s **no reason in its log** · 06:34–06:34 trial 21 s · 06:34–06:35 trial 19 s **no reason in its log** · 06:35–06:35 trial 35 s · 06:35–06:35 trial 37 s · 06:35–06:35 trial 35 s · 06:39–06:40 trial 58 s **no reason in its log** · 06:40–06:40 trial 9 s **no reason in its log** · 06:40–06:41 trial 3 s **no reason in its log** · 06:41–06:41 trial 3 s **no reason in its log** · 06:41–06:41 trial 3 s **no reason in its log** · 06:41–06:41 trial 3 s **no reason in its log** · 06:41–06:41 trial 3 s **no reason in its log** · 06:41–06:41 trial 4 s **no reason in its log** · 06:41–06:41 trial 3 s **no reason in its log** · 06:41–06:41 trial 4 s **no reason in its log** · 06:41–06:41 trial 10 s **no reason in its log** · 06:41–06:42 trial 7 s **no reason in its log** · 06:42–06:43 trial 31 s · 06:43–06:45 draft 106 s · 06:45–06:48 full copy 167 s · 06:50–06:51 trial 24 s · 06:51–06:51 trial 18 s **no reason in its log** · 06:51–06:51 trial 9 s **no reason in its log** · 06:52–06:52 trial 20 s **no reason in its log** · 06:53–06:53 rehearsal 21 s · 06:53–06:54 trial 69 s · 06:56–06:56 trial 32 s **no reason in its log** · 06:56–06:57 trial 23 s · 06:57–06:57 trial 21 s **no reason in its log** · 06:57–06:58 trial 46 s · 07:00–07:00 rehearsal 23 s · 07:00–07:00 rehearsal 22 s · 07:01–07:01 trial 20 s **no reason in its log** · 07:01–07:01 trial 11 s **no reason in its log** · 07:04–07:05 trial 53 s · 07:05–07:08 draft 152 s **stopped** · 07:08 ready for you · 10:31 **The owner wants a real salvage of the existing film like …** · 10:32–10:33 voices 44 s · 10:34–10:34 voices 1 s **shorten: choose only quiet samples inside the pause, leave both syllables intact** · 10:37–10:37 rehearsal 3 s **no reason in its log** · 10:38–10:38 trial 14 s **no reason in its log** · 10:38–10:39 trial 10 s **no reason in its log** · 10:39 ready for you · 10:41 **RESUME the in-progress revision. Execution stopped during …** · 10:42–10:42 prep 22 s **checks.test_wrist: Lua ErrRun: checks.lua:147: wrists bend 73 degrees at most, G.R in …** · 10:43–10:45 prep 91 s **checks.test_wrist: Lua ErrRun: checks.lua:147: wrists bend 65 degrees at most, G.R in …** · 10:46–10:47 prep 55 s · 10:48–10:57 draft 518 s · 10:57–10:58 prep 53 s **encoded mix: speech versus pause level 9.712 dB (need > 10 dB, speech -16.628, pauses …** · 10:59–11:00 prep 32 s · 11:00–11:07 full copy 299 s after 100 s queued · 11:11–11:11 prep 29 s · 11:12–11:16 full copy 223 s · 11:19 ready for you

**Part 62.** 04:52 **kickoff** · 04:58 compaction 141 s · 05:00–05:03 voices 157 s after 33 s queued · 05:17–05:17 rehearsal 9 s **no reason in its log** · 05:20–05:20 rehearsal 3 s **no reason in its log** · 05:22 compaction 151 s · 05:27–05:27 rehearsal 27 s · 05:27–05:27 rehearsal 27 s · 05:29–05:30 rehearsal 22 s · 05:34–05:34 rehearsal 10 s **no reason in its log** · 05:34–05:34 rehearsal 10 s **no reason in its log** · 05:34–05:34 rehearsal 4 s **no reason in its log** · 05:34–05:34 rehearsal 14 s **no reason in its log** · 05:38–05:39 rehearsal 47 s · 05:38–05:39 rehearsal 46 s · 05:42–05:42 rehearsal 0 s **no reason in its log** · 05:42–05:43 rehearsal 33 s · 05:42–05:43 rehearsal 32 s · 05:42–05:43 rehearsal 53 s · 05:47 ready for you · 06:28 **Make Goon Intelligence Agency Part 62 from the brief in …** · 06:29–06:29 rehearsal 1 s **no reason in its log** · 06:41–06:42 rehearsal 45 s · 06:42 compaction 127 s · 06:53–06:54 rehearsal 71 s · 06:57–06:58 prep 45 s · 06:58–06:59 draft 56 s after 2 s queued **clearance frames 1226-1312: G.R and G's head overlap 7.5 mm, 52 edge crossings, deepest …** · 07:00–07:01 trial 74 s **no reason in its log** · 07:03–07:03 rehearsal 1 s **no reason in its log** · 07:04–07:05 rehearsal 20 s · 07:06–07:07 trial 52 s **no reason in its log** · 07:08–07:08 rehearsal 20 s · 07:08–07:08 rehearsal 29 s · 07:09–07:09 rehearsal 21 s · 07:12–07:15 draft 1 s after 160 s queued **blocking.lua: stale direction, run gia build 62 prep** · 07:13–07:13 rehearsal 3 s **no reason in its log** · 07:13–07:14 rehearsal 12 s **no reason in its log** · 07:16–07:16 draft 33 s **clearance frames 676-1673: Marv and Gus overlap 18.6 mm, 44 edge crossings, deepest at …** · 07:17–07:19 draft 102 s **large_changes the picture jumps inside a shot, frames 567. See gia review 62 --frames …** · 07:21–07:22 eyes 87 s · 07:22–07:22 eyes 24 s · 07:23–07:23 prep 23 s · 07:23–07:26 draft 154 s · 07:26–07:27 prep 31 s **encoded mix: speech versus pause level 9.791 dB (need > 10 dB, speech -16.393, pauses …** · 07:27 compaction 108 s · 07:30–07:30 prep 24 s · 07:30–07:32 draft 134 s · 07:38–07:38 rehearsal 26 s · 07:38–07:38 rehearsal 29 s · 07:38–07:38 rehearsal 30 s · 07:43–07:43 trial 21 s · 07:44–07:47 full copy 220 s · 07:49–07:49 prep 27 s · 07:51–07:51 prep 32 s · 07:53–07:53 prep 9 s **Lua ErrRun: house/audio.lua:10: Expected a whole number** · 07:53–07:53 prep 5 s **Lua ErrRun: house/audio.lua:10: audio: use a live clip from this hook** · 07:57–07:58 prep 37 s · 08:07–08:08 prep 30 s · 08:08 ready for you · 10:32 **The owner wants a real salvage of the existing film like …** · 10:34–10:35 voices 47 s · 10:38–10:38 timing 0 s **no reason in its log** · 10:40–10:40 rehearsal 8 s **no reason in its log** · 10:40–10:41 prep 29 s **encoded mix: speech versus pause level 9.533 dB (need > 10 dB, speech -16.451, pauses …** · 10:40–10:40 rehearsal 15 s **no reason in its log** · 10:41–10:41 rehearsal 28 s · 10:41–10:42 prep 63 s **checks.check: Lua ErrRun: checks.lua:77: attempt to index a nil value (field 'director')** · 10:42–10:42 rehearsal 4 s **no reason in its log** · 10:43–10:44 rehearsal 36 s · 10:43–10:45 prep 83 s **checks.test_registration: Lua ErrRun: checks.lua:169: Paper at 1725 (0.011, 0.636)** · 10:45 ready for you · 10:47 **Continue this IN-PROGRESS salvage. The previous execution …** · 10:49–10:49 rehearsal 30 s · 10:50–10:51 prep 78 s · 10:51–10:51 rehearsal 2 s **no reason in its log** · 10:52–10:52 rehearsal 23 s · 10:53–10:53 trial 36 s **no reason in its log** · 10:54–10:55 trial 55 s **no reason in its log** · 10:55–10:55 rehearsal 25 s · 10:55–10:56 rehearsal 23 s · 10:56–10:56 rehearsal 26 s · 10:57–10:57 trial 41 s **no reason in its log** · 10:58–10:59 pre-check 57 s · 10:59–11:01 draft 26 s after 95 s queued **large_changes network: the picture jumps inside the shot, frames 913 to 913. See gia …** · 11:00–11:01 rehearsal 60 s · 11:01–11:02 pre-check 24 s · 11:02–11:10 draft 205 s after 304 s queued · 11:12–11:18 full copy 264 s after 88 s queued · 11:23–11:23 rehearsal 30 s · 11:27–11:33 full copy 290 s after 88 s queued · 11:27 compaction 99 s · 11:37 ready for you

**Part 63.** 07:08 **kickoff** · 07:14 compaction 149 s · 07:18–07:24 voices 331 s · 07:35 compaction 138 s · 07:47–07:47 rehearsal 18 s **no reason in its log** · 07:58 ready for you · 08:05 **Make Goon Intelligence Agency Part 63 from the brief in …** · 08:07 ready for you · 08:46 **Make Goon Intelligence Agency Part 63 from the brief in …** · 08:48–08:49 rehearsal 17 s **no reason in its log** · 08:49–08:51 rehearsal 96 s · 08:52–08:53 pre-check 88 s · 08:53–08:55 trial 82 s **no reason in its log** · 08:53–08:55 draft 4 s after 93 s queued **stopped** · 08:56–08:56 rehearsal 21 s · 08:56–08:57 pre-check 56 s · 08:57–09:03 draft 0 s after 327 s queued **stopped** · 08:58–09:01 eyes 188 s · 09:02–09:02 rehearsal 24 s · 09:02–09:02 rehearsal 20 s · 09:03–09:05 rehearsal 74 s · 09:03–09:07 eyes 209 s · 09:05–09:06 pre-check 91 s · 09:06–09:12 draft 308 s after 60 s queued · 09:14–09:15 rehearsal 59 s · 09:15–09:16 trial 45 s · 09:16–09:20 full copy 90 s after 117 s queued **frame 1282: K looks past gone, sightline error 10.14 degrees, limit 8** · 09:16–09:17 trial 21 s · 09:17–09:19 eyes 124 s · 09:20–09:24 full copy 205 s **yes: check visible jaw and mouth pixels** · 09:24 compaction 84 s · 09:28–09:33 full copy 234 s after 108 s queued · 09:41–09:44 full copy 227 s · 09:47 ready for you · 10:33 **The owner wants a real salvage of the existing film like …** · 10:35–10:36 voices 64 s · 10:41–10:41 rehearsal 21 s **no reason in its log** · 10:42–10:42 rehearsal 37 s · 10:43–10:45 trial 117 s **no reason in its log** · 10:44–10:45 prep 79 s **checks.test_handle: Lua ErrRun: checks.lua:46: Shot too close to somebody at …** · 10:47–10:49 prep 126 s · 10:47–10:48 rehearsal 58 s · 10:50–10:58 draft 529 s · 11:00–11:05 full copy 285 s after 22 s queued · 11:11 compaction 82 s · 11:12–11:21 full copy 326 s after 190 s queued · 11:26–11:31 full copy 248 s · 11:35 ready for you

**Part 64.** 07:42 **kickoff** · 07:45–07:53 voices 486 s · 07:47 compaction 133 s · 07:55 ready for you · 08:05 **Make Goon Intelligence Agency Part 64 from the brief in …** · 08:07 ready for you · 08:46 **Make Goon Intelligence Agency Part 64 from the brief in …** · 08:48–08:51 voices 135 s · 08:50–08:51 rehearsal 1 s **no reason in its log** · 08:51–08:52 rehearsal 53 s · 08:54–08:55 rehearsal 44 s · 08:59–08:59 rehearsal 20 s **no reason in its log** · 08:59–08:59 rehearsal 14 s **no reason in its log** · 09:01–09:04 prep 166 s **direction.json: stale, run gia build 64 prep** · 09:01–09:03 trial 132 s **no reason in its log** · 09:03–09:04 rehearsal 59 s · 09:05–09:06 pre-check 77 s · 09:05–09:06 rehearsal 26 s · 09:06–09:07 draft 0 s after 40 s queued **stopped** · 09:07–09:07 trial 10 s **no reason in its log** · 09:08–09:08 trial 16 s **no reason in its log** · 09:09–09:11 pre-check 76 s · 09:10–09:10 eyes 6 s **no reason in its log** · 09:10–09:12 eyes 112 s · 09:11–09:11 rehearsal 2 s **no reason in its log** · 09:11–09:12 draft 0 s after 93 s queued **stopped** · 09:12–09:14 pre-check 76 s · 09:13–09:13 trial 52 s · 09:13–09:13 rehearsal 24 s · 09:14–09:20 draft 2 s after 355 s queued **who: mouth in who visible for 7 frames, need 8** · 09:20–09:22 draft 116 s · 09:24 compaction 102 s · 09:27–09:30 full copy 167 s · 09:35–09:37 rehearsal 66 s · 09:37–09:38 trial 34 s **no reason in its log** · 09:38–09:38 trial 22 s · 09:39–09:39 trial 13 s **no reason in its log** · 09:40–09:43 full copy 209 s · 09:47 ready for you · 10:34 **The owner wants a real salvage of the existing film like …** · 10:35–10:37 voices 66 s after 39 s queued · 10:41–10:41 rehearsal 26 s · 10:43–10:43 trial 16 s **no reason in its log** · 10:43–10:45 prep 105 s **checks.test_straighten: Lua ErrRun: checks.lua:128: Finish level** · 10:43–10:44 rehearsal 32 s · 10:46–10:47 pre-check 55 s · 10:47–10:47 draft 20 s **who: mouth in who visible for 7 frames, need 8** · 10:48–10:50 pre-check 130 s · 10:50–11:00 draft 221 s after 360 s queued · 10:57 ready for you · 11:00 **RESUME the existing revision after a supervisory process …** · 11:02–11:08 full copy 144 s after 218 s queued · 11:13–11:13 rehearsal 5 s **no reason in its log** · 11:16–11:16 rehearsal 22 s · 11:17–11:18 pre-check 37 s · 11:18–11:19 preview 21 s · 11:19–11:19 preview 25 s · 11:19–11:25 full copy 269 s after 90 s queued · 11:26 compaction 101 s · 11:32 ready for you

**Part 65.** 09:00 **kickoff** · 09:01–09:02 voices 40 s **stopped** · 09:02–09:10 voices 485 s · 09:09–09:09 rehearsal 0 s **no reason in its log** · 09:11–09:11 rehearsal 54 s **no reason in its log** · 09:12–09:13 rehearsal 78 s · 09:12–09:20 voices 25 s after 454 s queued · 09:16–09:17 rehearsal 61 s · 09:17–09:19 rehearsal 63 s · 09:20–09:21 prep 16 s **encoded mix: speech versus pause level 8.426 dB (need > 10 dB, speech -17.855, pauses …** · 09:21–09:21 prep 33 s · 09:21–09:22 pre-check 23 s · 09:22–09:23 draft 80 s after 9 s queued **clearance frames 0-1704 A costume: boundary sizes [[42], []], expected [[42], [42, 42]], …** · 09:22–09:22 rehearsal 34 s · 09:26–09:27 draft 83 s **large_changes the picture jumps inside a shot, frames 342 to 352, 1698. See gia review …** · 09:28–09:29 rehearsal 29 s · 09:31–09:33 draft 137 s · 09:34–09:38 full copy 243 s · 09:39 compaction 51 s · 09:41 ready for you · 10:35 **The owner wants a real salvage of the existing film like …** · 10:36–10:38 voices 32 s after 61 s queued · 10:37–10:37 where 1 s **no reason in its log** · 10:39–10:39 voices 0 s after 23 s queued **shorten: choose only quiet samples inside the pause, leave both syllables intact** · 10:44–10:45 rehearsal 53 s · 10:45 ready for you · 10:47 **Resume the existing revision after the command was …** · 10:50–10:50 rehearsal 26 s **no reason in its log** · 10:50–10:51 rehearsal 52 s · 10:52–10:53 rehearsal 32 s · 10:55–10:56 prep 73 s · 10:56–10:57 pre-check 56 s · 10:57–11:00 draft 76 s after 80 s queued **clearance frames 463-583 M shoes and floor: sole 4.0 mm below the floor, worst at 464, …** · 11:01–11:01 pre-check 28 s · 11:01–11:14 draft 195 s after 563 s queued · 11:16–11:16 rehearsal 27 s · 11:17–11:17 rehearsal 22 s · 11:18–11:19 trial 75 s · 11:19–11:26 full copy 341 s after 26 s queued · 11:29–11:29 rehearsal 28 s · 11:30–11:35 full copy 267 s after 4 s queued · 11:39 compaction 76 s · 11:41 ready for you

**Part 66.** 09:10 **kickoff** · 09:12–09:19 voices 467 s · 09:14–09:14 rehearsal 0 s **no reason in its log** · 09:20–09:20 rehearsal 15 s **no reason in its log** · 09:20–09:20 rehearsal 10 s **no reason in its log** · 09:21–09:21 rehearsal 20 s · 09:22–09:23 rehearsal 13 s **no reason in its log** · 09:27–09:27 pre-check 8 s **foley: expected a sound at sample 1174400, starts 3.0 frames early** · 09:27–09:28 pre-check 23 s · 09:28–09:30 draft 120 s **large_changes the picture jumps inside a shot, frames 137 to 148, 1332 to 1336, 1381 to …** · 09:32–09:32 trial 47 s · 09:32–09:32 rehearsal 24 s · 09:32–09:32 rehearsal 24 s · 09:33–09:33 rehearsal 3 s **no reason in its log** · 09:34–09:36 draft 92 s · 09:36–09:38 full copy 132 s · 09:42–09:42 voices 21 s · 09:43–09:47 full copy 188 s · 09:47 compaction 64 s · 09:49–09:49 rehearsal 2 s **no reason in its log** · 09:49–09:51 full copy 112 s · 09:54 ready for you · 10:35 **The owner wants a real salvage of the existing film like …** · 10:37–10:39 voices 79 s after 19 s queued · 10:43–10:43 rehearsal 28 s · 10:44–10:45 rehearsal 33 s · 10:46–10:46 prep 26 s **foley: expected a sound at sample 2084800, starts 4.0 frames early** · 10:46–10:48 prep 98 s · 10:47–10:48 trial 74 s · 10:48–10:50 pre-check 99 s · 10:50–11:02 draft 143 s after 575 s queued · 10:51–10:51 rehearsal 20 s · 10:53–10:53 rehearsal 1 s **no reason in its log** · 10:54–10:54 rehearsal 2 s **no reason in its log** · 11:02–11:04 voices 73 s · 11:04–11:05 rehearsal 31 s · 11:06–11:07 preview 48 s · 11:08–11:12 full copy 237 s after 11 s queued · 11:15 compaction 95 s · 11:18–11:20 full copy 108 s after 13 s queued **clearance frame 1223: G.L and G's head overlap 5.7 mm, 48 edge crossings, deepest at …** · 11:21–11:28 full copy 178 s after 280 s queued · 11:33–11:33 rehearsal 6 s **no reason in its log** · 11:33–11:33 rehearsal 0 s **no reason in its log** · 11:33–11:33 rehearsal 0 s **no reason in its log** · 11:35–11:37 full copy 134 s · 11:40 ready for you

## Where the active time went

| Activity, minutes | Part 57 | Part 58 | Part 59 | Part 60 | Part 61 | Part 62 | Part 63 | Part 64 | Part 65 | Part 66 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Agent thinking and writing its next step | **107.4 · 63%** | **94.3 · 51%** | **114.7 · 67%** | **103.6 · 63%** | **107.2 · 60%** | **143.6 · 66%** | **119.7 · 68%** | **89.4 · 68%** | **64.2 · 61%** | **72.1 · 67%** |
| Of that, compaction | 10.6 | 8.5 | 8.3 | 11.8 | 5.9 | 10.4 | 7.5 | 5.6 | 2.1 | 2.6 |
| Waiting on full copies that failed | 5.5 | 2.7 | 0.5 | 3.5 | 0 | 0 | 3.4 | 0 | 0 | 0.8 |
| Waiting on full copies that passed | 6.5 | 10.5 | 6.1 | 0 | 11.8 | 9.0 | 15.6 | 8.5 | 11.0 | 10.7 |
| Waiting on quick pre-checks | 0.6 | 6.9 | 0.4 | 0 | 0 | 0.3 | 1.4 | 2.5 | 0.9 | 0.3 |
| Waiting on standalone scene checks | 0 | 0 | 0 | 1.6 | 0 | 0 | 0 | 0 | 0 | 0 |
| Waiting on drafts that failed or were stopped | 1.2 | 1.9 | 1.1 | 0 | 4.5 | 2.7 | 0 | 0.1 | 2.0 | 0.3 |
| Waiting on drafts that passed | 3.2 | 16.7 | 16.0 | 3.8 | 12.2 | 7.2 | 9.4 | 0.8 | 4.2 | 2.1 |
| Waiting on previews and rehearsals | 9.1 | 14.9 | 7.3 | 17.5 | 14.0 | 19.0 | 5.8 | 3.0 | 4.2 | 3.5 |
| Waiting on voices, take lock and prep | 9.2 | 2.1 | 6.4 | 6.8 | 5.8 | 9.4 | 2.9 | 3.1 | 2.3 | 1.9 |
| Waiting on the queue for a free slot | 0 | 1.8 | 0 | 0.1 | 1.4 | 6.8 | 3.4 | 11.6 | 9.5 | 9.6 |
| Waiting on the listener | 7.7 | 1.7 | 1.4 | 3.0 | 2.3 | 2.0 | 1.5 | 2.6 | 1.1 | 1.7 |
| Waiting on scene trials and eye checks | 5.9 | 8.5 | 1.5 | 16.0 | 9.6 | 5.5 | 3.3 | 1.3 | 1.2 | 0.2 |
| Waiting on the gate | 0 | 0 | 0.1 | 0 | 0.2 | 0.2 | 0.1 | 0.2 | 0.1 | 0.1 |
| Waiting on everything else: own scripts, frames, reads, short looks | 13.4 | 21.9 | 15.3 | 8.4 | 10.4 | 11.3 | 8.3 | 7.6 | 4.6 | 5.1 |
| **Total** | **169.7** | **183.9** | **171.0** | **164.3** | **179.4** | **217.1** | **174.9** | **130.8** | **105.3** | **108.2** |
| Steps while a draft or full copy ran | 26 · 5.74M | 25 · 4.93M | 104 · 22.04M | 16 · 2.46M | 75 · 15.08M | 45 · 4.98M | 107 · 16.08M | 53 · 8.23M | 57 · 10.86M | 92 · 14.62M |

Thinking is time outside a tool call, including writing, model latency and compaction. Waiting is time inside one, charged to the job it was for, builds first.

**What the calls were for.** Labels come from a rule. On Corner’s two hand-labelled batches it agreed on 94.0% and 98.5% of calls.

| Calls by main purpose | Part 57 | Part 58 | Part 59 | Part 60 | Part 61 | Part 62 | Part 63 | Part 64 | Part 65 | Part 66 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Reads | 310 | 283 | 320 | 300 | 274 | 354 | 311 | 255 | 110 | 133 |
| Pure looks | 9 | 10 | 69 | 2 | 50 | 68 | 157 | 69 | 67 | 121 |
| GIA commands | 175 | 156 | 220 | 138 | 179 | 189 | 127 | 132 | 106 | 135 |
| The agent's own checks | 53 | 22 | 26 | 29 | 57 | 81 | 23 | 35 | 32 | 7 |
| Frames | 193 | 177 | 198 | 153 | 232 | 181 | 107 | 87 | 54 | 70 |
| Listening | 16 | 6 | 18 | 7 | 13 | 12 | 18 | 15 | 15 | 13 |
| Edits and other | 119 | 6 | 14 | 131 | 18 | 91 | 98 | 18 | 13 | 6 |
| Shell commands / ended with an error | 517 / 5 | 440 / 3 | 699 / 19 | 411 / 7 | 529 / 19 | 634 / 25 | 548 / 27 | 599 / 33 | 504 / 34 | 546 / 23 |

### Phases

Active minutes · of them thinking · steps · input.

| Phase | Part 57 | Part 58 | Part 59 | Part 60 | Part 61 | Part 62 | Part 63 | Part 64 | Part 65 | Part 66 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1, setup and reading | 3.9 · 3.7 · 22 · 3.81M | 4.2 · 3.5 · 15 · 2.19M | 5.3 · 4.0 · 19 · 2.89M | 8.6 · 7.8 · 23 · 4.01M | 3.6 · 2.9 · 14 · 1.48M | 8.2 · 8.0 · 26 · 5.24M | 10.1 · 8.3 · 29 · 4.04M | 3.0 · 2.7 · 19 · 3.05M | 1.6 · 1.3 · 7 · 218,689 | 1.4 · 1.2 · 6 · 177,181 |
| R1, voices and take lock | 13.4 · 11.6 · 33 · 5.29M | 24.9 · 19.2 · 51 · 10.75M | 11.4 · 10.8 · 15 · 3.38M | 11.7 · 10.5 · 21 · 5.49M | 9.4 · 8.1 · 18 · 5.23M | 17.2 · 12.3 · 29 · 4.67M | 29.0 · 26.0 · 43 · 9.02M | 10.4 · 8.4 · 21 · 3.52M | 7.9 · 7.0 · 21 · 1.72M | 2.0 · 1.7 · 8 · 502,820 |
| R1, directing and previews | 40.1 · 31.8 · 115 · 27.08M | 34.3 · 27.9 · 82 · 19.67M | 38.0 · 34.2 · 87 · 18.06M | 36.6 · 31.9 · 73 · 16.58M | 26.1 · 22.3 · 68 · 14.39M | 29.3 · 24.8 · 58 · 13.58M | 10.8 · 8.9 · 26 · 7.59M |  | 12.2 · 10.5 · 57 · 7.98M | 13.2 · 12.3 · 51 · 5.97M |
| R1, drafts and more directing | 12.9 · 5.1 · 39 · 12.66M | 3.4 · 1.3 · 10 · 3.30M | 17.3 · 9.6 · 55 · 15.48M |  | 28.2 · 13.8 · 79 · 17.21M |  |  |  | 12.7 · 8.0 · 71 · 14.02M | 9.5 · 7.6 · 56 · 9.75M |
| R1, full copies and review | 34.1 · 17.4 · 95 · 20.46M |  |  |  |  |  |  |  | 4.1 · 1.4 · 11 · 2.54M | 15.1 · 9.6 · 77 · 13.37M |
| R1, notes, gate and report | 15.4 · 9.1 · 34 · 5.97M |  |  |  |  |  |  |  | 2.6 · 2.2 · 15 · 1.48M | 2.7 · 2.1 · 20 · 2.07M |
| R2 | 49.9 · 28.9 · 138 · 25.70M | 117.2 · 42.4 · 239 · 48.12M | 55.2 · 24.5 · 145 · 27.51M | 107.4 · 53.4 · 236 · 49.55M | 66.2 · 33.8 · 164 · 35.12M | 100.0 · 57.3 · 205 · 43.22M | 2.1 · 1.9 · 8 · 592,946 | 2.3 · 1.6 · 13 · 1.42M | 10.5 · 8.8 · 53 · 4.65M | 64.4 · 37.5 · 271 · 34.78M |
| R3 | 0 · 0 · 0 · 0 |  | 43.7 · 31.7 · 254 · 36.29M |  | 7.6 · 7.0 · 49 · 4.32M | 12.6 · 10.9 · 66 · 6.85M | 61.4 · 38.4 · 258 · 37.22M | 60.9 · 42.6 · 252 · 36.94M | 53.9 · 25.0 · 166 · 21.86M |  |
| R4 |  |  |  |  | 38.3 · 19.3 · 140 · 17.99M | 49.8 · 30.4 · 225 · 28.67M | 61.5 · 36.1 · 274 · 35.33M | 22.9 · 13.7 · 82 · 7.35M |  |  |
| R5 |  |  |  |  |  |  |  | 31.3 · 20.4 · 139 · 19.30M |  |  |

### Commands

| Runs / failed or stopped / minutes | Part 57 | Part 58 | Part 59 | Part 60 | Part 61 | Part 62 | Part 63 | Part 64 | Part 65 | Part 66 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `prepare N`, quick pre-check | 4 / 0 / 0.6 | 19 / 4 / 7.1 | 14 / 0 / 1.0 | 0 | 1 / 0 / 0.3 | 2 / 0 / 1.3 | 4 / 0 / 4.2 | 7 / 0 / 7.7 | 5 / 0 / 2.3 | 4 / 1 / 2.3 |
| `prepare N --candidate`, full copy | 4 / 1 / 14.7 | 5 / 1 / 13.3 | 5 / 1 / 12.8 | 1 / 1 / 4.2 | 4 / 0 / 14.4 | 3 / 0 / 12.9 | 7 / 2 / 26.9 | 4 / 0 / 13.1 | 3 / 0 / 14.2 | 7 / 1 / 18.1 |
| `check N` | 1 / 1 / 0 | 0 | 0 | 5 / 1 / 1.6 | 0 | 0 | 0 | 0 | 0 | 0 |
| `build N workprint`, draft | 3 / 1 / 5.8 | 12 / 5 / 21.6 | 14 / 4 / 23.8 | 4 / 1 / 7.1 | 14 / 9 / 22.5 | 8 / 5 / 11.8 | 4 / 2 / 14.0 | 6 / 4 / 6.0 | 5 / 3 / 9.5 | 3 / 1 / 5.9 |
| `direct N` preview, rehearse, compile | 144 / 13 / 9.4 | 170 / 11 / 27.9 | 163 / 28 / 12.2 | 163 / 16 / 20.7 | 226 / 12 / 26.1 | 176 / 15 / 35.6 | 50 / 3 / 14.0 | 46 / 5 / 11.9 | 39 / 3 / 12.3 | 62 / 11 / 10.9 |
| `build N` voices, approve, prep | 61 / 29 / 15.7 | 10 / 4 / 5.2 | 51 / 15 / 15.6 | 20 / 7 / 10.0 | 31 / 12 / 12.6 | 27 / 6 / 13.5 | 9 / 1 / 10.4 | 9 / 2 / 16.3 | 12 / 3 / 12.1 | 13 / 1 / 13.4 |
| `direct N` trial, eyes, where, levels | 70 / 26 / 7.4 | 70 / 22 / 18.7 | 117 / 6 / 5.0 | 70 / 25 / 20.0 | 145 / 28 / 24.9 | 39 / 5 / 10.1 | 21 / 2 / 13.9 | 30 / 7 / 9.2 | 15 / 1 / 2.4 | 13 / 0 / 3.1 |
| Other logged commands | 66 / 3 / 1.9 | 21 / 4 / 0.8 | 86 / 11 / 1.4 | 38 / 0 / 0.1 | 46 / 0 / 0.2 | 62 / 1 / 0.3 | 43 / 0 / 0.3 | 71 / 0 / 0.5 | 28 / 0 / 0.2 | 44 / 0 / 0.2 |
| **All in the event log** | **353 / 74 / 55.5** | **307 / 51 / 94.7** | **450 / 65 / 71.8** | **301 / 51 / 63.7** | **467 / 61 / 101.0** | **317 / 32 / 85.5** | **138 / 10 / 83.8** | **173 / 18 / 64.7** | **107 / 10 / 52.9** | **146 / 15 / 54.0** |
| `direct N trial`, outside the log | 0 | 0 | 0 | 0 | 1 / 0 / 0.2 | 0 | 0 | 0 | 0 | 0 |
| `direct N check`, outside the log | 7 / 1 / 0.2 | 9 / 2 / 0.5 | 7 / 1 / 0.2 | 8 / 1 / 0.6 | 13 / 4 / 0.5 | 8 / 1 / 0.6 | 6 / 2 / 0.8 | 4 / 0 / 0.4 | 3 / 0 / 0.5 | 2 / 0 / 0.2 |
| `listen`, `review --listen`, outside the log | 65 / 7 / 13.9 | 13 / 0 / 2.4 | 42 / 0 / 7.4 | 27 / 0 / 4.1 | 43 / 0 / 7.2 | 29 / 0 / 5.9 | 46 / 0 / 9.1 | 33 / 1 / 7.9 | 25 / 1 / 6.9 | 58 / 0 / 12.2 |
| `review N`, outside the log | 20 / 1 / 2.2 | 6 / 1 / 0.4 | 35 / 8 / 2.8 | 0 | 32 / 3 / 2.8 | 13 / 0 / 2.2 | 14 / 0 / 5.6 | 10 / 0 / 1.8 | 7 / 0 / 0.8 | 48 / 3 / 4.9 |
| `gate N`, outside the log | 0 | 0 | 2 / 0 / 0.1 | 0 | 1 / 0 / 0.2 | 2 / 1 / 0.2 | 2 / 0 / 0.1 | 2 / 0 / 0.2 | 3 / 1 / 0.1 | 2 / 0 / 0.1 |

| Checks inside builds | Part 57 | Part 58 | Part 59 | Part 60 | Part 61 | Part 62 | Part 63 | Part 64 | Part 65 | Part 66 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Groups before the movie / with it | 7 / 4 | 15 / 5 | 18 / 5 | 4 / 1 | 11 / 4 | 9 / 3 | 9 / 6 | 6 / 4 | 8 / 3 | 10 / 6 |
| Groups that failed | 2 | 2 | 3 | 1 | 0 | 2 | 2 | 0 | 2 | 1 |
| Steps reused from an earlier group | 64 | 120 | 186 | 13 | 56 | 36 | 51 | 54 | 27 | 62 |
| Minutes in all | 14.8 | 20.9 | 19.8 | 6.9 | 21.5 | 13.8 | 25.6 | 10.8 | 14.9 | 14.3 |
| Slowest three, s | production-gates 168, video-deep 150, production-screen 121 | production-gates 245, production-models 154, production-screen 153 | production-models 181, production-gates 153, video-normal 153 | production-gates 95, production-models 89, video-deep 65 | video-deep 277, video-normal 221, production-models 196 | production-gates 153, production-models 136, video-deep 120 | production-models 429, production-screen 245, production-gates 207 | production-screen 139, production-models 128, engine-check 91 | production-models 163, production-gates 129, engine-check 107 | production-screen 185, production-models 128, engine-check 119 |

## Top time sinks, with evidence

1. **The salvage round, 446 active minutes, 28% of the batch.** (Measured) Eight films went back for a story the owner could not follow: Part 57 at 03:44 (49.9 min), Part 59 at 09:43 (43.7), and Parts 61 to 66 from 10:30 (45.9, 62.4, 61.5, 54.2, 64.3 and 64.4). These rounds also drew 19 of the 57 full copies. The cause is in [why so many films needed salvaging](#4-why-so-many-films-needed-salvaging). No technical check failed in the first cuts.
2. **Chats cut off by Claude's limit, about 230 active minutes.** (Estimate) At 05:46 all five Opus film-making chats stopped after 55 to 72 minutes each. Their second chats needed 55 to 117 more minutes (rounds table, 58 R2 to 62 R2), where Part 57's single uninterrupted Opus chat needed 120 in all. The excess over 120 minutes is about 164 minutes for Parts 58 to 62. The Opus rounds on Parts 63 and 64 (49.9 + 13.4 + 2.1 + 2.3 minutes) were started again by Astra from the brief. In clock time the films waited 15 to 41 minutes for the first reset and until the 08:46 switch after the second.
3. **Thinking, 1,016 minutes, 63% of active time.** (Measured) It is 51% to 68% of every film. Opus wrote 565k to 675k output tokens a film, more than half of it reasoning, against 101k to 112k for the Astra-made Parts 65 and 66. Compaction took 5.9 to 11.8 minutes in each Opus film and 2.1 to 2.6 in 65 and 66.
4. **Movies drawn again though nothing had changed, 75 minutes of render time.** (Measured) After the switch to Astra at 08:45 six finished movies were prepared again: Part 61 at 08:45 (599 s), 58 at 08:45 (643 s), 60 at 08:55 (727 s), 62 at 08:56 (743 s), 57 at 09:08 (617 s) and 59 at 09:09 (677 s). Five came out byte for byte the same. Parts 57 and 59 had already been redrawn once at 06:58 and 07:21 after a source tidy-up (271 and 249 s). The film chats did not wait on these jobs, the supervising chat ran them, but they held the two render slots while Parts 63 to 66 were being made.
5. **Queues and slow jobs when many films ran at once, 103 queued minutes.** (Measured) Render jobs queued for 79.5 minutes in all, 51.8 of them between 10:30 and 11:42 when six salvages ran together, and voice jobs for 23.7. Under that load a passing full copy took 344 s at the median against 138 s alone. Parts 64, 65 and 66 each waited 9.5 to 11.6 minutes for a slot.
6. **Drafts and full copies that failed for avoidable reasons, about 23 minutes.** (Measured) 11 drafts were refused because voices or direction were stale and `gia build N prep` had not been run, Part 61 six times between 05:18 and 06:14. Most refusals took a second, two took 104 and 162 s. Five full copies failed only at the very end on mouth pixels (58 at 06:45, 60 at 07:56, 63 at 09:20) or eye colour (57 at 04:24, 59 at 06:39), 1,095 s in all.

**Drafts and full copies.** A result in words is the first reason in the job's own log.

| Asked for | Film · round | Result | Seconds | To drawing / to movie / to result, s | Shared with one / two others, s | Other films building |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| 23:03:34 | 57 R1 draft | pass | 103 | 67 / 20 / 15 | 0 / 0 | — |
| 23:10:27 | 57 R1 draft | pass | 98 | 63 / 20 / 15 | 0 / 0 | — |
| 23:16:16 | 57 R1 full copy | pass, replaced, next started 21.5 min later | 138 | 50 / 49 / 38 | 0 / 0 | — |
| 23:40:01 | 57 R1 full copy | pass, replaced, next started 4.1 min later | 211 | 100 / 54 / 58 | 0 / 0 | — |
| 23:47:38 | 57 R1 full copy | pass, handed over 15.4 min later | 166 | 73 / 51 / 42 | 0 / 0 | — |
| 04:15:36 | 57 R2 draft | frame 199: M looks past G, sightline error 15.65 degrees, limit 8 | 144 | no movie | 0 / 0 | — |
| 04:24:45 | 57 R2 full copy | window: check series colour in each eye | 367 | 206 / 76 / 85 | 0 / 0 | — |
| 05:18:15 | 61 R1 draft | blocking.lua: stale direction, run gia build 61 prep | 0 | no movie | 0 / 0 | — |
| 05:18:26 | 61 R1 draft | mix: stale, run gia build 61 prep | 1 | no movie | 0 / 0 | — |
| 05:19:37 | 61 R1 draft | large_changes the picture jumps inside a shot, frames 824. See gia review 61 --frames 823,824 --sheet --movie … | 83 | 47 / 29 / 7 | 0 / 0 | — |
| 05:22:36 | 61 R1 draft | mix: stale, run gia build 61 prep | 1 | no movie | 0 / 0 | — |
| 05:23:51 | 61 R1 draft | mix: stale, run gia build 61 prep | 1 | no movie | 0 / 0 | — |
| 05:24:21 | 61 R1 draft | mix: stale, run gia build 61 prep | 1 | no movie | 0 / 0 | — |
| 05:24:39 | 61 R1 draft | pass | 80 | 38 / 28 / 14 | 0 / 0 | — |
| 05:29:17 | 59 R1 draft | frame 172: M looks past G, sightline error 8.51 degrees, limit 8 | 19 | no movie | 0 / 0 | — |
| 05:36:21 | 59 R1 draft | scene.lua: stale direction, run gia build 59 prep | 5 | no movie | 0 / 0 | — |
| 05:37:01 | 59 R1 draft | large_changes the picture jumps inside a shot, frames 1271, 1282, 1286, 1430. See gia review 59 --frames 1270,1271,1281,1282,1285,1286,1429,1430 … | 75 | 46 / 16 / 13 | 0 / 0 | — |
| 05:38:47 | 61 R1 draft | suspect_exposure the picture is almost flat, or mostly crushed to black or white, frames 1333 to 1338. See gia review 61 --frames 1333:1339:1 … | 115 | 72 / 33 / 10 | 45 / 0 | 59 draft |
| 05:39:57 | 59 R1 draft | pass | 97 | 57 / 16 / 24 | 45 / 0 | 61 draft |
| 05:42:24 | 61 R1 draft | pass | 152 | 114 / 30 / 8 | 2 / 0 | 58 draft |
| 05:43:25 | 58 R1 draft | mix: stale, run gia build 58 prep | 2 | no movie | 2 / 0 | 61 draft |
| 06:02:27 | 58 R2 draft | Lua ErrRun: blocking.lua:212: attempt to index a nil value (local 'h') | 35 | no movie | 0 / 0 | — |
| 06:06:00 | 58 R2 draft | large_changes the picture jumps inside a shot, frames 897 to 903. See gia review 58 --frames 896,897,898,899,900,901,902 --sheet --movie … | 77 | 44 / 24 / 9 | 0 / 0 | — |
| 06:14:14 | 61 R2 draft | blocking.lua: stale direction, run gia build 61 prep | 0 | no movie | 0 / 0 | — |
| 06:14:33 | 61 R2 draft | pass | 137 | 92 / 27 / 19 | 40 / 0 | 58 draft |
| 06:16:11 | 58 R2 draft | blocking.lua: stale direction, run gia build 58 prep | 104 | no movie | 64 / 0 | 61 draft, 61 copy |
| 06:17:30 | 61 R2 full copy | pass, replaced, next started 25.4 min later | 175 | 66 / 57 / 53 | 26 / 0 | 58 draft |
| 06:19:40 | 58 R2 draft | mix: stale, run gia build 58 prep | 2 | no movie | 2 / 0 | 61 copy |
| 06:20:55 | 59 R2 draft | pass | 135 | 84 / 20 / 31 | 98 / 0 | 58 draft |
| 06:21:32 | 58 R2 draft | pass | 115 | 70 / 27 / 18 | 98 / 0 | 59 draft |
| 06:32:42 | 59 R2 draft | pass | 156 | 91 / 23 / 42 | 45 / 0 | 58 draft |
| 06:34:32 | 58 R2 draft | pass | 161 | 124 / 20 / 17 | 45 / 0 | 59 draft |
| 06:37:26 | 59 R2 draft | pass | 94 | 56 / 19 / 19 | 0 / 0 | — |
| 06:39:05 | 59 R2 full copy | thanks: check series colour in each eye | 104 | 7 / 55 / 42 | 0 / 0 | — |
| 06:41:41 | 58 R2 draft | pass | 133 | 93 / 22 / 18 | 0 / 0 | — |
| 06:43:57 | 61 R2 draft | pass | 106 | 73 / 24 / 8 | 3 / 0 | 58 copy |
| 06:45:39 | 58 R2 full copy | rhyme: check visible jaw and mouth pixels | 163 | 6 / 86 / 72 | 154 / 0 | 61 draft, 61 copy |
| 06:45:52 | 61 R2 full copy | pass, handed over 19.4 min later | 167 | 20 / 98 / 49 | 151 / 0 | 58 copy |
| 06:50:21 | 59 R2 draft | pass | 143 | 96 / 16 / 30 | 38 / 0 | 58 draft |
| 06:52:05 | 58 R2 draft | pass | 208 | 163 / 33 / 12 | 193 / 0 | 59 draft, 59 copy |
| 06:52:59 | 59 R2 full copy | pass, replaced, next started 12.3 min later | 157 | 13 / 67 / 77 | 155 / 0 | 58 draft, 58 copy |
| 06:55:35 | 58 R2 full copy | pass, replaced, next started 22.1 min later | 177 | 8 / 70 / 98 | 27 / 0 | 57 copy, 59 copy, 60 draft |
| 06:55:54 | 60 R2 draft | tracker: mouth in tuck at frame 183: face outside view | 5 | no movie | 5 / 0 | 58 copy |
| 06:58:30 | 62 R2 draft | clearance frames 1226-1312: G.R and G's head overlap 7.5 mm, 52 edge crossings, deepest at (0.278, 1.077, -0.189), over the 4.0 mm allowed, worst at … | 56 after 2 queued | no movie | 56 / 0 | 57 copy |
| 07:04:30 | 59 R2 draft | pass | 199 | 117 / 37 / 46 | 127 / 0 | 61 draft |
| 07:05:42 | 61 R2 draft | stopped | 152 | no movie | 148 / 0 | 59 draft, 59 copy |
| 07:07:52 | 59 R2 full copy | pass, handed over 4.2 min later | 194 | 15 / 72 / 108 | 88 / 0 | 61 draft |
| 07:10:53 | 60 R2 draft | pass | 160 after 14 queued | 101 / 40 / 19 | 160 / 0 | 58 draft, 61 draft |
| 07:11:04 | 58 R2 draft | pass | 186 after 86 queued | 141 / 32 / 13 | 186 / 0 | 60 draft, 61 copy |
| 07:12:55 | 62 R2 draft | blocking.lua: stale direction, run gia build 62 prep | 1 after 160 queued | no movie | 1 / 0 | 61 copy |
| 07:16:05 | 62 R2 draft | clearance frames 676-1673: Marv and Gus overlap 18.6 mm, 44 edge crossings, deepest at (-0.005, 0.641, -0.192), over the 10.0 mm allowed, worst at … | 33 | no movie | 0 / 0 | — |
| 07:17:23 | 62 R2 draft | large_changes the picture jumps inside a shot, frames 567. See gia review 62 --frames 566,567 --sheet --movie … | 102 | 59 / 29 / 14 | 0 / 0 | — |
| 07:20:36 | 58 R2 full copy | pass, replaced, next started 6.4 min later | 183 | 7 / 78 / 99 | 109 / 0 | 59 copy |
| 07:23:52 | 62 R2 draft | pass | 154 | 100 / 27 / 27 | 154 / 0 | 59 copy, 60 draft |
| 07:25:57 | 60 R2 draft | pass | 164 after 2 queued | 105 / 26 / 32 | 62 / 0 | 58 draft, 62 draft |
| 07:28:07 | 58 R2 draft | pass | 117 | 76 / 24 / 17 | 36 / 0 | 60 draft |
| 07:30:06 | 58 R2 full copy | pass, replaced, next started 19.6 min later | 138 | 8 / 66 / 64 | 102 / 0 | 62 draft |
| 07:30:42 | 62 R2 draft | pass | 134 | 93 / 27 / 13 | 102 / 0 | 58 copy |
| 07:36:34 | 60 R2 draft | pass | 98 | 68 / 23 / 7 | 0 / 0 | — |
| 07:44:04 | 62 R2 full copy | pass, handed over 20.4 min later | 220 | 83 / 80 / 56 | 0 / 0 | — |
| 07:49:20 | 58 R2 draft | pass | 160 | 103 / 32 / 25 | 0 / 0 | — |
| 07:52:02 | 58 R2 full copy | pass, handed over 4.6 min later | 136 | 9 / 70 / 57 | 0 / 0 | — |
| 07:56:02 | 60 R2 full copy | neither: check visible jaw and mouth pixels | 255 | 120 / 92 / 43 | 0 / 0 | — |
| 08:53:54 | 63 R3 draft | stopped | 4 after 93 queued | no movie | 4 / 0 | 58 copy |
| 08:57:55 | 63 R3 draft | stopped | 0 after 327 queued | no movie | 0 / 0 | 60 copy, 62 copy |
| 09:06:41 | 63 R3 draft | pass | 308 after 60 queued | 200 / 45 / 62 | 308 / 0 | 57 copy, 62 copy, 64 draft |
| 09:06:56 | 64 R3 draft | stopped | 0 after 40 queued | no movie | 0 / 0 | 60 copy, 62 copy |
| 09:11:04 | 64 R3 draft | stopped | 0 after 93 queued | no movie | 0 / 0 | 57 copy, 63 draft |
| 09:14:13 | 64 R3 draft | who: mouth in who visible for 7 frames, need 8 | 2 after 355 queued | no movie | 0 / 0 | 59 copy |
| 09:16:42 | 63 R3 full copy | frame 1282: K looks past gone, sightline error 10.14 degrees, limit 8 | 90 after 117 queued | no movie | 90 / 0 | 59 copy |
| 09:20:35 | 64 R3 draft | pass | 116 | 71 / 20 / 26 | 99 / 0 | 63 copy |
| 09:20:52 | 63 R3 full copy | yes: check visible jaw and mouth pixels | 205 | 101 / 49 / 55 | 179 / 0 | 64 draft, 65 draft |
| 09:22:22 | 65 R1 draft | clearance frames 0-1704 A costume: boundary sizes [[42], []], expected [[42], [42, 42]], in 7 stretches | 80 after 9 queued | no movie | 80 / 0 | 63 copy |
| 09:26:00 | 65 R1 draft | large_changes the picture jumps inside a shot, frames 342 to 352, 1698. See gia review 65 --frames 341,342,343,344,345,346,347 --sheet --movie … | 83 | 54 / 16 / 12 | 5 / 0 | 64 copy |
| 09:27:17 | 64 R3 full copy | pass, replaced, next started 10.2 min later | 167 | 60 / 50 / 57 | 123 / 0 | 65 draft, 66 draft |
| 09:28:06 | 66 R1 draft | large_changes the picture jumps inside a shot, frames 137 to 148, 1332 to 1336, 1381 to 1385. See gia review 66 --frames 136,137,138,139,140,141,142 … | 120 | 87 / 23 / 11 | 120 / 0 | 63 copy, 64 copy |
| 09:28:16 | 63 R3 full copy | pass, replaced, next started 7.1 min later | 234 after 108 queued | 116 / 63 / 54 | 139 / 0 | 65 draft, 66 draft |
| 09:31:12 | 65 R1 draft | pass | 137 | 85 / 31 / 21 | 137 / 0 | 63 copy |
| 09:34:34 | 66 R1 draft | pass | 92 | 57 / 13 / 22 | 87 / 0 | 65 copy |
| 09:34:39 | 65 R1 full copy | pass, handed over 2.6 min later | 243 | 94 / 52 / 97 | 204 / 0 | 66 draft, 66 copy |
| 09:36:45 | 66 R1 full copy | pass, replaced, next started 4.9 min later | 132 | 19 / 53 / 60 | 117 / 0 | 65 copy |
| 09:40:16 | 64 R3 full copy | pass, handed over 3.4 min later | 209 | 49 / 60 / 100 | 161 / 0 | 63 copy |
| 09:41:04 | 63 R3 full copy | pass, handed over 2.8 min later | 227 | 116 / 46 / 65 | 219 / 0 | 64 copy, 66 copy |
| 09:43:53 | 66 R1 full copy | pass, replaced, next started 2.9 min later | 188 | 77 / 44 / 66 | 58 / 0 | 63 copy |
| 09:49:57 | 66 R1 full copy | pass, handed over 2.7 min later | 112 | 40 / 34 / 38 | 0 / 0 | — |
| 09:58:14 | 59 R3 draft | large_changes play: the picture jumps inside the shot, frames 326 to 326. See gia direct 59 rehearse play --motion | 7 | no movie | 0 / 0 | — |
| 09:58:58 | 59 R3 draft | pass | 95 | 65 / 15 / 15 | 0 / 0 | — |
| 10:05:05 | 59 R3 draft | pass | 92 | 63 / 13 / 15 | 0 / 0 | — |
| 10:07:56 | 59 R3 draft | pass | 241 | 131 / 53 / 57 | 0 / 0 | — |
| 10:12:17 | 59 R3 full copy | pass, replaced, next started 8.0 min later | 222 | 33 / 107 / 82 | 0 / 0 | — |
| 10:22:33 | 59 R3 draft | pass | 71 | 49 / 13 / 8 | 0 / 0 | — |
| 10:23:58 | 59 R3 full copy | pass, handed over 2.1 min later | 88 | 5 / 42 / 42 | 0 / 0 | — |
| 10:47:33 | 64 R4 draft | who: mouth in who visible for 7 frames, need 8 | 20 | no movie | 0 / 0 | — |
| 10:48:22 | 61 R4 draft | pass | 518 | 398 / 74 / 47 | 418 / 0 | 63 draft |
| 10:50:02 | 63 R4 draft | pass | 529 | 416 / 52 / 62 | 529 / 0 | 61 draft, 64 draft |
| 10:50:33 | 66 R2 draft | pass | 143 after 575 queued | 93 / 24 / 25 | 142 / 0 | 62 draft, 63 copy, 64 draft |
| 10:50:59 | 64 R4 draft | pass | 221 after 360 queued | 157 / 17 / 46 | 221 / 0 | 63 draft, 65 draft, 66 draft |
| 10:57:31 | 65 R3 draft | clearance frames 463-583 M shoes and floor: sole 4.0 mm below the floor, worst at 464, in 4 stretches | 76 after 80 queued | no movie | 76 / 0 | 64 draft |
| 10:59:07 | 62 R4 draft | large_changes network: the picture jumps inside the shot, frames 913 to 913. See gia direct 62 rehearse network --motion | 26 after 95 queued | no movie | 26 / 0 | 66 draft |
| 11:00:46 | 63 R4 full copy | pass, replaced, next started 6.9 min later | 285 after 22 queued | 113 / 64 / 108 | 285 / 0 | 61 copy, 66 draft |
| 11:00:51 | 61 R4 full copy | pass, replaced, next started 4.8 min later | 299 after 100 queued | 123 / 75 / 102 | 299 / 0 | 63 copy, 64 copy |
| 11:01:32 | 65 R3 draft | pass | 195 after 563 queued | 132 / 18 / 45 | 194 / 0 | 61 copy, 66 copy |
| 11:02:16 | 64 R5 full copy | pass, replaced, next started 11.6 min later | 144 after 218 queued | 6 / 61 / 77 | 144 / 0 | 61 copy, 62 draft |
| 11:02:26 | 62 R4 draft | pass | 205 after 304 queued | 122 / 44 / 39 | 205 / 0 | 64 copy, 66 copy |
| 11:08:06 | 66 R2 full copy | pass, replaced, next started 6.1 min later | 237 after 11 queued | 91 / 53 / 93 | 237 / 0 | 62 draft, 65 draft |
| 11:12:16 | 61 R4 full copy | pass, handed over 3.4 min later | 223 | 99 / 72 / 52 | 223 / 0 | 62 copy, 65 draft |
| 11:12:42 | 62 R4 full copy | pass, replaced, next started 8.8 min later | 264 after 88 queued | 109 / 86 / 69 | 264 / 0 | 61 copy, 63 copy |
| 11:12:50 | 63 R4 full copy | pass, replaced, next started 5.5 min later | 326 after 190 queued | 156 / 71 / 98 | 326 / 0 | 62 copy, 65 copy, 66 copy |
| 11:18:21 | 66 R2 full copy | clearance frame 1223: G.L and G's head overlap 5.7 mm, 48 edge crossings, deepest at (0.438, 1.044, -0.071), over the 4.0 mm allowed | 108 after 13 queued | no movie | 108 / 0 | 63 copy |
| 11:19:56 | 64 R5 full copy | pass, handed over 6.3 min later | 269 after 90 queued | 94 / 97 / 78 | 269 / 0 | 65 copy |
| 11:19:56 | 65 R3 full copy | pass, replaced, next started 4.9 min later | 341 after 26 queued | 146 / 98 / 97 | 341 / 0 | 63 copy, 64 copy, 66 copy |
| 11:21:14 | 66 R2 full copy | pass, replaced, next started 6.8 min later | 178 after 280 queued | 62 / 47 / 69 | 126 / 0 | 63 copy, 65 copy |
| 11:26:56 | 63 R4 full copy | pass, handed over 4.0 min later | 248 | 104 / 58 / 87 | 248 / 0 | 62 copy, 66 copy |
| 11:27:23 | 62 R4 full copy | pass, handed over 3.7 min later | 290 after 88 queued | 132 / 86 / 71 | 290 / 0 | 63 copy, 65 copy |
| 11:30:59 | 65 R3 full copy | pass, handed over 5.9 min later | 267 after 4 queued | 160 / 53 / 54 | 159 / 0 | 62 copy |
| 11:35:41 | 66 R2 full copy | pass, handed over 2.2 min later | 134 | 41 / 44 / 49 | 0 / 0 | — |

**First voice jobs.**

| First voice job | Asked for | Queued, s | Seconds | Speech recorded, s | Seconds per second of speech | Recording at the same time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Part 57 | 22:09:51 | 0 | 141 | 181.2 | 0.8 | — |
| Part 58 | 04:43:53 | 241 | 199 | 195.6 | 1.0 | — |
| Part 59 | 04:39:45 | 0 | 302 | 169.3 | 1.8 | — |
| Part 60 | 04:58:25 | 0 | 164 | 173.7 | 0.9 | — |
| Part 61 | 04:42:41 | 126 | 187 | 198.4 | 0.9 | — |
| Part 62 | 05:00:36 | 33 | 157 | 206.4 | 0.8 | — |
| Part 63 | 07:18:29 | 0 | 331 | 175.0 | 1.9 | — |
| Part 64 | 07:45:21 | 0 | 486 | 201.9 | 2.4 | — |
| Part 65 | 09:01:49 | 0 | 40 | 4.0 | 10.1 | — |
| Part 66 | 09:12:03 | 0 | 467 | 81.5 | 5.7 | — |

**Thinking before each call.**

| Before each call, calls · minutes | Part 57 | Part 58 | Part 59 | Part 60 | Part 61 | Part 62 | Part 63 | Part 64 | Part 65 | Part 66 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Under 10 s | 706 · 21.3 | 538 · 19.6 | 745 · 36.0 | 651 · 16.6 | 682 · 32.3 | 803 · 38.2 | 718 · 49.3 | 487 · 41.8 | 309 · 32.4 | 402 · 41.6 |
| 10 to 30 s | 131 · 38.0 | 71 · 20.5 | 73 · 21.4 | 62 · 17.0 | 95 · 26.4 | 124 · 34.4 | 86 · 20.9 | 99 · 22.8 | 72 · 17.8 | 66 · 16.3 |
| 30 to 60 s | 22 · 14.9 | 35 · 23.3 | 28 · 19.1 | 23 · 16.7 | 29 · 19.5 | 29 · 21.9 | 22 · 16.0 | 17 · 10.7 | 11 · 7.6 | 13 · 8.8 |
| 1 to 3 min | 16 · 27.3 | 16 · 25.9 | 19 · 33.6 | 24 · 39.8 | 17 · 25.3 | 18 · 30.2 | 14 · 23.4 | 8 · 12.3 | 5 · 5.9 | 4 · 5.1 |
| Over 3 min | 0 | 0 | 0 | 0 | 0 | 2 · 11.5 | 1 · 4.1 | 0 | 0 | 0 |
| Median, s | 1.7 | 2.1 | 3.5 | 0 | 3.2 | 3.8 | 5.4 | 6.5 | 6.8 | 6.5 |
| Median before short answers with 0 / 1 / 2 / 3+ jobs of the batch running, s | 1.7 / — / — / — | 1.7 / 1.5 / — / — | 3.7 / 5.4 / 4.4 / — | 1.3 / — / 1.6 / — | 2.6 / 4.4 / 5.9 / 6.5 | 3.6 / 4.8 / 5.6 / 5.9 | 5.1 / 5.2 / 5.4 / 6.2 | 5.4 / 5.4 / 6.0 / 6.7 | 4.0 / 5.3 / 5.5 / 6.1 | 4.6 / 5.1 / 5.4 / 6.2 |

## Top token sinks, with evidence

1. **Carrying files, guides and code along, 51% to 66% of what filled every conversation.** (Measured) A film-making chat reads DIRECTING.md (13,500 words), the contract, the brief and earlier films' code in its first steps and then carries them through every later step. Reads in the first 20 steps alone were carried for 7M to 79M token-steps a film. Each restart after a cut-off chat read them again: the first step after a pause cost 6,891 fresh tokens at the mean against 467 in Parts 42 to 46.
2. **Opus's output, 565k to 675k tokens a film.** (Measured) Parts 57 to 62 wrote five to six times the output of Parts 65 and 66, and 315k to 368k of it was reasoning. Output is the dear part of the fixed rate, so it is most of the gap between $53 to $65 for an all-Opus film and $15 to $19 for an Astra-made one, writing and planning included.
3. **The salvage round, 243M input, 29% of the batch.** (Measured) The twelve salvage chats carried 4M to 36M each.
4. **Looks at running jobs in the Astra chats, 85.7M input after 622 looks.** (Measured) Part 63 spent 22% of its input this way and Part 66 26%, against 0% to 2% for Parts 57, 58 and 60. In 180 of the looks the answer was already there. This is still better than Parts 42 to 46, where 197 looks found the job still running against 70 now.

| What each step was answering, input | Part 57 | Part 58 | Part 59 | Part 60 | Part 61 | Part 62 | Part 63 | Part 64 | Part 65 | Part 66 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A look at a running command, nothing else | 1.30M · 1% | 1.42M · 2% | 10.92M · 11% | 267,543 · 0% | 5.77M · 6% | 8.66M · 8% | 20.92M · 22% | 9.44M · 13% | 9.63M · 18% | 17.37M · 26% |
| A file read | 27.14M · 27% | 26.97M · 32% | 26.60M · 26% | 17.70M · 23% | 24.97M · 26% | 27.56M · 27% | 29.41M · 31% | 23.49M · 33% | 12.98M · 24% | 17.24M · 26% |
| The answer of a GIA command | 37.76M · 37% | 33.63M · 40% | 38.19M · 37% | 30.06M · 40% | 30.50M · 32% | 32.59M · 32% | 18.60M · 20% | 17.91M · 25% | 14.84M · 27% | 18.03M · 27% |
| A check of the agent's own | 8.50M · 8% | 3.12M · 4% | 4.08M · 4% | 4.88M · 6% | 10.50M · 11% | 11.07M · 11% | 3.31M · 4% | 4.84M · 7% | 4.52M · 8% | 890,625 · 1% |
| Frames viewed | 20.77M · 21% | 17.41M · 21% | 19.64M · 19% | 17.16M · 23% | 19.84M · 21% | 18.17M · 18% | 14.01M · 15% | 12.16M · 17% | 8.56M · 16% | 10.15M · 15% |
| A listening answer | 1.44M · 1% | 1.40M · 2% | 2.67M · 3% | 1.10M · 1% | 2.11M · 2% | 1.25M · 1% | 2.71M · 3% | 2.06M · 3% | 2.35M · 4% | 2.23M · 3% |
| An edit, your message or a fresh summary | 4.07M · 4% | 85,765 · 0% | 1.50M · 1% | 4.47M · 6% | 2.05M · 2% | 2.95M · 3% | 4.83M · 5% | 1.67M · 2% | 1.59M · 3% | 700,029 · 1% |

| What filled the conversation, tokens × steps that carried them | Part 57 | Part 58 | Part 59 | Part 60 | Part 61 | Part 62 | Part 63 | Part 64 | Part 65 | Part 66 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| File reads, guides and code | 134.15M · 57% | 89.42M · 59% | 78.77M · 54% | 96.16M · 60% | 67.27M · 51% | 105.17M · 64% | 69.20M · 66% | 31.57M · 51% | 22.18M · 53% | 25.42M · 51% |
| Pictures and what came with them | 35.77M · 15% | 23.86M · 16% | 23.35M · 16% | 26.79M · 17% | 31.92M · 24% | 21.35M · 13% | 17.10M · 16% | 14.07M · 23% | 8.83M · 21% | 11.06M · 22% |
| Output of the agent's own checks | 8.86M · 4% | 1.88M · 1% | 1.24M · 1% | 2.00M · 1% | 2.31M · 2% | 3.82M · 2% | 678,742 · 1% | 885,053 · 1% | 809,557 · 2% | 431,582 · 1% |
| Output of GIA commands | 48.22M · 20% | 34.70M · 23% | 38.70M · 27% | 31.51M · 20% | 28.27M · 21% | 31.94M · 19% | 14.18M · 14% | 13.09M · 21% | 8.39M · 20% | 8.76M · 18% |
| Output of looks at running commands | 670,695 · 0% | 683,479 · 0% | 1.46M · 1% | 54,560 · 0% | 1.22M · 1% | 1.59M · 1% | 1.79M · 2% | 1.49M · 2% | 645,082 · 2% | 3.38M · 7% |
| Listening, edits, other | 9.18M · 4% | 276,044 · 0% | 1.56M · 1% | 2.73M · 2% | 1.01M · 1% | 954,187 · 1% | 1.15M · 1% | 221,221 · 0% | 711,188 · 2% | 558,923 · 1% |
| **All carried** | **236.86M** | **150.82M** | **145.08M** | **159.23M** | **132.00M** | **164.82M** | **104.10M** | **61.33M** | **41.57M** | **49.61M** |
| Of it, reads in the first 20 steps | 78.54M | 33.77M | 24.71M | 29.66M | 23.58M | 27.03M | 22.77M | 7.17M | 9.13M | 8.41M |
| Tokens added once / per active minute | 1.30M / 7,643 | 1.18M / 6,434 | 1.32M / 7,702 | 1.33M / 8,103 | 1.27M / 7,104 | 1.69M / 7,781 | 1.55M / 8,852 | 1.33M / 10,153 | 515,504 / 4,894 | 597,572 / 5,522 |
| Context when the first voice job began / ended | 324k / 44k | 280k / 44k | 275k / 322k | 199k / 217k | 209k / 311k | 38k / 53k | 115k / 217k | 292k / 152k | 52k / 63k | 49k / 108k |
| Context when the first draft began / ended | 291k / 291k | 320k / 320k | 226k / 229k | — | 315k / 315k | — | — | — | 170k / 176k | 153k / 164k |
| First step after each pause, input / uncached | 22k / 12.9k | 21k / 9.9k | 21k / 9.8k, 14k / 3.9k | 21k / 9.8k | 21k / 9.9k, 13k / 3.7k, 14k / 3.9k | 21k / 9.9k, 13k / 3.6k, 13k / 3.7k | 21k / 9.7k, 12k / 2.4k, 13k / 3.8k | 21k / 9.9k, 12k / 2.4k, 13k / 3.7k, 14k / 3.8k | 14k / 3.8k, 14k / 3.9k | 14k / 3.9k |

| Pure looks · input of the step after them | Part 57 | Part 58 | Part 59 | Part 60 | Part 61 | Part 62 | Part 63 | Part 64 | Part 65 | Part 66 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| The command was still running | 0 · 0 | 0 · 0 | 0 · 0 | 0 · 0 | 0 · 0 | 0 · 0 | 49 · 6.18M | 11 · 1.50M | 9 · 938,687 | 1 · 16,220 |
| Its answer had already been there | 3 · 428,841 | 4 · 784,062 | 19 · 2.59M | 2 · 438,481 | 13 · 1.57M | 24 · 3.46M | 45 · 6.33M | 17 · 2.42M | 16 · 2.18M | 37 · 5.18M |
| The look waited until the answer came | 6 · 1.69M | 6 · 1.56M | 50 · 8.44M | 0 · 0 | 37 · 4.86M | 44 · 5.61M | 63 · 8.82M | 41 · 5.67M | 42 · 6.52M | 83 · 12.17M |
| **All pure looks** | **9 · 1.30M** | **10 · 1.42M** | **69 · 10.92M** | **2 · 267,543** | **50 · 5.77M** | **68 · 8.66M** | **157 · 20.92M** | **69 · 9.44M** | **67 · 9.63M** | **121 · 17.37M** |
| Of them, back within 5 s with the job still running | 0 | 0 | 0 | 0 | 0 | 0 | 17 | 4 | 1 | 1 |
| Work that also looked | 10 | 11 | 72 | 11 | 58 | 88 | 108 | 143 | 147 | 123 |

## The virtual film crew

GIA should let an agent direct, and take the technical filmmaking off its hands. Custom code is no fault in itself. A new place, prop or joke may well need some, and less code never makes up for a weaker film.

**What the engine took over.** (Measured) Eight films said 475 looks, feelings, expressions, nods, blinks, hand moves, placings and walks as cues, 87% of them pinned to a named moment, where films before Part 26 programmed each one. All 35 actors were placed by the engine and given idle life. 350 of 355 shots used a fixed camera or a built-in move, and only 5 needed camera code. Nine films played the owner's song through the ready-made car radio, five took their extra characters from the guest kit, eight used the ready-made pistol with its flash, and the sound kit supplied cloth, paper, clicks, latches, knocks, traffic and room tone. Every card names what is worth copying from the film.

**What the agents still built by hand.** (Measured, purposes estimated by the tool) 16,179 counted lines, 1,618 a film against 616 in Parts 42 to 46. The largest share is creative and belongs to the films: scenery and props for ten new places (358 to 1,174 lines a film), each film's staging of the two bodies (256 to 545), its sound cue sheet and its own light where the place asked for one. The technical part that came back film after film is small in lines and is marked *missing from the engine* below: the gun moment, the timing helpers, and a radio that stops and returns. The films also wrote 101 to 376 lines of their own checks each.

**Two different ways of working.** (Measured) The Opus-made films wrote 1,323 to 2,209 lines and pinned almost everything to named moments, 179 to 314 references a film. The Astra-made Parts 64, 65 and 66 wrote 1,028 to 1,181 lines but used 17 to 51 named-moment references, no shot that starts at a named moment and at most 30 cues. They place things by frame number. That is quicker to write and it has to be moved by hand whenever a line changes length, which every salvage did. (Not established: what it cost in this batch. The salvage rounds of 64 to 66 were no longer than those of 61 to 63.)

**In the same batch a prop was built twice.** (Measured) Reading glasses were built in Part 59 and again in Part 65, because films of one batch cannot see each other's cards.

**Said in cues.** Counted from each film's saved cues and voices.

| Said in cues | Part 57 | Part 58 | Part 59 | Part 60 | Part 61 | Part 62 | Part 63 | Part 64 | Part 65 | Part 66 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shots / starting at a named moment | 24 / 23 | 30 / 29 | 41 / 40 | 27 / 26 | 27 / 26 | 32 / 31 | 32 / 31 | 38 / 0 | 49 / 0 | 55 / 0 |
| Cameras fixed / built-in move / own code | 23 / 1 / 0 | 24 / 4 / 2 | 36 / 5 / 0 | 25 / 2 / 0 | 25 / 2 / 0 | 28 / 3 / 1 | 31 / 1 / 0 | 32 / 5 / 1 | 44 / 5 / 0 | 52 / 2 / 1 |
| Cues / at a named moment | 69 / 65 | 68 / 61 | 124 / 120 | 0 / 0 | 77 / 74 | 57 / 53 | 44 / 41 | 30 / 0 | 0 / 0 | 6 / 0 |
| Kinds of cue | look 30, feel 19, expression 6, nod 4, blink 4, glance 3, phrase 2, turn 1 | look 34, feel 12, place 9, expression 7, blink 4, nod 1, glance 1 | look 45, place 34, feel 30, blink 6, nod 5, walk 3, turn 1 | — | look 54, feel 9, place 7, expression 2, nod 2, blink 2, lean 1 | look 39, feel 7, hand 4, nod 2, expression 2, blink 1, glance 1, settle 1 | look 30, place 4, expression 3, walk 2, nod 2, feel 2, blink 1 | feel 16, place 9, blink 3, walk 2 | — | place 6 |
| Cues with settings of their own | 67 | 55 | 97 | 0 | 54 | 55 | 34 | 28 | 0 | 6 |
| Actors / placed by the engine / with idle life | 2 / 2 / 2 | 5 / 5 / 5 | 2 / 2 / 2 | 4 / 4 / 4 | 2 / 2 / 2 | 3 / 3 / 3 | 5 / 5 / 5 | 3 / 3 / 3 | 7 / 7 / 7 | 2 / 2 / 2 |
| Named moments, marks, surfaces, props | moments 3 | — | moments 17 | moments 3 | moments 6 | moments 9, marks 10, props 1 | moments 12, marks 5 | moments 9 | moments 3 | moments 7 |
| Lines / takes tried | 25 / 106 | 26 / 108 | 27 / 88 | 24 / 98 | 20 / 80 | 18 / 86 | 28 / 126 | 30 / 128 | 28 / 71 | 27 / 70 |
| Engine and kit modules its code uses | audio, drawing | audio, drawing, guest, lights | audio, drawing, street | audio, drawing, guest, street | audio, drawing | audio, drawing, guest | audio, drawing, guest | audio, drawing, guest | drawing | audio, drawing |

**Left to the film.** Counted lines in the functions through which the engine lets a film do more than it does by itself.

| Counted lines in the engine's hooks | Part 57 | Part 58 | Part 59 | Part 60 | Part 61 | Part 62 | Part 63 | Part 64 | Part 65 | Part 66 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Movement and pose | 32 (base, pose) | 34 (pose, base) | 40 (base, pose) | 114 (pose, base) | 26 (base, pose) | 24 (pose, base) | 33 (base, pose) | 93 (base, pose) | 60 (pose, base) | 111 (base, pose) |
| Contact and things in hands | 19 (details) | 16 (floor, details) | 35 (floor, details) | 18 (floor, details) | 50 (details, crossings, floor) | 33 (crossings, details) | 19 (details, floor) | 27 (details, floor) | 62 (floor, details) | 59 (details, floor, crossings) |
| Costume and cast | 0 | 139 (cast, dress, paint) | 0 | 30 (paint, cast, dress) | 0 | 17 (paint, cast, dress, fit) | 14 (cast, dress) | 30 (cast, dress) | 31 (dress) | 0 |
| Camera | 0 | 9 (camera) | 4 (camera) | 0 | 0 | 3 (camera) | 0 | 4 (camera) | 0 | 4 (camera) |
| Stage, light and drawing | 0 | 0 | 0 | 0 | 0 | 57 (draw) | 0 | 0 | 57 (stage, draw) | 34 (draw) |
| Sound | 121 (process, levels, reflection, design) | 153 (process, levels, reflection, design) | 226 (process, levels, reflection, design) | 135 (levels, process, reflection, design) | 117 (process, levels, reflection, design) | 156 (process, levels, reflection, design) | 122 (process, levels, reflection, design) | 62 (levels, process, reflection, design) | 75 (levels, design) | 96 (levels, reflection, design) |
| Own checks | 31 (check, check_stems) | 8 (check_stems) | 24 (check, check_stems) | 26 (landmarks, check) | 32 (check, check_stems) | 53 (check, check_stems) | 0 | 0 | 0 | 0 |

**Own code.** Lines and copies are counted. The split by purpose is an estimate. On the old films it agreed with hand labels on 95% of lines.

| Own code, counted lines | Part 57 | Part 58 | Part 59 | Part 60 | Part 61 | Part 62 | Part 63 | Part 64 | Part 65 | Part 66 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Files / physical lines | 7 / 1,564 | 10 / 2,569 | 10 / 2,284 | 13 / 2,562 | 7 / 1,759 | 11 / 1,989 | 9 / 2,144 | 11 / 1,044 | 12 / 1,237 | 14 / 1,111 |
| **Counted lines, Lua or Python + shader files** | **1314 + 9** | **1969 + 209** | **1939 + 42** | **2114 + 95** | **1439 + 92** | **1637 + 113** | **1721 + 179** | **935 + 93** | **1145 + 36** | **1061 + 37** |
| Of them, also in an earlier film | 6 (Part 56) | 23 (Part 57) | 77 (Part 56, Part 57, Part 58) | 15 (Part 58, Part 59) | 33 (Part 31, Part 59, Part 60) | 16 (Part 59, Part 61) | 21 (Part 61, Part 62) | 5 (Part 63) | 6 (Part 53) | 0 |
| Estimate: scenery and props | 379 | 1023 | 708, 703 new | 1174 | 621 | 737 | 957 | 358 | 559, 553 new | 474 |
| Estimate: costume and cast | 0 | 14, 10 new | 27 | 0 | 15 | 8 | 15 | 0 | 0 | 0 |
| Estimate: light and shaders | 9 | 209 | 42 | 95 | 92 | 113 | 179, 172 new | 93, 88 new | 36 | 37 |
| Estimate: movement | 406 | 538, 526 new | 545, 530 new | 487, 472 new | 382, 362 new | 256 | 481, 467 new | 302 | 317 | 310 |
| Estimate: acting | 0 | 0 | 0 | 7 | 4 | 0 | 0 | 0 | 0 | 4 |
| Estimate: handling | 0 | 0 | 0 | 66 | 0 | 8 | 0 | 12 | 0 | 0 |
| Estimate: camera | 0 | 9 | 15 | 0 | 0 | 3 | 16 | 4 | 0 | 4 |
| Estimate: sound | 193 | 219, 212 new | 236, 231 new | 142 | 160, 155 new | 193 | 127 | 75 | 79 | 100 |
| Estimate: stage setup | 33 | 41 | 32 | 40 | 29 | 111 | 24 | 14 | 73 | 48 |
| Estimate: checks | 303, 297 new | 125 | 376, 324 new | 199 | 228, 220 new | 321, 305 new | 101 | 170 | 118 | 121 |

**Writing code.** Counted by the rule used since Part 26. These calls also contain planning, looking and testing, so their share is what programming touched, not what it cost.

| Writing code | Part 57 | Part 58 | Part 59 | Part 60 | Part 61 | Part 62 | Part 63 | Part 64 | Part 65 | Part 66 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Calls that changed film code + other calls with Python | 63 + 90 | 4 + 77 | 11 + 59 | 100 + 38 | 15 + 94 | 92 + 73 | 85 + 42 | 6 + 55 | 43 + 27 | 7 + 36 |
| **Their output tokens, share of all output** | **403,138 · 60%** | **308,303 · 51%** | **255,937 · 43%** | **759,390 · 126%** | **318,398 · 56%** | **751,008 · 112%** | **439,785 · 117%** | **63,116 · 35%** | **53,583 · 53%** | **41,418 · 37%** |
| In round one | 207,427 of 484,955 | 218,893 of 347,540 | 203,338 of 373,238 | 644,987 of 314,253 | 182,718 of 306,731 | 595,970 of 292,854 | 402,210 of 273,284 | 18,878 of 64,444 | 30,529 of 49,453 | 25,699 of 57,418 |
| Minutes before those calls | 33.7 | 30.2 | 29.1 | 30.1 | 39.7 | 35.5 | 23.6 | 19.7 | 22.9 | 16.9 |
| Calls that changed only the script, cues or voices, output | 49 · 147,713 | 2 · 16,458 | 2 · 18,916 | 28 · 162,543 | 6 · 18,441 | 8 · 28,233 | 17 · 100,766 | 8 · 21,807 | 5 · 1,856 | 0 · 0 |

**Helpers more than one film wrote for itself,** since Part 26. Small ones count as the same when they wrap the same calls, whatever a film named them. Verdicts are *missing from the engine*, *in the engine but hard to find*, *in the engine and needlessly rebuilt*, or *right to be the film's own*.

| Helper | Films | Lines in all | What makes them the same | Engine function of that name | Verdict |
| --- | ---: | ---: | --- | --- | --- |
| `foley`, `fx`, `lay`, `place`, `put` | 27, 39, 49, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66 | 26 | `s.add` | `acting.place`, `audio.fx`, `footwork.place`, `pistol_aim.place`, `street.place`, `street_life.place`, `subtitles.place` | *Right to be the film's own.* Two-line shorthand for one engine call, `s.add`. |
| `at` | 26, 28, 40, 57, 58, 59, 60, 61, 62, 63 | 36 | same name | `directions.at`, `drawing.at` | *In the engine but hard to find.* `when(name)` already gives the frame. The films wrap it in a cache and copy the wrapper from the film before. |
| `moving` | 46, 55, 57, 58, 59, 60, 61, 64, 66 | 214 | same name | `drawing.moving`, `screening.moving` | *Right to be the film's own.* It is the engine's own hook for whatever moves in this film's place. |
| `ML`, `aside`, `carry`, `coat_arm`, `folded`, `handOver`, `last`, `only`, `raised`, `reading`, `trigger`, `vault` | 57, 58, 59, 60, 61, 62, 63, 65 | 62 | `d.spec` | `mesh_checks.raised` | *Right to be the film's own.* One-off hand and arm poses of a few lines each. `trigger` belongs to the gun moment below. |
| `pistol` | 40, 44, 57, 59, 61, 63, 65, 66 | 145 | same name | `drawing.pistol` | *Missing from the engine.* The prop and its flash are ready. Drawing it from the holster, aiming, the kick and putting it away were programmed in 6 films of this batch. |
| `BR`, `barrel`, `clasp`, `holding`, `jar`, `laid`, `looking`, `message`, `nib`, `on_hood`, `peel`, `pillow`, `pinch`, `probe`, `writing` | 57, 59, 60, 61, 62, 63, 66 | 69 | `d.touching` | `gate.probe`, `measure.probe` | *Right to be the film's own.* Each names where a hand touches this film's own prop. |
| `cloth`, `effect`, `fx`, `stiffen` | 57, 58, 59, 61, 62, 65, 66 | 14 | `s.fx` | `audio.effect`, `audio.fx`, `sound.cloth`, `street_life.cloth` | *Right to be the film's own.* Two-line shorthand for one engine call, `s.fx`. |
| `during` | 57, 58, 59, 60, 61, 63 | 18 | same name | — | *Missing from the engine.* The same 3 lines, true between two named moments, copied through 6 films. |
| `go` | 57, 58, 59, 60, 61, 63 | 24 | same name | — | *Missing from the engine.* The same 4 lines, an eased move counted from a named moment, copied through 6 films. `maths.ease` is half of it. |
| `car`, `clear`, `near`, `past`, `stiff` | 57, 59, 60, 63, 64 | 29 | `math.max` | `acting.near`, `drawing.car`, `sound.near`, `street.car` | *Right to be the film's own.* Different small formulas that share only a clamp. |
| `gus` | 26, 29, 41, 58, 65 | 106 | same name | — | *Right to be the film's own.* The film's staging of Gus's body. |
| `holster` | 56, 57, 59, 61, 63 | 6 | same name | — | *Missing from the engine.* Part of the gun moment, see `pistol`. |
| `marv` | 26, 29, 41, 58, 65 | 109 | same name | — | *Right to be the film's own.* The film's staging of Marv's body. |
| `metal`, `ring`, `strike`, `tok`, `wood` | 57, 58, 59, 62, 66 | 33 | `a.air, a.clock, a.exp, a.sin` | `wardrobe.ring` | *In the engine but hard to find.* The sound kit has `knock`, and 4 films used it. These 5 films made strikes on wood or metal from sine waves by hand, some for a material the kit lacks. |
| `radio` | 37, 41, 43, 52, 57 | 96 | same name | `audio.radio` | *Missing from the engine.* Part 57 needed the song to cut out and come back 4 times and keep its place. The ready-made radio stops once. The other 9 films used the ready-made one. |
| `values` | 56, 59, 61, 63, 64 | 82 | same name | — | *Right to be the film's own.* The numbers each film feeds to its own light. |

**The largest new pieces that are not scenery.** Same verdicts.

| Piece | New lines | Where | Estimated purpose | Verdict |
| --- | ---: | --- | --- | --- |
| `design` | 1105 | Part 57 [106](../films/57/sound.lua#L106) · Part 58 [137](../films/58/sound.lua#L108) · Part 59 [209](../films/59/sound.lua#L37) · Part 60 [118](../films/60/sound.lua#L31) · Part 61 [85](../films/61/sound.lua#L90) · Part 62 [139](../films/62/sound.lua#L70) · Part 63 [105](../films/63/sound.lua#L28) · Part 64 [46](../films/64/sound.lua#L30) · Part 65 [72](../films/65/sound.lua#L8) · Part 66 [88](../films/66/sound.lua#L12) | sound | *Right to be the film's own* as a cue sheet of which sound plays when. One part is *missing from the engine*: the gunshot, cut from the same recording by hand in 9 films. Horns, wind and a siren were also made by hand, once each. |
| `base` | 320 | Part 57 [3](../films/57/blocking.lua#L76) · Part 57 [19](../films/57/blocking.lua#L462) · Part 58 [21](../films/58/blocking.lua#L543) · Part 59 [17](../films/59/blocking.lua#L492) · Part 60 [89](../films/60/blocking.lua#L219) · Part 61 [17](../films/61/blocking.lua#L458) · Part 62 [5](../films/62/blocking.lua#L201) · Part 63 [20](../films/63/blocking.lua#L498) · Part 64 [50](../films/64/blocking.lua#L10) · Part 64 [12](../films/64/curb.lua#L86) · Part 65 [18](../films/65/scene.lua#L119) · Part 66 [49](../films/66/acting66.lua#L9) | movement | *Right to be the film's own.* Where the bodies stand and sit in this film's place. |
| `light.glsl` | 260 | Part 63 [172](../films/63/light.glsl#L1) · Part 64 [88](../films/64/light.glsl#L1) | light and shaders | *Right to be the film's own.* A sunrise with headlight flare in Part 63 and a searchlight in Part 64. Part 63's card offers the flare for copying. |
| `pose` | 247 | Part 57 [10](../films/57/blocking.lua#L438) · Part 58 [7](../films/58/blocking.lua#L530) · Part 58 [3](../films/58/clerk.lua#L10) · Part 58 [3](../films/58/gail.lua#L164) · Part 59 [23](../films/59/blocking.lua#L537) · Part 60 [3](../films/60/barbara.lua#L19) · Part 60 [19](../films/60/blocking.lua#L572) · Part 60 [3](../films/60/granny.lua#L16) · Part 61 [6](../films/61/blocking.lua#L484) · Part 61 [3](../films/61/set.lua#L38) · Part 62 [16](../films/62/blocking.lua#L183) · Part 62 [3](../films/62/director.lua#L23) · Part 63 [10](../films/63/blocking.lua#L524) · Part 63 [3](../films/63/keith.lua#L14) · Part 64 [13](../films/64/blocking.lua#L151) · Part 64 [18](../films/64/curb.lua#L68) · Part 65 [37](../films/65/guests.lua#L79) · Part 65 [5](../films/65/set.lua#L42) · Part 66 [42](../films/66/acting66.lua#L80) · Part 66 [20](../films/66/berlin.lua#L108) | handling, movement | *Right to be the film's own.* Staging. The 3-line entries are the fixed form the engine asks of every guest. |
| `look.glsl` | 209 | Part 58 [209](../films/58/look.glsl#L1) | light and shaders | *Right to be the film's own.* The X-ray scanner and the vinyl doll of Part 58. |
| `moving` | 201 | Part 57 [22](../films/57/set.lua#L62) · Part 58 [45](../films/58/set.lua#L97) · Part 59 [26](../films/59/set.lua#L66) · Part 60 [30](../films/60/set.lua#L105) · Part 61 [13](../films/61/blocking.lua#L507) · Part 61 [3](../films/61/set.lua#L46) · Part 62 [3](../films/62/set.lua#L35) · Part 64 [4](../films/64/curb.lua#L24) · Part 64 [22](../films/64/room.lua#L115) · Part 64 [3](../films/64/set.lua#L9) · Part 66 [14](../films/66/berlin.lua#L128) · Part 66 [16](../films/66/set.lua#L17) | handling, movement | *Right to be the film's own.* The engine's hook for this film's moving things. |
| `R` | 165 | Part 57 [37](../films/57/blocking.lua#L289) · Part 57 [16](../films/57/blocking.lua#L375) · Part 61 [26](../films/61/blocking.lua#L258) · Part 61 [20](../films/61/blocking.lua#L330) · Part 62 [4](../films/62/blocking.lua#L149) · Part 62 [16](../films/62/blocking.lua#L160) · Part 63 [15](../films/63/blocking.lua#L287) · Part 63 [11](../films/63/blocking.lua#L353) · Part 63 [20](../films/63/blocking.lua#L372) | movement | *Right to be the film's own.* What Marv's right hand does in each shot. The pistol part inside it is the gun moment that is *missing from the engine*. |
| `pistol` | 125 | Part 57 [24](../films/57/blocking.lua#L93) · Part 59 [37](../films/59/blocking.lua#L181) · Part 61 [20](../films/61/blocking.lua#L172) · Part 63 [30](../films/63/blocking.lua#L181) · Part 65 [5](../films/65/business.lua#L7) · Part 66 [9](../films/66/berlin.lua#L96) | movement | *Missing from the engine.* Draw, aim, kick and holster as one ready action with its sound. The owner likes a gun moment in every film. |

## Differences between the films

|  | Part 57 | Part 58 | Part 59 | Part 60 | Part 61 | Part 62 | Part 63 | Part 64 | Part 65 | Part 66 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shots, lines, seconds | 24, 25, 59.6 | 30, 26, 60.0 | 41, 27, 60.0 | 27, 24, 59.8 | 27, 20, 59.1 | 32, 18, 59.7 | 32, 28, 59.8 | 38, 30, 60.0 | 49, 28, 60.0 | 55, 27, 60.0 |
| New lines of own code | 1317 | 2155 | 1904 | 2194 | 1498 | 1734 | 1879 | 1023 | 1175 | 1098 |
| Round one, min | 119.8 | 66.7 | 72.0 | 56.9 | 67.3 | 54.7 | 49.9 | 13.4 | 41.0 | 43.8 |
| Kickoff to first draft / first full copy, min | 57.6 / 70.3 | 63.7 / — | 54.9 / — | — / — | 39.2 / — | — / — | — / — | — / — | 22.1 / 34.4 | 17.4 / 26.1 |
| Drafts failed or stopped | 1 of 3 | 5 of 12 | 4 of 14 | 1 of 4 | 9 of 14 | 5 of 8 | 2 of 4 | 4 of 6 | 3 of 5 | 1 of 3 |
| Full copies failed or stopped | 1 of 4 | 1 of 5 | 1 of 5 | 1 of 1 | 0 of 4 | 0 of 3 | 2 of 7 | 0 of 4 | 0 of 3 | 1 of 7 |
| Passing copies replaced in round one | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| First passing copy to hand-over, min | 47.2 | — | — | — | — | — | — | — | 2.6 | 15.6 |
| Your notes, rounds and min | 2, 49.9 | 1, 117.2 | 2, 98.9 | 1, 107.4 | 3, 112.1 | 3, 162.4 | 3, 125.0 | 4, 117.4 | 2, 64.3 | 1, 64.4 |
| Pure looks / work that also looked | 9 / 10 | 10 / 11 | 69 / 72 | 2 / 11 | 50 / 58 | 68 / 88 | 157 / 108 | 69 / 143 | 67 / 147 | 121 / 123 |

**Fastest and slowest.** (Measured) Parts 65 and 66 took 105 and 108 active minutes and Part 62 took 217. The difference is who made the film and how often its chat was cut off, not the stories.

* **From the model and the limit.** Parts 65 and 66 were made by Astra in one uninterrupted chat of 41 and 44 minutes, and their first review movie was there 38 and 41 minutes after kickoff. Parts 58, 60 and 62 lost their first Opus chat at 05:46 and their second near 08:05, spent 155 to 184 active minutes before any note, and needed 211 to 228 clock minutes to a first review movie.
* **From the owner's notes.** Eight films had one story note each, and its round cost 44 to 64 active minutes whichever film it was. Parts 58 and 60 had none.
* **From failures.** Part 61 lost 9 of 14 drafts, 6 of them refused for stale voices or direction within an hour. Part 63 lost 2 of 7 full copies, one of them after drawing. Four salvage chats (61, 62, 64, 65) were cut off after 8 to 23 minutes and started again.
* **From the load.** Parts 62 to 66 queued 15 to 21 minutes each, against 0 to 6 for Parts 57 to 61. They ran while six finished movies were being redrawn and then while six salvages ran at once.
* **From the stories.** Shots run from 24 to 55 and own code from 1,028 to 2,209 lines, and neither follows the active minutes.

## Against Parts 42 to 46

Both batches were measured by the same rules. They differ in size, stories, load and tools, so read the last column with the first five rows.

| Measure | Parts 42 to 46, 5 films | Parts 57 to 66, 10 films | Per film |
| --- | ---: | ---: | ---: |
| Note rounds between review and release | 7 | 22 | 1.4 → 2.2, +57% |
| Shots | 164 | 355 | 32.8 → 35.5, +8% |
| Spoken lines | 122 | 253 | 24.4 → 25.3, +4% |
| Film seconds | 293.3 | 597.8 | 58.7 → 59.8, +2% |
| Build time shared with another film | 84% | 60% |  |
| **Active min** | 365.1 | 1,604.7 | 73.0 → 160.5, +120% |
| Thinking min | 234.3 | 1,016.2 | 46.9 → 101.6, +117% |
| Blocked min | 130.9 | 588.4 | 26.2 → 58.8, +125% |
| **Round one min** | 324.7 | 585.6 | 64.9 → 58.6, -10% |
| Round one steps | 1,444 | 1,619 | 289 → 162, -44% |
| Round one input | 208.86M | 325.90M | 41.77M → 32.59M, -22% |
| Round one output | 294,467 | 2.56M | 58,893 → 256,417, +335% |
| Kickoff to first draft, min | mean 18.8 | mean 42.5 | 18.8 → 42.5, +126% |
| Kickoff to first full copy, min | mean 37.1 | mean 43.6 | 37.1 → 43.6, +17% |
| First voice job, seconds per second of speech | 2.6 | 1.6 |  |
| Voices, take lock and prep, run min | 33.3 | 124.8 | 6.7 → 12.5, +87% |
| Runs queued for a free slot, min | 59.0 | 99.9 | 11.8 → 10.0, -15% |
| Drafts, run min | 52.1 | 128.0 | 10.4 → 12.8, +23% |
| Drafts failed or stopped, of all | 50% | 48% |  |
| Their run min | 14.5 | 23.8 | 2.9 → 2.4, -18% |
| Full copies, run min | 82.0 | 144.7 | 16.4 → 14.5, -12% |
| Full copies failed or stopped, of all | 27% | 16% |  |
| Their run min | 16.6 | 21.5 | 3.3 → 2.2, -35% |
| Failed only after the movie was drawn | 3 | 5 | 0.6 → 0.5, -17% |
| Passing copies replaced in round one | 3 | 4 | 0.6 → 0.4, -33% |
| First passing copy to hand-over, min | mean 12.5 | mean 21.8 | 12.5 → 21.8, +74% |
| Previews and rehearsals, run min | 24.0 | 181.0 | 4.8 → 18.1, +278% |
| Checks inside builds, min | 93.4 | 163.4 | 18.7 → 16.3, -13% |
| Note rounds, min | 35.9 | 1,019.0 | 7.2 → 101.9, +1321% |
| Release rounds, min | 4.6 | 0.0 | 0.9 → 0.0, -100% |
| Steps | 1,604 | 4,996 | 321 → 500, +56% |
| Tool calls | 1,582 | 7,293 | 316 → 729, +130% |
| **Input** | 228.47M | 848.70M | 45.69M → 84.87M, +86% |
| Uncached input | 1.87M | 17.43M | 373,106 → 1.74M, +367% |
| Uncached on the first step after a pause | mean 467 | mean 6,891 | 467 → 6,891, +1375% |
| **Output** | 318,045 | 4.48M | 63,609 → 447,692, +604% |
| Reasoning within it | 57,680 | 2.33M | 11,536 → 233,180, +1921% |
| Images | 300 | 1,894 | 60 → 189, +216% |
| Compactions | 5 | 37 | 1.0 → 3.7, +270% |
| Logged commands, min | 217.9 | 727.5 | 43.6 → 72.8, +67% |
| Logged commands failed or stopped, of all | 14% | 14% |  |
| Pure looks | 463 | 622 | 92.6 → 62.2, -33% |
| Of them, job still running | 197 | 70 | 39.4 → 7.0, -82% |
| Input after pure looks | 72.68M | 85.69M | 14.54M → 8.57M, -41% |
| Work that also looked | 314 | 771 | 62.8 → 77.1, +23% |
| Goose's estimate, $ | 43.40 | 79.93 | 8.68 → 7.99, -8% |
| Same tokens at one fixed rate, $ | 27.65 | 318.56 | 5.53 → 31.86, +476% |
| **Own code, counted lines** | 3,082 | 16,179 | 616 → 1,618, +162% |
| Of them new | 2,883 | 15,977 | 577 → 1,598, +177% |
| **Programming share of output** | 34% | 76% |  |
| Programming min | 51.4 | 281.4 | 10.3 → 28.1, +174% |
| Shots starting at a named moment | 90% | 58% |  |
| Cues at a named moment | 85% | 87% |  |
| Shots with a camera in own code | 5% | 1% |  |
| First kickoff to the last first review, clock min | 124 | 709 |  |
| First kickoff to the last release, clock min | 127 | 816 |  |
| Clock min with 1+ / 2+ / 3+ builds of the batch running | 78.0 / 56.1 / 0 | 198.9 / 73.8 / 0 |  |
| Median passing full copy with no other build / with company, s | 260 / 346 | 138 / 223 |  |

**What the comparison can and cannot say.** Parts 42 to 46 were five films made by Astra on the Python engine, three at a time at most, with one chat a film. Parts 57 to 66 are the first batch on GIA, ten films, mostly Opus, up to six at a time, with two usage limits and a mid-batch change of model. Read every per-film change with that in mind.

* **From the notes.** (Measured) Note-round minutes rose from 7.2 to 101.9 a film. Of the 1,019 minutes the tool counts as note rounds, 446 were the eight salvages. The rest are the supervisor's restarts after cut-off chats, which the tool cannot tell from notes.
* **From the model.** (Measured) Output rose 604% and reasoning 1,921%. Parts 65 and 66, made by Astra as Parts 42 to 46 were, wrote 101k and 112k output against 64k then, and cost $9.14 and $10.31 at the fixed rate for making and salvage together against $5.53. So on GIA an Astra film with one salvage costs less than twice a Corner film without one. The Astra first cuts of Parts 54 to 56 on the Python engine cost $5.31 to $6.18 and took 55 to 75 minutes. On GIA they cost $4.09 to $5.42 and took 41 to 61. The new engine did not make an Astra first cut dearer.
* **From the load on the laptop.** (Measured) A passing full copy with no other build running took 138 s against 260 s, and 223 s against 346 s in company. The first voice job took 1.6 s for each second of speech against 2.6. Both are faster tools, not lighter films: film length, shots and lines are within 8%.
* **From the tools.** (Measured) Full copies failed in 16% of cases against 27%, and looks at a job that was still running fell by 82%. Previews and rehearsals rose from 4.8 to 18.1 run minutes a film, and own code from 616 to 1,618 lines. GIA films are written in Lua against a new engine, so line counts across the two engines are not like for like.
* **Not comparable.** "Round one" got shorter, 64.9 to 58.6 minutes, only because seven of the ten first rounds were cut off before a review movie. The honest figure is the kickoff-to-first-review table under [the films at a glance](#the-films-at-a-glance).

### Did the recommended changes land?

| # | Earlier recommendation | What it promised | In place? | What happened |
| --- | --- | --- | --- | --- |
| 1 | Stop a film taking another film's title | Four of five films were released as Above and Beyond where their briefs name other titles (discrepancy 5). Aim for **no mistitled film** and **five fewer manual session lookups** in each audit. No production minutes … | Partly | Ten films, ten titles, and each card matches its brief. The other half did not hold: every session of this batch had to be looked up by hand, because the records folder stops at Part 46. |
| 2 | Test for jumps and half-seen mouths before the full copy is drawn | Three copies failed after drawing in 45 and 46: 16.6 run minutes, 8.7 queued, 9.9 blocked (build table, Activity). Aim for **6–8 active minutes** and about 15 free slot minutes on a similar batch. | Partly | Jumps are now caught in the draft, 8 of 8, before a full copy is drawn. Half-seen mouths and eye colour are still found only after drawing: 5 full copies, 1,095 seconds (57 at 04:24, 59 at 06:39, 58 at 06:45, 60 at 07:56, 63 at 09:20). |
| 3 | Say how subtitles show times and money | Part 43 spent two note rounds and 21.9 active minutes on it (Rounds). Saves **a note round of 10–12 minutes** whenever a script has times or amounts. | Yes | MASTER.md rule 12 says numbers are figures, like 38. No owner note in this batch was about how subtitles show a number. |
| 4 | Keep the scene checks when only captions or sound change, and the picture when only sound does | Three copies were redrawn for captions or one syllable: 960 seconds, 470 of them scene checks with nothing reused (43 at 07:28:05 and 07:38:40, 45 at 07:21:29). **About 3 minutes for each such copy, 8 on a batch like … | Not established | Checks inside builds reused 13 to 186 steps from an earlier group in every film, so reuse exists. No full copy in this batch was drawn again for a caption or one syllable alone, so the case did not come up. |
| 5 | Let a rider reach a control, key or phone from the wheel and return, and let the side window open on a cue | 43 rebuilt what 37, 38 and 41 had built: 131 lines, a knob reach copied from 41, private grip tests for 3.6 minutes (06:39:17–06:42:53). Aim for **2–4 active minutes** in a film like it, plus an action every car scene … | Partly | DIRECTING.md gives the wheel and both radio knobs in the car's own coordinates, and Part 61 used them. The reach and turn were still written by hand there, 9 lines. |
| 6 | Let a camera ride on a thing in a hand | 37, 43 and 45 programmed it, six shots in this batch. 45's version turned with the poster and failed a 292-second copy after 56 queued (06:47:09). **One failed copy avoided here**, little time elsewhere. | Yes | 5 of 355 shots needed camera code, 1% against 5%. No full copy failed on a camera that turned with a thing in a hand. |
| 7 | A car radio and a click in the sound kit | Five of five films, and 37 and 41 before them, filtered a song to the dashboard speaker and lowered it under lines by hand. Two early sound failures were the radio too loud (43, 44). Four films since 37 made a click by … | Yes | Nine films used `s.radio` and all ten took the click from the sound kit. Part 57 wrote its own radio because it needed four stops and returns. |
| 8 | Keep short waits inside the call | Pure looks rose to 463 and 72.68M input. Part 44 waited 30 seconds inside its calls and made 34 looks against 81–124. A quarter of the 30.90M after still-running looks is **about 7.7M input** (pure looks table). No … | Partly | Looks that found the job still running fell from 39.4 to 7.0 a film. The Astra chats still made 67 to 157 pure looks a film, and in 180 looks the answer had been there already. |

Changes to the engine, tools and guides between the two batches:

* **Before the batch.** GIA became the main studio (`1b57b931`, Dec 30 02:43) and the Python Corner went to the archive. Batch chats were set to Opus, with Astra kept for hearing (`58f2edc5`, Dec 29 21:24). Marv's lines end with a period (`f40f4bbc`). Parakeet's last traces left the audio tools (`77bc316b`).
* **03:49, just before the batch.** As the owner's note for the night asked, the writing and planning guides were changed after Part 57: partners stay in their own voices, a writer's suggestion goes under Flexible, and only the owner's decisions are called the owner's (`859606c3`, PLAN_ALONE.md and WRITE_ALONE.md). The episode folder goes back to the owner between chats (`cd9c3694`).
* **During the batch, against the rule in Batches.md.** At 04:21 the engine learned to keep workspace edits and take locks on disk (`fc076541`, four engine files), while the five writing chats ran. At 08:45, on the owner's instruction of 08:39, the batch chats were moved from Opus to Astra (`8d90e7ca`, `app/Batch/BatchChat.cs`, `BatchHands.cs`, `house/batch-settings.lua` and four test files) and the studio was rebuilt at 08:43. That second change made six finished movies due again.
* **Not committed.** Nothing from this audit.

## The eight extra questions

The owner asked eight questions on top of the standard audit. Each answer says what is measured, what is read from the films and what is only an estimate.

### 1. Claude against GPT-6.3 Astra

**Each job, side by side.** (Measured) Medians for one chat. Dollars are the guide's fixed comparison rate, $8 a million fresh input tokens and $40 a million output tokens. They compare token use and are not a bill. Both accounts are subscriptions, so what really runs out is each provider's allowance.

| Job | Model | Chats | Minutes | Steps | Input | Output | Fixed rate |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Write a script | Opus | 9 finished | 19.0 | 19 | 2.43M | 135k | $7.30 |
| Write a script | Astra | 1 finished | 9.7 | 26 | 1.08M | 20k | $1.21 |
| Plan, the brief | Opus | 8 finished | 21.3 | 36 | 5.60M | 116k | $6.71 |
| Plan, the brief | Astra | 2 finished | 14.0 | 52 | 4.04M | 23k | $1.81 |
| Make the film | Opus | 13 cut off | 66.7 | 158 | 35.9M | 293k | $19.57 |
| Make the film | Opus | 2 that ended by themselves | 60.7 | 154 | 31.3M | 193k | $12.75 |
| Make the film | Astra | 4 finished | 52.4 | 235 | 34.4M | 53k | $5.26 |
| Salvage or revise | Opus | 1 cut off | 49.9 | 138 | 25.7M | 190k | $11.95 |
| Salvage or revise | Astra | 7 finished | 49.8 | 225 | 28.7M | 38k | $4.28 |
| Describe the film | Opus | 3 finished | 4.8 | 7 | 0.37M | 34k | $2.03 |
| Describe the film | Astra | 18 finished | 1.9 | 9 | 0.21M | 3k | $0.33 |

**The whole batch at the fixed rate.** (Measured) $474 in all: $318.56 for making and salvaging, the tool's own scope, $140.73 for writing, planning and describing, and $14.93 for the supervising chat. Opus chats used $388.50 of it in 38 chats and Astra chats $67.10 in 36. A film made by Opus from script to release came to $53 to $65. Part 66, Astra from script to release with one salvage, came to $15.11, and Part 65 with an Opus script to $19.24.

**Reliability.** (Measured)

* **Opus.** 38 chats did work and 16 of them were cut off: 11 by the five-hour usage limit, 3 by "Can't reach the API server" at 08:04, and 2 stopped from outside on Part 57. Another 15 chats were refused at the limit before their first step. Of 15 film-making chats, one handed over a checked review movie by itself, Part 59's second. Part 61's second ended normally while its last draft was still checking, without a review movie.
* **Astra.** 36 chats did work and 4 were cut off. All four were salvage chats that a signal from outside terminated while they ran as background commands of the supervising chat. One more was stopped at once when a duplicate of the owner's message interrupted that chat. No Astra chat failed for a reason on the provider's side. The supervising chat itself ran on Astra for 9.7 hours in two threads.
* **Allowances.** Opus used a full five-hour allowance twice in about two hours each. Codex's weekly meter rose from 7% at 08:30 to 33% at 12:00, the hours in which Astra carried the batch.

**Speed.** (Measured) Astra's four first cuts reached a checked review movie in one chat of 41 to 61 minutes. Opus has no clean figure from this batch. Part 57, uninterrupted, had its last full copy after 104 minutes. Part 59 needed 72 minutes, a wait and 55 more.

**How they work.** (Measured) Opus thinks long and writes much: 565k to 675k output tokens a film, more than half of it reasoning, 1,323 to 2,209 lines of film code, almost everything pinned to named moments, and 3 to 5 compactions a film of 99 to 168 seconds. Astra takes more and smaller steps: 101k to 112k output a film, 1,028 to 1,181 lines, 67 to 157 looks at running jobs, and timing written mostly as frame numbers.

**Creative quality.** What the records can and cannot show.

* **Humor.** (Measured, the owner's own words on first cuts) "I really like 61 a lot, especially the jokes and humor" for an all-Opus film. "Really funny" for Part 63 and "funny" for Part 64, both Opus scripts made by Astra. "Funny" for Part 66, Astra throughout. Both models produced films the owner found funny.
* **Clarity on first viewing.** (Measured) By writer: 2 of 9 Opus scripts were clear the first time and 0 of 1 Astra scripts. By maker: 2 of 6 Opus-made films and 0 of 4 Astra-made. The numbers are too small to separate the models, and the fault was already in the script and the direction before either maker began.
* **Salvage.** (Measured) All seven salvages of Parts 59 and 61 to 66 were rewritten by the supervising Astra chat and made by Astra chats, and all seven were approved at the next viewing. This is not a fair contest with the first writers: the rewriter had the owner's complaint in hand.
* **The picture.** (Measured) Every film from both models passed the fresh look for broken bodies and clothes. The notes of both list a few rough cuffs and fingers.
* **Not established.** Which model's films the audience prefers. Only the posted numbers can say.

### 2. Cohere Nano, the processor and parallel work

**Transcription.** (Measured, from each film's job log)

| Batch | Engine and transcriber | Seconds a clip | Recognition seconds a film, median |
| --- | --- | ---: | ---: |
| Parts 42 to 46 | Corner, Parakeet on the processor | 2.91 to transcribe + 0.69 to align | 375 |
| Parts 47 to 56 | Corner, Parakeet on the processor | 2.26 + 0.65 | 458 |
| Parts 57 to 66 | GIA, Nano on the graphics chip | 0.40, one pass | 82 |

Nano transcribed 2,215 clips in 889 seconds across the ten films, in 104 passes, and no pass ever waited in a queue. That is seven to nine times faster for each clip. A film's recognition time fell to about a fifth, 5 to 6 minutes less, even though these films transcribed more clips.

**What it bought.** (Estimate) 5 to 6 minutes is 3% to 4% of a film's 160 active minutes. Transcription no longer competes with drawing for the processor, which is the gain that matters when films run side by side. It did not make room for more films at once, because drawing, checking, previews and voice recording all still run on the same 8 cores. The next answer shows those are full.

**Voices.** (Measured) The first voice job took 1.6 seconds for each second of speech against 2.6 in Parts 42 to 46. Under load it slowed to 1.8 to 2.4 (Parts 59, 63, 64) and 5.7 (Part 66 at 09:12, while six movies were being redrawn). Voice jobs queued 15 times for the single voice slot, 23.7 minutes in all and 454 seconds at worst.

### 3. Can more productions run at once?

**The machine.** (Measured) A 12-thread laptop chip, of which GIA may use 8 cores, with 30 GB of memory and the graphics chip that Nano uses.

| Other heavy jobs running | Passing full copies | Median run | Passing drafts | Median run |
| --- | ---: | ---: | ---: | ---: |
| None | 7 | 138 s | 11 | 98 s |
| About 1 | 21 | 227 s | 17 | 160 s |
| About 2 | 13 | 264 s | 11 | 149 s |
| 3 or more | 8 | 344 s | 4 | 413 s |

* **Queues.** 35 of 133 render jobs waited for one of the two render slots, 79.5 minutes in all. 51.8 of those minutes fell between 10:30 and 11:42, when six salvages ran at once and 18 of 24 render jobs queued. With five Opus chats in their first hour, 04:30 to 05:46, nothing queued.
* **Load.** The supervising chat's own readings show a load of 71 at 10:49 and 21 to 41 for the next ten minutes, on 8 cores. At 04:34, with one film rendering and five scripts being written, it was 10.
* **Memory and disk.** Memory peaked at 10.0 GB of the 24 GB allowed and nothing was killed for lack of it. Disk is the tighter one: the safety copies made during the night take 41 GB and the film folders 36 GB, with 72 GB free.
* **Previews are outside the slots.** 2,326 preview and rehearsal runs went through no queue at all. They share the same cores as the two render slots, which is why a full copy slows down even when it does not queue.

**The chat allowances.** (Measured, then estimated) Five Opus chats at once used a five-hour allowance in about two hours: 3.25M output tokens in 1,175 steps before 05:46, and 2.19M in 1,281 steps before 08:05. One Opus film from script to first cut wrote 0.76M to 0.92M output in this batch, restarts included, so one allowance holds about three or four such films. On Astra the weekly meter moved 26 points in three and a half hours for four first cuts, seven salvages, the briefs and descriptions around them and the supervising chat. (Estimate) That is about 4 to 5 points of the week for a film with one salvage and 2.5 to 3 without. The meter counts all other use of the account too.

**Answer.** (Measured for the machine, estimate for the allowances) Not safely beyond five on this laptop. Six at once worked without a crash, but every heavy job took two to three times as long. (Not established: whether six finish a batch earlier than five. The two waves did different work.) Five, the owner's setting, held: with five films in production between 06:00 and 08:08, render jobs queued for 5 minutes in all. The salvage wave ran six at once only because it was started by hand, outside the supervisor's limit of five. The ceiling that bites first is the chat allowance. Five Opus films at once do not fit in one five-hour allowance on this plan, so five at once needs the work split across both accounts, as it was after 08:45. At the owner's stated target of 25 films a day, Astra alone would use about two thirds of its weekly allowance every day without salvages and all of it with them (Estimate). The safe setting today is the present one: five films at once in every phase, salvage included, and two render slots.

### 4. Why so many films needed salvaging

**Every film was technically sound.** (Measured) Every cut passed all of its checks, 14 to 28 a film, the gate, and a fresh look at 68 to 84 pictures for broken bodies and clothes. The owner's notes name no technical fault. Seven of the eight say some form of "I don't get it". The note on Part 57 asked for an ending that reads clearly, jokes that land and Marv's own voice back.

**What was missing, film by film.** (Read, from the subtitles of the first cut and of the released film)

| Film | The owner's note | What the first cut left unsaid | What the salvage said out loud | Words before → after |
| --- | --- | --- | --- | ---: |
| 57 Sleeper Agent | Almost funny. Keep the premise, drop the cold "comrade" voice, make the ending read clearly | That Marv faked the brainwashing to get lotion. Two lines had become a Russian impression, "Goodbye, comrade." | "You faked it for lotion?" "I asked nicely. You said no." The rhyme now states the trick. | 122 → 121 |
| 59 Inside Job | "I don't get it" | Opens on a riddle about "whoever locked up my lotion", with "he" and "him" for Marv this morning, a mother and a wife on the side | "I quit gooning this morning." "Help me break into the evidence vault." "Who locked it up?" "I did." One rule, said once: he only knows the code right after he goons. | 146 → 138 |
| 61 Occupied | "Count Bigfoot" and the clicker make no sense | How one click on a counter brought 100,000 people. "Count Bigfoot" also sounds like a name. | "Why'd you send me a map?" "Wrong chat, Marv. You sent it to the whole town." | 159 → 149 |
| 62 Gooners Anonymous | Don't they know Marv's face? | Why anyone would take Gus for the member. It hung on a name tag. | "Somebody signed up under my name." "All he got was the name off the form. No picture." | 125 → 125 |
| 63 Question 2 | Really funny, but the ending is not clear | What the ten minutes prove and what happens next | "Takes me 10 minutes to open the lotion. Keith's the spy. He gave the mob our agents' names." Then question 2 is asked on screen. | 122 → 129 |
| 64 Most Wanted | Funny but not understandable | That the picture over the bed is a wanted poster and that Marv is making Gus wanted | "Only wanted posters go over my bed." "Put Agent Gus on the wanted list." "You framed me just to get me a poster?" | 127 → 140 |
| 65 Going Twice | Why does gooning save Marv from being shot? | The cause itself | "Nobody could stand to watch. You can't aim with your eyes shut." "Tonight you promised to stop. Now they can aim." | 125 → 140 |
| 66 Pencil Me In | Funny, but not clear | Whose ankle monitor it is and why. The film left it to a picture. | "That's my ankle monitor." "I'm doing your time." | 120 → 143 |

In all eight the gap was one cause, a "because" that the story needs and the film never said. In all eight the fix was 1 to 4 short spoken lines. No premise was dropped.

**The two that needed no salvage said it all in the first ten seconds.** (Read) Hand Luggage: "Your girlfriend's a blow-up doll." "There's a spy boarding our flight with the launch codes. A master of disguise." Arms Deal: "The world's most wanted arms dealer thinks your goon chair is a weapon." "If he finds out what you do in it, we're dead." Who is there, what they want and what goes wrong otherwise.

**Where the chain let it through.** (Measured where a count is given, otherwise read)

1. **The direction pages asked for cleverness that hides the setup.** The producer's page for Part 66 said "Let a visible detail do the explaining". For Part 61: "the public has to trust Marv's count. Start with an impossible total." For Part 59: "Start with a ludicrously specific warning about his opponent." For Part 62: "Open on a very ordinary exchange between partners with an extraordinary accusation." All four films were sent back for exactly that device. PRODUCING.md asks only for "where to look for the idea, in 12 to 90 words".
2. **The writers protected the device, not the viewer.** The writer's notes for the planner in Part 61 list seven "words and silences the jokes turn on" and nothing about what a stranger must know by the tenth second.
3. **The rule exists and nothing tests it.** MASTER.md rule 2 says "It's clear from the start what's going on". WRITING.md says "Say the setup out loud in the first lines. Who wants what, and what happens if it goes wrong?" PLAN_ALONE.md says "If a joke depends on something the film never shows or says, set it up earlier or change it." Eight of ten films went through all three stages against these rules. In the earlier hands-off batch Parts 54 and 55 were sent back as "really unclear" for the same reason. A rule in a guide did not hold twice.
4. **Everyone who checked the film already knew the answer.** The film-maker compares the film with the brief. Four first-cut notes say so in their own words, for example Part 61: "I couldn't … tell how soon a new viewer will get the joke."
5. **No one who did not know the story was asked.** Before the owner's notes, none of the nine batch films asked the listening helper to retell the story. Their questions were about words that were hard to hear. The salvage notes for Parts 61 to 66 said "ask a fresh gia listen question about what the story and payoff mean WITHOUT telling the listener the answers". Those six chats then asked for a retelling three to seven times each, 13 to 30 seconds and about 1,700 tokens a time. The retellings of the repaired films were right, and each ended with a list of what the listener could not tell. In Part 61 the list said "the only bit I missed was how the townspeople went from getting a map to apparently heading out there". The chat brought the car horns forward until the next listener heard them.
6. **The approvals prove the fixes, not the check.** (Read) Part 59's salvage notes did not ask for a retelling. Its chat asked the listener only to write down the words, and the film was approved all the same. Each salvage chat had the owner's complaint in hand. Whether a retelling would have caught the fault before the owner did is not established. A test on 28 December, where a fresh chat read ten scripts, caught 2 or 3 of 9 lines the owner had questioned (recorded in the retired `test/cold_viewer` experiments). Those were single jokes. These eight notes are about the cause of the whole story, and four of them about a thing the film only showed. A listener who cannot see is a natural test for that, but it has not been tried on a first cut.
7. **A retelling alone is not enough.** Part 57's first chat did ask twice for the story in five sentences. The answer was fluent and missed the point, that Marv had faked it. The chat had no sentence to hold the answer against. The check needs the intended story written down first.

### 5. Keeping the humor while improving story, clarity, logic and endings

**The jokes survived every salvage.** (Measured) Part 61 kept 13 of its 20 recordings, among them "Do the math", the photograph joke, "Occupied" and the closing rhyme. Five of the eight films kept their closing rhyme word for word. Parts 57, 59 and 63 got a new one that states the twist. Scripts changed by 0 to 23 words. The owner approved all eight.

**What the eight fixes have in common.** (Read) These are observations about what worked here, not new rules. The creative rules are the owner's.

1. **Say the situation before the first joke that needs it.** The two films that passed and all eight fixes name who is there and what is at stake within about ten seconds.
2. **Let Gus ask and Marv answer.** The missing cause went in as a straight question and a deadpan answer: "Who locked it up?" "I did." "Why'd you send me a map?" "So you wouldn't walk in on him." The explanation became another exchange in their voices, not a speech.
3. **Say the one rule once, in one sentence.** "Right after I goon, I get about a minute of perfect clarity." "You can't aim with your eyes shut."
4. **What matters must be heard, not only seen.** The counter, the name tag, the poster and the ankle monitor each carried the whole story in the first cuts. In the fixes someone says what the thing is.
5. **Show or say the result before the rhyme.** "You framed me just to get me a poster?" comes before Marv's rhyme in Part 64. In Part 57 the rhyme itself now states the trick.
6. **Cut the side story that needs its own explanation.** Part 59 lost the mother and the wife. Part 66 lost the trial.
7. **Read the first lines by ear.** "Count Bigfoot" is clear on paper and sounds like a title.

**Where wording could go, if the owner wants it.** Nothing was changed. WRITING.md and MASTER.md are the owner's pages.

* In WRITE_ALONE.md, before saving: "Write two sentences above the script. What a stranger must know by 0:10. What the ending means. Then check that each is said in a line, not only shown."
* In PLAN_ALONE.md, under Fixed: "Copy those two sentences. If you change the story, rewrite them."
* In PRODUCING.md, for `direction`: "Name the place, who wants what and the comic trouble in plain words, and leave the telling to the writer. Don't ask for a riddle opening, a hidden cause or a detail that has to explain the story by itself."

### 6. Hand-off failures between writing, planning and production

1. **Producer to writer: directions that ask for a hidden cause.** (Read) See answer 4. Four of the nine direction pages carried the device the owner later could not follow. The plan went straight to production, as the owner's note for that night allowed, so nobody read the directions first.
2. **Writer to planner: an impression and a wrong "the owner decided".** (Measured) In Part 57 the planner turned "Goodbye, Agent Gus." and "Glove box." into "Goodbye, comrade." and "Glove box, comrade." with a cold voice, and filed a writer's suggestion as fixed. The guides were corrected at 03:49, before the batch (`859606c3`). No note on Parts 58 to 66 repeats this fault.
3. **Planner to film-maker: the brief says what happens, not what a viewer must understand.** (Read) The film-maker can prove the film matches the brief and still hand over a film nobody follows.
4. **Film-maker to owner: experiments arrived unannounced.** (Measured) The batch plan marks Part 66 as an experiment in "how much of the story reads in pictures" and Parts 58 and 62 as two sides of a test of the first frame. The review movies reached the owner like any other film. PRODUCING.md, step 7, asks the producer to say what each film tries out, and no report to the owner that night did. The owner's note on Part 66 was "it's also not clear".
5. **Chat to chat after a cut-off.** (Measured) Each restarted film-making chat began from the files with none of the first chat's reasoning. Part 61's second chat ended without a review movie. The supervising chat then finished Parts 58, 60, 61 and 62 itself with `prepare`, a draft, a full copy, a look and the gate. At 09:11 it reported unfinished card entries and review notes for 58, 60 and 62, which were completed after the owner asked at 12:11.
6. **Batch to its own records.** (Measured) The batch report says Parts 58, 59, 60 and 61 "became a different kind of story than planned". The next batch learns from these labels.
7. **Owner to supervising chat.** (Measured) The owner's note of 10:28 arrived a second time at 10:31 and interrupted the chat's turn, which stopped the salvage of Part 61 six seconds after it began. Two earlier messages that the owner called outdated at 08:39 are in no record.
8. **Root-owned film folder.** (Measured) Part 57's folder belonged to root after its first chats. Fixed at 03:49 (`cd9c3694`).

### 7. Unnecessary retries, rendering, waiting, tokens and programming

(Measured unless marked)

| What | Size | Cause |
| --- | --- | --- |
| Empty chats | 16 | 15 were started seconds after "You've hit your 5-hour limit · resets 5:50am", which names the time to wait for. |
| "Giving up" | 6 films | At 07:08 and 08:04 to 08:08 the supervisor gave up on Parts 58, 60, 61, 62, 63 and 64 after two tries. Parts 65 and 66 were retried every 15 minutes, three more failures, with the reset still two and a half hours away. |
| Chats cut off with work in them | 21 of 75 | 11 by Claude's limit, 3 by a connection error, 3 stopped from outside on Part 57, and 4 Astra salvage chats terminated while they ran as background commands of the supervising chat. |
| Work repeated after cut-offs | about 230 active min (Estimate) | Second chats re-read and re-derived what the first had worked out. |
| Salvage chats started twice | 5 | 53.6 active minutes in the four that had begun work, and a restart note for each. After the supervising chat launched them detached, none was cut off again. (Not established: what sent the signal.) |
| Full copies of an unchanged movie | 8 jobs, 75 min | Six because a chat setting counts as part of the movie, two after a source tidy-up by the supervising chat. Part 62's came out with 82 of 1,793 frames slightly different and so with a new SHA-256, by the supervising chat's own comparison. |
| Full copies that failed | 8 of 57, 24 min | 5 of them only at the end, on mouth pixels or eye colour. |
| Drafts that failed or were stopped | 36 of 79 | 11 stale refusals, 8 picture jumps, 6 stopped or cancelled, 4 bodies or clothes overlapping, 3 mouths, 2 sightlines, 1 code error, 1 exposure. |
| Waiting in queues | 103 min | Half of it in the 72 minutes when six salvages ran at once on two render slots and one voice slot. |
| Looks at running jobs | 622 looks, 85.7M input | Mostly the Astra chats. In 180 the answer was already there. |
| The supervising chat | 695 steps, 88.9M input, 9.7 hours | It polled the batch every two to nine minutes, finished four films by hand, wrote seven salvage briefs, and made 41 GB of safety copies. |
| Reading guides and code again | 51% to 66% of each conversation | Every chat and every restart reads the 13,500-word directing guide and the film's files and then carries them. |
| Programming by hand | 16,179 lines, 76% of output touched by it | See [the virtual film crew](#the-virtual-film-crew). The rows over 100% for Parts 60, 62 and 63 are a counting fault, see [discrepancies](#discrepancies-found-while-checking). |

### 8. What GIA should automate or improve before the next batch

In order. Each is set out with its evidence, gain and effort under [Ranked savings](#ranked-savings).

1. A story check by someone who does not know the story, at the script and again at the first draft with sound.
2. A supervisor that reads a usage limit's reset time, waits for it, and plans the batch inside the allowance.
3. Chat settings out of the movie's fingerprint, and no drawing again when edit and sound are unchanged.
4. Salvage and finishing as batch commands, so no chat has to hold films open by hand.
5. Directions in plain words, and experiments announced to the owner.
6. Prep that runs by itself, and the mouth and eye checks before the full copy.
7. Salvage rounds held to the same five as first cuts, with previews inside the slots.
8. The gun moment, the timing helpers and a radio that stops and returns as ready-made pieces.
9. Session records written by the batch itself, so the next audit needs no search.
10. A decision by the owner on which model does which job, with a fair test.

## Discrepancies found while checking

1. Part 57: no release was found in its production thread.
2. Part 57: 11 logged runs outside its rounds: candidate, eyes, prepare, rehearse, workprint.
3. Part 57: it was made in 2 threads.
4. Part 57: the last passing copy 5697fe81d2a9 is not the released ef94d863c376.
5. Part 58: no release was found in its production thread.
6. Part 58: production threads outside sessions.toml: 8ff90c98-07c6-4983-88f9-4c2080f68276.
7. Part 58: 6 logged runs outside its rounds: candidate, prepare, take, takes, workprint.
8. Part 58: it was made in 2 threads.
9. Part 58: the last passing copy a7f0b546f4ea is not the released 23ec82f3352a.
10. Part 59: no release was found in its production thread.
11. Part 59: production threads outside sessions.toml: a8a493fe-c75d-49b1-8415-7e363a3739af.
12. Part 59: 4 logged runs outside its rounds: candidate, prepare, workprint.
13. Part 59: it was made in 3 threads.
14. Part 60: no release was found in its production thread.
15. Part 60: production threads outside sessions.toml: 400f9772-a997-405f-9cae-df57e11649a5.
16. Part 60: 8 logged runs outside its rounds: candidate, prepare, take, workprint.
17. Part 60: it was made in 2 threads.
18. Part 61: no release was found in its production thread.
19. Part 61: production threads outside sessions.toml: 58724a48-160a-424f-81d8-9bf99fddcd4d.
20. Part 61: 5 logged runs outside its rounds: candidate, prepare, takes, workprint.
21. Part 61: it was made in 4 threads.
22. Part 62: no release was found in its production thread.
23. Part 62: production threads outside sessions.toml: 53719353-3a9f-46ff-92ae-865f02bdbe9c.
24. Part 62: 4 logged runs outside its rounds: candidate, prepare, workprint.
25. Part 62: it was made in 4 threads.
26. Part 63: no release was found in its production thread.
27. Part 63: it was made in 4 threads.
28. Part 64: no release was found in its production thread.
29. Part 64: it was made in 5 threads.
30. Part 65: no release was found in its production thread.
31. Part 65: it was made in 3 threads.
32. Part 66: no release was found in its production thread.
33. Part 66: it was made in 2 threads.
34. Left out on purpose, planning sessions: `20261230_7`, `20261230_27`, `20261230_30`, `20261230_31`, `20261230_29`, `20261230_32`, `20261230_38`, `20261230_48`, `20261230_58`, `20261230_60`, `20261230_65`, `20261230_67`, `20261230_69`, `20261230_71`, `20261230_74`.
35. Left out on purpose, helper sessions: `20261230_5`, `20261230_6`, `20261230_12`, `20261230_19`, `20261230_20`, `20261230_21`, `20261230_47`, `20261230_82`, `20261230_89`, `20261230_90`, `20261230_91`, `20261230_92`, `20261230_93`, `20261230_94`, `20261230_95`, `20261230_22`, `20261230_76`, `20261230_23`, `20261230_57`, `20261230_87`, `20261230_88`, `20261230_24`, `20261230_78`, `20261230_25`, `20261230_75`, `20261230_97`, `20261230_102`, `20261230_26`, `20261230_80`, `20261230_99`, `20261230_107`, `20261230_28`, `20261230_84`, `20261230_103`, `20261230_106`, `20261230_40`, `20261230_50`, `20261230_83`, `20261230_101`, `20261230_105`, `20261230_41`, `20261230_51`, `20261230_81`, `20261230_98`, `20261230_109`, `20261230_43`, `20261230_63`, `20261230_64`, `20261230_66`, `20261230_68`, `20261230_70`, `20261230_85`, `20261230_104`, `20261230_111`.

36. **"No release found" is true of the film chats only.** All ten films were released by the supervising chat between 12:16 and 12:21, after the owner's approval at 12:11. The tool looks for the release inside a film's own chats.
37. **The released movie of Parts 57 and 58 was not made by a film chat.** Items 4 and 9 above are explained by this: the supervising chat prepared both itself, `ef94d863c376` finished at 04:42 and `23ec82f3352a` at 08:27. The same holds for Part 60's `c638b89f6dba` and for the first review movies of Parts 61 and 62. The "logged runs outside its rounds" in items 2, 7, 12, 16, 20 and 24 are these jobs.
38. **The five "production threads outside sessions.toml" are the empty chats.** Each is a one-line refusal at Claude's limit. They were left out on purpose, see [how the records were found](#how-the-records-were-found).
39. **Programming share above 100%.** Parts 60, 62 and 63 show 126%, 112% and 117% of all output as programming, and "in round one" more than the round's whole output (644,987 of 314,253 for Part 60). A share cannot pass 100%. The count seems to add output from more than one thread or round to one total. Read those three cells as "most of the output" and not as a figure.
40. **Goose's cost estimate, $79.93, covers the Astra chats only.** It is blank for every Opus chat. It must not be compared with the $43.40 of Parts 42 to 46.
41. **"From kickoff to release" ends at the last film chat,** since no release is found. It is the time to the end of the last salvage, not to the release.
42. **"Waiting for you" and "your messages"** count the supervisor's restarts and the waits for Claude's limit as if they were the owner's.
43. **One unreadable line** in Part 57's job log was skipped by the helper scripts of this audit. The tool read the file without complaint.
44. **The salvage chats are filed as helpers by the tool's own rule,** items 35 above. A "Continue … Part N" kickoff is not recognised as production, and a prompt that merely says "like Part 57" is filed under Part 57. Both were corrected by hand in the scratch registry.
45. **A review movie whose hash changed without a change of edit.** Part 62's review movie `33f8cb557101` became `3c3ad65b2fea` when it was drawn again at 08:56 from the same edit and sound. This audit did not re-measure the frames. The figure of 82 differing frames is the supervising chat's.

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
| Part 42 | 73.2 | 72.2 | 352 | 50.8 | 76 | 92 | 44.7 | 0 of 2 | 3 | 38 | 2 |
| Part 43 | 78.8 | 56.3 | 279 | 37.6 | 53 | 50 | 43.9 | 0 of 3 | 4 | 15 | 4 |
| Part 44 | 56.4 | 55.6 | 223 | 31.2 | 57 | 47 | 30.4 | 0 of 1 | 3 | 5 | 2 |
| Part 45 | 78.0 | 76.7 | 357 | 51.5 | 63 | 46 | 48.4 | 3 of 5, 2 after render | 2 | 23 | 2 |
| Part 46 | 78.7 | 64.0 | 393 | 57.4 | 69 | 65 | 50.5 | 1 of 4, 1 after render | 1 | 12 | 7 |
| **Part 57** | **169.7** | **119.8** | **476** | **101.0** | **675** | **193** | **55.5** | **1 of 4, 1 after render** | **4 + 1 check** | **144** | **2** |
| **Part 58** | **183.9** | **66.7** | **397** | **84.0** | **607** | **177** | **94.7** | **1 of 5, 1 after render** | **19** | **170** | **2** |
| **Part 59** | **171.0** | **72.0** | **575** | **103.6** | **589** | **224** | **71.8** | **1 of 5, 1 after render** | **14** | **163** | **3** |
| **Part 60** | **164.3** | **56.9** | **353** | **75.6** | **603** | **153** | **63.7** | **1 of 1, 1 after render** | **0 + 5 checks** | **163** | **2** |
| **Part 61** | **179.4** | **67.3** | **532** | **95.7** | **565** | **250** | **101.0** | **0 of 4** | **1** | **226** | **4** |
| **Part 62** | **217.1** | **54.7** | **609** | **102.2** | **668** | **231** | **85.5** | **0 of 3** | **2** | **176** | **4** |
| **Part 63** | **174.9** | **49.9** | **638** | **93.8** | **376** | **249** | **83.8** | **2 of 7, 1 after render** | **4** | **50** | **4** |
| **Part 64** | **130.8** | **13.4** | **526** | **71.6** | **183** | **174** | **64.7** | **0 of 4** | **7** | **46** | **5** |
| **Part 65** | **105.3** | **41.0** | **401** | **54.5** | **101** | **94** | **52.9** | **0 of 3** | **5** | **39** | **3** |
| **Part 66** | **108.2** | **43.8** | **489** | **66.6** | **112** | **149** | **54.0** | **1 of 7** | **4** | **62** | **2** |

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
| Part 42 | 4.8 | 0.69M | 24.4 | 101 / 52 | 44.1 min | 246, 274 / — s | 0 |
| Part 43 | 3.5 | 0.48M | 27.9 | 81 / 60 | after round one | — / 287, 346, 346 s | 21.9 |
| Part 44 | 4.0 | 0.55M | 22.0 | 34 / 84 | 41.5 min | — / 649 s | 0 |
| Part 45 | 4.6 | 0.66M | 27.7 | 123 / 52 | 56.1 min | — / 232, 268 s | 0 |
| Part 46 | 5.0 | 0.73M | 32.2 | 124 / 66 | 42.8 min | — / 324, 367, 588 s | 13.9 |
| **Part 57** | **2.8** | **0.59M** | **20.5** | **9 / 10** | **8.2 min** | **138, 166, 211 / — s** | **49.9** |
| **Part 58** | **2.2** | **0.46M** | **34.9** | **10 / 11** | **12.1 min** | **136 / 138, 177, 183 s** | **117.2** |
| **Part 59** | **3.4** | **0.61M** | **36.6** | **69 / 72** | **15.5 min** | **88, 222 / 157, 194 s** | **98.9** |
| **Part 60** | **2.1** | **0.46M** | **11.4** | **2 / 11** | **5.6 min** | **— / — s** | **107.4** |
| **Part 61** | **3.0** | **0.53M** | **36.7** | **50 / 58** | **16.4 min** | **— / 167, 175, 223, 299 s** | **112.1** |
| **Part 62** | **2.8** | **0.47M** | **24.7** | **68 / 88** | **8.1 min** | **220 / 264, 290 s** | **162.4** |
| **Part 63** | **3.6** | **0.54M** | **40.9** | **157 / 108** | **8.2 min** | **— / 227, 234, 248, 285, 326 s** | **125.0** |
| **Part 64** | **4.0** | **0.55M** | **15.5** | **69 / 143** | **7.6 min** | **— / 144, 167, 209, 269 s** | **117.4** |
| **Part 65** | **3.8** | **0.52M** | **23.7** | **67 / 147** | **39.9 min** | **— / 243, 267, 341 s** | **64.3** |
| **Part 66** | **4.5** | **0.62M** | **24.0** | **121 / 123** | **37.7 min** | **112, 134 / 132, 178, 188, 237 s** | **64.4** |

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
| Part 42 | 652 | 652 | 44 | 24,381 | 32% | 11.8 | 24 of 33 | 32 of 57 | 0 | 21 / 53 |
| Part 43 | 659 | 527 | 28 | 16,637 | 31% | 7.4 | 29 of 31 | 48 of 52 | 2 | 26 / 54 |
| Part 44 | 639 | 619 | 36 | 25,270 | 44% | 11.3 | 35 of 37 | 68 of 81 | 2 | 27 / 57 |
| Part 45 | 546 | 546 | 34 | 19,596 | 31% | 10.6 | 34 of 36 | 64 of 70 | 4 | 26 / 59 |
| Part 46 | 586 | 539 | 32 | 23,594 | 34% | 10.3 | 25 of 27 | 79 of 83 | 0 | 22 / 58 |
| **Part 57** | **1323** | **1317** | **153** | **403,138** | **60%** | **33.7** | **23 of 24** | **65 of 69** | **0** | **25 / 106** |
| **Part 58** | **2178** | **2155** | **81** | **308,303** | **51%** | **30.2** | **29 of 30** | **61 of 68** | **2** | **26 / 108** |
| **Part 59** | **1981** | **1904** | **70** | **255,937** | **43%** | **29.1** | **40 of 41** | **120 of 124** | **0** | **27 / 88** |
| **Part 60** | **2209** | **2194** | **138** | **759,390** | **126%** | **30.1** | **26 of 27** | **0 of 0** | **0** | **24 / 98** |
| **Part 61** | **1531** | **1498** | **109** | **318,398** | **56%** | **39.7** | **26 of 27** | **74 of 77** | **0** | **20 / 80** |
| **Part 62** | **1750** | **1734** | **165** | **751,008** | **112%** | **35.5** | **31 of 32** | **53 of 57** | **1** | **18 / 86** |
| **Part 63** | **1900** | **1879** | **127** | **439,785** | **117%** | **23.6** | **31 of 32** | **41 of 44** | **0** | **28 / 126** |
| **Part 64** | **1028** | **1023** | **61** | **63,116** | **35%** | **19.7** | **0 of 38** | **0 of 30** | **1** | **30 / 128** |
| **Part 65** | **1181** | **1175** | **70** | **53,583** | **53%** | **22.9** | **0 of 49** | **0 of 0** | **0** | **28 / 71** |
| **Part 66** | **1098** | **1098** | **43** | **41,418** | **37%** | **16.9** | **0 of 55** | **0 of 6** | **1** | **27 / 70** |

1. **Films approved without a story note: 2 of 10.** In Parts 54 to 56 it was 1 of 3. This is the number that decides what a batch costs.
2. **Active agent minutes a film: 160.5.** An Astra first cut with one salvage was 105 to 108, and a first cut alone 41 to 61.
3. **Chats cut off from outside: 21 of 75 that did work, and 16 empty ones.** It should be none.
4. **Full copies of a movie that had not changed: 8 jobs, 75 minutes.** It should be none.
5. **Minutes queued for a slot a film: 10.0,** and 15 to 21 for the films made in a crowd.

## Method and caveats

* **Sources.** Goose's session database, the backend records below, each film's folder or earlier archive, its card, and Git. All were read, none was written.
* **Counts.** Rounds, steps, tokens, images, compactions, jobs, code lines and cues are read directly. Goose's cost is its own estimate and doubles for long rounds, so the comparison adds one fixed rate.
* **Estimates.** Which job a wait was for, what a call was for, what a block of code is for, and how often text was carried along. [AUDITING.md](../guides/AUDITING.md) gives the known error of each.
* **Limits.** Trials, eye checks, listening, gates and releases are timed from their result lines, because the event log leaves them out. A shell edit without a recorded patch counts as programming if a call imports Python or names a Lua function or module.

| Film | Record | Released SHA-256 |
| --- | --- | --- |
| Part 57 | `95fd8b68-a0a3-4afb-af3f-94614ee8e7e4.jsonl`, `ca9859f7-17d8-45ca-b940-02096c16bcd1.jsonl` | `ef94d863c376` |
| Part 58 | `094f8ca8-fd63-4198-bdb5-8b6611e70f83.jsonl`, `ed2d4229-cf0b-4945-b643-935798aa7ab6.jsonl` | `23ec82f3352a` |
| Part 59 | `rollout-2026-12-30T09-43-49-01a2c79f-3556-7781-9159-bba5b222b98c.jsonl`, `f59bd45c-04c7-49d2-8fc1-1b74d3c65712.jsonl`, `8caf3c3c-d3bb-4d01-ab92-ffb8e1c68e53.jsonl` | `9a4a155dec31` |
| Part 60 | `3c0e5df1-0e15-457d-997f-cd8e771bc3f3.jsonl`, `4f1efeb3-8dab-43aa-acf6-f8b44268ff3f.jsonl` | `c638b89f6dba` |
| Part 61 | `rollout-2026-12-30T10-31-42-01a2c7cb-0b39-7111-8500-b635c05f3e42.jsonl`, `rollout-2026-12-30T10-41-08-01a2c7d3-ae69-77c1-83d2-09e8d4e5e5fa.jsonl`, `53dd5117-f40e-44e6-af55-961dd3f022ee.jsonl`, `8d290948-5bcc-42ef-ab68-f906838bff84.jsonl` | `f58d9db543e9` |
| Part 62 | `rollout-2026-12-30T10-32-49-01a2c7cc-1321-7d23-8f92-9e10f33a51ae.jsonl`, `rollout-2026-12-30T10-47-34-01a2c7d9-926d-7642-a3ac-37ffdc623d60.jsonl`, `c2a3fef8-74b5-4f19-a0b4-e16c23daf6d0.jsonl`, `2c730d57-5e75-4b8e-ba50-4391c336895f.jsonl` | `66079064a7f9` |
| Part 63 | `rollout-2026-12-30T08-46-12-01a2c76a-74f9-7d02-8239-1a022282d153.jsonl`, `rollout-2026-12-30T10-33-35-01a2c7cc-c3e2-7e30-8277-077f5c794b32.jsonl`, `a8f70e9f-5e0f-4608-b1df-e355875f8eab.jsonl`, `f1c80996-c778-4911-a43d-a746bf697cf8.jsonl` | `2076f4db5e45` |
| Part 64 | `rollout-2026-12-30T08-46-12-01a2c76a-7401-75e1-ba16-0d48713836a1.jsonl`, `rollout-2026-12-30T10-34-12-01a2c7cd-5670-7900-95cc-948214b9da6f.jsonl`, `rollout-2026-12-30T11-00-58-01a2c7e5-d7ba-77d0-86e3-012e9053c383.jsonl`, `422c7cc4-2a72-40fa-bfc8-094f87039e16.jsonl`, `4b8b99e4-f2a5-41dc-872b-ae12024d2f54.jsonl` | `55b16a63694a` |
| Part 65 | `rollout-2026-12-30T09-00-10-01a2c777-3fbb-7693-87fc-fa9745ad6fd8.jsonl`, `rollout-2026-12-30T10-35-00-01a2c7ce-1106-7fb0-a9dd-ff58640be621.jsonl`, `rollout-2026-12-30T10-47-33-01a2c7d9-8c18-72f1-a062-7b884eb8c717.jsonl` | `a63c8ecd837b` |
| Part 66 | `rollout-2026-12-30T09-10-38-01a2c780-d53b-7453-a3c3-265247165955.jsonl`, `rollout-2026-12-30T10-35-47-01a2c7ce-c74b-7073-931f-19faaf2d2f62.jsonl` | `748b6815adc4` |

## Ranked savings

Ranked by what a similar batch would get back, how sure that is, and the effort. The savings overlap, so do not add them.

| # | Change for Parts 67+ | Where | Evidence and potential saving | Effort |
|---|---|---|---|---|
| 1 | Check that a stranger can follow the story, on paper and then by ear | Writing and planning pages, `gia listen`, the review notes | Eight of ten films came back with "I don't get it". Their salvage rounds took 446 active minutes, 28% of the batch, and 243M input ([answer 4](#4-why-so-many-films-needed-salvaging)). No film asked for a retelling before the owner saw it. Not established: how many of the eight a retelling would have caught. A trial on the eight kept first cuts takes about 20 seconds a film. If it catches half, **about 220 active minutes, 120M input and four second viewings** on a batch like this (Estimate). | Trial small, check medium |
| 2 | Wait out a usage limit, and plan the batch inside the allowance | Batch supervisor, batch settings | Two limit stops cut 11 chats in the middle of their work and made 15 empty ones. The supervisor gave up on six films. Second chats repeated about 230 active minutes (Estimate, time sink 2). **Most of the 230 minutes, no empty chat and no film given up.** | Small to medium |
| 3 | Keep chat settings out of the movie's fingerprint, and don't draw an unchanged movie again | Movie fingerprint, `gia prepare` | Eight full-quality jobs, 75 minutes, drew finished movies again that had not changed, six of them after one settings edit at 08:45 (time sink 4). One came out with a new SHA-256. **75 render minutes on a batch like this, and a review movie that stays the file that was checked.** | Small, and medium for the second half |
| 4 | Salvage and finishing as batch commands | `gia batch revise`, a new finishing step | The supervising chat ran the salvage chats as its own background commands. Five were cut off, one after six seconds and four after 8 to 23 minutes of work, 53.6 active minutes, and four films began their salvage again. It finished four films by hand and used 695 steps and 88.9M input in 9.7 hours. **The 54 minutes, and a supervising chat that only passes on the owner's notes.** | Medium |
| 5 | Directions in plain words, and experiments announced | PRODUCING.md, the review hand-over | Four of nine direction pages asked for the very device the owner could not follow (59, 61, 62, 66). Three planned experiments reached the owner unmarked (58, 62, 66). No minutes claimed. It removes one cause of row 1. | Small |
| 6 | Prep that runs by itself, and the mouth and eye checks before the full copy | `gia build N workprint`, the draft's checks | 11 drafts were refused because prep was stale. 5 full copies failed only at the end on a half-seen mouth or an eye colour, 1,095 seconds (time sink 6). The last audit asked for the mouth half. **About 18 render minutes and 16 failed jobs.** | Small, and medium |
| 7 | Hold salvage rounds to the same five as first cuts, with previews inside the slots | Batch settings, job queue | Six salvages at once, started by hand outside the supervisor's limit of five, made a full copy take 344 seconds against 138 alone. The load reached 71 on 8 cores and render jobs queued for 52 minutes in 72 ([answer 3](#3-can-more-productions-run-at-once)). **Steadier jobs at the five the owner works with. No total time claimed,** because the two waves did different work. | Small to medium |
| 8 | The gun moment, the timing helpers and a radio that stops and returns, ready-made | Prop kit, sound kit, cue language | Nine films cut the gunshot from the same recording by hand and six animated the draw, aim and holster. `at`, `go` and `during` were copied through 6 or 7 films. Part 57 programmed a radio that stops four times. Two films built reading glasses ([film crew](#the-virtual-film-crew)). **Little time, fewer of the 1,618 lines a film, a steadier gun shot.** | Small each |
| 9 | Let the batch write its own session records | `gia batch`, `gia metrics`, the sessions registry | This audit had to find and verify 91 chats by hand before any number could be trusted ([how the records were found](#how-the-records-were-found)). Salvage chats are not recognised as production, and several fields come out blank or wrong (discrepancies 36 to 45). **An audit that starts from complete records.** No production minutes claimed. | Small to medium |
| 10 | Decide which model does which job, after a fair test | The owner, batch settings | Astra finished every chat that nothing outside stopped, at about a quarter of Opus's token cost for the same job at the fixed rate, 16% to 41% by job. Five Opus chats at once ran into the limit twice. The records cannot say which model writes the clearer or the funnier film ([answer 1](#1-claude-against-gpt-63-astra)). **A choice made on evidence.** | Small |

Rows 1, 5 and 8 make the film crew more capable. Rows 2, 3, 4, 6, 7 and 9 only make production cheaper and steadier. Row 10 is a decision for the owner.

**1. Fewer notes, and the largest saving if it holds.** On 28 December the owner chose to watch the finished film and ask for fixes, with nothing in between that judges whether a story is understood. That stays the owner's choice. This batch shows what it costs: eight of ten films watched twice and more than a quarter of all agent time spent on second versions. It also shows that the fault is narrow. Each time one cause was missing, and 1 to 4 spoken lines repaired it. Three steps, the cheapest first.

*A trial that builds nothing.* Play the eight first cuts, all kept under `backups/`, to the fresh listener with the question the salvage chats used. Hold each answer against two sentences taken from that film's brief. Count how many of the eight it flags, and how many false alarms it raises on Hand Luggage and Arms Deal. Each listen took 13 to 30 seconds and about 1,700 tokens in this batch. If it flags fewer than five or six, stop there. The script test of 28 December caught 2 or 3 of 9 (recorded in the retired `test/cold_viewer` experiments), and the listener's list for Part 65 twice named a gap the owner never raised.

*Two sentences that travel with the film.* The writer puts them above the script, the planner copies them into the brief, and the film-maker holds the film against them. This costs nothing and gives every later check something to compare with. Part 57's first chat asked for a retelling twice and could not see that the answer was wrong, because nothing said what right was.

> **WRITE_ALONE.md.** Write two sentences above the script. What a stranger must know by 0:10. What the ending means. Then check that each is said in a line, not only shown.

> **PLAN_ALONE.md.** Copy those two sentences into the brief. If you change the story, rewrite them.

*The listen itself, if the trial holds.* It belongs before the review movie, with the question and the answer in the review notes so the owner can see them.

> **FILMMAKING.md, before step 5.** Play the checked movie to a fresh listener: `gia listen <movie> --fresh --ask "After one listen, tell the story in your own words. What is the problem, why does it arise and what does the ending mean? What could you only guess?"` Hold the answer against the two sentences in the brief. If one is missing or guessed, add a spoken line and ask again. Put the question and the answer in the review notes.

The listener hears and does not see, so whatever a film only shows will land on its list. Four of the eight notes were about exactly that. The film-maker still decides which of the listed gaps the pictures close.

**2. Cheaper and faster production.** Claude's message names the time: "You've hit your 5-hour limit · resets 5:50am". The supervisor did not read it. It started the next try in the same second, tried again every 15 minutes while the reset was two and a half hours away, and counted each chat that the limit had cut off as a failed try of its film. After two of those it gave up on six films. Two parts.

*After a limit.* Read the time, hold every chat on that account until then and start again. A chat ended by a usage limit or an unreachable server is not a failed try of its film. The first stop came four minutes before its reset.

> **Batches.md.** When a chat stops at a usage limit, the supervisor reads the reset time from the message, holds every chat on that account until then and starts again. A stop at a limit is not a failed try.

*Before a limit.* A chat cut off in the middle costs the most, because the next one starts from the files without the reasoning. One five-hour allowance held about three or four Opus films from script to first cut (Estimate, [answer 3](#3-can-more-productions-run-at-once)). Five at once therefore needs the work split across both accounts, for example scripts and briefs on one and film making on the other, as the batch ran after 08:45. Picking up the same chat after the reset would keep its reasoning. That was not tried in this batch.

**3. Cheaper production, and a review movie that stays put.** `house/batch-settings.lua`, the standing questions and the batch vocabulary are among the 466 files whose change makes a finished movie due again, and none of them can change a frame. At 08:45 the switch to Astra edited the settings file, and six finished movies were drawn and checked again for 67 minutes on the two slots the four new films needed. Take the three batch files off that list. Then, when sources did change but the edit and the sound did not, compare before drawing again. Part 62's second copy differed slightly in 82 of 1,793 frames by the supervising chat's own comparison, and so carries a new SHA-256. (Not established: why. It was not measured again for this audit.) That deserves a look by itself, because the owner's approval names one exact file.

**4. Cheaper and steadier production.** `gia batch revise` takes one film and lives as long as whoever called it. The supervising chat started six as background commands of its own turn. A second copy of the owner's note interrupted that turn and stopped the first after six seconds. Four more were terminated after 458 to 1,378 seconds of work and started again. (Not established: what sent the signal. No film transcript holds a kill command.) Once the chat started them detached, none stopped. Let `gia batch revise 61-66` take a range with notes for each film, run under the batch supervisor like first cuts, and pick up a stopped round. Add a finishing step for a film whose chat ended after its last edit: prepare, draft, full copy, the fresh look and the gate, which is what the supervising chat typed by hand for Parts 58, 60, 61 and 62. The supervising chat did all of this on the owner's order for the night, which was to finish all ten films and overwrite nothing. Commands that pick up where they stopped and keep earlier versions themselves would spare the 41 GB of safety copies it made to be sure, and most of its 88.9M input.

**5. Fewer notes.** The producer's page for each film is where the hidden cause was ordered: "Start with an impossible total", "Let a visible detail do the explaining". PRODUCING.md asks for "where to look for the idea, in 12 to 90 words" and says nothing about how plain it must be. The owner wants directions and not finished plots, and the wording below keeps that.

> **PRODUCING.md, for `direction`.** Name the place, who wants what and the comic trouble in plain words, and leave the telling to the writer. Don't ask for a riddle opening, a hidden cause or a detail that has to explain the story by itself.

Step 7 of the same page already asks the producer to tell the owner what each film tries out. That night's reports did not. Let GIA print the plan's own line for an experiment on the film's review packet, so it reaches the owner with the movie whoever reports.

**6. Cheaper production.** A draft refused as stale tells the agent to run `gia build N prep` and try again. Part 61 was refused six times in an hour. Let the draft run prep itself when it is stale. The mouth and eye tests run on the finished pixels today, so a full copy of two to six minutes is drawn before they can fail. Run both on the draft for every shot whose cues or code changed since the last passing draft, and keep the final tests. The audits of Parts 37 to 41 and 42 to 46 asked for the mouth half, and jumps, the other half of that advice, are now caught in the draft 8 times of 8.

**7. Steadier production.** Five films at once is the owner's setting, and it held. While five chats wrote and rehearsed nothing queued, and with five in production between 06:00 and 08:08 render jobs queued for 5 minutes in all. The trouble came when six salvages ran together, started by hand outside the supervisor's limit. Let salvage rounds run under the same limit of five, which row 4 does, and put previews and rehearsals inside the slots, because 2,326 of them ran outside any queue on the same 8 cores. Leave the two render slots as they are. (Not established: whether a sixth film ever pays. A trial of the same films at five and at six would show it.)

**8. A more capable crew.** The owner likes a gun moment in every film, and it is the one action the films still build from parts. Make it one ready action: draw, aim, kick and holster, with a shot sound that sits right against the flash. Add `at`, `go` and `during` to the house timing helpers under those names, since six or seven films copied them from each other. Let the ready-made radio stop and return more than once and keep its place in the song, as Part 57 needed. Give the films of one batch a shared shelf for small props, so reading glasses are built once. The director still chooses the moment, the framing and the song.

**9. Cheaper audits.** The batch already knows every chat it starts. Let it write each one, with its job, its try number and its backend record, into the sessions registry as it goes, revisions and salvage included. Teach the search that "Continue … Part N" is production and that a prompt saying "like Part 57" does not belong to Part 57. Say "not recorded" where Goose keeps no cost or model, as for every Claude chat, where the table now shows $0.00. Find the release when it happened outside a film chat, and repair the programming share that came out above 100% for three films. The registry block for this batch is in [how the records were found](#how-the-records-were-found), ready to be added when the owner asks.

**10. The owner's decision.** The switch at 08:45 was made in the middle of a batch because Opus had run out, and it needed a code edit, changed tests and a rebuild. Two things would make the next choice easier. Put the provider and model of each job in the batch settings, outside the movie's fingerprint, so a switch is one line and redraws nothing. And test the one thing the records cannot answer, which model writes the script the owner follows the first time: in one batch give half the scripts to each writer, with the same directions, the same film-maker and the same story check, and count the films approved without a story note. On cost and reliability the records are already clear ([answer 1](#1-claude-against-gpt-63-astra)).
