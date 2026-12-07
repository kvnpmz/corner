# START HERE

*A note to future-you, written by past-you's assistant. One screen, no jargon.*

---

## What this file is

The repo got messy. There are now two documents: this one, and `PLAN-repo-prune-20261207.md`
(the long reasoning, only needed if you want to argue with a decision).

**Read this file. Ignore the other one.** Nothing in it needs a decision today.

---

## Where things stand — 2026-12-07 17:15

**Size: 22 GB → 9.5 GB.**

**Safe:** your best work is committed to git (`7ae7aa7`). 842 files that were untracked —
the corner film's source, its reference corpus, the cast audit.

**All films intact:** 9 in `films/`, 2 GTA masters in `work/`, 11 workprint videos,
5 contact sheets. Nothing you can watch or rebuild was removed.

**Removed, all of it:**
- Render frames — the raw PNG sequences videos are made from. They regenerate.
- A 2.2 GB backup of your chat history. The live one is healthy.
- 6 root files that were one exported ChatGPT conversation.

---

## Folder guide — what each top-level thing is

| folder | what it is | touch it? |
|---|---|---|
| `films/` | your 9 finished films | **yes, this is the product** |
| `work/` | dated lab notebooks — the GTA films, their specs, evidence | yes, for the GTA work |
| `.agents/skills/` | the tactical-explainer and gta-sa-film skill packs | yes, these drive new films |
| `reference/`, `subtitles/` | the PS2/E3 aesthetic ground truth | read-only |
| `tools/` | the render engines (raea, forma, watch-skill) | yes, don't edit |
| `archive/` | frozen old work, 1.9 GB | no |
| `tmp/` | **50 folders + 57 loose scripts of AI scratch. Unchecked garbage.** | your call, later |
| `assets/`, `voices/`, `venv/` | model files and python env | no, already ignored |

---

## Still to clean, in order of value

**1. `tmp/` — 819 MB, 50 folders**
Three generations of "get a PS2 head": `head-*` (20 folders), `ps2-*` (9), plus `r3`, `r12a`,
`r12b`, `fcmp`, `final`, `walkaudit`. Plus 57 loose `.py` files in `tmp/` root.
Almost all dead ends. Keep only `tmp/head-final/` and `tmp/skull-kit/` (the cast ancestors).

**2. 6 unused vendored tools — 551 MB**
`obscura`, `archify`, `cli-anything`, `llmfit`, `fast-anything`, `agentskills`.
Zero references from any film or skill. Either `tools/_vendor/` or delete.

**3. `GTA-SA-SYSTEM/` — 96 KB**
A spec that says "awaiting approval, no code written". The skill it specifies exists now
and is implemented. Probably archive.

**4. `films/002`–`005` stills — ~53 MB**
The four pre-tactical-era films. Keep the films, archive the stills.

**5. Root clutter**
- `SPEC-fast-20261205-0612.md` — a spec for a 5-second test, superseded
- `films/SPEC-look-20261204-1849.md` — same, earlier
- `.archify/` — 2.3 MB cache
- `Applications` — a dead symlink

---

## The cast fork — the one real question

`kit/cast.py` exists in 4 places. Three are identical. `tmp/castv2/kit/cast.py` is *newer and
different* — it's the v2 face. You may have forgotten forking it.

    diff .agents/skills/gta-sa-film/kit/cast.py tmp/castv2/kit/cast.py | head -40

Good → copy it over the skill's kit. Not good → `rm -rf tmp/castv2`.

---

## Housekeeping

- Rename `tmp/` → `scratch/` and gitignore it wholesale, so AI mess costs nothing next time.
- Fix `README.md` — it still lists `video-pass`, which is deleted.
