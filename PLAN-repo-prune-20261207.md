# Repo prune & reorganise — plan

Surveyed 2026-12-07. Working tree is **22 GB** across 17 top-level entries; git tracks only **449
files**, with ~1,600 untracked and 40 staged-but-uncommitted changes.

Two facts that shape everything below:

1. **Disk is not the problem.** 468 G volume, 275 G free. The cost of the mess is *deciding what is
   true*, not space. So the plan optimises for "one canonical copy of everything", and reclaiming
   ~14 GB is a side effect.
2. **The most valuable work is the least committed.** `work/2026-12-06-gta-sa-corner/` (298 files,
   94 MB of source/evidence), `work/2026-12-06-gta-sa-refs/` (459 files) and
   `work/2026-12-07-cast-v2-audit/` (200 files, 45 MB) are almost entirely untracked. Every
   `final.mp4` and `out/master.mp4` is gitignored by design. One bad `rm -rf` or one lost laptop and
   The Corner rebuild and its reference corpus are gone.

---

## 1. What exists, by category

### A. Deliverables — the films (keep, always)

| path | what | state |
|---|---|---|
| `films/002-one-session-soldier` | first soldier film, 3.3 MB mp4 | shipped, pre-tactical era |
| `films/003-soldier-v2` | soldier v2 | shipped |
| `films/004-bunker-explainer` | bunker explainer v3 | shipped |
| `films/005-bunker-workprint` | bunker v4, workprint-first | shipped |
| `films/006-bunker-fastkit` | bunker fastkit | shipped |
| `films/007-tactical-explainer` | tactical explainer v1 — the style origin | shipped |
| `films/008-why-cover-works` | tactical, v2 studio | shipped |
| `films/009-why-you-never-cross-an-open-doorway-…` | tactical | shipped |
| `films/011-why-you-clear-a-corner` | **current reference film**, 39 s, 1080×1920, `film.json` + `scene.json` | shipped, best-documented |
| `work/2026-12-06-gta-sa-corner/out/master.mp4` | **The Corner rebuild**, 30 s, 720×1280, 900 frames, all 6 gates green (07:03 and 16:39 builds) | current GTA film, but lives in `work/`, not `films/` |
| `work/2026-12-05-gta-sa-machinima/out/master.mp4` | The Corner v1 — the frozen baseline the rebuild is measured against | reference |

Sizes: `films/` 3.0 GB, of which only 60 MB is deliverables + source; the rest is 002–005 stills
and 2.6 GB of workprint frames.

### B. Live production systems (keep, tidy)

| path | what | verdict |
|---|---|---|
| `.agents/skills/tactical-explainer/` | 3 MB. v2 studio: STYLE_CARD, START_PROMPT, kit, gates, `archive/engine-v1` | **keep** — the tactical pipeline |
| `.agents/skills/gta-sa-film/` | 552 KB. SKILL, STYLE_CARD, kit (13 modules), assets (binding layer), scripts (`calibrate`, `gates`, `new_film`), references | **keep** — the PS2 pipeline, and the only place the measured numbers live |
| `.agents/skills/delete-comment/` | comment ratchet workflow | keep (used by `npm run lint:comments`) |
| `.agents/skills/{forma,make-the-film,rea-video}` | symlinks into `tools/` | keep — correct pattern |
| `.agents/skills/watch-skill/` | only `SKILL.md`; real tool is `tools/watch-skill` | decide: make it a symlink like the others |
| `tools/raea-dist/`, `tools/forma/`, `tools/watch-skill/`, `tools/rea-video/` | the render/analysis engines actually used | **keep** (4.7 GB) |
| `tools/bin/` | PATH wrappers | keep |
| `goose-thinking-proxy/` | working tool, committed, 44 KB | keep |
| `subtitles/` | 1.8 MB: 16 transcripts in 2 collections + `MODELING-PROCEDURE.md` | **keep** — cited as an input, and the raw research for the PS2 skill |
| `ref/` | 151 MB: `ps2_refstyle1–5.mp4`, `corner_camera.jpg`, `enemy-live-action`, `fs-ytP2dzZs`, `video-by-murphmaxxing`, `T68ZNF5HObA` | **keep** — the aesthetic ground truth is measured from these |
| `voices/` | 176 MB kokoro/piper TTS models for `<Speech>` | keep, local-only (already ignored) |
| `venv/` | 763 MB, referenced by `films/005` and `films/007` scripts | keep, local-only |
| `assets/film-kit/` | 24 MB, the only GLBs the films load; `USAGE.md` proves it by md5 | keep |

### C. R&D trees that are still the record of a decision (keep source, drop pixels)

| path | 45–230 MB of source | why it stays |
|---|---|---|
| `work/2026-12-05-ps2-style/` | style analysis that produced `style.md` / `style-v2.md` — the source of truth the fast spec names | the "make PS2 look" argument |
| `work/2026-12-06-gta-sa-refs/` | 12 authentic SA cutscene frames + `REFERENCE.md` + `stats.json` | the anti-self-referential anchor |
| `work/2026-12-05-gta-sa-machinima/` | The Corner v1 source + `REPORT.md` (the two withdrawn diagnoses are documented) | baseline |
| `work/2026-12-06-gta-sa-corner/` | build.sh, kit/, src/, scene/, tex/, evidence/, spec | current film |
| `work/2026-12-07-cast-v2-audit/` | 200 files, 45 MB: the face/proportion audit that produced `PLAN-cast-v2.md` | evidence for the cast decision |
| `work/{...,gta-sa-still}/`, `work/ref/` | single-frame ancestor + 4 camera refs | small, cited |
| `tmp/head-final/`, `tmp/skull-kit/` | 12.7 MB: parametric head + skull, named canonical inputs in `GTA-SA-SYSTEM` | the cast's ancestor |

### D. Derived pixels — rebuildable, the bulk of the mess (~9.9 GB)

| path | size | rebuilt by |
|---|---|---|
| `films/{006,007,008,009}/workprint/frames*` | 2.6 GB | each film's `build.sh` |
| `work/*/out/{eng,eng2,up,graded}` | 4.1 GB | `work/2026-12-06-gta-sa-corner/build.sh` |
| `tmp/castv2/out/{eng,up,graded}` + `tmp/castv2/audit/pv` | 3.2 GB | `tmp/castv2/build.sh` |

All of it is already gitignored, none of it is a deliverable, and every folder has a script that
regenerates it byte-for-byte (that is what the `G-REPRO` / REPRO-1 gates exist to prove).

### E. One-off exploratory scratch — dead ends, ~640 MB in `tmp/`

Three generations of "get a PS2 head":

- head hunt: `head-8-…-276314/5`, `head-final*`, `head-oneshot{,2,3,4}`, `head-photo-*`,
  `head-v3`, `head-v4`, `head-spec`, `head-forma`, `head-ref`, `head-tex`, `head-sa5`,
  `head-gta-look`, `ho3mine`, `baseheads`, `skull-kit`, `hair-kit`
- PS2 render hunt: `ps2-art`, `ps2-art2`, `ps2-fast`, `ps2-fast2`, `ps2-face`, `ps2-face-c2`,
  `ps2-head`, `psx-test`, `fifa05`, `ulowpoly`, `seedance`, `pipeline`
- film iteration: `fcmp`, `final`, `r3`, `r12a`, `r12b`, `walkaudit`, `_refshot`, `_vchk`,
  `char-1205-1548-285908`, `random-person.jpeg`
- plus **53 loose `*.py`** in `tmp/` root (220 KB) and 5 `q_*.sql` / `recall_*.sql`

They are superseded by `tmp/head-final` + `.agents/skills/gta-sa-film/kit/cast.py`. Their reports
(`REPORT.md`, `session-notes.md`) are the only part worth keeping.

### F. Duplicated or superseded copies (delete after one check)

| path | size | why |
|---|---|---|
| `tmp/ps2-tutorials/` | 263 MB | its transcripts were **already promoted** to `subtitles/ps2-era-blender` + `subtitles/blender-for-gta-modding` (all 8 ids accounted for). Only the 218 MB of downloaded video/audio is redundant; `EXTRACT.md` is still cited by `GTA-SA-SYSTEM`. |
| `tmp/prune/sessions.db.bak` | **2.2 GB** | a backup of the goose session DB. The live DB is 2.3 GB and healthy. This is the single largest item in the repo and it can never be needed. |
| `tmp/castv2/` | 3.3 GB (minus derived) | a fork of `work/2026-12-06-gta-sa-corner/` made for cast v2. Its master was rebuilt *into* the corner tree at 16:39, but `kit/cast.py` **diverges** (see §4). |
| `GTA-SA-SYSTEM/` | 96 KB, 9 files | a full spec (00–05 + 2 plans) marked **"awaiting approval. No code has been written."** — the skill it specified now exists and is implemented. Its decisions are re-stated in `gta-sa-film/references/`. |
| `.agents/skills/reverse-engineer-video/` | 80 MB (43 MB `examples/`) | a clone with its own history, gitignored. Keep the clone or drop it; it does not belong in the skills tree. |

### G. Root-level junk (all of it)

| file | size | what |
|---|---|---|
| `share.json`, `share.html` | 1.0 MB | a ChatGPT share export, "Using Claude In Goose" |
| `transcript.txt`, `tail.txt`, `assistant.txt` | 200 KB | dumps of that same conversation |
| `log_qn.txt` | 108 B | a failed `transcribe.py` run |
| `SPEC-fast-20261205-0612.md` | 8 KB | frozen spec for a **5 s** look test, superseded |
| `films/SPEC-look-20261204-1849.md` | 21 KB | frozen spec for the earlier 5 s test, superseded |
| `.archify/` | 2.3 MB | archify cache, regenerable |

### H. Vendored tools with zero live references (decide, don't delete blind)

`rg` over everything outside `tools/` and `archive/`:

| tool | size | inbound refs |
|---|---|---|
| `tools/obscura` | 220 MB | 1 (in `tmp/session-notes.md`) |
| `tools/archify` | 185 MB | 0 (`README.md` only) |
| `tools/cli-anything` | 97 MB | 0 (indexed in `TOOL-SKILLS.md`) |
| `tools/llmfit` | 44 MB | 0 |
| `tools/polyfork` | 8.8 MB | 1 (asset fetch) |
| `tools/fast-anything` | 4.2 MB | 0 |
| `tools/agentskills` | 3 MB | 0 (docs only, no skills) |
| `tools/blender-skills-arjun988` | 4 MB | 0 (but 94 skills in the index) |
| `tools/agent-vision-toolkit` | 42 MB | 9 (**used**) |

Note `tools/video-pass/` is **deleted on disk but still staged as `D`**, and `README.md` still
describes it as present.

---

## 2. The plan, in four passes

### Pass 0 — make the good stuff safe (do first, ~5 minutes)

Nothing else happens until this is done.

1. `git add -A` the three untracked R&D trees, then commit:
   `work/2026-12-06-gta-sa-corner/`, `work/2026-12-06-gta-sa-refs/`, `work/2026-12-07-cast-v2-audit/`.
   Add `kit/__pycache__`, `out/`, `stills/` to the ignore list first if they are noisy.
2. Promote the current GTA film into `films/` so both pipelines have the same shape:
   `films/012-the-corner/{final.mp4, edit.tsx, scene.*, src/, kit/, film.json, FINAL_REPORT.md}`
   copied from `work/2026-12-06-gta-sa-corner/`. The dated `work/` tree stays as the lab record.
3. Force-add the two deliverables that are currently unreachable from git:
   `films/011-…/final.mp4` (37 MB) and `films/012-the-corner/final.mp4` (7.6 MB), with a
   `.gitattributes` LFS or an explicit `!` rule. Otherwise "keep" means "keep on this disk only".
4. `git rm --cached` nothing yet; just resolve the staged `D tools/video-pass/*` by committing the
   deletion and fixing the two `README.md` lines that still describe it.

### Pass 1 — delete (≈14 GB, no information lost)

Ordered by confidence. Everything here is either generated, duplicated, or about a conversation.

1. `tmp/prune/sessions.db.bak` — **2.2 GB**. Verify first:
   `sqlite3 … 'pragma integrity_check'` on the live DB, `ls -la ~/.local/share/goose/sessions/`.
2. Derived frames: `films/{006,007,008,009}/workprint/frames*`,
   `work/*/out/{eng,eng2,up,graded}`, `tmp/castv2/out/{eng,up,graded}`, `tmp/castv2/audit/pv`
   — **9.9 GB**. Keep `out/master.mp4`, `out/poster.png`, `workprint/*.mp4`, `contact_sheet.png`,
   `evidence/`, `stills/` (a few hundred KB each and they are how you review without re-rendering).
3. `tmp/ps2-tutorials/media/` (218 MB) and `tmp/ps2-tutorials/{frames,tiles,watch,rea,stages}`
   — 30 MB. Keep `EXTRACT.md`, `txt/`, `subs/` until `subtitles/` is confirmed complete (it is).
4. Root junk: `share.json`, `share.html`, `transcript.txt`, `tail.txt`, `assistant.txt`,
   `log_qn.txt`, `tmp/snap.db-{shm,wal}`, `.archify/` — 3.3 MB, but it removes 6 files that look
   like project material.
5. The `tmp/` exploration dirs in §1E — **≈640 MB**, minus `head-final/` and `skull-kit/` (12.7 MB,
   which `GTA-SA-SYSTEM` names as canonical cast inputs and the skill's kit is derived from).
6. The 53 loose `tmp/*.py` and 5 `*.sql` — 220 KB. Two families with no consumer: goose
   session/telemetry probes (`tps_db1..8`, `analyze_sessions`, `trace_sessions…`) and Dec-5 bake
   experiments. If you want the telemetry answers kept, commit one script + its output, not 20
   near-identical variants.
7. `.agents/skills/reverse-engineer-video/examples/` (43 MB) or the whole clone if unused.

### Pass 2 — archive (move, don't delete)

Existing `archive/` is already a 1.9 GB frozen tree; this pass adds one layer and stops there.

- `GTA-SA-SYSTEM/` → `archive/goose-recipes/`-style subdir `archive/gta-sa-system-spec/`, with a
  one-line `README.md` saying which skill superseded which section. Do the same for
  `SPEC-fast-20261205-0612.md` and `films/SPEC-look-20261204-1849.md` → `films/_specs/`.
- `tmp/castv2/` (source only, ≈90 MB after Pass 1) → `work/2026-12-07-cast-v2-audit/castv2-fork/`,
  or land the divergence first (§4) and then delete.
- `films/002`–`005` workprint/stills → keep `final.mp4`, `edit.tsx`, `src/`, `SPEC.md`,
  `FINAL_REPORT.md`, `WORK_LOG.md`; move the rest to `archive/films-early/`. Saves ~120 MB and
  makes `films/` read as "9 films" instead of "9 films and 4 graveyards".
- Vendored tools from §1H: either keep in `tools/` as a capability library, or move to
  `tools/_vendor/{obscura,archify,cli-anything,llmfit,fast-anything,agentskills}` so the 8 tools
  the pipelines actually call are distinguishable at a glance. Do **not** delete `polyfork`
  (asset source) or `blender-skills` (indexed).

### Pass 3 — consolidate so it cannot rot again

1. **One scratch dir, by definition disposable.** Rename `tmp/` → `scratch/`, add `scratch/` to
   `.gitignore` wholesale, and put a `scratch/README.md` saying "everything here is deletable; if it
   matters, promote it in the same session". Every future AI session then has an obvious place to
   make a mess that costs nothing. This is the single highest-leverage change for the problem you
   described.
2. **One canonical copy of the cast.** Today `kit/cast.py` exists in three places:
   `.agents/skills/gta-sa-film/kit/cast.py` and `work/2026-12-06-gta-sa-corner/kit/cast.py` are
   byte-identical (`73cda7d2…`); `tmp/castv2/kit/cast.py` is **different** (`17af368d…`, newest,
   the v2 face) and `tmp/r12a/kit/cast.py` is a third copy of the old one. Also note the corner
   `build.sh` does *not* use `kit/cast_export.py` — it uses `scratch/cast_export_local.py`. Decide
   which is authoritative, diff the v2 face against the skill's kit, and either land it (with the
   10/10 gate output in `evidence/`) or archive it. Then delete the losers.
3. **Two archives become one.** `archive/` + `films-early/` + `shorts/` is already 1.9 GB and is
   itself unorganised (`archive/shorts/` has its own `docs/`, `kit/`, `lab/`, `projects/`, plus 3
   handoff docs). Add `archive/README.md` with a date and a one-line "why frozen" per subtree, and
   stop adding to it after this pass — otherwise "archive" becomes another `tmp/`.
4. **Fix the docs that lie.** `README.md` lists `video-pass` (deleted) and says `tools/` has
   `agent-vision-toolkit … watch-skill` while `tools/` also holds 8 more. `assets/USAGE.md` and
   `.agents/skills/TOOL-SKILLS.md` are accurate — use them as the model for a single
   `MANIFEST.md` at root: one table, path → what → canonical or derived → rebuild command.
5. **Say what is canonical in `work/`.** Six dated trees where the newest post-dates the oldest by
   two days and three of them are the same street film. Add `work/README.md`: one line per tree,
   "superseded by X" or "current". That is what a future session needs more than any cleanup.

---

## 3. Proposed end state

```
workspace/                     22 GB → ~8 GB, and every path has one meaning
├── README.md                  what this is; the manifest
├── MANIFEST.md                path → kind (canonical | derived) → rebuild command
├── .agents/skills/            tactical-explainer, gta-sa-film, delete-comment (+ symlinks)
├── films/                     one dir per film, source + report only
│   ├── _specs/                the frozen design specs
│   ├── 002 … 011              shipped; 011 is the reference film
│   └── 012-the-corner/        promoted from work/
├── work/                      dated R&D; source + evidence, no rendered frames
│   ├── README.md              which tree supersedes which
│   └── 2026-12-05-* … 2026-12-07-*
├── reference/                 ref/ + subtitles/ + the 12 SA frames   (was 2 dirs + 1 work tree)
├── tools/                     raea-dist, forma, watch-skill, rea-video, agent-vision-toolkit, bin
│   └── _vendor/               the rest, clearly not pipeline
├── assets/, voices/, venv/    local-only, ignored
├── archive/                   frozen 2026-12-07; one README; nothing new after this pass
└── scratch/                   NEW, ignored wholesale, always deletable
```

---

## 4. Decisions I need from you

1. **`films/002`–`005`**: keep fully, or keep the films and archive the stills/frames? (They are the
   lineage of 006–009; the `FAST_PATH.md` files cross-reference each other.)
2. **`GTA-SA-SYSTEM/`**: I am fairly confident it is superseded (the skill exists and is
   implemented, and the spec still says "no code written"). Archive, or finish and adopt it?
3. **Cast v2**: land `tmp/castv2/kit/cast.py` into `.agents/skills/gta-sa-film/kit/` as the new
   canonical cast (it is the newest, and its master is the one now in the corner tree), or archive
   it as an unproven experiment?
4. **Vendored tools** (`obscura`, `archify`, `cli-anything`, `llmfit`, `fast-anything`,
   `agentskills` ≈ 553 MB, zero inbound references): keep as a library, or archive?
5. **Deliverable mp4s in git**: force-add them (repo grows ~50 MB) or accept that the videos live
   only on this disk and keep a separate backup?
6. **`reverse-engineer-video`** clone (80 MB, gitignored, 43 MB of examples): keep, trim examples,
   or drop?

## 5. Order of work

| pass | what | risk | reclaims |
|---|---|---|---|
| 0 | commit untracked trees; promote The Corner to `films/012`; force-add 2 mp4s | none | — |
| 1 | delete derived frames, `sessions.db.bak`, root junk, `tmp/` experiments, loose scripts | none (all rebuildable) | ~14 GB |
| 2 | archive `GTA-SA-SYSTEM`, old spec files, 002–005 pixels, castv2 fork, vendored tools | low | ~0.7 GB |
| 3 | `scratch/` rename, one canonical cast, `MANIFEST.md`, `work/README.md`, fix `README.md` | low | — |
