# Viewer

A fresh pair of eyes for finished films. Somebody who didn't make the film looks for broken bodies and clothes before you see it.

Part 53 reached you four times with a broken arm. Every automatic check had passed, and four chats had looked at that shot in small pictures without seeing it.

## What happens

1. The program takes one picture for every second of a finished review movie and at least one for every shot. That makes 60 to 80 pictures.
2. A fresh chat gets the pictures and [one page of instructions](VIEWER.md), and nothing else. Claude looks. If Claude can't, GPT does.
3. If something looks broken in only one picture, the same viewer looks at the frames around it, a tenth of a second apart. What shows for less than a third of a second is only written down, because you would hardly notice it.
4. Whatever is still called broken goes to a filmmaking chat with the time, the shot and a full-size picture. That chat repairs it, or says why nothing is wrong there. Small flaws are only written down.

**In a batch this happens by itself.** [produce.sh](../../test/hands_off/produce.sh) starts it when a film is done and sends the film back up to twice. The report of the batch says how it ended. For a film you start by hand and for a new version after your notes, [the rules](../../corner/CONTRACT.md#before-the-owner-sees-a-movie) tell the filmmaking agent to run it.

**It costs** less than a minute and about 30,000 tokens of your Claude allowance for each finished movie. A closer look adds ten seconds and 5,000 tokens. No movie is looked at twice. Your Codex allowance is only touched when GPT steps in or something needs a repair.

## How far to trust it

Tested on 28 December 2026 with 70 short chats. [The record](../../test/picture_check/README.md) has the details.

* It called the arm broken in all four old versions of Part 53, and nothing in the released one.
* Of the twelve released Parts 41 to 52, it called something broken in three: 42, 46 and 47. All of it was really there. There was no false alarm.
* Parts 54 to 56 were the first new films. In 56 Gus's cuff stands open for a second. In 55 it caught a cuff that stands open for a tenth of a second, and that is why there is a closer look now. 54 was clean.
* It is strict. You approved 42, 46 and 47 with those cuffs in them.
* It misses things. A strange squat in an old version of Part 22 was only "rough" to it, and a fault shorter than a second can fall between two pictures.
* GPT saw Part 53's arm too, but it was milder about the other three films.

## Commands

Type the whole path, `/workspace/tools/viewer/look`.

| Command | What it does |
|---|---|
| `look 54` | Looks at the review movie of Part 54 and says what is broken. It ends with 0 when nothing is left to do, 1 when something is broken and 4 when nobody could look |
| `look 54 --fine 1 "REASON"` | Says why finding 1 needs no repair. The owner is told |
| `look 54 --notes` | Prints the message for a chat that repairs what is broken |
| `look 54 --tell` | Prints what the owner should know, without looking |
| `look --movie FILE --shots FILE` | Looks at any movie and keeps nothing. `--by codex:gpt-6.3-astra` picks who looks |

What the viewer said is in `checks/viewing.jsonl` in the film's folder, for one exact movie, and moves to the archive with the film. The full-size pictures are in `work/viewer/`.

## Changing it

It shares nothing with the `corner` tool, so a change here never makes a review movie out of date. Change it between batches.

**What it promises** is written down as Given/When/Then examples, R20 to R27 in [Corner's specification](../../corner/specs/features/07_review.feature). Each one names the tests or the record behind it.

**Who looks is a swappable part.** In `look.py`, `BY` says who is asked first and `VIEWERS` has one function for each service. All of them get the same page and pictures and give the same kind of answer.

The page, the size of the pictures and the model were tested together. After changing one of them, look at the known cases again before you trust it. The old versions of Part 53 have to be broken and the released one must not be:

```sh
cd /workspace
for f in archive/corner/part53/versions/*.mp4 corner/films/part53.mp4; do
  tools/viewer/look --movie $f --shots archive/corner/part53/shots.json
done
```

The tests use stand-ins and reach no service:

```sh
cd /workspace/tools/viewer && /workspace/venv/bin/python3 -B -m unittest test_look
```
