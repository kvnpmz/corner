# Waiting for review

The owner decides what to delete. Nothing empties this folder automatically.

## What goes here

From Part 26 on, a release may create `corner/partN/` here for temporary work, pose meshes, Python caches and extra copies of the movie. The episode's archived `checks/delivery.json` lists those files and their SHA-256 hashes. The delivered MP4 lives in [corner/films](../corner/films/) and has a separate backup.

## December 24 cleanup

The owner approved deleting the December 5, 7 and 9 experiments, including some files with no known backup. The seven files removed from `downloads/` remain in Git at `cc05897`.

The owner approved removing the old Corner caches, two silent video passes, an empty package folder, six public tools, and retired Corner templates and benchmarks. The mixed [tactical films](../archive/tactical/) remain. Git commit `0b77c78` contains the templates and benchmarks under `tools/corner/`.

The [archive moves](../archive/moves/discard-archive.tsv) and [tool moves](../archive/moves/discard-tools.tsv) record the original paths. Some destinations have since been deleted, so a complete undo is no longer possible.

The six retired downloads were AgentSkills (`83021e2`), Archify (`3dccf81`), arjun988 Blender Skills (upstream `904f095`), CLI-Anything (`34f5195`), Fast Anything (`029942b`) and llmfit for Linux x86-64 (`1.1.22`, musl).
