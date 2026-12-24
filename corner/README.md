# The Corner

The Corner is a series of comic shorts about two men, Marv and Gus. Each film tells one complete story in 50 to 60 seconds and ends up as a single upright video with subtitles, ready to upload.

You choose the idea and approve the finished movie. AI agents plan, voice, animate, mix and check it on this computer. A program called `corner` does the repeatable parts: rendering, checking, keeping records and releasing.

This page explains how a film gets made, who decides what, and which document to open next.

## From idea to upload

1. **You ask for an episode.** You pick the number, for example "Let's plan Part 26."
2. **You get a short interview.** One easy question at a time, only about creative choices.
3. **The brief is saved.** It records what you fixed, what is open and what still needs testing. The planner shows you the creative part in chat. If something is wrong, just say so. There is nothing to approve yet.
4. **An agent makes the film**, usually in a new chat. It writes the script, tries several readings of each line, builds the scenes and gets to an **early cut**: the whole film with sound, small and rough. It watches that, fixes what is wrong, and then makes the **review movie** at full quality.
5. **You watch the review movie.** The agent gives you the file, its running time, its fingerprint, what changed and what it could not judge. Then it stops and waits. A page called the **review packet** lists what the software measured, if you want to look.
6. **You send notes, or you approve.** Notes can be as plain as "Marv is shaking a lot at the beginning." They lead to a new version with a new fingerprint. Your newest note replaces anything earlier that disagrees with it, including the brief.
7. **The film is released.** The software confirms that it has the exact file you approved, puts it in `films/` with its record, and files the working material away. Scratch files are set aside, and nothing is deleted. Nothing is uploaded either. Posting it is up to you.

The **fingerprint** is a 64-character code worked out from the file itself, called a SHA-256. If one byte of the movie changes, the code changes. That is why approval names it: it leaves no doubt about which version you meant.

## What to say

| You want to | Say something like |
|---|---|
| Plan a film | Let's plan Part 26. |
| Have it made | Make The Corner Part 26 from its brief. |
| Change it | Continue Part 26 with these notes. *Your notes* |
| Approve it | I approve Part 26 for release, SHA-256 *the full code* |

`corner prompt plan 26` prints a ready-to-paste message for a new chat. `produce`, `iterate` and `release` work the same way.

When a film is ready to watch, you get a message like this one.

> **Part 26 is ready for you.** `/workspace/corner/episodes/part26/candidate.mp4`, 54.2 seconds
> SHA-256 *all 64 characters*
>
> **Changed:** Gus waits a little longer before "We live here now."
> **Please listen for:** the driver's last line at 0:41. I couldn't tell whether it's clear on a phone speaker.
> **Your choice:** send notes, or approve this exact SHA-256.

## Who decides what

**You decide** the episode number, the idea, and anything you choose to fix: a line, a joke, an outfit, a song, an ending. You can change your mind at any time.

**The agents decide** everything you left open: staging, camera, timing, readings, sound and editing. They are expected to use judgement, test the risky parts early and tell you what they are unsure about.

**The software takes care of** these things, so nobody has to remember them:

* Two episodes never share a number or overwrite each other's files.
* The review movie was made from the current script, voices, scene and sound.
* The picture has the right shape and format, the file plays from start to finish, and sound and picture line up.
* Every spoken line is there as a subtitle, in the exact words of the script.
* Loudness is within the range Corner uses, and figures don't pass through things the agent told it to watch.
* The released file is byte for byte the one you approved.
* A finished film is never overwritten.
* After an interruption, the work carries on from where it stopped.

**Only you can approve** a movie for release. Praise, silence, an earlier approval, passing checks and a message from another agent don't count. You can take an approval back until the film is in `films/`. You would also be asked before the overall look of the series changes or any old material is deleted.

## What nobody can promise

Checks can't tell whether a film is funny, whether a performance feels right or whether a story makes sense. Agents mostly judge movement from frames, which is weaker than watching it at normal speed. They judge sound from measurements, a transcription and a model at OpenAI that can listen to what Corner made. That is useful advice and still not your ears. The last look and listen is yours.

## Several films at once

Each episode has its own folder, so different agents can make different films at the same time. They can be finished and released in any order. Every film stands alone, so none of them has to wait for the one before it.

## Which document to read

If you are the owner, read these in order. The first two are enough to follow everything that happens.

1. This page
2. [Making a good Corner film](FILMMAKING.md), what the agents aim for and why
3. [Planning an episode](PLAN_NEXT.md), how the interview works
4. [The rules](CONTRACT.md), the short list of things that must always hold

Agents read what their job needs.

| Job | Read first | Open when needed |
|---|---|---|
| Planning | [PLAN_NEXT.md](PLAN_NEXT.md) and nothing else until the interview is over | [PROMPT_TEMPLATE.md](PROMPT_TEMPLATE.md), [FILMMAKING.md](FILMMAKING.md) |
| Making a film | The episode's brief, [CONTRACT.md](CONTRACT.md), [FILMMAKING.md](FILMMAKING.md) | [DIRECTING.md](DIRECTING.md) for commands, files and ready-made pieces, [the command guide](../tools/corner/README.md), [the scene checks](../tools/video_check.md) |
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
| Gate | The last automatic check before you are asked to approve |
| Hook | A small piece of code an episode can add where the shared system leaves room for it |
| Tier 1 and Tier 2 | Names in older notes. Tier 1 is everything up to the review movie. Tier 2 is the release |

## Where things are

| Place | What is there |
|---|---|
| [films/](films/) | Finished films, each with its card and check record |
| `episodes/partN/` | A film being planned or made |
| `../archive/corner/partN/` | The working material of a released film, including its subtitles as a separate text file |
| [`../discard/`](../discard/README.md) | Scratch files and leftovers that could be deleted. Nothing empties it, so it waits for you to decide |
| [library/](library/) | Shared cast, cars, textures and saved voice recordings |
| [engine/](engine/) | The shared drawing, sound and checking code |
| [reference/](reference/) | The approved example of the series look |
| [history/](history/README.md) | Where older films, scripts and records are kept |
| `../ref/` | Other people's footage, for private study on this computer only |
