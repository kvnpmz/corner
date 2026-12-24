# Waiting to be deleted

Nothing here is needed to make, check, look up or restore a film. No film, command or check depends on it, and nothing empties it. Deleting it, or any part of it, is up to the owner.

**Finding a file.** What was `archive/X` is at `discard/X`. Anything from elsewhere in the workspace keeps its whole path. Each move is listed in [archive/moves](../archive/moves/), in the files that start with `discard-`.

**Putting everything from one list back.** Run `/workspace/venv/bin/python3 tools/move.py --undo archive/moves/discard-archive.tsv` from `/workspace`. Add `--dry-run` to see it first.

| Folder | What it was |
|---|---|
| `corner/partN` | What a release sets aside: `work/`, pose meshes, Python caches and further copies of the finished film. `checks/delivery.json` in that film's archive lists each file with its SHA-256 |
| `corner/early/to_be_deleted` | Caches and leftovers from the first Corner folder, with their own list |
| `tmp-2026-12-05`, `tmp-2026-12-07-dead`, `tmp-2026-12-09` | Dated scratch: attempts at a character head and a dinner scene, render tests, measuring scripts |
| `tools-unused` | Copies of public tools that can be downloaded again |
| `pre-part-16` | Two silent picture passes, whose finished films are in [archive/tactical](../archive/tactical/), and an empty package folder |
| `tools/corner` | Starter files and benchmarks from before each film had its own folder. Git has them too |

Before deleting something, `tools/unique_files.py discard/X` lists what exists nowhere else.
