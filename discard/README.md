# Items for review

The owner decides what to delete. Nothing empties this folder automatically. As of January 1, 2027, only this README remains here.

## Where released films went

The original Corner releases are in [the Python studio archive](../archive/python-corner/corner/films/). From Part 26 onward, Corner could stage temporary files here. See [Part 47’s delivery record](../archive/corner/part47/checks/delivery.json) for an example.

GIA keeps [released films](../gia/masters/) and [episode work](../gia/films/) in the studio. See [storage and recovery](../gia/guides/MAINTENANCE.md#storage-and-recovery) before reviewing generated files.

Keep [ACE-Step](../tools/ACE-Step-1.5/) in `tools/` with its `.venv/` and `checkpoints/`. The launchers use that installation directly.

## December 28 cleanup

The December 28 cleanup moved 2,691 items (13.9 GB) into `cleanup-2026-12-28/`. A check later that day found the folder gone. None of the items remained at either of the paths recorded for them in the [move log](../archive/moves/discard-cleanup-2026-12-28.tsv). To read the original plan, run `git show 951e84a:archive/DISCARD_PLAN.md` from the workspace.

**The undo command in the plan can no longer restore these files.** It needs the contents of the missing folder. Undoing the December 18 duplicate removal also depends on recovering files from this cleanup first.

* `1-easy/` held duplicate Python packages, `rea-video`, Kokoro and Piper voice models, and two tutorial videos.
* `2-probably-fine/` held trial renders, models, analysis images, eight experiments' working files and local edits to `reverse-engineer-video`. Two experiments, `opus55_style` and `amber_atelier`, had no finished video left.
* `3-look-first/` held rough cuts and separate sound tracks from Parts 2–16. Nearly all were the only known copies.

## December 24 cleanup

The owner approved deleting the December 5, 7 and 9 experiments, including some files with no known backup. The seven files removed from `downloads/` remain in Git at `cc05897`.

The owner approved removing the old Corner caches, two silent video passes, an empty package folder, six public tools, and retired Corner templates and benchmarks. The mixed [tactical films](../archive/tactical/) remain. Git commit `0b77c78` contains the templates and benchmarks under `tools/corner/`.

The [archive moves](../archive/moves/discard-archive.tsv) and [tool moves](../archive/moves/discard-tools.tsv) record the original paths. Some destinations have since been deleted, so a complete undo is no longer possible.

The six retired downloads were AgentSkills (`83021e2`), Archify (`3dccf81`), arjun988 Blender Skills (upstream `904f095`), CLI-Anything (`34f5195`), Fast Anything (`029942b`) and llmfit for Linux x86-64 (`1.1.22`, musl).
