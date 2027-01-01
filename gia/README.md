# GIA

Marv and Gus are special agents in the Goon Intelligence Agency. Each comedy tells a complete story in 50 to 60 seconds. You choose the story, review the subtitled vertical movie and decide whether to release it. You handle posting.

**[Open the latest review playlist](PLAYLISTS.md)** · [Find a released film](guides/history/README.md) · [Read the owner’s rules](guides/MASTER.md)

## Studio controls

Work in `/workspace/gia`. Use the episode number for N, ten unused numbers for PARTS and the batch name for NAME. A dry run checks availability without reserving them.

| Task | Command |
|---|---|
| Check capacity and availability without starting | `./gia batch ten PARTS --dry-run` |
| Check active work and the next action | `./gia status`, `./gia status N --resume`, `./gia batch status` |
| Locate the review playlist, released films and individual checks | `./gia batch open latest`, `./gia batch open N` |
| Inspect a candidate and its dependencies | `./gia review N --overview`, `./gia explain changes --episode N` |
| Find the approved library or a film's recorded versions | `./gia library`, `./gia library N --json` |
| Measure disk usage and preview eligible files | `./gia storage`, `./gia cleanup --preview` |
| Review batch performance | `./gia batch report NAME` |

For ten films, follow [Producing](guides/PRODUCING.md). For retention and restoration, see [Storage and recovery](guides/MAINTENANCE.md#storage-and-recovery).

## From idea to movie

1. **Choose a story.** Bring an idea or ask for five scripts. Give each selection an unused episode number. Plan one film together or ask for a [batch](guides/PRODUCING.md).
2. **Make a brief.** The planner asks one question at a time and records the story, fixed choices, suggestions, references and risks. Correct anything you like. A fresh filmmaking chat takes it from there.
3. **Watch the review cut.** The filmmaker rehearses, builds an early cut with sound, then checks the full movie. You get its path, length, SHA-256 fingerprint, changes and anything the filmmaker couldn’t judge.
4. **Send notes or approve.** Notes lead to a new cut and another review. To release a cut, explicitly approve its full 64-character SHA-256 in chat. Approval applies only to those exact bytes. You can withdraw it before delivery. [Approval and release](guides/CONTRACT.md#approval)

## What to say

| You want to | Say something like |
|---|---|
| Write scripts | Write new GIA episodes with me, following /workspace/gia/guides/WRITING.md. |
| Save an idea | Add this to /workspace/gia/guides/IDEAS.md. *Your idea* |
| Plan one | Let's plan GIA Part N, following /workspace/gia/guides/PLAN_NEXT.md. |
| Make it | Make GIA Part N from its brief in films/N/brief.md. Show me the checked review movie and stop. |
| Revise it in a new chat | Continue GIA Part N from `./gia status N --resume --brief`. Make a new checked movie and stop. *Your notes* |
| Approve it | I approve GIA Part N for release, SHA-256 *all 64 characters*. |
| Start a whole batch | Produce GIA Parts *ten unused numbers*, following /workspace/gia/guides/PRODUCING.md. |
| Look back | Audit GIA Parts 42 to 46, following /workspace/gia/guides/AUDITING.md. |

For a ready-to-paste message, use `./gia batch prompt` for the next ten films, or `./gia prompt write`, `./gia prompt plan N` and `./gia prompt produce N` for a single one. For a change, `./gia prompt iterate N --notes "More room for the pause"` brings in the current cut and the film's notes. `./gia prompt release N --sha SHA` checks the code and prints the wording. **Printing a message approves nothing.** Use `./gia prompt audit` after a batch, or `./gia prompt keep N` to try one improvement between films.

## What gets checked

GIA checks that the inputs are current and measures running time, picture size, loudness, sync, subtitles and the contacts the filmmaker specified. The filmmaker watches and listens, records limits and repairs, and runs the gate against the full fingerprint. [The rules](guides/CONTRACT.md) cover review, outside services and approval.

## Your video numbers

Run `./gia numbers` on your Linux PC or let the scheduled job collect at 08:00 Chicago time. The background collector uses Firefox, geckodriver and a temporary copy of your signed-in profile. [Host setup and offline reports](guides/Desktop.md).

To read past results without opening Firefox, use `./gia numbers history` or `./gia numbers report`. A batch can learn from these readings. Use `./gia batch status` to see where it stands, `./gia batch film 37` to read about one film and `./gia batch ask "goon_first <= 5"` for a comparison. Results can suggest a change. They can't change your rules.

## Which document to read

Start with [your own short list](guides/MASTER.md). It wins over every other guide. Then [Making a good GIA film](guides/FILMMAKING.md) explains what the agent aims for and [the rules](guides/CONTRACT.md) tell you what to expect.

| Job | Read first | Use when needed |
|---|---|---|
| Write | [Writing episodes](guides/WRITING.md) | [Ideas](guides/IDEAS.md), `./gia index find fern` |
| Plan | [Planning an episode](guides/PLAN_NEXT.md) and just the pages it names | [Brief](guides/Brief.md) after the questions |
| Make a film | Its brief, [the rules](guides/CONTRACT.md), [filmmaking](guides/FILMMAKING.md) | [Directing and a worked example](guides/DIRECTING.md), [commands](guides/Commands.md), [scene checks](guides/Scenes.md) |
| Produce a batch | [Ten films](guides/PRODUCING.md#ten-films) | [How batches work](guides/Batches.md), [one film in a batch](guides/Story.md), [desktop readings](guides/Desktop.md) |
| Audit a batch | [Auditing](guides/AUDITING.md) | Draft and records from `./gia metrics --audit 42-46` |
| Repair shared tools | [Maintenance](guides/MAINTENANCE.md) | [Earlier releases](guides/history/README.md), [shared map](REPO_MAP.txt) |

## Where things are

* `films/N/` holds the brief, script, the filmmaker's notes and a **card**, a short record of the story, cast, ending and exact movie. The Lua files say how to voice, shoot, mix and check it. A **take** is one reading of one line.
* `films/N/out/` holds generated work. Look for `work/early/night/workprint.mp4`, `candidate_N.mp4` and `checks/review-packet.md`. The packet says what's been checked and what still needs your judgment.
* `to-post/partN.mp4` is a copy of a released movie for you to upload. Delete it once it’s posted. GIA won’t put it back.
* `masters/partN.mp4` is a released movie. Side-by-side comparisons have titles in their filenames. `library/` holds shared cast, cars, textures, music and new recordings.
* **Production Marv (Part 66)** starts with `library/cast/marv.npz`. Use the assembled ensemble character for likeness work. The [early SH2 model](guides/MAINTENANCE.md#cast-assets) is for historical playback only.
* `./gia index film 56` finds the earlier release. `./gia index frames 56 0,276,1543` shows pictures from it. Add `--local` for a released GIA movie. Use `./gia direct 56 rehearse 0,39,ride` to draw from the GIA translation here. `./gia index refill` rebuilds search and the private tables of video numbers from the files.
* `realkevbase_analytics/learning/DAILY_BRIEF.md` gives the short version of the results. `LEARNINGS.md` in that folder has the evidence. Keep the whole folder private.

## Set up another working copy on this computer

This folder is built. In a clean local checkout, run `./gia bootstrap`, `./gia doctor` and `./gia test`. The build uses .NET 10, Zig 0.17.0, NuGet, the graphics and movie tools and local copies of the original assets. The doctor makes a one-second test movie. The tests include the 171 original scenarios about software. The other 46 stay as reading. The [extended comparison](guides/MAINTENANCE.md#before-you-change-anything-shared) requires a separate private backup of the answer key.

Type `./gia help` to get started. [gia.toml](gia.toml) holds the series name, paths and the choice of listener. Nano uses the graphics chip. On a machine without Vulkan, choose `cpu` explicitly. `./gia publish-numbers` makes just the desktop package in `.exports/gia-numbers-linux-x64.tar.gz`. Keep the archive here.

## What still runs outside GIA

The small command launcher and desktop packager are shell scripts. The five files that still use Python or JavaScript have to run inside their host programs. Blender reads the poses with `scripts/import_poses.py`. Firefox uses `scripts/calendar.js`, `scripts/instagram.js`, `scripts/panels.js` and `scripts/tiktok.js` to read the signed-in pages. The optional comparison scripts require a private backup of `.golden`.

Pocket TTS and Phonon still speak. FFmpeg still encodes. The optional external reviews and batch chats use the existing clients. GIA reads the earlier recordings from the original library and puts new takes in this copy. Back up the library, masters and private numbers separately. Those large or personal files stay out of Git.

`./gia build N voices` runs one audition at a time with up to three Pocket TTS workers on a hardware Vulkan GPU. Marv uses the approved `marv` voice and Gus uses `javert`. Jean is retired. `./gia doctor` identifies the GPU. `pocket.workers` in `gia.toml` sets the worker count. For the model and worker build, see “GIA auditions on Vulkan” in `/workspace/tools/pocket-tts/README.md`.
