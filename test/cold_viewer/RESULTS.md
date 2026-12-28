# Cold viewer test, 28 December 2026

**Question.** Can a fresh AI that sees only a script stand in for the owner's "I don't get it"?

**Answer.** No, not for the owner's own stumbles. It is still a useful cheap check for a narrower kind of problem.

## What was run

* The ten original scripts for Parts 42 to 51, cut down to the film itself in `films/`. Titles, plot summaries, production notes and spare lines were removed.
* Two viewers, each in a fresh chat with no tools and no saved notes: GPT (`gpt-6.3-astra` through `codex exec`, reasoning effort none) and Claude (`claude-fable-5-2` through `claude -p`).
* Round 1 used `VIEWER.md` alone. It was written from the owner's reactions to Parts 47 to 51 and locked (SHA-256 `14f88c48…`) before the planning chats for Parts 42 to 46 were read. Answers are in `answers/`.
* Round 2 added the owner's real reactions from the other batch as examples (`EXAMPLES_from_*.md`). Answers are in `answers_with_examples/`.
* `KEY.md` lists what the owner had questioned. It was written before any viewer ran.

Forty chats in all, about 30 seconds each.

## Lines the owner clearly questioned, 9 in all

| Item | Line | GPT | Claude | GPT with examples | Claude with examples |
|---|---|---|---|---|---|
| A1 | 47, "nothing in that bank but you" | missed | missed | **caught** | missed |
| A2 | 48, "never asks how it went" | missed | missed | missed | missed |
| A3 | 49, "Forty Hail Marys" | **caught** | **caught** | **caught** | **caught** |
| A4 | 49, "How many times?" | missed | missed | missed | missed |
| A5 | 50, "held your own hand" | missed | missed | missed | missed |
| A6 | 50, "Twenty-five years" | missed | **caught** | missed | **caught** |
| A8 | 51, panic button on the car keys | **caught** | **caught** | **caught** | **caught** |
| B2 | 43, "I don't goon for free" | missed | missed | missed | missed |
| B4 | 45, "Approach with confidence" | missed | missed | missed | missed |
| | **Caught** | **2 of 9** | **3 of 9** | **3 of 9** | **3 of 9** |

On the blind half, B2 and B4, nothing was caught in either round.

The four softer items went the same way. A7 and B1 were missed every time. B3 was half caught once, by Claude with examples. B5, the last line of Part 46, was flagged by both viewers in round 1 for a different reason, and by GPT in round 2.

## How much each viewer flagged

| | Problems listed over ten scripts | Per script |
|---|---:|---:|
| GPT | 12 | 1.2 |
| Claude | 61 | 6.1 |
| GPT with examples | 24 | 2.4 |
| Claude with examples | 56 | 5.6 |

Claude's lists are mostly things the owner wants in every film or never minded: the pink coupe and the song "never pay off", the word "goon" may not be known, who Marv and Gus work for.

## What it does catch

* A joke that needs outside knowledge. Hail Marys, every time.
* Something only a stage direction explains. The panic button on the car keys, every time.
* Numbers that disagree. Both viewers saw that Part 51 says eleven alarms this week and nine presses today.
* A payoff with no setup. Claude said the cartel boss in Part 42 has to be seen before his thumbs-up, which the planner also proposed in the interview.

## What it does not catch

A line whose meaning the owner did not follow, or a "why would he say that". Both models read every such line as clear at once, and showing them the owner's past reactions did not change that.

## Also learned

* A program can start a fresh chat with either model and get the answer back in a file. That is the mechanism a producer needs, here proven for small chats only.
* `codex exec` refuses anything that needs approval, so an unattended film build needs its approval setting changed or must be started another way.
* The Claude sign-in used here ends between 4 and 7 January 2027. Unattended jobs would stop then unless it is renewed.
