# Build GIA

This is the historical rebuild assignment. Its paths and restrictions describe the former experiment. For work in the promoted studio see [Maintenance](guides/MAINTENANCE.md).

You are rebuilding a working film studio in other languages, beside the original and without touching it. Read [PLAN.md](PLAN.md) first. It is what the owner agreed to. This page says how to do it.

## Who this is for

The owner makes The Corner, a series of one-minute animated comedies about two agents, Marv and Gus. AI agents write, voice, animate, mix and check each film with software in this workspace, and the owner watches and approves. That software is Python: about 38,000 lines that make a film, 13,000 lines of tests and about 20,000 lines around them. It works, and it released films on the day this was written.

The owner wants it rebuilt in C#, Lua and Zig because they enjoy those languages, expect a compiled program to be faster and want fewer folders to dig through. They call it an experiment and want to see how it turns out. The series and the software get a new name with it: GIA, the Goon Intelligence Agency, a joke from Part 30.

The owner judges by watching. Success is a GIA film they cannot tell from a Corner film, made faster, with nothing lost that Corner guarantees today.

## Rules that cannot bend

1. **Write only inside `/workspace/test/gia`.** Everything else in `/workspace` is read only. The owner said: "I'm a little nervous. I don't want you to overwrite anything." Corner makes films every day and must not notice you. On the real workspace run only what changes nothing, such as `corner help`, `corner inspect`, `corner status`, `corner doctor` and `corner explain`. When you need the old program to work something out, run it on a private copy inside your folder with its own settings, locks and caches. `tools/corner/tests/production_cycle.py` shows how such a copy is made. The owner opens this chat with `start-codex`, which has Linux refuse every write, new file, move and delete in `/workspace` outside your folder. Check that the lock is on before anything else: `touch /workspace/test/lock-check` must fail with `Permission denied`. If it succeeds, delete that file, stop and tell the owner. Later on, a refused write out there is the lock doing its job. Do not look for a way around it. Change your approach so that the write lands in your folder.
2. **Recordings cannot be replaced.** Never write to `corner/library/vo/cache`. Pocket TTS cannot make the same take twice. GIA reads old takes there and saves new ones in its own folder.
3. **Nothing leaves this computer.** No uploads, pushes or posts. Packages from NuGet and source code for Lua or Zig may come in. Before you download a model, or anything over 1 GB, tell the owner the size and wait for a yes. Use the real `look` and `listen` services only for the last acceptance runs and under Corner's own rules in `corner/CONTRACT.md`. Tests use fakes. Never open, copy or log a sign-in file.
4. **Share the machine.** It is one laptop with Intel Iris Xe graphics, 12 processor threads and 30 GB of memory, and it went down once under nine parallel test processes. Run at most four heavy processes. Before a long render look at `corner doctor` and `tools/showrunner/showrunner status`, and keep to two while films are in production.
5. **Film numbers above 56 belong to the owner.** A film made again keeps its number inside GIA. Claim no new one.
6. **Ownership.** You probably run as root. End every stage with `chown -R 1000:1000 /workspace/test/gia`, or the owner cannot open what you made.
7. **Git.** Run `git init` inside this folder and commit there after every stage. Never commit, tag, stash or push in `/workspace` itself.
8. **No code comments, in any language.** The one exception is the doc line directly above a declaration, `///` in C# and Zig and `---` in Lua. It is today's docstring, and it is the text `gia help` prints. The workspace's own check, `python3 tools/lint_no_comments.py`, also reads the `.py`, `.js`, `.sh`, `.yaml` and `.html` files in your folder. It skips folders named `out`, `build`, `tmp` and `media` and every folder whose name starts with a dot. Keep other people's code and all build output in such folders. That check fails today because of four comments in `tools/analytics`, which are not yours to fix.

If a rule here stops the work, stop and tell the owner. Do not work around it.

## What is decided

These were settled with the owner on 28 December 2026. Do not reopen them.

* **Name.** GIA, command `gia`, long form Goon Intelligence Agency. Keep the series name in one setting.
* **Scope.** All five jobs of PLAN.md, in its order.
* **Languages.** C# is the program. Lua 5.4 is what films and house tables are written in. Zig is the native code. SQLite is an index that can be refilled from files. Files and Git stay the truth for a film and for the proof of its release.
* **Kept.** The strategy pattern, the command line and the Gherkin scenarios.
* **Flat.** Nothing a person writes sits deeper than two folders below the root, and a film lives in one folder for its whole life.
* **Two deliberate changes to a check.** The speech check treats `40,000` and "forty thousand" as the same words. Subtitles show the script word for word, and the script has figures. And a line that comes back right on the second try, the one with silence around it, counts as heard right. Corner records that answer and still keeps the line flagged. The second change comes from the verdict of the listener test below. When you compare with Corner's records, expect these two differences and the ones the new listener brings.
* **Not rebuilt.** `tools/recall`, `tools/session`, `tools/session-monitor`, the dedupe and move tools, and everything under `archive/`, `discard/`, `ref/` and the old studies in `test/`.
* **Outside programs, called unchanged.** `tools/pocket-tts/say`, `tools/phonon/say`, FFmpeg, Blender and the `claude` and `codex` commands. Scripts that must run inside Blender or inside a web page stay Python and JavaScript. Copy those into GIA, name them in the README with the reason, and keep them free of comments.
* **Nano listens, and Parakeet is not rebuilt. Settled on 29 December.** The earlier comparison test is finished and favoured Cohere's small model, Nano: it knows better when a word starts, hears a little better and answers much sooner. The owner: "I don't think we should waste time with Parakeet. It's also a CPU hog." So GIA has one listener, Nano, for both jobs, what was said and when each word starts, and one question answers both. Do not carry over the Parakeet calls, neither `tools/parakeet` nor the part of `words.py` that runs Parakeet's model files. Keep what works on any listener's answer, such as matching the heard words to the script and settling a start on the sound. The listener stays a swappable part, so that another one can be added later.
  * **Where Nano is.** The model, `model/cohere-transcribe-2.0-nano-Q8_0.gguf`, and the program that runs it, `vendor`, are in `/workspace/tools/nano`. Together they take 0.6 GB and nothing has to be downloaded. The program is transcribe.cpp 0.6.0, and its C interface is in `vendor/transcribe_cpp_native/_native/libtranscribe.so`. `hear` in `/workspace/tools/nano` shows the call, and the Python files in `vendor` spell out the interface. Call the library from C# as you call the Zig one. Copy the model directory to `.deps/nano/models/nano` and `vendor` to `.deps/nano/work/site`, and leave `/workspace/tools/nano` as it is.
  * **On the graphics chip.** The owner: "It has to be Nano on GPU to free up the CPU." Run Nano with the program's `vulkan` backend. Measured here on 29 December for twenty takes, words and times, start-up included: Corner's Parakeet burns about 320 seconds of processor time, Nano on the processor about 60 and Nano on the graphics chip about 10. The waiting is 10 to 20 seconds for Nano either way, and both backends write the same words. The processor backend is only a setting for a machine without a usable chip. Never fall back to it silently, and let `gia doctor` say which one is in use. The chip also draws the films. Measure what a listening job does to a drawing job that runs beside it, and put that and the processor time of listening, old and new, in the report.
  * **How to compare without Parakeet.** Corner's numbers were made with Parakeet's ears. For the old films, take what Corner saved: the line times, and the word times in `performance.json`, which the films from Part 29 on have. Clock, movement and sound are compared from those. Check your own listening against the saved answers in `.golden/Listener`, which come from the same model and the same program. They should agree on nearly every line, and you explain the ones that do not. Where the speech check gives another verdict than Corner's record because Nano heard a line differently, that is expected. The README lists those lines, so name each one.
  * **Its habits.** Nano writes numbers as figures, which the number rule above covers, and a bare "K." fools it. The program that runs it is young and was never tried while several films were in production. If it fails you, write it in PROGRESS.md and ask the owner. Do not bring Parakeet back on your own.

## The old system

| Job | Where it lives | What defines its behaviour |
|---|---|---|
| 1. One film | `corner/engine/` (70 files, 17,600 lines), `corner/kit/glb.py`, `tools/corner/` (the command, 19,700 lines, with `release/` and `templates/directed-v1/`), `tools/video_check.py`, `corner/repo_map.py` | `tools/corner/tests/` and `tools/corner/release/tests/` (13,400 lines), `tools/test_video_*.py`, `corner/specs/`, the guides in `corner/*.md`, `tools/corner/README.md`, `tools/video_check.md` |
| 2. Batches | `tools/showrunner/` (3,300 lines), `test/hands_off/` | its `tests/`, its `README.md`, `corner/PRODUCING.md` |
| 3. Numbers | `tools/analytics/` (1,500 lines of Python, four JavaScript files) | `test_analytics.py`, its `README.md`, saved runs in `realkevbase_analytics/snapshots/` |
| 4. Audits | `audit.py`, `auditreport.py`, `sources/` and `commands/metrics.py` in `tools/corner/cornerctl/` | `corner/AUDITING.md`, the reports in `corner/benchmarks/` |
| 5. Workshop | `corner/kit/` (7,500 lines) | `corner/MAINTENANCE.md`, `corner/DIRECTING.md` under "Adding a character" |

Start with `corner/specs/`. Somebody already wrote down what must survive a replacement: `behavior.md`, `architecture.md`, `verification.md`, two files of hand-computed vectors and 13 feature files with 217 scenarios. Of those, 171 are tagged `@tested` and name the Python tests that prove them.

The engine by subject, to help you find things:

* **Timing:** `directions.py`, `directed.py`, `gestures.py`.
* **Acting:** `acting.py`, `business.py`, `footwork.py`, `motion.py`.
* **Bodies:** `ensemble/`, `rig.py`, `model.py`, `wardrobe.py`, `players.py`.
* **Things:** `pink_coupe/`, `marv_pistol.py`, `street_life.py`, `lettering.py`, `art.py`.
* **Picture:** `stage.py`, `look.py`, `movie.py`, `packed.py`, `packed.c`, the `.glsl` files, `presets.py`, `encode.py`, `render_cut.py`.
* **Sound:** `sound.py`, `soundstage.py`, `voicebank.py`, `words.py`, `subtitles.py`, `footsteps.py`.
* **Checks:** `check.py`, `scene_checks.py`, `scene_trials.py`, `mesh_checks.py`, `screening.py`, `stillness.py`, `cut_checks.py`, `pose_checks.py`, `production.py`, `review.py`.

**The material.** Every film from Part 18 to Part 56 has its folder in `archive/corner/partN/`: the sources a film chat wrote, the compiled scene (`shots.json`, `performance.json`, `cameras.json`, `animation.json`, `articulation.json`, `direction.json`), `approved.json` with the path and fingerprint of every chosen take, the sound layers in `audio/`, `candidate.srt`, the records in `checks/`, the timings in `checks/cli/events.jsonl` and earlier review movies in `versions/`. The finished movies are `corner/films/partN.mp4` with a card and a check record. `realkevbase_analytics/` is private and never goes into any Git history, yours included.

**The machine.** .NET 10.0.403, Zig 0.17.0, FFmpeg 6.1.6, a C compiler, glibc 2.41, NuGet reachable, 215 GB free. The old program runs on `/workspace/venv/bin/python3`, which is Python 3.14 with NumPy 2.5.5, SciPy 1.18.1, Pillow 13.0.0 and ModernGL 5.13.0.

## The shape to build

```
gia/
  README.md  PLAN.md  TASK.md  PROGRESS.md
  start-codex  how the owner opens this chat, leave it as it is
  gia          the command
  gia.toml     settings
  guides/      the guides for the owner and the agents
  specs/       feature files and vectors
  app/         C#, one project, one folder per subject and no deeper
  native/      Zig
  house/       shared Lua
  shaders/     GLSL, carried over unchanged
  tests/       C# tests and step definitions
  library/     characters, textures, props and new voice takes
  films/       one folder per film
  masters/     finished movies with their cards and records
```

Build output and other people's code go into dot folders such as `.build/` and `.deps/`.

**A film.**

```
films/57/
  brief.md  script.md  card.md  notes.md
  voices.lua  scene.lua  set.lua  sound.lua  checks.lua
  media/     files only this film uses
  out/       everything GIA makes
```

| Corner | GIA |
|---|---|
| `PROMPT.md`, `SCRIPT.md`, `EPISODE.md`, `checks/review-notes.txt` | `brief.md`, `script.md`, `card.md`, `notes.md` |
| `voices.json` | `voices.lua` |
| `cues.json`, `blocking.py` | `scene.lua` |
| `staging.py` and the film's own set and prop modules | `set.lua` |
| `mix.py` | `sound.lua` |
| `craft.py`, `preflight.py`, `test_*.py`, `release.toml`, `verify-inputs.toml` | `checks.lua` |
| the starter files: `contract.toml`, `run`, `build.sh`, `board.py`, `play.py`, `prepare.py`, `readings.py`, `roster.py`, `storage.py`, `table_render.py`, `proof.py` | gone, their work is inside the program |
| `episodes/partN`, then `archive/corner/partN` and `discard/corner/partN` | `films/N` from the brief to the release, and the finished movie also in `masters/` |

A film may add Lua files of its own and `require` them.

**Lua.**

* `voices.lua` and the cue part of `scene.lua` return tables with the fields and time expressions that `voices.json` and `cues.json` have today, such as `"line.minutes.end-4"`. Every rule in `corner/DIRECTING.md` then still holds, and an old film's JSON can be converted by a program. GIA writes what it read as JSON into `out/`, and the rest of the program works from that.
* The functions a film supplies keep their roles: the base pose, camera, prop paths, pose, details, the sound design, per-line processing, levels and repairs, and the film's own checks.
* Each film runs in its own Lua state. It can load only from its own folder and from `house/`. It has no `io`, `os` or `debug`, cannot load compiled code, cannot read the clock and gets random numbers only from a seeded generator. Drawing uses one state per worker thread.
* GIA supplies what films reach for in NumPy and SciPy today. A survey of the films' own code in Parts 40 to 56 (12,000 lines, about 700 a film) found sine, cosine, exponential, vector length and cross product, clip, interpolation, ranges, seeded random numbers, band filters, a shelf filter, running maximum, Gaussian smoothing, resampling and rotations with slerp. Vectors and 3 by 3 matrices are in double precision with operators.
* The house tables move to Lua: the gestures of `gestures.py`, the moods, idles and manners of `acting.py`, and the lights of `ensemble/studio.py`. Adding a gesture should not need a rebuild.
* Lua describes and decides, once a frame at most. Anything done for every vertex or every sound sample is C# or Zig.

**The command.** Same verbs, options, exit codes, `RESULT` line, `NEXT` line and `--json` fields as `corner`, which `tools/corner/README.md` lists. Batches, numbers and audits become groups of the same command. Each command is one file.

**Swappable parts.** One file lists every part that has more than one implementation, and `gia doctor` prints it: voices, listener, hearing judge, fresh viewer, chat runner, encoder preset, drawing path, worker sizing, video platforms, session readers, checks and commands.

**Scenarios.** Copy the 13 feature files and keep their IDs. Make the `@tested` ones run. Keep the others as documents and tag them so that the runner skips them. Write new scenarios for what is new or was never specified: the Lua sandbox, the film folder, the index, batches and numbers.

## Tools to reach for

These are starting points. Change one when a measurement or a blocker says so, and write the reason in PROGRESS.md. Check current versions and interfaces online or in the installed toolchain before you trust memory. Zig's build files and standard library change between releases, and its documentation ships with the compiler.

* **Graphics:** Silk.NET for OpenGL and EGL, drawing without a window on the Iris card as ModernGL does today.
* **Pictures and lettering:** SkiaSharp. It draws text with FreeType on Linux, as Pillow does.
* **Lua:** KeraLua, which is in the NuGet cache already, or Lua 5.4 compiled from source by Zig into the native library.
* **Native code:** one shared library from `zig build`, called through `LibraryImport`. It starts as a port of `packed.c`, which is 77 lines. Its comments in `packed.py` explain why the order of the arithmetic matters.
* **Database:** Microsoft.Data.Sqlite.
* **Tests:** xUnit with Reqnroll for the feature files, and FsCheck or CsCheck where Corner uses Hypothesis.
* **Speed of the command itself:** a command that draws nothing should answer in well under a tenth of a second. Choose between ReadyToRun and Native AOT by measuring.
* **The numbers collector runs on the owner's desktop,** outside this container, so it must run with nothing installed. Publish it self-contained.

## The answer key

The old program is the answer key. Compare numbers before pictures, because a number tells you which function is wrong and a picture only tells you that something is.

| Piece | Compare with | It passes when |
|---|---|---|
| Random numbers | sequences from NumPy in the venv for `uniform`, `normal`, `standard_normal`, `random`, `integers`, `choice` and `beta`, seeded with whole numbers | every value is equal, bit for bit |
| Arithmetic helpers | `motion.py` and `model.py` | equal to twelve decimal places |
| The clock | `corner/specs/vectors/` and the compiled scenes of Parts 18 to 56 | every frame number is equal |
| Movement | `animation.json` and `articulation.json` of the same films | equal to six decimal places, and you can explain every film that is not |
| Sound | the layers in `audio/`, `candidate.srt` and `checks/audio-review.json` | subtitles are equal, and each layer correlates above 0.999 with levels within 0.1 dB. What was heard is checked against the listener test's answers, not against Corner's record |
| Bodies and things | vertex data written out by the old engine's `play.prepare(frame)` on a private copy, some thirty frames a film | positions within a tenth of a millimetre, and normals, colours and texture coordinates within 0.0001 |
| Picture | frames drawn by the old engine on the private copy, before encoding | Corner's own screening calls two pictures the same below a mean difference of 5 in 255, so aim well under that, report every shot, and look at the frames yourself |
| Checks | the released movies, the four broken versions of Part 53 in `archive/corner/part53/versions/`, and inputs you break on purpose | the same verdicts as Corner, apart from lines that Nano hears differently |
| Command | the tests named above each `@tested` scenario | the scenario passes |
| Release | disposable Git repositories, as `tools/corner/release/tests` uses | the same five steps, and a stop at any point can be resumed |
| Batches | the old Showrunner on a copy of the learning folder with a fixed clock, through `SHOWRUNNER_ROOT`, `SHOWRUNNER_LEARNING` and `SHOWRUNNER_NOW` | the same pages and the same answers to `ask` |
| Numbers | the saved runs | the same tables from the same downloads |
| Audits | `corner metrics --audit 42-46 --json` | the same numbers |

The thresholds are starting points. Change one if it is wrong and say why. Never loosen one to get past a real difference.

Keep the answer key in `.golden/` inside this folder. The scripts that produce it from the old program may be Python. They are not part of GIA.

## The stages

Each stage ends with its proof, a note in PROGRESS.md, a commit and the `chown`. The command grows with every stage, so that each piece can be tried through `gia` as soon as it exists.

1. **Plumbing.** The folder, `git init` and one command that builds everything from a clean copy. Done when `gia doctor` shows that C# called a Zig function, ran a sealed Lua file, drew a lit triangle through one of the real shaders without a screen, piped thirty frames to FFmpeg and ran one scenario.
2. **The same numbers.** NumPy's generator and the arithmetic helpers. The films, the hair, the idle motion and the room noise all draw from seeded random numbers, so nothing later can be compared without this.
3. **The clock and the film language.** The Lua sandbox, the converter from `cues.json` and `voices.json`, the resolver, gestures and the compiled scene. Feed it Corner's saved line times first and your own measurements once stage 4 exists.
4. **Sound.** Takes and their cache, the voices as outside programs, Nano as the listener, the speech check with its second try and the two changes decided above, word times, the mixer, loudness, subtitles and their lettering.
5. **Bodies and things.** The rig, skinning, hands, figures, clothes, furniture, props, the pistol, the coupe and the street extras.
6. **The picture.** The stage, the shaders, shadows, glass and the finishing pass. Then the movie pipeline: geometry built ahead on several threads, readback through Zig, FFmpeg with Corner's encoder settings.
7. **The checks.** Scene checks, clearance, screening, stillness, the scene checker of `tools/video_check.py`, the production gates and the pose check in Blender.
8. **The command.** Every command in `tools/corner/README.md`: jobs, locks, slots, waiting and detaching, status and resume, explain, help and inspect, verification with its reuse, review, look and listen, evidence, the review packet, gate and release. The scenarios run.
9. **Films again.** Translate Part 56 completely. Add two or three released films so that together they use every shared piece at least once, and list any piece no translated film uses. Build each from its saved takes, compare, and make a movie with Corner's version on the left and GIA's on the right. Then measure speed on the same film, old and new in turns, at least three pairs: a quick look at a few frames, the early cut, the review movie and the checks. For scale, Part 56's last review movie took 510 seconds in Corner, of which drawing was 93 and checking about 350, and a quick look took about 20. Build these films with the word times Corner saved, so that old and new are compared like for like. The two programs listen with different models, so say in the report how much of a difference in speed comes from that.
10. **Around the film.** Batches, numbers, audits and the index. Bring in the 56 Corner films as history that can be read and searched, so that learning has a past. For the workshop, carry over the tools a guide still tells somebody to run and list the rest in the README as left behind. Test the numbers collector on saved runs only, and never start a live collection.
11. **Guides and the trial.** Write GIA's guides from Corner's: the same rules and advice with GIA's names, files and commands, in plain words, because the owner reads them. Then have a fresh chat make one film from the brief of a released film, reading only GIA's guides. Pick a brief from Parts 47 to 56 that needs nothing GIA lacks. Repair what the chat trips over in the guides or the toolbox, not in its film. Make the side-by-side movie with Corner's version.

## How to work

* **Carry it over, do not redesign it.** Take one module at a time and keep names a reader can match, so `footwork.py` becomes `Footwork.cs`. The old code is the specification, quirks included. Where old behaviour looks like a mistake, match it and note it under "Oddities" in PROGRESS.md. The only deliberate changes are the ones PLAN.md lists.
* **PROGRESS.md is your memory.** This is many hours of work and your context will be trimmed along the way. Keep the file current: the stage you are in, what is proven and how, what is not done, decisions with their reasons, and the next step. After any trim, read PLAN.md, this page and PROGRESS.md again, run the tests and go on from the first stage that is not finished.
* **Say what is not done.** A piece that is missing, stubbed or untested is listed in PROGRESS.md under its stage. A test that cannot fail does not count.
* **Do not circle.** Once a piece passes its proof, move on. If something resists three honest attempts, write down what you tried, go on with what does not depend on it and come back later.
* **Helpers.** If your harness lets you hand work to other agents, give each a written brief and files of its own, run at most three at a time and check what comes back yourself.
* **When to ask.** Before a large download, before anything that would write outside this folder, and before changing something PLAN.md promises. Otherwise keep going.

## What to hand back

* `README.md`: what GIA is, how a film is made with it and what to say to an agent, written for the owner the way `corner/README.md` is. It also lists what is still Python or JavaScript and why.
* `REPORT.md`: the verdict first. Then what works, what does not, what was left behind and why, and the measurements. Say of every new tool whether it is part of the command, has scenarios, has swappable parts, and what it costs in seconds and tokens.
* The side-by-side movies, as plain files the owner can play.

In chat, tell the owner in plain English and in this order: whether it works, which movie to play first, what is not done, and the one thing you need from them. Use no tables and no internal names. The owner finds dense reports hard to follow, and the detail belongs in REPORT.md.
