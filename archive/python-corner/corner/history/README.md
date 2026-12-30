# Release history

Where to look things up about finished films. Nothing here tells you how to make a new one.

## Finding something

| You want | Look in |
|---|---|
| a movie, its cast and how it ends | `films/partN.mp4` and its card, `films/partN.md` |
| what was measured | `films/partN.checks.json`, from Part 16 on |
| a script, scene, voices, music or subtitles | `../archive/corner/partN/`. Parts 5 to 16 have one more folder, as in `part12/part12/SCRIPT.md` |
| the exact code that made a film | the source commit on its card, from Part 17 on. `git show COMMIT:corner/engine/look.py` prints a file as it was. For Parts 17 to 41, take the commit's [new ID](#commits-with-new-ids) |
| the story notes written at the time | [Parts 20 to 25](continuity-20-25.md), [Parts 1 to 18](../films/series-state.md) and [the first guide](../../../../archive/corner/early/episodes/FILMMAKING-ARCHIVE.md) |
| where a path on an old card went | [index.json](index.json), which follows every move of Parts 1 to 18 |
| something else that isn't where it was | [the lists of what was moved](../../../../archive/README.md#finding-something-that-moved) |

Git keeps the film cards and measurements. The MP4s stay out of Git. To recover a movie, restore it from the separate film backup and compare its SHA-256 with the card. The archive needs its own backup. From Part 26 on, a release also sets its scratch files aside in `discard/corner/partN/`. A card identifies the delivered movie but cannot guarantee a rebuild.

## Commits with new IDs

The Git history was cleaned up on 24 December 2026 and again on 25 December, and commits got new IDs. The first cleanup lost nothing. The second took out old pictures under `shorts/`, `work/` and `films/` that no film used. The cards and records of Parts 17 to 41 still name the old IDs, because a released record never changes. [commits.json](commits.json) has the new ID of each. Corner's commands use it by themselves, and `corner evidence N --check-archive` names the commit to use today.

If the history is ever cleaned up again, bring that list up to date from Git's own in `.git/filter-repo/commit-map`, which exists only on this computer. `test_sources.py` fails until the sources of every film can be found again.

## What survives of each film

| Parts | How they were made | What is missing |
|---|---|---|
| [1](../films/part1.md), [2](../films/part2.md), [3](../films/part3.md), [4](../films/part4.md) | with [shared early tools](../../../../archive/corner/early/). Part 1 has no script of its own, so look there for its blocking. The others have storyboards | the exact source, the subtitle files, and a build script for Parts 1 and 3 |
| [5](../films/part5.md), [6](../films/part6.md) | with a build script of their own. Part 6 still relies on shared files | the exact source |
| [7](../films/part7.md), [8](../films/part8.md), [9](../films/part9.md), [10](../films/part10.md), [11](../films/part11.md), [12](../films/part12.md), [13](../films/part13.md), [14](../films/part14.md), [15](../films/part15.md), [16](../films/part16.md) | with a copy of the engine saved beside them | the exact source |
| [17](../films/part17.md) | with today's folder layout and its own code | its checksums for `README.md`, `bake.py` and `run` are out of date. All 28 listed files match the copies kept with Part 18 |
| [18](../films/part18.md) | with the first version of today's scene file. It is the approved look | the stamp that names its tools, which came later |
| [19](../films/part19.md), [20](../films/part20.md), [21](../films/part21.md), [22](../films/part22.md), [23](../films/part23.md), [24](../films/part24.md), [25](../films/part25.md) | with today's tools. Each keeps its brief, script, scene file, code, takes and subtitles, and `contract.toml` names its version | nothing known |

[Alternate cuts](../../../../archive/corner/alternates/) are kept apart from the delivered movies.

`index.json` and `protected.json` were written once, when the older films were catalogued in December 2026. Leave them as they are.
