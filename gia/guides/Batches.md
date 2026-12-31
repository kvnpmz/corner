# Make a batch and learn from the finished films

From the GIA folder type `./gia` where this page says `gia`. Run `gia batch status` to see where things stand. Run `gia batch learn` to turn saved numbers into advice. These read the files already here. Keep the whole private `realkevbase_analytics/` folder backed up with your films. Git deliberately leaves it out.

## Ten at once

For a supervised run to review use `gia batch ten PARTS --request "owner’s exact words"`. Omit the request if empty. This uses saved numbers, one producer and a primary session per film. It does not wait for a plan decision. The split workflow below remains available on request.

Use `gia batch status NAME`, `gia batch stop NAME` to pause new starts and `gia batch run NAME` to resume. Use `gia batch revise N NOTES` for a text file, or a range and a JSON file keyed by part number. See [playlists](../PLAYLISTS.md) or run `gia batch open latest`. Only the owner approves each full hash.

For new owner notes on a finished ten-film batch after a film window closed or the owner changed a guide, use `gia batch revise PARTS FILE --fresh`. Give a local JSON object keyed by the selected part numbers. Each value has the checked movie's full `sha256`, the requested `notes` and space-separated Rule 13 choices in `recurring`. Keep any assigned gunshot. The command verifies the selected cuts before starting under a new snapshot of the current guides. Each revision gets its own film window within the saved batch deadline and call limits. The original plan, cast, guide snapshot and film deadlines stay in the record. Resume an interrupted round with `gia batch run NAME`. Keep the previous cuts locally. A revised cut needs its own review and owner approval.

Each producer saves a private `producer-N.toml`. Its `.txt` and `.err` logs stay separate. Only a complete plan that fails the planning rules uses a creative retry. Each chat still uses a call.

New batches follow [Rule 13](MASTER.md). The [plan](PRODUCING.md#the-plan) names at least one recurring element per film and covers every pair of consecutive part numbers with a visible, audible comic gunshot. Pairs overlap and continue across batch boundaries. Each assigned shot must reach the review cut. The [filmmaker's notes](FILMMAKING.md#things-that-come-back) identify the frame under the movie's SHA-256. Review checks the notes and recorded sound sources. Older checked cuts keep their original review evidence.

For a stopped batch still in planning, `gia batch recover NAME N --sha SHA256` checks the latest producer file and stops before production. Use the attempt number and full lowercase digest. For a legacy submission in `producer-N.txt`, add `--line FIRST-LAST` and hash exactly those lines, counting from 1 and including their original line endings. Recovery keeps the call counts, retries and deadline. Resume an accepted plan with `gia batch run NAME`.

## Production models

GIA starts with Astra. If a production chat reports a quota limit, Opus can continue the unfinished work. Chats already running keep their assignments. Once Astra’s reset time passes it gets the next available job. A failed check, a timeout or an ordinary error does not trigger the switch.

Change these settings under `[batch]` in `gia.toml` for future work. Set `production_failover = false` to stay with the primary. Use a different provider for the fallback. Description, hearing and viewing keep their own settings.

```toml
production_provider = "codex-acp"
production_model = "gpt-6.3-astra"
production_failover = true
production_fallback_provider = "claude-acp"
production_fallback_model = "opus"
```

Ten-film batches save both choices before planning. Resumes and owner revisions keep those choices. Older budgets without a fallback keep their single model. Budgets without a primary use Astra. The plan, episode directions, existing scripts, checked work and original deadlines stay in place. Each new chat uses a call even if it hits quota. A quota interruption uses no creative retry. GIA checks the current cut and its evidence before sending more work.

If neither provider is available, the supervisor waits until the earliest reset. An unknown reset uses `pause_minutes` from the batch settings, at least one minute. If the wait would miss a deadline or the calls run out, GIA holds the work. Check `gia batch status NAME` before resuming with `gia batch run NAME`. The report lists attempts in order. The private `batch.json` and `production.json` keep provider, model and quota details.

Split and individual production commands use the configured fallback within the same job lock and timeout. If both providers are unavailable, these commands leave the work for a later run. They record `model-attempts.json` in the private batch or individual film log folder. In a project with no fallback settings, only new ten-film batches using the default Astra profile enable automatic failover.

## Your part

Post the films as usual. Films posted on the same day make the best comparisons. Run `gia numbers` on the host PC or let its scheduled job run each day. Firefox works in the background with a temporary copy of your signed-in profile. You can read an existing report with `gia numbers report`.

When you want a batch, choose unused part numbers and start a new chat. Replace PARTS below with your choice. Add any requests in the same message.

> Produce GIA Parts PARTS, following guides/PRODUCING.md. Show me the plan before starting.

A script or brief you left in `films/N` wins. A remake of an already published number is a separate experiment. It cannot take the original's place in a batch.

Watch each movie. Say which parts you want changed. Only you can approve a release. Send the exact approval line and full SHA-256 printed in that film’s report.

## Keep an eye on the batch

Use the short batch name printed by the command in place of NAME. A chat that ends does not stop the films.

- `gia batch status NAME` shows where each one stands. `gia batch watch NAME` waits for a change.
- `gia batch stop NAME` lets the chats already at work finish. Add `--now` to stop them straight away.
- `gia batch run NAME` continues the same plan after a stop. `gia batch report NAME` shows movies, checks, remaining trouble and choices for you.
- `gia batch drop NAME` sets a stopped batch aside. It tells you which numbers are free again. Scripts, briefs and finished films stay.

For planning, the producer starts with `gia batch prepare PARTS`, fills in the private plan it names and uses `gia batch check NAME`. That gives each writer a page of direction without the performance numbers. `gia batch describe --missing` starts separate chats for unseen or changed films. They use the finished cut, timed lines, pictures and available draft. No approval is implied by a description or a repair.

## What the answers mean

Read `learning/DAILY_BRIEF.md` inside the private folder for the next batch. Read `learning/LEARNINGS.md` for the films and evidence behind each answer. Each batch keeps the brief as it stood when planned.

The daily brief uses each platform’s last successful reading within the configured age limit. Older readings stay in the full history. Only current platforms can support or contradict a lesson. A hint can suggest a test. A writer gets at most three lessons with fair or strong evidence.

## Where ideas come from

Learning and planning match `library/instagram/overlays.csv` to `../instagram_ideas/videos/_corner_index/concepts.json` by post ID. GIA keeps the index in private `learning/inspiration.json` and reuses unchanged entries. Update the source files as new captions and concepts arrive. No video scan is needed.

Plans offer up to four ideas. Unused personal ideas from [IDEAS.md](IDEAS.md) come first, in the owner’s words. The other suggestions describe how a joke works. GIA checks earlier stories and skips marked, duplicate and already assigned ideas. The selected turn goes to the writer for a new plot and original lines.

## Check the evidence

Use `gia batch stories` to see what has been tried. `gia batch film 37` shows a single film. `gia batch posts` asks about uncertain matches, which are left out until settled. Follow the suggested `gia batch confirm` or `gia batch reject` command. An agent can use `gia batch link` with `--because` but cannot overrule you. For a different cut, add `--other-edit` so its views count while watch numbers stay separate.

Try `gia batch ask "goon_first <= 5"`, `gia batch ask --traits` or `gia batch ask --measure follow`. Results compare films from around the same posting time at about the same age. The first sixteen parts stay on record but outside comparisons. Each platform stands alone. Readings near a day, three days and a week may be marked approximate. Missing readings stay missing.

The result can suggest a pattern. It cannot explain why people watched. GIA checks whether the advantage survives removing the best film and whether chance could explain it. A strong answer also needs films made on purpose to test it. Only you see findings that oppose your writing rules. Only you can change those rules.

Between batches, edit `house/batch-settings.lua` for the mix, chat limits and data age. The standing questions live in `house/batch-questions.lua`. Use `gia batch question` to add one privately. The shared terms live in `house/batch-vocabulary.lua`. If a meaning changes, raise its version so the descriptions are renewed.

## Who reads what

The [producer](PRODUCING.md) reads the brief and chooses directions. Separate [writing](WRITE_ALONE.md) and [planning](PLAN_ALONE.md) chats use those directions. A fresh filmmaker follows [the rules](CONTRACT.md). The supervisor waits, tries interrupted work again and asks for up to two repairs if a review finds broken bodies or clothing. A [description chat](DESCRIBE.md) studies a finished film without seeing its results.

GIA calculates wins for pairs from the same day and looks for a result over several days. It compares each site on its own terms. The first sixteen parts told a continuing story in another style. They still appear in history. YouTube supplies a date. When possible the hour comes from the same film on another site. Choosing a description takes judgment. Two earlier readers agreed on 27 of 33 fixed choices over three films.

## Useful commands

Type `gia help batch` to see every action. Use your own numbers and post address in the examples. A confirmation or rejection records the owner’s decision.

| Request | What it does |
|---|---|
| `gia batch learn` | Measure the films, match posts and rewrite the two advice pages |
| `gia batch refresh --wait 9` | Wait up to nine minutes for a desktop collection |
| `gia batch confirm 45 instagram ID` | Accept the match with the post ID or address |
| `gia batch reject 45 instagram ID` | Exclude the match |
| `gia batch link 45 instagram ID --because "Same date and caption"` | Save an agent’s reasoned decision |
| `gia batch posts --all` | Include settled posts |
| `gia batch replay --as-of 2026-12-27T18:00 --into .build/then` | Recreate advice as of that date in a separate folder |
| `gia batch ask "goon_first <= 5" --measure stay` | Compare opening choices using retention |
| `gia batch describe 37` | Describe one film in a separate chat |

Use `gia help batch question` for the complete form of an extra question. It needs both sides, what counts on each side, what to do with each answer and how to test it. The `guide` field of a standing question marks the side a rule already requires.

## What to keep

Inside `realkevbase_analytics/learning/` each `episodes/partN.json` records the plan, movie, observations and post links. Keep `links.json` for your decisions, `findings.json` for changes over time and `questions.json` for your additions. Each `batches/NAME/` holds the plan, the brief at that time, the episode pages, log and report. Back up the whole private folder with `snapshots/`. GIA can measure and match again. It cannot infer a lost plan or a lost decision.

Make shared changes only between batches. `house/batch-settings.lua` normally starts from 70 percent proven, 20 percent variations and 10 percent experiments. The mix is rounded for a batch. Change a test in `house/batch-questions.lua`, or a term in `house/batch-vocabulary.lua`. Run `./gia test --filter "FullyQualifiedName~Batch"` in GIA. It uses invented records and stand-ins for the clients. Shared tool changes can make a review due again. See [maintenance](MAINTENANCE.md).
