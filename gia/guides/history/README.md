# Release history

For a new film, use [the rules](../CONTRACT.md). This page is for finding something that has already been released.

## Finding something

Run these in `/workspace/gia`. Search with the words you remember. Then read the matching card and ask for pictures using the frame numbers on the finished movie.

```sh
./gia index status
./gia index find "no plans today"
./gia index find fern --episode 56
./gia index film 56
./gia index frames 56 0,55
./gia reference find "wanted poster"
```

The index covers the 56 Corner releases and completed local GIA films. For the same part number the historical master comes first. Use `--local` with `index film`, `index find` or `index frames` to request a released GIA film. A rehearsal or comparison is a separate movie. `./gia index refill` reads the files again and rebuilds the SQLite indexes, including the saved video numbers. No browser is involved.

| What you need | Where to find it |
|---|---|
| The released GIA film | `masters/partN.mp4` with its card and check record. Look in `films/N/` for the brief, script, Lua and review notes. `out/` holds generated work, including the checks. |
| Its source commit and recorded proof | The released card and check record. `./gia evidence N --check-delivery` verifies the movie. `./gia evidence N --check-archive` checks the retained files. |
| The earlier master | `/workspace/archive/python-corner/corner/films/partN.mp4` with its card. From Part 16 look for `partN.checks.json` too. |
| Earlier script, source, voices or subtitles | `/workspace/archive/corner/partN/`. Parts 5–16 can have another `partN/` inside. Part 1 has no separate script. Some early films have a storyboard. |
| A file moved years or folders away | `/workspace/archive/python-corner/corner/history/index.json` records moves of Parts 1–18. The old history page points to the continuity notes, the series state and other lists. |

The older films are read-only. The demonstrations in `films/31`, `films/47`, `films/53` and `films/56` are separate translations. The side-by-side movies are in `/workspace/archive/gia/rebuild-trial/masters/`. The early cuts and previous versions inside each GIA film never stand for a master.

## Missing files or commits

A GIA release records exactly which version made the film. Leave all cards, approvals, measurements and tags intact. If a master is missing, restore it from the separate movie backup and check its full SHA-256 against the card. The library, source repository, recordings, private film media, archive and records need backups too. Even the right script cannot make a lost performance again.

If a commit is missing, first check that you have this project’s own complete local Git history. Recover the original from a trusted backup. If a justified change of history has already happened, the lookup for a GIA delivery checks `history/commits.json` in that project for the original ID mapped to the new ID. Reconcile the mapping against the history keeper’s own record. Verify the files and rerun the archive check. Never create a replacement commit or rewrite a released card just to satisfy a check.

The earlier studio has its own mapping at `/workspace/archive/python-corner/corner/history/commits.json`. Its Git history changed on 24 and 25 December 2026. Parts 17–41 still name the original commits. The second change removed unused old pictures. That mapping belongs to the earlier repository.

## What survives

* Parts 1–4 used shared early tools. Their exact source and subtitles were not saved. Parts 1 and 3 lack separate build scripts too.
* Parts 5–16 have their own building instructions, with shared dependencies for Part 6 and copies of the engine in 7–16. An exact source version cannot be established.
* Part 17 has three old file checksums. The 28 listed files match Part 18’s copies.
* Part 18 is the approved look and the first release in the scene comparison. The tool stamp came later.
* Parts 19–25 have briefs, scripts, scenes, takes, subtitles and tool records. From 26, set-aside work can also be in `/workspace/discard/corner/partN/`. Earlier alternatives are separate from the delivered movies.

See [maintenance](../MAINTENANCE.md) for recovery and [what the four translations exercise](../Shared.md) for the limits of the rebuild.
