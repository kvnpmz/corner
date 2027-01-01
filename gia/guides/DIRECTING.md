# Directing

Start with [the order of work](#the-order-of-work) and [the film files](#files). Use [the rules](CONTRACT.md) for requirements, [filmmaking](FILMMAKING.md) for creative choices and [commands](Commands.md) for flags, exit codes and jobs.

Work in `/workspace/gia`. Type `./gia` where a guide says `gia`. Replace N with the episode number, ID with a name from the film and SHA with the movie’s full SHA-256.

Open just the chapter you need or run `./gia help directing` to list headings. Use `./gia help "Extra checks"` for one section or `./gia help carry a tray` for a subject. Add `--no-films` to search working guides, tools and house examples without earlier films or comparison reports.

| Chapter | Sections |
|---|---|
| <a id="script-and-voices"></a><a id="the-scene-file"></a>[Writing and timing the scene](Directing-Script.md) | [Script and voices](Directing-Script.md#script-and-voices) · [The scene file](Directing-Script.md#the-scene-file) |
| <a id="looks-hands-props-and-walks"></a><a id="movement"></a>[Staging the action](Directing-Movement.md) | [Looks, hands, props and walks](Directing-Movement.md#looks-hands-props-and-walks) · [Movement](Directing-Movement.md#movement) |
| <a id="drawing-the-scene"></a>[Sets, lighting and props](Directing-Set.md) | [Drawing the scene](Directing-Set.md#drawing-the-scene) |
| <a id="sound"></a>[Building the soundtrack](Directing-Sound.md) | [Sound](Directing-Sound.md#sound) |
| <a id="look-at-your-work"></a><a id="listen-to-it"></a><a id="the-films-card"></a>[Reviewing the cut](Directing-Review.md) | [Look at your work](Directing-Review.md#look-at-your-work) · [Listen to it](Directing-Review.md#listen-to-it) · [The film's card](Directing-Review.md#the-films-card) |
| <a id="extra-checks"></a>[Testing a performance](Directing-Checks.md) | [Extra checks](Directing-Checks.md#extra-checks) |
| <a id="ready-made-pieces"></a><a id="adding-a-character"></a><a id="places-to-copy-from"></a><a id="reference-clips"></a>[Cast, props and references](Directing-Cast.md) | [Ready-made pieces](Directing-Cast.md#ready-made-pieces) · [Adding a character](Directing-Cast.md#adding-a-character) · [Places to copy from](Directing-Cast.md#places-to-copy-from) · [Reference clips](Directing-Cast.md#reference-clips) |

For the tested **Late Bus** example, follow the seven sample files through [script and scene](Directing-Script.md#script-and-voices), [set](Directing-Set.md#drawing-the-scene), [sound](Directing-Sound.md#sound) and [card](Directing-Review.md#the-films-card).

## The order of work

Read your `films/N/brief.md`. Follow [MASTER.md](MASTER.md) and any later notes from the owner. Keep the settled choices and exact lines. Start with the hardest thing to prove. A few frames, readings of one word or a small clip may settle it.

1. Once a brief is ready, `./gia fork N` claims this film. On a return visit use `./gia status N --resume --brief`. Never choose a number yourself.
2. Write `script.md`, `voices.lua`, the cast under `actors` in `scene.lua` and any guest registrations in `checks.lua`. Keep dialogue in script order. Make the alternatives with `./gia build N voices`. This command measures each new take. Inspect `./gia direct N takes` and `./gia direct N take ID`. Set `pick` and `why`. Use `./gia direct N takes --timing` before `./gia build N approve`. You choose and lock the recordings. Only the owner approves a movie.
3. Finish the scene, movement, sets, props, sound and checks. Try `./gia direct N check` and `./gia build N prep`. Repeat freely. `./gia direct N rehearse 0,30,60` draws those frames. `./gia direct N rehearse ID --captions` picks frames with subtitles from the named shot. `./gia direct N preview ID` plays one shot or gesture in a short movie with sound.
4. Run `./gia prepare N`. It commits just the film’s inputs and compiled edit. Run `./gia build N workprint` for the whole early cut with sound. Watch it. Check the risky moments. Change what needs work, then look again. `./gia direct N eyes ID` rechecks a face after changing the light or framing.
5. Run `./gia prepare N --candidate`. It needs the checked early cut. It records your changes and makes the full review movie with every required check. Wait for `RESULT ok` with no `state=running`.
6. Read the packet. [Look](Directing-Review.md#look-at-your-work) and [listen](Directing-Review.md#listen-to-it) to the whole movie. Ask for the fresh viewing, deal with problems, keep notes under the exact heading for this version and finish [the card](Directing-Review.md#the-films-card). Run `./gia gate N --sha SHA`. Show the owner the result and stop as [the rules](CONTRACT.md#before-the-owner-sees-a-movie) require. Only after the owner explicitly approves this full SHA-256 in chat may you follow [the release steps](CONTRACT.md#release).

If a line changes, repeat the recordings, comparison and take lock. If a set, sound or movement changes, preview that moment. Then prepare the next candidate. Never repair an approved file in place.

**Waiting.** Give a build four minutes in the tool, 240000 ms if it takes milliseconds. If your tool yields, keep waiting on the same call. If GIA itself replies `RESULT running`, repeat the same command to rejoin. Voices and full cuts queue automatically. Use `--detach` to do other work. The take commands wait for voices. Use `./gia prepare N --candidate --until movie` to start watching while checks finish. Rejoin for the full result. `./gia stop N` cancels queued or active work.

**Results.** Exit 0 with `state=running` confirms only the requested stage or detachment. Otherwise 0 means success, 1 a failure, 2 a usage error, 3 a safeguard refusal, 4 an environment problem and 5 an expired wait with work still running. Follow `NEXT`. A `look:` line names frames worth inspecting. Try `--json` for details. `./gia explain "the message" --episode N` gives known repairs. `./gia status N --resume` includes the timeline. The shorter form gives the stage, fingerprint, fixed choices, references, changes, warnings, recent notes and next step.

## Files

The same folder, `films/N/`, holds your work from brief through release. Write plain UTF-8. Keep the code flat. Use `require("props")` for `props.lua` in this film, `require("house.drawing")` for a shared module. No imports from other films. Use one doc line beginning `---` immediately above a declaration for anything you need to explain. Do not add other code comments.

| File | Who supplies it and what goes there |
|---|---|
| `brief.md` | The planner saves the story, decisions, suggestions, references and risks with `gia prompt save N FILE --title "Late Bus"`. Read it before you start. |
| `script.md` | Write the screenplay and exact caption words. GIA keeps the writer’s earlier draft under `out/briefs` when you claim the film. |
| `voices.lua` | Choose speakers, readings, timing and takes. |
| `scene.lua` | List the cast, cameras, shots, props, cues and any movement you need to write yourself. |
| `set.lua` | Build the set, props, clothing and light. |
| `sound.lua` | Design the room sound, effects, treatment of the lines and score. |
| `checks.lua` | Register guests and any extra checks, reviews and choices such as an offscreen voice. |
| `card.md` | Complete the facts and the list of things worth reusing. |
| `notes.md` | Write what you saw, heard, repaired and could not judge, under GIA’s heading for that version. |

Extra Lua files and any paint shader sit beside these. Use `media/` only for this film’s own data. No executable files there. No links. Leave generated files in `out/` alone. GIA owns the contract, takes and decision records, JSON versions of the Lua tables, performance, shots, cameras, animation, mouths, directions, sound layers, previews, checks, movie, subtitles and fingerprints. If the installation record goes missing, `./gia fork N` can restore it. The program never needs you to edit a starter script.

| What you need | Where it is in this film |
|---|---|
| Shot, gesture or contact preview | `out/work/detail/` |
| Early cut | `out/work/early/night/workprint.mp4` |
| Review movie, fingerprint, subtitles | `out/candidate_N.mp4`, `out/candidate.sha256`, `out/candidate.srt` |
| Measurements, changes and remaining questions | `out/checks/review-packet.md` |
| What each round found | `./gia evidence N --history` |
| Earlier reviews | `out/versions/` |
| Comparison sheets and listening clips | `out/work/comparisons/` |

GIA delivers an approved copy into `masters/` without moving the film. Keep review evidence separate from trials. The gate can warn when a check folder grows large. Keep expendable scratch material out of evidence. If you run as root, leave your film with the owner before you stop. On this computer use `chown -R 1000:1000 films/N` for your film only.

**Look things up.** `./gia help directing` lists headings. `./gia help helpers` lists stage calls and choices, `./gia help hands` gives the module, `./gia help Hands.Touching` gives one function and callers. See [the shared map](../REPO_MAP.txt), or print it with this film’s own functions using `./gia workshop map N`. Searching is read-only.

**Lua.** Each film has its own Lua 5.4 state and each drawing worker has its own copy. It can read tables and functions from its folder and `house`. It cannot open files, ask the clock, load native code or use `os`, `io` or `debug`. Choose a seed with `rng(2601)`. Keep each frame independent. The engine does heavy work on whole meshes and sound buffers. Use `array{}` for an empty list and `{}` for an empty object. For names whose order matters, `ordered{"M",{}, "G",{}}` preserves that order and catches duplicate names. A Lua literal silently keeps the last of two identical keys. Lua lists start at 1. Frame numbers, samples and take picks start at 0.
