# GIA

This is the original rebuild plan. Its sandbox and Git instructions applied before promotion. For the current studio in `/workspace/gia`, start with [README.md](README.md).

GIA, the Goon Intelligence Agency, is the new name of the series and of its software. This plan rebuilds the software that makes The Corner in C#, Lua and Zig, as an experiment in this folder. A fresh session does the work from [TASK.md](TASK.md).

## The promise

Nothing outside `/workspace/test/gia` is changed, moved or deleted. The Corner keeps making films exactly as it does today. GIA may read the old files, because it needs the characters, the textures and the saved voices, and it writes only inside this folder. It keeps its own Git history here and never commits, tags or pushes in the workspace.

This is more than a rule the builder is asked to follow. The build runs in a Codex window opened by `start-codex`, and there Linux itself refuses every attempt to change, create, move or delete a file in the workspace outside this folder. Reading stays free.

## What gets rebuilt

All five jobs, in this order, so that film making works first if the session gets stuck partway.

1. Making one film, from the brief to the released movie.
2. Making a batch by itself and learning from your video numbers.
3. Collecting the numbers from YouTube, TikTok and Instagram.
4. Looking back at a batch.
5. The workshop tools that a guide still tells somebody to run.

## What stays as it is

* **The programs that speak:** Pocket TTS and Phonon. GIA calls them the way Corner does.
* **Blender scripts,** because Blender only runs Python.
* **The small scripts that run inside Firefox** when the numbers are collected.
* **FFmpeg,** which writes the movie file.
* **The 56 finished films.** GIA knows them as history and can show their frames, but it cannot rebuild them.
* **Tools that are not about films:** recall, the session monitor and the duplicate cleaner.

## What will be different on purpose

* **One folder, two levels deep.** Guides, code, films and finished movies sit side by side.
* **A film stays in one folder** from the brief to the release, instead of moving through four. It holds the nine or so files a film chat writes and one folder, `out`, for everything the computer makes.
* **Films are written in Lua:** the scene, the set, the movement, the sound and the film's own checks. The starter files copied into every film today disappear.
* **One command, `gia`,** for films, batches, numbers and audits.
* **A search index in SQLite.** The files stay the truth, and one command refills the index from them.
* **The speech check knows that "40,000" and "forty thousand" are the same words,** so your figure rule no longer raises alarms. It also believes its own second try: a line it hears right when it listens again with silence around it no longer stays flagged.
* **Nano listens instead of Parakeet.** The earlier comparison test found that Cohere's small model, Nano, knows better when a word starts, hears a little better and answers much sooner. GIA has no Parakeet in it. To prove that it matches the old films, it takes the word times Corner saved for them. Nano runs on the graphics chip, which leaves the processor free: twenty takes cost about 10 seconds of processor time, where Parakeet burns about 320 today. The chip also draws the films, so the session measures whether the two get in each other's way.
* **Quick looks get quicker.** Showing a few frames takes about 20 seconds today. The aim is a few seconds.

Everything else is carried over as it is: the commands and their answers, the checks, the release steps, the rules, the strategy pattern and the Gherkin scenarios. Code still has no comments, only the one line above a function that says what it does, which is what help prints.

## Which language does what

* **C#** is the program: the command, the timing, the drawing, the sound, the checks, the release and the batches.
* **Lua** is what a film is written in, and it holds the house lists of gestures, moods and lights.
* **Zig** replaces the 77 lines of C and takes the heaviest number crunching where a measurement shows it pays.
* **SQLite** holds the index and the video numbers.

## How we will know it is as good

1. **The numbers match.** For the 39 films from Part 18 on, GIA works out the same cuts and the same movements as Corner did, from the same sources and from the word times Corner saved.
2. **Part 56 is made again.** Its files are translated to Lua, and GIA builds the movie from the saved voice recordings. You get the old and the new side by side in one movie. The picture will be very close, though not the same byte for byte.
3. **One brief is made twice.** A fresh film chat makes a film in GIA from the brief of a released film, reading only GIA's guides. You watch it beside the one Corner made.
4. **The speed is measured,** old and new in turns on the same film.
5. **Your scenarios run for real.** Today the 217 scenarios are documents. In GIA the ones about what the software does are run as tests, and they pass.

## What you do

1. Start the session when no batch is being made, because both need the graphics card. Open it in a terminal with `/workspace/test/gia/start-codex`, so that the lock is on.
2. Let it run. It will take many hours, and it asks you before a large download.
3. At the end, watch the side-by-side movies and read its one-page report.
4. Run the first collection of numbers yourself, on your desktop. That is the one job the session cannot try out, because it uses your signed-in Firefox.

## What could go wrong

* **It is a lot.** About 60,000 lines of Python stand behind the five jobs. The session works in stages and writes down where it is, so it can stop at the end of any stage with something that works.
* **A wrist bends a little differently.** The code for bodies and hands is the hardest part to carry over. That is why the numbers are compared before the pictures.
* **Film chats start with few examples.** Today they copy from 56 films. GIA will have the three or four films translated for the tests.
* **Nano is the only listener.** The program that runs it is young, and the test never tried it with several films in production at once. If it lets GIA down, the session asks you instead of going back to Parakeet by itself.

## The stages

1. The plumbing: C# calls Zig, runs a Lua file, draws one picture without a screen and writes a small movie.
2. The same random numbers and the same arithmetic as Python, so that results can be compared.
3. The clock: lines, cuts, cues and word times.
4. Sound: takes, mix and subtitles.
5. Bodies and things: the men, hands, clothes, props and the coupe.
6. The picture: light, paint and the movie file.
7. The checks.
8. The command, with the scenarios running.
9. Part 56 again, and two or three more films.
10. Batches, numbers, audits, workshop and the index.
11. The guides, and one brief made twice.
