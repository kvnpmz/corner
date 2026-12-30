# Showrunner

Showrunner learns from how your published episodes did and uses it to plan and make the next ones. It reads the numbers `reel-analytics` collects, notes what every film contains, compares the two, and writes one page of advice. A fresh chat turns that page into a batch of new episodes.

## Your part

1. Post your films as always. There is nothing to enter anywhere. Films that go up on the same day teach the most, because they are compared with each other.
2. Run `reel-analytics`, or let its scheduled job run, best once a day. It uses your signed-in Firefox profile in the background, so the desktop stays free.
3. Open a new chat and send:

   > Produce The Corner Parts 54 to 58, following /workspace/archive/python-corner/corner/PRODUCING.md.

4. Watch the finished movies. Send notes or approve them, as always.

You can add wishes in the same message, such as "one of them at Christmas". If you already saved a script for one of the numbers, that script is made as it is.

## Who does what

| By itself | An AI chat | You |
|---|---|---|
| Measures films, finds their posts, compares films, judges every question, writes both pages | Describes each finished film, chooses the directions of a batch, writes, plans and makes the films | Collect the numbers, post films, approve films, change creative rules |
| Works out how many episodes repeat, vary or experiment | Sorts out posts it isn't sure about | Settle a match for good |
| Runs the chats in order, tries again after a failure, goes on after a restart | Looks over every finished movie [for broken bodies and clothes](../corner/README.md#looking-and-listening) and repairs what is broken | Decide what to do with findings that go against one of your rules |

[PRODUCING.md](../../corner/PRODUCING.md) is the guide for the chat that runs a batch. [WRITE_ALONE.md](../../../../test/hands_off/WRITE_ALONE.md) and [PLAN_ALONE.md](../../../../test/hands_off/PLAN_ALONE.md) are for the writer and the planner of an episode. The filmmaker works as in every other film.

## The two pages

Both are in `realkevbase_analytics/learning/`, which never goes into Git.

* **DAILY_BRIEF.md** is one page for the next batch: what seems to work, what holds films back, what to repeat, vary, try and leave alone, and which questions are worth a test.
* **LEARNINGS.md** is the full record: every question with its numbers, films, counterexamples and how the answer changed over time.

They are written anew by `showrunner learn` and at the start of every batch. A batch keeps its own copy of the brief, so its films can be judged by what was known at the time.

## How it compares

* **Only films posted around the same time are compared**, at about the same age. A good day for the whole channel would otherwise look like a good idea in one film.
* **It counts wins.** For every pair of films from the same day it asks which one did better. Then it checks how often chance alone would look that good, whether the result holds without the best film, and whether it holds on several days.
* **Each platform is judged by its own numbers.** They are never added up, because they don't mean the same thing.
* **Readings are taken at about 24 hours, 72 hours and 7 days** where a collection happened near that time. A reading further away is marked as rough, and a missing one stays missing.
* **Parts 1 to 16 are on record and not compared.** They tell one long story in an older style.
* **An unsure match never counts.**

These are patterns and not proof. A finding only becomes strong when films made on purpose to test it agree. A finding that goes against one of your rules is shown to you, in LEARNINGS.md and in the report of a batch. Writers never hear about it.

## Commands

From the top of the workspace, `tools/showrunner/showrunner` followed by one of these.

| Command | What it does |
|---|---|
| `status` | Shows how old the numbers are, what is missing and how the batches stand |
| `learn` | Measures new films, finds their posts and writes both pages |
| `film 37` | Shows everything known about one episode, with its numbers after 24 hours, 72 hours and 7 days |
| `stories` | Lists every story told so far, one line each |
| `posts` | Shows matches somebody should check, with the command for yes and for no |
| `confirm 45 instagram ID` | Remembers your word that this post shows Part 45. The address of the post works too |
| `reject 45 instagram ID` | Remembers that it does not |
| `ask "goon_first <= 5"` | Compares any two groups of films. `ask --traits` lists what you can ask about, `--measure` picks the number |
| `ask --measure follow` | Lists what goes with one number, here new followers |
| `describe --missing` | Has separate chats note what new or changed films contain |
| `drop 54-58` | Gives up a batch and says which of its numbers are free again. Finished films stay |
| `replay --as-of 2026-12-27T18:00 --into /tmp/then` | Shows what it would have said on an earlier day |
| `prepare`, `check`, `run`, `watch`, `stop`, `report` | The steps of a batch, explained in [PRODUCING.md](../../corner/PRODUCING.md) |

`link` is for agents. It works like `confirm`, asks for a reason, and never overrules you. If a post shows a different cut of the film, add `--other-edit`. Its views still count, its watch numbers don't.

## Where things are

| File in `realkevbase_analytics/learning/` | What is in it | If it is lost |
|---|---|---|
| `episodes/partN.json` | One page per film: what was planned, what the finished movie contains, which version that was read from, and the address, ID and time of its posts | Measured and matched again by itself, described again by chats. The plans are gone |
| `links.json` | Your decisions about posts, and those of agents | Gone |
| `findings.json` | The latest verdicts with their history | The verdicts come back, the history is gone |
| `questions.json` | Questions added since | Gone |
| `batches/54-58/` | Plan, brief, pages for the agents, log and report of one batch | Gone |

**Back up all of `realkevbase_analytics/` together with your films.** Git leaves it out on purpose. The numbers themselves are in `snapshots/` next to this folder, and every run reads them again, so keep the old ones.

## Changing it

Between batches, and never as part of making films.

* **`settings.toml`**: the first part that is compared, the mix of 70, 20 and 10, how many films are made at once, how old numbers may be, and which model describes films.
* **`questions.toml`**: the questions that are judged every time. Each has two sides, the number that decides, what the result means for writing, and how a film would test it. `guide` marks the side one of your rules asks for, so nobody tests the opposite. `showrunner question` adds one without touching the file.
* **`vocabulary.toml`**: the fixed words for describing films. Films can only be compared if these stay the same. After a change of meaning, raise `version`. Every film is then due for a new description.
* **To try something out**, copy the `learning/` folder and set `SHOWRUNNER_LEARNING` to the copy. Everything up to `check` then happens there. Don't use `run` with it, because that makes real films.
* **The code** has one file per job: `films.py` measures, `posts.py` reads collections, `links.py` matches, `records.py` keeps the pages per film, `results.py` picks fair readings, `learn.py` judges, `pages.py` writes, `fresh.py` knows how old things are, `describe.py` runs the describing chats, `batch.py` plans, `runner.py` works through a batch, `summary.py` reports. It shares nothing with the `corner` tool, so a change here never makes a review movie out of date.

Run the tests in two or three windows of their own, at most four at once:

```sh
cd /workspace/archive/python-corner/tools/showrunner/tests && python3 -B -W ignore::ResourceWarning -m unittest test_learning
cd /workspace/archive/python-corner/tools/showrunner/tests && python3 -B -W ignore::ResourceWarning -m unittest test_batch
```

They use a made-up workspace and stand-ins for the chats. No film is made and nothing real is touched.

## What it can't do

* It can't collect numbers. If nobody runs `reel-analytics`, it works with older ones and says so.
* It can't tell why a film did well, only what the good ones have in common. With a few dozen films, most answers are still open.
* What a film contains is partly judgment. On three films, two different models agreed on 27 of 33 fixed choices.
* YouTube shows the day of a post and not the hour. The hour is taken from the same film elsewhere.
* Instagram doesn't say who followed because of a single Reel, so there is nothing to compare there.
