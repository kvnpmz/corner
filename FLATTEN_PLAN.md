# Flatten the workspace

Written 2026-12-18 with Claude, and extended the same day with the voice change. The dated status under each phase records progress.

## How to run this file

Wait until no other session is working, then start a fresh Claude Code session in `/workspace` and say:

> Read /workspace/FLATTEN_PLAN.md and carry it out.

That session does phases 1 to 7 in order, commits each one separately in git and stops with a short summary. Phase 8 waits until Part 17 has passed verification. Once it has, say the same sentence again and the session finishes Phase 8. After any stop, the same sentence resumes after the last finished phase. To change a decision first, edit "Your decisions" below.

Run it in Claude Code, not Goose. Goose's rules in `.goosehints` forbid the scripted edits this plan needs.

## In short

The Corner is buried three folders deep. Each episode is spread over eight places, and old work sits next to new work. The voices still come from Raea, an older engine. This plan fixes that in eight phases:

1. Save the work in progress in git and install three small tools.
2. Delete the duplicates and stills you said you don't need, gather every finished film into one folder, and move old episodes and earlier systems into the archive.
3. Move The Corner up to `/workspace/corner/`, and keep the finished films in git.
4. Drop the rules that make extra copies of everything.
5. Give the episode being made one folder, `corner/next/`, and the shared assets another, `corner/library/`.
6. Set up the new voices in `tools/`: Pocket TTS for Marv and Gus, Phonon for everyone else and Parakeet for listening.
7. Wrap up: check everything and write a report.
8. Once Part 17 passes verification, move Raea to the archive, remove what still points at it and file this plan in the archive.

Anything moved can be moved back. Only the things listed here get deleted, about 37 GB in all.

## Where things end up

```
/workspace
  README.md          short map of the workspace
  corner/
    README.md        one page on making the next episode
    next/            the episode being made, moved to archive/corner/partN/ when it ships
    films/           part1.mp4 to part16.mp4, each card beside its film, and series-state.md
    engine/  kit/    code every episode shares
    library/         shared assets: the current cast, the set, textures and voice takes
    car/  benchmarks/
    PLAN_NEXT.md  PROMPT_TEMPLATE.md  FILMMAKING.md  PRODUCTION_RULES.md  REPO_MAP.txt
  archive/           released episodes, earlier systems, tactical films, old docs, retired tools and move logs
  tools/             as today, plus three file tools and pocket-tts/, phonon/ and parakeet/
  ref/  test/        as today
```

| Today | After |
|---|---|
| `films/ps2/corner/` | `corner/` |
| `Corner/` shortcut folder | removed, with `CURRENT.md` folded into `corner/README.md` |
| `out/part16.mp4` and the other finished films | `corner/films/part16.mp4` and so on |
| `part16/EPISODE.md` and the other cards | `corner/films/part16.md` and so on |
| `episodes/series-state.md` | `corner/films/series-state.md` |
| the episode in progress, spread over eight places | `corner/next/` |
| `out/partN/candidate.mp4` | `corner/next/candidate.mp4` |
| `out/partN/iterations/<name>/` | `corner/next/versions/<name>.mp4` |
| session scratch, stills and review images | `corner/next/work/`, deleted when the episode ships |
| `media/cast_part16/`, `media/set.glb`, `media/cast_sh2/`, `media/tex/`, `audio/vo/` and the other shared pieces | `corner/library/` |
| a released episode's pieces | `archive/corner/partN/`, laid out as they were |
| `films/tactical/` | `archive/tactical/` |
| voices made by Raea | `tools/pocket-tts/` for Marv and Gus, `tools/phonon/` for everyone else |
| listening checks run by Raea | `tools/parakeet/` |
| `tools/raea-dist/` | `archive/tools-unused/raea-dist/`, once Part 17 passes verification |

## Your decisions

- `corner/` goes at the top, replacing the `Corner` shortcut folder.
- The episode folder is always called `next/` and is renamed when the episode ships.
- Archive the tactical explainer, `clear-a-corner` and the alternate cuts of Parts 7 and 8. Your answer was "yes", taken here to mean archive.
- Delete the restore copies and the second Part 15 zip, because they are duplicates. `tools/unique_files.py` proves that first and saves the few files found nowhere else.
- The production zips aren't needed once the code, films and cast are in git.
- Stills aren't needed once an episode is out.
- Finished films and the main assets go in git if they're small enough.
- Set up the tested voice tools as `tools/pocket-tts` (the official program with the `jean` and `javert` voices), `tools/phonon` (a pinned `ptts`, its model and the English voices) and `tools/parakeet`. Leave old episodes, caches and frozen files untouched.
- Marv (`jean`) and Gus (`javert`) use Pocket TTS, and everyone else uses Phonon. New takes get new cache names, so Part 16's WAVs stay as they are. Part 17 is wired for this.
- Part 17's `listen.py` hears with Parakeet instead of Raea.
- Once Part 17 passes verification, archive `tools/raea-dist` rather than delete it, and remove the references to Raea.

These were still open. The session uses the default unless you change it here:

| Question | Default |
|---|---|
| What happens to `car/`? The kit and the Part 17 coupe use it. | It stays where it is and moves up with the project. |
| The WAV stems and takes of released episodes, about 6.7 GB | Archive them with each episode. Phase 7 lists them so you can delete them later. |
| Old candidates, saved versions and review clips, about 4.6 GB of MP4s | Archive them with each episode, also listed for later. |
| Should the archived tactical films and alternate cuts (about 210 MB) be in git? | No, they stay out of git as today. |
| Which copying rules go in Phase 4? | The defaults in Phase 4's table. |
| Where does the Part 17 coupe groundwork go? | `corner/next/media/`, still in git. |
| Claire, Nell and Destiny spoke with the Pocket voices `cosette`, `fantine` and `eponine`, which won't be set up. | Nobody picks Phonon voices for them now. If one returns, her Phonon voice is chosen when that episode is planned, so she'll sound different. Destiny leaves the engine's default cast. |
| Should Part 17's `listen.py` also hear each line on its own? On the full Part 16 track Parakeet skipped the quiet "campus" line, but it heard the line when sent alone. | Yes. It still records the whole-track transcript as before. |
| What counts as Part 17 passing verification? | `corner verify 17` passes, or Part 17 has shipped. |
| Where does Raea go? | `archive/tools-unused/raea-dist/`, next to the tools retired before. |
| `car/build_car.sh` uses the Blender 5.2.5 that Raea installed in `/root/.raea/`. | Switch it to the workspace's Blender 5.3.1, which `corner doctor` already checks. |
| Six kit scripts run Raea or measure the films it drew, from files Phase 2 archives. | Archive them in Phase 8, and reword the Raea mentions in the other kit and car comments. |

## Git in this workspace

- The repo exists only on this disk. It has no remote and no Git LFS, and `.git` is 484 MB.
- Git keeps every committed file forever, so each film is committed once, when it ships.
- **In git:** code, docs, small settings, the finished films in `corner/films/` and the shared cast in `corner/library/`. The 16 films add about 560 MB, so `.git` grows to about 1 GB, and each new episode adds 30 to 60 MB.
- **Not in git:** stills, review images, candidates, saved versions, zips, sound stems, the voice cache and generated GLBs. `*.mp4` is ignored everywhere unless a rule makes an exception. `git check-ignore -v <path>` prints the rule that hides a path, or nothing if git will track it.
- **The speech tools** keep their launchers, settings and notes in git. Their programs, models and voices, about 1.6 GB, stay on disk only.
- **The archive isn't in git.** The root `.gitignore` ignores `/archive/`. When a phase moves tracked files there, git records them as deleted. Their history stays in git and the files stay on disk.
- GitHub warns about files over 50 MB and refuses files over 100 MB. The largest film is 57 MB.
- Git on this disk doesn't protect against losing the disk. A copy on another drive does.
- The current cast, `media/cast_part16/` (18 files, 5.4 MB), isn't in git, but it's identical to `media/cast_part15/`, which is. `media/set.glb` (9.7 MB) is in git. Most of the other 1,000 or so GLBs (1.7 GB) are generated.

## Other sessions' work

On the morning of Dec 18 three other sessions were working:

- A Part 17 pink coupe in `films/ps2/corner/media/part17/`: 29 files marked to be added, which `git status` shows as ` A`.
- A car study that left `car/decimation_tests/` and `car/white_mesh.glb` untracked.
- Narration voice tests in `test/phonon_tts/`, `test/pocket_tts/`, `test/zonos3_marv/` and `test/README.md`, and a speech engine build in `tools/zonos3-mini/`, which is 1.6 GB, untracked and not ignored.

Handle them like this:

- Phase 1 commits the coupe files on their own if they're still marked to be added.
- Leave the car leftovers untracked. Every commit command below excludes them with `:!` paths.
- Never stage `test/`, and never stage the whole `tools/` folder. Name only the tool files a phase changed.
- Phase 6 copies the Pocket TTS program out of `test/pocket_tts/bin/`. It never changes anything in `test/`.
- If `git status` shows other work that isn't listed here, stop and report it.

## Running this plan

This section is for the session carrying it out.

- Do every phase whose status isn't "done", in order, without asking. Use the decisions and defaults above. Phase 8 also needs Part 17 to have passed verification. Until then it stays "waiting for Part 17", and the run ends after Phase 7.
- Tag the starting commit `flatten-start`, and tag each finished phase `flatten-1` to `flatten-8`.
- Keep a running report in `/workspace/archive/FLATTEN_REPORT.md`. Add a line for each step as it finishes, every item left in place and why, the space freed and anything surprising. A resumed session reads it.
- Stop and report instead of improvising when:
  - another session is working
  - a check fails and fixing it inside the phase doesn't make it pass
  - `git status` shows changes this file doesn't explain
  - a step would delete something this file doesn't list
- When something looks wrong but none of those apply, sort it:
  - **It could lose something with no other copy, or break something live.** Treat it like a failed check: stop before that step and report.
  - **This file is only out of date,** such as a line number, a count, a size or a file that has moved since Dec 18. Do what the step plainly means, and note the difference in the report.
  - **It only looks odd, or you'd decide differently.** Follow this file anyway, and add it to a "Questions" list at the end of the report.
- Don't widen a phase to fix things this file doesn't mention, and don't change the user's decisions. Put those in the questions too.
- When you stop in the middle of a phase, undo that phase as described in "Undo", so the workspace is back at the last finished phase. Finished phases stay committed. Then say what happened.
- If a phase says "in progress" when you start, a session stopped inside it. Read its notes in the report and its log in `archive/moves/`, then finish it, or undo it and run it again.
- At the end, give the user the summary from Phase 7, or from Phase 8 when that ran, in plain English, with the questions from the report.

## Before every phase

1. If you're resuming, read this whole file and the report first.
2. Check that no other session is working. `find /workspace/films /workspace/corner /workspace/test /workspace/tools /workspace/ref -mmin -10 -type f -not -path '*/out/*' -not -path '*/.git/*' 2>/dev/null | head` lists recently changed files, and `pgrep -af 'ffmpeg|blender'` lists running renders. Ignore what this run changed. If anything else shows up, wait 10 minutes and look again. If it's still changing, stop.
3. Run `git status --porcelain`. It should show only what earlier phases left and the work listed under "Other sessions' work". For Phase 8, Part 17's own work is expected as well.
4. Set up the shell the way the project does: `export PATH=/workspace/venv/bin:$PATH OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 MESA_SHADER_CACHE_DISABLE=true`
5. Set the phase's status line to "in progress" with the date. For Phase 8, do that only once its condition is met.

## Rules during a phase

- **Moving.** Move files only with `tools/move.py`, which logs each phase in `archive/moves/phaseN.tsv`. Write each list of moves to `/tmp`, run it with `--dry-run`, read the result, then run it for real. A path can't sit inside another path in the same list, so when a file comes out of a folder that also moves, put it in an earlier list.
- **Deleting.** Delete only what this file lists. Delete untracked files only with `tools/move.py --delete`. Run it once without `--yes`, read the count and size, then run it again with `--yes`. Those deletions can't be undone. Remove tracked files with `git rm`, which an undo brings back.
- **Live files.** Before moving anything, search the live files for its path.
  - **Live code and settings:** `engine/`, `kit/`, `car/`, `media/part17/`, `benchmarks/`, the newest episode's code and settings, `tools/corner/` apart from its Markdown files, `tools/video_check.py` and `tools/lint_no_comments.py`. The newest episode's code and settings are everything in `part16/` except its `.md` files and its `frozen/` and `runtime/` copies, plus `build_part16.sh` and `audio/mix_part16.py`. From Phase 5 on they are `next/`. From Phase 6 on, the launchers in `tools/pocket-tts/`, `tools/phonon/` and `tools/parakeet/` and `tools/test_voices.py` count too.
  - **Live docs:** the project's `README.md`, `PLAN_NEXT.md`, `PROMPT_TEMPLATE.md`, `FILMMAKING.md`, `PRODUCTION_RULES.md`, `tools/corner/README.md` and `/workspace/README.md`. From Phase 6 on, also the three speech tools' READMEs.
  - `.agents/skills/make-the-film/` links to a third-party clone in `tools/make-the-film/`, which has its own git history and names no project paths. Git here ignores it, so an undo couldn't restore edits to it. Leave it alone.
  - If a live doc or a path setting names it, update that line in the same phase.
  - If live code needs it and this file doesn't say otherwise, leave it in place and list it in the report for Phase 5.
  - Everything else is history and keeps its old paths. That covers other Markdown files, such as `tools/corner/PLAN.md` and `part16/PROMPT.md`, as well as the archive, the cards in `films/` and `test/`.
- **Known live pieces.** These stay in place until Phase 4 or 5 deals with them: `part5/lib/`, `media/part4/car_cut_uv.glb`, `media/part4/car_door_w_uv.glb`, `media/part5/textures/`, `media/cast_sh2/`, `media/tex/`, `media/cast/`, `media/car.glb`, `media/car_door_w.glb`, `media/set.glb` and `audio/vo/`. `evidence/` also stays, because kit scripts write there. The `kit/part2_*.py` scripts are Part 2 leftovers, not live, so they go with Part 2.
- **History.** Don't edit history files, apart from the few lines this file names. That includes their mentions of Raea.
- **Git tracking.** A move doesn't change what git tracks. Files tracked before stay tracked at their new path, and ignored files stay ignored. The only changes are these: released episodes leave git for the archive, the films join git in Phase 3, the current cast and `cast_sh2` join git in Phase 5, and the speech tools' launchers join git in Phase 6.
  - Before moving a folder, save `git ls-files -z -- <folder>`. After the move, force-add the saved list at the new paths, because a plain `git add -A` silently drops tracked files that sit under ignored folders such as `media/`.
  - Then compare `git status --porcelain --ignored` before and after the move.
- **Ownership.** Everything you create or move belongs to uid 1000, so the user can open and delete it. Run `chown -R 1000:1000 <path>`, then give folders 755, executable files 755 and other files 644. Root's umask here is 077, so new files start out private.
- **Comments.** `npm run lint:comments` already fails on 28 old comments, so it isn't a check. New code must not add comments.

## Git rules

- Work on `main`. Phase 1 brings `main` up to date, and every later phase commits straight to it. Don't switch branches after that, because other sessions share this folder.
- Stage with `git add -A -- <paths this phase changed>` plus the exclusions shown. Don't name `archive/` or another ignored path in `git add`, because it stops with an error on them. Force-add the move log with `git add -f archive/moves/phaseN.tsv`.
- Before committing, read `git diff --cached --stat -M`. Moves inside the project should show as renames. Moves into the archive should show as deletions. Nothing from another session should appear.
- Finish the steps, run the checks, set the status line to "done" with the date, stage this file too, then commit once with the message given and tag it. End the message with the attribution line your session normally adds.

## Tools

They wait in `archive/flatten/` until Phase 1 moves them into `tools/`. All three have tests, and none has comments.

- `tools/move.py LIST --log phaseN [--dry-run]` moves each `old<TAB>new` line of LIST, with paths relative to `/workspace`. It refuses if a source is missing, if a destination exists, or if paths overlap, cross a symlink or go to another disk. It creates folders as uid 1000, renames rather than copies, and logs each move with its inode and size.
- `tools/move.py --delete LIST --log phaseN [--yes]` deletes the listed paths, but refuses any that git tracks. It logs them in `archive/moves/phaseN-deleted.tsv`.
- `tools/move.py --undo LOG [--commit REV] [--dry-run]` moves everything in a log back in reverse order and never overwrites. With `--commit`, it also returns every tracked file that commit changed to its state in the commit before, and stages the result. It refuses if a later commit or an uncommitted edit touched those files. Afterwards the log is renamed `*.undone-<time>.tsv`.
- `tools/unique_files.py TARGET... [--expect GLOB]... [--save DIR]` lists the files in folders or zips whose bytes exist nowhere else: not in any commit and not elsewhere under `/workspace`. The targets can't vouch for each other. With `--save`, it copies the unexpected unique files into `DIR/<target name>/`, as long as they total 100 MB or less, and exits 0 when nothing would be lost.
- `tools/check_links.py FILE_OR_FOLDER...` lists relative Markdown links that point at nothing.

Phase 6 adds three speech tools. Their launchers, their tests and Part 17's `listen.py` wait in `archive/flatten/voices/` until then. On Dec 18 they passed their tests against copies of the programs and models Phase 6 installs.

- `tools/pocket-tts/say VOICE TEXT OUT.wav [SEED]` speaks with Kyutai's official Pocket TTS 3.3.0. Its only voices are `jean` (Marv) and `javert` (Gus). It has no seed, so each take differs a little.
- `tools/phonon/say VOICE TEXT OUT.wav [SEED]` speaks with Phonon 31M English through a pinned `ptts` 0.9.0. It has 42 English voices, which `say --list` lists. The same seed gives the same delivery.
- `tools/parakeet/hear FILE.wav...` prints each file's words as one JSON line. It starts its own Parakeet server for the call and stops it afterwards, leaving Goose dictation's server alone.
- All three run offline from the files in their folders. `SHA256SUMS` in each folder checks the programs and models, and `--version` prints the version.

## Checks you'll use

- `corner doctor` checks the tools the pipeline needs.
- `corner ratchet` checks the last delivery and shows the next step.
- `corner fork 17 --from 16 --dry-run` previews setting up Part 17 without writing anything.
- CLI tests: `cd /workspace/tools/corner && python3 -B -m unittest discover -s tests`
- Release tests: `cd /workspace/tools/corner/release && python3 -B -m unittest discover -s tests`
- Video check tests: `cd /workspace && python3 -B -m unittest tools.test_video_check tools.test_video_constraints`
- Tool tests: `cd /workspace && python3 -B -m unittest tools.test_move tools.test_check_links tools.test_unique_files`
- Voice tests, from Phase 6 on: `cd /workspace && python3 -B -m unittest tools.test_voices`. In about 15 seconds they speak three lines with downloads blocked, hear them back and run a two-line scene through the engine in a scratch folder.
- Code map: from the project folder, `python3 -B repo_map.py --check`. Without `--check`, it rebuilds `REPO_MAP.txt`.
- Links: `python3 -B /workspace/tools/check_links.py` with the live docs listed under "Rules during a phase". On Dec 18 that was 70 links with none missing.

Phase 1 records what each check prints before anything moves. Later phases must match that baseline: whatever passed then still passes.

## Phase 1 · Start clean

Status: done (2026-12-18).

1. Tag the start with `git tag flatten-start`. Run every check above except the tool and voice tests, and write the results in the report as the baseline. Until step 5 installs the tools, the link checker is at `/workspace/archive/flatten/check_links.py`.
2. If the coupe files in `media/part17/` still show as ` A` and none changed in the last 10 minutes, commit them on their own. That commits only those files, even though `media/` is ignored:

   ```
   cd /workspace
   git commit -m "Add the Part 17 pink coupe groundwork" -- films/ps2/corner/media/part17
   ```

3. Give the Part 16 files to the user, then save the Part 16 release in git. Name the paths in both git commands, so other work stays out:

   ```
   cd /workspace
   P='films/ps2/corner/part16 films/ps2/corner/build_part16.sh films/ps2/corner/audio/mix_part16.py'
   chown -R 1000:1000 $P
   find $P -type d -exec chmod 755 {} +
   find $P -type f -perm /111 -exec chmod 755 {} +
   find $P -type f ! -perm /111 -exec chmod 644 {} +
   git add -- $P
   git commit -m "Record the Part 16 release" -- $P films/ps2/corner/FILMMAKING.md films/ps2/corner/PLAN_NEXT.md films/ps2/corner/REPO_MAP.txt films/ps2/corner/episodes/series-state.md
   ```

   That's about 90 files, 4.7 MB. The four docs hold the Part 16 release notes and point `PLAN_NEXT.md` at Part 17.
4. Bring `main` up to date without changing any files, then work on it:

   ```
   git merge-base --is-ancestor main HEAD && git branch -f main HEAD && git switch main
   ```

   On Dec 18 `main` was 23 commits behind the current branch and had nothing of its own. The first command makes sure that's still true. Both names then point at the same commit, so switching changes no files.
5. Install the tools and run their tests:

   ```
   cd /workspace
   mv -n archive/flatten/*.py tools/
   chown 1000:1000 tools/move.py tools/test_move.py tools/check_links.py tools/test_check_links.py tools/unique_files.py tools/test_unique_files.py
   python3 -B -m unittest tools.test_move tools.test_check_links tools.test_unique_files
   ```

   `archive/flatten/` then holds only `voices/`, which waits for Phase 6.
6. Set this phase to done, then commit the plan and the tools, and tag the result:

   ```
   T='FLATTEN_PLAN.md tools/move.py tools/test_move.py tools/check_links.py tools/test_check_links.py tools/unique_files.py tools/test_unique_files.py'
   git add -- $T
   git commit -m "Add the flatten plan with tools that move files reversibly, find unique files and check links" -- $T
   git tag flatten-1
   ```

Checks:
- `git log --oneline flatten-start..` shows only this phase's commits.
- `git status --porcelain` shows only the other sessions' work.
- `git rev-parse --abbrev-ref HEAD` prints `main`.
- The tool tests pass.

## Phase 2 · Clear out

Status: done (2026-12-18).

Paths here are inside `films/ps2/corner/` unless they start with another top folder. Move and delete lists use paths relative to `/workspace`, so they start with `films/ps2/corner/`. The project gets its own `films/` folder in this phase. It becomes `corner/films/` in Phase 3.

1. **Delete the restore copies**, about 10.2 GB. They are unpacked production packages, and the restore check left caches inside them. Do this before step 3, because the check needs the stills that are still on disk.

   ```
   cd /workspace/films/ps2/corner
   python3 -B /workspace/tools/unique_files.py out/part1*/corner-*-restore-* --expect '*/tmp/*' --expect 'tmp/*' --save /workspace/archive/corner/restore-leftovers
   ```

   On Dec 18 this found about 20 small files per copy that exist nowhere else, about 1.2 MB in all. It saves them, and the rest are caches. If it exits 0, delete the four copies. If it exits 1, keep the copies it complains about, archive them with their episode in step 5, and report it.
2. **Delete the second Part 15 zip**, `out/part15/delivery/Part-15-production.zip` (1.4 GB), once `cmp` shows it's identical to `out/part15/Part-15-production.zip`.
3. **Delete the stills** of released episodes. These are the `.png`, `.jpg`, `.jpeg`, `.rgb` and `.npy` files under `out/`, except in `out/part16/`, which waits for Phase 5. That's 14.4 GB in 19,602 files. Also delete `stills/` (83 MB). Build the list with `find films/ps2/corner/out -type f \( -iname '*.png' -o -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.rgb' -o -iname '*.npy' \) -not -path 'films/ps2/corner/out/part16/*'` run from `/workspace`, then add `films/ps2/corner/stills`. If a live file names one of these files, take it out of the list.
4. **Gather the finished films** into `films/`. Move them, except Part 16, which you copy. Do this in its own move list before step 5, because step 5 moves the folders they come from.

   | Film | From |
   |---|---|
   | `films/part1.mp4` | `out/master_sound.mp4` |
   | `films/part2.mp4` | `out/part2/master_sound.mp4` |
   | `films/part3.mp4` | `out/part3/part3.mp4`, confirmed by its card |
   | `films/part4.mp4` to `films/part15.mp4` | `out/part4.mp4` to `out/part15.mp4` |
   | `films/part16.mp4` | a copy of `out/part16.mp4`. The original stays for the tools until Phase 5. |

   - Copy each episode's card to `films/partN.md`. The card is `partN/EPISODE.md`, or `episodes/partN/EPISODE.md` where the card lives there. Then move `episodes/series-state.md` to `films/series-state.md`.
   - Where a card records a SHA-256, check the film matches, and list any mismatch in the report.
   - Update the lines that name the cards or the series state, so they point at `films/partP.md` and `films/series-state.md`: `PLAN_NEXT.md`, `FILMMAKING.md`, `README.md` and `part16/release.toml`.
5. **Archive** with `tools/move.py`. Each item keeps its path inside its archive folder. For example, `part3/` goes to `archive/corner/part3/part3/`, `out/part3/` to `archive/corner/part3/out/part3/` and `audio/mix_part3.py` to `archive/corner/part3/audio/mix_part3.py`.
   - `films/tactical/` goes to `archive/tactical/`. If only the tactical films use `ref/assets/` and the root `assets` link, archive those too and update the root `README.md` and `.hidden`.
   - `films/ps2/_coupe/` and `films/ps2/_refs/` go to `archive/corner/early/`.
   - **Parts 1 to 15**, each in `archive/corner/partN/`, with whichever of these exist: `partN/`, `build_partN.sh`, `audio/mix_partN.py`, `audio/partN/`, `media/partN/`, `media/cast_partN/`, `out/partN/`, `kit/partN_*.py`, and the old versions `episodes/part5-v1/`, `episodes/part5-v2/`, `episodes/part6-v1/` and `episodes/part9/`. The known live pieces stay. For `part5/`, `media/part4/` and `media/part5/`, move the items inside one by one and leave the live ones.
   - **The alternate cuts** go to `archive/corner/alternates/`: `out/part7-1931/`, `out/part7-clock-first/`, `out/part7-original/`, `out/part8-knitter/`, `out/part8-knitter.mp4`, `out/part8-versions.md`, and their cards `episodes/part7-1931/`, `episodes/part7-clock-first/`, `episodes/part7-original/` and `episodes/part8-knitter/`.
   - **Earlier systems** go to `archive/corner/early/`. Nothing the current episodes run uses these. Some old kit scripts still name them, for example `kit/probe.py` names `edit.tsx` and `kit/gate.py` reads `blocking.json`. Those scripts served the earlier system too, so archive these files anyway and list the scripts in the report. Phase 8 archives the ones tied to Raea.
     - `club.tsx`, `edit.tsx`, `edit_part2.tsx`, `lift.tsx`, `cards.sculta`, `set.sculta`, `blocking.json`, `build.sh` and `audit_imports.py`
     - `assets/`, `cast/`, `characters/`, `club/`, `dynamic/`, `storyboard/`, `tex/`, `workflow/` and `to_be_deleted/`. The top-level `tex/` goes, but `media/tex/` stays.
     - from `audio/`: `mix.py`, `mix.sh`, `mix.wav`, `premix.wav`, `music/`, `sfx/`, `stems/` and `synth/`
     - from `media/`: `cards.glb` and `driver_Drive0.glb`
     - from `episodes/`: `README.md` and `FILMMAKING-ARCHIVE.md`. Then remove the empty `episodes/`.
     - from `out/`: `master.mp4`, `master_silent.mp4`, `walk-workprint.mp4`, `walk-workprint.render.json`, `eng/`, `eng2/`, `graded/`, `up/`, `out/`, `legacy-deliveries/`, `build.log`, `raea-render.txt`, `sculta-car.txt`, `sculta-cards.txt` and `sculta-set.txt`
   - **The studies** in `experiments/` go to `archive/corner/experiments/`. Update the link in `README.md`.
   - **The old plans** go to `archive/corner/early/`: `PLAN-character-animation.md`, `SPEC-overcast-rebuild.md`, `SERIES-ORGANISATION-PLAN.md` and `RESTORE_PART5.md`. Remove the `RESTORE_PART5.md` link from `FILMMAKING.md`.
6. Rebuild the code map from the project folder with `python3 -B repo_map.py`.

Checks:
- `corner doctor`, `corner ratchet` and the Part 17 fork dry run match the baseline.
- The CLI, release and video check tests match the baseline.
- No live doc link is missing.
- `git diff --cached --stat -M` shows deletions for what went to the archive, the new cards and the moved series state, and nothing else.

Commit, then tag `flatten-2`:

```
cd /workspace
git add -A -- films FLATTEN_PLAN.md ':!films/ps2/corner/car/decimation_tests' ':!films/ps2/corner/car/white_mesh.glb'
git add -f archive/moves/phase2.tsv
git commit -m "Phase 2: Delete duplicate copies and old stills, gather the finished films and archive released episodes and earlier systems"
```

Add `README.md` and `.hidden` to the `git add` if you changed them.

## Phase 3 · Move The Corner up

Status: done (2026-12-18).

1. Save the before state: `git status --porcelain --ignored > /tmp/flatten-ignored-before.txt` and `git ls-files -z -- films/ps2/corner Corner > /tmp/flatten-tracked.z`.
2. Retire the `Corner/` shortcut folder. It holds `CURRENT.md`, the links `Engine`, `Episodes`, `Experiments` and `Reference/Benchmarks`, and two docs in `Reference/`.
   - Fold `CURRENT.md` into the project's `README.md`.
   - Move `Corner/Reference/DECISIONS.md` and `IMPROVEMENTS.md` to `archive/corner/early/Corner/Reference/` with `tools/move.py --log phase3`.
   - Remove the rest with `git rm -r -q Corner`, so the commit below doesn't need to name it.
   - Remove the `README.md` links to them.
3. Rename `films/ps2/corner/` to `corner/` with `tools/move.py`, as one move logged in `phase3.tsv`. Renaming a folder takes everything inside it, tracked or not. Then remove the empty `films/ps2/` and `films/`.
4. Update the root `.gitignore`. Change each `/films/**/…` and `/films/ps2/corner/…` rule to `/corner/…`, and drop rules for paths that are now archived. Add `!/corner/films/*.mp4` on the line after `*.mp4`. Then `git check-ignore -v corner/films/part1.mp4` should print nothing. The project's own `.gitignore` moves with the folder and needs no change.
5. From `/workspace`, force-add the saved tracked list at its new paths, so files git tracks under ignored folders, like `media/set.glb` and the coupe, stay in git:

   ```
   tr '\0' '\n' < /tmp/flatten-tracked.z | grep '^films/ps2/corner/' | sed 's#^films/ps2/corner/#corner/#' | while IFS= read -r p; do [ -e "$p" ] && printf '%s\0' "$p"; done | git add -f --pathspec-from-file=- --pathspec-file-nul
   ```

6. Replace `/workspace/films/ps2/corner` with `/workspace/corner` in the live files and in `tools/corner/corner.toml`, whose `root` line sets the project. Also replace the relative form `films/ps2/corner/`.
   - Today 71 tracked files mention the path, fewer after Phase 2.
   - In `tools/lint_no_comments.py`, update `films/ps2/corner/part5/lib` by hand, and drop prefixes whose paths are archived.
   - Links inside the project don't change, because everything moved together. Links that leave the project lose two levels, so `../../../tools/` becomes `../tools/`. Work each of those out again instead of replacing text.
   - Also search for `Corner/`.
   - Don't edit `test/`, the archive or the cards. List any `test/` file that mentions the old path in the report.
7. Rewrite the root `README.md` as a short map of the new layout.

Checks:
- `corner doctor`, the tests, the code map check, `corner ratchet` and the Part 17 fork dry run match the baseline.
- No live file still says `films/ps2/corner` or `Corner/`, and no live doc link is missing.
- `git diff --cached --stat -M` shows the tracked files as renames, with no deletions under `media/`. `git ls-files -- corner | wc -l` equals the number of `films/ps2/corner/` entries in the saved list plus the 16 films.
- `git status --porcelain --ignored`, compared with the saved copy, shows the same paths under their new names. Nothing that was ignored now shows as untracked.

Commit, then tag `flatten-3`. The commit includes the 16 films, about 560 MB:

```
git add -A -- films corner README.md .gitignore FLATTEN_PLAN.md tools/corner tools/lint_no_comments.py tools/video_check.py .agents ':!corner/car/decimation_tests' ':!corner/car/white_mesh.glb'
git add -f archive/moves/phase3.tsv
git commit -m "Phase 3: Move The Corner to /workspace/corner and keep the finished films in git"
```

## Phase 4 · Simplify the rules

Status: done (2026-12-18).

For each rule you drop, remove its code, its tests and the doc lines about it. Doing this before Phase 5 means less code to move to the new layout.

| Rule | Default |
|---|---|
| Production zip and restore check | Drop. Then delete the zips for Parts 14, 15 and 16, about 8.6 GB, as shown below. |
| Frozen copies of the engine and release tool in each episode | Drop. Record the git commit on each new card instead, and check out that commit to rebuild an old episode. |
| A separate Python runtime in each episode (about 188 MB each) and the bundled `part5/lib/` | Drop, and run episodes with `/workspace/venv/bin/python3`, which has the same moderngl 5.13.0. Move `part5/lib/` to the archive with Part 5. Existing runtimes stay with their episodes. |
| Hash lists of the whole project, about 100,000 files per check | Drop. Git shows changes to tracked files. |
| Saved versions with full copies of every check | Keep one MP4 per version in `next/versions/`. |
| Explicit approval of the candidate's exact SHA-256 | Keep. |
| Delivery checks for decode, loudness, sync and captions | Keep. |
| The ratchet comparison with the last film | Keep. |

Delete the zips only after this exits 0. On Dec 18 it found no more than three small unique files per zip, which `--save` keeps:

```
cd /workspace
python3 -B tools/unique_files.py $(find corner archive/corner -name 'Part-*-production.zip') --expect '*.png' --expect '*.jpg' --expect '*.jpeg' --expect '*.rgb' --expect '*.npy' --expect '*/tmp/*' --save archive/corner/zip-leftovers
```

Also trim the docs. Git holds about 300 Markdown and text files. Move superseded guides, proposals and notes about dropped rules to `archive/corner/early/docs/`, keeping their paths. The live set stays: the project's `README.md`, `PLAN_NEXT.md`, `PROMPT_TEMPLATE.md`, `FILMMAKING.md`, `PRODUCTION_RULES.md`, `REPO_MAP.txt` and `tools/corner/README.md`. When unsure, keep a doc and list it in the report.

Checks: the tests pass once the tests for dropped features are gone. `corner doctor`, `corner ratchet` and the fork dry run pass. No live doc link is missing.

Commit, then tag `flatten-4`. If nothing moved, there's no move log to add:

```
git add -A -- corner FLATTEN_PLAN.md tools/corner tools/video_check.py .agents ':!corner/car/decimation_tests' ':!corner/car/white_mesh.glb'
git add -f archive/moves/phase4.tsv
git commit -m "Phase 4: Drop the production zip, frozen copies, per-episode runtime and project hash lists"
```

## Phase 5 · One folder for the episode, one for shared assets

Status: done (2026-12-18).

1. **Make `corner/next/`.** While an episode is in production, it holds:

   | In `next/` | Was |
   |---|---|
   | `PROMPT.md`, `SCRIPT.md`, `EPISODE.md` | `partN/` |
   | the episode's code, `run` and `characters/` | `partN/` |
   | `build.sh` and `mix.py` | `build_partN.sh` and `audio/mix_partN.py` |
   | `audio/` and `media/` | `audio/partN/` and `media/partN/` |
   | `candidate.mp4` with its captions and SHA-256 | `out/partN/` |
   | `versions/<name>.mp4` | `out/partN/iterations/` |
   | `checks/` for small evidence files | `out/partN/verification/` |
   | `work/`, deleted when the episode ships | the loose files in `out/partN/` |

   The tools read the episode number from the first line of `next/EPISODE.md`. For now, `next/` holds only two things:
   - a stub `EPISODE.md` whose first line is `# Part 17`
   - `media/`, which is the coupe groundwork from `media/part17/`

   Force-add the coupe's tracked files at their new paths. Update the coupe's code and README wherever they name `media/part17`.
2. **Make `corner/library/`** for the shared pieces, keeping what git tracks:

   | In `library/` | Was | Git |
   |---|---|---|
   | `cast/` | `media/cast_part16/` | in git, the same files as the tracked `cast_part15` |
   | `cast_sh2/` | `media/cast_sh2/` (18 MB) | in git |
   | `set.glb` | `media/set.glb` | in git, as now |
   | `tex/` | `media/tex/` | as now, 29 of 75 files |
   | `textures/` | `media/part5/textures/` | as now |
   | `car_cut_uv.glb`, `car_door_w_uv.glb` | `media/part4/` | as now |
   | `cast_old/`, `car.glb`, `car_door_w.glb` | `media/cast/`, `media/car.glb`, `media/car_door_w.glb`, which kit scripts use | as now |
   | `vo/` | `audio/vo/`, the voice cache (155 MB) | ignored |

   Update every path that names them: kit scripts, `engine/`, `tools/corner/release/cornerrelease/selection.py`, `verify-inputs.toml`, the fork's settings and the docs. If Phase 4 kept `part5/lib/`, it goes to `library/lib/`.
3. **Archive Part 16** like the earlier episodes, in `archive/corner/part16/`, with its own paths kept.
   - First delete its stills: the `.png`, `.jpg`, `.jpeg`, `.rgb` and `.npy` files under `out/part16/`, 2.8 GB in 4,559 files.
   - Then delete `out/part16.mp4`, once its SHA-256 matches `films/part16.mp4`, which git holds.
   - Before archiving, write `films/part16.checks.json` with what the ratchet needs from `out/part16/`: the checks, render summary and approval. Then the ratchet never reads the archive.
   - After steps 2 and 3, `out/`, `media/`, `audio/` and `part5/` should be empty. Remove them, or list in the report anything left and why.
4. **Update the ignore rules** in the project's `.gitignore`.
   - What came from `out/` stays out of git: `/next/candidate.*`, `/next/versions/`, `/next/checks/` and `/next/work/`. So do `/next/audio/` and `/next/media/`.
   - Ignore `/library/*`, except `!/library/cast/` and `!/library/cast_sh2/`. Files git already tracks stay tracked anyway, so `set.glb`, the 29 tracked textures and the coupe stay in git.
   - `git check-ignore` prints nothing for `library/cast/`, `library/cast_sh2/` and `films/`, and nothing that was ignored before is now untracked.
5. **Update the CLI and release code.** First put every episode path in one place in `tools/corner/cornerctl/config.py`, then point it at the new layout:
   - Paths for the episode in progress move from `partN/`, `out/partN/`, `build_partN.sh` and `audio/mix_partN.py` to `next/`. Released films are read from `corner/films/partN.mp4`.
   - Shipping becomes:
     1. Confirm the approval.
     2. Move the film, its card and a short `partN.checks.json` into `films/`.
     3. Commit them.
     4. Delete `next/work/` and the stills.
     5. Rename `next/` to `archive/corner/partN/`.
   - The ratchet compares with `films/partN.mp4`, its checks file and `benchmarks/`.
   - The fork fills `next/` from the newest archived episode. Part 16 is archived in the old layout, so map its paths: `build_part16.sh` becomes `build.sh`, `part16/run` becomes `run`, and so on. Episodes from Part 17 on are archived in the `next/` layout. Existing files are never overwritten, as today.
   - `tools/video_check.py` stops treating `shared`, `scene` and `src` as source folders. Then archive `scene/`, `shared/` and `src/` in `archive/corner/early/`.
   - `repo_map.py` lists the newest `partN/` in full, and none is left in the project. Make it list `next/` in full instead, without `next/work/`, then rebuild `REPO_MAP.txt`.
   - Add tests for the new paths, and remove tests that only covered the old ones.
6. **Update the docs** for `next/` and `library/`: `PLAN_NEXT.md` (which writes `next/PROMPT.md`), `PROMPT_TEMPLATE.md`, `FILMMAKING.md`, `PRODUCTION_RULES.md` and `corner/README.md`.

Checks:
- The tests, `corner doctor`, `corner ratchet` against Part 16 and `corner fork 17 --from 16 --dry-run` all pass. The dry run lists copies into `next/` and no missing sources.
- No live file names `media/cast_part16`, `out/part16`, `build_part16.sh` or `audio/vo` any more, and no live doc link is missing.
- `git status --porcelain --ignored`, compared with the state before, shows only the changes this phase names.

Commit, then tag `flatten-5`:

```
git add -A -- corner FLATTEN_PLAN.md tools/corner tools/video_check.py .agents .gitignore ':!corner/car/decimation_tests' ':!corner/car/white_mesh.glb'
git add -f archive/moves/phase5.tsv
git commit -m "Phase 5: Give the episode in production one folder and the shared assets another"
```

## Phase 6 · New voices

Status: done (2026-12-18).

This phase installs the three speech tools the voice tests chose and wires them into the engine, so Part 17 can record. Marv (`jean`) and Gus (`javert`) keep their voices through the official Pocket TTS program. Everyone else speaks with Phonon. Parakeet does the listening. Raea stays installed until Phase 8.

Leave the old episodes, the voice cache and the frozen copies alone. New takes get new names, so no Part 16 WAV is read, replaced or reused.

1. **Record what must not change.** From `/workspace`, list the voice cache and every frozen copy:

   ```
   find corner/library/vo $(find archive/corner -type d -name frozen -prune) -type f -printf '%p %s %T@\n' | LC_ALL=C sort > /tmp/flatten-untouched-before.txt
   ```

2. **Check the sources.** On Dec 18 all of these were on disk. Copy from them and never move them, because the voice tests and Goose dictation still use them.
   - the official Pocket TTS release in `test/pocket_tts/bin/`: `pocket-tts-linux.tar.gz` and the release's `SHA256SUMS`
   - three folders in the Hugging Face cache, `/root/.cache/huggingface/hub/`: `models--kyutai--pocket-tts-without-voice-cloning`, `models--gradium--phonon-31m-en` and `models--gradium--phonon-voices`
   - the `ptts` 0.9.0 wheel in uv's cache
   - Goose's Parakeet install in `/root/.local/share/goose/parakeet-server/`

   If one is missing, get it from the source its README names, which `archive/flatten/voices/<tool>/README.md` already holds. Stop if the checksums in step 4 don't match.
3. **Move the launchers into place** with `tools/move.py --log phase6`:

   ```
   archive/flatten/voices/pocket-tts	tools/pocket-tts
   archive/flatten/voices/phonon	tools/phonon
   archive/flatten/voices/parakeet	tools/parakeet
   archive/flatten/voices/test_voices.py	tools/test_voices.py
   archive/flatten/voices/listen.py	corner/next/listen.py
   ```

   Then remove the empty staging folders with `rmdir archive/flatten/voices archive/flatten`.
4. **Copy in the programs, models and voices**, about 1.6 GB, then check every file against `SHA256SUMS`:

   ```
   cd /workspace/tools
   (cd /workspace/test/pocket_tts/bin && grep ' pocket-tts-3.3.0-x86_64-unknown-linux-gnu.tar.gz$' SHA256SUMS | sed 's/ pocket-tts-3.3.0-x86_64-unknown-linux-gnu.tar.gz$/ pocket-tts-linux.tar.gz/' | sha256sum -c -)
   mkdir -p pocket-tts/bin pocket-tts/model pocket-tts/voices
   tar -xzf /workspace/test/pocket_tts/bin/pocket-tts-linux.tar.gz -C pocket-tts/bin --strip-components=1 --no-same-owner
   H=/root/.cache/huggingface/hub/models--kyutai--pocket-tts-without-voice-cloning/snapshots
   cp -L $H/d29db7978e464fb90cb3359ee0c69a273b9142cc/languages/english_2026-04/model.safetensors $H/00eac05ed3d16bdc3f6b5d598874019c34a89214/languages/english_2026-04/tokenizer.json pocket-tts/model/
   cp -L $H/a3055dcb533cf2ec90458008a01e7cef550bae2a/languages/english_2026-04/embeddings/jean.safetensors $H/a3055dcb533cf2ec90458008a01e7cef550bae2a/languages/english_2026-04/embeddings/javert.safetensors pocket-tts/voices/
   uv pip install --offline --no-deps --target phonon/vendor ptts==0.9.0 && rm -rf phonon/vendor/bin phonon/vendor/.lock
   M=/root/.cache/huggingface/hub/models--gradium--phonon-31m-en/snapshots/92741c5b07d085ff840e26fea8ce43110b87852f
   mkdir -p phonon/model phonon/voices/voices
   cp -L $M/config.json $M/model.q8.gguf $M/tokenizer.json $M/default-voice.safetensors phonon/model/
   V=/root/.cache/huggingface/hub/models--gradium--phonon-voices/snapshots/48cc4f312168a83651a71485b58640f09ad4bc36
   jq -r .filename phonon/voices/voices.jsonl | while IFS= read -r f; do cp -L "$V/$f" "phonon/voices/$f"; done
   G=/root/.local/share/goose/parakeet-server
   cp -a $G/parakeet $G/onnxruntime-linux-x64-1.25.1 $G/models parakeet/
   for t in pocket-tts phonon parakeet; do (cd $t && sha256sum -c --quiet SHA256SUMS && echo "$t OK"); done
   ```

   Then set ownership and modes on `pocket-tts`, `phonon` and `parakeet` as the rules say. `phonon/voices/voices.jsonl` lists only the 42 English voices, with their lines copied unchanged from the Hugging Face catalog.
5. **Point the engine at the new voices** in `corner/engine/sound.py`. Phase 5 has already moved its cache to `library/vo/cache`. The same change passed the voice tests on a copy of the engine on Dec 18.
   - Add `re` to the first import line.
   - Replace the `cast` line and Raea's `engine` line with:

     ```python
     cast = {"M": ("marv", "jean"), "G": ("gus", "javert")}
     speakers = {
         "pocket": (Path("/workspace/tools/pocket-tts/say"), "pocket-tts 3.3.0"),
         "phonon": (Path("/workspace/tools/phonon/say"), "ptts 0.9.0"),
     }
     hearer = Path("/workspace/tools/parakeet/hear")
     ```

   - Replace `takepath` with:

     ```python
     def speaker(voice):
         return "pocket" if voice in ("jean", "javert") else "phonon"


     def takekey(voice, text, alt):
         return hashlib.sha256(json.dumps([speakers[speaker(voice)][1], voice, text, alt]).encode()).hexdigest()


     def takepath(voice, text, alt):
         slug = re.sub("[^a-z0-9]+", "-", voice.lower()).strip("-")
         return Path("library/vo/cache") / f"{speaker(voice)}-{slug}-{takekey(voice, text, alt)[:24]}.wav"


     def hear(*paths):
         out = sp.check_output([hearer, *paths], text=True)
         return [json.loads(line)["text"] for line in out.splitlines()]
     ```

   - In `schedule`, drop the `version="0.1.14"` parameter. Call `takepath(voice, read, alt)` and then set `tool, version = speakers[speaker(voice)]`. Check `tool --version` against `version` where Raea's version was checked, and make the take with:

     ```python
     sp.run([tool, voice, read, tmp, str(int(takekey(voice, read, alt)[:8], 16))], check=True)
     ```

     Each event's `engine` field then records `pocket-tts 3.3.0` or `ptts 0.9.0`.
   - New takes are named after their engine, like `pocket-jean-<key>.wav` and `phonon-harper-<key>.wav`, so they never meet the old `jean-<key>.wav` takes. Parts 10 to 16 keep their own frozen engine copies, which still call Raea. Any older episode is rebuilt from its git commit, as Phase 4 says.
   - Part 16's `readings.py` passes no version to `schedule`, so a Part 17 script based on it still works. Its voice bank gives Claire `cosette` and Nell `fantine`. Phonon refuses those names, so a copied bank stops with an error until the episode picks Phonon voices.
   - Rebuild the code map with `cd /workspace/corner && python3 -B repo_map.py`.
6. **Part 17's `listen.py`** is now at `corner/next/listen.py`. It's Part 16's `listen.py` with Raea's `voice hear` swapped for `sound.hear()`, which runs Parakeet. It sends the whole decoded track and also every line on its own, and adds `heard` and `wordsMatch` to each line in `audio-review.json`. It needs Part 17's `readings.py` and `play.py`, which the Part 17 session writes as usual.
7. **Update the settings.**
   - In the root `.gitignore`, add these lines after the `/tools/raea-dist/` rule. The `voices/` rule near the top already hides the two voice folders.

     ```
     # speech tools: launchers, settings and notes in git, programs and models on disk only
     /tools/pocket-tts/bin/
     /tools/pocket-tts/model/
     /tools/phonon/vendor/
     /tools/phonon/model/
     /tools/parakeet/parakeet
     /tools/parakeet/onnxruntime-linux-x64-1.25.1/
     /tools/parakeet/models/
     ```

   - In `tools/lint_no_comments.py`, add `"tools/phonon/vendor"` to `PRUNE_PREFIXES`, because the vendored `ptts` has comments of its own.
   - Give `corner doctor` a line each for `pocket-tts`, `phonon` and `parakeet`, the way it reports Blender. Add `pocket_tts`, `phonon` and `parakeet` to `[doctor]` in `tools/corner/corner.toml`, pointing at the two `say` launchers and `hear`. Add the same defaults in `cornerctl/config.py`, and missing paths for them in the fixture in `tests/common.py`. Leave the Raea line until Phase 8.
8. **Update the docs.**
   - `PRODUCTION_RULES.md`, under "Sound and edit": Marv speaks with Pocket TTS `jean` and Gus with `javert`. Every other character speaks with a Phonon English voice from `tools/phonon/README.md`. That voice is picked when the episode is planned and set in the episode's voice bank, the way Part 16's `readings.py` set `BANK`. Claire, Nell and Destiny had Pocket voices that aren't set up, so they get Phonon voices if they return. `listen.py` hears through `sound.hear()`, which runs Parakeet.
   - `FILMMAKING.md`, in the Editorial row: takes are keyed by engine version, voice, delivery and alternate, and named after their engine. Under "Adding a character", which names M, G and D: the engine's own cast is now only Marv (M) and Gus (G), so any other speaker, Destiny (D) included, needs a Phonon voice in the episode's voice bank before voices are generated.
   - `corner/README.md`: one line naming the three speech tools and their READMEs.

Checks:
- `sha256sum -c --quiet SHA256SUMS` passes in all three tool folders.
- `git check-ignore -v` prints nothing for the launchers, the `README.md` and `SHA256SUMS` files, `english_2026-04.yaml`, `tools/test_voices.py` and `corner/next/listen.py`. It prints a rule for each folder and file added to `.gitignore` above and for both `voices/` folders.
- The voice tests pass.
- Part 17's `listen.py` works on the released Part 16 film. Stand-ins replace the `readings.py` and `play.py` that Part 17 hasn't written yet:

  ```
  L=$(mktemp -d) && mkdir "$L/checks"
  cp /workspace/corner/next/listen.py /workspace/corner/films/part16.mp4 "$L/"
  printf 'import json\nevents = json.load(open("/workspace/archive/corner/part16/part16/performance.json"))\nN = 1548\n\n\ndef data():\n    pass\n' > "$L/play.py"
  printf 'import sys\nfrom pathlib import Path\nsys.path.insert(0, "/workspace/corner/engine")\nimport sound\nHERE = Path(__file__).resolve().parent\n' > "$L/readings.py"
  (cd "$L" && /workspace/venv/bin/python3 -B listen.py part16.mp4)
  ```

  It should print `PASS decoded dynamics`. On Dec 18 the same run heard 13 of the 17 lines word for word. The other four came close: "I'm" heard as "and", "wanna" as "want to", one "ha" short, and "we're gonna run outta campus" as "no, we're not a campus". The whole-track comparison is false, as it was with Raea. `listen.py` records these and doesn't fail on them.
- Repeat step 1's command into `/tmp/flatten-untouched-after.txt`. `cmp` finds no difference from the before file, so the voice cache and the frozen copies are as they were.
- `corner doctor` shows the three new tools with their versions, and the other checks match the baseline. `npm run lint:comments` names none of the files this phase added or changed.
- `python3 -B tools/check_links.py tools/pocket-tts/README.md tools/phonon/README.md tools/parakeet/README.md` finds no missing link.
- `git diff --cached --stat -M` shows the new tool files, `tools/test_voices.py`, `corner/next/listen.py` and the edits above, and nothing else.

Commit, then tag `flatten-6`:

```
cd /workspace
git add -A -- tools/pocket-tts tools/phonon tools/parakeet tools/test_voices.py tools/corner tools/lint_no_comments.py corner/engine corner/next/listen.py corner/REPO_MAP.txt corner/PRODUCTION_RULES.md corner/FILMMAKING.md corner/README.md .gitignore FLATTEN_PLAN.md
git add -f archive/moves/phase6.tsv
git commit -m "Phase 6: Speak with Pocket TTS and Phonon and listen with Parakeet, from tools in the workspace"
```

## Phase 7 · Wrap up

Status: done (2026-12-18).

1. Run every check one last time, the voice tests included, and do a final search for the old paths `films/ps2/corner`, `Corner/`, `out/part`, `media/cast_part` and `build_part` in the live files. Explain any that remain in the report, such as the fork reading Part 16's old layout. Raea is still named in a few live files until Phase 8.
2. Write `archive/README.md`, with one line for each top-level folder in the archive saying what it holds.
3. Write two delete lists, without running them, so the user can free more space later:
   - `archive/corner/optional-delete-wav.txt`, the WAV stems and takes of released episodes
   - `archive/corner/optional-delete-mp4.txt`, the old candidates, saved versions and review clips
   Put each one's total size in the report.
4. Finish the report:
   - what moved where, by phase
   - what was deleted and how much
   - disk use before and after
   - anything left in place and why
   - the `test/` files that still name old paths
   - the speech tools, what they replaced and what Phase 8 will do
   - `git log --oneline flatten-start..`
   - how to undo
5. Check Phase 8's condition. In a normal run it can't be met yet, because Part 17 hasn't been made. Set Phase 8's status line to "waiting for Part 17". Leave this file where it is, so the same sentence finds it later. Under "How the workspace was flattened" in the root `README.md`, point to this file and the report.
6. Delete the old branch, which `main` now contains, with `git branch -d cleanup-before-part-16`.
7. Commit, then tag `flatten-7`:

   ```
   git add -A -- FLATTEN_PLAN.md README.md
   git add -f archive/FLATTEN_REPORT.md archive/README.md
   git commit -m "Phase 7: Check the flattened workspace and write its report"
   ```

8. Give the user a short summary in plain English:
   - where things are now
   - how much space was freed
   - the two optional delete lists
   - that Part 17 starts from `corner/PLAN_NEXT.md` as usual, now reading `corner/films/part16.md` and writing `corner/next/PROMPT.md`
   - that Marv and Gus keep their voices through Pocket TTS, everyone else speaks with Phonon, and `next/listen.py` listens with Parakeet. Claire, Nell or Destiny would sound different if they return.
   - that sessions should now be opened in `/workspace/corner`
   - that once Part 17 passes verification, the same sentence retires Raea
   - the questions from the report, if there are any

## Phase 8 · Retire Raea

Status: waiting for Part 17 (2026-12-18).

Run this phase only after Part 17 has passed verification, which means `corner/films/part17.mp4` is committed or the last line of `corner verify 17` starts with `RESULT ok`. If neither is true, leave the status as it is, say so in one line and stop.

Part 17's own work may show in `git status`. That's expected. Name the paths in every git command, and never stage `next/` or another session's files. Stop if a file this phase edits has uncommitted changes.

1. **Search** for Raea. `rg` skips ignored and hidden files unless told otherwise, so search like this:

   ```
   cd /workspace
   rg -n -i --no-ignore --hidden raea corner/engine corner/kit corner/car corner/benchmarks corner/next corner/*.md corner/*.py tools/corner tools/video_check.py tools/lint_no_comments.py tools/pocket-tts tools/phonon tools/parakeet tools/test_voices.py README.md .gitignore .agents -g '!tools/corner/PLAN.md'
   ls -a /workspace | grep -i raea
   ```

   Phase 6 took Raea out of the engine. On Dec 18 every other hit was one that steps 2 and 3 handle, and `ls` found `raea.lock`. If code in `next/` calls Raea, stop and report, because the episode still depends on it.
2. **Archive** with `tools/move.py --log phase8`:
   - `tools/raea-dist/` (1.3 GB) goes to `archive/tools-unused/raea-dist/`. Git ignores it, so git sees no change there.
   - `raea.lock` goes to `archive/tools-unused/raea.lock`. It's an empty package lock that Raea left at the top of the workspace. Git tracks it, and nothing reads it.
   - `kit/probe.py`, `kit/blocking.py`, `kit/blocking_trace.py`, `kit/_coupe.py`, `kit/_probe_cabin.py` and `kit/anim_gate.py` go to `archive/corner/early/kit/`. They ran Raea or measured the films it drew, from the `edit.tsx` and `blocking.json` that Phase 2 archived. On Dec 18 they imported only each other. First check that no file left in `kit/`, `car/`, `engine/`, `next/` or `tools/corner/` imports them. Keep any script that something still imports, reword its Raea mentions as in step 3, and list it in the report.
   - `kit/seat_margin.py`, `kit/glbmesh.py` and `kit/cast_rig.py` name some of these scripts in their docstrings or messages. Point those mentions at `archive/corner/early/kit/` and change nothing else.
3. **Remove the references** that are left:
   - `corner doctor`: drop the Raea line in `cornerctl/commands/doctor.py`, the `raea` key in `corner.toml`, its default in `cornerctl/config.py` and its line in the fixture in `tests/common.py`.
   - `car/build_car.sh`: make the default Blender `/workspace/tools/blender/current/blender`, version 5.3.1, the one `corner doctor` checks. Today it's the Blender 5.2.5 that Raea installed in `/root/.raea/`. `BLENDER_EXE` still overrides it.
   - `kit/preview.py`, `kit/uvbake.py`, `kit/cast_sh2_manifest.py` and `car/interior.py` name Raea in their docstrings. Describe the same thing without Raea, so "(raea, y-up)" becomes "(glTF, y-up)". Don't change any code.
   - In the root `.gitignore`, drop `/tools/raea-dist/` and its comment line.
   - In `tools/lint_no_comments.py`, drop `tools/raea-dist`.
   - In `.agents/skills/TOOL-SKILLS.md`, drop the raea row and its section, and change the total from 240 skills across 8 tools to 174 across 7.
4. **Leave history alone.** The archive, `test/`, `ref/`, the cards in `films/`, `evidence/`, the frozen copies, `tools/corner/PLAN.md` and the old `generate.sh` scripts inside the voice cache keep their Raea mentions. Without Raea, old episodes can't make new voice takes or rerun their listening checks. Moving `archive/tools-unused/raea-dist/` back restores both.
5. **Note what's outside the workspace.** `/root/.raea/` holds Raea's Blender, which nothing uses after step 3. `/root/.cache/raea-feed/` holds 843 MB of its model downloads. Leave both, and list them in the report as safe to delete.
6. **File this plan.** Move it to `archive/FLATTEN_PLAN.md` with `tools/move.py --log phase8`, set this phase to done, and point "How the workspace was flattened" in the root `README.md` at `archive/FLATTEN_PLAN.md`. Add this phase to the report.

Checks:
- Step 1's search prints nothing, and its `ls` finds nothing.
- `corner doctor` no longer shows Raea and still shows the three speech tools. The CLI, release, video check, tool and voice tests pass, and so does the code map check.
- If Part 17 hasn't shipped yet, `corner verify 17` still passes without Raea.
- `git diff --cached --stat -M` shows the six kit scripts and `raea.lock` as deletions, the edits above and the plan's move, and nothing from Part 17.

Commit, then tag `flatten-8`. The commands name each file, so Part 17's own changes stay out. If you had to change another file, add it by name.

```
cd /workspace
git add -A -- .gitignore README.md FLATTEN_PLAN.md raea.lock tools/lint_no_comments.py tools/corner/corner.toml tools/corner/cornerctl/config.py tools/corner/cornerctl/commands/doctor.py tools/corner/tests/common.py .agents/skills/TOOL-SKILLS.md corner/car/build_car.sh corner/car/interior.py
git add -A -- corner/kit/probe.py corner/kit/blocking.py corner/kit/blocking_trace.py corner/kit/_coupe.py corner/kit/_probe_cabin.py corner/kit/anim_gate.py corner/kit/preview.py corner/kit/uvbake.py corner/kit/cast_sh2_manifest.py corner/kit/seat_margin.py corner/kit/glbmesh.py corner/kit/cast_rig.py
git add -f archive/FLATTEN_PLAN.md archive/FLATTEN_REPORT.md archive/moves/phase8.tsv
git commit -m "Phase 8: Archive Raea now that Part 17 has passed verification"
```

Then tell the user in plain English that Raea is in `archive/tools-unused/raea-dist/`, how to bring it back, and which two folders outside the workspace they can delete.

## Undo

Tell a session, for example, "Undo phase 5 of the flatten using /workspace/FLATTEN_PLAN.md". Once Phase 8 has run, this file is at `archive/FLATTEN_PLAN.md`.

- **A finished phase N with a move log: 2 to 6, and 8.** Undo later phases first, newest first. The tool refuses otherwise.

  ```
  cd /workspace
  python3 -B tools/move.py --undo archive/moves/phaseN.tsv --commit flatten-N --dry-run
  python3 -B tools/move.py --undo archive/moves/phaseN.tsv --commit flatten-N
  git commit -m "Undo phase N of the flatten"
  ```

  This moves every file back and returns the tracked files the phase changed to how they were. Deleted files stay deleted. Copies the phase made, such as `films/part16.mp4`, stay behind as untracked files you can delete. A phase with no move log, such as Phase 7, is undone with `git revert flatten-N`.
- **Phase 6** also copied about 1.6 GB of programs and models that git doesn't track. Delete those first, so that only the launchers go back to `archive/flatten/voices/`. Write these paths to `/tmp/flatten-undo6.txt`, one per line, and run `python3 -B tools/move.py --delete /tmp/flatten-undo6.txt --log undo6`, then again with `--yes`. The originals are still in `test/`, the Hugging Face and uv caches and Goose's install. Then undo the phase as above.

  ```
  tools/pocket-tts/bin
  tools/pocket-tts/model
  tools/pocket-tts/voices
  tools/phonon/vendor
  tools/phonon/model
  tools/phonon/voices/voices
  tools/parakeet/parakeet
  tools/parakeet/onnxruntime-linux-x64-1.25.1
  tools/parakeet/models
  ```

- **Everything.** Undo phases 8, 7, 6, 5, 4, 3 and 2 in that order. Phase 1 needs no undo, because it only saved existing work and added the tools.
- **An unfinished phase.**
  1. Run `python3 -B tools/move.py --undo archive/moves/phaseN.tsv` without `--commit`.
  2. Return the tracked files the phase changed. `git status --short --untracked-files=no` lists them. Use `git restore --source=HEAD --staged --worktree -- <those paths>`, and never touch another session's files such as `test/README.md`.
  3. Delete any new files the phase made, as listed in the report.
- After an undo, running a phase again makes a new commit. Move its tag with `git tag -f flatten-N`.
- Undoing Phase 8 puts the report back the way Phase 7 left it, and undoing Phase 7 removes it. Each version stays in git: `git show flatten-7:archive/FLATTEN_REPORT.md` prints the Phase 7 report, and `flatten-8` instead of `flatten-7` prints the final one.
