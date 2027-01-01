# Producing a batch

Start in `/workspace/gia`. Read [MASTER.md](MASTER.md) and [the rules](CONTRACT.md). Use the owner’s unused episode numbers for PARTS and the batch name GIA prints for NAME. Type `./gia` where this page says `gia`.

## Ten films

**A batch is ten films in one supervised run.** `gia batch ten` takes exactly ten unused numbers.

1. If the batch already exists, [check its status and resume it](Batches.md#keep-an-eye-on-the-batch). For a new batch, run `gia batch ten PARTS --dry-run` to check capacity and availability without reserving numbers.
2. Start with `gia batch ten PARTS --request "owner’s exact words"`. Omit `--request` when there are no extra instructions. GIA uses saved readings, commissions one [plan](#the-plan) and starts one primary session per film. Skip manual planning, refresh requests and intermediate approvals.
3. [Supervise through review](#supervise-through-review). For interruptions and changes, see [ten-film controls](Batches.md#ten-at-once).

## Supervise through review

1. **Stay with it.** Repeat `gia batch watch NAME` until the batch is no longer running. It comes back as soon as an episode moves on, or after nine minutes. If your tool can't wait that long, add `--minutes 2`. Tell the owner briefly when a movie is ready.
2. **Report and stop.** Run `gia batch report NAME` and `gia batch open NAME`. Share the playlist and show the owner each movie with its path, length and full SHA-256, what it tries out, and what went wrong. Add anything the owner should know. Then stop. Only the owner approves a film, as [the rules](CONTRACT.md) say.

## What you may change

The supervisor runs batch commands. When asked to produce a plan, write only the plan file named by GIA. GIA records the selected ideas. Leave [IDEAS.md](IDEAS.md) in the owner’s words.

* Leave the guides, the tools, scripts, briefs and episodes alone. If a part of the process is broken or could be better, say so in your last message. Repairing it is a job of its own in a chat of its own.
* Don't write scripts or make scenes yourself, and don't start extra chats for it.
* Release, upload and delete nothing.
* Never print the environment settings or open a sign-in file. Keep all numbers and chat logs private.

## The plan

The plan has one block for each episode.

| Field | What goes in |
|---|---|
| `recurring` | [Rule 13](MASTER.md) choices for this film, for example `recurring = "coupe music gunshot"`. Use one or more of those words, separated by spaces. Fill this in for owner material too |
| `lane` | proven, variation or experiment. The program has worked out how many of each this batch gets. You may swap them between episodes |
| `builds_on` | The numbers of one or two films from the brief whose strength this one should have. An experiment can leave it empty |
| `family`, `place` | The kind of story and where it mostly plays, using the supplied vocabulary |
| `direction` | Where to look for the idea, in 12 to 90 words. For a variation, it also says what is different this time |
| `idea` | If a supplied idea inspired the plot, copy its ID into this field once. Otherwise leave it empty. Give each writer an original story to develop |
| `wish` | What the owner asked for in this episode, in their words. A wish for the whole batch goes into every episode. Otherwise leave it empty |
| `test`, `side` | At most one question from "Worth testing next" and the side to try. Most episodes can do without |
| `why` | Your reason, for the records. The writer never sees it. This is the only place for numbers |

**Give the writer room to invent.** Name a situation and what makes it tense or strange, and stop there. The writer thinks of five ideas inside it. "Marv is a witness in court and swears to tell the whole truth" gives a writer more than a finished plot does, and more than "something funny at court".

**Repeat the quality, never the premise.** Ask what made a film work. Was it the proof in Gus's hand, the public setting, the thing nobody says out loud? Take that into a world the series hasn't been to. Nobody wants fifty versions of the same joke.

**Spread the batch out.** The episodes should differ in world, trouble and opening. At most four of ten may share a story type, a place or a film they build on. Read all your directions in a row. If two could end up as the same film, change one.

**Try one thing at a time.** A test only teaches something if the rest of the episode is ordinary, so it fits best in a proven one. Films are compared with others posted on the same day, so it helps to have both sides of a question in one batch. The report then asks the owner to post them together.

**The series comes first.** The brief shows tendencies from few films. [WRITING.md](WRITING.md) says what GIA is, and no number changes that. Evidence against one of the owner's rules is left out of the brief on purpose. The report shows it to the owner, and nobody else acts on it.

**Check the plan in episode order.** Apply [Rule 13](MASTER.md) to each pair, including the neighbors outside the batch when they exist. Before reporting, match the assigned shots to the [notes for the current cut](FILMMAKING.md#things-that-come-back).

An episode marked `owner` already has a script or brief. It needs no direction and is made as it is. Match the choices to that material and flag any conflict.

## If something gets in the way

* **The chat ended or the computer restarted.** The same message in a new chat is enough. `gia batch status` finds the batch, and `gia batch run NAME` goes on where it stopped. Finished steps are never repeated.
* **An episode stopped.** The others go on. When they are done, `gia batch run NAME` tries the stopped ones again. If that doesn't help, put it in the report.
* **The owner wants a pause.** `gia batch stop NAME` lets the chats at work finish and starts no new ones.
* **The owner wants other episodes.** After a stop, `gia batch drop NAME` sets the batch aside and says which numbers are free again. Then start the new ten.
* **The owner sends notes or approves a film.** While the batch's time lasts, notes go through [`gia batch revise`](Batches.md#revisions-and-recovery). After that each film is a job for a chat of its own. `gia prompt iterate N --notes "TEXT"` and `gia prompt release N --sha SHA` print the message for it.

See [batch controls and recovery](Batches.md#keep-an-eye-on-the-batch) for more options.
