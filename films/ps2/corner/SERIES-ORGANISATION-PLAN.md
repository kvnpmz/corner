# The Corner — series organisation, archive and delete plan

Status: **investigation and proposal only. Nothing has been deleted, moved, renamed, recompressed or refactored.**
Measured: 2026-12-13 18:30–18:45 CST, `/workspace/films/ps2/corner`, Parts 1–9.
Method: `du -sb`, `find`, `sha256sum`, `ffprobe`, duplicate hashing of every file over 256 KiB under `out/`, `stills/`, `evidence/`, `part3/stills/` and `dynamic/`, plus a read of every build wrapper, package/rebuild script, README, INDEX and the live `FILMMAKING.md`.

> **Live hazard found during the audit:** Part 9 is an active tier-1 session. `out/part9/candidate.mp4` was rewritten at 18:36 and `candidate.sha256` at 18:37 (`f1d55e14…`). Treat all of `out/part9/` as hands-off until that session ends and the candidate is either approved or abandoned.

---

## 0. Executive summary

1. **The films are not the space problem.** The 12 logical masters (19 files counting silent/historic variants) and 8 logical production packages are about 3 GB gross, much of it duplicated on purpose in delivery folders. **Render-frame caches are 10.01 GB (56.6% of the whole 17.68 GB project).** They are outputs, not sources.
2. **Parts 1–4 are the unsafe area, not Parts 5–9.** Parts 5–8 each have a verified production ZIP (5 and 6 in `out/legacy-deliveries/`). Parts 1, 2, 3 and 4 have **no production ZIP**, and Part 3 has **no build wrapper at all**. Their live trees plus render caches are currently the only rebuild record. Do not clean them before they are packaged.
3. **Part 9 must not be archived or cleaned.** It has no promoted master and no package; only a tier-1 candidate.
4. **Do not physically consolidate episodes into one folder per episode.** Build paths, `PYTHONPATH`, package manifests, recorded source hashes and delivery links are path-sensitive. Moving `partN/`, `audio/partN`, `media/partN` or `out/partN` would break restoration. Organise **logically** with an index and a symlink view; leave every frozen release path exactly where it is.
5. **Safest first cleanup is a navigation layer plus 6 MB of ignored junk.** It improves yazi immediately and touches no master, package, take or source file. The 10 GB frame win comes only after Parts 1–4 are packaged and rebuild-verified.

Realistic end state after all phases: **≈5.1–6.4 GB remains, 11.3–12.6 GB saved (64–71%)**, with every approved film, package, delivery and take still present.

---

## 1. Measured baseline

| Item | Measured |
|---|---:|
| Whole project | **17.68 GB** |
| `out/` | **15.93 GB** (90.1%) |
| Render-frame caches (`out/eng`, `out/up`, `out/graded`, `out/part{2,3,4}/eng`) | **10.01 GB** (56.6% of project) |
| Audio (all WAV/MP3, mixes, stems, cache) | **1.04 GB** |
| `media/` | 0.30 GB |
| `characters/` | 0.12 GB |
| `stills/` | 0.08 GB |
| `evidence/` | 0.04 GB |
| `dynamic/` prototype | 0.05 GB |
| Files / directories / symlinks | 16,813 / 378 / 1,714 |
| PNG / JPG / WAV / GLB / PY / JSON / MP4 / ZIP | 11,922 / 1,092 / 504 / 403 / 889 / 597 / 100 / 26 |
| Byte-identical duplicate groups over 256 KiB | 367 groups, **1.49 GB** of repeated non-frame content |

The duplicate figure includes intentional delivery copies and identical music/foley/models shared by the two Part 8 editions. It is **not** all safely reclaimable; see Grade 4.

### 1.1 Approved / legacy masters (found and hashed)

| Part | Canonical viewing master | Frames / seconds | SHA-256 |
|---|---|---|---:|
| 1 | `out/master_sound.mp4` (finished); `out/master.mp4` and `master_silent.mp4` also present | 1710 / 57.000 | `60341014f911…` (sound), `2dc8458f4a87…` (mp4), `6c8a9c031be6…` (silent) |
| 2 | `out/part2/master_sound.mp4` | 1680 / 56.000 | `6c16feb8d589…` |
| 3 | `out/part3/part3.mp4` | 1638 / 54.600 | `ee67db95d61a…` |
| 4 | `out/part4.mp4` | 1746 / 58.200 | `3b7f7a1601c9…` |
| 5 | `out/part5.mp4` (frozen fallback) | 1613 / 53.767 | `292084e4d907…` |
| 6 | `out/part6.mp4` | 1566 / 52.200 | `552610ab6a72…` |
| 7 | `out/part7.mp4` | 1798 / 59.933 | `32545cf27573…` |
| 7 original | `out/part7-original/part7.mp4` | — | `f44f41ece23a…` |
| 7 clock-first | `out/part7-clock-first/part7.mp4` | — | `216062fce8f6…` |
| 7 1931 | `out/part7-1931/part7.mp4` | — | `5221dec813a9…` |
| 8 | `out/part8.mp4` | 1729 / 57.633 | `8b8cb1d834cb…` |
| 8 knitter | `out/part8-knitter.mp4` | 1729 / 57.633 | `1f73ac445d57…` |
| 9 | **no master yet** — `out/part9/candidate.mp4` | 1711 / 57.033 | `f1d55e14f20b…` **unapproved, active** |

Packages found: Part 5 `cbbc27a3d9d7…` and Part 6 `9c7dea76d13c…` in `out/legacy-deliveries/`; Part 7 `002a7de746dd…`; Part 8 `89ebbd63dad6…`; Part 8 knitter `0d362c088049…`. Part 7 has three further edition packages in its edition trees. Part 9 has none.

---

## 2. What exists per episode

### 2.1 The shared workshop before Part 5

Parts 1–4 do not use the modern episode layout. They share one flat root:

| Root path | What it really is | Used by |
|---|---|---|
| `build.sh` | **Part 1 only** build script; renders `edit.tsx` to `out/eng`, upscales to `out/up`, grades to `out/graded`, encodes `out/master.mp4` | Part 1 |
| `edit.tsx` | **Part 1** scene (set, car, crowd, sky) | Part 1 |
| `blocking.json` | **Part 1** blocking/camera/shot data (1.6 MB) | Part 1 |
| `kit/` | Shared early toolchain: textures, street, cast export, blocking, gates, casting | Parts 1–4 |
| `src/` | Part 1 TypeScript helpers (`scene.ts`, `textures.tsx`, `grade.py`, `metrics.py`, `grade_dir.py`) | Part 1 |
| `set.sculta`, `cards.sculta`, `car/` | Part 1 set/cards/car geometry sources | Parts 1, 2, 4 |
| `scene/scene.json` | Part 1 placed-street data | Part 1 |
| `tex/` | Source textures (28 PNGs + manifest) | Parts 1–4 |
| `storyboard/` | **Part 2 board**, not a Part 1 or series board | Part 2 |
| `edit_part2.tsx` | Part 2 scene | Part 2 |
| `part2/blocking.json` | Part 2 3-D blocking | Part 2 |
| `club.tsx`, `club/` | Part 3 scene/set/cast tooling | Part 3 (and Part 4 club shots) |
| `lift.tsx` | Part 4 scene | Part 4 |
| `characters/{marv,gus,destiny}` | Editable early cast sources, textures and rigs (128 MB) | Parts 1–4 |
| `media/cast_sh2/` | Current rigged originals for Parts 5–9 | 5–9 |
| `media/set.glb`, `media/cards.glb`, `media/car.glb`, `media/tex/` | Shared generated scene inputs, also pinned by later packages | 1–9 |
| `assets/` | Generated audio cache (`made.jsonl` recipes + hash-named WAVs), 15 MB | Part 1 |
| `stills/` | Part 1 look/probe/turn stills, 79 MB, git-ignored | 1 (evidence) |
| `evidence/` | Early workshop probes: car, coupe, interior, frames, baseline, text proofs, 45 MB | 1–2 (evidence) |
| `dynamic/` | A separate 57 MB dynamic-camera prototype with its own `out/dynamic_silent.mp4`; **not an episode** | prototype |
| `soundtrack` roots: `audio/mix.py`, `audio/mix.sh`, `audio/{music,sfx,synth,stems}` | Part 1 soundtrack and shared source audio | 1–9 |
| `audio/mix_part2..4.py`, `audio/mix_part2.sh` | Early episode mixers, no package/rebuild wrapper | 2–4 |

**No Part 1 script or board document exists.** Its dialogue and action live only in `blocking.json` and the scene code. **No Part 3 build wrapper exists.** Part 3 was rendered and muxed by hand from `club.tsx` + `part3/shots.json` + `audio/mix_part3.py`.

### 2.2 Per-episode map

Sizes are measured directory totals; some shared roots are not repeated.

| # | Title | Status | Script | Board / pin | Assets | Audio | Evidence / stills | Outputs / release | Rebuild cover |
|---|---|---|---|---|---|---|---|---|---|
| 1 | The Corner (pilot) | LEGACY MASTER, no ZIP | none | `blocking.json`; no core pin; `kit/`+`src/` | 128 MB characters, `media/cast` 41 MB, set/cards/car/tex | `mix.py`+`mix.sh`; stems 78 MB, music/sfx/synth ~39 MB, mix/premix 31 MB | `stills/` 79 MB, `evidence/` 45 MB, poster 1.7 MB | 3 masters 37 MB; `out/eng`+`up`+`graded` 4.85 GB | `build.sh` then `audio/mix.sh`; **no verification, no package** |
| 2 | You're All Jackets | LEGACY MASTER, no ZIP | dialogue inside board | root `storyboard/` 980 KB; `part2/blocking.json`; no core pin | `media/part2` 13.4 MB | `audio/part2` 138.4 MB, VO 6.4 MB | `evidence/part2_frames` 1.2 MB | 2 masters 21.8 MB; `out/part2` 1.66 GB incl. `eng` 1.59 GB | `build_part2.sh`; no verify/package |
| 3 | Destiny | LEGACY MASTER, no ZIP | dialogue inside board | `part3/storyboard` 1.8 MB, `part3/shots.json`; **no core pin** | `media/part3` 43.9 MB, `club/` 0.7 MB | `audio/part3` 75 MB, VO 2.5 MB | `part3/stills` **28.6 MB**, contact sheet | `out/part3` 1.76 GB incl. `eng` 1.69 GB; master inside folder | **no build wrapper**; manual render + mux |
| 4 | The Lift | LEGACY MASTER, no ZIP | dialogue inside board | `part4/storyboard` 224 KB, `shots.json`, `jaw.json`, `talk.json`; no core pin | `media/part4` 3.5 MB | `audio/part4` 79.9 MB, VO 2.6 MB | `out/part4/review-stills` 16 MB, `out/part4/stills` 3.3 MB, contact sheet | master `out/part4.mp4` 21.2 MB; `out/part4/eng` 1.88 GB | `build_part4.sh`; no verify/package |
| 5 | Something Borrowed | FROZEN FALLBACK | `part5/SCRIPT.md` | `part5/storyboard` 1.7 MB; self-contained modules + `part5/lib` | `media/cast_part5` 20 MB, `media/part5` 2.8 MB | `audio/part5` 113 MB, VO 3.2 MB | `part5/evidence` **27.4 MB**, `out/part5/verification` 14 MB, comparisons 2 MB | 3 masters 106 MB, workprint 12 MB, proof 3 MB, ZIP in `legacy-deliveries` | package + verified reproduction; **no delivery** |
| 6 | Bed and Breakfast | FROZEN | `part6/SCRIPT.md` | `part6/storyboard`; **uses `shared/`, no pin** | `media/cast_part6` 9.6 MB | `audio/part6` 110 MB | `out/part6/comparisons` 7.3 MB, `refs` 7.7 MB, `verification` 18 MB | master + `v1` 40.8 MB, workprint, ZIP in `legacy-deliveries` | `workflow/rebuild.py` + package; **no delivery** |
| 7 | Dress Code | FROZEN, 4 editions | `part7/SCRIPT.md` | `part7/storyboard`, `core/`; 3 complete edition trees | `media/cast_part7` 20 MB; `media/part7` README only | `audio/part7` 126 MB | `out/part7/comparisons` 22 MB, `detail` 21 MB, `draft` 12 MB, `review` 12 MB, `verification` 12 MB | master 42.5 MB, ZIP 86 MB, delivery 364 MB; editions 1.91 GB total | package + delivery + `rebuild.py`; editions have their own |
| 8 | The Fourth Burger | FROZEN, 2 editions | `part8/SCRIPT.md` | `part8/storyboard`, `core/` + `control/` | `media/cast_part8` 29.4 MB, `media/part8` 9.5 MB | `audio/part8` 121 MB | `comparisons` 14 MB, `detail` 29 MB, `review` 11 MB, `verification` 10 MB | 2 masters 81 MB, 2 ZIPs 420 MB, 2 deliveries 1.00 GB | package + delivery + `rebuild.py` |
| 9 | Like You Always Do | **TIER-1 CANDIDATE, active** | `part9/SCRIPT.md` | `part9/storyboard`, `core/` + `control/` + `reference/` | `media/cast_part9` 64.5 MB, `media/part9` 20.1 MB | `audio/part9` 120 MB | `comparisons` 16 MB, `detail` 292 MB, `review` 115 MB, `early` 166 MB, `studies` 119 MB, `verification` 0.5 MB | candidate 45.7 MB + candidate folder 13 MB; review 19 MB; **no master, ZIP or delivery** | default build stops at candidate; release pending |

### 2.3 Where each part uses a different structure

| Slot | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| `partN/` source folder | **no** (root) | yes, but board at root | yes | yes | yes | yes | yes | yes | yes |
| One build wrapper | `build.sh` | `build_part2.sh` | **no** | `build_part4.sh` | yes | yes | yes | yes | yes |
| Pinned core | no | no | no | no | self-contained + `lib` | **no** (`shared/`) | `core/` | `core/`+`control/` | `core/`+`control/`+`reference/` |
| `audio/partN` | root `audio/stems` | yes | yes | yes | yes | yes | yes | yes | yes |
| `media/cast_partN` | `media/cast` | no (`media/part2`) | no (`media/part3`) | no (`media/part4`) | yes | yes | yes | yes | yes |
| Master at `out/partN.mp4` | **no** | **no** (inside folder) | **no** (inside folder) | yes | yes | yes | yes | yes | **no master** |
| Candidate/hash gate | no | no | no | no | no (auto) | no (auto) | no (auto) | **yes** | **yes, active** |
| Production ZIP | **no** | **no** | **no** | **no** | legacy | legacy | yes + editions | yes ×2 | **no** |
| Delivery folder | no | no | no | no | no | no | yes | yes ×2 | no |
| `INDEX.md` | no | no | no | no | no | no | no | **delivery-relative** | **delivery-relative** |
| Verification / rebuild proof | no | no | no | no | yes | yes | yes | yes | in progress |

### 2.4 Naming traps that make the tree hard to read

These are real, not hypothetical:

- Root `blocking.json` is **Part 1**; `part2/blocking.json` is **Part 2**; `dynamic/blocking.json` is a prototype.
- Root `storyboard/` is **Part 2**, while `part3/storyboard` and `part4/storyboard` are their own.
- `out/master*.mp4` is **Part 1**, not a series master.
- `out/part2/master_sound.mp4` and `out/part3/part3.mp4` are the only masters stored **inside** an episode output folder.
- `workflow/` is **Part 6 only**, despite the generic name.
- `shared/` is **Part 6 only**, despite the generic name.
- `part5/lib/` is **not Part 5 source**; it is the vendored CPython graphics wheels used by Parts 5–9.
- `characters/` is early cast source; `media/cast_sh2/` is current cast source; `media/cast/` is regenerated Part 1 snapshots; `media/cast_partN/` is per-episode posed snapshots.
- `assets/` holds generated audio, not visual assets.
- `evidence/` at root is early workshop evidence, not a release verification folder.
- `dynamic/` is a prototype, not an episode.
- `part3/stills/` is review material stored inside the source directory, unlike 4–9 which keep stills under `out/`.
- `part5/master_v1.mp4`, `master_v2.mp4`, `part6/v1.mp4` are historic masters inside output folders.
- `out/part7-original`, `part7-clock-first`, `part7-1931` are **editions**, not episodes.
- Both Part 8 editions use a file literally named `Part-8-production.zip`; only the parent folder distinguishes them.
- `Part-5-production.zip` and `Part-6-production.zip` live in `out/legacy-deliveries/`, not in `out/part5/` or `out/part6/`.
- `part8/INDEX.md` and `part9/INDEX.md` are written for the **delivery layout** (`editorial/`, `auditions/`, `models/`, `partN.mp4`) and their links are broken in the working tree. The valid copies are `out/part8/delivery/INDEX.md`, `out/part8-knitter/delivery/INDEX.md` and, later, `out/part9/delivery/INDEX.md`.
- `part8/INDEX.md` and `part9/INDEX.md` link `production_report.md`, which also only exists under `out/partN/`.
- `out/build.log` for Part 1 still records the older 900-frame / 30-second build, while `out/master*.mp4` are 1710 frames / 57 seconds. `evidence/gate.json` is current at 1710; `out/build.log` is stale and must not be quoted as proof for the present master.

---

## 3. One standard episode layout

### 3.1 Principle: one logical episode, not one physical folder

The modern production flow in `FILMMAKING.md` is **logical**, spread over five roots:

```
partN/  +  audio/{mix_partN.py,partN/,vo/partN/}  +  media/{partN/,cast_partN/}  +  out/partN/  +  out/partN.mp4
```

Moving these into `episodes/partN/` would invalidate `PYTHONPATH`, relative imports, `prepare.py` input lists, `source_hashes.json`, `storage.py` path checks, package `input-manifest.json`, delivery `SHA256SUMS` and every README link. **Do not physically consolidate.** Give each episode one **view** (index + optional symlinks) over the five existing roots.

### 3.2 Target layout (already matched by Part 8; Part 9 except release)

```
corner/
├── FILMMAKING.md                 # live process/continuity; only source of truth for latest/next
├── PLAN_NEXT.md
├── SERIES.md                     # NEW: status-only table of all episodes (release-time updates)
├── AGENTS.md
├── build_partN.sh                # one wrapper per episode; modes: review|prep|pack|promote|verify|deliver
├── partN/
│   ├── EPISODE.md                # NEW: immutable release card (status, hashes, paths, ending pointer)
│   ├── README.md                 # build/restore/editing guide
│   ├── INDEX.md                  # delivery-relative reading index (copy in delivery is canonical)
│   ├── SCRIPT.md                 # permanent line IDs
│   ├── board.py  cut.py  play.py # editorial + performance + cameras
│   ├── prepare.py  package.py  rebuild.py  deliver.py  storage.py
│   ├── core/                     # pinned engine for this episode (from Part 7 onward)
│   ├── control/                  # optional pinned comparison baseline (Parts 8–9)
│   ├── reference/                # optional accepted reference material (Part 9)
│   ├── storyboard/
│   │   ├── initial.md/json/png    # provisional board
│   │   ├── STORYBOARD.md/json/png # conformed board
│   │   └── Illustrated.pdf
│   └── approved.json             # content-hash take lock
├── audio/
│   ├── mix_partN.py              # soundtrack source of truth
│   ├── partN/                    # dialogue/atmos/foley/music/premix + mix.wav
│   └── vo/partN/                 # approved raw takes; never overwrite
├── media/
│   ├── partN/                    # posed props, food, combined inspection poses
│   └── cast_partN/               # posed cast snapshots + triangles.json
└── out/
    ├── partN.mp4                 # APPROVED MASTER (canonical name)
    ├── partN-versions.md         # only when more than one edition exists
    ├── partN-<edition>.mp4       # additional frozen edition master
    └── partN/
        ├── EPISODE.md -> ../partN/EPISODE.md   # optional view link
        ├── candidate.mp4         # TIER 1 mutable render
        ├── candidate.sha256      # TIER 1 gate
        ├── review.mp4            # current full review render
        ├── workprint.mp4         # first full audiovisual draft, preserved
        ├── verification/         # checks, reproduction.json, preservation.json, logs
        ├── comparisons/  detail/ # review evidence
        ├── checker/tools/        # bundled preflight checker
        ├── captions.srt  contact_sheet.jpg
        ├── production_report.md  production_report.pdf  Picture-notes.pdf
        ├── source_hashes.json  mixcheck.json  blender_import.json
        ├── Part-N-production.zip + .sha256
        └── delivery/             # self-contained release folder + SHA256SUMS
```

Rules:

- **One new episode number, one new folder set.** Never reuse `partN`, `audio/partN`, `media/partN` or `out/partN`.
- **Pin the core.** Parts 7–9 show the correct pattern. Part 6's `shared/` is frozen and must not be reused for a new episode.
- **Never hand-edit** `shots.json`, `performance.json`, `cameras.json`, `animation.json`, `articulation.json`; they are generated and recorded.
- **Two-tier contract:**
  - Tier 1 = `out/partN/candidate.mp4` + `candidate.sha256` + review/verification/comparisons/detail. It may re-render as often as needed; it must not pack, promote, deliver or edit `FILMMAKING.md`/`SERIES.md`.
  - Tier 2 = only after the user names the exact candidate SHA-256: `promote` → `verify` → update Continuity facts + next episode + `SERIES.md` → `pack` fresh name → isolated `rebuild.py` → `deliver`. Only this tier may change the release view.
- **Editions:** repeat the whole triple `out/partN-<edition>/ + out/partN-<edition>.mp4`; update `out/partN-versions.md`; each edition has its own package, delivery and SHA256SUMS.
- **`EPISODE.md` is a release card, not a second continuity document.** It records immutable facts and pointers; `FILMMAKING.md` remains authoritative for the current story state and next episode.

### 3.3 `EPISODE.md` template

```markdown
# Part N — Title
Status: FROZEN | FROZEN-FALLBACK | LEGACY-MASTER | TIER-1 (unapproved)
Master: out/partN.mp4 — frames, seconds, sha256
Other masters: out/partN-<edition>.mp4 — sha256
Package: out/partN/Part-N-production.zip — sha256
Delivery: out/partN/delivery/ — SHA256SUMS verified <date>
Source of truth: partN/SCRIPT.md, partN/storyboard/, partN/{board,cut,play}.py
Pin: partN/core/ (commit/date), control/ (if any)
Audio: audio/mix_partN.py, audio/partN/, audio/vo/partN/, approved.json
Assets: media/partN/, media/cast_partN/
Ending check: README/INDEX frames A–B with sound
Rebuild: <exact command>
Do not touch: <masters, packages, delivery, takes, editions>
Last verified: <date>, reproduction.json status
```

For Parts 1–4, write an `EPISODE.md` that says **LEGACY-MASTER, no package, navigation only** and points at the flat-root files. For Part 9, write **TIER-1 — candidate only, do not archive**.

### 3.4 Conformance and adapters

| Part | Conforms to target? | Safe adapter (later, not now) |
|---|---|---|
| 1 | No: flat root, no script/core/package | `part1/EPISODE.md` doc-only; package the existing root build + audio; never move root files |
| 2 | Partial: board at root, master inside output | `part2/EPISODE.md`; document root board; package; add `out/part2.mp4` only after verified pack |
| 3 | No: no wrapper, master inside output, stills in source | Write `build_part3.sh` first; package; then add `out/part3.mp4` only after hash match |
| 4 | Partial: wrapper, no verify/package | Add package/rebuild, then verified `out/part4.mp4` already canonical |
| 5 | Mostly: self-contained, no `core/`, no delivery | Leave frozen; document `lib/` and legacy ZIP |
| 6 | Partial: `shared/` not pinned, no delivery | Leave frozen; document `workflow/` and legacy ZIP |
| 7 | Yes, but 4 trees and no version index | Leave frozen; add `out/part7-versions.md` only as documentation |
| 8 | **Yes** (canonical model) | None |
| 9 | Yes except release | Finish tier 1 → tier 2 through the normal wrapper |

---

## 4. Navigation for yazi (without moving anything)

### 4.1 `SERIES.md` — the durable index

A tracked, release-time-updated table:

| # | Episode | Status | Master | Package | Delivery | Script | Board | Core | Hash |
|---|---|---|---|---|---|---|---|---|---|

Status vocabulary: `PLANNING`, `TIER-1`, `FROZEN-FALLBACK`, `FROZEN`, `LEGACY-MASTER` (no package), `EDITION`.
`SERIES.md` must be updated **only in tier 2**, in the same edit as the Continuity facts, so an unapproved candidate cannot drift it. It is a map, not a second source of truth.

### 4.2 `series/` — generated symlink view

Create (later, in Phase 1) a git-ignored `series/` containing one folder per episode:

```
series/01-the-corner/
  EPISODE.md      -> ../../part1/EPISODE.md (or a card for legacy)
  master.mp4      -> ../../out/master_sound.mp4
  master-silent   -> ../../out/master_silent.mp4
  source/         -> symlinks to build.sh, edit.tsx, blocking.json, kit, src, set.sculta, cards.sculta, car, scene, tex
  audio/          -> symlinks to audio/mix.py, audio/mix.sh, audio/music, audio/sfx, audio/stems
  stills/         -> ../../stills
  evidence/       -> ../../evidence
  package/        -> (for 1–4: "none — see EPISODE.md")
  outputs/        -> ../../out
```

For Part 2, `source/` links `part2/`, `edit_part2.tsx`, `build_part2.sh`, root `storyboard/`; `master.mp4` links `out/part2/master_sound.mp4`; `outputs/` links `out/part2`.
For Part 3, `source/` links `part3/`, `club.tsx`, `club/`; `master.mp4` links `out/part3/part3.mp4`.
For Part 4, `source/` links `part4/`, `lift.tsx`, `build_part4.sh`; `master.mp4` links `out/part4.mp4`.
For Parts 5–8, `source/`, `audio/`, `media/`, `package/`, `delivery/` link the real roots. For Part 7 add `editions/` links; for Part 8 add both editions.
For Part 9, show `candidate.mp4` and `candidate.sha256`, label `IN PROGRESS`, and **no package link**.

Why symlinks are safe here:
- zero bytes and zero duplicate data; yazi follows them with `l`/`Enter`.
- `find` and build scripts do not follow symlinks by default; keep it out of every package glob.
- Add `series/` to `.gitignore`; generate it from a small script so it cannot rot.
- Never point a build path through `series/`; it is a view only.

If symlinks are unacceptable later, `SERIES.md` plus one `EPISODE.md` per episode achieves 80% of the navigability with zero filesystem risk.

### 4.3 Reading order for a human in yazi

1. `SERIES.md` — what exists and what is frozen.
2. `series/NN-slug/` — one episode, everything one keypress away.
3. `EPISODE.md` — status, hash, package, ending check, rebuild command.
4. `out/partN/delivery/INDEX.md` — the readable release index (8–9); README for 1–7.

---

## 5. Graded archive and delete safety scale

### 5.1 Non-negotiable rules

1. **Grade 0 and Grade 1 are never in a cleanup batch.** No exceptions.
2. **Never delete the last rebuildable copy.** An episode may lose working files only when at least one verified production ZIP or delivery exists, plus a tested build. Parts 1–4 fail this today; Part 9 fails it by definition.
3. **Keep → verify → archive → checksum → test extraction → only then delete.** No archive without a `MANIFEST.sha256`; no deletion on the same day as the archive.
4. **Archive stays inside this project's `out/`.** No `/mnt`, no chat attachment, no external export. `FILMMAKING.md` forbids it.
5. **Never lossy-compress** a master, package, delivery, approved take, source model, script/board/JSON record, or anything whose hash is recorded.
6. **Frozen release paths are read-only.** Cleanup scripts must resolve paths and skip `out/legacy-deliveries/`, every `out/partN/delivery/`, every `Part-*-production.zip`, every edition tree, and all masters.
7. **Active episode is a no-go zone.** No cleanup under `out/partN` while `candidate.sha256` is newer than the last release, or while a renderer/session is running. Require 24 h of no writes and explicit status.
8. **Hash before and after.** Every batch starts and ends with `sha256sum -c` of the release manifest; any mismatch stops the batch.
9. **Two independent lists must agree.** Generate the deletion/archive list twice (different tools or order); diff them before acting.
10. **Record space.** `du -sb` before/after; the batch report says what was expected and what was recovered.

### 5.2 Grade table, largest to smallest

| Grade | Class | Examples and measured size | Action | Verification |
|---|---|---|---:|---|
| **0** | Crown jewels — never move, compress or delete | 12 logical masters (~0.5 GB; 19 files counting silent/historic variants); 8 logical production packages plus edition/evidence/sound copies, 26 ZIP files in all (2.44 GB gross); Part 7/8 deliveries (1.9 GB gross); approved takes/cache 38 MB; source, pins, guides | Checksum and index only | `sha256sum`, package `input-manifest.json`, delivery `SHA256SUMS` |
| **1** | Rebuild records — keep with the package | `shots/performance/cameras/animation/articulation.json` (~15 MB total); `approved.json`, `input-manifest.json`, `source_hashes.json`, `reproduction.json`, `preservation.json`, `candidate.sha256` | Keep; archive only inside its own package | Match `source_hashes.json` and `reproduction.json` |
| **2** | Review evidence — archive after checksum, lossy allowed | Review images **688.5 MB** (detail/review/early/studies/comparisons/root stills/evidence); review/workprint/candidate MP4s ≈0.6 GB; PDFs/reports | Archive as one verified bundle; optionally JPEG/WebP or 360p review copies | Visual spot check + archive manifest |
| **3** | Regenerable — delete only after a tested rebuild | Frame caches **10.01 GB** (10,198 PNGs + 1,710 symlinks); `media/cast` 41 MB; Part 3 stills 28.6 MB; storyboard PNG/PDF; audio stems ~0.9 GB; `__pycache__` 5.3 MB | Prove rebuild → delete; no archive needed (keep manifest only) | `build_partN.sh`/`build.sh` + candidate/master hash |
| **4** | Duplicates — dedupe, never delete the last path | 367 groups, **1.49 GB** repeated; conservative working-vs-delivery overlap ≈0.6 GB | Optional hardlink/reflink after full hash; keep both paths | `sha256sum` both paths; inode check |
| **5** | Disposable — delete after listing | `__pycache__` 5.3 MB, `.ruff_cache` 80 KB, `kit/gate.py.orig-1923` 15 KB, 8 zero-byte log files, stale `.partial`/tmp, `/tmp` samples | Delete directly; record path+size | `git status --ignored`; no build reads them |

The grades are deliberately ordered by **risk**, not by size. The largest user is Grade 3 because it is regenerable; the most valuable is Grade 0.

### 5.3 What may be irreversibly compressed

Measured samples:

| Input | Output | Ratio |
|---|---|---:|
| Detail PNG 920 KB | JPEG q3 187 KB / WebP q90 151 KB | 20% / 16% |
| Dialogue WAV 22.1 MB | FLAC 5.3 MB | 24% |
| Music WAV 22.1 MB | FLAC 7.3 MB | 33% |
| Atmos WAV 22.1 MB | FLAC 9.7 MB | 44% |
| Foley WAV 22.1 MB | FLAC 3.2 MB | 15% |
| Premix WAV 22.1 MB | FLAC 10.3 MB | 47% |
| 24-bit mix 16.6 MB | FLAC 10.6 MB | 64% |
| Review MP4 14.4 MB | 360p CRF 26 2.49 MB | 17% |

Allowed:

- Grade 2 stills → JPEG/WebP; review/workprint copies → 540p/360p H.264.
- PCM stems → FLAC **after** the package is verified; lossless, so not irreversible.
- Root `stills/` (Part 1 look/probe) and root `evidence/` images → one compressed evidence bundle.

Forbidden:

- Any master, ZIP, delivery, approved take, `characters/`, `media/cast_sh2`, `media/set.glb`, `media/cards.glb`, `media/tex/p4`, `media/part5/textures`, `media/part4/car_*_uv.glb`, `part5/lib`, source textures.
- Any PNG/JSON whose exact bytes are recorded in a verification manifest.

### 5.4 What may be regenerated (and how)

| Regenerable | Producer | Caveat |
|---|---|---|
| `out/eng`, `out/up`, `out/graded`, `out/part{2,4}/eng` | `build.sh`, `build_part2.sh`, `build_part4.sh` | Full re-render; verify master hash first |
| `out/part3/eng` | **no wrapper today** | Blocked until `build_part3.sh` exists |
| `media/cast/*.glb` | `kit/cast_export.py` | Part 1 snapshots; not a source |
| Storyboard PNG/PDF | `make_board.py`, `plates.py` | Keep the JSON/MD/script |
| `out/partN/comparisons`, contact sheets, review renders | `core/check.py`, `print.py`, `plates.py` | Recut-dependent |
| Audio stems/premix | `audio/mix_partN.py` | Requires approved takes + music/sfx |
| Posed GLBs in `media/cast_partN` | `prepare.py`/export | Inspection only |
| `assets/*.wav` | `made.jsonl` + external Sao/Tokensynth | Only if the external generator is preserved; otherwise keep |

### 5.5 Never-move register

| Path | Why |
|---|---|
| `out/master.mp4`, `master_silent.mp4`, `master_sound.mp4` | Part 1 masters; two names are ambiguous |
| `out/part2/master_{sound,silent}.mp4` | Part 2 masters stored inside the output folder |
| `out/part3/part3.mp4`, `master_silent.mp4` | Part 3 masters; no wrapper |
| `out/part4.mp4` | Part 4 master |
| `out/part5.mp4`, `out/part5/master_v{1,2}.mp4` | Frozen fallback and its histories |
| `out/part6.mp4`, `out/part6/v1.mp4` | Frozen master and history |
| `out/part7.mp4` + `out/part7-original|clock-first|1931/**` | Four frozen editions; entire trees |
| `out/part8.mp4`, `out/part8-knitter.mp4` + both delivery trees | Two frozen editions |
| `out/legacy-deliveries/**` | Original Part 5/6/7 packages, evidence, reconciliation |
| Every `Part-*-production.zip`, `*-sound-and-models.zip`, `*-evidence.zip`, `SHA256SUMS` | Release bytes and path lists |
| Every `out/partN/delivery/**` | Self-contained release; `FILMMAKING.md` requires preserving it |
| `out/partN/verification/{reproduction,input-manifest,preservation}.json`, `source_hashes.json` | Proof of rebuild |
| `partN/{SCRIPT.md,board.py,cut.py,play.py,core/**,control/**,reference/**,approved.json}` | Source of truth and take lock |
| `audio/vo/**`, `audio/music/neon_drive_bed.wav` | Performance; raw takes are irreplaceable |
| `media/cast_sh2/**`, `media/set.glb`, `media/cards.glb`, `media/tex/p4/**`, `media/part5/textures/**`, `media/part4/car_*_uv.glb`, `kit/glb.py`, `part5/lib/**` | Shared pinned rebuild inputs |
| `characters/**`, `car/**`, `club/**`, `set.sculta`, `cards.sculta`, `tex/**` | Early-episode rebuild source |
| `out/part9/candidate.mp4`, `.sha256` | Active tier-1 gate; do not touch |
| `FILMMAKING.md`, `PLAN_NEXT.md`, `AGENTS.md`, `RESTORE_PART5.md`, `out/part8-versions.md` | Process and release pointers |
| `out/legacy-deliveries/reconciliation.json`, `retired-exports.json` | Historical path inventory |

---

## 6. Phased plan, effort and space

Effort assumes the existing toolchain and one careful operator/session. "Space" is net change; negative is reclaimed.

| Phase | Work | Effort | Space | Risk | Exit gate |
|---|---|---:|---:|---|---|
| **0. Pin** | Generate `SERIES.md`, one `SHA256SUMS` over all Grade 0 files, record `du`/file counts, write `EPISODE.md` cards. Read-only. | 3–4 h | 0 | None | Two independently generated manifests agree |
| **1. Navigate** | Add `SERIES.md`, generated `series/` symlink view, `EPISODE.md` for 1–9. Delete only Grade 5 junk. **No `out/` data touched.** | 4–6 h | **−6 MB** | None | `sha256sum -c` Grade 0 passes; no frozen path changed |
| **2. Rescue 1–4** | Write `build_part3.sh`; add package/rebuild for 1–4; isolated rebuild of each; record hashes; place new ZIPs under `out/`. | 3–4 d | **+0.6–0.9 GB** | Medium | Each rebuilt master hash matches; ZIP `input-manifest` verifies |
| **3. Retire frames** | Delete `out/eng`, `out/up`, `out/graded`, `out/part2/eng`, `out/part4/eng`, then `out/part3/eng` only after Phase 2. Keep masters, packages, deliveries. | 1 d + renders | **−10.01 GB** | Medium | Phase 2 gate passed; one fresh candidate encode per part succeeds |
| **4. Cold audio** | Archive per-episode float stems as FLAC after package verification; keep `mix.wav` and all takes. | 4–6 h | **−0.6 GB** | Low | FLAC decodes; package hashes unchanged |
| **5. Review media** | Archive and lossy-compact review stills/videos for frozen 1–8; defer all Part 9 material. | 6–8 h | **−0.55 GB** | Low | Visual spot check; archive manifest verifies |
| **6. Dedupe *optional*** | Hardlink/reflink working-vs-delivery copies after full hash. Never remove either path. | 2 h | **−0.6 to −1.5 GB** | Low | Both paths hash-identical; release paths still exist |
| **7. Legacy evidence** | Archive root `stills/`, `evidence/` images/GLBs, `dynamic/` prototype as one verified bundle. | 4 h | **−0.14 GB** | Low | Bundle extracts; source links still resolve |
| **Total** | | **≈6–8 working days** | **−11.3 to −12.6 GB net** | | End state ≈5.1–6.4 GB |

Double-counting note: Phase 4/5/6 overlap at the margins, so the range is deliberately conservative. Phase 3 is 87–89% of the total win.

### 6.1 The safest first cleanup

**Do only Phase 0 + Phase 1. Do not start with the 10 GB of frames.**

1. Add `SERIES.md` and `series/` as a **view**: symlinks only, no data copied, no release path changed.
2. Add `partN/EPISODE.md` cards for 1–8 and a `TIER-1 / DO NOT ARCHIVE` card for 9.
3. Remove **only** ignored, non-rebuildable junk: `__pycache__` (5.3 MB), `.ruff_cache` (80 KB), `kit/gate.py.orig-1923` (15 KB), the 8 zero-byte log files. Leave `.blend1`, logs, stills and every frame.
4. Run `sha256sum -c` on the Grade 0 manifest before and after. Nothing under `out/part9/` is read or written.
5. Do not run a build. Do not recompress. Do not edit `FILMMAKING.md` or `PLAN_NEXT.md`.

This gives yazi a clean, numbered entry point for every episode in under an hour of actual filesystem work, cannot invalidate any film, and is fully reversible (delete `SERIES.md` and `series/`).

### 6.2 Why not the frames first

Deleting 10 GB is tempting and would be safe **only** if Parts 1–4 had verified packages. They do not. Part 3 has no build wrapper; Parts 1, 2 and 4 have never had a recorded isolated rebuild. Deleting their frames first would make the live tree the *only* copy of the render inputs and the only record of how Part 3 was invoked. That violates “never delete the last rebuildable copy.” Package first, prove the rebuild, then delete.

---

## 7. Risks and open questions

1. **Part 9 is live.** Any plan that touches `out/part9/` must wait for a lock or a named candidate. Today the candidate has changed twice within 20 minutes.
2. **Part 3 is the highest long-term risk.** No `build_part3.sh`, no package, master inside `out/part3/`, manual render/mux. It should be packaged before any other cleanup.
3. **`partN/INDEX.md` is delivery-relative.** Do not “fix” its links in the source tree without understanding that the package and `deliver.py` compare it byte-for-byte in the delivery. Point readers at `out/partN/delivery/INDEX.md`.
4. **Git is not a backup for takes or releases.** `out/` is ignored except `*.txt`; `audio/` is ignored except mixers; `part5/lib`, Part 5 evidence and generated JSON are ignored. The ZIPs are the restore path.
5. **Release duplication is intentional.** Delivery folders contain their own package and master so they can be moved as a unit. Deleting “duplicates” would break that property. Only hardlink/reflink with approval, and never remove the delivery path.
6. **Same-host reproducibility is assumed.** GPU/driver/encoder changes can change bytes. Keep the environment notes in `EPISODE.md`.
7. **The 12 masters include historic versions.** `master_v1/v2`, `part6/v1`, and three Part 7 editions are not redundant; they are frozen records. Do not collapse them.
8. **`SERIES.md` can become a third drifting guide.** It must be release-only and status-only; `FILMMAKING.md` stays the single live continuity source.

### Recommended immediate next action

Do Phase 0 and Phase 1 only, in a single short session, with the Grade 0 manifest generated first. Then schedule Part 3 packaging before any space cleanup.
