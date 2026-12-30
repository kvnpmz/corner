# Directing

In this reference, "you" means the filmmaking agent. It covers the Corner commands you run, the files you write and the pieces you can reuse. Read [the order of work](#the-order-of-work) first, then look things up as you need them. `corner help` with any words searches these guides, the shared engine and earlier films. [The rules](CONTRACT.md) say what must be true of every film, and [Making a good Corner film](FILMMAKING.md) is about making it good.

N stands for the episode number the owner chose. Run every command from the project folder, with the workspace tools first on your path.

```sh
cd /workspace/archive/python-corner/corner
export PATH=/workspace/venv/bin:$PATH
```

* **Making the film:** [the order of work](#the-order-of-work) · [files](#files) · [script and voices](#script-and-voices) · [the scene file](#the-scene-file) · [looks, hands, props and walks](#looks-hands-props-and-walks) · [movement](#movement) · [drawing the scene](#drawing-the-scene) · [sound](#sound)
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
corner direct N eyes ID         # recheck flagged shots after reframing or relighting

corner prepare N --candidate    # the review movie, with every check
corner gate N --sha SHA         # is it ready for the owner?
```

This is the usual order, not a one-way street. Test a risky moment before the script is finished if that's the question that matters. You choose the voice takes. `build N approve` locks only those takes. Only the owner can approve the movie for release.

After a change to a line, record and lock it again with `voices`, `takes` and `approve`. After a change to the scene, set or sound, preview the shot you touched. Then use `corner prepare N --candidate` for the next review movie. This command commits only your episode's own files and needs an early cut to exist first. Between Corner's automatic checks and `gate`, review the movie yourself, record your findings and finish the card as described in [the rules](CONTRACT.md#before-the-owner-sees-a-movie). After `gate` passes, show the owner the movie and stop. Follow [the release steps](CONTRACT.md#release) only after the owner explicitly approves that movie in chat, naming its full SHA-256.

**Long jobs.** Voices and whole cuts queue automatically. Use `--detach` to work alongside a build. Otherwise let the call finish, allowing four minutes for a build. If the tool yields early, wait on that same call for the remaining time. Once Corner returns `RESULT running`, repeat the command to rejoin. Both `corner direct N takes` and `corner direct N take ID` wait for voices. With `--until movie` you can watch while checks finish. `corner stop N` cancels queued or active work.

**Results.** Exit 0 means success. With `state=running` it confirms only a requested detach or stage. Exit 1 means a failure, 2 a usage error, 3 a safeguard refusal, 4 an environment error and 5 a wait that expired with work still running. Follow `NEXT`. A `look:` line shows the frames involved. Use `--json` for details, `corner help COMMAND` for examples and `corner help helpers` for staging calls.

**Losing your place.** `corner status N --resume --brief` shows the stage, candidate hash, fixed choices, references, changes, warnings, recent notes and next step. Drop `--brief` for the dialogue and shots with their frames. Long lists are available in `--json`. Check later owner notes for changes to the brief.

## Files

Everything lives in `episodes/partN/`.

| You write | What goes in it |
|---|---|
| `SCRIPT.md` | the screenplay, with one line for each spoken cue |
| `voices.json` | voices, readings to try, timing and your picks |
| `cues.json` | the cast, cameras and shots, and what everyone does |
| `blocking.py` | movement and cameras that need code |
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

`corner direct N takes` lists length and loudness. An asterisk means the transcriber heard different words. Another spelling, such as "nine" for "9", doesn't count. Use `corner direct N take ID` for pitch, transcript, clips, word starts and pauses on one line. Word starts can be measured or estimated from pauses and syllables. Take frames count from the trimmed recording. The clips in `checks/night/` have a tenth of a second of extra silence at each end.

`corner direct N takes --timing` places the current picks on the dialogue clock before approval. Here an asterisk marks a stand-in, take zero. The last line can end before the last picture. Neither command changes the picks or records anything.

Once you've picked the readings through that line, look for **film frames** on the chosen take. These follow the current edit, even before you compile. A take can start partway through a picture, so adding its first frame to a word's take frame can put you a frame early. Use the word reference in the scene and check critical timing by ear.

**Shorten a pause inside a take.** In `corner direct N take ID`, choose a quiet span inside the reported pause. For example, add `{"tag":"threat-0","delivery":"Same words as the original read.","shorten":[28,68]}` to `reads`, copying the original delivery and tag (default `ID-index`). This cuts take frames 28 through 67 with short fades. Corner refuses audible cuts. Run voices again to hear and time the result alongside the original, then pick and lock as usual. This uses the quiet cut from `sound.rest_edits` without sharing edits by filename. That older table counts 10 ms units.

**Repairing a take.** If a good take has one bad spot, name a `repair` in the read and write `repair(id, name, raw)` in `craft.py`. It receives the recording as 48 kHz mono samples and returns a new array. Give the repair a new name whenever you change what it does. Part 25's `song.py` tunes a spoken take into a sung line this way.

**Updating Marv in an existing edit.** Keep M on `marv` and G on `javert`. Review any `shorten` or `repair` tied to an old Marv take first. Audition the uncut read again before choosing new cut points. Run `corner build N voices`. New Marv recordings start with `pocket-marv-atlanta-clear-v1-`. Unchanged Gus reads reuse their recordings. Leave the old files in the cache.

Compare the takes with `corner direct N takes --timing` and listen before updating `pick` and `why`. Favor a low, dry read. If “Gus” sounds like “guys,” try a period after his name in the delivery while keeping the caption. Run `corner build N approve`, then `corner prepare N`. Check cues, mouth timing and the mix against the new takes before rendering and verifying the cut again.

**Try a line without an episode.** The `marv` command applies the approved deadpan pitch and tone to every read. It speeds up slower reads by at most 7%. Corner records that sound directly, so apply the treatment only once.

```sh
/workspace/tools/pocket-tts/say marv "It said four minutes." /tmp/line.wav
/workspace/tools/phonon/say Delia "Everybody off." /tmp/driver.wav
/workspace/tools/nano/hear /tmp/line.wav
```

A film without speech sets `"silent": true` with empty `lines`. It still needs `voices` and `approve` once.

## The scene file

`cues.json` holds the cast, the cameras, the cuts and what everyone does. Frames start at 0 and there are 30 a second. An end is the first frame that no longer belongs: a shot from 0 to 60 shows frames 0 to 59, and frame 60 is already the next shot.

```json
{
  "version": 1,
  "title": "Late Bus",
  "end": "line.moved.end+45",
  "marks": {"sign": [-1.3, 1.9, 0.4]},
  "actors": {
    "M": {"sit": [-0.29, 0, 0], "idle": "calm"},
    "G": {"sit": [0.29, 0, 0], "idle": "still", "tempo": 0.9},
    "D": {}
  },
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
    ["reads", "M", "look", "line.minutes.start-6", {"to": "sign"}],
    ["hurt", "M", "feel", "line.minutes.end-10", {"mood": "hurt", "strength": 0.6}],
    ["asks", "M", "look", "line.minutes.end+12", {"to": "G", "manner": "slow"}],
    ["nearly", "G", "almost", "shot.reply.start+16"],
    ["swallow", "G", "blink", "cue.nearly.peak+12"],
    ["answers", "G", "look", "line.adopted.start-6", {"to": "M", "manner": "sidelong"}],
    ["slump", "M", "settle", "line.adopted.end+14", {"values": {"bx": 6}}],
    ["twice", "G", "phrase", "shot.home.start+20",
      {"channels": "pitch", "keys": [[-8, 0], [0, 6], [5, 0], [10, 4], [18, 0]]}]
  ]
}
```

**Time.** A time is a frame number or a place in the film, such as `line.minutes.end-4`. You can point at the `start` or `end` of a line, a shot or a cue, and at the `peak` of a cue, plus or minus some frames. Tie a cut to a word this way and it follows the word when a take changes length. `word.minutes.four` is the frame where that word begins, and `that.2` means the second *that* of a line. Name a time of your own with `"moments": {"pop": 312}` and use it as `moment.pop+4`.

A cue's `start` is its first frame in the film. Its `end` is one past its last frame in the film. A look can already be underway at frame zero. If `face` needs four frames to land on frame 2, `cue.face.start+30` means frame 30. The eyes still get all four frames of motion.

The film's `end` gives its total frame count. Run `corner direct N check` after changing a take or a cut to check the [running time](CONTRACT.md#the-film).

**Actors.** Everyone who speaks or appears is listed, even if they're only heard. `tempo` speeds up or slows down all of an actor's gestures, `strength` scales them and `rest` sets a pose they keep, such as `{"rest": {"yaw": -8}}`. `sit` or `stand` puts them in the set and `idle` keeps them alive, as described under [people](#looks-hands-props-and-walks).

**Cameras.** A camera is seven numbers: where it stands (x, y, z), what it looks at (x, y, z) and its vertical angle of view in degrees. A smaller angle is a longer lens. Give `from` and `to` for a move, with `"curve": "linear"` for a steady one. To move for part of a shot, add `"at":"word.minutes.four","over":24` to the camera. It holds at `from` through that word and arrives 24 frames later. Use `until` to name the arrival instead, with either `at` or `over`. Both endpoints must be inside the shot. Omitted endpoints default to its first and last pictures. Write `"python"` for a camera that needs code and return `eye, aim, angle` from `blocking.camera(frame, shot)`.

**A camera that stays on a moving thing** needs no code. Name the thing on the camera. It can be a prop, a person or a part of one, such as `M.R` for his right hand, as for a `look`.

* `"with": "phone"` fixes the camera to it, and the camera turns as the phone turns. The numbers are then measured from the phone in its own axes, so `{"with": "phone", "from": [0, 0.01, 0.24, 0, 0, 0, 42]}` reads the screen from 24 cm however he holds it. `{"with": "G.nose", "from": [0, 0.03, 0.02, 0, 0.03, 1, 60]}` sees what Gus sees.
* `"follow": "car"` travels along with it without turning. The numbers are the usual ones and count for the first picture of the shot. With `"share": 0.3` the camera covers only that part of the way and falls behind, and with `"share": 0` it stands still and turns to keep the car in the picture. The bob of somebody's steps is evened out. `"steady": 0` copies every bump instead.

Both also take `to` and the times above, for a camera that closes in as it rides along. List a thing you move in code under `props` as `"car": "python"`, and return its position and rotation from `blocking.prop(name, frame)`. Your own `blocking.camera` can ask `business.crew().prop("car", frame)` too.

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
| `bend` | folds the upper body right over, to pick something up | 20, 20 | `values` with `bx`, `by`, `bz`, `x`, `y`, `z` |
| `settle` | eases into a new pose and stays there | 16, stays | `values` for body, head, face or eyes |
| `almost` | opens the mouth to speak and says nothing | 9, 14 | only while that actor is silent |
| `phrase` | follows a curve you draw | yours | `channels` and `keys`, each key an offset and one value per channel |

Any gesture except `phrase` also takes `rise`, `hold` and `fall` in frames, or `until` with a place in the film instead of `hold`. Every gesture takes `strength`. `"hold": "end"` keeps the pose to the end of the film. Angles are in degrees, and face values run from 0 to 1. Two gestures can't move the same part at the same moment unless the later one says `"blend": "add"`.

Once the takes are locked, `corner direct N check` tests the file without writing anything. `corner direct N shot ID` and `actor ID` show what happens in one shot or to one person.

## Looks, hands, props and walks

The engine can act out a scene, so you say who does what and on which frame, and it works out necks, elbows, balance and contact. These cues are rows in `actions`, like gestures. The frame is when it happens: the eyes arrive, the hand touches, the prop is in place, the walker stops.

```jsonc
{
  "marks": {"door": [1.5, 1.5, -2]},
  "surfaces": {"table": [0, 0, 1.4, 0.9, 0.75]},
  "props": {
    "dish": {"at": [0.2, 0.75, 0.1], "solid": {"cylinder": [0.1, 0.04]}, "spots": {"potato": [0, 0.08, 0]}},
    "phone": {"at": "G.pocket.R", "solid": {"box": [0.07, 0.15, 0.01], "at": [0, -0.075, 0]}}
  },
  "moments": {"rings": 160},
  "actors": {
    "C": {"sit": [0.3, 0.75, 180], "idle": "calm"},
    "G": {"stand": [1.6, -1.8, 0], "idle": "still"}
  },
  "actions": [
    ["proud", "C", "feel", 0, {"mood": "warm"}],
    ["eyes", "C", "look", 10, {"to": "dish.potato"}],
    ["hold", "C", "hand", 20, {"side": "L", "to": "dish", "grip": "rim", "until": "cue.offer.peak"}],
    ["offer", "dish", "move", 52, {"to": [0.2, 0.75, -0.2], "over": 30}],
    ["arrive", "G", "walk", 120, {"to": [0.9, 0.2], "face": "door", "gait": "stroll"}],
    ["notice", "G", "look", 100, {"to": "C", "until": "moment.rings"}],
    ["grab", "G", "hand", "moment.rings+10", {"side": "R", "to": "phone", "grip": "card"}],
    ["his", "phone", "move", "cue.grab.peak", {"with": "G.R"}],
    ["show", "G", "hand", "cue.his.peak+20", {"side": "R", "pose": "show"}]
  ]
}
```

| Cue | What happens | Settings |
|---|---|---|
| `look` | the eyes go first, the head and shoulders follow, and the eyes stay on the target while everybody moves | `to` a person, a prop, a mark, a part of one such as `C.mouth`, a point, or `[left, up]` in degrees. `manner`, `miss`, `cheat` |
| `feel` | a mood settles on the face and the posture until the next one | `mood`, `strength`, `values`, `over`, `life` |
| `hand` | a hand reaches, takes hold and stays on the thing without sliding, or strikes a pose in the air. The body leans as far as it must | `side` L, R or both, `to` with `grip`, or `pose`. `rise`, `fall`, `arc`, `lean` |
| `move` | a prop goes somewhere, turns, or goes along with a hand or another prop from now on | `to`, `turn`, `with`, `by`, `over`, `curve`, `arc` |
| `walk` | someone walks, and each foot stays where it lands | `to`, `via`, `face`, `gait`, `over`, `keep`, or `leaving` to set off on that frame |
| `place` | change position at a cut, or sit down or stand up on screen with `over` | give the actor an initial `sit` or `stand` in `actors`, then supply a new `sit` or `stand` with a heading. Only `sit` takes a chair height in `seat` |

`corner direct actions` lists every setting with the manners, moods, grips, poses and gaits to choose from. `"until"` ends a look, a feeling or a hold, and what came before returns. So after several moves of one hand, let go with `{"side": "L", "to": "hang"}`, or `lap` or `table`.

**Holds.** `corner help holds` shows the actual prop and cue rows for a phone at the ear, a two-handed pistol, a dish passed across a table, a hinged lid and a carry. These work even when `blocking.base` moves the person or `blocking.prop` moves the object. For a box on `G.front` with a solid, one cue supports both sides, `["carry","G","hand",0,{"side":"both","to":"box","grip":"under","rise":0}]`. To move a grip without rebuilding it, add `"offset":[0,-0.018,0.001]` in the prop's own metres. Use `wrist`, `palm`, `fwd`, `elbow` or `shape` for finer changes.

**Sitting and standing.** From a seated start, `["up","G","place","word.minutes.four",{"stand":true,"over":30}]` starts a second earlier and finishes on the word. `"sit":true` reverses it. The two positions are 38 cm apart. For a specific chair give the usual coordinates with the same heading, standing 15–55 cm ahead of the seat. Set `seat` on sitting for a different height. Free hands move between lap and sides unless you set `hands`. Give walks and seat changes separate time.

**People.** `"sit"` or `"stand"` gives `[x, z, heading]` in metres and degrees, where heading 0 faces +Z and 90 faces +X. Hands rest on the table, in the lap or at the sides, or where `"hands"` says. `"idle"` adds breath, small sways, blinks and nods on stressed syllables. A shot's `hold` stops them for everyone in it, and `"life": 0` on a `feel` freezes one person while the others carry on. When a look hides an eye from the camera, `"manner": "sidelong"` leaves most of the turn to the eyes, and `"cheat": 14` stops that many degrees short.

**Props.** `at` is a point, a mark, another prop's spot, or a hand, pocket or other part of a person. `G.front` is the front of his jacket, for something carried close to the body. `solid` is the plain shape that hands feel, standing on the prop's own origin, and `spots` are places on it to touch or look at. A hand holds on until its next cue. While it holds something, the prop leads and the hand follows, so move the prop. After `"with": "G.R"` the hand leads. Put how a prop looks in `PROPS` in `staging.py` and draw them all with one call:

```python
PROPS = {"dish": lambda m, f: dish(m), "phone": lambda m, f: phone(m)}

props = business.draw(batch_type(), f)    # in a custom prepare. studio.scene does this for you
```

**Your own touch.** A name is a starting point. Change any of its numbers in the cue, as in `{"to": "C", "manner": "slow", "share": 0.4}`, or name a version of your own under `"manners"`, `"moods"`, `"idles"`, `"grips"`, `"poses"` or `"gaits"` in `cues.json`. `corner help engine/acting.py`, `corner help business` and `corner help footwork` say what each number means. For something stranger, start `staging.pose` from `business.pose(k, f)` and change what you like, give a prop `"at": "python"` and return its position and rotation from `blocking.prop(name, frame)`, or leave a person out and move them yourself. `directions.when("moment.rings+4")` gives your code the same times.

**What Corner samples.** A one-frame miss can slip between checks.

* For a look at a target, Corner samples up to four settled frames per shot while the actor is visible. It skips hidden shots, eyes outside the picture, angular directions, released looks and deliberate misses.
* For reach, it samples up to five visible frames per hand contact and nine per foot per walk. The wrist can reach its mark while a fingertip misses.
* A sweep can check different pairs on different frames. Corner checks active hands against heads, and drawn held props against the holder's head and clothes. It checks a hand against a steadily held prop every 15 frames. A touched prop missing from `PROPS` gets a warning.

For a crucial glance, handoff or landing, inspect the exact frame. Use [extra checks](#extra-checks) such as `SIGHTS`, `crossings` or `check(play)` to test it explicitly.

## Movement

For movement of your own, `motion.ease(u)` smooths a fraction and holds it between 0 and 1. `motion.ease(frame, "cue.offer.start", "cue.offer.peak")` does the same between two frames or named times.

Every actor has a row of numbers for every frame. The recorded speech always controls the mouth, and your gestures are added on top. An actor with `sit` or `stand` starts from that place. For anyone else every number is zero, which leaves their hips on the floor in the middle of the set, so give them a row from `blocking.base`. It returns the full row, or a dictionary of columns to add to what is there, or `None` for nothing.

```python
"""blocking.py"""
from math import sin, tau


def inputs():
    return ["library/vehicles/pink_coupe/v1/actors.glsl"]    # paints the men, see staging.py


def base(actor, frame, events, speech):
    if actor == "G":    # he rocks a little on the bench
        return {"bz": 1.2 * sin(tau * frame / 96)}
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

For wheels and other special holds, start from the [ready-made pieces](#ready-made-pieces). `staging.pose(actor, frame)` is the place to change a body yourself. Begin it from `business.pose(actor, frame)`, which has carried out the cues, or from `play.row(actor, frame)`, which includes the silent mouth, and return a finished pose.

## Drawing the scene

`staging.py` builds the set and decides how it's drawn. This is a complete one for two people at a bus stop.

```python
"""staging.py"""
from ensemble import men as palette, studio
from model import Mesh


def stop():
    m = Mesh()
    m.quad([[-4, 0, 3], [4, 0, 3], [4, 0, -2], [-4, 0, -2]], "9a7f6a", "plaster", (6, 4))
    m.quad([[-4, 0, -2], [4, 0, -2], [4, 4, -2], [-4, 4, -2]], "c99a6b", "plaster", (5, 3))
    m.box([0, 0.41, -0.08], [1.5, 0.06, 0.45], "6d4630", "elm")
    return m


stage, prepare, draw = studio.scene(stop)
```

**The ready-made stage.** `studio.scene` draws your set in the light of the place, the people in their right paint, `PROPS`, the pink coupe, and soft shadows under shoes, seated people and the car. Leave `spec` out and every surface takes that light. `spec=-1` shows a color as it is, for a lamp, a lit window or a screen. This is a film with two sets, a car outside and a door that opens:

```python
stage, prepare, draw = studio.scene(
    {"bank": bank, "street": street},                       # a function for each "set" of your shots
    light={"bank": "inside", "street": "evening"},
    car={"street": dict(pos=(-1.2, 0, 0.5), rot=ry(20))},
    moving=lambda m, f: door(m, f) if play.cut[f]["set"] == "bank" else None,
)
```

| Give it | What it does |
|---|---|
| `light` | `"day"`, `"street"` for a day between tall houses, `"evening"` for sunset and dusk, `"night"` or `"inside"`. Better, start from one of them and make [a light for this story](#drawing-the-scene) |
| `car` | `True` parks the pink coupe at the origin. For a drive, give a function of the frame that returns `dict(pos=(0, 0, d), controls=pink_coupe.Controls(travel=d))`. You can see through its windows. `omit=("glass_L",)` opens one and `glass=False` takes them all out |
| `moving` | `moving(mesh, f)` draws anything else that moves, such as a door, traffic or passers-by |
| `extra` | soft shadows for props and furniture, `extra=lambda f: [studio.shadow([0, .75, .1], (.16, .09))]`, with the bottom centre, the horizontal radii, and an optional strength and heading. They fall on floors and tabletops |
| `maps`, `upload` | pictures for signs and paper by name, and functions that load others, such as `upload=[street_life.upload]` |
| `paint`, `values` | paint of your own, below |

A prop shows in every set unless it has its own `"set"` in `cues.json`.

**A light for this story.** The stage is the same in every film, so the place, the colors and the light have to make each film its own. Used as they are, the ready-made lights would give two films the same evening. In these two the same street looks like another film. They only show how far you can go, so mix your own:

```python
golden = dict(studio.LIGHTS["evening"], cool=(.50, .42, .42), warm=(.92, .58, .22), sky=(.96, .74, .44), haze=(.93, .66, .38, .6))
misty = dict(studio.LIGHTS["day"], cool=(.60, .65, .70), warm=(.17, .16, .14), sky=(.66, .71, .75), haze=(.66, .71, .75, .75), far=(4, 38))
stage, prepare, draw = studio.scene(street, light=misty, car=True)
```

`corner help studio.LIGHTS` prints the numbers of all five. Colors are red, green and blue from 0 to 1.

| Number | What it does |
|---|---|
| `cool` | the light that falls on every surface, even in the shade |
| `warm` | what the sun adds on surfaces that face it. On a bright day the two add up to a little over 1, and at night to about 0.75 |
| `sun` | where the sun or the main lamp is, as a direction in x, y and z |
| `sky` | the empty background |
| `haze`, `far` | a color, and how much of it hides what is far away. If it has the color of the `sky`, distant houses fade into the sky. `far` gives the two distances in metres where that starts and where it is complete |
| `car` | a tint for the pink coupe |
| `street` | 1 lets the houses opposite shade the lower walls |

**Paint of your own.** Draw the surface with `spec=60` or above and put its paint in a `.glsl` file beside `staging.py`. Hand everything else to `stagePaint`. An effect added after it, such as a flash, reaches the set, the car and the other faces, but not Marv's face or the clothes, which have their own light. `c` is the color, `n` the way the surface faces and `pos` where it is, and `-1` says that the color is finished:

```glsl
uniform float flash;
int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) {
    if (id == 60) { c *= stageLight(n)*(.9 + .1*sin(70.*pos.y)); return -1; }    // shutters
    int mat = stagePaint(id, c, n, v, loc);
    c += flash*vec3(.8, .5, .2);
    return mat;
}
```

Then `studio.scene(bank, paint="bank.glsl", values=lambda f: {"flash": float(f == when("moment.bang"))})`. `stageFar(c)` adds the haze, and `contactShade(pos)*carShade(pos)` the shadows.

**Custom staging.** For what the ready-made stage can't do, such as a shallow lens, foam on the car or a window halfway down, write the functions below yourself. Say why in one line of `staging.py`, `OWN_STAGE = "the side window stands halfway down"`. Corner asks for it when you rehearse, and the answers decide what the ready-made stage learns next. `corner inspect engine/ensemble/studio.py --symbol scene` shows how it does it. Keep the actor shader and its four uniforms. Marv's and Gus's faces and clothes are painted by `actors.glsl`, which sits with the pink coupe but is needed without it too. If the `episode` code doesn't send materials 10 to 29 to `seated`, they come out in glowing false colours. `artist` is 0 for Marv, 1 for Gus and from 2 for anyone else, which the ready-made stage counts in the order of `actors` in `cues.json`. `anchor` and `speech` place the light on the chest and shade the open mouth. `cabin` is 2 for people and 0 for the set.

The player builds the visible actors on several processor cores and hands them to `draw` as layers. Create the graphics context inside `stage`, never on import, and pass `readback` through to the last render.

| Function | Use it to |
|---|---|
| `stage`, `draw` | set up once, and draw a frame. Every film needs both |
| `prepare(f, batch_type)` | build everything that moves: the people, and any props as extra layers |
| `pose(k, f)` | solve hands, feet and seats for one actor |
| `fit(k, man)` | change an actor's design once |
| `details(k, batch, pose)` | add something worn or held |

A layer is a dictionary with `mesh` (a packed `Mesh`) or `draws` (already uploaded), plus optional `bind` for maps and `uniforms` for the shader. `play.cut[f]` is the current shot, `play.lenses[f]` its camera and `play.events` the spoken lines. Don't retime shots or move cameras in staging. Change `cues.json` instead.

**Light and materials.** All of it uses the painted look in `engine/light.glsl`. `episode` gets material numbers of 10 and above or −10 and below. The people have 10 to 29 and the coupe 40 to 59. [Part 22's `window.glsl`](../../corner/part22/window.glsl) lights three rooms in a way of its own.

**After any edit**, `corner direct N rehearse 0,14,55` draws the scene from your files as they are at that moment. It runs beside a build without a mix or a saved compile. Before take lock, add `--draft` to use the audition clock with take zero for undecided lines. A silent short scene can use an empty script and `{"silent":true,"lines":{}}` for this rehearsal. Only a sheet is saved. `corner direct N trial` then checks eyelines, faces, contacts and your own `craft.check` in seconds, and lists every problem at once.

The final movie needs at least three drawing processes. If the workers don't start, look for a graphics call or a thread that runs on import.

## Sound

Corner places the voices. You add the other sounds in `mix.py` by writing `design(session)`.

```python
"""mix.py"""
import numpy as np
import sound

GAIN = 0.0


def design(session):
    session.fx("room", db=-49)
    session.fx("traffic", 30, seconds=4.1, db=-43)

    t = sound.clock(.25)
    creak = np.sin(2 * np.pi * 310 * t + 6 * np.sin(2 * np.pi * 19 * t)) * np.exp(-14 * t)
    session.add("foley", creak, line="adopted", frame=-9, db=-30, pan=0.3)
```

* `session.fx("cloth", "cue.offer.peak-9", db=-43, pan=.1)` places a sound at a frame or named time. Choose `room` (to the end) or `traffic` for atmosphere. For foley there are `knock`, `cloth`, `paper`, `click` (a button or switch), `latch` (a catch or a handle) and `door` (a car or house door shutting). Set `seconds` or `until` for length, `fade` for the edges and `seed` to keep the same texture when you move it. For custom sounds, `sound.clock(seconds)` and `sound.air(rng, n, low, high)` give a time axis and filtered noise.
* `session.add(stem, samples, line=, frame=, offset=, db=, pan=, fade=)` places a mono or stereo sound. A named `frame` uses the scene clock. With `line`, time counts from the start of that line. Without it, time counts from the start of the film. `frame` and `offset` add frames and samples. `directions.when("cue.offer.peak")` gives the frame of any time in the scene file, so a sound can follow a gesture.
* The stems are `dialogue`, `atmosphere`, `foley` and `music`. Only voices go in `dialogue`. Put echoes and tails in `atmosphere`.
* The owner's music stays in `audio/music/`. Name the file in `mix.py` without copying it into your episode, and Corner notes which one the film uses.
* `session.radio("audio/music/neon_drive.wav", "moment.on", db=-33)` plays a song as a radio in the scene. `db` is its level while nobody speaks, and it steps back during every line. `under=.6` is how much of it stays then. `start` is the second of the song where it comes in. Earlier films start `neon_drive.wav` at the beginning and `skyline_car.mp3` on a downbeat, at 19.26 or 20.46. `heard` is `near` for a small speaker beside us, `muffled` through glass or a wall, `distant` from far off or down a phone line, or `full` for the record itself. When the view changes, list it in the same call and the song keeps its place: `then=[("moment.shut", "muffled", -40, 20)]` takes 20 frames to go behind the glass, and without a number it changes on the cut.
* `session.engine("moment.catch", key="moment.key", leave="moment.go", db=-27)` starts a car. The starter strains from `key`, the engine catches and idles, and from `leave` it pulls away. `heard` and `then` work as for the radio.
* `session.events` holds the lines, `session.times` their start in seconds and `session.stems` the raw stereo arrays.
* Optional functions: `levels(event)` changes a line's `db`, `pan` or `fade`, `process(event, x)` treats its sound without changing its length, and `reflection(session, event, x)` adds the room's answer to it. `GAIN` sets the level going into the final limiter.

The finished mix must land between −16.5 and −13.8 LUFS with peaks no higher than −1 dBTP. Corner measures loudness and peaks. Adjust `GAIN` if the mix misses those limits.

## Look at your work

| To see | Use |
|---|---|
| one shot or gesture, moving, with sound | `corner direct N preview ID` |
| any frames of the scene as it is now | `corner direct N rehearse 0,14,40:80:10,table` |
| compare grips or poses | `corner direct N rehearse 75 --try 'grab={"offset":[0,-0.018,0.001]}' --contacts` compares the original v0 and a change. Repeat `--try` for independent changes to a cue ID or `props.NAME`. Each replaces the named fields. Raw overlap in mm includes steady grips. Zero can mean a gap. Inspect the picture too |
| check a camera move | `corner direct N rehearse wait --motion` scans a shot or `START:END` within one shot, up to 240 frames at draft size. It shows the biggest change and warns above 25 using the film's brightness test. The final encode can differ |
| lettering, props or hands behind subtitles | `corner direct N rehearse table --captions` samples each caption and both sides of each cut |
| eye colour after encoding | `corner direct N eyes table,reply` after a change to a flagged shot |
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
| broken arms, hands and clothes, with fresh eyes | `corner look N` |

`review` looks at the review movie. For the early cut, add `--movie episodes/partN/work/early/night/workprint.mp4`. A preview also writes a contact sheet and a motion report beside its movie.

The early cut is 360 pixels wide, without smoothing. Judge story, timing, staging and sound on it. Judge faces, hands, small props and anything the audience must read at full size.

Frames can be numbers, ranges and the IDs of shots, mixed as you like. A sheet holds up to sixteen, and `--page 2` shows the next sixteen of a movie. It is never larger than about 720 by 1280 pixels, because every picture you open stays in your conversation and is paid for again at each step. So one frame is shown at full size, four at half size and sixteen small. Choose few frames when you need detail, and `--wide` only when that isn't enough. A sheet can't show movement, so for a gesture that matters look at consecutive frames too.

`corner direct N where 14,55 --on M` prints metres and pixels, so there's no need to write a program for that. `--at X,Y,Z` adds a point: where it falls in the picture, and by how many degrees each person looks past it. `--bone foot.L` adds a joint.

The review packet, `checks/review-packet.md`, puts everything Corner measured on the review movie on one page. It says whose eyes, lips, feet and props Corner checked and on which frames, what the automatic checks didn't cover, and how each earlier problem ended. Read the part about what wasn't checked before you call a problem solved. `corner evidence N --packet` writes the packet again. `corner evidence N --check-audio` prints the measured loudness, peaks and sync. `corner ratchet N` compares the review movie with a released film and says which one it chose. Neither command says whether the film is good.

**Fresh eyes.** You know what your pictures should show, so a broken arm is easy to overlook. One in Part 53 reached the owner four times. `corner look N` shows the review movie, one small picture a second, to a chat that knows nothing about the film. Look at every place it names at full size. Then repair it, or use `--fine` to say what the picture really shows. It can miss a fault that is gone within a second, and it says nothing about movement.

**Eye warnings.** The early check puts live colour warnings through the delivery codec. Start with the encoded risks. The command above tries up to nine open-eye frames per named shot with the current subtitles and reports the median vivid red pixels in each eye. A trial checks geometry. Small samples can miss problems or exaggerate them, so the candidate still gets its full screen.

**Exposure warnings.** If you suspect a lighting problem, `corner build N workprint --until drawing` shows early risks while the render continues. Check the named frame. Even a deliberate solid ending fails the movie check. If a fully decoded early cut failed, inspect it with `corner review N --movie episodes/partN/work/early/night/workprint.mp4 --frames 40,41 --sheet` using the frames at issue.

## Listen to it

There are three different tools here, and only one of them hears.

**The transcriber** ([Nano](../../../tools/nano/README.md)) runs on this computer. It writes down the words of every take and of every line in the finished movie. If a line of the movie comes back wrong, it tries once more with silence around the line, and a right second answer counts. It is good at finding a line to worry about: a word it couldn't recognise, a voice buried in the mix, or a pause of a third of a second or more inside a line. A correct transcript doesn't mean the line sounds right, and a wrong one doesn't mean it's bad. It writes "Okay" for a perfectly clear "K."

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
| `SIGHTS` | check a gaze on specific frames, even with a `look` cue. Give `(actor, target actor or [x, y, z], frames, most degrees off)` |
| `crossings(f, people)` | pairs that must not pass through each other on frame `f`, such as two sleeves. Yield `(name, mesh, name, mesh)`, plus a depth in metres if a grip may sink in. `people` maps each visible actor to `(pose, mesh)` |
| `FLOOR` or `floor(k, f, xyz)` | the height of the ground, for stairs, decks and raised floors |
| `UNAUDITED` | actors whose feet and seams the standard check should leave out: `{"C": "test_claire"}`, or a plain reason instead of a test |
| `SILENCE`, `AUDIBLE` | stretches where a stem must be silent, or heard in every second: `[("music", 0, "moment.on")]`. A time is a place in the film, `None` for the end, or a sample number |
| `LANDS` | sounds that must start on a frame of the picture: `[("foley", "moment.report")]`. Starting on the next frame is fine too |
| `ISOLATED_UNTIL` | for a film that opens on voices alone: the sample number before which nothing else may be heard. A second is 48,000 samples |
| `MIN_SPEECH`, `MIN_SEPARATION_DB` | how loud a line must be, and how far speech sits above everything else. Lower them for a whisper or a loud finish, and check the result by ear |
| `MATCH`, `POSES` | extra frames to compare at full size, and extra poses to test in Blender |
| `CONTRAST`, `BLUE` | shots that also need eye contrast or a blue iris |
| `inputs()` | extra files the film depends on |
| `check(play)`, `check_stems(events, stems)`, `review(play, movie, reports)` | your own tests of the scene, the sound and the finished movie. Raise an error to fail |
| `landmarks`, `check_eyes`, `check_mouth` | replacements for a face the standard checks can't read |

The eye check covers shots with one visible person and shots named in `PRINCIPAL`. Every speaker who is on screen must have their mouth in the picture while they talk.

`corner check N` tests the scene's logic, and `--deep` goes further. Put rules for contact, props that change hands, eyelines, sound sync and continuity across cuts in `preflight.py`, which [the scene checker's page](../../../tools/video_check.md) explains. `corner verify N` runs every check on the current movie. Corner already runs these checks when building the review movie, so you rarely need to run `verify` separately.

If you declare a crossing for a held prop, give it a small grip depth instead of leaving it out. A check that isn't declared can't warn you.

## The film's card

`EPISODE.md` is the film's card. `corner fork N` starts it and you finish it. The card stays with the finished film. The owner and planning agents read it later, so describe what the audience sees.

```markdown
# Part 26 • The Corner • Late Bus
Story • Two men wait so long for a bus that they move in. Then they hear that the stop has moved.
Cast • Marv (M, Pocket marv), Gus (G, Pocket javert) and the driver (D, Phonon Delia, heard only).
Wardrobe • NO PLANS TODAY shirts, black for Marv with his earpiece and white for Gus.
Ending • Neither man gets up.
Worth copying • bus stop, bench (staging.py stop); starting to speak and giving up, hesitation (cues.json nearly)
Setting • A bus stop at dusk. Original score "Four Minutes".
```

The title, `Story`, `Cast`, `Wardrobe`, `Ending` and `Worth copying` are required. Add up to three facts of your own, one to a line. At release Corner adds the movie's path, SHA-256, source commit, script, frames and running time, so don't type those.

**Worth copying** is how a later film finds what you built. List two to five things that another story could use, with semicolons between them, and leave out what only this joke needs. For each one, write

1. what the audience would call it, such as `wanted poster`, not the name you gave it in the code
2. after a comma, another word somebody might search for, such as `flyer`
3. in brackets, the file and the name of the function, table or cue that makes it

`corner reference find flyer` then leads straight to it. While the line is unfinished, Corner lists the biggest new pieces of your film to choose from. It refuses a line without second words or one that points at something your film doesn't have. The card isn't part of the movie, so changing it never starts a new render.

## Ready-made pieces

These live in `engine/` and are safe to use from any episode. `corner help pink_coupe` prints what a module says about itself and everything in it.

| Piece | How to use it |
|---|---|
| **The series shirts** | Nothing to write. Marv and Gus arrive in them, and Marv with his coiled earpiece. For other words, `from ensemble import shirts` and call `scope.plain(key + "front", shirts.artwork(key, "OTHER\nWORDS"))` after `men.upload(scope)` |
| **Other clothes**, when the owner asks | Name the man in `craft.CAST`: `tux` for Marv's midnight-blue tuxedo, or `marv` and `gus` for their old suits, all from `ensemble`. You then dress him yourself. `staging.fit` takes off a suit's crown and tie, and `tux.earpiece(batch, pose)` in `staging.details` adds the earpiece |
| **A shirt of your own** | For another colour or a moved print, name the man in `craft.CAST` as above, then use `shirts.fit(key, man)`, `scope.plain("jersey"+key, image)` and `shirts.printed(key, pose, packed)` after any tag shifts, with its `width` and `offset`. Your shader paints material -23. For black and white cloth, append `shirts.FABRIC` after `actors.glsl` and use `c = printedShirt(); return 2;` |
| **Hands you solve yourself** | `ensemble.hands` has named shapes: `rest`, `loose`, `flat`, `two`, `pinch`, `hold`, `cup`, `type`, `offer`, `wheel`, `lap` and `fist`. `touching` aims a fingertip at a point, `repose` re-solves the arm, `grip` tells you where the hand really ended up and `wrap` keeps skin outside a handle |
| **Sitting at a table** | `sit` and `surfaces` in `cues.json` do it. For a pose you solve yourself, call `ensemble.furniture.around(pose, tables, seat)`, with a `Surface(x, z, width, depth, height, turn)` for each, before the actor is built |
| **The pink coupe** | put `{"pink_coupe": "v1"}` in `assets.json` and `car=True` in [the ready-made stage](#drawing-the-scene). It has the brushed pink finish, clear windows and a shadow. `pink_coupe.Controls` steers, rolls and opens the doors. In a `stage` of your own, use `samplers=pink_coupe.SAMPLERS` and `episode=pink_coupe.shader()`, which paints the men too, add `pink_coupe.upload(scope)`, and `through_glass(..., readback=readback)` draws people behind the windscreen |
| **Riding in it** | `pink_coupe.fittings.ride(frame, driver=True)` seats a live actor with hands on the wheel. `belt`, `wipers` and `ticket` add the fittings. Draw the car with `cast=""` |
| **Marv's pistol** | `PROPS = {"pistol": marv_pistol.prop("moment.bang")}` draws it with its muzzle flash at each shot you name. In a `stage` of your own, also call `marv_pistol.upload(scope)`. `marv_pistol.SOUND` is the shot. The painted close-up `marv_pistol.draw(mesh, frame)` has the tuxedo sleeve built in, so with a shirt use the prop. `pistol_aim.place` points it, and `check_insert` proves that the line of fire is clear |
| **Signs, paper and phone screens** | `lettering.sign("FIRST NATIONAL", 1056, 188, "372331", "ffda8a", border="e6bf80")` paints a sign with the words as large as they fit. For anything with more on it, such as a newspaper, a certificate, a menu or a lock screen, start with `page = lettering.Page(680, 1400, "142139")`, then `page.text("12:05", 340, 338, "ffbd61", 185)`, `page.fit(words, box, color)`, `page.status("fff4dc", "10:47")` for the top row of a phone, and `page.draw` for shapes. Text that would run off the page is refused. `.grain(3)` gives the finished picture some tooth. Store it with `studio.scene(stop, maps=lambda: {"bank": sign.grain(3)})`, or with `scope.map` in a `stage` of your own, and `lettering.hang(m, "bank", 2.6, .46, [0, 2.4, .5])` puts it in the set |
| **A camera on a phone, a car or a walker**, such as a tracking shot, a dolly or somebody's point of view (POV) | `"with": "phone"` or `"follow": "car"` on a camera in `cues.json`, described under [cameras](#the-scene-file) |
| **The car radio and the engine** | `session.radio` and `session.engine` in `mix.py`, described under [Sound](#sound) |
| **Footsteps** | `footsteps.contacts({"G": play.curves["G"][:, play.columns.index("walk")]})` finds the landing frames, and `footsteps.shoe(rng, actor)` makes one step. Give `frequency` in Hz for a new actor |
| **People and traffic** | `upload=[street_life.upload]` in the ready-made stage, then `street_life.walker(...)` in `moving`, or `place(mesh, vehicle(kind, i), at)` with a tram, truck, van or car. `crowd` counts who is really visible |
| **Proving things don't touch** | `mesh_checks.separate(a, b, frame, label)` in a test. It reports how deep a crossing goes |

If you need a gesture or a prop that only this film uses, write it in your episode. Adding to the shared engine is [maintenance](MAINTENANCE.md).

## Adding a character

Put a module in `characters/` and name it in `craft.CAST` before you generate voices. It needs five functions, which `engine/registry.py` describes: `paint`, `cast`, `pose`, `build` and `dress`. Most new people borrow four of them from `ensemble.men` or `ensemble.women` and change the painting, the hair, the shape of the head and the clothes.

| Start from | It shows |
|---|---|
| [`part19/characters/press.py`](../../corner/part19/characters/press.py) | the smallest change: a different suit on Marv's figure |
| [`part25/characters/client.py`](../../corner/part25/characters/client.py) | new hair and clothes on the women's figure |
| [`part23/characters/resident.py`](../../corner/part23/characters/resident.py) | a new face shape, spectacles and a moustache |
| [`part19/characters/market.py`](../../corner/part19/characters/market.py) | a florist with a fringe, an apron and rolled sleeves |
| [`part24/characters/house.py`](../../corner/part24/characters/house.py) | two different people from one module |

Someone who is only heard still needs an entry. Borrow an existing one in `craft.py` and give it a number of its own. This is the driver from the examples above:

```python
from ensemble import men, women

men.SEED.setdefault("D", 1806)
CAST = {"D": women}
```

After designing a face, check it in motion and in the film's own light, not only in a still.

## Places to copy from

Released films keep their source in `../../corner/partN/`. Copy the part you need into your episode and adapt it. Never import from the archive, and expect to change names and light. Films up to Part 52 draw the whole stage by hand, because the ready-made one came later. Take a set, a prop or an effect from them and leave the rest to `studio.scene`.

Search before you build: `corner reference find "wanted poster"` names the file and the function behind it, for pieces from Part 37 on. The table covers older films.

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

For a whole film acted with cues, copy from [Part 28 rebuilt that way](../../../test/virtual_crew/README.md). It has five people at a table, a dish passed across it, three forks and 94 cues, and its only movement code is one camera move.

The [release history](history/README.md) says where to find older films.

## Reference clips

For an earlier design, including one requested in a later note, try `corner reference find "no plans today"`. The words can match more than one costume. Compare `corner reference frames 26 90,910` with `corner reference frames 28 287,342` for black and white versus green and red. The labels are master frame numbers. Confirm the version with the owner if the evidence leaves a real choice.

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
