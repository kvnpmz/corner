# The GIA command

`gia` claims, builds, checks and delivers a film. It also handles batches, video numbers, search, audits and maintenance. For the order of work see [Directing](DIRECTING.md#the-order-of-work). For what needs the owner’s approval see [the rules](CONTRACT.md).

Work in `/workspace/gia`. N stands for the number the owner assigned. M is another existing film. ID is a name from the film and SHA is the full SHA-256 of the exact file under discussion. Leave out square brackets around optional parts of commands. Write `./gia` here or use `gia` if the folder is on your path.

```sh
./gia help
./gia help review
./gia help batch ask
./gia help carry a tray
```

* [How commands behave](#how-every-command-behaves) · [Planning](#planning-and-starting) · [Making a film](#making) · [Looking and listening](#looking-and-listening)
* [Checking](#checking) · [Releasing](#releasing) · [After a batch](#after-a-batch) · [Batches, numbers and history](#batches-numbers-and-history)
* [Getting unstuck](#getting-unstuck) · [Reading shared code](#reading-shared-code) · [Working on the tool](#working-on-the-tool-itself)

## How every command behaves

* It works on the film or batch you name. The index, reports and studio-wide commands describe their wider scope.
* The digest ends with `RESULT` and `ok`, `running`, `fail`, `refused` or `error`, with elapsed time and the log path. A failure names the file, line and cause. If it happened on certain frames, its `look:` line is the command that shows them. Follow `NEXT`. `NEXT stop` means tell the owner.
* `--json` prints one object with the details, `--quiet` prints only the last line, and where offered `--dry-run` shows what a command would write.

| Exit code | Meaning |
|---|---|
| 0 | success, including an explicit detach or a requested stage reached with `state=running` |
| 1 | something it built or checked failed |
| 2 | the command was mistyped or a number is missing |
| 3 | a safeguard refused |
| 4 | something is missing on this computer, or a service is down |
| 5 | wait expired with work still running. JSON has `ok=false`, `result=running` and `state=running` |

**Long jobs.** Jobs wait up to 240 seconds by default. Use `--wait SECONDS` up to 280, or `--detach` or `--wait 0` to start and return. For movies, `--until drawing` and `--until movie` return at that stage. Repeat the same command without those options to join and collect the final result. `direct N take ID` and `direct N takes` also wait for an active audition without starting one. `./gia stop N` cancels queued or active work.

**Concurrent films.** Each episode keeps its own writer lock. In [gia.toml](../gia.toml) under `[limits]`, `voice_slots = 1` covers whole audition jobs, and `render_slots = 2` covers workprint, look, candidate and prepare with `--candidate`, including checks. Set a pool to 0 for unlimited work or 1–64 for a cap. Use the same configuration and lock directory across sessions. A queued job shows the current holders in `status N --brief` and fails after `queue_timeout_seconds` (default 1800, range 1–86400). A client timeout leaves the job alive. Previews and ordinary prep stay independent.

**Local recognition.** `transcribe_slots = 0` leaves local alignment and transcription unlimited. Set it to 1–64 to share that many slots across auditions and movie checks. Only batches that need the model wait. Repeated inputs within a batch share the answer. The configured listener is Nano on Vulkan. Only an explicit change to `backend = "cpu"` switches it to the processor. Synthesis and the three advisory listening places are independent. A verification step’s timeout includes its nested waits.

**Mesh checks.** `sizing = "current"` uses half the visible processors. The experimental `"quota"` uses half the available CPU budget. Both use at least one worker and at most six, bounded by the budget and useful work. `cpu_threads = 0` detects capacity from the host, affinity, effective CPU set and accessible cgroup quotas. A value from 1 to 4096 can lower the budget. `mesh_workers = 0` follows the strategy, 1 selects serial checks, and 2–6 requests a bounded count. Production drawing keeps its required pipeline. See [measurements](Speed.md).

`./gia doctor --json` shows the resource decision. Job records and `out/checks/cli/events.jsonl` include timings and bounded activity counts without recordings or transcripts. Preparation tests the encoded mix before drawing a whole cut. Fix reported levels and repeat the same command. Beat previews remain available.

Logs are in `films/N/out/checks/cli/`. Read the digest first. It usually has all you need.

## Planning and starting

| Command | What it does |
|---|---|
| `./gia prompt write` | prints the message that starts a writing chat, which works from [Writing episodes](WRITING.md). It takes no episode number |
| `./gia prompt plan N` | prints the message that starts a planning chat, naming the picked script if `films/N/script.md` or the earlier `scripts/partN.md` is waiting. `--decision "..."` adds something the owner has already decided |
| `./gia prompt save N FILE --title "Late Bus"` | builds `films/N/brief.md` from the planner's file, which holds only the "This film" part. It adds the shared instructions, claims the number and refuses unfinished placeholders, empty parts and paths of other episodes. The title can also come from a first line `# Goon Intelligence Agency • Part N • Late Bus` |
| `./gia prompt save N FILE --replace SHA` | revises a brief, also while the film is being made. SHA is the current brief's fingerprint, which `save` and `check` print, so a newer version is never lost by accident. During production the brief it replaces stays in the episode's `out/briefs/` |
| `./gia prompt check N` | says whether a number is free, planned, in production or released, and lists every problem in its brief |
| `./gia prompt produce N` | prints the message that starts production, once the brief is finished |
| `./gia prompt iterate N --notes "..."` | prints a fresh-chat handoff with the owner's words, current cut, story, fixed decisions, references, files, changes, warnings and recent review notes. `--notes @FILE` reads the notes from a file. Include earlier owner decisions that only exist in chat |
| `./gia prompt release N --sha SHA` | prints the approval for the owner to send. Printing it approves nothing |
| `./gia fork N` | claims the episode and creates its production records and a card with the brief’s title. It keeps the brief, needs no earlier film, finishes an interrupted start and restores missing production records. `--from M` also lists the extra checks Part M used and copies nothing |
| `./gia new N` | the same as `fork N` |
| `./gia status N` | where an episode stands, what comes next and whether that is up to the filmmaker or the owner. `--brief` is three lines. `--resume` helps an interrupted session recover the brief’s Fixed list, locked lines and shots with their frames, files changed since the last cut, open warnings and recent notes. `--watch SECONDS` waits for a change |
| `./gia stop N` | ends the job that is running, for example a build whose mistake you already see. The newest finished movie and the checks that passed are kept |

## Making

| Command | What it does |
|---|---|
| `./gia build N voices` | records every reading and transcribes it |
| `./gia direct N takes`, `take ID` | compares readings. For one line, shows measured or estimated take frames and the current pick's film frames when available |
| `./gia direct N takes --timing` | projects dialogue spans before locking. An asterisk marks take zero used for an undecided pick |
| `./gia build N approve` | locks the takes you picked. It doesn't approve the film |
| `./gia build N prep` | assembles scene, mix and subtitles without moving the main branch |
| `./gia direct N check`, `shot ID`, `actor ID` | tests the scene file, or shows one shot or one person |
| `./gia direct N compile` | writes the compiled scene without the mix |
| `./gia direct N preview ID` | renders one shot or gesture with sound |
| `./gia direct N rehearse 0,14,table` | draws up to sixteen frames of the scene as its files are now, beside a build if one is running. `--crop` cuts out a detail, and `--lens X,Y,Z,X,Y,Z,FOV` tries another camera |
| `./gia direct N rehearse table --captions` | samples overlapping captions and both sides of the cuts in named shots |
| `./gia direct N rehearse 75 --try ID=JSON --contacts` | compares the current pose with independent changes to a cue or `props.NAME` and reports mesh overlaps. Add `--draft` to rehearse from audition picks before lock |
| `./gia direct N rehearse table --motion` | scans one shot or range for jumps at draft size and returns up to eight pictures |
| `./gia direct N eyes table,reply` | samples encoded eye colour without a build. Warnings are advisory |
| `./gia reference find WORDS`, `./gia reference frames PART 90,910` | finds film card mentions and source leads, or displays labelled frames from a verified master |
| `./gia direct N where 0,14 --on M` | says where eyes, hands and props are, in metres and pixels, and by how many degrees each person looks past the others. `--at X,Y,Z` adds a point and `--bone foot.L` a joint |
| `./gia direct N trial 120:240` | checks eyelines, faces, overlaps, `checks.check` and `test_` functions. For `checks.constraints` run `./gia check N` after prep. Leave off the range for all shots. A range filters existing eyeline samples and the mesh sweep. [Reach and steady grips are sampled](Directing-Movement.md#looks-hands-props-and-walks) |
| `./gia direct N levels hook,120:150` | says how loud voice, music and effects are under each line of the last mix, and by how much the voice leads |
| `./gia direct actions` | lists every look, mood, grip, pose, gait and gesture the scene file can ask for |
| `./gia prepare N` | commits the episode's own sources, assembles the film and records the edit. In the workspace checkout the edit stays on disk and Git holds its SHA-256. See [recovery](MAINTENANCE.md#models-voices-and-textures) |
| `./gia direct N geometry 120` | shows geometry at one frame |
| `./gia build N workprint` | the early cut |
| `./gia prepare N --candidate` | prepares, renders the review movie, runs every check and writes the review packet |
| `./gia build N look` | renders the whole film at full size as a test, without making it the review movie |
| `./gia build N models` | tests posed figures in Blender |

`./gia direct actions --json` returns named gesture fields, for example `"nod": {"controls": {"pitch": 6}, "rise": 5, "fall": 8}` under `actions`. Readers of the old positional arrays should use these names. The former width slot is absent. `cues` gives settings and choices for the six scene verbs and idle.

In `./gia direct N take ID --json`, each reading keeps its `words` pairs of `[take frame, written word]` and its `silent` intervals. `word_source` is `measured`, `estimated` or `unavailable`. When the picks through this line can be placed, the selected reading also has a `placed` map from names such as `that.2` to film frames.

A build reuses finished work whose inputs haven't changed, so repeating one is safe. A new review movie never overwrites the last one. The old one moves to `out/versions/`.

GIA also makes recovery copies after `approve`, `prep`, `workprint` and `candidate`. These are private local Git references. They leave the current branch and anything staged alone. If that separate save fails, use the `NEXT` command. For example `./gia save N prep` repeats the save without remaking the mix.

## Looking and listening

`./gia review N` looks at the review movie, or another cut inside this film’s `out` with `--movie PATH`. Use `--movie films/N/out/work/early/night/workprint.mp4` for the early cut. GIA looks beside it for its records. If needed, supply the matching `--board FILE` and `--checks FILE`. When a build finishes, review of `candidate_N.mp4` needs a matching `candidate.sha256` and passing checks, even with `--movie`. See [how to inspect a failure](Directing-Review.md#look-at-your-work).

| Option | Shows |
|---|---|
| `--overview` | the middle of every shot |
| `--shot ID` | the start, middle and end of one shot |
| `--frames 2,30:55:2,table` | frames, ranges that leave out their end, and shots by their ID |
| `--frame F` | one frame at full size, with nothing drawn on it |
| `--motion` | the most and the least movement, with neighbouring frames |
| `--jitter` | rapid back-and-forth movement by shot. Camera moves and effects count too, so look before you worry |
| `--changes --compare previous` | what differs from the last saved review movie, or from a movie you name |
| `--contacts --events FILE` | moments you list as `[{"id": "touch", "frame": 12}]` |
| `--speech` | suspicious lines and long pauses as clips, on a page to open in a browser |
| `--line ID,ID` | the lines you name, including ones that passed |

For `./gia review N --contacts --sheet`, supply your own list of frames in `films/N/out/contacts.json`. Give `--events FILE` to use a different list. GIA does not make that file. To measure how far two shapes overlap at a frame, use `./gia direct N rehearse 75 --contacts`.

Add `--sheet` for one labelled picture of up to sixteen frames, `--crop X,Y,W,H` for a detail and `--page 2` for the next sixteen. A sheet is never larger than about 720 by 1280 pixels, so few frames are shown large and many small. `--wide` doubles that. `--listen` adds the listener's advice to `--speech` and `--line`, and `--ask "QUESTION"` puts a question of your own to each line you name.

`./gia listen FILE --local` transcribes one file on this computer. `FILE@12:14.5` selects a portion in seconds. With `--json` it includes word starts. See [the listening guide](Directing-Review.md#listen-to-it) for how far to trust it.

`./gia listen FILE --ask "Where does the music mask the voice?"` asks an outside service to listen. Use clips FFmpeg can read, up to six and three minutes in all. `--choices sung,spoken` offers fixed choices for one. `--effort` can be `low`, `medium` or `high`. `--fresh` ignores saved answers. Reference footage is always refused. `--ours` is only for sound made by this studio in a place that cannot show its origin.

Follow [the rules for outside review](CONTRACT.md#the-filmmaking-agents-workspace). The command uses Codex to ask in a fresh chat without tools or file names. GIA never needs a sign-in file from you. Three places are shared. The command shows the seconds to be sent, `sent=` at the end and the weekly usage when available. It keeps answers in `.build/listening/answers/` and questions about a running film in `out/checks/listening.jsonl`. A new build, verification and release can all run without this service. If the service fails, record what could not be heard.

`./gia look N` has a chat that didn't make the film look for broken bodies and clothes in the review movie. It gets one small picture for every second of every shot and [one page of instructions](viewer.md), but no tools and no film number. If a fault shows in only one picture, the viewer looks again at the frames around it. What lasts less than a third of a second is only written down.

| Option | What it does |
|---|---|
| `--fine 1 "REASON"` | says why finding 1 needs no repair. The owner gets to read it |
| `--repair` | prints the message for a chat that repairs what is broken |
| `--tell` | prints what the owner should know, without looking. `./gia gate N --sha SHA` prints it too |
| `--movie FILE` | looks at another cut of the film and keeps nothing. `--by WHO` chooses who looks |

Claude looks first, then the configured OpenAI viewer if Claude cannot look. The command says how many pictures it will send and to whom. Only movies made by the studio may go. The command uses the saved result for the same candidate. Answers stay in `out/checks/viewing.jsonl` and full-size places to inspect in `out/work/viewer/`. Exit code 1 means a problem was found and 4 means nobody could look. The filmmaker still watches the full movie.

`./gia evidence N` reports what was measured on a movie. `--packet` writes the review packet again. `--history` lists what every round of checks found, newest last, also for a released film. `--check-audio` tests loudness, peaks and sync. `--snapshot LABEL` saves the reports and `--archive-iteration LABEL` saves the movie, and neither overwrites an old label. `--check-delivery` and `--check-archive` test a released film.

`./gia ratchet N` measures a movie beside a released one. It uses the nearest earlier film whose record verifies and says which it chose. `--against M` picks another. It is information and never blocks a release.

## Checking

`./gia prepare N --candidate` runs the full production checks for you. Use them alone while you work on a problem.

| Command | What it does |
|---|---|
| `./gia check N` | tests the logic of the scene, with invented changes of timing. `--deep` tries more of them and compares pictures. `--replay` repeats saved failures for diagnosis and never counts as a pass |
| `./gia verify N` | runs every check on the current movie and stops at the first failure. Results are reused only while the inputs, tools and evidence still match |
| `./gia verify N --only standard,episode` | leaves out the checks that need a review movie |
| `./gia verify N --changed` | a quick pass for development. It never counts for a review movie |
| `./gia verify N --full` | repeats everything from scratch |
| `./gia lint N` | checks an episode's structure, including the shared guides and map. `--strict` fails on a problem |

[The scene checker](Scenes.md) explains what `check` tests and how to add rules.

**Tests of your own.** Put `check(play)` or named functions such as `test_cut(play)` in `checks.lua`. An assertion should explain what went wrong. A test can return a short success message. GIA warns about a named test that says nothing. To require an extra review of the finished picture, give `reviews={glass=true}` and a function `review_glass(play,movie)`. Never turn off a compulsory review. Read `./gia verify N --dry-run --json` to see names, groups and what would run. Give each test you want listed a name in the file, as in `function checks.test_cut(play)`. Tests named in a loop run inside the production checks.

If a test always gives the same answer for the same files, declare its other inputs and outputs so `--changed` can reuse it. For this example the test reads no extra file and has no output.

```lua
checks.verify={test_cut={inputs=array{},outputs=array{},gpu=false}}
```

List any additional files by path relative to the film and set `gpu=true` when the test uses the graphics chip. Leave out a test that depends on anything live. For how to measure a hand meeting a prop or a sound meeting a frame see [Extra checks](Directing-Checks.md#extra-checks).

## Releasing

See [the release rules](CONTRACT.md#release). Only the owner can approve the exact movie, in chat, with its full SHA-256. Keep a separate backup of the delivered MP4. It stays out of Git. The release tag points to the commit with its card and check record. The film stays in its own folder. GIA also leaves a copy as `to-post/partN.mp4` for the owner to upload and delete.

| Command | What it does |
|---|---|
| `./gia gate N --sha SHA` | Last check before the owner sees the film. Confirms the movie, fingerprint, packet, notes, card and readiness to release. |
| `./gia release N --preflight` | Lists what would prevent release without approving anything or changing the film. |
| `./gia release N --sha SHA` | After explicit owner approval, completes five steps in order. Approve the named file, promote it without changing a byte, verify, finish the card and deliver. Repeat the same command to resume after an interruption. |
| `./gia release N --status` | Shows progress and how to continue. |
| `./gia release N --withdraw --sha SHA` | Only on the owner’s word and only before the movie reaches `masters/`. This keeps the record and reopens the film. |

For recovery use the same SHA. The names for `--from` and `--until` are `approve`, `promote`, `verify`, `card` and `deliver`. Follow `NEXT`. If the fingerprint differs, stop and tell the owner. No command can give the owner’s permission for them.

## After a batch

| Command | What it does |
|---|---|
| `./gia prompt audit 42-46` | prints the message that starts an audit chat, which works from [Auditing a batch](AUDITING.md). Without a range it takes every film released since the last audit. It refuses while one of them isn't released, and says how far a report that was started has come |
| `./gia metrics --audit 42-46` | measures these films and the batch before them from their own records, in a few seconds. It prints a table, and writes a log of each film and a filled-in report to the cache folder. No film, chat or record changes. `--draft` also puts that report in `benchmarks/`, unless there is one already. `--against 37-41` compares with another batch, and `--json` gives every number |
| `./gia metrics --discover N` | lists the planning, production and helper chats of one film |
| `./gia metrics --episodes 42-46` | compares films listed in `metrics/sessions.toml` with the first baseline. `--write` adds them to `metrics/episodes.jsonl` |

## Batches, numbers and history

| Command | What it does |
|---|---|
| `./gia batch prompt` | Prints the message that starts the next ten films. Give ten numbers to choose them yourself. |
| `./gia batch ten PARTS --dry-run` | Checks capacity and the ten numbers without reserving them. Without `--dry-run` it plans and makes the ten films through review. |
| `./gia batch status` | Shows progress, freshness and where a batch stopped. [Making a batch](Batches.md) covers all the actions, recovery and feedback. |
| `./gia batch learn` | Matches posts to earlier releases and writes the two pages of advice from saved readings. |
| `./gia batch ask --traits` | Lists questions to investigate. See [Producing](PRODUCING.md) before starting an actual batch. |
| `./gia numbers` | Collects missing channels for today in the background on the host PC. It needs Firefox, geckodriver and the signed-in profile. Follow [Desktop](Desktop.md) first. |
| `./gia numbers history` | Shows the attempts and coverage saved locally. `report`, `path` and `reindex` also work offline. `daily` and `pull` use headless Firefox. |
| `./gia index status` | Shows the counts of films, shots and spoken lines. |
| `./gia index refill` | Rebuilds the film search and the private numbers index from saved files. |
| `./gia index find WORDS` | Searches lines, scripts, cards and shots. Limit it with `--episode N`. |
| `./gia index film N` | Shows a released card and where to find the files. |
| `./gia index frames N 0,55` | Makes a labelled sheet from the released master. |

With `index find`, `index film` or `index frames` add `--local` for GIA releases only. See [release history](history/README.md) for older records and backups.

## Getting unstuck

| Command | What it does |
|---|---|
| `./gia explain "the message"` | the cause of a known failure and what is safe to do about it. With `--episode N` it looks at the film first and says whether the failure is true right now, or which one to repair before it. `-` reads the message from standard input, and no message at all lists every failure it knows |
| `./gia status N --resume` | fixed details, references, timeline, changes, warnings and notes. Add `--brief` to omit the timeline |
| `./gia save N prep` | tries again to make a local safety copy of the sources, if a preparation said it couldn’t. Give the named step from the warning |
| `./gia doctor` | what this computer can do right now, the free disk space and the jobs that are running |

## Reading shared code

`./gia help directing` lists sections of [Directing](DIRECTING.md). `./gia help "Drawing the scene"` shows one section. `./gia help helpers` prints common calls. `./gia help house/drawing.lua` lists a module. `./gia help drawing.ride` shows one function with examples. Use `./gia help carry a tray` to search the guides, shared engine and earlier films. For a fresh attempt use `./gia help audio.add --no-films`. The switch keeps the shared definitions, working guides and house examples and leaves out film sources and comparison reports.

`./gia inspect app/Ensemble/Hands.cs --symbol Hands.Touching` prints a function. `--outline`, `--summary` and `--imports` describe a file. `--callers NAME` looks for uses. The mark `~` means a match by name alone. `--changed` compares the file with Git or with `--base FILE`. Try `--page 2`, a larger `--budget` or `--if-sha PREFIX` to skip a page that has stayed the same. `./gia inspect --map N` adds this film to the shared overview.

## Working on the tool itself

The owner starts this job with `./gia prompt keep N`. Read [Maintenance](MAINTENANCE.md). The filmmaking agent works only on the current film.

* `./gia bootstrap` builds the studio from a clean local copy. `./gia test` runs the suite. `./gia publish-numbers` builds the self-contained desktop archive. See the [owner’s page](../README.md).
* `./gia workshop map --check` compares the current engine with `REPO_MAP.txt`. `./gia workshop map` refreshes the file. `./gia workshop map 56` prints it with Part 56. `./gia workshop cycle 56` exercises both cuts, verification and reuse on a temporary project.
* `./gia geometry --cast M` reports a fitted figure. `./gia geometry --cast D --path legacy --portrait --glb` draws and exports an earlier figure under `.build/geometry`.
* `./gia convert N` imports the script, named readings and cue tables of a released source from Parts 18–56. Use a separate project with the same number. It does not translate a film’s own movement, set, sound design or checks. Those need Lua. `./gia convert N --records` restores saved take choices and times for a translation. It cannot copy a release approval.
* `./gia reference render --style 18` and `./gia reference accept --style 18` both refuse. The approved shots come from a finished movie. Compare cuts with `./gia review N --changes --compare MOVIE`. Only the owner can accept a new [look](MAINTENANCE.md#the-look) in words.
* The project settings are in [gia.toml](../gia.toml). `--project DIR` selects a private project folder inside GIA with its own settings, film files, locks and evidence. Keep tests separate from actual productions. The studio command still runs from this checkout.
* [The list of parts](../app/Parts.cs) names the commands, listener and checks. [Reporting](../app/Parts.Reporting.cs) contains viewer choices and command descriptions. `./gia doctor --json` reports the choices. The command files are in `app/Commands`. The repair advice is in `app/Catalog`. The release checks are in `app/Release`. Audit calculations are in `app/Audit` and the report form is [here](AuditReport.md).
* [The fresh viewer’s instructions](viewer.md) describe what to look for. Test changes to that viewer on known faults. The four discarded versions of Part 53 should be called broken and the released one should pass. Tests use a stand-in. A live comparison needs explicit permission under the rules.
