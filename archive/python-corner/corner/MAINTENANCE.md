# Maintenance

This page is for work on Corner itself: the shared engine, the look, old films and the records. An agent making a film doesn't need it, and a film should never have to wait for anything here. Read [MASTER.md](MASTER.md) first. Its last part says how the owner wants you to work.

* [Before you change anything shared](#before-you-change-anything-shared)
* [The shared engine](#the-shared-engine)
* [The starter files](#the-starter-files)
* [The look](#the-look)
* [Models, voices and textures](#models-voices-and-textures)
* [Rebuilding an old film](#rebuilding-an-old-film)
* [Checking a finished film](#checking-a-finished-film)
* [Records and studies](#records-and-studies)
* [Measuring](#measuring)
* [Changing these documents](#changing-these-documents)

## Before you change anything shared

**Look for films in production first.** `ls episodes` shows them. Every review movie records the exact engine it was made with, so a change in `engine/` makes unfinished review movies out of date and they have to be rendered again. Work between films when you can. If you can't, tell the owner which films it will cost.

**Keep it apart from any film.** Use a commit of your own, name the paths you mean to commit, and leave other people's changes alone. Several sessions share this folder.

**Run the tests that cover your change.**

```sh
cd /workspace/archive/python-corner/tools/corner && /workspace/venv/bin/python3 -B -m unittest discover -s tests -p 'test_direct.py'
cd /workspace && venv/bin/python3 -B -m unittest tools.test_video_check tools.test_video_constraints
```

Leave out `-p` for the whole Corner suite. Run at most four test processes at once. The computer went down during a nine-way run on 23 December 2026 and nobody found out why. `test_direct` has one test that only waits five seconds, so it can fail on a busy machine. Run it alone before you suspect your change.

Then rehearse on a real film. This copies a released episode to a private folder, builds its early cut and review movie there and checks that a repeat changes nothing. It never touches the archive or a live episode, and Part 28 takes about four minutes.

```sh
cd /workspace && venv/bin/python3 -B tools/corner/tests/production_cycle.py 28
```

`--with FOLDER` lays that folder's files over the episode first. [The films rebuilt with the crew](../../../test/virtual_crew/README.md) are rehearsed that way.

If a film stops at a check that was added after its release, that says nothing about your change. Part 25 does: nobody told the check of feet and seams about its push-ups and its two extras.

## The shared engine

`engine/` holds everything films share, from the renderer to Marv's hands. `kit/glb.py` is part of it too.

Move something into the engine when a second film needs it, not before. Keep what existing films get from it unchanged, and add a test. A piece of the engine should do one job, take plain values and have no side effects when it's imported. Say what it does in its first line, because that line is what `corner help` finds and prints.

**A new gesture** goes in `ACTIONS` in `engine/gestures.py`, with its movement and its frames in and out. Add its adjustable parts to `CONTROLS`. In `tools/corner/tests/test_direct.py`, test its peak, its return to rest, a conflict with another gesture and that it leaves everything else alone.

**`REPO_MAP.txt` lists the functions all films share.** Making or releasing a film never touches it. If you add, rename or remove a function in `engine/`, `kit/glb.py` or a script in the project folder, write the map again and commit it with your change.

```sh
cd /workspace/archive/python-corner/corner
python3 -B repo_map.py           # rewrite REPO_MAP.txt
python3 -B repo_map.py --check   # say whether it is out of date
python3 -B repo_map.py N         # print it with one live episode's own functions, and write nothing
```

`corner lint` reports the state of the shared guides and the map. `corner lint N --strict` checks an episode's structure.

## The starter files

`corner fork` installs the files in `tools/corner/templates/directed-v1/`. Every film since Part 19 records their fingerprint, so **don't edit them, not even a comment.** A change to a starter file, to what the engine promises an episode or to what release guarantees needs a new version name beside `directed-v1`, code that can still read the old one, and a rehearsal between films.

## The look

The approved look is called `style-1`. It is the look of [Part 18](films/part18.md), and [the reference record](reference/manifest.json) names the exact movie, shots and frames. The painting and lighting live in `engine/look.py`, `light.glsl`, `contact.glsl` and `finish.glsl`.

To change it, work between films:

1. `corner prompt keep N` prints a brief for reviewing a finished film and picking one thing worth keeping.
2. Make the change as a new, named version. Keep every earlier one.
3. Compare the same shots with the approved look, moving as well as still. Look at how light crosses both faces, the moment things touch, reflections on glass and small texture that might shimmer.
4. Show the owner. Only the owner accepts a new look, by name. A comparison never changes the look, and it never approves a film.

No command renders the approved shots for you. They were rehearsed in the folder of Part 19, which is released, so `corner reference render` refuses and says so. `corner review N --changes --compare MOVIE` compares two cuts of a film in production.

## Models, voices and textures

* **The pink coupe** is ready-made in `library/vehicles/pink_coupe/v1/`. The tools that made it are in Part 18's archive. Baking it again also needs modules from Part 16's archive and the study in `car/`. Never import those from a live episode.
* **`library/cast`, `cast_sh2` and `cast_old`** are three different sets. Keep the older people, cars, sets and textures, because earlier films need them.
* **`library/vo/cache`** holds every recorded take, named by its contents. Never delete from it. Pocket TTS can't make the same take twice, so for Marv and Gus the cached file is the only copy.
* **Marv's pistol** and other shared props are in `library/props`.

Most of `library/` is too big for Git and exists only on this disk. The same goes for the archive. Keep a separate backup.

## Rebuilding an old film

A rebuild is for study. It can come out slightly different, because the graphics card may change a few pixels by one level. Never release one. The film that was approved is the one in `films/`.

**Part 18 and later**

1. Make a separate checkout of the film's source commit. `corner evidence N --check-archive` names it from Part 19 on, once every archived file is what the record says. The cards of Parts 17 to 25 show [older IDs](history/README.md#commits-with-new-ids). Use the same workspace Python, and give it its own configuration, logs, locks and caches.
2. Restore the archived media. For every path under `saved` in `direction.json`, copy the file `checks/direction-inputs/<its SHA-256>` back to that path and check the SHA-256. Don't overwrite a file that differs.
3. Assemble it with `corner build N prep`, then run `corner verify N --only standard,episode` before rendering.
4. Render the early cut, then the review movie, and run the full verification.
5. Compare the records and the picture with the original.

The checks of an old checkout call today's `/workspace/archive/python-corner/tools/video_check.py`, which may no longer fit the old engine. Part 22 stops there. The movie doesn't depend on them, so once `prep` is done you can draw it without them. Done like this on 24 December 2026, Parts 19 to 25 all came out byte for byte as released.

```sh
sh episodes/part22/run -c "import render_cut; render_cut.verification = lambda full=False: None; render_cut.render('candidate')"
```

The encoder splits its work by the number of processors it may use, and that changes the file. The movie says how many threads it was made with: `strings films/part22.mp4 | grep -om1 ' threads=[0-9]*'`. Part 22 has 9, which means six processors, so put `taskset -c 0-5` in front. The others have 18, which is what this computer does by itself.

`production_cycle.py`, shown above, does most of this for you, with today's engine. The [Four Stars rehearsal](../tools/corner/DIRECTING_TESTS.md) records how it was first proved.

**Earlier films** used older tools. [Release history](history/README.md) says what survives of each and what is missing.

## Checking a finished film

* `corner evidence N --check-delivery` compares the released movie with its record.
* `corner evidence N --check-archive` checks the files kept in its archive.
* `corner save N STEP` retries a local safety copy of an episode's sources if a build said it couldn't make one.
* `corner doctor` says what this computer can do right now: render, record, transcribe, listen and test poses. It also shows the free disk space and the jobs that are running.

If a release stops halfway, follow [the rules](CONTRACT.md#release). The same command picks it up. Don't move files by hand to help it along.

## Records and studies

These describe the past. They are worth reading to learn something and are never instructions, even where they sound like it.

| Where | What it is |
|---|---|
| `films/partN.md`, `films/partN.checks.json` | the card and the release record of a delivered film |
| [`history/`](history/README.md) | where older films keep their scripts and sources. `index.json` and `protected.json` are fixed records, so leave them alone |
| [`films/series-state.md`](films/series-state.md) | the story ledger kept until Part 18. It isn't updated any more |
| [`benchmarks/`](benchmarks/BENCHMARKS.md) | [production audits](AUDITING.md), tool measurements and the documentation audit |
| `car/`, `evidence/` | workshop history of the car and the first films |
| [`DIRECTING_TESTS.md`](../tools/corner/DIRECTING_TESTS.md), [`PRODUCTION_TESTS.md`](../tools/corner/PRODUCTION_TESTS.md), [`PLAN.md`](../tools/corner/PLAN.md) | how the production tools were tested and planned |
| [`../archive/`](../../../archive/README.md) | how each film was made, older studies and projects, and the list of everything that was moved |
| [`../discard/`](../../../discard/README.md) | leftovers that wait for the owner to delete them |
| [`../test/`](../../../test/README.md) | experiments, one folder each |

Never delete historical material, and never empty `discard/`. If something looks useless, tell the owner and let them decide.

## Measuring

`corner metrics --audit 37-41` measures a batch of released films beside the batch before it, and [Auditing a batch](AUDITING.md) says what the numbers mean. It knows a production chat by its opening message, such as "Make The Corner Part 37", and follows it to the Codex or Claude session behind it. If a production began some other way, name its sessions in `tools/corner/metrics/sessions.toml`. What stands there always comes first.

`corner metrics --discover N` prints the chats of one film in the form that file uses. `corner metrics --episodes 20-25` compares films from that file with the first baseline. The file and `episodes.jsonl` beside it are records, so change them only when the owner asks.

Render times on this laptop swing by about half depending on how warm it is and what else is running. Compare two versions by alternating them in one sitting, and don't set a new number against an old one.

For a change to the picture, compare the same shot moving, frame by frame. Stills and averages have missed shimmer that the owner saw at once.

## Changing these documents

* [MASTER.md](MASTER.md) is the owner's own page. Change it only when the owner asks, and show them the exact change. If another page disagrees with it, change the other page.
* The owner reads these documents. Write for them first, in plain words, and explain a term before you use it.
* Give each fact one home and link to it. The [README](README.md#which-document-to-read) says what each document is for.
* Describe what the software does today. If it ever falls short of [the rules](CONTRACT.md), say so there under a heading of its own, and take that out when it's fixed.
* A choice that worked in one film is an example. It becomes a rule only when the owner says so.
* Don't make an agent memorise what the software already guarantees. Name the command and what it promises.
* `corner prompt save` copies the "How to work" part of [PROMPT_TEMPLATE.md](PROMPT_TEMPLATE.md) into every brief, so keep it short.
* `corner lint` warns if FILMMAKING.md or PLAN_NEXT.md outgrows its limit.
* After an edit, run the test below. In a few seconds it finds commands that don't exist, broken links, missing files, quoted messages Corner no longer prints and mistakes in the example film of [Directing](DIRECTING.md). It can't tell whether a sentence is true or clear.

```sh
cd /workspace/archive/python-corner/tools/corner && /workspace/venv/bin/python3 -B -m unittest discover -s tests -p 'test_drift.py'
```
