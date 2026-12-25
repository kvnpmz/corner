# Directing

In this reference, "you" means the filmmaking agent. It covers the Corner commands you run, the files you write and the pieces you can reuse. Read [the order of work](#the-order-of-work) first, then look things up as you need them. `corner help` with any words searches these guides, the shared engine and earlier films. [The rules](CONTRACT.md) say what must be true of every film, and [Making a good Corner film](FILMMAKING.md) is about making it good.

N stands for the episode number the owner chose. Run every command from the project folder, with the workspace tools first on your path.

```sh
cd /workspace/corner
export PATH=/workspace/venv/bin:$PATH
```

* **Making the film:** [the order of work](#the-order-of-work) · [files](#files) · [script and voices](#script-and-voices) · [the scene file](#the-scene-file) · [movement](#movement) · [drawing the scene](#drawing-the-scene) · [sound](#sound)
* **Checking it:** [look at your work](#look-at-your-work) · [listen to it](#listen-to-it) · [extra checks](#extra-checks) · [the film's card](#the-films-card)
* **Not starting from nothing:** [ready-made pieces](#ready-made-pieces) · [adding a character](#adding-a-character) · [places to copy from](#places-to-copy-from) · [reference clips](#reference-clips)

## The order of work

```sh
corner fork N                   # claim the episode and install its starter files

# Write SCRIPT.md, the voices in voices.json and the cast in cues.json.
corner build N voices           # record every reading of every line
corner direct N takes           # compare them, then set "pick" and "why" in voices.json
corner build N approve          # lock the takes you picked

# Write the scene, the set, the movement and the sound.
corner build N prep             # put it all together, as often as you like
corner direct N preview ID      # one shot or gesture as a small movie with sound

corner prepare N                # commit your sources and put it all together
corner build N workprint        # the early cut: the whole film, small, with sound
# Watch it, fix what's wrong and go round again.

corner prepare N --candidate    # the review movie, with every check
corner gate N --sha SHA         # is it ready for the owner?
```

This is the usual order, not a one-way street. Test a risky moment before the script is finished if that's the question that matters. You choose the voice takes. `build N approve` locks only those takes. Only the owner can approve the movie for release.

After a change to a line, record and lock it again with `voices`, `takes` and `approve`. After a change to the scene, set or sound, preview the shot you touched. Then use `corner prepare N --candidate` for the next review movie. This command commits only your episode's own files and needs an early cut to exist first. Between Corner's automatic checks and `gate`, review the movie yourself, record your findings and finish the card as described in [the rules](CONTRACT.md#before-the-owner-sees-a-movie). After `gate` passes, show the owner the movie and stop. Follow [the release steps](CONTRACT.md#release) only after the owner explicitly approves that movie in chat, naming its full SHA-256.

**Long jobs.** One wait is enough. The command says when each stage begins and how long the rest should take, and it returns as soon as the job is over or after four minutes. So give your own tool the longest wait it has, and don't add a timer, a `sleep` or a look at the log. Nobody needs an update while nothing has changed. If a wait ends early, the job carries on, and exactly the same command joins it again. With `--until movie`, the wait ends when the new movie is written, and you can look at it while it's being checked. If you see a mistake, `corner stop N` ends the job so you can fix it right away.

**Results.** The last line always starts with `RESULT` and says `ok`, `fail`, `refused` or `error`. The `NEXT` line above it names the next step. If a failure happened on certain frames, its `look:` line is the command that shows them. Exit code 0 is fine, 1 means something you built or checked failed, 2 means the command was mistyped, 3 means a safeguard refused and 4 means something is missing on this computer. `corner help COMMAND` shows examples, and `--json` gives the full details of any command.

**Losing your place.** `corner status N` says where the episode stands, what comes next and whether that is up to you or the owner. After an interruption or a shortened conversation, run `corner status N --resume` and go on from there. It prints the brief's Fixed list, the locked lines and shots with their frames, the files you changed since the last cut, open warnings and your latest notes, so you don't have to read the brief or the guides again.

## Files

Everything lives in `episodes/partN/`.

| You write | What goes in it |
|---|---|
| `SCRIPT.md` | the screenplay, with one line for each spoken cue |
| `voices.json` | voices, readings to try, timing and your picks |
| `cues.json` | the cast, cameras, shots and gestures |
| `blocking.py` | walking, breath and other continuous movement, and cameras that need code |
| `staging.py` | the set, light, costumes and props, and how they're drawn |
| `mix.py` | music, effects and room sound |
| `craft.py`, `preflight.py`, `test_*.py` | optional [extra checks](#extra-checks), and settings for things you do on purpose |
| `characters/` | optional [new characters](#adding-a-character) |
| `media/`, `assets.json` | optional files only this film uses, and shared vehicles it borrows |
| `EPISODE.md` | [the film's card](#the-films-card) |
| `checks/review-notes.txt` | what you saw and heard in each review movie, under the heading Corner adds for it |

You may also add extra reviews to `release.toml`, declare reusable tests in `verify-inputs.toml` and change `proof.py`, a small contact-sheet tool.

Everything else in the folder is generated, so leave it alone. A changed starter file is refused, and the rest is overwritten. That means `contract.toml`, `run`, `build.sh`, `board.py`, `play.py`, `prepare.py`, `readings.py`, `roster.py`, `storage.py`, `table_render.py`, `approved.json`, `take-decisions.json`, the compiled scene (`performance.json`, `shots.json`, `cameras.json`, `animation.json`, `articulation.json`, `direction.json`, `prepared.json`), `candidate.mp4`, `candidate.sha256`, `candidate.srt` and most of `audio/`, `checks/` and `work/`. If one of the starter files goes missing, `corner fork N` puts it back. If you changed one by mistake, move it out of the folder first.

If your session runs as root, files you write belong to root until the next Corner job finishes and transfers them to the owner's account. Before you stop, run `chown -R 1000:1000 episodes/partN`, so the owner can change everything in the folder.

| To find | Look in |
|---|---|
| previews of a shot or gesture | `work/detail/` |
| the early cut | `work/early/night/workprint.mp4` |
| the review movie and its SHA-256 | `candidate.mp4` and `candidate.sha256` |
| what was measured on it, what changed and what is still open | the review packet, `checks/review-packet.md` |
| what every round of checks found | `corner evidence N --history` |
| every earlier review movie | `versions/`, named by SHA-256 |
| comparison sheets and listening clips | `work/comparisons/` |

At release, Corner moves the folder to the archive and sets the scratch files aside in `discard/corner/partN/`. These include everything in `work/`, the posed models in `checks/poses/`, Python's caches and extra copies of the finished movie. If something in `work/` is worth keeping, such as the first early cut, copy it into `checks/` before the release. If a folder in `checks/` is over 50 MB, `gate` says so. Move trials nobody needs later to `work/`.

**Looking something up.** `corner help` answers in one step what you would otherwise search files for.

| To find | Run |
|---|---|
| what exists for something, in the guides, the engine and earlier films | `corner help carry a tray` |
| everything a shared module offers, a line each | `corner help hands` |
| one function, with films that call it | `corner help hands.touching` |
| one section of a guide | `corner help "Extra checks"` |

`REPO_MAP.txt` in the project folder lists the names of all shared functions. `python3 -B repo_map.py N` adds your own film's functions with their line numbers.

## Script and voices

Write `SCRIPT.md` as a screenplay in any form you like. Each spoken cue gets a line of its own, with the speaker, a short name for the line and the exact words.

```markdown
**M / minutes** It said four minutes.
**G / adopted** We live here now.
**D / moved** Stop's moved, gentlemen.
```

`M` is Marv and `G` is Gus. `C` (Claire) and `F` (Nell) are ready to use from earlier films. Anyone else needs [an entry of their own](#adding-a-character), even if they're only heard, like the driver `D` here. The words after the second `**` become the subtitle, so they must be exactly what the audience hears.

The examples from here to [Sound](#sound), with the `craft.py` lines under [Adding a character](#adding-a-character), are one film. Together they run as written. The long wait for Gus's reply is the joke. If you use this as a starting point, give the men something to do while they wait.

`voices.json` says how each line should be spoken.

```json
{
  "voices": {"D": "Delia"},
  "lines": {
    "minutes": {
      "at": 20,
      "direction": "Hurt, as if the sign had lied to him personally",
      "reads": ["It said four minutes.", "It said... four minutes.", "It said four minutes!"],
      "pick": 1,
      "why": "The pause after said makes the number sound like evidence"
    },
    "adopted": {"at": 1410, "direction": "Calm, already at home", "pick": 0, "why": "No drop at the end"},
    "moved": {"gap": 20, "direction": "Flat, through a bus speaker", "pick": 0, "why": "Sounds bored"}
  }
}
```

* **`voices`** gives a Phonon voice to everyone in the cast except Marv and Gus, whose voices are fixed. `/workspace/tools/phonon/say --list` describes all of them.
* **`reads`** are the wordings to try, at least two. Spelling and punctuation steer the delivery, and the subtitle still shows the script. Leave `reads` out to get two takes of the line as written. A read can also be an object with `delivery` (the wording), `tag` (a new tag makes a fresh take), `voice` (another Phonon voice) or `repair`.
* **Timing** is one of `gap` (frames after the previous line ends), `at` (an exact frame) or `sample` (an exact sound sample). Lines may only overlap if the later one says `"overlap": true`, and never for the same speaker.
* **`pick`** counts from zero, and `why` is your reason.

`corner direct N takes` lists length, pitch, loudness and what the transcriber heard. An asterisk means it heard different words. `corner direct N take ID` shows one line in detail. The clips are in `checks/night/`, with a fifth of a second of silence added at each end.

**Repairing a take.** If a good take has one bad spot, name a `repair` in the read and write `repair(id, name, raw)` in `craft.py`. It receives the recording as 48 kHz mono samples and returns a new array. Give the repair a new name whenever you change what it does. Part 25's `song.py` tunes a spoken take into a sung line this way.

**Trying a line quickly**, without an episode:

```sh
/workspace/tools/pocket-tts/say jean "It said four minutes." /tmp/line.wav
/workspace/tools/phonon/say Delia "Everybody off." /tmp/driver.wav
/workspace/tools/parakeet/hear /tmp/line.wav
```

A film without speech sets `"silent": true` with empty `lines`. It still needs `voices` and `approve` once.

## The scene file

`cues.json` holds the cast, the cameras, the cuts and the gestures. Frames start at 0 and there are 30 a second. An end is the first frame that no longer belongs: a shot from 0 to 60 shows frames 0 to 59, and frame 60 is already the next shot.

```json
{
  "version": 1,
  "title": "Late Bus",
  "end": "line.moved.end+45",
  "actors": {"M": {}, "G": {"tempo": 0.9}, "D": {}},
  "cameras": {
    "bench": [0, 1.2, 3.7, 0, 0.9, 0, 34],
    "gus": {"from": [0.5, 1.3, 1.6, 0.35, 1.15, 0, 30],
            "to": [0.4, 1.3, 1.3, 0.35, 1.15, 0, 30], "curve": "ease"}
  },
  "shots": [
    {"id": "wait", "at": 0, "visible": ["M", "G"], "camera": "bench", "set": "stop"},
    {"id": "reply", "at": "line.minutes.end-4", "visible": ["G"], "camera": "gus", "set": "stop"},
    {"id": "home", "at": "line.adopted.start-8", "visible": ["M", "G"], "camera": "bench", "set": "stop"}
  ],
  "actions": [
    ["look", "M", "turn", "line.minutes.start-6", {"values": {"yaw": -25}, "eyes": [-12, 0], "hold": 20}],
    ["nearly", "G", "almost", "shot.reply.start+16"],
    ["swallow", "G", "blink", "cue.nearly.peak+12"],
    ["slump", "M", "settle", "line.adopted.end+14", {"values": {"bx": 6}}],
    ["twice", "G", "phrase", "shot.home.start+20",
      {"channels": "pitch", "keys": [[-8, 0], [0, 6], [5, 0], [10, 4], [18, 0]]}]
  ]
}
```

**Time.** A time is a frame number or a place in the film, such as `line.minutes.end-4`. You can point at the `start` or `end` of a line, a shot or a cue, and at the `peak` of a cue, plus or minus some frames. Tie a cut to a word this way and it follows the word when a take changes length.

The film's `end` gives its total frame count. Run `corner direct N check` after changing a take or a cut to check the [running time](CONTRACT.md#the-film).

**Actors.** Everyone who speaks or appears is listed, even if they're only heard. `tempo` speeds up or slows down all of an actor's gestures, `strength` scales them and `rest` sets a pose they keep, such as `{"rest": {"yaw": -8}}`.

**Cameras.** A camera is seven numbers: where it stands (x, y, z), what it looks at (x, y, z) and its vertical angle of view in degrees. A smaller angle is a longer lens. Give `from` and `to` for a move, with `"curve": "linear"` for a steady one. Write `"python"` for a camera that needs code and return `eye, aim, angle` from `blocking.camera(frame, shot)`.

**Shots.** Each shot lasts until the next one begins. `visible` lists who is drawn, and the checks expect to see them. `set` and `action` are notes for you and your staging code.

**Holding still.** A shot may stay completely still, and a blink or a breath already counts as movement. If nothing visibly changes for a second or more, Corner warns you and names the frames to look at. When you mean it, say why on the shot: `"hold": "Nobody dares to answer"`. For part of a shot, write `"hold": {"why": "Nobody dares to answer", "from": "line.minutes.end+10", "to": "shot.reply.end"}`. That quiets the warning and puts your reason in the review packet. It never hides a fault: if the scene moves and the movie doesn't, the review movie fails.

**Subtitles.** Corner draws every spoken line into the picture, in previews and stills as well as in the movie. The words come from `SCRIPT.md` and the timing from the recording. You can change two things here.

* **Where they sit.** The lower edge of the text is 1,000 pixels down the 1,280-pixel picture, clear of the buttons that phone apps lay over a video. Give a shot `"subtitles": "high"` to move its text near the top, or a number from 240 to 1040 for the lower edge.
* **Where they break.** Corner starts a new subtitle when the voice pauses after a sentence, or when the words need more than two lines. To choose for yourself, add `"subtitles": {"moved": ["Stop's moved,", "gentlemen."]}` beside `"shots"`. The parts must add up to the exact words.

`corner direct N shot ID` lists the subtitles of a shot with their frames. Before a render, Corner warns you if one covers a face from the eyes to the lips, and names a height that is free. Check for covered hands and props yourself. Corner doesn't check those. `candidate.srt` holds the same words and times. Corner writes it, and it stays in the archive for a translation or a platform that wants its own file.

**Gestures.** Each row is a name, an actor, an action, the frame where it peaks and optional settings.

| Action | What it does | Frames in, out | Settings of its own |
|---|---|---|---|
| `glance` | moves the eyes | 3, 5 | `values` with `gazeX`, `gazeY` |
| `blink` | closes the lids and opens them | 8, 9 | `width` |
| `turn` | turns the head | 10, 13 | `values` with `yaw`, `pitch`, `roll`, and `eyes` that arrive `lead` frames early |
| `nod` | dips the head | 5, 8 | |
| `expression` | raises the brow and the corners of the mouth | 6, 10 | `values` with `brow`, `smile` |
| `lean` | moves the upper body | 11, 14 | `values` with `bx`, `by`, `bz` |
| `settle` | eases into a new pose and stays there | 16, stays | `values` for body, head, face or eyes |
| `almost` | opens the mouth to speak and says nothing | 9, 14 | only while that actor is silent |
| `phrase` | follows a curve you draw | yours | `channels` and `keys`, each key an offset and one value per channel |

Any gesture except `phrase` also takes `rise`, `hold` and `fall` in frames. Every gesture takes `strength`. `"hold": "end"` keeps the pose to the end of the film. Angles are in degrees, and face values run from 0 to 1. Two gestures can't move the same part at the same moment unless the later one says `"blend": "add"`.

Once the takes are locked, `corner direct N check` tests the file without writing anything. `corner direct N shot ID` and `actor ID` show what happens in one shot or to one person.

## Movement

Every actor has a row of numbers for every frame. The recorded speech always controls the mouth. Your gestures are added on top of whatever `blocking.base` returns, and without a `base` every number is zero, which leaves the actor's hips on the floor in the middle of the set. So nearly every film writes one.

```python
"""blocking.py"""
from math import sin, tau

from directions import COLUMNS

SEATS = {"M": -0.29, "G": 0.29}


def inputs():
    return ["library/vehicles/pink_coupe/v1/actors.glsl"]    # paints the men, see staging.py


def base(actor, frame, events, speech):
    row = dict.fromkeys(COLUMNS, 0.0)
    if actor in SEATS:    # the driver is only heard
        x = SEATS[actor]
        breath = sin(tau * frame / (118 if actor == "M" else 131))
        row.update(x=x, y=0.554, seat=1, bx=-2 + 1.4 * breath, pitch=breath, lcurl=0.3, rcurl=0.3,
                   lx=x + 0.16, rx=x - 0.16, ly=0.62, ry=0.62, lz=0.3, rz=0.3)
    return list(row.values())
```

| Columns | Meaning |
|---|---|
| `x y z` | where the hips are, in metres. +Y is up and an actor faces +Z |
| `bx by bz`, `pitch yaw roll`, `hips` | rotation of the upper body, the head and the pelvis, in degrees |
| `jaw fric round wide` | the mouth, filled in from the recording |
| `smile brow blink`, `gazeX gazeY` | face, and eye direction in degrees |
| `seat` | 1 sitting, 0 standing |
| `lx ly lz`, `rx ry rz` | where the left and right wrists are, in metres |
| `lopen ropen`, `lcurl rcurl` | how open each hand is and how curled its fingers are |
| `walk step` | which foot is lifted and how far apart the feet are |
| `cradle load` | arms carrying someone or something, from Part 16 |

Give the same answer for the same frame every time, and don't write files from a hook. If the scene reads a shared file, list its path in `inputs()` in `blocking.py` or `craft.py`, as above, so a change to it is noticed.

For hands, seats, wheels and walking, start from the [ready-made pieces](#ready-made-pieces). `staging.pose(actor, frame)` is the place to solve arms and legs. Begin it from `play.row(actor, frame)`, which includes the silent mouth, and return a finished pose.

## Drawing the scene

`staging.py` builds the set and decides how it's drawn. This is a complete one for two people at a bus stop.

```python
"""staging.py"""
from pathlib import Path

import look
import play
from ensemble import men, tux
from model import Mesh

palette = men    # keeps the painted character maps between renders
PEOPLE = Path("library/vehicles/pink_coupe/v1/actors.glsl")
PAINT = """
int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) {
    if (id >= 10 && id < 30) return seated(id, c, n, v, loc);
    return 0;
}
"""


def stop():
    m = Mesh()
    m.quad([[-4, 0, 3], [4, 0, 3], [4, 0, -2], [-4, 0, -2]], "9a7f6a", "plaster", (6, 4))
    m.quad([[-4, 0, -2], [4, 0, -2], [4, 4, -2], [-4, 4, -2]], "c99a6b", "plaster", (5, 3))
    m.box([0, 0.41, -0.08], [1.5, 0.06, 0.45], "6d4630", "elm")
    return m


def fit(k, man):
    if k == "G":
        man.design.update(crown=None, tie=None)


def details(k, batch, pose):
    if k == "M":
        tux.earpiece(batch, pose)


def stage(width, samples):
    global scope, walls
    scope = look.Look(width, samples=samples, samplers=men.SAMPLERS,
                      episode=PEOPLE.read_text() + PAINT, once=samples == 4)
    men.upload(scope)
    walls = {"draws": scope.upload(stop().pack()), "uniforms": {"cabin": 0}}
    return scope


def prepare(f, batch_type=Mesh):
    layers = []
    for k in play.cut[f]["visible"]:
        pose, batch = play.person(k, f, batch_type)
        layers.append({"mesh": batch.pack(), "bind": play.cast[k].bind,
                       "uniforms": {"cabin": 2, "artist": "MG".index(k), "anchor": pose["S"],
                                    "speech": float(pose["talk"])}})
    return layers


def draw(f, layers, *, readback=None):
    return scope.render([walls, *layers], play.lenses[f], readback=readback)
```

**Keep `PEOPLE` and the four `uniforms`.** Marv's and Gus's faces and clothes are painted by `actors.glsl`, which sits with the pink coupe but is needed without it too. If the `episode` code doesn't send materials 10 to 29 to `seated`, they come out in glowing false colours. `artist` is 0 for Marv, 1 for Gus and 2 or more for anyone else. `anchor` and `speech` place the light on the chest and shade the open mouth. `cabin` is 2 for people and 0 for the set.

The player builds the visible actors on several processor cores and hands them to `draw` as layers. Create the graphics context inside `stage`, never on import, and pass `readback` through to the last render.

| Function | Use it to |
|---|---|
| `stage`, `draw` | set up once, and draw a frame. Every film needs both |
| `prepare(f, batch_type)` | build everything that moves: the people, and any props as extra layers |
| `pose(k, f)` | solve hands, feet and seats for one actor |
| `fit(k, man)` | change an actor's design once. Gus's original outfit has a crown and a tie, which recent films take off |
| `details(k, batch, pose)` | add something worn or held, such as an earpiece |

A layer is a dictionary with `mesh` (a packed `Mesh`) or `draws` (already uploaded), plus optional `bind` for maps and `uniforms` for the shader. `play.cut[f]` is the current shot, `play.lenses[f]` its camera and `play.events` the spoken lines. Don't retime shots or move cameras in staging. Change `cues.json` instead.

**Light and materials.** Surfaces use the painted look in `engine/light.glsl`. To light a place your own way or paint new materials, add to the `episode` function. It handles material numbers of 10 and above or −10 and below, and a surface gets its number from `spec` when you draw it. [Part 22's `window.glsl`](../archive/corner/part22/window.glsl) lights three rooms this way.

**After any edit**, `corner direct N rehearse 0,14,55` draws the scene from your files as they are at that moment. It needs locked takes, but no mix and no compile, and it runs beside a build. `corner direct N trial` then checks eyelines, faces, contacts and your own `craft.check` in seconds, and lists every problem at once.

The final movie needs at least three drawing processes. If the workers don't start, look for a graphics call or a thread that runs on import.

## Sound

Corner places the voices. You add the other sounds in `mix.py` by writing `design(session)`.

```python
"""mix.py"""
import numpy as np
import sound

GAIN = 0.0
RATE = 48000


def design(session):
    rng = np.random.default_rng(26)
    street = sound.norm(sound.filt(rng.standard_normal(session.samples), [90, 700]), -3)
    session.add("atmosphere", street, db=-46, fade=0.4)

    t = np.arange(RATE // 4) / RATE
    creak = np.sin(2 * np.pi * 310 * t + 6 * np.sin(2 * np.pi * 19 * t)) * np.exp(-14 * t)
    session.add("foley", creak, line="adopted", frame=-9, db=-30, pan=0.3)
```

* `session.add(stem, samples, line=, frame=, offset=, db=, pan=, fade=)` places a mono sound. With `line`, time counts from the start of that line. Without it, time counts from the start of the film. `frame` and `offset` add frames and samples.
* The stems are `dialogue`, `atmosphere`, `foley` and `music`. Only voices go in `dialogue`. Put echoes and tails in `atmosphere`.
* The owner's music stays in `audio/music/`. Read it from there, as in `sound.raw("audio/music/neon_drive_bed.wav")`, without copying it into your episode. Corner notes which file the film uses.
* `session.events` holds the lines, `session.times` their start in seconds and `session.stems` the raw stereo arrays.
* Optional functions: `levels(event)` changes a line's `db`, `pan` or `fade`, `process(event, x)` treats its sound without changing its length, and `reflection(session, event, x)` adds the room's answer to it. `GAIN` sets the level going into the final limiter.

The finished mix must land between −16.5 and −13.8 LUFS with peaks no higher than −1 dBTP. Corner measures loudness and peaks. Adjust `GAIN` if the mix misses those limits.

## Look at your work

| To see | Use |
|---|---|
| one shot or gesture, moving, with sound | `corner direct N preview ID` |
| any frames of the scene as it is now | `corner direct N rehearse 0,14,40:80:10,table` |
| the same frames through another camera | add `--lens X,Y,Z,X,Y,Z,FOV`, once for each camera to try |
| where eyes, hands and props are, and who looks at whom | `corner direct N where 14,55` |
| the whole film early | `corner build N workprint` |
| every shot at a glance | `corner review N --overview --sheet` |
| the frames of one shot | `corner review N --shot ID --sheet` |
| any run of frames, last one excluded | `corner review N --frames 90:111:2 --sheet` |
| one frame at full size | `corner review N --frame 105` |
| a detail | add `--crop X,Y,WIDTH,HEIGHT` to `rehearse`, `--shot` or `--frames` |
| the fastest and slowest movement | `corner review N --motion --sheet` |
| trembling and flicker | `corner review N --jitter --sheet` |
| what changed since the last review movie | `corner review N --changes --compare previous --sheet` |

`review` looks at the review movie. For the early cut, add `--movie episodes/partN/work/early/night/workprint.mp4`. A preview also writes a contact sheet and a motion report beside its movie.

The early cut is 360 pixels wide, without smoothing. Judge story, timing, staging and sound on it. Judge faces, hands, small props and anything the audience must read at full size.

Frames can be numbers, ranges and the IDs of shots, mixed as you like. A sheet holds up to sixteen, and `--page 2` shows the next sixteen of a movie. It is never larger than about 720 by 1280 pixels, because every picture you open stays in your conversation and is paid for again at each step. So one frame is shown at full size, four at half size and sixteen small. Choose few frames when you need detail, and `--wide` only when that isn't enough. A sheet can't show movement, so for a gesture that matters look at consecutive frames too.

`corner direct N where 14,55 --on M` prints metres and pixels, so there's no need to write a program for that. `--at X,Y,Z` adds a point: where it falls in the picture, and by how many degrees each person looks past it. `--bone foot.L` adds a joint.

The review packet, `checks/review-packet.md`, puts everything Corner measured on the review movie on one page. It says whose eyes, lips, feet and props Corner checked and on which frames, what the automatic checks didn't cover, and how each earlier problem ended. Read the part about what wasn't checked before you call a problem solved. `corner evidence N --packet` writes the packet again. `corner evidence N --check-audio` prints the measured loudness, peaks and sync. `corner ratchet N` compares the review movie with a released film and says which one it chose. Neither command says whether the film is good.

## Listen to it

There are three different tools here, and only one of them hears.

**The transcriber** (Parakeet) runs on this computer. It writes down the words of every take and of every line in the finished movie. It is good at finding a line to worry about: a word it couldn't recognise, a voice buried in the mix, or a pause of a third of a second or more inside a line. A correct transcript doesn't mean the line sounds right, and a wrong one doesn't mean it's bad. It writes "Maybe" for Marv's perfectly clear "Mayday".

**The listener** (GPT-6.3 Astra) hears the recording. Its answers are advice, and it's as useful for a sung note, a prop sound or a whole soundtrack as for speech.

```sh
# Two readings of one line. The first number counts from zero, like "pick".
corner listen episodes/partN/checks/night/0-minutes.wav episodes/partN/checks/night/1-minutes.wav --ask "Which recording pauses longer after the word said?"

corner listen episodes/partN/candidate.mp4 --ask "Where does the music make a line hard to follow? Give times."
corner listen episodes/partN/candidate.mp4@12:14.5 --ask "Is there a click or a dropout?" --choices yes,no
corner review N --speech --listen                # every suspicious line, with Corner's own questions
corner review N --line minutes,moved --listen    # the same for lines you choose
corner review N --line moved --ask "Which word is hardest to make out?"
```

* **Compare when you can.** "Which of these two…" is far more reliable than "is this good?" Corner plays the two takes to the listener in both orders and reports a verdict only if the answers agree.
* **Ask one narrow question** and don't hint at the answer you hope for. Asked about one clip alone, the listener tends to hear the word it expects, so a clipped "she's" or a sung "you" that drifts to "ee" can slip past. Play it beside a clean take.
* **Check important lines even if Corner flagged nothing.** With `--speech`, Corner sends only the suspicious lines to the listener. If there are none, the listener hears nothing. `--line` takes any lines you name.
* **Leave a quarter of a second around a word** you cut out. A hard edge sounds like a fault.
* The listener takes up to six clips and three minutes in one question.

| What you see | What it means |
|---|---|
| a verdict or a description | the listener heard the clip. `reused` counts saved answers to the same question about the same sound. Corner sends nothing for a saved answer. `--fresh` asks again |
| `no audible difference`, `inconclusive` or `cannot tell` | the listener heard the clip and the question isn't settled. Don't report it as a pass |
| `identical samples` | the files are the same, so Corner didn't ask the listener |
| exit code 4, or `Listening unavailable` in a review | the listener didn't hear the clip. The command can still finish, so record that limitation in your notes |

**What the listener can't do.** Corner sends sound in mono, so the listener can't judge left and right. One good answer never certifies the whole mix. The listener is weak at judging acting, taste and whether a voice sounds natural. The owner has the final say on those questions.

**What you may send.** Only sound that Corner made. Clips from a finished film, an episode's folder, an archived episode or the saved voices need nothing extra, and reference footage is always refused. The command can't tell who made anything else, such as a test line in `/tmp` or a file in `media/`. Add `--ours` if Corner made it, and never for anybody else's sound. Each command says how much it is about to send, and no build or check ever sends anything.

**What Corner keeps.** Corner records every question about your film against the exact file you asked about. Under "What the listener said", the review packet lists new and saved answers about the review movie, questions left open, times the listener was unavailable and lines you didn't ask about by name. An answer about an earlier cut carries over only when the new cut's sound is exactly the same, and the packet says so. If the sound changed, ask about the review movie too. Corner updates the packet, so you can still do that after `gate`.

**The meters** (`corner evidence N --check-audio`) prove loudness, headroom and sync, and nothing about how it sounds.

## Extra checks

Corner runs the standard checks automatically on the early cut and the review movie. They cover decoding, loudness, sync, subtitles, eyes and mouths in frame, costume seams, shoes on the floor and a match between the movie and a fresh render. Add your own checks for the moments your story depends on, and use these names in `craft.py` to say that something is intentional.

| In `craft.py` | What it does |
|---|---|
| `CAST` | maps an actor's ID to their character module |
| `HIDDEN` | shots where no face can be checked, with the reason: `{"insert": "Only his hand is in frame"}` |
| `PRINCIPAL` | whose eyes to check in a shot with several people: `{"home": "G"}` |
| `SIGHTS` | where someone must be looking: `(actor, target actor or [x, y, z], frames, most degrees off)` |
| `crossings(f, people)` | pairs that must not pass through each other on frame `f`. Yield `(name, mesh, name, mesh)`, plus a depth in metres if a grip may sink in. `people` maps each visible actor to `(pose, mesh)` |
| `FLOOR` or `floor(k, f, xyz)` | the height of the ground, for stairs, decks and raised floors |
| `UNAUDITED` | actors whose feet and seams the standard check should leave out: `{"C": "test_claire"}`, or a plain reason instead of a test |
| `SILENCE` | stretches that must be silent: `(stem, first sample, end sample)` |
| `ISOLATED_UNTIL` | for a film that opens on voices alone: the sample number before which nothing else may be heard. A second is 48,000 samples |
| `MIN_SPEECH`, `MIN_SEPARATION_DB` | how loud a line must be, and how far speech sits above everything else. Lower them for a whisper or a loud finish, and check the result by ear |
| `MATCH`, `POSES` | extra frames to compare at full size, and extra poses to test in Blender |
| `CONTRAST`, `BLUE` | shots that also need eye contrast or a blue iris |
| `inputs()` | extra files the film depends on |
| `check(play)`, `check_stems(events, stems)`, `review(play, movie, reports)` | your own tests of the scene, the sound and the finished movie. Raise an error to fail |
| `landmarks`, `check_eyes`, `check_mouth` | replacements for a face the standard checks can't read |

The eye check covers shots with one visible person and shots named in `PRINCIPAL`. Every speaker who is on screen must have their mouth in the picture while they talk.

`corner check N` tests the scene's logic, and `--deep` goes further. Put rules for contact, props that change hands, eyelines, sound sync and continuity across cuts in `preflight.py`, which [the scene checker's page](../tools/video_check.md) explains. `corner verify N` runs every check on the current movie. Corner already runs these checks when building the review movie, so you rarely need to run `verify` separately.

If you declare a crossing for a held prop, give it a small grip depth instead of leaving it out. A check that isn't declared can't warn you.

## The film's card

`EPISODE.md` is the film's card. `corner fork N` starts it and you finish it. The card stays with the finished film. The owner and planning agents read it later, so describe what the audience sees.

```markdown
# Part 26 • The Corner • Late Bus
Story • Two men wait so long for a bus that they move in. Then they hear that the stop has moved.
Cast • Marv (M, Pocket jean), Gus (G, Pocket javert) and the driver (D, Phonon Delia, heard only).
Wardrobe • Marv wears his midnight-blue tuxedo and earpiece. Gus wears plum check over cream.
Ending • Neither man gets up.
Setting • A bus stop at dusk. Original score "Four Minutes".
```

The title, `Story`, `Cast`, `Wardrobe` and `Ending` are required. Add up to four facts of your own, one to a line. At release Corner adds the movie's path, SHA-256, source commit, script, frames and running time, so don't type those.

## Ready-made pieces

These live in `engine/` and are safe to use from any episode. `corner help pink_coupe` prints what a module says about itself and everything in it.

| Piece | How to use it |
|---|---|
| **Marv's midnight-blue tuxedo** | `CAST = {"M": tux}` from `ensemble`. `tux.earpiece(batch, pose)` adds the earpiece in `staging.details` |
| **Hands** | `ensemble.hands` has named shapes: `rest`, `loose`, `flat`, `two`, `pinch`, `hold`, `cup`, `type`, `offer`, `wheel`, `lap` and `fist`. `touching` aims a fingertip at a point, `repose` re-solves the arm, `grip` tells you where the hand really ended up and `wrap` keeps skin outside a handle |
| **Sitting at a table** | `ensemble.furniture.hooks(pose, table, seat)`, with a `Surface(x, z, width, depth, height)` for each, before the actor is built. They must face +Z |
| **The pink coupe** | put `{"pink_coupe": "v1"}` in `assets.json` and import `pink_coupe`. In `stage`, use `samplers=pink_coupe.SAMPLERS` and `episode=pink_coupe.shader()`, which paints the men too, and add `pink_coupe.upload(scope)`. `Controls` steers, rolls and opens the doors. `through_glass(..., readback=readback)` draws people behind the windscreen |
| **Riding in it** | `pink_coupe.fittings.ride(frame, driver=True)` seats a live actor with hands on the wheel. `belt`, `wipers` and `ticket` add the fittings. Draw the car with `cast=""` |
| **Marv's pistol** | `marv_pistol` is a painted close-up. `pistol_aim.place` points it, and `check_insert` proves that the line of fire is clear |
| **Footsteps** | `footsteps.contacts({actor: walk_values})` finds the landing frames, and `footsteps.shoe(rng, actor)` makes one step. Give `frequency` in Hz for a new actor |
| **People and traffic** | `street_life.upload(scope)`, then `walker(...)`, or `place(mesh, vehicle(kind, i), at)` with a tram, truck, van or car. `crowd` counts who is really visible |
| **Proving things don't touch** | `mesh_checks.separate(a, b, frame, label)` in a test. It reports how deep a crossing goes |

If you need a gesture or a prop that only this film uses, write it in your episode. Adding to the shared engine is [maintenance](MAINTENANCE.md).

## Adding a character

Put a module in `characters/` and name it in `craft.CAST` before you generate voices. It needs five functions, which `engine/registry.py` describes: `paint`, `cast`, `pose`, `build` and `dress`. Most new people borrow four of them from `ensemble.men` or `ensemble.women` and change the painting, the hair, the shape of the head and the clothes.

| Start from | It shows |
|---|---|
| [`part19/characters/press.py`](../archive/corner/part19/characters/press.py) | the smallest change: a different suit on Marv's figure |
| [`part25/characters/client.py`](../archive/corner/part25/characters/client.py) | new hair and clothes on the women's figure |
| [`part23/characters/resident.py`](../archive/corner/part23/characters/resident.py) | a new face shape, spectacles and a moustache |
| [`part19/characters/market.py`](../archive/corner/part19/characters/market.py) | a florist with a fringe, an apron and rolled sleeves |
| [`part24/characters/house.py`](../archive/corner/part24/characters/house.py) | two different people from one module |

Someone who is only heard still needs an entry. Borrow an existing one in `craft.py` and give it a number of its own. This is the driver from the examples above:

```python
from ensemble import men, tux, women

men.SEED.setdefault("D", 1806)
CAST = {"M": tux, "D": women}
```

After designing a face, check it in motion and in the film's own light, not only in a still.

## Places to copy from

Released films keep their source in `../archive/corner/partN/`. Copy the part you need into your episode and adapt it. Never import from the archive, and expect to change names and light.

| For | Look at |
|---|---|
| a dense old European town | `part25/city.py` (Episode 1's city at blue hour), `part19/rue.py`, `part20/city.py` |
| a night street with a parked car and lit windows | `part25/stakeout.py`, and `lantern` in `part16/part16/locations.py` |
| a bedroom and a hall | `part25/room.py`, `part22/house.py` |
| a stairwell and a landing | `part23/landing.py` |
| a club with a stage | `part24/velvet.py` and `club.glsl` |
| hotel toilets and luggage | `part21/stalls.py` |
| a gala, a control room and background guests | `part15/part15/locations.py` |
| a bus, inside and out | `part18/bus.py`. Keep its far side out of shot |
| a brushed pink finish and a clear view into the car | `coupePaint` in `part21/staging.glsl` with the two passes in `part21/staging.py` |
| soft shadows under people and cars | `ground` and `under` in `part18/afternoon.glsl` |
| a shallow focus lens | `Camera` in `part16/part16/focus.py`. Small previews skip it |
| shadows on a curtain | `part25/window.py` |
| a phone with a real screen | `phone` and `display` in `part20/staging.py`, `part25/photo.py` |
| a headset, a long lens and tailoring | `headset` in `part21/staging.py`, `telephoto` and `tailoring` in `part19/staging.py` |
| a sofa two people really carry | `part23/furniture.py` and `blocking.py` |
| a cat | `part22/tabby.py` |
| a laptop, a cake and a bottle | `part25/props.py` |
| a sung line | `part25/song.py` |
| music that steps back for speech | `underscore` in `part16/part16/green_lights.py` |
| music and wind effects built from nothing | `part22/mix.py`, `part23/mix.py`, `part25/mix.py` |

The [release history](history/README.md) says where to find older films.

## Reference clips

These are other people's films, kept for studying movement, framing and light. They stay on this computer, and nothing from them goes into a Corner movie. Paths start in `../ref/`.

| Clip | Moment | Study |
|---|---|---|
| `profiles/cornfake_ai/cornfake_ai - Dg3MiBPyK3M.mp4` | 7.7 to 9.3 s | a hand rising large in the foreground while the faces behind it stay readable |
| `profiles/cornfake_ai/cornfake_ai - DgstsqTSXoO.mp4` | 7.3 to 8.8 s | a server's hands letting go as the dish settles |
| | 0 to 1.4 s, 6 to 7.4 s | a wide boulevard, then a narrow street packed with people |
| `profiles/cornfake_ai/cornfake_ai - Dg2YB_LIGn8.mp4` | 5 to 6 s | depth in the foreground and broken light |
| `profiles/cornfake_ai/cornfake_ai - Dg2vaxRIGXs.mp4` | 5.1 to 6 s | seated shoulders framing a lit stage |
| `ps2_refstyle.mp4` | 13.4 to 15.2 s | shoes and legs planted on the floor, from a low angle |
| `ps2_refstyle2.mp4` | 4 to 5.4 s, 10.3 to 11.3 s | small walkers crossing a square, then a busy shopping street |
| `ps2_refstyle3.mp4` | the opening, 22.5 to 24.5 s | a move around a crowded table, then the bodywork of a parked car |
| `ps2_refstyle5.mp4` | 38 to 40 s | a blink before a sideways glance |
| `ps2_refstyle6.mp4` | 4.2, 6 and 10.9 s | hair, side light and cloth, and a seated man handling a prop while he talks |
