# Producing a batch

You take one batch of new GIA episodes from the newest numbers to finished review movies. The owner starts you with a message such as “Produce GIA Parts PARTS, following /workspace/gia/guides/PRODUCING.md.” Use the unused numbers the owner gives in place of PARTS and the program’s short batch name in place of NAME. You need nothing from earlier chats. What was learned before is in the files the steps below show you.

You choose a direction for every episode. Separate chats write, plan and make the films, each with a clean start, and a program sees them through. The owner watches the finished movies and decides.

## What you may change

You write one file, the plan of your batch. GIA records the ideas you select. Leave [IDEAS.md](IDEAS.md) in the owner’s words.

* Leave the guides, the tools, scripts, briefs and episodes alone. If a part of the process is broken or could be better, say so in your last message. Repairing it is a job of its own in a chat of its own.
* Don't write scripts or make scenes yourself, and don't start extra chats for it.
* Release, upload and delete nothing.
* Never print the environment settings or open a sign-in file. Keep all numbers and chat logs private.

## Ten films

For ten unused numbers in one request, use [Ten at once](Batches.md#ten-at-once). No refresh requests, manual plan or intermediate approvals. Use MASTER and CONTRACT. The following steps are for the split workflow.

## The steps

In the GIA folder type `./gia` where this page says `gia`. What the program prints is already spelled out, so you can copy it. A line with TO DO asks for something, NEXT names the next step, and the rest is for your information. Some commands wait for a while, so give them a tool wait of ten minutes.

1. **Prepare.** `gia batch prepare PARTS` measures new films, finds their posts, works out what the numbers say and prints a brief of one page. If the batch exists already, it says where that one stopped. Go on from there.
2. **Get what it asks for.** If the numbers are old, send the owner the sentence it prints and run `gia batch refresh --wait 9`, up to three times. The owner’s PC needs Firefox, geckodriver and the signed-in profile. The background job runs at 08:00 Chicago time with a catch-up after boot. Use `gia batch refresh --collect` only on that PC with the owner's permission. If films lack a description, run `gia batch describe --missing`. Then prepare again. If something can't be had, go on without it. The brief says how old its numbers are.
3. **Read.** Start with [MASTER.md](MASTER.md), which wins over every other guide. Then take in the brief and [WRITING.md](WRITING.md) from "The characters" through "Episode structure". Consider the ideas supplied with the plan. The owner’s request comes first, then their saved ideas. For a meme, borrow how the joke turns and invent a different situation, escalation and payoff. `gia batch stories` lists every story told so far, one line each, and `gia batch film 37` tells you about a single film. Leave old scripts, private collections, past chats and the raw numbers alone.
4. **Plan.** Fill in the plan file that prepare names, as described below. Then run `gia batch check NAME`. It says what is missing, or accepts the plan and writes one page for the chats of each episode. If the owner asked to see the plan first, show them the directions and stop here.
5. **Run.** `gia batch run NAME` starts the work in the background. From now on the plan and the brief stay as they are.
6. **Stay with it.** Repeat `gia batch watch NAME` until the batch is no longer running. It comes back as soon as an episode moves on, or after nine minutes. If your tool can't wait that long, add `--minutes 2`. Allow one to two hours per film. The batch settings permit up to five chats side by side. Coordinate heavy work with other productions and the machine’s limits. Tell the owner briefly when a movie is ready.
7. **Report and stop.** Show the owner every movie listed by `gia batch report NAME` with its path, length and full SHA-256, what it tries out, and what went wrong. Add anything the owner should know. Then stop. Only the owner approves a film, as [the rules](CONTRACT.md) say.

## The plan

The plan has one block for each episode.

| Field | What goes in |
|---|---|
| `recurring` | Rule 13 choices for this film, for example `recurring = "coupe music gunshot"`. Use one or more of those words, separated by spaces. Fill this in for owner material too |
| `lane` | proven, variation or experiment. The program has worked out how many of each this batch gets. You may swap them between episodes |
| `builds_on` | The numbers of one or two films from the brief whose strength this one should have. An experiment can leave it empty |
| `family`, `place` | The kind of story and where it mostly plays, in the words prepare lists |
| `direction` | Where to look for the idea, in 12 to 90 words. For a variation, it also says what is different this time |
| `idea` | If a supplied idea inspired the plot, copy its ID into this field once. Otherwise leave it empty. Give each writer an original story to develop |
| `wish` | What the owner asked for in this episode, in their words. A wish for the whole batch goes into every episode. Otherwise leave it empty |
| `test`, `side` | At most one question from "Worth testing next" and the side to try. Most episodes can do without |
| `why` | Your reason, for the records. The writer never sees it. This is the only place for numbers |

**Give the writer room to invent.** Name a situation and what makes it tense or strange, and stop there. The writer thinks of five ideas inside it. "Marv is a witness in court and swears to tell the whole truth" gives a writer more than a finished plot does, and more than "something funny at court".

**Repeat the quality, never the premise.** Ask what made a film work. Was it the proof in Gus's hand, the public setting, the thing nobody says out loud? Take that into a world the series hasn't been to. Nobody wants fifty versions of the same joke.

**Spread the batch out.** The episodes should differ in world, trouble and opening. At most two of five may share a story type, a place or a film they build on. Read all your directions in a row. If two could end up as the same film, change one.

**Try one thing at a time.** A test only teaches something if the rest of the episode is ordinary, so it fits best in a proven one. Films are compared with others posted on the same day, so it helps to have both sides of a question in one batch. The report then asks the owner to post them together.

**The series comes first.** The brief shows tendencies from few films. [WRITING.md](WRITING.md) says what GIA is, and no number changes that. Evidence against one of the owner's rules is left out of the brief on purpose. The report shows it to the owner, and nobody else acts on it.

**Check Rule 13 in order.** Aim for all three choices. Put a visible, audible comic shot into at least one story in each consecutive pair. Check every overlap, including the film just before and just after the batch when they exist. A silent pistol or a sound off screen cannot carry the joke. Keep people out of the line of fire. Check the film notes against each assigned shot before reporting the batch.

An episode marked `owner` already has a script or brief. It needs no direction and is made as it is. Match the choices to that material and flag any conflict.

## If something gets in the way

* **The chat ended or the computer restarted.** The same message in a new chat is enough. Prepare finds the batch, and `gia batch run NAME` goes on where it stopped. Finished steps are never repeated.
* **An episode stopped.** The others go on. When they are done, `gia batch run NAME` tries the stopped ones again. If that doesn't help, put it in the report.
* **The owner wants a pause.** `gia batch stop NAME` lets the chats at work finish and starts no new ones.
* **An accepted plan has been waiting.** It keeps its brief. To plan anew with newer numbers, run `gia batch drop NAME` and prepare again.
* **The owner wants other episodes.** `gia batch drop NAME` gives up everything that isn't finished and says which numbers are free again. Then prepare the new ones.
* **The owner sends notes or approves a film.** That is a new job for the filmmaking agent of that film. `gia prompt iterate N --notes "TEXT"` and `gia prompt release N --sha SHA` print the message for it.

How the program works inside, and everything else it can do, is in [its own guide](Batches.md).
