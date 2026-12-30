# The Corner

This Python studio is archived. For new work, start with [GIA](../../../gia/README.md).

The Corner is a series of comic shorts about two men, Marv and Gus. Each film tells one complete story in 50 to 60 seconds and ends up as a single upright video with subtitles, ready to upload.

As the owner, you choose the idea and decide whether to approve the finished movie. AI agents work on this computer. A writing agent can pitch you scripts first. The planning agent helps you shape the story. The filmmaking agent writes, voices, animates, mixes and reviews the film. The Corner software (`corner`) renders the movie, runs the automatic checks, keeps records and releases the file you approve. After a batch of films, an auditing agent can look back at how they were made and what to improve.

This page explains how a film gets made, who decides what, and which document to open next.

## From idea to upload

1. **You can start with scripts.** In a writing chat, an agent pitches three to five complete episodes and revises them with you. You pick the promising ones and give each a number. They are starting points, so they don't need to be finished.
2. **You ask for an episode.** You pick the number, for example "Let's plan Part 26." For a script you have picked, paste the message the writing agent shows you.
3. **The planning agent interviews you.** One easy question at a time, only about creative choices. With a picked script, this is where the two of you develop it.
4. **The planning agent saves the brief** and shows you the creative part in chat. The brief records what you've decided, what is open and what still needs testing. If something is wrong, just say so. There is nothing to approve yet.
5. **The filmmaking agent makes the film**, usually in a new chat. It writes the script, tries several readings of each line and builds the scenes. The **early cut** is the whole film with sound, small and rough. The filmmaking agent watches that cut, fixes what is wrong, then makes and checks the **review movie** at full quality.
6. **You watch the review movie.** The filmmaking agent gives you the file, its running time and its fingerprint. The agent explains what changed and what it could not judge, then stops and waits for you. A page called the **review packet** lists what Corner measured, if you want to look.
7. **You send notes, or you approve.** Notes can be as plain as "Marv is shaking a lot at the beginning." The filmmaking agent applies your notes and shows you a new version with a new fingerprint. Your newest note replaces anything earlier that disagrees with it, including the brief.
8. **After you approve, the filmmaking agent starts the release.** Corner confirms that it has the exact file you approved, puts it in `films/` with its record, and files the working material away. Corner sets scratch files aside without deleting or uploading anything. Posting the film is up to you.

The **fingerprint** is a 64-character code worked out from the file itself, called a SHA-256. If one byte of the movie changes, the code changes. When you approve a movie, you include the full code so the filmmaking agent knows exactly which version you mean.

## What to say

| You want to | Say something like |
|---|---|
| Get scripts | Write new Corner episodes with me, following /workspace/archive/python-corner/corner/WRITING.md. |
| Save an idea of your own | Add this to /workspace/archive/python-corner/corner/IDEAS.md: *your idea* |
| Plan a film | Let's plan Part 26. |
| Have it made | Make The Corner Part 26 from its brief. |
| Change it in a fresh chat | Continue Part 26 from `corner status 26 --resume --brief`. Make a new review copy and stop. *Your notes* |
| Approve it | I approve Part 26 for release, SHA-256 *the full code* |
| Look back at a batch | Audit The Corner Parts 26 to 28, following /workspace/archive/python-corner/corner/AUDITING.md. |
| Have a whole batch made alone | Produce The Corner Parts 54 to 58, following /workspace/archive/python-corner/corner/PRODUCING.md. |

`corner prompt plan 26` prints a ready-to-paste message for a new chat. `produce`, `iterate` and `release` work the same way. `corner prompt write` prints the one for a writing chat, with no number, and `corner prompt audit` the one for every film released since the last audit. The approval takes effect only when you send it in chat.

When a film is ready to watch, the filmmaking agent sends you a message like this one.

> **Part 26 is ready for you.** `/workspace/archive/python-corner/corner/episodes/part26/candidate.mp4`, 54.2 seconds
> SHA-256 *all 64 characters*
>
> **Changed:** Gus waits a little longer before "We live here now."
> **Please listen for:** the driver's last line at 0:41. I couldn't tell whether it's clear on a phone speaker.
> **Your choice:** send notes, or approve this exact SHA-256.

## Who decides what

**You decide** the episode number, the idea, and anything you choose to fix: a line, a joke, an outfit, a song, an ending. You can change your mind at any time.

**The planning agent suggests** options for the choices you leave open. **The filmmaking agent decides** how to handle those choices, including staging, camera, timing, readings, sound and editing. It may also rework lines you haven't fixed, and asks you before a substantial change of direction. The filmmaking agent tests the risky parts early and tells you where there's still doubt.

**Corner takes care of** these things automatically.

* Two episodes never share a number or overwrite each other's files.
* The review movie was made from the current script, voices, scene and sound.
* The picture has the right shape and format, the file plays from start to finish, and sound and picture line up.
* Every spoken line is there as a subtitle, in the exact words of the script.
* Loudness is within the range Corner uses, and figures don't pass through objects the filmmaking agent asked Corner to check.
* The released file is byte for byte the one you approved.
* A finished film is never overwritten.
* After an interruption, the filmmaking agent repeats the command and Corner carries on from where it stopped.

**Only you can approve** a movie for release. Say so in chat and include the movie's full SHA-256. Praise, silence, an earlier approval, passing checks and a message from an agent don't count. You can take an approval back until the film is in `films/`. You also decide whether to change the overall look of the series or delete old material.

## What nobody can promise

Corner's checks can't tell whether a film is funny, whether a performance feels right or whether a story makes sense. The filmmaking agent mostly judges movement from frames, which is weaker than watching it at normal speed. For sound, the filmmaking agent uses measurements, a transcription and advice from a model at OpenAI that can listen to what Corner made. You have the final say on what you see and hear.

## Several films at once

Each episode has its own folder, so different filmmaking agents can make different films at the same time. Films can be finished and released in any order. Every film stands alone, so none of them has to wait for the one before it.

## Which document to read

[MASTER.md](MASTER.md) is your own page. It says what you want above all else, the agents that write, plan and make films read it first, and it wins over every page below.

Read these in order. The first two are enough to follow everything that happens.

1. This page
2. [Making a good Corner film](FILMMAKING.md), what the filmmaking agent aims for and why
3. [Writing episodes](WRITING.md), how scripts are pitched and picked
4. [Planning an episode](PLAN_NEXT.md), how the interview works
5. [The rules](CONTRACT.md), the short list of things that must always hold
6. [Auditing a batch](AUDITING.md), how finished films are measured and what comes of it
7. [Producing a batch](PRODUCING.md), how a chat makes several episodes alone and learns from your video numbers
8. [Episode ideas](IDEAS.md), your own at the top and the ones from Instagram below

Here's what the agents read for each job, besides MASTER.md.

| Job | Read first | Open when needed |
|---|---|---|
| Writing agent | [WRITING.md](WRITING.md) and [IDEAS.md](IDEAS.md) | Story lines of earlier [films](films/) |
| Planning agent | Only [PLAN_NEXT.md](PLAN_NEXT.md) until the interview is over, with the exceptions listed there | [PROMPT_TEMPLATE.md](PROMPT_TEMPLATE.md), [FILMMAKING.md](FILMMAKING.md) |
| Filmmaking agent | The episode's brief, [CONTRACT.md](CONTRACT.md), [FILMMAKING.md](FILMMAKING.md) | [DIRECTING.md](DIRECTING.md) for commands, files and ready-made pieces, [the command guide](../tools/corner/README.md), [the scene checks](../../../tools/video_check.md) |
| Auditing agent | Only [AUDITING.md](AUDITING.md) | The draft report and film logs from `corner metrics --audit 26-28`, the last report in [benchmarks/](benchmarks/) |
| Producing agent | [PRODUCING.md](PRODUCING.md) and the brief it leads to | [WRITING.md](WRITING.md), [how the numbers are read](../tools/showrunner/README.md) |
| Repairs and shared code | [MAINTENANCE.md](MAINTENANCE.md) | [Release history](history/README.md), [benchmarks](benchmarks/BENCHMARKS.md) |

## Words you will meet

| Word | Meaning |
|---|---|
| Brief | The saved plan for one episode, in `episodes/partN/PROMPT.md` |
| Episode folder, or slot | `episodes/partN/`, where one film is made |
| Take | One recording of a line. "Reading" means the same |
| Early cut, or workprint | The whole film with sound, small and rough |
| Review movie, or candidate | The full-quality film waiting for your decision |
| Fingerprint, or SHA-256 | The code that identifies one exact file |
| Master | A film you approved, in `films/` |
| Review packet | A page Corner writes about one exact movie: what was measured, what changed and what is still open. It is `checks/review-packet.md` in the episode's folder |
| Card | A short record of a film: story, cast, clothes, ending, length and fingerprint |
| Stems | The separate layers of sound: speech, background, effects and music |
| Gate | The last automatic check Corner runs before the filmmaking agent asks you to approve the movie |
| Audit | A look back at a batch of released films: what they cost, what went wrong and what to improve next. It changes nothing |
| Hook | A small piece of code the filmmaking agent can add to an episode where the shared system leaves room for it |
| Tier 1 and Tier 2 | Names in older notes. Tier 1 is everything up to the review movie. Tier 2 is the release |

## Where things are

| Place | What is there |
|---|---|
| [films/](films/) | Finished films, each with its card and check record |
| `scripts/` | Scripts you have picked and numbered, as `partN.md`. The brief takes over once it is saved |
| `episodes/partN/` | A film being planned or made |
| `../../corner/partN/` | The working material of a released film, including its subtitles as a separate text file |
| [`../discard/`](../../../discard/README.md) | Scratch files and leftovers that could be deleted. Nothing empties it, so it waits for you to decide |
| [library/](library/) | Shared cast, cars, textures and saved voice recordings |
| [engine/](engine/) | The shared drawing, sound and checking code |
| [reference/](reference/) | The approved example of the series look |
| [history/](history/README.md) | Where older films, scripts and records are kept |
| [benchmarks/](benchmarks/BENCHMARKS.md) | Audits of finished batches and other measurements |
| `../ref/` | Other people's footage, for private study on this computer only |
