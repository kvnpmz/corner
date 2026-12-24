# The archive

Finished and retired work, kept to learn from or to rebuild something. Nothing here is an instruction. For anything new, start with [The Corner](../corner/README.md).

Git keeps only this page, a few reports and the lists of what was moved. Everything else exists on this disk and nowhere else, so give the archive a backup of its own.

There are four kinds of old material, and they are kept apart:

* [Delivered films](#delivered-films) are in `corner/films/`.
* [How each film was made](#how-each-film-was-made) is here, mostly in `corner/`.
* [Studies and older projects](#studies-and-older-projects) are here too.
* [What waits to be deleted](#what-waits-to-be-deleted) is in `discard/`, outside the archive.

## Delivered films

Every finished movie is in [corner/films](../corner/films/) with its card and its check record. Git keeps them.

`corner-releases/` in this folder holds a short log of each release since Part 19. Corner reads it if a release was interrupted, so leave it alone.

## How each film was made

[Release history](../corner/history/README.md) says what survives of each film and how to find a script, a voice or the exact code.

| Folder | What it holds |
|---|---|
| [corner/part1](corner/part1/) to [part25](corner/part25/) | one folder for each film: whatever survives of its script, scene, code, voices, music, subtitles and checks. Every release adds one |
| [corner/early](corner/early/) | tools and material the first films shared |
| [corner/alternates](corner/alternates/) | other versions of Parts 7 and 8 that were never delivered |
| [corner/restore-leftovers](corner/restore-leftovers/) | files from Parts 13 to 16 that exist nowhere else |
| [pre-part-16](pre-part-16/) | the written brief of Part 6 |
| [characters-pre-s2-2026-12-10](characters-pre-s2-2026-12-10/) | Marv and Gus as they were before 10 December 2026 |
| [tools-unused/raea-dist](tools-unused/raea-dist/) | the speech engine of the early films, which need it for any new take. The [flattening report](FLATTEN_REPORT.md#restoring-legacy-voices) says how to put it back |
| [backups](backups/) | Corner's source code on 14 December 2026, and the evidence of its rehearsals on 18 December |

**Leave the two `optional-delete` lists in [corner](corner/) alone.** The owner approved one cleanup from them on 18 December 2026, and it removed 1,293 of the 1,592 files they name. The 299 that are left include the last copies of many recordings.

## Studies and older projects

Worth a look when you wonder how something was worked out.

| Folder | What it holds |
|---|---|
| [corner/experiments](corner/experiments/) | tests for Parts 15, 16 and 18 |
| [corner-scratch](corner-scratch/) | the first tests of the car and of whole scenes |
| [tmp-2026-12-09](tmp-2026-12-09/) | studies of faces, cars and imported models, and tutorials with their transcripts |
| [tmp-2026-12-05](tmp-2026-12-05/) | a character study, two studies of the PlayStation 2 look, a video plan and research into the Seedance video service |
| [work-old](work-old/) | early looks, and an audit of the cast |
| [GTA-SA-SYSTEM](GTA-SA-SYSTEM/), [gta-sa-system-spec](gta-sa-system-spec/), [superseded-specs](superseded-specs/) | plans and specifications from early December 2026 |
| [films-early](films-early/), [films-tactical-old](films-tactical-old/), [tactical](tactical/), [ref](ref/), [assets-unused](assets-unused/) | the first 3D film, the tactical films, and models that were made for them or never used |
| [shorts](shorts/) | short-film projects from late November and early December 2026 |
| [legacy](legacy/), [agentcraft-harness](agentcraft-harness/), `.archify` | the earlier Agentcraft project |
| [disabled-skills](disabled-skills/), [goose-recipes](goose-recipes/), [tools-unused](tools-unused/), [scratch](scratch/) | retired skills, workflows and tools |

## What waits to be deleted

[discard](../discard/README.md) holds what nobody needs any more: temporary folders, public downloads and the scratch files of finished releases. Nothing empties it. Deleting any of it is the owner's decision, and so is moving anything else there.

## Finding something that moved

Every move is on a list in [moves](moves/), with the old place first. Run these from `/workspace`.

```sh
grep -h "tools-unused" archive/moves/*.tsv    # where did this go?
venv/bin/python3 tools/move.py --undo archive/moves/discard-archive.tsv --dry-run    # what would putting it back do?
```

| When | What happened | Read |
|---|---|---|
| 5 to 17 December 2026 | the first cleanups | [Agentcraft copies](_agentcraft-removed.md), [shorts](_shorts-prune.md), [report](REPORT.md), [checks](CHECKS.md), [moves](MOVES.md) |
| 18 December | the workspace got its present layout | [plan](FLATTEN_PLAN.md), [report](FLATTEN_REPORT.md) with the way to undo each phase, [final report](FINAL_REPORT.md) |
| 19 December | every episode got a folder of its own | [plan](LOCK_IN_PLAN.md), and `lock-in/` with the record and what is needed to undo it |
| 24 December | leftovers went from here to `discard/` | [the list](moves/discard-archive.tsv). To undo phase 2 of 18 December, undo this one first |
