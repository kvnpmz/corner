# Final workspace report

18 December 2026 · All eight phases complete · Part 17 released

Open the project in `/workspace/corner`. All 17 films and their cards match Git, and every film matches the SHA-256 on its card. [Four Stars](../corner/films/part17.md) passed its release check again. The [Part 18 planning guide](../corner/PLAN_NEXT.md) is ready. The setup preview found all five source files and left the next episode unstarted.

## Space recovered

Phases 1–7 reduced the workspace's allocated size by **36.13 GB**. Phase 8 archived the old engine and six scripts on the same disk. After that phase, the user authorized deleting two additional directories outside the workspace.

| Directory removed | Contents | Allocated bytes before deletion |
|---|---|---:|
| `/root/.raea/` | Old Blender installation and empty render directory | 1,271,508,992 |
| `/root/.cache/raea-feed/` | Downloaded speech models | 883,679,232 |
| **Total** | **Both paths verified absent** | **2,155,188,224** |

The external cleanup increased available filesystem space by **883,662,848 bytes**, about **884 MB**. Free space rose from 254,543,429,632 to 255,427,092,480 bytes. The two directories were on an overlay filesystem, where removing files from a lower layer may hide them without releasing their storage. The exact cause of the difference was not independently confirmed.

The optional [WAV list](corner/optional-delete-wav.txt) and [MP4 list](corner/optional-delete-mp4.txt) remain intact. All 1,592 listed files are still present, totaling 10.62 GB. The Part 2 shell mixer also remains in place.

## Checks after deletion

- All four offline voice tests passed. Pocket TTS, Phonon and Parakeet passed their checksum checks. Marv and Gus retain their original voices.
- Blender 5.3.1 built all four car models in a temporary project. Their node and mesh counts match the originals.
- The environment check, code map, Part 17 release check and Part 18 fork preview passed. The full 177-test suite had passed during Phase 8.
- All 2,377 ordinary files in `archive/tools-unused/raea-dist/` still match their pre-archive checksums. The Phase 8 undo preview passed.

## Records and recovery

The [eight-phase report](FLATTEN_REPORT.md) and [plan](FLATTEN_PLAN.md) retain their state at tag `flatten-8` (commit `5efb8d0`). This separate report records the later deletion and preserves the Phase 8 undo procedure. The local deletion log is `archive/moves/raea-external-deleted.tsv`, with paths relative to `/root`.

Restoring the archived engine will not restore the two deleted directories. Legacy workflows may need to download the old models and Blender again. Keep a separate backup of the workspace, including the archive and local assets.
