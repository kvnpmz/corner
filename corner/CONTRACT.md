# Directed production contract

The tool selects `directed-v1` and checks the versioned definition, template digest, installed wiring and matching Part heading before loading code. Style and renderer versions have separate identities. A changed interface, template, check or release guarantee needs a new name, a compatible reader and rehearsal between films.

## Claim and scope

Use `corner new` for the next available number or `corner fork N --from M` for exactly N. The global `new.lock` covers claims against the slot, deliveries, archive and legacy card. Inspect a plan first with `--dry-run`. A prewritten prompt is preserved. An existing production is never replaced. The only unstamped bridge is the verified Part 18 delivery. Historical `next/` references resolve to that archive. See [history](history/README.md).

Work in `episodes/partNN/` under the project root. One writer holds `partN.lock`. Different episodes can run together. The final delivery commit and archive move share `release.lock`. All locks live in `/dev/shm/corner-locks/`. Keep shared engine, kit and library read-only during production. Reject linked slots and paths outside the selected slot. The only shared cache writes use exclusive links for new content-addressed voice entries.

## Ownership

* The tool owns contract.toml, build.sh, run, board.py, prepare.py, play.py, readings.py, roster.py and the storage guard. Use verify-inputs.toml and release.toml for checked extensions.
* Authors track PROMPT.md, EPISODE.md, SCRIPT.md, cues.json, voices.json, take-decisions.json, approved.json, blocking.py, staging.py, mix.py, craft.py, characters, shaders, tests and optional preflight.py. Customize proof.py for diagnostics. table_render.py is compatibility glue.
* Track the conform outputs performance.json, shots.json, cameras.json, articulation.json, animation.json, direction.json, prepared.json and candidate.srt. Retain stems, premix and mix in audio/ by digest. The sample rate is 48 kHz with 1,600 samples per frame and exclusive ends.
* Declare local binary data in media/manifest.json. Keep executables in source. Inputs missing from Git have digest-addressed recovery copies under checks/direction-inputs/. Keep auditions in checks/night/, notes and proofs in checks/, previews in work/early/night/, work/detail/ and work/comparisons/. Keep candidate.mp4, candidate.sha256 and versions/ local.
* Shared cast and cast_sh2 are distinct sets. Preserve the older cast, cars, set and textures. Props include Marv’s pistol. The voice cache is local. kit/glb.py is a live dependency. car/ and evidence/ retain workshop history.
* For the recurring vehicle, declare `{"pink_coupe":"v1"}` in assets.json and import pink_coupe. Runtime uses the baked meshes, maps, rig and shaders in library/vehicles/pink_coupe/v1/. The original authoring and diagnostic tools remain in the Part 18 media archive. Re-baking still needs Part 16 authoring modules and the car study. Never import those from a live episode.

## Delivery

Preserve all required reviews and extra tests. Complete the workprint and fresh verification before the full SHA gate. Wait for explicit owner approval. Keep the guide stop, 15-line card and Continuity facts. Deliver only the master, card and compact checks record in films/. Archive the slot once in ../archive/corner/partN/. The series index is optional.
