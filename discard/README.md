# Waiting for review

The owner decides what to delete. Nothing empties this folder automatically.

## What goes here

From Part 26 on, a release may create `corner/partN/` here for temporary work, pose meshes, Python caches and extra copies of the movie. The episode's archived `checks/delivery.json` lists those files and their SHA-256 hashes. The delivered MP4 lives in [corner/films](../corner/films/) and has a separate backup.

On December 28, 2026, the only material left here for review was `corner/part47/` through `corner/part51/` (about 2.8 GiB). See [Part 47's delivery record](../archive/corner/part47/checks/delivery.json) for an example.

## ACE-Step

Keep [ACE-Step](../tools/ACE-Step-1.5/) in `tools/` with its `.venv/` and `checkpoints/`. It was never part of the cleanup. The launchers now use the installation in `tools/` directly. You can remove the `/workspace/ACE-Step-1.5` symlink without touching the installation or models.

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
