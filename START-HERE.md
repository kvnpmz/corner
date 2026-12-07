# ⬇️ START HERE

**Last touched:** 2026-12-07 17:10. Read only the top block unless you're doing that step.

---

## DONE

- Best work committed: `7ae7aa7` — the corner build, its reference corpus, the cast v2 audit.
  (842 files, 179 MB.)
- **22 GB → 9.5 GB.** Deleted: 2.2 GB stale session backup, all render frames (regenerate with
  `build.sh`), 6 root files that were one ChatGPT conversation.

**All 11 films still exist.** Nothing you'd want to watch or rebuild is gone.

---

## NEXT — pick one, 10 minutes each

### Option 1: backtrack (safest)

Rename `tmp/` → `scratch/` and ignore it wholesale, so future AI mess costs nothing.

    git mv tmp scratch && echo 'scratch/' >> .gitignore

Then add `scratch/README.md`: *"Everything here is deletable. If it matters, promote it before
you close the session."*

### Option 2: the cast question (most valuable)

`kit/cast.py` exists in 4 places. Two are identical, `tmp/castv2/kit/cast.py` is newer/different.

    diff .agents/skills/gta-sa-film/kit/cast.py tmp/castv2/kit/cast.py | head -40

If the v2 face is good → copy it over the skill's kit, done. If not → `rm -rf tmp/castv2` and done.

### Option 3: stop

Nothing above is urgent. The repo is safe and half the size. Come back when you want.

---

## LATER — not now

- Archive `GTA-SA-SYSTEM/` (spec that says "no code written"; the skill exists now).
- Move `films/002`–`005` stills to `archive/films-early/`.
- `tools/_vendor/` for 6 unused tools (~553 MB).
- One root `MANIFEST.md`; fix `README.md` (still lists deleted `video-pass`).

Full reasoning: `PLAN-repo-prune-20261207.md`. Decisions pending: §4 of that file.
