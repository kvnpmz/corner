# Promote GIA to main

The owner wants GIA to be the main studio and the Python Corner to be archived. Keep every file. Never delete. Part 57 "Sleeper Agent" stays untouched and unreleased for a later salvage. Do not finish, revert, edit or release it.

## Before touching anything

- First read this file and inspect the current workspace. Reply with a short plan and say if anything here does not match what you see. Do not move anything until the owner says go.
- Check that no GIA build, batch or film chat is running.
- Leave unrelated workspace files and uncommitted user changes alone.
- Do not push.
- `/workspace` is the workspace repo on `main` with remote `origin`. `/workspace/test/gia` is a separate Git repo on `master` with 122 commits. Its working tree has uncommitted changes in `PLAN.md`, `TASK.md`, `films/54/notes.md`, `films/57/blocking.lua`, `films/57/checks.lua`, `films/57/notes.md`, `films/57/out/direction.json`, `films/57/out/prepared.json`, `films/57/things.lua`, `gia` and `gia.toml`, plus untracked `compare/`. Preserve all of them and both Git histories.
- `/workspace/archive/corner` is old film history used by GIA. Do not move or touch it.
- Shared tools stay in `/workspace/tools`: `nano`, `pocket-tts`, `phonon`, `blender`, `venv` and the tools that are not part of the Python Corner.
- The Python Corner code to archive is `/workspace/tools/corner`, `/workspace/tools/video_check.py`, `/workspace/tools/showrunner` and `/workspace/tools/analytics`, along with `/workspace/corner`.

## 1. Move and archive

- Move GIA from `/workspace/test/gia` to `/workspace/gia`. Move the whole folder so its working tree, ignored folders and `.git` come with it.
- Move the Python Corner under a new folder `/workspace/archive/python-corner/`, keeping its structure and every file, unless the numbers port below is unfinished.
- Add a short entry for the archived Python Corner to `/workspace/archive/README.md`.
- Update `/workspace/README.md` so the workspace points at GIA at `/workspace/gia` and mentions the archive instead of presenting the Python Corner as current.
- Update every live path and reference. Search with `rg` for `/workspace/test/gia`, `/workspace/corner`, `/workspace/tools/corner`, `/workspace/tools/video_check.py`, `/workspace/tools/showrunner` and `/workspace/tools/analytics`. Fix GIA's `gia.toml` `[paths] corner` to the archived corner, keep `archive = /workspace/archive/corner`, and update the `gia` launcher's bootstrap copies and any tests or scripts with hard-coded `/workspace/corner` or `/workspace/test/gia` paths. Update GIA guides, README, comparison scripts and tests from `/workspace/test/gia` to `/workspace/gia` and from the old Corner paths to the archived ones.
- Update the archived Corner's own settings, including `corner.toml`, and the `/usr/local/bin/corner` symlink, so it still works from the archive if practical. Check any `reel-analytics` symlink or scheduled job too.
- Merge the two private `realkevbase_analytics` folders carefully. GIA's copy has `desktop.json`, `numbers.sqlite` and `learning/hands_off/part57`. The root copy has newer snapshots and learning files. Keep everything from both, reconcile same-name files without losing either version, keep the merged data private and out of Git, and make `/workspace/gia/realkevbase_analytics` the active copy. Do not delete the root copy.
- Bring GIA's 122-commit Git history into the workspace `main` branch without losing it, for example with a subtree merge or another non-destructive merge. If you move or remove the nested `.git`, first keep a bundle or copy of its history. Commit the promotion locally on `main`. Commit only source and docs. Do not commit private data, libraries, movies, build output, `.golden`, `.work`, `.deps`, `.build` or scratch. Do not add unrelated untracked files.

## 2. Port the background Firefox numbers change

Before archiving the Python tools, port the change from commit `48b92e79` "Collect video numbers in a background Firefox" in `/workspace/tools/analytics` and `/workspace/tools/showrunner` into GIA. Read it with `git -C /workspace show 48b92e79 -- tools/analytics tools/showrunner`.

The Python version now uses Firefox headlessly in the background with a temporary copy of the signed-in profile. It does not use keyboard, mouse, clipboard, argenctl, wtype, wlrctl or wl-clipboard. Messages and `fresh.can_collect` now talk about the background collector and need `firefox` and `geckodriver` and the signed-in profile. The scheduled job runs at 08:00 Chicago with a boot catch-up.

Port the same behavior into GIA's `app/Numbers` code, its `app/Batch` freshness and refresh messages, and `guides/Desktop.md`, `guides/PRODUCING.md` and `guides/Commands.md`, with tests. Do not run a live collection or open the real signed-in Firefox profile. Use saved runs and fakes. Follow GIA's rules, including no code comments except the declaration doc lines. If the port cannot be completed safely, leave the old Python tools where they are and report that instead of archiving them.

## 3. Verify and report

- Run `cd /workspace/gia && ./gia bootstrap`, `./gia doctor` and the full `./gia test`. Fix real failures caused by the move and path changes. Do not weaken checks.
- Check GIA still reads the archived history and old data offline: for example `./gia index film 56`, `./gia numbers report`, and `./gia status 54`. Confirm Part 57 still reports the same candidate and was not changed.
- Check the archived Python Corner can still run its basic commands if practical, and report any that cannot.
- Make sure new and moved files belong to user 1000, for example `chown -R 1000:1000 /workspace/gia /workspace/archive/python-corner`.

## 4. Put stale verification leftovers in discard

GIA is about 44 GB. Much of that is old comparison equipment from the rewrite. Move what is stale or only for checking against the Python version into `/workspace/discard/gia-verification/` for the owner to review. Never delete it. Write a short README there saying what each piece was and how to restore it. Do this after the checks above pass.

- `.golden` is about 26 GB of saved answers and fixtures from the Python studio. If normal GIA commands and the ordinary `./gia test` still pass without it, move it. If tests or commands need it, leave it and say why.
- `.work` is about 341 MB of scratch trials and logs. `.cache` and `.tmp` are small scratch folders. Old `.exports` output about 192 MB can be generated again. Move these once the checks pass.
- `.build` is about 2.8 GB of current build output. Leave it unless you can rebuild cleanly.
- Keep `.deps` because it holds the Nano runtime and model.
- Keep `films`, `masters`, `library` and `realkevbase_analytics`. Leave `films/57` and its candidate completely untouched.
- Run `./gia test` again after this cleanup and report whether it still passes.
- Report back in plain English: what moved where, what passed, and anything unfinished or risky.
