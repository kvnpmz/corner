# Workspace moves · 2026-12-17

All paths are relative to `/workspace/`. Each move used a vacant destination. Restore only if the original path is still free.

## Phase 2 · Silent tactical intermediates

Both files date to December 4. Each contains one video stream and no audio. The project notes identify the separate `final.mp4` files as the deliveries. Neither intermediate is in Git, a live input list or an open file handle. The originals' parent directories and all release records stay put.

| Old path | New path | Reason | Bytes | SHA-256 before and after |
|---|---|---|---:|---|
| `films/tactical/clear-a-corner/frames/video_only.mp4` | `archive/pre-part-16/films/tactical/clear-a-corner/frames/video_only.mp4` | The final mix replaced this temporary picture encode. | 37289858 | `033225d789074da1d4b6a8d368ca7094c6993e17ca0be6599e789947aca87e8e` |
| `films/tactical/explainer/frames/video_only.mp4` | `archive/pre-part-16/films/tactical/explainer/frames/video_only.mp4` | The explainer used this silent pass before adding the master audio. | 5875186 | `522dd842dfb3108adb2b1a5ca8f2f07b07e5eb88fa23c6abd683b9a927836ad0` |

To undo either move, check the archived digest, then run `mv -nT -- NEW OLD` from the workspace with the two paths from its row. Confirm the restored hash. Reverting the log alone cannot move untracked bytes.

## Phase 3 · Corner tooling

| Old path | New path | Reason |
|---|---|---|
| `tools/corner/RELEASE-BRIEF.md` | `tools/corner/proposals/RELEASE-BRIEF.md` | Group the original implementation brief with the design proposals. Live release instructions remain in `tools/corner/release/README.md`. |

Git tracks this rename. The two references in `tools/corner/PLAN.md` now point here. Reverting the tooling reorganization commit restores the old name and references together.

## Part 16 · Unreleased studies

| Old path | New path | Reason |
|---|---|---|
| `films/ps2/corner/part15-scratch/` | `films/ps2/corner/experiments/part15/` | Separate the five asset and script lanes from episode production. The wrapper, lab, font lookup, study instructions, indexes and ignore paths follow the move. |

The directory move preserves every relative suffix, including the 216 ignored local files. The 27 tracked sources follow Git. To undo, revert this step after later dependent steps, then move the remaining local children back with their relative paths intact. Check each destination is vacant first. Keep the generated previews, references and caches local. The sealed episode and its release paths never move.

## One working folder

| Old path | New path | Reason |
|---|---|---|
| `films/ps2/corner/production/CURRENT.md` | `Corner/CURRENT.md` | Give the user a single short starting page that does not need to advance with every episode. |
| `films/ps2/corner/production/IMPROVEMENTS.md` | `Corner/Reference/IMPROVEMENTS.md` | Keep Part 16 ideas available as optional background. This file travelled through `Corner/IMPROVEMENTS.md` with its parent directory. |
| `films/ps2/corner/history/DECISIONS.md` | `Corner/Reference/DECISIONS.md` | Group the earlier decisions with the ideas they informed. |

The newly added directory shortcuts `Corner/Engine`, `Corner/Episodes`, `Corner/Experiments` and `Corner/Reference/Benchmarks` point to the existing `engine/`, `episodes/`, `experiments/` and `benchmarks/` under `films/ps2/corner/`. They contain no copies. Reverting this layout commit restores all three document paths, the tracked indexes and the original layout. Update the corresponding local report links when undoing outside Git. Never operate on a shortcut's target to undo the shortcut.

## Workspace root · Local archive

| Old path | New path | Reason |
|---|---|---|
| `backups/` | `archive/backups/` | Keep the December 14 Corner source snapshot beside the other archives. Both files moved together and the SHA-256 sidecar passed before and after. |
| `prompt.txt` | `archive/pre-part-16/films/ps2/corner/part6/prompt.txt` | The historical Part 6 brief predates the active planning workflow. SHA-256 `73d42658666dc3801312859057b72ec1045691509bfffc1a5aba2ae8eb055b1e` matches the audit prefix. |
| `node_modules/` | `archive/pre-part-16/node_modules/` | This workspace package declared no dependencies. Its only child was an empty `.raea/` directory. npm may recreate a fresh directory later. |

These three items stay local. The original prompt name still appears in `films/ps2/corner/out/legacy-deliveries/Part-6-audit.md` lines 11, 15 and 87. The audit is historical and remains unchanged. No executable references were found. To undo, from `/workspace` move each NEW back to OLD with `mv -nT -- NEW OLD` after confirming OLD is vacant, then revert the corresponding log and index commit. Leave any newly created dependency directory intact.
