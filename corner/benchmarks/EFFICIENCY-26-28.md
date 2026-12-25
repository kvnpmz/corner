# Less work for the filmmaking agent · what changed after the audit of Parts 26 to 28

Written 2026-12-24. This answers `AUDIT-26-28.md`, which measured where the time and the tokens went. Only the tools changed. How a film is planned, how it looks and what the rules demand are as they were, and nothing is released without your approval of the exact finished movie.

## In short

* **Builds do less over again.** Replayed on Part 28, a change to one shot takes 144 s instead of 207, and one more line for Marv 148 s instead of 222. The movies are the same to the last byte.
* **Waiting for a build takes two or three steps.** In Parts 26 to 28 the agents spent 84, 143 and 90 steps on nothing but looks at a running command, with 18, 26 and 37% of all their input.
* **Questions about the scene have commands.** Where a hand is, who looks past whom, how loud a line is and how a frame looks from another place now take seconds, without writing a program and without a build.
* **One command finds what exists.** `corner help` with any words searches the guides, the engine and the earlier films.
* **One command brings a film back** after the conversation was shortened, in about 3,500 characters instead of 18,000 to 63,000.

## What an agent no longer has to do

| What the audit saw | What does it now | Measured |
|---|---|---|
| Looking in on a build every 16 to 21 seconds: 84, 143 and 90 steps that used 10.6M, 20.8M and 14.4M tokens | A build command waits by itself, prints one line when a stage begins and says how long the rest should take. `--until movie` returns as soon as the new movie exists. `corner stop N` ends a build whose mistake is already known | A candidate build is one command and at most two waits. Those three films had 7, 14 and 4 long builds, so at most 21, 42 and 12 steps instead |
| Writing small programs to find out where a hand is, whether a face is in the picture or how loud a line is: 76, 76 and 31 of them | `corner direct N where`, `trial`, `levels` and `take ID` | On Part 28: 3.2 s, 19.3 s for the whole film or 5.2 s for 35 frames, 2.9 s and 1.7 s. `trial` lists every problem at once, where the old checks stopped at the first |
| Drawing frames with programs of its own, at 3,090, 1,620 and 2,310 tokens a picture | `corner direct N rehearse` draws up to sixteen frames from the files as they are, with `--crop` and `--lens` to try another camera. It runs beside a build. `corner review N --frames` takes shot names | 4 s a sheet. A sheet is about 720 by 1280 pixels at most, some 1,200 tokens |
| Reading the shared engine to learn what it offers: 341,000, 377,000 and 179,000 characters | `corner help` with any words searches the commands, the guides, the engine and earlier films. `corner help hands` lists what a module offers, `corner help hands.touching` shows one function and films that call it, and `corner help "Extra checks"` prints one section of a guide | Under a second. The same modules' lists come to 48,000, 50,000 and 40,000 characters |
| Reading the brief, the rules and the guides again after a compaction, 18,000 to 63,000 characters each time | `corner status N --resume` prints the Fixed list, the locked lines and shots with their frames, what changed since the last cut, open warnings and the latest notes | About 3,500 characters |
| A build refused because the owner's music was outside the episode | `mix.py` names the file in `audio/music/` and Corner notes it as an input by itself | covered by tests |
| A brief that could not be revised while the film was being made | `corner prompt save N FILE --replace SHA` works during production and keeps the earlier brief | covered by tests |
| Asking the listener again after a change to the picture only | An answer stays valid while the movie's sound is byte for byte the same, and the packet says which cut it was about | covered by tests |
| A dash in a subtitle, found by the owner in a finished movie. Its round took 8.2 minutes | Corner refuses it when the scene is put together | Part 27, as it was before that note, now stops after 10 s and names the line |

## Builds

Every build still runs every check on the exact movie. Three things are new. The transcriber hears each exact recording once and Blender reads each exact file once, because their answers are kept with the bytes they came from. Independent parts of a check run side by side. And the figures are painted once, for the movie and all its checks.

| Replayed from Part 28 | Before | Now |
|---|---|---|
| The curtain bow, a change to the picture in one shot | 207 s | 144 s |
| One more line for Marv, voices included | 222 s | 148 s |
| Both undone in one go | 208 s | 141 s |

**Three films at once** gain less, because they share one laptop. Parts 26, 27 and 28 got their real last revision at the same moment: the walkers, the dash and the new line. Their review movies took 496, 439 and 440 s, while another session used about two processor cores. In production three at once took 587 to 589 s, with the agents working beside them. By my estimate the three builds would be done just as soon one after another, and the first two films would have theirs much earlier.

The movies are the proof that nothing else changed. Every replay gave the same movie with the old and the new tools. Parts 26, 27 and 28, revised from their earlier versions with the new tools, end as the exact files you released. Of the 191 reports, pictures and sound files that the checks leave behind for Part 28, 156 are identical. The other 35 differ only in the fingerprints of the changed program files, in dates and run times, and in the thumbnails of the shot pages, which are now shrunk in a quicker way.

## Where the time went

The same two replays, step by step. Old and new ran one after the other on a quiet laptop, where everything else used about a tenth of one of its twelve processor threads.

| Seconds | Bow, before | now | New line, before | now |
| --- | --- | --- | --- | --- |
| Scene checks | 11 | 11 | 12 | 12 |
| Deep scene checks | 8 | 9 | 9 | 9 |
| Sound, subtitles and the film's own checks | 12 | 12 | 13 | 13 |
| Models, read back by Blender | 34 | 11 | 34 | 11 |
| Drawing the movie | 39 | 40 | 40 | 40 |
| The delivered file | 9 | 8 | 9 | 7 |
| Faces, eyes, speech and movement on screen | 67 | 25 | 69 | 20 |
| Everything else that is timed | 10 | 12 | 10 | 10 |
| **The whole command** | **207** | **144** | **222** | **148** |

* **Faces, eyes, speech and movement** was the slowest check in the audit. It now reads the movie, the early cut and the sound side by side, writes its picture pages meanwhile, and asks the transcriber only about recordings it has not heard.
* **Models** are posed side by side, and Blender reads only the files that changed.
* **Drawing** is as it was.

## The audit's suggestions, one by one

| # | Suggestion | Now |
|---|---|---|
| 1 | Show the owner the script early, settle music and house style at planning | Postponed by you on 2026-12-24, so planning works as before. The dash rule is now a check |
| 2 | Look at full size before the first candidate | The means exist: `rehearse`, `trial`, `--until movie` and `stop`. The guide says when to use them, but nothing enforces it |
| 3 | Rebuild and re-check only what changed | Done, see above |
| 4 | Slow the fill of the conversation | Done: smaller pictures, `status --resume`, `corner help` |
| 5 | One look per build stage | Done, as far as the tools can. See the last limit |
| 6 | Fix the unsteady deep check | It now names the case and says that it was unsteady. Keeping tool work out of production is a habit, not a tool |
| 7 | The owner's music as a shared input | Done |
| 8 | Revise a brief during production | Done |
| 9 | Drop the Goose tool note from Codex sessions | Not part of this repository |
| 10 | The film's name in the approval line | Done: `approve partN SHA` |
| 11 | Make `corner metrics` right for these films | Parts 26 to 28 are recorded and match the audit. Its share of looks at running commands is still a rough count |

## For whoever works on the tools next

* `catalog.py` answers `corner help`, `looks.py` lays out picture sheets, `measure.py` holds `where`, `trial`, `levels` and `take`, and `progress.py` knows the stages of a build. `engine/kept.py` keeps answers by the bytes they came from.
* Two places take their varying part as a function. A sheet gets its pictures from the finished movie or from the live scene, and a kept answer comes from the transcriber or from Blender. A third source needs no new layout and no new cache.
* `corner verify N --full` and `CORNER_FRESH=1` ignore every kept answer.

## Limits

* **No film has been made with this yet.** Build times are measured, on replays of revisions you asked for in Part 28. The savings in steps and tokens are estimates from what the three agents did. Part 29 will be the first real measurement.
* **A small change is hardly cheaper than a big one.** One shot takes 144 s and a new line 148 s, because the scene checks look at the whole film again and the movie is drawn in full, about 40 s. Reusing frames would mean keeping every frame in full quality and proving that nothing in it changed, to save at most half a minute.
* **After a tool update every check runs again**, because a passed check counts only for the exact programs that passed it.
* **`corner help` is only as good as the first line of each function.** The 42 basics that films call most were given one. 265 of the engine's 549 public functions still have none and show only their name.
* **An agent can still choose to poll.** The commands now make waiting cheap and the guide says so, but nothing forces it.

## Ready for Part 29

* Number 29 is free, no job is running and Corner's own check of this computer finds nothing missing. `corner prompt plan 29` prints the message that starts the planning chat.
* The whole Corner suite passes, 467 tests, and so do the 33 of the shared video checks and the 41 of the release tool. The rehearsal in `MAINTENANCE.md` rebuilds Part 28 from its archive and ends with the released movie.
* That rehearsal had stopped working for Part 22, which the guide used to name. A cleanup of the Git history had given older commits new IDs, while the records of Parts 17 to 25 name the old ones. Corner now looks the new IDs up in `history/commits.json`. The archives of Parts 19 to 25 pass their check again, and drawn once more from their own sources all seven movies come out byte for byte as released.
* The other session's character performance and physical interaction are committed on top of this work, in `e45583e`. Corner refuses to build a film while shared files have uncommitted changes, and the audit shows what test runs beside a production cost.
* Part 29's first build has nothing to reuse. In the rehearsal, which also starts from nothing, the early cut took 155 s and the review movie after it 107 s, while two other films were building.
