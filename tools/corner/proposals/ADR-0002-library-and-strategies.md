# ADR-0002: Strategy modules, a versioned library and one adapter

Status: proposed (Phases 4-5).
## Context
Every episode forks the previous one: Part 11 shares 37 of 41 files with Part 10 and carries about
82% of their lines; six modules are identical. The Strategy registry is half-adopted: strategies
import episode-local `company.py` and legacy actors bypass the registry, leaving two code paths.
Big-bang refactors or moving frozen releases would risk approved bytes.

## Decision
- Keep Strategy as the mechanism for interchangeable behaviour selected by ID: characters, sets,
  locations, props, check rules, voice/TTS backends and render profiles. Modules implement a small
  function protocol, register explicitly, and are checked for arity; add `typing.Protocol` only for
  documentation. No class hierarchy, DI framework or plugin discovery.
- Add `library/` for content and modules reused unchanged by a second episode (Rule of Two).
  Dependencies point episode -> library -> engine, never episode -> episode. Episodes import the
  library; they never copy it. Frozen releases stay untouched and keep their sealed copies.
- Wrap legacy actors (the characters behind the current bypass) in one adapter implementing the
  five-operation protocol, selected from the episode roster. Episodes call only the adapter and
  registry path.
- New structure applies to new episodes only (Strangler Fig). A structural move needs a seam test
  before and after: render Part 9 frames 62, 840 and 1450 from a `/tmp` copy and compare raw-RGB
  SHA-256 with `before.json`, plus matched RGB frames for affected characters.
- `engine/release/` may be promoted later only when needed; the sealed generic release tool is
  already carried into each release. No content-addressed deduplication of frozen engines.
## Consequences
- Episode Python shrinks toward novel code only (target <= 1.5k lines, <= 10% carried). The ratchet
  is enforced by `corner lint` F1/F2/F3 and one ADR per move.
- Legacy episodes require no migration and their approved masters cannot change by construction.
- A bad seam proof reverts the move; keeping both code paths temporarily is accepted debt.
