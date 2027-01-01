# The archive

Finished and retired work, kept to learn from or to rebuild something. Nothing here is an instruction. For anything new, start with [GIA](../gia/README.md).

## Python Corner

[The former Python studio](python-corner/corner/README.md) and [its tools](python-corner/tools/) moved together on 30 December 2026. The `corner` command opens this archived copy. GIA still reads its films and library. The original film records remain in [corner/](corner/).

Git tracks the source, guides and selected records. Keep a separate backup of the archive.

There are four kinds of old material, and they are kept apart:

* [Delivered films](#delivered-films) are in `python-corner/corner/films/`.
* [How each film was made](#how-each-film-was-made) is here, mostly in `corner/`.
* [Studies and older projects](#studies-and-older-projects) are here too.
* [What waits to be deleted](#what-waits-to-be-deleted) is in `discard/`, outside the archive.

## Delivered films

The finished MP4s in [corner/films](python-corner/corner/films/) are backed up separately and stay out of Git. Git tracks the cards and, from Part 16, the check records.

`corner-releases/` in this folder holds a short log of each release since Part 19. Corner reads it if a release was interrupted, so leave it alone.

## How each film was made

[Release history](python-corner/corner/history/README.md) says what survives of each film and how to find a script, a voice or the exact code.

| Folder | What it holds |
|---|---|
| [corner/part1](corner/part1/) to [part25](corner/part25/) | one folder for each film: whatever survives of its script, scene, code, voices, music, subtitles and checks. Every release adds one |
| [corner/early](corner/early/) | tools and material the first films shared |
| [corner/alternates](corner/alternates/) | other versions of Parts 7 and 8 that were never delivered |
| [corner/restore-leftovers](corner/restore-leftovers/) | files from Parts 13 to 16 that exist nowhere else |
| [pre-part-16](pre-part-16/) | the written brief of Part 6 |
| [characters-pre-s2-2026-12-10](characters-pre-s2-2026-12-10/) | Marv and Gus as they were before 10 December 2026 |
| [backups](backups/) | Corner's source code on 14 December 2026, and the evidence of its rehearsals on 18 December |

Current films use Pocket TTS directly. The old Raea engine, compressed package and lock were removed on 24 December 2026. The restoration steps in the December 18 reports no longer apply.

**Leave the two `optional-delete` lists in [corner](corner/) alone.** The cleanup on 18 December 2026 removed 1,293 of the 1,592 files they name. On 28 December most of the remaining 299 moved to [discard](../discard/README.md#december-28-cleanup) for review. Many recordings have only one copy.

## Studies and older projects

Worth a look when you wonder how something was worked out.

| Folder | What it holds |
|---|---|
| [corner/experiments](corner/experiments/) | tests for Parts 15, 16 and 18 |
| [corner-scratch](corner-scratch/) | the first tests of the car and of whole scenes |
| [tmp-2026-12-09](tmp-2026-12-09/) | studies of faces, cars and imported models, and tutorial transcripts. The two tutorial videos moved out during the [December 28 cleanup](../discard/README.md#december-28-cleanup) |
| [tmp-2026-12-05](tmp-2026-12-05/) | a character study, two studies of the PlayStation 2 look, a video plan and research into the Seedance video service |
| [work-old](work-old/) | early looks, and an audit of the cast |
| [gta-sa-system-spec](gta-sa-system-spec/), [superseded-specs](superseded-specs/) | specifications from early December 2026. The nine `GTA-SA-SYSTEM/` plans are in Git at `ce1217b` |
| [films-early](films-early/), [films-tactical-old](films-tactical-old/), [tactical](tactical/), [ref](ref/) | the first 3D film, the tactical films and models made for them |
| [shorts](shorts/) | short-film projects from late November and early December 2026 |
| [disabled-skills](disabled-skills/), [goose-recipes](goose-recipes/), [tools-unused](tools-unused/) | retired skills, workflows and tools |
| [gia/rebuild-trial](gia/rebuild-trial/) | the December 2026 trial that rebuilt the studio as GIA: [its report](gia/rebuild-trial/REPORT.md), six side-by-side movies, the trial film of Part 54 and the two tools that ran the comparison. The study pages the report cites are still in `gia/guides/` |
| [gia/earlier-batch-routine](gia/earlier-batch-routine/), [gia/old-page-names](gia/old-page-names/) | the two pages of the batch routine with three chats for each film, and three pages that only forwarded old links |

## What waits to be deleted

[Discard](../discard/README.md) records earlier cleanups. For current GIA films, see [storage and recovery](../gia/guides/MAINTENANCE.md#storage-and-recovery). The owner decides what to delete.

## Finding something that moved

The [move lists](moves/) give the old place first. They record what moved even if a later cleanup removed the destination. From `/workspace`, search them with

```sh
rg "tools-unused" archive/moves/*.tsv
```

| When | What happened | Read |
|---|---|---|
| 5 to 17 December 2026 | the first cleanups | [Agentcraft copies](_agentcraft-removed.md), [shorts](_shorts-prune.md), [report](REPORT.md), [checks](CHECKS.md), [moves](MOVES.md) |
| 18 December | the workspace got its present layout | [plan](FLATTEN_PLAN.md), [report](FLATTEN_REPORT.md) with the way to undo each phase, [final report](FINAL_REPORT.md) |
| 19 December | every episode got a folder of its own | [plan](LOCK_IN_PLAN.md), and `lock-in/` with the record and what is needed to undo it |
| 24 December | leftovers went to `discard/`. The owner later approved removing the disposable items, duplicate Agentcraft harness, loose scratch files and Git-backed GTA plans | [move list](moves/discard-archive.tsv) and [what remains](../discard/README.md). The full move can no longer be undone |
| 24 December | the owner retired Agentcraft, the container's `/agt` workflow and Raea | The Agentcraft projects, nested Git history, architecture reviews, archived agent-pair recipes and Raea package were deleted. The [thinking proxy source](tools-unused/goose-thinking-proxy/) remains |
| 24 December | the owner approved deleting Keep Warm, its `/kwm` recipe and the Lemo Opuscar styleboard | The [first 3D film](films-early/001-first-3d-film/) remains. Older project notes refer to the removed tools and styleboard |
| 28 December | 2,691 items (13.9 GB) moved to `discard/cleanup-2026-12-28/` for review. That folder is no longer there | [Move log](moves/discard-cleanup-2026-12-28.tsv) and [current status](../discard/README.md#december-28-cleanup). Git commit `951e84a` contains `archive/DISCARD_PLAN.md` and `archive/DISCARD_PLAN.tsv` |
| 1 January 2027 | GIA makes films only in ten-film batches. The earlier batch routine's pages, three forwarding pages and the rebuild trial moved here | [Move log](moves/gia-ten-film-tidy-2027-01-01.tsv). From `/workspace`, `python3 tools/move.py --undo gia-ten-film-tidy-2027-01-01` puts everything back |
