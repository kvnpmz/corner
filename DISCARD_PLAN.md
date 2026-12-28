# Move old leftovers into discard

Written 28 December 2026 with Claude, after a check of what takes up space in this folder.

## How to run this file

Wait until Parts 47 to 51 are released and no other session is working here. Then start a fresh session in `/workspace` and say:

> Read /workspace/DISCARD_PLAN.md and carry it out.

## In short

Move about 14 GB of old leftovers into `discard/cleanup-2026-12-28/`, where the owner will look through them and decide what to delete. `DISCARD_PLAN.tsv`, next to this file, lists every move. Moving frees no space. Only emptying the folder does, and that is up to the owner.

## What the owner decided

* Everything on the list goes, `rea-video` and `reverse-engineer-video` included.
* Obscura, `watch-skill` and ACE-Step stay. Agents used `watch-skill` on 26 December and Obscura on 27 December, and the owner still makes music with ACE-Step.
* Nothing gets deleted, in `discard` or anywhere else.

## What moves

Everything keeps its old path inside one of three folders.

**`1-easy`, 3.5 GB.** All of it can be downloaded again.

* Twelve copies of the same few Python packages, saved with Parts 9 to 16.
* `rea-video` with its launcher, setup script and skill link. They go together because the launcher reinstalls the tool when somebody runs it.
* The old Kokoro and Piper voice models, and the `voices` shortcut to them.
* Two downloaded tutorials. Their transcripts stay.

**`2-probably-fine`, 5.9 GB.** Old working files that nothing uses today.

* Leftovers from eight style experiments in `test/`. Their code, write-ups and finished videos stay. An experiment can't be rendered again while its working files are away. `opus55_style` and `amber_atelier` have no finished video left.
* Trial output from Parts 5 to 16.
* Old versions of Marv's 3D model. The ones marked final or named in the notes stay.
* Unused 3D models and old analysis pictures.
* `reverse-engineer-video`, a GitHub project with local edits in 34 files.

**`3-look-first`, 4.7 GB.** Rough cuts and separate sound tracks from Parts 2 to 16. Nearly all are the only copy. The finished films don't need them, but remixing an old episode would.

## What stays

Everything else. Don't add to the list, because some folders only look like leftovers:

* `test/tts_audition` holds the source of Marv's voice.
* `ref/silent_hill_2_reference` holds the files behind today's Marv, Gus and Destiny.
* `test/virtual_crew` holds examples that new films copy from.
* `tools/makehuman-assets` holds body shapes for new characters.
* Ten files in `archive/corner/part15/out/part15` are linked from Corner's benchmark notes, so they are not on the list.

## Steps

The list was tested on 28 December. With the files hidden, Corner built a private practice copy of Part 28 and passed every check. All of Corner's tests passed too, except one about a link that step 5 fixes. A trial move and undo on empty stand-in files put everything back. Don't audit the list again or repeat the practice film.

1. **Make sure it's quiet.** If `corner/episodes` still holds a `partN` folder, say which film is being made and stop.

2. **Do a practice run.** It changes nothing.

   ```sh
   cd /workspace
   python3 -B tools/move.py DISCARD_PLAN.tsv --log discard-cleanup-2026-12-28 --dry-run | tail -1
   ```

   On 28 December it said `2691 moves, 13.9 GB` and found no problems. If something on the list has gone missing since then, take out its line and mention it in your report. Stop and ask about any other problem.

   Then look for anything on the list that has changed since it was written. This should print nothing. If it does print a file, somebody is using it, so take out the line that covers it and mention that too.

   ```sh
   cut -f1 DISCARD_PLAN.tsv | tr '\n' '\0' | find -files0-from - -type f -newermt '2026-12-28 00:15'
   ```

3. **Record how things are now**, to compare afterwards.

   ```sh
   sha256sum corner/films/*.mp4 > /tmp/films.sha256
   git ls-files -z '*.md' | xargs -0 python3 -B tools/check_links.py | sed -E 's/:[0-9]+:/:/' | sort > /tmp/links.txt
   ```

4. **Move everything.** Run the first command from step 2 again without `--dry-run`.

5. **Fix the notes that point to moved files.**

   * `archive/README.md`: take out the link to `assets-unused/`. Say that the tutorial videos and most of what was left on the two `optional-delete` lists are now in `discard`.
   * `corner/specs/workspace.md`: take out the video launcher.
   * `.agents/skills/TOOL-SKILLS.md`: take out the `rea-video` section, and change four tools to three.
   * `discard/README.md`: add a short section about this cleanup. Say what each of the three folders holds, how safe it is to delete, and how to undo the move. Point out the two experiments without a finished video. Add that undoing the 18 December duplicate removal needs these files moved back first.

   Leave `corner/history/index.json`, `.gitignore` and `tools/lint_no_comments.py` alone. They still name some of the old places, which does no harm.

6. **Check.** When all is well, the first command prints nothing and the second prints only its count of links. The four test commands can run at the same time, but no more than four. `corner/MAINTENANCE.md` explains the one test that can fail on a busy computer.

   ```sh
   sha256sum -c --quiet /tmp/films.sha256
   git ls-files -z '*.md' | xargs -0 python3 -B tools/check_links.py | sed -E 's/:[0-9]+:/:/' | sort | comm -13 /tmp/links.txt -
   (cd tools/ACE-Step-1.5 && .venv/bin/python -B -c "import acestep; print('ACE-Step loads')")

   (cd tools/corner && /workspace/venv/bin/python3 -B -m unittest discover -s tests -p 'test_[a-l]*.py')
   (cd tools/corner && /workspace/venv/bin/python3 -B -m unittest discover -s tests -p 'test_[m-z]*.py')
   (cd tools/corner/release && /workspace/venv/bin/python3 -B -m unittest discover -s tests)
   venv/bin/python3 -B -m unittest tools.test_video_check tools.test_video_constraints tools.test_voices
   ```

   If a check fails because of the move and you can't fix it by correcting a note, undo the move and say so.

7. **File the record.** Move this file and `DISCARD_PLAN.tsv` to `archive/`, and add a 28 December row to the table at the end of `archive/README.md`. Commit only the files this job changed, by name. Files under `archive/` need `git add -f`. The commit also records that `tools/bin/rea-video` and `tools/rea_video_bootstrap.sh` are gone. Leave other people's changes alone and don't push. If you run as root, give `.git` and the files you made or edited back to user 1000.

8. **Tell the owner** in a few plain sentences, without a table. Say first that the finished films are unchanged and nothing was deleted. Then say what moved, whether any check failed, and that `3-look-first` is the folder to look through most carefully.

## Undo

This puts everything back, as long as nothing in the folder has been deleted:

```sh
python3 -B tools/move.py --undo archive/moves/discard-cleanup-2026-12-28.tsv
```

Add `--commit` and the commit from step 7 to bring back the notes as well.
