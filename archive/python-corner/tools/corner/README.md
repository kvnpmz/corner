# The corner command

`corner` does the repeatable parts of making a film: claiming an episode, building, checking, looking, listening and releasing. This page lists every command. The order to use them in is in [Directing](../../corner/DIRECTING.md#the-order-of-work), and what must never happen is in [the rules](../../corner/CONTRACT.md).

```sh
cd /workspace/archive/python-corner/corner
export PATH=/workspace/venv/bin:$PATH
corner help              # every command
corner help review       # one command, with examples
corner help carry a tray # anything else: guides, shared functions and earlier films
```

N is the episode number. M is another one.

## How every command behaves

* It works on the episode you name and on nothing else.
* The digest ends with `RESULT` and `ok`, `running`, `fail`, `refused` or `error`, with elapsed time and the log path. A failure names the file, line and cause. If it happened on certain frames, its `look:` line is the command that shows them. Follow `NEXT`. `NEXT stop` means tell the owner.
* `--json` prints one object with every detail, `--quiet` prints only the last line, and `--dry-run` shows what a command would write.

| Exit code | Meaning |
|---|---|
| 0 | success, including an explicit detach or a requested stage reached with `state=running` |
| 1 | something it built or checked failed |
| 2 | the command was mistyped or a number is missing |
| 3 | a safeguard refused |
| 4 | something is missing on this computer, or a service is down |
| 5 | wait expired with work still running. JSON has `ok=false`, `result=running` and `state=running` |

**Long jobs.** Jobs wait up to 240 seconds by default. Use `--wait SECONDS` up to 280, or `--detach` or `--wait 0` to start and return. For movies, `--until drawing` and `--until movie` return at that stage. Repeat the same command without those options to join and collect the final result. `direct N take ID` and `direct N takes` also wait for an active audition without starting one. `corner stop N` cancels queued or active work.

**Concurrent films.** Each episode keeps its own writer lock. In [corner.toml](corner.toml) under `[limits]`, `voice_slots = 1` covers whole audition jobs, and `render_slots = 2` covers workprint, look, candidate and prepare with `--candidate`, including checks. Set a pool to 0 for unlimited work or 1–64 for a cap. Use the same configuration and lock directory across sessions. A queued job shows the current holders in `status N --brief` and fails after `queue_timeout_seconds` (default 1800, range 1–86400). A client timeout leaves the job alive. Previews and ordinary prep stay independent.

**Local recognition.** `transcribe_backend = "vulkan"` runs [Nano](../../../../tools/nano/README.md) on the graphics chip, `"cpu"` runs it on the processor. It never changes by itself. If the chip fails, the build stops, and `corner doctor` names the chip Nano is really on. `transcribe_slots = 0` leaves transcription unlimited. Set it to 1–64 to share that many slots across auditions and movie checks. Only batches that need the model wait. Repeated inputs within a batch share the answer. Synthesis and the three advisory listening seats stay independent. A verification step’s timeout includes its nested waits.

**Mesh checks.** `sizing = "current"` uses half the visible processors. The experimental `"quota"` uses half the available CPU budget. Both use at least one worker and at most six, bounded by the budget and useful work. `cpu_threads = 0` detects capacity from the host, affinity, effective CPU set and accessible cgroup quotas. A value from 1 to 4096 can lower the budget. `mesh_workers = 0` follows the strategy, 1 selects serial checks, and 2–6 requests a bounded count. Production drawing keeps its required pipeline. See [measurements](../../corner/benchmarks/RESOURCE-FOLLOWUP.md).

`corner doctor --json` shows the resource decision. Job records and `checks/cli/events.jsonl` include timings and bounded activity counts without recordings or transcripts. Preparation tests the encoded mix before drawing a whole cut. Fix reported levels and repeat the same command. Beat previews remain available.

Logs are in `episodes/partN/checks/cli/`. Read the digest first. It usually has all you need.

## Planning and starting

| Command | What it does |
|---|---|
| `corner prompt write` | prints the message that starts a writing chat, which works from [Writing episodes](../../corner/WRITING.md). It takes no episode number |
| `corner prompt plan N` | prints the message that starts a planning chat, naming the picked script if `scripts/partN.md` is waiting. `--decision "..."` adds something the owner has already decided |
| `corner prompt save N FILE --title "Late Bus"` | builds `episodes/partN/PROMPT.md` from the planner's file, which holds only the "This film" part. It adds the shared instructions, claims the number and refuses unfinished placeholders, empty parts and paths of other episodes. The title can also come from a first line `# The Corner • Part N • Late Bus` |
| `corner prompt save N FILE --replace SHA` | revises a brief, also while the film is being made. SHA is the current brief's fingerprint, which `save` and `check` print, so a newer version is never lost by accident. During production the brief it replaces stays in the episode's `checks/briefs/` |
| `corner prompt check N` | says whether a number is free, planned, in production or released, and lists every problem in its brief |
| `corner prompt produce N` | prints the message that starts production, once the brief is finished |
| `corner prompt iterate N --notes "..."` | prints a fresh-chat handoff with the owner's words, current cut, story, fixed decisions, references, files, changes, warnings and recent review notes. `--notes @FILE` reads the notes from a file. Include earlier owner decisions that only exist in chat |
| `corner prompt release N --sha SHA` | prints the approval for the owner to send. Printing it approves nothing |
| `corner fork N` | claims the episode and installs its starter files, including a card with the brief's title. It keeps the brief, needs no earlier film, finishes an interrupted start and puts back a lost starter file. `--from M` also lists the extra checks Part M used and copies nothing |
| `corner new N` | the same as `fork N` |
| `corner status [N]` | where an episode stands, what comes next and whether that is up to the filmmaker or the owner. `--brief` is three lines. `--resume` is all a session needs after an interruption: the brief's Fixed list, locked lines and shots with their frames, files changed since the last cut, open warnings and recent notes. `--watch SECONDS` waits for a change |
| `corner stop N` | ends the job that is running, for example a build whose mistake you already see. The newest finished movie and the checks that passed are kept |

## Making

| Command | What it does |
|---|---|
| `corner build N voices` | records every reading and transcribes it |
| `corner direct N takes`, `take ID` | compares readings. For one line, shows measured or estimated take frames and the current pick's film frames when available |
| `corner direct N takes --timing` | projects dialogue spans before locking. An asterisk marks take zero used for an undecided pick |
| `corner build N approve` | locks the takes you picked. It doesn't approve the film |
| `corner build N prep` | assembles scene, mix and subtitles without committing |
| `corner direct N check`, `shot ID`, `actor ID` | tests the scene file, or shows one shot or one person |
| `corner direct N compile` | writes the compiled scene without the mix |
| `corner direct N preview ID` | renders one shot or gesture with sound |
| `corner direct N rehearse 0,14,table` | draws up to sixteen frames of the scene as its files are now, beside a build if one is running. `--crop` cuts out a detail, and `--lens X,Y,Z,X,Y,Z,FOV` tries another camera |
| `corner direct N rehearse table --captions` | samples overlapping captions and both sides of the cuts in named shots |
| `corner direct N rehearse 75 --try ID=JSON --contacts` | compares the current pose with independent changes to a cue or `props.NAME` and reports mesh overlaps. Add `--draft` to rehearse from audition picks before lock |
| `corner direct N rehearse table --motion` | scans one shot or range for jumps at draft size and returns up to eight pictures |
| `corner direct N eyes table,reply` | samples encoded eye colour without a build. Warnings are advisory |
| `corner reference find WORDS`, `corner reference frames PART 90,910` | finds film card mentions and source leads, or displays labelled frames from a verified master |
| `corner direct N where 0,14 --on M` | says where eyes, hands and props are, in metres and pixels, and by how many degrees each person looks past the others. `--at X,Y,Z` adds a point and `--bone foot.L` a joint |
| `corner direct N trial [120:240]` | checks eyelines, faces, contacts and `craft.check`. The range filters existing eyeline samples and the mesh sweep. [Reach and steady grips are sampled](../../corner/DIRECTING.md#looks-hands-props-and-walks) |
| `corner direct N levels [hook,120:150]` | says how loud voice, music and effects are under each line of the last mix, and by how much the voice leads |
| `corner direct actions` | lists what the scene file can ask for: looks, moods, hands, props, walks and gestures, with every name to choose from |
| `corner prepare N` | commits the episode's own sources, assembles everything and commits the result. Work, checks, sound and media stay out of Git |
| `corner build N workprint` | the early cut |
| `corner prepare N --candidate` | prepares, renders the review movie, runs every check and writes the review packet |
| `corner build N look` | renders the whole film at full size as a test, without making it the review movie |
| `corner build N models` | tests posed figures in Blender |

`corner direct actions --json` returns named gesture fields, for example `"nod": {"controls": {"pitch": 6}, "rise": 5, "fall": 8}` under `actions`. Readers of the old positional arrays should use these names. The former width slot is absent. `cues` gives settings and choices for the six scene verbs and idle.

In `corner direct N take ID --json`, each reading keeps its `words` pairs of `[take frame, written word]` and its `silent` intervals. `word_source` is `measured`, `estimated` or `unavailable`. When the picks through this line can be placed, the selected reading also has a `placed` map from names such as `that.2` to film frames.

A build reuses finished work whose inputs haven't changed, so repeating one is safe. A new review movie never overwrites the last one. The old one moves to `versions/`.

## Looking and listening

`corner review N` looks at the review movie, or at any other with `--movie PATH`. Give an early cut its own records too: `--checks episodes/partN/work/early/night/checks/checks.json`.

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
| `--line ID,ID` | the lines you name, flagged or not |

Add `--sheet` for one labelled picture of up to sixteen frames, `--crop X,Y,W,H` for a detail and `--page 2` for the next sixteen. A sheet is never larger than about 720 by 1280 pixels, so few frames are shown large and many small. `--wide` doubles that. `--listen` adds the listener's advice to `--speech` and `--line`, and `--ask "QUESTION"` puts a question of your own to each line you name.

`corner listen FILE... --ask "Which recording...?"` plays sound to a model that can hear it. Any file FFmpeg can read will do, and `FILE@12:14.5` takes a part of it, in seconds. One question can hold up to six clips and three minutes. `--choices sung,spoken` asks about one recording with fixed answers, `--effort` is `low`, `medium` or `high`, and `--fresh` ignores saved answers. Reference footage is always refused. `--ours` says that Corner made a file whose place doesn't show it, such as one in `/tmp`. [How to ask, and how far to trust it](../../corner/DIRECTING.md#listen-to-it) is in Directing.

It uses the ChatGPT sign-in that Codex already has and never opens or copies the login. Every question goes out in a new chat with no tools and no file names. All agents on this computer share three places at a time and one weekly allowance, which `week=` shows. Before anything is sent, a line says how many seconds of sound will go, and `sent=` repeats it at the end. Saved answers are in `.listening/`, and every question about a film in production is kept in its `checks/listening.jsonl`. Exit code 4 means nobody listened. No build, check or release depends on it. [How it was tested](../../corner/benchmarks/TOOLS-BASELINE.md) is on record.

`corner look N` has a chat that didn't make the film look for broken bodies and clothes in the review movie. It gets one small picture for every second of every shot and [one page of instructions](templates/viewer.md), but no tools and no film number. If a fault shows in only one picture, it looks again at the frames around it. What lasts less than a third of a second is only written down.

| Option | What it does |
|---|---|
| `--fine 1 "REASON"` | says why finding 1 needs no repair. The owner gets to read it |
| `--repair` | prints the message for a chat that repairs what is broken |
| `--tell` | prints what the owner should know, without looking. `corner gate N --sha SHA` prints it too |
| `--movie FILE` | looks at another cut of the film and keeps nothing. `--by WHO` chooses who looks |

Claude looks, and GPT does if Claude can't. That usually takes less than a minute and about 30,000 tokens. Before anything is sent, a line says how many pictures go to whom. Only movies Corner made may go, and no review movie goes twice. Answers are in the film's `checks/viewing.jsonl` and the places at full size in `work/viewer/`. Exit code 1 means something is broken, and 4 that nobody could look. No build, check or release depends on it. [How it was tested](../../../../test/picture_check/README.md) is on record.

`corner evidence N` reports what was measured on a movie. `--packet` writes the review packet again. `--history` lists what every round of checks found, newest last, also for a released film. `--check-audio` tests loudness, peaks and sync. `--snapshot LABEL` saves the reports and `--archive-iteration LABEL` saves the movie, and neither overwrites an old label. `--check-delivery` and `--check-archive` test a released film.

`corner ratchet N` measures a movie beside a released one. It uses the nearest earlier film whose record verifies and says which it chose. `--against M` picks another. It is information and never blocks a release.

## Checking

`corner prepare N --candidate` runs all of these for you. Use them alone while you work on a problem.

| Command | What it does |
|---|---|
| `corner check N` | tests the logic of the scene, with invented changes of timing. `--deep` tries more of them and compares pictures. `--replay` repeats saved failures for diagnosis and never counts as a pass |
| `corner verify N` | runs every check on the current movie and stops at the first failure. Results are reused only while the inputs, tools and evidence still match |
| `corner verify N --only standard,episode` | leaves out the checks that need a review movie |
| `corner verify N --changed` | a quick pass for development. It never counts for a review movie |
| `corner verify N --full` | repeats everything from scratch |
| `corner lint [N]` | checks an episode's structure, or the shared guides and map. `--strict` fails on a problem |

[The scene checker](../../../../tools/video_check.md) explains what `check` tests and how to add rules.

**Tests of your own.** Files named `test_*.py` beside `craft.py` run by themselves. End each one with a printed `PASS` line or `unittest.main()`, because Corner warns about a test that passes without a word. It also names any file that looks like a test and never runs. Add a review of the finished movie to `release.toml` under a new name, with `{master}` where the movie goes. If a test always gives the same answer for the same files, `verify-inputs.toml` lets `--changed` reuse it. `corner verify N --dry-run --json` shows its group and name.

```toml
[checks."episode/test_props"]
inputs = ["episodes/partN/media/props"]
outputs = ["episodes/partN/checks/props.json"]
gpu = true
```

List everything it reads outside the episode's own code, and use `outputs = []` if it writes nothing. Leave out a test that depends on anything live.

## Releasing

The steps, and who may approve, are in [the rules](../../corner/CONTRACT.md#release).

The approved MP4 stays in `corner/films/` and is backed up separately. The release tag points to the commit with the card and check record. Corner verifies the local movie against the recorded SHA-256 when resuming a delivery.

| Command | What it does |
|---|---|
| `corner gate N --sha SHA` | the last check before the owner sees the movie. It confirms the SHA-256, packet, notes and card, and that a release would work. It also names a folder in `checks/` that would put more than 50 MB into the archive. It changes nothing |
| `corner release N --preflight` | the same release checks, for a movie that isn't ready yet. It lists every repair and changes nothing |
| `corner release N --sha SHA` | releases that exact file in five steps: approve, promote, verify, card and deliver. Repeat the same command after an interruption. The end says how much went to the archive and how much was set aside in `discard/` |
| `corner release N --status` | shows how far a release has come and how to go on |
| `corner release N --withdraw --sha SHA` | takes back an approval, only when the owner says so and only until the film is in `films/`. It keeps the record and reopens the episode |

## After a batch

| Command | What it does |
|---|---|
| `corner prompt audit 37-41` | prints the message that starts an audit chat, which works from [Auditing a batch](../../corner/AUDITING.md). Without a range it takes every film released since the last audit. It refuses while one of them isn't released, and says how far a report that was started has come |
| `corner metrics --audit 37-41` | measures these films and the batch before them from their own records, in a few seconds. It prints a table, and writes a log of each film and a filled-in report to the cache folder. No film, chat or record changes. `--draft` also puts that report in `corner/benchmarks/`, unless there is one already. `--against 29-31` compares with another batch, and `--json` gives every number |
| `corner metrics --discover N` | lists the planning, production and helper chats of one film |
| `corner metrics --episodes 20-25` | compares films listed in `metrics/sessions.toml` with the first baseline. `--write` adds them to `metrics/episodes.jsonl` |

## Getting unstuck

| Command | What it does |
|---|---|
| `corner explain "the message"` | the cause of a known failure and what is safe to do about it. With `--episode N` it looks at the film first and says whether the failure is true right now, or which one to repair before it. `-` reads the message from standard input, and no message at all lists every failure it knows |
| `corner status N --resume` | fixed details, references, timeline, changes, warnings and notes. Add `--brief` to omit the timeline |
| `corner save N STEP` | tries again to make a local safety copy of the sources, if a build said it couldn't |
| `corner doctor` | what this computer can do right now, the free disk space and the jobs that are running |

## Reading shared code

`corner help helpers` gives one page of common staging calls from the engine. `corner help hands` lists a whole module, `corner help hands.touching` shows one function with films that call it, and `corner help` with other words searches guides, engine and earlier films.

`corner inspect engine/wardrobe.py --symbol hand` prints one function of any file. `--outline`, `--summary` and `--imports` describe a file, `--callers NAME` finds who uses something and `--changed` compares it with Git or with `--base FILE`. Pages are short. Use `--page 2` or a larger `--budget`. A `~` marks a caller matched by name only.

## Working on the tool itself

[Maintenance](../../corner/MAINTENANCE.md) covers rare work on Corner, including `corner prompt keep`. Only the owner can accept a new look.

Settings are in `corner.toml`, and `CORNER_CONFIG` or `--project DIR` points at others. Each command is one file in `cornerctl/commands/`. Known failures are in `cornerctl/repairs.py`, and `cornerctl/recovery.py` decides what is safe for a film in its present state. The release checks are in `cornerctl/preflight.py` and `release/`. `cornerctl/audit.py` measures a batch and `cornerctl/auditreport.py` lays out the tables of its report around `templates/audit-report.md`. `PLAN.md`, `DIRECTING_TESTS.md` and `PRODUCTION_TESTS.md` record how the tool was planned and tested. They are history, not instructions.

**Changing the fresh viewer.** `BY` and `VIEWERS` in `cornerctl/viewing.py` say who looks, and `templates/viewer.md` says what for. Neither makes a waiting film out of date. After a change, let it look at a film whose faults are known. It has to call the four old versions of Part 53 broken and the released one not.

```sh
cd /workspace/archive/python-corner/corner
for movie in ../../corner/part53/versions/*.mp4 films/part53.mp4; do corner look 53 --movie $movie; done
```
