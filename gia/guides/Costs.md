# Time and tokens by command

This benchmark covers the 31 commands available during the original comparison. Of the 34 commands registered in `app/Parts.cs` on January 1, 2027, only `library`, `storage` and `cleanup` lack timings here. See `./gia help` for the current list. Each example gives the words after `./gia`. The last column names the extra choices inside that job. “None” means there is no separate strategy to choose. The scenario column gives examples covering the command or its shared work. Where a command has only lower-level tests, the table says so. The 46 originals about policy or observations stay as reading.

**Starting GIA.** In 13 alternating pairs after one warm-up pair, `./gia help --quiet` took 43.55 ms and returned about 14 tokens. `./gia help --json` took 50.15 ms and returned about 892 tokens. Looking up a film, reading its evidence or making a map takes longer. See `.golden/Speed/startup.py`.

I timed fresh command processes on this laptop after building once. Each row gives the median of three invocations following one warm-up. Times include launching the program, reading files and writing the answer. Some examples ask for the plan with `--dry-run`, which avoids starting the job. [These are the actual movie times](Speed.md). A new drawing cache, a busy graphics card, a large archive or a queue can all change the wait. `HASH` is the complete SHA-256 printed for the candidate.

All these calls used **zero tokens from an outside chat service**. They ran locally, with external services off. Long answers take up space in a chat. The column headed “Reply” estimates its size in tokens, using the same rule as GIA’s source map. It counts one token per six letters, three digits or one punctuation mark, rounding each word up, plus line endings. It includes any text on the error stream. The model used by a chat can count differently.

| Example | Seconds | Reply | Example scenarios or other tests | Other choices |
|---|---:|---:|---|---|
| `batch ask "goon_first <= 5"` | 1.652 | 143 | BATCH01–07 | chat runner for production |
| `build 56 workprint --dry-run` | 0.190 | 43 | B01, B06–B08 | voices, listener, drawing, encoder, workers and checks |
| `check 56 --dry-run` | 0.190 | 41 | C01–C05, C07–C08 | checks |
| `convert 56` | 0.162 | 74 | unit and archive tests | none |
| `direct 56 shot shoe` | 1.716 | 68 | R01, R13–R19 | drawing and worker settings for previews |
| `doctor` | 4.058 | 444 | O09 | lists all |
| `evidence 56 --history` | 0.086 | 247 | R04, V07 | none |
| `explain engine-stale --episode 56` | 0.419 | 124 | O07, V10 | none |
| `fork 26 --dry-run` | 0.150 | 190 | P08–P11 | none |
| `gate 56 --sha HASH` | 2.682 | 282 | V10, V11, R29 | checks |
| `geometry --cast M` | 0.625 | 35 | unit tests | drawing path |
| `help review` | 0.096 | 200 | O08, GUIDE01 | command list |
| `index find fern` | 0.268 | 47 | HIS01–05 | video platforms on refill |
| `inspect house/drawing.lua --outline` | 0.191 | 187 | O08 | none |
| `lint 56` | 2.868 | 63 | O09 | none |
| `listen tone.wav tone.wav --ours --ask "Any difference?"` | 0.316 | 126 | R06, R08–R10, Hearing04 | hearing judge or local listener |
| `look 56 --tell` | 0.130 | 38 | R20–R25, R27–R30 | viewer |
| `metrics --audit 42-46` | 7.459 | 309 | O10, O18–O22, O29 | session readers |
| `new 26 --dry-run` | 0.149 | 190 | P08–P11 use the shared code | none |
| `numbers history` | 0.173 | 61 | NUM01–08 and retry tests | three video platforms |
| `prepare 56 --dry-run` | 0.196 | 43 | B02 | voices, listener, drawing, encoder, workers and checks |
| `prompt audit` | 0.136 | 42 | O17, O22 | none |
| `ratchet 56` | 1.328 | 196 | O12 | none |
| `reference find poster` | 0.176 | 77 | FOLDER03 | none |
| `release 56 --status` | 0.099 | 83 | L02–L14 | checks |
| `review 56 --frame 39` | 1.055 | 105 | R01, R03 | hearing judge on request |
| `save 19 prep` | 0.327 | 40 | unit tests, O11 is a document | none |
| `status 56 --brief` | 1.406 | 121 | O07 | none |
| `stop 26` | 0.079 | 31 | O05 | none |
| `verify 56 --dry-run` | 0.265 | 102 | V01–V05, V07–V14 | checks |
| `workshop map --check` | 1.319 | 33 | map tests, SHOP01–SHOP02 for cycle | all film choices on cycle |

## What these calls include

* Film 56 had a complete review cut. `status` and `gate` check its evidence. A side-by-side movie in `masters` is separate from a released master. `release --status` asks where delivery stands. It gives no approval.
* `convert` checked a previously converted Part 56 in a disposable project. `save` retried a failed milestone in a local test repository with a changed script each time. `stop` examined an idle number in that project. No job was killed for timing.
* `look --tell` reads existing advice. `listen` compared two copies of the same one-second tone, so it could answer without asking a judge. Live reviews and the writing and production chats cost whatever the outside service reports. I did not start any of them to time this test.
* A graphics test, a fresh probe of the model or a check on another program can take longer than a plain command. [The hearing tests](Listening.md) include their own processor and elapsed times.
* The script here was `.golden/Speed/fees.py`. Its private results in `.work/Costs/commands.json` contain only timings, counts and names of these tests. The table contains no personal analytics.

## The batch commands

The following trial uses 52 fictional films. It is safe to repeat. The film command, chats, reviewer and media programs are stand-ins here. The main program, scheduling, restarts, checks on the plan, matching, pages and report are real. No account was opened. The two simulated films took 1.90 s together from resume to the report, with one chat at a time. For the cost of making a real film see [Speed](Speed.md). A real run has separate time and token costs for each outside chat.

The test ran once to check the setup and three more times in new projects. Each row gives the median over the last three. Times for starting or stopping cover the request. A wait ends on the next change. The numbers remain stored locally. The refresh step did no collection. The chat runner can be changed for run, produce, revise and describe. All the other choices are in the film command or rules. See [the batch scenarios](../specs/features/17_batches.feature) and the Batch and StudioWorkflow tests for individual commands.

| After `gia batch` | Seconds | Reply | What the test did |
|---|---:|---:|---|
| `status` | 0.247 | 175 | Read the age of the data and list active batches |
| `learn` | 0.451 | 171 | Link the films to the posts and write both pages |
| `ask` | 0.269 | 188 | Compare early and late use of a word |
| `film` | 0.214 | 591 | Read one film’s plans and results |
| `stories` | 0.089 | 543 | List all 52 stories |
| `posts` | 0.229 | 10,050 | Read the long list with --all |
| `link` | 0.152 | 40 | Propose a reason for a match |
| `confirm` | 0.161 | 27 | Record the choice in the test project |
| `reject` | 0.115 | 29 | Reject that match in the test project |
| `question` | 0.137 | 37 | Save a comparison to repeat when learning |
| `replay` | 0.436 | 78 | Show what the evidence said five days earlier |
| `refresh` | 0.116 | 91 | Recognize old readings, return 5 and ask for newer ones |
| `prepare` | 0.478 | 1,873 | Reserve two numbers and write the empty plan |
| `check` | 0.163 | 142 | Check both story directions and write the assignments |
| `run` | 0.268 | 64 | Start both stories under one supervisor, then disconnect |
| `watch` | 0.210 | 52 | Wait for the next change in the restarted batch |
| `stop --now` | 0.103 | 33 | Ask the supervisor to stop immediately |
| `run again` | 0.232 | 64 | Resume the unfinished plan |
| `drop` | 0.137 | 42 | Give up a separate unstarted plan |
| `report` | 0.181 | 662 | Check where the two review files are and print the report |
| `produce` | 0.305 | 14 | Take a third film from writing through the look for broken poses |
| `revise` | 0.180 | 14 | Give that third film a note |
| `describe` | 0.242 | 20 | Request a fresh description for it |

The rows for `prepare`, `check` and `produce` were measured on the earlier batch routine, which is retired. Ten films now start with `gia batch ten`.

The private trial script is `.golden/Speed/batch.py`. The question in the first table uses this installation’s saved history.

## Video numbers

The first four rows time separate offline commands using a private copy of the saved files. The last four time the command inside the running program. A test supplied the old downloads and tables in place of Firefox, so they include reading, matching, the report and saving it. **They exclude waiting on the desktop and the sites.** I did no live collection. All three platform readers can be changed in the command registry. [The numbers scenarios](../specs/features/18_numbers.feature) and tests cover all six actions.

| After `gia numbers` | Seconds | Reply | What the test did |
|---|---:|---:|---|
| `history` | 0.0608 | 61 | Read which days and channels have reports |
| `report` | 0.0620 | 3,735 | Print the most recent saved report |
| `path` | 0.0592 | 53 | Print the most recent folder |
| `reindex` | 0.4409 | 37 | Rebuild all the private SQL tables |
| `daily` | 0.0637 | 3,816 | First report of the day, with three saved sets of exports |
| `daily again` | 0.0003 | 3,749 | Read the completed day with no new requests |
| `pull --platform instagram` | 0.0578 | 3,807 | Replace one reading and reuse two earlier ones in a fresh folder |
| `pull` | 0.0679 | 3,816 | Give the whole day a new folder and repeat every channel |

Times are medians of three runs after one warm-up. The complete-day reply was short to produce because the file was already there. Its text is still the entire report. The replay verified each report and table against the original bytes. See `.golden/Speed/video_fees.py` and `.work/Desktop/Replay`.

## History, workshop and build commands

The history commands have [five scenarios](../specs/features/16_index.feature). The SQL index is disposable. The refill here is timed with all 56 movies and the two private collections. The map has tests for stale and unsafe paths and for the size limit. The [workshop scenarios](../specs/features/19_workshop.feature) cover rehearsal and evidence reuse. A rehearsal uses the same changeable drawing, checking, listening and encoding parts as a normal film. Changing a platform reader can affect what a refill includes. There is no extra choice for the map. The [fresh chat scenario](../specs/features/21_guides.feature) tests access to help when the film examples are out of reach. That choice is part of help. The local transcription example uses the configured listener. Scenario Hearing04 tests this form without contacting the hearing judge.

The launcher handles bootstrap, publish-numbers and test. These have installation and replay checks in place of Gherkin scenarios. They have no interchangeable parts of their own. The test row gives a full proof run, including the preliminary machine check, result checks and doctor. The reply estimate for that row covers the test command alone. The test suite uses fake outside services. These checks include no human time or outside chat service tokens.

| After `./gia` | Runs | Seconds | Reply | What happened |
|---|---:|---:|---:|---|
| `index status` | 3 | 0.210 | 41 | Count releases and timed events. |
| `index refill` | 3 | 6.712 | 63 | Verify the movies, refill the film search and private video data together. |
| `index find fern` | 3 | 0.218 | 47 | Find the first frame of a relevant shot. |
| `index film 56` | 3 | 0.312 | 434 | Check the original master and show its card and paths. |
| `index frames 56 0,597,895,1790` | 3 | 6.725 | 89 | Decode the release and make a sheet of four frames. |
| `workshop map` | 3 | 1.157 | 32 | Build the shared source map and leave the current one untouched. |
| `workshop map --check` | 3 | 1.104 | 33 | Compare the shared map to the saved file. |
| `workshop map 56` | 3 | 1.096 | 2,840 | Print the shared map with the film’s own functions. |
| `workshop cycle 56` | 1 | 158.973 | 122 | Make both cuts of House Rules in a temporary copy, repeat preparation and verify the movie. |
| `publish-numbers` | 1 | 19.877 | 151 | Create the self-contained desktop command and the local archive. |
| `bootstrap` | 1 | 99.662 | 268 | Build the command, native library, tests and desktop package using cached dependencies. |
| `test` | 1 | 504.040 | 2,054 | Run the full test suite with the four archive, vector, listening and video options enabled. |
| `help audio.add --no-films --json` | 3 | 0.367 | 238 | Read a shared audio function without consulting other films. |
| `listen films/56/out/candidate.mp4@0:3 --local --json` | 3 | 1.082 | 458 | Transcribe the opening three seconds with the local listener, including word times. |

One run means one complete execution. For three runs, the table uses the median after a separate warm-up. The script is `.golden/Speed/other.py`. The [three timed pairs](Speed.md) are the comparison with Corner.
