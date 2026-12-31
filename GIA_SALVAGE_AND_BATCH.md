# GIA overnight: salvage Part 57, commit promotion, fix the handoff, make 9 new films

The owner is going to sleep and wants this run finished overnight with no checkpoints. The 10 films are:

- Part 57 “Sleeper Agent”, salvaged.
- Parts 58–66, a batch of 9 new films.

Do not stop for a preflight approval or to show the batch plan. Make the sensible decisions yourself, keep working, and stop only when all 10 films have checked review movies, or when something genuinely blocks all further progress. Never release a film; only the owner approves an exact SHA-256.

The owner emptied `/workspace/discard` themselves. Its contents are intentionally gone; do not restore anything there.

## Before starting

Read this file and check the workspace with real commands. Do not rely on memory or guesses. Check at least:

- `git -C /workspace status --short`, recent commits and whether anything is staged. `main` is at `1b57b931` and 358 commits ahead of `origin/main`; do not push.
- `cd /workspace/gia && ./gia status 57 --resume`, `./gia doctor`, `./gia batch status`, and `ls films`.
- Read `guides/MASTER.md`, `guides/PRODUCING.md`, `guides/Batches.md`, `guides/WRITE_ALONE.md`, `guides/PLAN_ALONE.md` and `guides/MAINTENANCE.md` as needed.
- Confirm Part 57’s current candidate is still `5697fe81d2a9d5bfb5437c860b91ef4b6632c1e9a1124b0da18bd1b496f60188` before changing anything.
- Confirm Parts 58–66 are free.

Rules throughout:

- Keep every existing file. Never delete or overwrite an earlier film, candidate, brief, note or record.
- Do not push. Do not release any film unless the owner explicitly approves its exact full SHA-256 in chat. The owner is asleep, so release nothing.
- Keep private data out of Git: `realkevbase_analytics/`, `backups/`, `discard/`, `.build/`, `.deps/`, film `out/` folders, media and logs.
- The container has no Firefox or geckodriver; do not run live number collection. The host PC handles that.
- Do not pause for approval. Use GIA’s guides for recovery and retries and keep going.
- Report clearly and briefly in plain English at the end.

## 1. Commit the promotion leftovers locally

The promotion commit `1b57b931` exists, but the workspace still has uncommitted work. Inspect every dirty and untracked item before acting. Commit the changes that belong to the promotion and GIA project in clear local commits on `main`. That includes the leftover edits such as `gia/PLAN.md`, `gia/TASK.md`, `gia/films/54/notes.md`, `gia/films/57/` source edits and notes, `instagram_ideas/links.txt`, the deleted `.hidden`, and `PROMOTE_GIA.md` if it belongs as a record. Fix any remaining stale `/workspace/test/gia` or `/workspace/corner` references in live GIA docs if they are clearly wrong; leave archived history and old film records alone.

Leave untracked scratch experiments under `test/` and personal files like the Reddit text alone unless they clearly belong in the repo. Keep a table of what you committed and what you deliberately left, with reasons. No push. Docs that still mention `/workspace/discard/gia-verification/` are stale because the owner emptied it; update them only if a live guide needs it.

## 2. Salvage Part 57

Do not start a new film and do not change or delete the current candidate (`5697fe81d2a9d5bfb5437c860b91ef4b6632c1e9a1124b0da18bd1b496f60188`). Salvage this story, from the owner’s notes.

Read `films/57/brief.md`, `films/57/script.md`, `films/57/out/briefs/draft.md`, `films/57/notes.md`, `./gia status 57 --resume` and `guides/MASTER.md`. Keep what works:

- The premise: Marv has been faking brainwashing all day for the lotion; Gus is the one really conditioned to jump at “goon”.
- The pink coupe, Neon Drive, the safe gun moment, the 4 missing bottles / 6 pack and the numbered bottles, the jogging exchange, the collar grabs, and Marv’s closing rhyme ending on “goon”.
- 50–60 seconds, strong hook, “goon” in the first exchange, Marv shameless and deadpan, Gus deadpan partner, Marv’s rhyme as the last spoken thing, figures as figures, no dashes in subtitles, and everything in `MASTER.md`.

Fix what the owner disliked:

- Remove the cold “comrade” killer voice and the cold/lower/slower voice direction. Marv stays Marv, in his usual deadpan voice and manner. Do not make him a different Russian killer.
- Rewrite the jokes so they land. The owner found the current cut almost funny. Keep the story clear on one phone viewing.
- Make the ending read clearly: first nothing happens to Marv, then it happens to Gus. Marv’s rhyme is the last thing spoken.

Write the notes to a file and use GIA’s own revise/iterate path, for example `./gia prompt iterate 57 --notes @FILE` or `./gia batch revise 57 NOTES` as the guides direct. Follow the contract and guides, update the brief with `./gia prompt save 57 ... --replace SHA` if the old Fixed text conflicts, and keep previous files under `out/briefs` safe. Produce a new checked review movie, record the changes under its new SHA in `films/57/notes.md`, run the gate on the new SHA, and keep the result for the final report: path, length, full SHA-256, what changed and any remaining warnings. Do not release it.

If GIA starts a separate chat to make the revision, stay with it until that film has its new checked review movie. Do not stop after starting it.

## 3. Fix the Part 57 writing-to-planning hiccup

Before planning the new batch, investigate what went wrong between Part 57’s writer and planner chats. Useful evidence:

- Writer draft kept at `films/57/out/briefs/draft.md`, final `films/57/brief.md`, final `films/57/script.md`.
- The old Goose chats exist: writer session `20261230_6` and planner `20261230_7` (check `./gia metrics --discover 57` and session records if available).
- One observed difference: the writer’s draft had Marv’s killer lines as “Goodbye, Agent Gus.” and “Glove box.”; the planning brief changed them to “Goodbye, comrade.” and “Glove box, comrade.” and told the builder to make the voice cold, slower and lowered. Also the writer had to fix root ownership on the newly created `films/57` folder so the planner could write there.

Determine the real cause. Was it the planner rewriting the writer’s voice and punchlines? The handoff between `WRITE_ALONE.md`, `PLAN_ALONE.md`, the prompts and GIA? Folder ownership or chat-runner permissions? Fix the general cause in the smallest safe way in the guides, prompts or code, with the appropriate tests (including guide tests). Follow GIA’s no-comments rule except the one declaration doc line. Do not change `MASTER.md` unless the owner asks. If the cause is unclear or the fix would change behavior significantly, do not stall the overnight run: record the findings, make only a clearly safe fix if there is one, and continue; explain it in the final report. This fix should be in place before the batch of 9 is planned.

## 4. Make the batch of 9: Parts 58–66

Parts 58–66 are the 9 new films. Do not include Part 57 in the batch because it is already in production; its salvage is separate and together they make the owner’s 10 films.

Follow `guides/PRODUCING.md` and `guides/Batches.md`. The batch must draw ideas from:

- meme and Instagram material in `/workspace/instagram_ideas/` and the Instagram ideas in `guides/IDEAS.md`;
- the owner’s own ideas at the top of `guides/IDEAS.md`;
- the analytics guidance in `realkevbase_analytics/learning/DAILY_BRIEF.md` and `LEARNINGS.md` and whatever `./gia batch prepare` measures.

Use original scripts only. Never reuse the original video’s words, footage or people. Do not repeat a story already told (`./gia batch stories`). Spread the worlds, story types, places and openings; follow the lane mix and guide rules; put an idea’s number after it in `IDEAS.md` only if the guide calls for it.

Steps:

- Run `./gia batch prepare 58-66`. If the numbers are stale, follow the guide’s refresh instructions and go on; do not collect live from this container. `./gia batch describe --missing` if needed. Prepare again.
- Fill in the plan file as `PRODUCING.md` says. Use fresh directions, not finished plots. Check with `./gia batch check NAME`. The owner does not need to see it first tonight; if the guide prints `NEXT: gia batch run NAME`, go straight on.
- Run `./gia batch run NAME`, then keep running `./gia batch watch NAME` (using `--minutes 2` if needed) until the batch is no longer running. Do not stop while films are still moving. If it stops early, use `./gia batch run NAME` again to retry stopped episodes per the guide, and keep watching. If some episodes remain stuck, let the others finish.
- Report every movie with path, length, full SHA-256, what it tries and any problems. Release, upload and delete nothing.

## 5. Separate Git repo for GIA?

Do not create, split or rewrite any Git repo. In the final report, give a clear recommendation: whether GIA should get its own Git repo again, what would be gained, what history must be preserved (the original 122 GIA commits plus new work), how it would relate to the `/workspace` repo, and a non-destructive plan. Only do it if the owner explicitly asks later.

## 6. Finish with local commits and a report

Commit the resulting source, guide and doc changes locally on `main` in clear commits. GIA’s `prepare` may already commit film sources; check `git status` and do not duplicate. Never commit ignored/private/generated files and never push.

Only finish when all 10 films have checked review movies: Part 57’s new salvage cut, plus Parts 58–66. Then report plainly:

- what was committed and what was left alone;
- the Part 57 new candidate path, length and full SHA-256, and that it is not released;
- what caused the writing/planning hiccup and what you changed;
- the 9-part batch (Parts 58–66), with every movie’s path, length and full SHA-256, and any unfinished or risky item;
- your recommendation on the separate GIA Git repo.
