# GIA

GIA is the Goon Intelligence Agency. Marv and Gus are special agents. Each of their comedies tells one whole story in 50 to 60 seconds. You get a single upright movie with subtitles, ready to post.

You choose the idea and decide whether to release the film. You can ask for scripts, plan an episode together or supervise a batch. The filmmaking agent makes the movie here, watches it, fixes it and brings it back to you. GIA keeps the recordings, runs the checks and delivers the exact movie you approve. You handle posting.

**Start by watching [House Rules](masters/56-House-Rules.mp4).** Corner plays on the left, GIA on the right. GIA's sound plays first. Switch audio tracks to hear Corner. Try [Scheduling Conflicts](masters/31-Scheduling-Conflicts.mp4), [Wrong Bank](masters/47-Wrong-Bank.mp4) and [In Your Area](masters/53-In-Your-Area.mp4) too. These are comparisons. The original releases are still in place. [Read the findings](REPORT.md) or [see how much time and chat space each command takes](guides/Costs.md).

## Studio controls

| Task | Command |
|---|---|
| Check capacity and availability without starting | `./gia batch ten 67-76 --dry-run` |
| Check active work and the next action | `./gia status`, `./gia status N --resume`, `./gia batch status` |
| Locate the review playlist, released films and individual checks | `./gia batch open latest`, `./gia batch open N` |
| Inspect a candidate and its dependencies | `./gia review N --overview`, `./gia explain changes --episode N` |
| Find the approved library or a film's recorded versions | `./gia library`, `./gia library N --json` |
| Measure disk usage and preview eligible files | `./gia storage`, `./gia cleanup --preview` |
| Review batch performance | `./gia batch report 58-66` with the desired range |

Keep production supervised. Follow [Producing](guides/PRODUCING.md) to start a batch. [Storage and recovery](guides/MAINTENANCE.md#storage-and-recovery) covers retention, restoration and operational measurements.

## From idea to movie

1. **Pick a story.** Bring your own idea or ask a writing agent for three to five scripts. Choose the ones you like and give each an unused number. You can also go straight to planning.
2. **Plan it together.** The planning agent asks one short question at a time. You can fix a line, a song, an outfit or a whole ending. You can leave the rest open.
3. **Read your brief.** The agent writes down the story, your decisions, what the filmmaker may change, references and the hard parts to try first. It shows you those pages in chat. Correct anything you like. There's nothing to approve yet.
4. **Hand it to a fresh filmmaking chat.** The agent writes the script, tries readings, builds the set and moves the actors. It puts sound on a small version of the whole film, the **early cut**. It checks the cuts, timing and performances and makes repairs.
5. **Watch the review movie.** You get the full-size file, its length, its fingerprint and a short account of what changed and where to look or listen closely. The agent stops here. For more detail, open the review packet beside the film's checks.
6. **Send notes or approve.** “Let Gus stare at the pot a little longer” is enough. Your latest note wins even if the brief says otherwise. An edit means another movie, another check and another decision.
7. **Release only the movie you picked.** Say in chat that you approve it for release and include its full fingerprint. The agent delivers the file to `masters/`. All the working material stays in `films/N/`.

A **fingerprint** is the 64-character code beside the movie, labelled SHA-256. A change of one byte changes the code. Passing checks, praise, silence or approval of a previous cut never count. Only you can approve. You can withdraw approval up to delivery. You also decide whether to change the series look or delete anything.

## What to say

Start in `/workspace/gia`. Replace N with the number you picked. The numbers of the 56 earlier films are for history and comparisons here.

| You want to | Say something like |
|---|---|
| Write scripts | Write new GIA episodes with me, following /workspace/gia/guides/WRITING.md. |
| Save an idea | Add this to /workspace/gia/guides/IDEAS.md. *Your idea* |
| Plan one | Let's plan GIA Part N, following /workspace/gia/guides/PLAN_NEXT.md. |
| Make it | Make GIA Part N from its brief in films/N/brief.md. Show me the checked review movie and stop. |
| Revise it in a new chat | Continue GIA Part N from `./gia status N --resume --brief`. Make a new checked movie and stop. *Your notes* |
| Approve it | I approve GIA Part N for release, SHA-256 *all 64 characters*. |
| Start a whole batch | Produce GIA Parts *your range*, following /workspace/gia/guides/PRODUCING.md. |
| Look back | Audit GIA Parts 42 to 46, following /workspace/gia/guides/AUDITING.md. |

For a ready-to-paste message, use `./gia prompt write`, `./gia prompt plan N` or `./gia prompt produce N`. For a change, `./gia prompt iterate N --notes "More room for the pause"` brings in the current cut and the film's notes. `./gia prompt release N --sha SHA` checks the code and prints the wording. **Printing a message approves nothing.** Use `./gia prompt audit` after a batch, or `./gia prompt keep N` to try one improvement between films.

A handoff looks like this. Here the filename and time illustrate the format.

> Your movie is ready in `films/N/out/candidate.mp4`, 54.2 seconds.
>
> SHA-256 *the full code*
>
> Gus waits a little longer before “We live here now.” Please listen for the driver's last line at 0:41. I couldn't tell if it's clear on a phone speaker.
>
> Send notes or approve this exact version for release.

## What gets checked

* A film has its own number, folder, jobs and recordings. Different episodes can finish in any order. A job that stops can be resumed.
* The script, set, movement, voices and sound for a review have to be current. GIA checks the movie from the first frame to the last for size, running time, loudness and sync. It checks the subtitles against the script and tests the contacts named by the filmmaker.
* The local listener checks words and their timing. It tries doubtful lines again with silence around them. A transcript can be wrong. For a normal production the agent can ask an outside listener about GIA's own sound and a fresh viewer about bodies and clothes. [The rules](guides/CONTRACT.md) say exactly what may leave the computer.
* The **gate** checks that the movie, measurements, notes and card all belong together. The release keeps every byte of the approved movie. A finished film stays put.

A sheet of pictures can hide an awkward movement. A microphone measurement can't say whether a line works on your phone. The agent tells you what it saw, what it could hear and where it's unsure. You decide whether the joke lands.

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
| Produce a batch | [Producing](guides/PRODUCING.md) and the brief it leads to | [How batches work](guides/Batches.md), [desktop readings](guides/Desktop.md) |
| Audit a batch | [Auditing](guides/AUDITING.md) | Draft and records from `./gia metrics --audit 42-46` |
| Repair shared tools | [Maintenance](guides/MAINTENANCE.md) | [Earlier releases](guides/history/README.md), [shared map](REPO_MAP.txt), [build record](PROGRESS.md) |

## Where things are

* `films/N/` holds the brief, script, the filmmaker's notes and a **card**, a short record of the story, cast, ending and exact movie. The Lua files say how to voice, shoot, mix and check it. A **take** is one reading of one line.
* `films/N/out/` holds generated work. Look for `work/early/night/workprint.mp4`, `candidate.mp4` and `checks/review-packet.md`. The packet says what's been checked and what still needs your judgment.
* `masters/partN.mp4` is a released movie. Side-by-side comparisons have titles in their filenames. `library/` holds shared cast, cars, textures, music and new recordings.
* **Production Marv (Part 66)** starts with `library/cast/marv.npz`. Use the assembled ensemble character for likeness work. The [early SH2 model](guides/MAINTENANCE.md#cast-assets) is for historical playback only.
* `./gia index film 56` finds the earlier release. `./gia index frames 56 0,276,1543` shows pictures from it. Add `--local` for a released GIA movie. Use `./gia direct 56 rehearse 0,39,ride` to draw from the GIA translation here. `./gia index refill` rebuilds search and the private tables of video numbers from the files.
* `realkevbase_analytics/learning/DAILY_BRIEF.md` gives the short version of the results. `LEARNINGS.md` in that folder has the evidence. Keep the whole folder private.

## Set up another working copy on this computer

This folder is built. In a clean local checkout, run `./gia bootstrap`, `./gia doctor` and `./gia test`. The build uses .NET 10, Zig 0.17.0, NuGet, the graphics and movie tools and local copies of the original assets. The doctor makes a one-second test movie. The tests include the 171 original scenarios about software. The other 46 stay as reading. The [extended comparison](guides/MAINTENANCE.md#before-you-change-anything-shared) requires a separate private backup of the answer key.

Type `./gia help` to get started. [gia.toml](gia.toml) holds the series name, paths and the choice of listener. Nano uses the graphics chip. On a machine without Vulkan, choose `cpu` explicitly. `./gia publish-numbers` makes just the desktop package in `.exports/gia-numbers-linux-x64.tar.gz`. Keep the archive here. [The plan](PLAN.md) and [the assignment](TASK.md) describe the experiment.

## What still runs outside GIA

The small command launcher and desktop packager are shell scripts. The five files that still use Python or JavaScript have to run inside their host programs. Blender reads the poses with `scripts/import_poses.py`. Firefox uses `scripts/calendar.js`, `scripts/instagram.js`, `scripts/panels.js` and `scripts/tiktok.js` to read the signed-in pages. The comparison scripts under `.golden` are test equipment. The studio works without them.

Pocket TTS and Phonon still speak. FFmpeg still encodes. The optional external reviews and batch chats use the existing clients. GIA reads the earlier recordings from the original library and puts new takes in this copy. Back up the library, masters and private numbers separately. Those large or personal files stay out of Git.

`./gia build N voices` runs one audition at a time with up to three Pocket TTS workers on a hardware Vulkan GPU. Marv uses the approved `marv` voice and Gus uses `javert`. Jean is retired. `./gia doctor` identifies the GPU. `pocket.workers` in `gia.toml` sets the worker count. See [Pocket TTS setup](../tools/pocket-tts/README.md#gia-auditions-on-vulkan) for the model and Vulkan worker build.

## Which workshop files stayed behind

I checked all 36 Python files in the old kit. The engine still needs the first one’s work. The other 35 are earlier experiments, measurements and asset builders. No current guide asks a filmmaker to run them. They remain in place for reference.

| Use | Files under kit | Purpose |
|---|---|---|
| Shared | `glb.py` | Read binary glTF and its data arrays, write textures, materials, meshes and the file. GIA uses app/Model/Glb.cs and GlbWriter.cs. |
| Study | `_accept.py`, `_r3.py` | Check the old street scene against geometric targets and measure distant buildings against the sky. |
| Study | `_detect.py`, `_detect2.py`, `_horizon.py` | Try out subject and horizon detectors, diagnose rejected regions and test horizon measures at different aspect ratios. |
| Study | `_diag.py`, `_diag2.py` | Find inconsistent GLB vertex counts and explain failed sky and subject tests on old masters. |
| Study | `_skyref.py`, `_skysteps.py`, `_tilesheet.py` | Sample the reference sky, test brightness steps and inspect texture seams in a sheet. |
| Study | `cast.py`, `cast_rig.py`, `animate.py` | Build early parametric figures and atlases, measure that skeleton and compose its walk and seat clips. |
| Study | `cast_export.py`, `cast_export_local.py` | Export the older animated cast and an alternate version with different arm keys. |
| Study | `head_mh.py`, `head_paint.py`, `preview.py` | Shape a MakeHuman head, paint that layout and inspect faces in the old software renderer. |
| Study | `bake_hand.py`, `cast_sh2_manifest.py` | Blender utilities for the Part 4 dial insert and a clip measurement sheet for the SH2 cast. Neither is part of today’s Blender pose check. |
| Study | `car_audit.py`, `coupe_landmarks.py`, `glbmesh.py` | Inspect an old car shell, compare its silhouette and recover welded triangles for those tests. The current coupe comes ready-made. |
| Study | `seat_fit.py`, `seat_margin.py` | Fit a rider to the old cabin, then study headroom with the silhouette model. |
| Study | `composition.py`, `palette.py`, `measure.py` | Measure subject height and regional colour against early reference pictures for their acceptance table. |
| Study | `gate.py`, `repro_check.py` | Apply the old 900-frame picture checks and compare two runs of its build script. |
| Study | `street.py`, `textures.py`, `uvbake.py` | Construct an early crossroads, paint its tiles and project textures onto sculta meshes. |
| Study | `texel_tex.py`, `texel_uv.py` | Generate the blocky Part 4 tiles and prepare a mesh for tiling in the earlier renderer. |
