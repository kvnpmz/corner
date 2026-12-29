# Directing

This is the reference for the filmmaking agent. Start with [the order of work](#the-order-of-work). Read [the rules](CONTRACT.md) for what must hold and [Making a good GIA film](FILMMAKING.md) for advice about every creative choice. For flags, exit codes and jobs use [the command guide](Commands.md).

Work in `/workspace/test/gia`. Run `./gia` where a guide says `gia`. Substitute the number the owner gave you for N. ID is a name from your own film. SHA is the full SHA-256 from that movie. Search by heading with `./gia help "Extra checks"` or by subject with `./gia help carry a tray`.

For a fresh attempt from a brief, use `./gia help --no-films Hands.Touching` or `./gia help carry a tray --no-films`. This searches the working guides, shared tools and house examples. It leaves out film sources and comparison reports. Ordinary help can show how someone else did it.

* **Making the film** · [Files](#files) · [Script and voices](#script-and-voices) · [The scene file](#the-scene-file) · [Looks, hands, props and walks](#looks-hands-props-and-walks) · [Movement](#movement) · [Drawing the scene](#drawing-the-scene) · [Sound](#sound)
* **Checking it** · [Look at your work](#look-at-your-work) · [Listen to it](#listen-to-it) · [Extra checks](#extra-checks) · [The film's card](#the-films-card)
* **What you can use** · [Ready-made pieces](#ready-made-pieces) · [Adding a character](#adding-a-character) · [Places to copy from](#places-to-copy-from) · [Reference clips](#reference-clips)

## The order of work

Read your `films/N/brief.md`. Follow [MASTER.md](MASTER.md) and any later notes from the owner. Keep the settled choices and exact lines. Start with the hardest thing to prove. A few frames, readings of one word or a small clip may settle it.

1. Once a brief is ready, `./gia fork N` claims this film. On a return visit use `./gia status N --resume --brief`. Never choose a number yourself.
2. Write `script.md`, `voices.lua`, the cast under `actors` in `scene.lua` and any guest registrations in `checks.lua`. Keep dialogue in script order. Make the alternatives with `./gia build N voices`. This command measures each new take. Inspect `./gia direct N takes` and `./gia direct N take ID`. Set `pick` and `why`. Use `./gia direct N takes --timing` before `./gia build N approve`. You choose and lock the recordings. Only the owner approves a movie.
3. Finish the scene, movement, sets, props, sound and checks. Try `./gia direct N check` and `./gia build N prep`. Repeat freely. `./gia direct N rehearse 0,30,60` draws those frames. `./gia direct N rehearse ID --captions` picks frames with subtitles from the named shot. `./gia direct N preview ID` plays one shot or gesture in a short movie with sound.
4. Run `./gia prepare N`. It commits just the film’s inputs and compiled edit. Run `./gia build N workprint` for the whole early cut with sound. Watch it. Check the risky moments. Change what needs work, then look again. `./gia direct N eyes ID` rechecks a face after changing the light or framing.
5. Run `./gia prepare N --candidate`. It needs the checked early cut. It records your changes and makes the full review movie with every required check. Wait for `RESULT ok` with no `state=running`.
6. Read the packet. [Look](#look-at-your-work) and [listen](#listen-to-it) to the whole movie. Ask for the fresh viewing, deal with problems, keep notes under the exact heading for this version and finish [the card](#the-films-card). Run `./gia gate N --sha SHA`. Show the owner the result and stop as [the rules](CONTRACT.md#before-the-owner-sees-a-movie) require. Only after the owner explicitly approves this full SHA-256 in chat may you follow [the release steps](CONTRACT.md#release).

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
| Review movie, fingerprint, subtitles | `out/candidate.mp4`, `out/candidate.sha256`, `out/candidate.srt` |
| Measurements, changes and remaining questions | `out/checks/review-packet.md` |
| What each round found | `./gia evidence N --history` |
| Earlier reviews | `out/versions/` |
| Comparison sheets and listening clips | `out/work/comparisons/` |

GIA delivers an approved copy into `masters/` without moving the film. Keep review evidence separate from trials. The gate can warn when a check folder grows large. Keep expendable scratch material out of evidence. If you run as root, leave your film with the owner before you stop. On this computer use `chown -R 1000:1000 films/N` for your film only.

**Look things up.** `./gia help directing` lists headings. `./gia help helpers` lists stage calls and choices, `./gia help hands` gives the module, `./gia help Hands.Touching` gives one function and callers. See [the shared map](../REPO_MAP.txt), or print it with this film’s own functions using `./gia workshop map N`. Searching is read-only.

**Lua.** Each film has its own Lua 5.4 state and each drawing worker has its own copy. It can read tables and functions from its folder and `house`. It cannot open files, ask the clock, load native code or use `os`, `io` or `debug`. Choose a seed with `rng(2601)`. Keep each frame independent. The engine does heavy work on whole meshes and sound buffers. Use `array{}` for an empty list and `{}` for an empty object. For names whose order matters, `ordered{"M",{}, "G",{}}` preserves that order and catches duplicate names. A Lua literal silently keeps the last of two identical keys. Lua lists start at 1. Frame numbers, samples and take picks start at 0.

## Script and voices

Here is a small working exercise called Late Bus. The seven blocks marked **Sample file** from here through [the card](#the-films-card) belong together. The studio tests actually run these blocks with fixed-length readings. The example deliberately leaves a long wait before Gus answers. It teaches the clock, sound, cast and set. A real episode needs a full story, activity during that wait, the opening exchange and Marv’s last rhyme from [MASTER.md](MASTER.md). Use your own film number and words. Never claim the example number.

**Sample file** `script.md`

```markdown
**M / minutes** It said 4 minutes.
**G / adopted** We live here now.
**D / moved** Stop's moved, gentlemen.
```

Write other screenplay notes however you like. Give each spoken cue one line with the speaker, a short unique name and the exact words. The words after the second `**` become the caption. Write numbers in figures and keep dashes out of the subtitle. Spell a figure out for the performer in `reads`.

M is Marv and G is Gus. C and F can use the earlier Claire and Nell figures. Give every other person a [cast entry](#adding-a-character), even if you only hear them. Here D is the driver.

**Sample file** `voices.lua`

```lua
return {
    voices={D="Delia"},
    lines={
        minutes={
            at=20, direction="Present the number as evidence",
            reads={"It said four minutes.", "It said... four minutes.", "It said, four minutes."},
            pick=1, why="The pause after said makes the number sound like evidence."
        },
        adopted={at=1410, direction="Calm, already at home", pick=0, why="No drop at the end."},
        moved={gap=20, direction="Flat, through a bus speaker", pick=0, why="Sounds bored."}
    }
}
```

* **Voices.** Marv has Pocket `marv`, Gus `javert`. Give every other speaker an English Phonon name. `/workspace/tools/phonon/say --list` lists them. Keep IDs the same across the script, cast and voices.
* **Readings.** Supply a `direction` for each line. A list of `reads` needs at least two. Without it GIA takes two readings of the caption. Each entry is text or a table with `delivery` for how to say it, `tag` to identify an alternative, `voice` to change a guest’s voice or `repair` to name a treatment. Changing a tag asks for a new take. The direction is a note about the performance. Use the words and punctuation of the read to steer it.
* **Timing.** Choose one of `gap` in frames after the previous line, `at` for a frame from the start of the film or `sample` for an exact sound sample. Different speakers may overlap only when the later line says `overlap=true`. A speaker cannot talk over themselves.
* **Picks.** The first reading is `pick=0`. Record your reason in `why`. The example choices show the form. Compare the real takes yourself.

`./gia direct N takes` lists length and level. An asterisk means the listener heard different words. `./gia direct N take minutes` gives pitch, transcript, pauses, word starts and listening clips. Starts can come from the listener or an estimate based on pauses and syllables. Frames within a take count from the trimmed recording. The clips in `out/checks/night/` include a fifth of a second of silence at each end.

Two readings with different tags can come back with exactly the same sound. If they seem alike, compare their `sha256` values in `./gia direct N take minutes --json`. Matching values mean the recording is identical. If you still need another reading, add an alternative with different phrasing or punctuation and keep the earlier takes.

`./gia direct N takes --timing` places the current picks before locking. On this list an asterisk means take zero is standing in. Both commands leave your choices and recordings alone. After you pick through a given line, look for its **film frames**. A sound can start partway through a picture. Simply adding a word’s take frame to the first picture of the line can be off by a frame. Tie an important action to the word and listen.

**Shorten a pause.** Find a quiet stretch in the reported pause. Add a new entry such as `{tag="threat-0",delivery="Same words as the original read.",shorten={28,68}}`. Copy the actual tag and delivery of the take you want to shorten. The default tag is `ID-index`. This removes take frames 28 to 67 with short fades. Audible cuts are refused. Run voices again, compare, choose and lock. The older rest edits table uses 10 ms units.

**Repair one take.** Give the read a `repair` name and provide `repair(id,name,raw)` in `checks.lua`. It gets a mono buffer at 48 kHz and returns a new one. Change the name whenever the work changes. Keep `shorten` and a custom repair separate. The older Part 25 turned a spoken line into a sung one this way.

Keep both recordings when you shorten a pause or repair a take. The next preparation repeats the edit on the original and checks it against your choice. GIA includes both files among the [rebuild copies](MAINTENANCE.md#models-voices-and-textures). A new reading of the same words won’t recover the performance.

**Updating Marv.** Hear the uncut read again before reusing old cuts and treatments. GIA records Marv’s approved dry voice directly. The treatment can speed up a slow reading by up to 7 percent. Apply it once. The current cache prefix is `pocket-marv-atlanta-clear-v1-`. Keep the old takes. Unchanged Gus readings can be reused. If “Gus” comes out like “guys”, try a period after it in the delivery. Keep the caption intact. After locking, check the cues, mouths and mix before rendering.

**Try a line before claiming a film.** Work inside GIA. Choose unused scratch names and keep them separate from the take library.

```sh
. ./.env
/workspace/tools/pocket-tts/say marv "It said four minutes." .build/tmp/bus-test.wav
/workspace/tools/phonon/say Delia "Everybody off." .build/tmp/driver-test.wav
./gia listen .build/tmp/bus-test.wav --local
```

On one scratch recording Nano heard “So four minutes.” A different reading or the full line in context can settle which words are audible. A transcript alone cannot.

A film without speech returns `{silent=true, lines={}}` in `voices.lua` and keeps the dialogue file empty. Run voices and the take lock once even then.

## The scene file

The cast, cameras, cuts, movement and timing go in `scene.lua`. Count from frame 0. At 30 pictures per second, a shot starting at 0 and ending at 60 shows frames 0 through 59. Frame 60 belongs to the next shot. Lua reserves the word `end`. Write it as `["end"]` when it is a field name.

**Sample file** `scene.lua`

```lua
local scene = {
    version=1, title="Late Bus", ["end"]="line.moved.end+45",
    marks={sign={-1.3,1.9,.4}},
    actors=ordered{
        "M", {sit={-.29,0,0},idle="calm"},
        "G", {sit={.29,0,0},idle="still",tempo=.9},
        "D", {}
    },
    cameras={
        bench={0,1.2,3.7,0,.9,0,34},
        gus={from={.5,1.3,1.6,.35,1.15,0,30},
             to={.4,1.3,1.3,.35,1.15,0,30},curve="ease"}
    },
    shots={
        {id="wait",at=0,visible={"M","G"},camera="bench",set="stop"},
        {id="reply",at="line.minutes.end-4",visible={"G"},camera="gus",set="stop"},
        {id="home",at="line.adopted.start-8",visible={"M","G"},camera="bench",set="stop"}
    },
    actions={
        {"reads","M","look","line.minutes.start-6",{to="sign"}},
        {"hurt","M","feel","line.minutes.end-10",{mood="hurt",strength=.6}},
        {"asks","M","look","line.minutes.end+12",{to="G",manner="slow"}},
        {"nearly","G","almost","shot.reply.start+16"},
        {"swallow","G","blink","cue.nearly.peak+12"},
        {"answers","G","look","line.adopted.start-6",{to="M",manner="sidelong"}},
        {"slump","M","settle","line.adopted.end+14",{values={bx=6}}},
        {"twice","G","phrase","shot.home.start+20",
            {channels="pitch",keys={{-8,0},{0,6},{5,0},{10,4},{18,0}}}}
    }
}

function scene.base(who,f,events,speech)
    if who=="G" then return {bz=1.2*sin(2*pi*f/96)} end
end

return scene
```

**Time.** A time is a frame number or an anchor in the film. Use `line.minutes.end-4`, `shot.reply.start` or `cue.nearly.peak+12`. A line, shot or cue has a `start` and `end`. A cue has a `peak` too. A cut can follow a word as takes change. `word.minutes.4` names the figure in the script. With a repeated word, `word.reply.that.2` means the second “that” in the line named reply. Add `moments={pop=312}` and use `moment.pop+4`.

A cue’s start and end count only the visible part. A look taking four frames to reach frame 2 has already begun at frame 0. `cue.face.start+30` then means frame 30. The eyes still get all four frames. Use `when("cue.nearly.peak")` in code after the cut has been resolved.

The film’s end gives the total frame count. Run `./gia direct N check` after changing a take or a cut. The full story including its silent ending must fit 1,500–1,800 frames, 50–60 seconds.

**Actors.** List everyone seen or heard. `sit` and `stand` take X, Z and the turn in degrees. `idle` gives a resting motion. `tempo` scales gesture speed, `strength` scales motion and `rest={yaw=-8}` sets a continuing pose. See [looks and hands](#looks-hands-props-and-walks). `D={}` is enough for the offscreen driver if you also add this registration.

**Sample file** `checks.lua`

```lua
local checks={
    cast={M="shirt",G="shirt",D={adapter="women",seed=1806}},
    hidden={reply="Gus watches Marv finish the question outside the frame."}
}

return checks
```

**Cameras.** Give seven numbers. The first three place the eye in metres, the next three say where it looks and the last gives the vertical angle of view in degrees. A smaller angle is a longer lens. Give `from` and `to` for a move and `curve="linear"` for a steady one. Add `at="word.minutes.4",over=24` to hold until the word and land 24 frames later. You can give the arrival with `["until"]` and either `at` or `over`. Both ends stay in the shot. The first and last pictures are the defaults. For a custom lens, put `close="lua"` under `cameras` and return `eye,aim,angle` from `scene.camera(f,shot)`.

* `{with="phone",from={0,.01,.24,0,0,0,42}}` rides with the phone and turns with it. Both points are in its axes. For Gus’s view try `{with="G.nose",from={0,.03,.02,0,.03,1,60}}`.
* `follow="car"` travels with the car without turning with it. Use ordinary world coordinates for the first picture. With `share=.3` it covers part of the distance and falls behind. At `share=0` it stands still and turns to follow the car. Walking bob is smoothed. Set `steady=0` to keep every bump.
* Both can move closer using `to` and the same timing fields. To move a prop in code use `props={car="lua"}` and return a point and rotation from `scene.prop(name,f)`. Inside an attached camera use `prop_at("car",f)`.

**Shots.** Give shots and actions different IDs, even when they refer to the same beat. A shot lasts to the next one. Draw just the people in `visible`. GIA checks that they appear. Use `array{}` for an insert with no people. `set` selects the place. `action` is a note for you and your code.

**Holding still.** If nothing visibly changes for a second or more GIA names the frames to check. A blink or breath counts. If the hold is intentional, give the shot `hold="Nobody dares to answer."` or mark part of the shot with `hold={why="Nobody dares to answer.",from="line.minutes.end+10",to="shot.reply.end"}`. The reason appears in the packet. If the scene moves but the movie freezes, the check still fails.

**Subtitles.** GIA draws the exact script words at the recorded times. Normally the lower edge sits 1,000 pixels down a 1,280-pixel picture. Set `subtitles="high"` on a shot or put a number from 240 to 1040 there. The caption breaks after a sentence with a pause or when it would need more than two lines. To choose a break put `subtitles={moved={"Stop's moved,","gentlemen."}}` beside `shots`. The parts must reproduce the exact words.

A caption keeps the height of the shot where it starts. If the line starts at a table and lasts five frames into a close-up, change `subtitles` on the table shot to move it off a face in the close-up. Check both sides with `./gia direct N rehearse table,close --captions`. The next caption to start in the close-up takes that shot’s height.

Use `./gia direct N shot ID` for the captions and frame numbers. GIA warns if a subtitle covers an eye-to-lip region and suggests a free height. Check hands and props yourself. The file `out/candidate.srt` keeps the timed words for separate use.

**Gestures.** A row has a name, actor, action, frame where it peaks and optional settings. Try `./gia direct actions` for the current list.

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

Every gesture takes `strength`. Except for `phrase` you can adjust `rise`, `hold` and `fall` in frames. Use `["until"]` for a named time in place of hold, or `hold="end"` to stay there. Angles are in degrees. Face values run from 0 to 1. If two gestures move the same channel at the same time, the later one must say `blend="add"`.

Once the takes are locked use `./gia direct N check` to solve the edit in memory, `./gia direct N shot ID` for one shot and `./gia direct N actor M` for Marv’s performance.

## Looks, hands, props and walks

Give the action a name and choose when the eyes arrive, the hand touches, the dish comes to rest or the walker stops. GIA works out the necks, elbows, balance and contact. For example, these fields of a scene fit together.

```lua
{
    marks={door={1.5,1.5,-2}},
    surfaces={table={0,0,1.4,.9,.75}},
    props={
        dish={at={.2,.75,.1},solid={cylinder={.1,.04}},spots={potato={0,.08,0}}},
        phone={at="G.pocket.R",solid={box={.07,.15,.01},at={0,-.075,0}}}
    },
    moments={rings=160},
    actors=ordered{
        "C",{sit={.3,.75,180},idle="calm"},
        "G",{stand={1.6,-1.8,0},idle="still"}
    },
    actions={
        {"proud","C","feel",0,{mood="warm"}},
        {"eyes","C","look",10,{to="dish.potato"}},
        {"hold","C","hand",20,{side="L",to="dish",grip="rim",["until"]="cue.offer.peak"}},
        {"offer","dish","move",52,{to={.2,.75,-.2},over=30}},
        {"arrive","G","walk",120,{to={.9,.2},face="door",gait="stroll"}},
        {"notice","G","look",100,{to="C",["until"]="moment.rings"}},
        {"grab","G","hand","moment.rings+10",{side="R",to="phone",grip="card"}},
        {"his","phone","move","cue.grab.peak",{with="G.R"}},
        {"show","G","hand","cue.his.peak+20",{side="R",pose="show"}}
    }
}
```

| Cue | What happens | Settings |
|---|---|---|
| `look` | Eyes go first, head and shoulders follow. The eyes hold the target as everybody moves. | `to` a person, prop, mark, a part such as `C.mouth`, a point or `{left,up}` in degrees. `manner`, `miss`, `cheat` |
| `feel` | A mood settles on the face and posture. | `mood`, `strength`, `values`, `over`, `life` |
| `hand` | A hand reaches, holds on as the object moves, or strikes a pose in the air. The person leans as needed. | `side` L, R or both, `to` with `grip`, or `pose`. `rise`, `fall`, `arc`, `lean` |
| `move` | A prop moves, turns or joins a hand or another prop. | `to`, `turn`, `with`, `by`, `over`, `curve`, `arc` |
| `walk` | Each foot stays where it lands. | `to`, `via`, `face`, `gait`, `over`, `keep` or `leaving` to start on that frame |
| `place` | Change position at a cut, sit down or stand up. | Give the actor an initial `sit` or `stand`. Supply the new one with a heading. Use `over` for a visible change. Only `sit` takes a `seat` height. |

`./gia direct actions` lists the manners, moods, grips, poses, gaits and settings. `["until"]` ends a look, mood or hold and returns to what went before. After several moves of a hand, let go with `{side="L",to="hang"}`, `lap` or `table`.

**Holds.** `./gia help holds` prints the prop and cue rows for a phone at the ear, a two-handed pistol, a dish passed across a table, a hinged lid and a carry. These also work with your own `scene.base` and `scene.prop`. A box at `G.front` needs a solid. One cue supports both sides, `{"carry","G","hand",0,{side="both",to="box",grip="under",rise=0}}`. Nudge a grip in the prop’s own metres with `offset={0,-.018,.001}`. Adjust `wrist`, `palm`, `fwd`, `elbow` and `shape` for finer control.

**Letting go.** A cut does not reset a hand or a look. Suppose a finger rests on a phone, moves for a tap with `["until"]`, then returns. It goes back to the phone. Moving the phone out of sight can pull the hand with it. To finish the handoff, give that hand a new cue without `["until"]`, for example `{"free","G","hand","cue.offer.peak+8",{side="L",to="hang"}}`. If a reach fails hundreds of frames after the exchange, look back to the last cue for that side that had no end time.

A phone that fits at the ear can pass through the cuff when the actor lowers it to read. Turn the wrist and fingers for the new angle. Rehearse the lift, the reading position and the way down with `--contacts`. Check that the fingers still touch the case and the sleeve stays clear. Look from the movie camera as well. A hand can reach the right place and appear to come out of the side of a hollow cuff.

**Sitting and standing.** `{"up","G","place","word.minutes.4",{stand=true,over=30}}` finishes on the word and starts a second earlier. `sit=true` reverses it. The two positions are 38 cm apart. Give coordinates for a particular chair with the same heading, standing 15–55 cm in front of the seat. Set `seat` when sitting to change the height. Free hands go between lap and sides unless you set `hands`. Give walks and seat changes separate time.

**People.** Give `{x,z,heading}` in metres and degrees. Heading 0 faces +Z and 90 faces +X. Hands rest on the table, in the lap, at the sides or where `hands` says. An `idle` adds breath, small sways, blinks and nods on stressed syllables. A shot’s `hold` stops them. `life=0` on a `feel` stills one person. When a look hides an eye from us, `manner="sidelong"` leaves most of the turn to the eyes. `cheat=14` stops 14 degrees short.

**Turning with something in hand.** A look moves the shoulder too. After changing `whole` to `turn` to show more of a face, check where the hand lands. In one test the wrist fell 33 mm short of a phone. Bringing the phone 5 cm closer worked. So did keeping `whole` and moving the camera to see the face.

**Looking up.** When a seated man looks up at a standing one, the pupils can disappear under his lids. The gaze check can still be right. Inspect the first frame and the held look from the film camera. Try giving more of the turn to the head with a larger `share` and a smaller `free`. Check that the pupils are visible and the gaze still lands.

**Shirt and trousers.** Watch the waist on the side that folds when someone leans over. A strong turn of the shoulders while the hips stay put can bring a triangle of trousers through the shirt. Check the frame of the deepest lean and the edges of the picture during the move. Try a smaller twist or turn the whole person. Recheck feet, face and reach after a change.

**Someone walked behind you.** A look at another person remembers the direction they went around you, even in an earlier shot. If your actor turns the long way or the check reports a very large miss, look back at that walk. Once the other person has stopped, use `./gia direct N where 225` with a frame in the new shot. Try the final position of their eyes as a fixed point, for example `to={.793,1.709,1}`. Check the miss and the picture again. Use a moving target if the eyes must follow someone still walking.

**Props.** An `at` can name a point, a mark, another prop’s spot or a hand, pocket or other part of a body. `G.front` is the front of Gus’s jacket. The plain shape of a `solid` stands on the prop’s own origin. A box takes width, height and depth. A cylinder takes radius and height. Put places on it to touch or look at under `spots`. A hand holds on until its next cue. The prop leads and the hand follows. Move the prop. After `with="G.R"` the hand leads.

Draw each prop at its own origin in `set.lua`. Name its drawing under `props`, as in `props={dish=draw_dish,phone=draw_phone}`. Each function gets the mesh and frame. Set `set="kitchen"` on the prop in `scene.lua` to keep it in one place. The stage then places it in the picture. To control drawing order give an ordered list of pairs, `props={{"phone",draw_phone},{"dish",draw_dish}}`.

**Your own touch.** Change the numbers of a cue directly, as in `{to="C",manner="slow",share=.4}`. Or name a version of your own under `manners`, `moods`, `idles`, `grips`, `poses` or `gaits` in `scene.lua`. Read the live tables with `./gia help house/acting.lua`, `./gia help house/business.lua` and `./gia help house/footwork.lua`. An unusual prop can have `at="lua"`. Return its position and rotation from `scene.prop(name,f)`. Use `when("moment.rings+4")` for timing. For finer acting, start a custom `set.pose` from the solved body. See [Movement](#movement).

**Choosing the numbers.**

* In a turn, `eyes`, `lag` and `head` are frames for the eyes’ move, the pause before the head follows and the head’s move. `share` and `body` divide the angle between head and shoulders. `twist` limits the shoulders. `free` is the angle the eyes can cover unaided. `dip` lowers the chin mid-turn. `already=true` has the turn finished on the cue.
* In a mood, smile and brow run roughly from −1.2 to 1.4. `tilt` leans the head towards the right shoulder, `pitch` lowers the chin and `bx` leans forward. In an idle, breath and sway are degrees. Period and blink are seconds. Drift moves a head slowly as it holds a look. Nod scales the beats on spoken words.
* In a grip or pose, the axes run towards the middle of the body, up and away from the shoulder. On the body itself, up means out of the skin. `shape` and `point` name the hand and the part touching. The fingers point along `fwd`. The palm faces `palm`. `where` is top, rim, side, axis, under or origin. `sink` lets skin press into the prop by that many metres. `elbow` says where the elbow points. `pivot=1` lets a hinged lid turn in the fingers. In a fixed grip, wrist, fingers and palm are given for a left hand in the prop’s axes. `flip` makes the right one. In a pose, wrist is metres from the shoulder in the chest’s axes.
* In a walk, speed is metres a second, step is metres between footfalls and lift is the height of the foot. Bob and sway move the hips. Swing moves the hands. All three are metres. Lean is degrees forward at speed. Crouch lowers the hips in metres.

**What the checks see.** A one-frame miss can slip through.

* For a look, GIA tries up to four settled frames per visible shot. It skips hidden shots, eyes outside the picture, angular directions, released looks and deliberate misses.
* For reach, it tries up to five visible frames per hand contact and nine per foot per walk. A wrist can reach its mark while a fingertip misses.
* A sweep can check different pairs on different frames. GIA checks active hands against heads, and held, drawn props against the holder’s head and clothes. It checks a hand against a steadily held prop every 15 frames. A touched prop without a drawing gets a warning.

Inspect the exact frame for a crucial glance, handoff or landing. Add [a check](#extra-checks) that would catch a mistake there.

## Movement

The `scene.base` function in Late Bus gives Gus a little rocking movement. `base(actor,f,events,speech)` can return a table of offsets to add, a complete row of numbers in the order below, or nothing. Keeping to named offsets is easiest. A placed figure begins from `sit` or `stand`. With neither, the row starts at zero with the hips on the floor. Supply a base if you need to see that person.

`ease(u)` smooths a fraction and stays between 0 and 1. `ease(f,when("cue.offer.start"),when("cue.offer.peak"))` does the same between two times. Use `mix(a,b,u)` for an interpolation. The globals `sin`, `cos` and `math.pi` work on radians. The rotations `rx`, `ry` and `rz` take degrees. `vec(x,y,z)` gives a double-precision vector. `mat(rows)` gives a 3 by 3 matrix. Use `*` for a transform, `length`, `norm`, `dot` and `cross` for vectors and `slerp(a,b,u)` to turn one rotation towards another. See `gia help maths` for ranges, pulses and keys.

| Columns | Meaning |
|---|---|
| `x y z` | where the hips are, in metres. +Y is up and an actor faces +Z |
| `bx by bz`, `pitch yaw roll`, `hips` | rotation of the upper body, the head and the pelvis, in degrees |
| `jaw fric round wide` | the mouth, filled in from the recording |
| `smile blink brow`, `gazeX gazeY` | face, and eye direction in degrees |
| `seat` | 1 sitting, 0 standing |
| `lx ly lz`, `rx ry rz` | where the left and right wrists are, in metres |
| `lopen ropen`, `lcurl rcurl` | how open each hand is and how curled its fingers are |
| `walk step` | which foot is lifted and how far apart the feet are |
| `cradle load` | arms carrying someone or something, from Part 16 |

The exact full order is `x y z bx by bz pitch yaw roll jaw fric round wide smile blink brow gazeX gazeY seat hips lx ly lz rx ry rz lopen ropen lcurl rcurl walk step cradle load`. Leave the four mouth values to the recording. The crew adds the performed gestures and solves hands, gaze and walking. Start from `d.crew(actor,f)` inside a custom `set.pose` so those results survive. Outside the pose override use `d.pose(actor,f)` for the finished body. In both cases `d` is `require("house.drawing")`.

Hooks must return the same answer whenever a frame is requested. One worker may see frame 12 before frame 0. Save ordinary numbers and tables. Handles for meshes, poses, paintings and sound buffers expire after their call.

## Drawing the scene

Write a function that fills a mesh and give it to the shared stage. For Late Bus it draws the ground, wall and bench. The stage supplies the people, the painted surfaces, illumination and soft contact shadows.

**Sample file** `set.lua`

```lua
local function stop(m)
    m:quad({{-4,0,3},{4,0,3},{4,0,-2},{-4,0,-2}},"9a7f6a","plaster",{6,4})
    m:quad({{-4,0,-2},{4,0,-2},{4,4,-2},{-4,4,-2}},"c99a6b","plaster",{5,3})
    m:box({0,.41,-.08},{1.5,.06,.45},"6d4630","elm")
    for _,x in ipairs{-.60,.60} do
        m:box({x,.19,-.08},{.06,.38,.36},"554235","elm")
    end
end

return {sets={stop=stop},light="evening"}
```

**Build in metres.** The first argument of `m:box` is the centre, the second the full size. Give `m:quad` four points anticlockwise as seen from the front, the colour, texture and optional repeats. `m:ball` takes a centre and one radius or three. `m:tube` takes a path of points and either one radius or a list of radii. Colours can be six hex digits. Give each surface its texture. For a group such as a chair use `m:at(pos,ry(20),function(m) chair(m) end)`. Put a rigid object that repeats under `m:part("chair",chair)` to build its vertices once. Use a different name for each different shape or colour. See `./gia help helpers` for the argument order and `./gia help drawing` for more.

**The ready-made stage.** Pick the functions for the set, the light in each place, the car outside and the door that opens. This example assumes you have drawn `bank`, `street` and `door`.

```lua
local d = require("house.drawing")
local set = {
    sets={bank=bank,street=street},
    light={bank="inside",street="evening"},
    car={street={pos={-1.2,0,.5},rot=ry(20)}}
}

function set.moving(m,f)
    if d.shot(f).set=="bank" then door(m,f) end
end

return set
```

| Field in `set.lua` | What to supply |
|---|---|
| `sets` | One function for the whole film or a table by set name. Each gets the mesh. Build fixed scenery here. |
| `props` | Drawings for the objects in the scene. The stage takes care of position and rotation. |
| `light` | A preset, your own light, or a table by set as above. The presets are `day`, `street` for a day between tall houses, `evening`, `night` and `inside`. |
| `car` | `true` parks the coupe at the origin. For a drive give a function of the frame that returns `{pos={0,0,z},controls={travel=z}}`. Return nil to leave it out. You can see through the glass. `omit={"glass_L"}` opens one window. `glass=false` removes all the panes. |
| `moving(m,f)` | Draw the door, traffic, passers-by or anything else that moves. |
| `extra(f)` | Return a list of soft shadows under objects or furniture, such as `{d.shadow({0,.75,.1},{.16,.09})}`. Give the bottom centre, horizontal radii and optional strength and heading. |
| `maps()` | Pictures by name. For a paper sign use `local p=d.page(450,160,"ffeab8")`, then `p:fit("BUS",{20,20,430,140},"722431")` and `return {sign=p:grain(3)}`. Use `"sign"` as the texture. `p:image()` leaves out the grain. `street=true` lets you use the shared street maps. |
| `pose(key,f)` | A finished body. Start from `d.crew(key,f)`. |
| `details(key,m,p)` | Draw on a person after posing, for something worn or held. `p.P["wrist.R"]` is the right wrist. |
| `paint`, `values(f)` | A shader file and the values it needs for this picture. |

**A light for this story.** The place, colours and light make a film its own. The same street looks different in warm sunlight and mist. Try these two starting points, then mix your own. `./gia help house/lights.lua` shows all five presets as they are today.

```lua
local lights = require("house.lights")
local function light(base,changes)
    for k,v in pairs(base) do
        if changes[k]==nil then changes[k]=v end
    end
    return changes
end
local golden = light(lights.evening,{
    cool={.50,.42,.42},warm={.92,.58,.22},sky={.96,.74,.44},haze={.93,.66,.38,.6}
})
local misty = light(lights.day,{
    cool={.60,.65,.70},warm={.17,.16,.14},sky={.66,.71,.75},haze={.66,.71,.75,.75},far={4,38}
})
```

* `cool` is what reaches everything in the shade. `warm` adds sunlight on faces turned towards the sun. The red, green and blue components run from 0 to 1. Together the two lights add to a little over 1 in daylight and about .75 at night.
* `sun` is the direction of the sun or main lamp in X, Y and Z. `sky` fills the empty background. `haze` gives a colour and how much of it hides the distance. `far` gives the two distances in metres where that starts and finishes.
* `car` tints the pink coupe. Set `street=1` in the light to let the houses opposite shade the lower walls.

**Paint of your own.** The default material takes the light of the place. Material −1 keeps the colour as given, good for a lit screen. On a box the material follows texture and scale, as in `m:box(pos,size,"e0d8b2","elm",1,60)`. Use 60 or higher for a new material. Put its paint in a `.glsl` file next to `set.lua`. `c` is the colour, `n` the way the surface faces and `pos` the place. Return −1 for a finished colour. Pass other surfaces to `stagePaint`.

```glsl
uniform float flash;
int episode(int id, inout vec3 c, vec3 n, vec3 v, vec3 loc) {
    if (id == 60) { c *= stageLight(n)*(.9 + .1*sin(70.*pos.y)); return -1; }
    int mat = stagePaint(id, c, n, v, loc);
    c += flash*vec3(.8, .5, .2);
    return mat;
}
```

Set `paint="bank.glsl"` and give `set.values(f)` the line `return {flash=(f==when("moment.bang")) and 1 or 0}`. `stageFar(c)` adds haze. `contactShade(pos)*carShade(pos)` gives shadows. The flash after `stagePaint` can reach the set, car and other faces. Marv’s face and the clothes have their own light.

**Custom staging.** Keep materials 10–29 for people and 40–59 for the coupe. Pass the people through the shared actor paint or you may see false colours. `artist` is 0 for Marv, 1 for Gus and from 2 for others in cast order. `anchor` and `speech` place the light on the chest and shade the open mouth. `cabin` is 2 for people and 0 for the set. The studio builds the layers, runs the workers and reads the pictures back. The film supplies the functions above. A new drawing path belongs in the shared engine. Give a reason in the film’s notes if a shot needs something the shared stage cannot do. Keep the cut and lens in `scene.lua`.

**After any edit** try `./gia direct N rehearse 0,14,55`. It can run beside a build. Before take lock add `--draft` to use the audition clock with take zero for undecided lines. A short silent study can use an empty script and `return {silent=true,lines={}}` in `voices.lua`. Only the sheet is saved for rehearsal. `./gia direct N trial` then checks eyelines, faces, overlapping shapes, `checks.check` and the `test_` functions. It reports problems together. For `checks.constraints` run `./gia check N` after prep. A folded napkin can press on the steering wheel while the point you chose on the top fold is still a centimetre away. Check both the overlap and the distance to the part that should touch.

## Sound

GIA places the voices. Add everything else in `sound.lua`. The bench creaks nine frames before Gus answers. The expressions below act on whole sound buffers.

**Sample file** `sound.lua`

```lua
local mix = {gain=0}
local position = {M=-.075,G=.075}

function mix.levels(e)
    return {pan=position[e.speaker] or 0}
end

function mix.design(s)
    s.fx("room",{db=-49})
    s.fx("traffic",{at=30,seconds=4.1,db=-43})
    local t = s.clock(.25)
    local turn = 2*math.pi
    local creak = s.sin(turn*310*t + 6*s.sin(turn*19*t))*s.exp(-14*t)
    s.add("foley",creak,{line="adopted",frame=-9,db=-30,pan=.3})
end

return mix
```

* **House sounds.** `s.fx("cloth",{at="cue.offer.peak-9",db=-43,pan=.1})` follows a cue. Use `room` to the end of the film or `traffic` for atmosphere. The foley choices are `knock`, `cloth`, `paper`, `click` for a switch, `latch` for a catch or a handle and `door` for a car or house door shutting. Set `seconds` or `["until"]` for length. Set `fade` in seconds for edges and `seed` to keep the same texture when you move it.
* **Your own sound.** `s.clock(seconds)` gives time in seconds for each sample. `s.air(rng(416),n,low,high)` gives n samples of filtered noise. `s.raw("media/bell.wav")` reads a recording that belongs to this film. `s.time(x)` gives a clock the length of x. Use `#x` for its length in samples. Keep sample arithmetic on whole buffers. There are 1,600 samples per frame at 48 kHz.
* **Placing it.** `s.add("foley",x,{frame="cue.offer.peak",offset=200,db=-32,pan=.1,fade=.005})` plays mono or stereo 200 samples after that cue. With `line`, use a numeric frame relative to the line’s first sample. Without `line`, count from the start of the movie. `when("cue.offer.peak")` gives the frame. Set `db` on every added clip. A negative pan goes left.
* **Layers.** Only voices in `dialogue`. Put echoes and tails in `atmosphere`, actions in `foley` and music in `music`. The lines are in `s.events`. Each has `id`, `speaker`, `text`, `startSample` and `endSample`. The whole film lasts `s.samples` samples. Use `s.stem("foley")` for the raw stereo layer. The functions `set`, `multiply`, `overlay` and `saturate` can work on a range of samples.
* **The owner’s music.** Name a track in `library/music` without copying it into your film. GIA records which one it uses. `s.radio("music/neon_drive.wav",{at="moment.on",db=-33})` starts a radio in the scene. That level is for silence between lines. `under=.6` keeps six tenths of the sound during speech. `start` chooses a second in the recording. Earlier films start `neon_drive.wav` at the beginning and `skyline_car.mp3` on a downbeat at 19.26 or 20.46 seconds.
* **Distance.** Use `heard="near"` for a small nearby speaker, `"muffled"` behind glass or a wall, `"distant"` far off or down a phone, or `"full"` for the record itself. In that same options table, `["then"]={{"moment.shut","muffled",-40,20}}` takes 20 frames to put the sound behind glass while the song keeps its place. Leave off 20 to change on the cut.
* **Starting the car.** `s.engine({at="moment.catch",key="moment.key",leave="moment.go",db=-27})` strains from `key`, catches at `at` and idles. From `leave` it pulls away. Use `heard` and `["then"]` as for the radio.

**The voices.** GIA treats the dry take. A custom `mix.process(e,x)` replaces that step and must keep its length. Start with `local a=require("house.audio")` in the file and `local y=a.speech(x)` in the function. Work from y and return the result. `mix.levels(e)` can return `{db=-17.5,pan=.075,fade=.002}`. In the example `e.speaker` selects the voice’s position on the bench. Marv is a little left of centre, Gus a little right and the bus speaker in the middle. Use `e.id` to change just one line. Footsteps use `step.actor`. `mix.reflection(s,e,x)` adds the room’s answer to a voice. `gain` sets the level into the final limiter.

**Examples.** The phone in [Part 56](../films/56/sound.lua) uses `filt` for a band, `shelf` for brightness and `peak` with `gaussian` to soften the loudest moments. `interp` makes a volume curve from times and gains. `resample` changes a buffer’s length. For other calls see `./gia help audio` and [the existing designs](#places-to-copy-from).

Measure after `./gia build N prep`. The finished mix must land between −16.5 and −13.8 LUFS with peaks no higher than −1 dBTP. Adjust `gain` and measure again. Check the encoded movie by ear too.

## Look at your work

| To see | Use |
|---|---|
| one shot or gesture, moving, with sound | `./gia direct N preview ID` |
| any frames of the scene as it is now | `./gia direct N rehearse 0,14,40:80:10,table` |
| compare grips or poses | `./gia direct N rehearse 75 --try 'grab={"offset":[0,-0.018,0.001]}' --contacts` compares the original v0 and a change. Repeat `--try` for independent changes to a cue ID or `props.NAME`. Each replaces the named fields. After `--try` give a cue or prop name and a JSON object, even though the file is Lua. Raw overlap in mm includes steady grips. Zero can mean a gap. Inspect the picture too |
| check a camera move | `./gia direct N rehearse wait --motion` scans a shot or `START:END` within one shot, up to 240 frames at draft size. It shows the biggest change and warns above 25 using the film's brightness test. The final encode can differ |
| lettering, props or hands behind subtitles | `./gia direct N rehearse table --captions` samples each caption and both sides of each cut |
| eye colour after encoding | `./gia direct N eyes table,reply` after a change to a flagged shot |
| the same frames through another camera | add `--lens X,Y,Z,X,Y,Z,FOV`, once for each camera to try |
| where eyes, hands and props are, and who looks at whom | `./gia direct N where 14,55` |
| the whole film early | `./gia build N workprint` |
| every shot at a glance | `./gia review N --overview --sheet` |
| the frames of one shot | `./gia review N --shot ID --sheet` |
| any run of frames, last one excluded | `./gia review N --frames 90:111:2 --sheet` |
| one frame at full size | `./gia review N --frame 105` |
| a detail | add `--crop X,Y,WIDTH,HEIGHT` to `rehearse`, `--shot` or `--frames` |
| the fastest and slowest movement | `./gia review N --motion --sheet` |
| trembling and flicker | `./gia review N --jitter --sheet` |
| what changed since the last review movie | `./gia review N --changes --compare previous --sheet` |
| broken arms, hands and clothes, with fresh eyes | `./gia look N` |

`review` looks at the review movie. For the early cut, add `--movie films/N/out/work/early/night/workprint.mp4`. A preview also writes a contact sheet and a motion report beside its movie.

The early cut is 360 pixels wide, without smoothing. Judge story, timing, staging and sound on it. Judge faces, hands, small props and anything the audience must read at full size.

Watch a pass with the sound off. At each change of speaker, see whose mouth is moving when the new subtitle appears. If a reaction shot gives the answer to the wrong person, try letting us see the speaker start the line before you cut away.

If `large_changes` names a frame inside a shot, look at the frame before it too. This check can stop a build before it writes a new movie. In that case the workprint on disk can still be the previous one. Run `./gia direct N rehearse wait --motion` with the named shot to see the current movement.

The moving thing may be steady in the centre while a patterned tablecloth races underneath it. Try tracking less and letting the thing travel through the shot. A bright sleeve filling a dark close-up can do the same. Give the movement more frames or try a wider view. Check at both sizes.

Frames can be numbers, ranges and the IDs of shots, mixed as you like. A sheet holds up to sixteen, and `--page 2` shows the next sixteen of a movie. It is never larger than about 720 by 1280 pixels, because every picture you open stays in your conversation and is paid for again at each step. So one frame is shown at full size, four at half size and sixteen small. Choose few frames when you need detail, and `--wide` only when that isn't enough. A sheet can't show movement, so for a gesture that matters look at consecutive frames too.

`./gia direct N where 14,55 --on M` prints metres and pixels, so there's no need to write a program for that. `--at X,Y,Z` shows where a point falls in the picture and by how many degrees each person looks past it. `--bone foot.L` adds a joint.

The review packet, `out/checks/review-packet.md`, puts everything GIA measured on the review movie on one page. It says whose eyes, lips, feet and props GIA checked and on which frames, what the automatic checks didn't cover, and how each earlier problem ended. Read the part about what wasn't checked before you call a problem solved. `./gia evidence N --packet` writes the packet again. `./gia evidence N --check-audio` prints the measured loudness, peaks and sync. `./gia ratchet N` compares the review movie with a released film and says which one it chose. Neither command says whether the film is good.

**Fresh eyes.** You know what your pictures should show, so a broken arm is easy to overlook. One in Part 53 reached the owner four times. `./gia look N` shows the review movie, one small picture a second, to a chat that knows nothing about the film. Look at every place it names at full size. Then repair it, or use `--fine` to say what the picture really shows. Use `./gia look N --tell` for the findings, `./gia look N --fine 1 "The wrist is behind the chair"` to explain a particular finding with your own reason, and `./gia look N --repair` to print the handoff to a repair chat. Run `./gia look N` on the new movie. The viewer can miss a fault that is gone within a second and says nothing about movement. This command sends pictures to a separate service as explained in [the rules](CONTRACT.md#the-filmmaking-agents-workspace). Record any failure to get that viewing.

**Eye warnings.** The early check puts live colour warnings through the delivery codec. Start with the encoded risks. The command above tries up to nine open-eye frames per named shot with the current subtitles and reports the median vivid red pixels in each eye. For the standard cast the median in **each** eye has to be above 15. Look closely at a narrow pass. The same nine pictures can come out differently when compressed as part of a whole movie. One reading of 16 fell to 13 that way. Give the far eye room in the frame and try the angle and light again. `trial` checks the geometry. GIA checks the finished movie across the full shot.

**Exposure warnings.** If you suspect a lighting problem, `./gia build N workprint --until drawing` shows early risks while the render continues. Check the named frame. Even a deliberate solid ending fails the movie check. If a fully decoded early cut failed, inspect it with `./gia review N --movie films/N/out/work/early/night/workprint.mp4 --frames 40,41 --sheet` using the frames at issue.

**A rejected review movie.** If `review` reports a missing `candidate.sha256` after a build, read `./gia status N --brief` and the failed check first. GIA writes that file when the movie passes. Giving `--movie` the same path still requires it. Use any pictures the failed check saved, such as `out/checks/eye-pairs.png` for eye colour. Try `./gia direct N rehearse 40,41` on the frames in question. That shows the scene as it is now. The exception for looking at a failed early cut applies only to the workprint.

## Listen to it

**The local transcriber.** Nano runs on this computer. It writes down words and their timing in each take and checks the lines in the movie. Look for a word it missed, a voice buried in the mix or a pause of a third of a second or more inside a line. The speech check treats figures and their spoken forms alike. It accepts a correct second reading with silence around the recording. Nano can miss a bare “K.” or guess a word from context. A correct transcript and a good performance are two different things.

```sh
./gia direct N take minutes
./gia review N --speech
./gia review N --line minutes,moved
./gia listen films/N/out/checks/night/0-minutes.wav --local
./gia listen films/N/out/candidate.mp4@12:14.5 --local --json
```

The last two commands transcribe one recording or part of one. Times after `@` are seconds. With `--json` you also see word starts on the clock of the file. A separate transcription leaves the take, checks and listener record alone.

`--line` gives you two clips. Play `ID-context.wav` first. It adds up to half a second at each end, so you may hear the start of the next word cut short. Compare `ID-line.wav` for the line alone. If the listener guesses a stray word at the edge, play through the next complete line in the movie before changing the take.

**The listening service.** Ask for a judgment about a line, a sung note, a sound or the whole soundtrack only under [the rules](CONTRACT.md#the-filmmaking-agents-workspace). The question form sends audio to OpenAI. These examples compare the first two takes and ask about a finished movie.

```sh
./gia listen films/N/out/checks/night/0-minutes.wav films/N/out/checks/night/1-minutes.wav --ask "Which recording pauses longer after the word said?"
./gia listen films/N/out/candidate.mp4 --ask "Where does the music make a line hard to follow? Give times."
./gia listen films/N/out/candidate.mp4@12:14.5 --ask "Is there a click or a dropout?" --choices yes,no
./gia review N --speech --listen
./gia review N --line minutes,moved --listen
./gia review N --line moved --ask "Which word is hardest to make out?"
```

* **Compare when you can.** “Which of these two…” is more reliable than “Is this good?” GIA plays two recordings in both orders. It reports a verdict only if the answers agree.
* **Ask one narrow question.** Avoid hinting at what you hope to hear. A clipped “she’s” or a sung “you” that drifts to “ee” is easy to miss in isolation. Put it beside a clean take.
* **Check important lines even when the transcript is right.** With `--speech --listen` only suspicious lines go to the judge. If there are none, nothing is heard. With `--line` you choose the lines.
* Leave a quarter of a second around any word you cut out. A hard edge sounds like a fault. Keep to six clips and three minutes in a question.

| What you see | What it means |
|---|---|
| A verdict or a description | The judge heard the clip. `reused` counts saved answers to the same question about the same sound. GIA sends nothing for a saved answer. `--fresh` asks again. |
| `no audible difference`, `inconclusive` or `cannot tell` | The judge heard the clip and the question remains open. Keep that uncertainty in your notes. |
| `identical samples` | The recordings are the same. GIA skipped the question. |
| Exit code 4, or `Listening unavailable` in a review | The judge did not hear the clip. The review command can still finish. Record that limitation. |

**Limits.** GIA sends mono sound. That leaves left and right for you to judge. One answer never certifies a whole mix. The judge is weak at acting, taste and the naturalness of a voice. The owner decides.

**What may go out.** Only sound made here by the film studio. GIA recognises finished films, generated audio and saved voices. Keep reference footage on this computer. The service refuses it. For sound of unknown origin, such as a scratch reading or something in `media/`, add `--ours` only if the studio made it. Never use that switch for anybody else’s sound. GIA says how much audio it is about to send. No build or automatic check sends any.

**What GIA keeps.** Each question is tied to the exact file you asked about. Under “What the listener said” the packet lists new and saved answers about this movie, open questions, times the service was unavailable and lines you did not ask about by name. An answer about an earlier cut can carry over only when the sound is identical. The packet says when that happens. If you changed the sound, ask about the new movie. The packet updates even after gate.

**The meters.** `./gia evidence N --check-audio` reports loudness, headroom and sync. Listen for what those numbers cannot tell you.

## Extra checks

The automatic checks cover decoding, loudness, sync, subtitles, eyes and mouths in the frame, costume seams, shoes on the floor and agreement with a fresh render. Add checks for the moments the story depends on. Put these fields and functions in the table returned from `checks.lua`.

| Name | What it does |
|---|---|
| `cast` | Names the figure or guest module for each actor. |
| `hidden` | Gives the reason a face cannot be checked in a shot, such as `{insert="Only his hand is in frame."}`. |
| `principal` | Says whose eyes to check in a shot with several people, such as `{home="G"}`. |
| `sights` | Checks a look on exact frames. Each row gives the actor, a person, mark, spot or point to look at, frames and a limit in degrees. Try `{{"M","G",{118,130},6}}`. |
| `crossings(f,people,order)` | Returns a list of pairs to check for one frame. Each entry gives two names and shapes, then an optional permitted depth in metres. For two bodies use `{"Marv",people.M.mesh,"Gus",people.G.mesh}` when both are visible. |
| `floor` | A height or a function of actor, frame and ground information. Use a number in metres, `info.car` in the car, `{kind="steps",tread=.28,rise=.16}` for stairs or `{kind="split",z=1,before=0,after=.2}` for two levels. |
| `unaudited` | People whose feet and seams need other treatment. Name the test with `{C="test_claire"}` or give the reason. |
| `silence`, `audible` | A layer that must stay silent or remain audible in short windows. Use `{{"music",0,"moment.on"}}`. Give a named time or **sample** number. Leave off the last value to run to the end. |
| `lands` | A sound that must start on a frame or the next one, as in `{{"foley","moment.report"}}`. A plain number here is also a sample. |
| `isolated_until` | For an opening on voices alone, the first sample where other sounds may enter. A second is 48,000 samples. |
| `min_speech`, `min_separation_db` | Minimum level of one line and how far speech sits above the other layers. For an intentional whisper or loud finish, set the target for that performance and listen closely. Keep all release limits. |
| `match`, `poses` | Extra frames to compare at full size, as in `match={122,235}`. Extra poses for Blender go by actor, as in `poses={G={122,235}}`. |
| `contrast`, `blue` | Shot names that also need eye contrast or blue irises. |
| `inputs` | A list of additional dependencies relative to this film or a function returning that list. |
| `check(play)`, `test_NAME(play)` | Your tests of the scene. Fail with `assert(condition,"what failed and where")`. |
| `check_stems(events,s)`, `review(play,movie,reports)` | Check the mixed layers and the finished movie. |
| `landmarks(key,f,p)`, `check_eyes(key,opened)`, `check_mouth(key,frames,opening,volume,area)` | Supply measurements or checks for an unusual face the standard tests cannot read. |

The eye check covers shots with one visible person and shots named in `principal`. Keep the mouth in the picture while someone visible is speaking. The standard landmarks are the eye centre, sight ray, two eyes, mouth, jaw opening and blink, named `centre`, `ray`, `eyes`, `mouth`, `talk` and `blink`.

**During the story.** `play.N` is the total number of frames. `play.B` is the edit. `play.beats` gives the resolved actions. `play.events` and `play.shots` give lines and shots in order. Ask for `play.shot(f)`, `play.lens(f)`, `play.row(key,f)` or `play.pose(key,f)`. To protect the pause in Late Bus, put this before `return checks` in `checks.lua`. A named test should return a line saying what passed. Without it, GIA warns that the test gave no account of its work.

```lua
function checks.test_wait(play)
    local a,b = play.events[1],play.events[2]
    assert(b.start-a["end"]>=30,"Leave at least a second before Gus answers")
    local shot,seen = play.shot(b.start),{}
    for _,name in ipairs(shot.visible) do seen[name]=true end
    assert(shot.id=="home" and seen.M and seen.G,"Come back to both men for the answer")
    return "PASS Gus answers after "..(b.start-a["end"]).." frames, with both men in the shot"
end
```

Write out the name as above if you want to see `test_wait` on its own in `./gia verify N --dry-run` and in the results. GIA can read that name without running your film. If you build test names in a Lua loop, the trial and the production checks run them together. You get the name of any failure, but no separate pass for each one.

**Contact.** In `crossings`, `order` lists visible actors. `people[key]` has `pose`, `mesh` and `shapes`. Use `d.hand_shapes(key)` for both hands by side, `d.shape(function(m) ... end)` for a piece you draw or `d.prop_shape(name,f)` for a prop if it is shown. Here `d` is `require("house.drawing")`. `m:snapshot("shirt")` in `set.details` saves the body as drawn up to that point in `people[key].shapes.shirt`. If a hand holds an object, measure it with a small grip depth. A missing pair can never warn you.

Use the same surfaces you draw. They carry the direction the skin faces. Rebuilding a hand from triangle positions alone can change how deep a finger seems to go. In one phone grip the two measurements gave 8.30 mm and 2.91 mm on the same frame. Use `--contacts` with the drawn hand and case to judge the grip.

**A thumb on a phone.** `d.grip(p,"L")` averages the tips of the thumb and first two fingers. That point can be in the middle of the phone with the thumb hanging in the air. Use `{1}` for the thumb alone, `{2}` for the index finger. Here Marv holds a phone from frames 70 to 79. It’s a centred box 84 mm wide, 172 high and 13 thick. The thumb should be near the edge at positive X. Put this in `checks.lua` before `return checks`.

```lua
function checks.test_thumb(play)
    local d=require("house.drawing")
    local worst=0
    for f=70,79 do
        local at,r=prop_at("phone",f)
        local p=r.T*(d.grip(play.pose("M",f),"L",{1})-at)
        local edge=vec(.042,math.max(-.086,math.min(.086,p[2])),math.max(-.0065,math.min(.0065,p[3])))
        local gap=1000*length(p-edge)
        assert(gap<=12,string.format("Thumb %.1f mm from edge at %d",gap,f))
        worst=math.max(worst,gap)
    end
    return string.format("PASS thumb within %.1f mm of edge",worst)
end
```

`r.T` turns the point back into the phone’s axes. The tip is a marker from the hand’s bones. Pick the distance for your prop and grip. The 12 mm here is an example. In one working grip the side of the thumb touched with its marker still 12.18 mm away. Check the actual skin, the sleeve and the other fingers in the close-up too.

**The edge of a table.** Give the top in `surfaces` the same height as the top of the cloth. GIA lifts the points on the fingers over it. The skin between two points can still cut through the edge. One hand had every point above the table or outside it and still went over 6 mm through the cloth. Use the same function to draw the tabletop, edge and hanging cloth in the set and in `d.shape`. In `crossings`, check each hand against that shape. Include the frames as the person reaches over the edge or gets up. Watch the hand from the side as well.

**Putting a prop away.** If the move called `away` ends in `M.pocket.L`, GIA draws the phone through the frame before `cue.away.peak`. At the peak it's already in the pocket. In `crossings`, put the pair inside `if f<when("cue.away.peak") then` and close it with `end`. This assumes the phone is out from the start and stays in the pocket afterwards. Also check the set and whether the person carrying it is in the shot. Calling `d.prop_shape` for a hidden phone gives you an empty shape. A declared pair with an empty shape fails.

If Marv pats Gus on the shoulder, his fingers can land neatly on the shirt while his sleeve cuts into it. Check the hand on its own and the two bodies together. In `checks.lua`, put this before `return checks`. If you already have a `crossings` function, add these pairs to its list.

```lua
local d=require("house.drawing")
function checks.crossings(f,people)
    if f<48 or f>=80 or not people.M or not people.G then return {} end
    local hands=d.hand_shapes("M")
    return {
        {"Marv's left hand",hands.L,"Gus",people.G.mesh,.003},
        {"Marv",people.M.mesh,"Gus",people.G.mesh,.003}
    }
end
```

Here the gesture lasts from frame 48 through 79 and the cloth can give 3 mm. Choose the actual interval and how far the surfaces should press together. Try `./gia direct N rehearse 48,64,79 --contacts`. GIA adds the two rows to the automatic checks. If only the second shows a problem, look at the sleeves, shoulders and heads. Zero overlap can still mean a hand is hovering. Check the touch with a close view or a distance test.

**A bent wrist.** Follow the forearm to the wrist, then the hand to the middle knuckle. `./gia direct N where 64 --on M --bone lowerarm01.L,wrist.L,finger3-1.L` gives those three points in the room and the picture. For a closer look at the same gesture, try this in `checks.lua` before `return checks`. It measures the bend in the room. A straight hand gives zero degrees. I chose 70 degrees for this example. Pick the bend you want in the picture, then guard it through the whole move.

```lua
function checks.test_wrist(play)
    local largest,frame=0,48
    for f=48,79 do
        local p=play.pose("M",f).P
        local forearm=norm(p["wrist.L"]-p["lowerarm01.L"])
        local hand=norm(p["finger3-1.L"]-p["wrist.L"])
        local angle=deg(acos(clip(dot(forearm,hand),-1,1)))
        if angle>largest then largest,frame=angle,f end
    end
    local result=string.format("Marv's left wrist bends %.1f degrees at frame %d",largest,frame)
    assert(largest<=70,result)
    return "PASS "..result
end
```

If the wrist folds while the phone comes down, look at the turn of the phone as well as the elbow and grip. A change halfway through a motion can be worse than either end. A small angle can still look awkward down the lens. Look from the audience’s seat.

**When a test asks for too many poses.** Each named test gets up to 2,048 poses. A call to `play.pose` usually uses one. A custom pose that fits the body twice can use two. Reading several joints from the same pose is fine. Keep it in a local variable and use it for both hands.

If you see `Use fewer poses in one call`, split the work into separate `test_` functions by gesture or shot. Calling a helper twice inside one test still shares the limit. Here both actors stand on a floor at height zero. I want to catch a wrist below it. Two actors for 1,800 frames would need 3,600 poses in one pass. This version checks every frame in two passes. Use shorter spans if more actors are in view.

```lua
local function hands(play,first,stop)
    local count=0
    for f=first,stop-1 do
        for _,who in ipairs(play.shot(f).visible) do
            local p=play.pose(who,f).P
            assert(p["wrist.L"][2]>=0 and p["wrist.R"][2]>=0,who.." below floor at "..f)
            count=count+1
        end
    end
    return "PASS both hands in "..count.." poses"
end

function checks.test_first_half(play)
    return hands(play,0,play.N//2)
end

function checks.test_second_half(play)
    return hands(play,play.N//2,play.N)
end
```

**The scene checker.** `./gia check N` tries the logic. `./gia check N --deep` goes further. Follow [the scene checker](Scenes.md) to test contact, a prop changing hands, gaze, sound sync and continuity across cuts. `./gia verify N` checks the current movie and all the work that made it. Preparing the candidate runs this too.

## The film's card

GIA starts `card.md` when you claim the film. Keep the number and series in that first heading. Finish the title and describe what the audience sees. Here is the final file of the Late Bus exercise.

**Sample file** `card.md`

```markdown
# Part 26 • Goon Intelligence Agency • Late Bus
Story • Two men wait so long for a bus that they move in. Then they hear that the stop has moved.
Cast • Marv (M, Pocket marv), Gus (G, Pocket javert) and the driver (D, Phonon Delia, heard only).
Wardrobe • NO PLANS TODAY shirts, black for Marv with his earpiece and white for Gus.
Ending • Neither man gets up.
Worth copying • bus stop, bench (set.lua stop); starting to speak and giving up, hesitation (scene.lua nearly)
Setting • A bus stop at dusk.
```

The title and the first five facts are required. Add up to three other facts, one per line. GIA adds the master path, SHA-256, source commit, script, frames and duration at release. The card can change without a render.

List two to five reusable details under `Worth copying`. Separate them with semicolons. Give each the words a viewer would use, a comma and another word someone might search for, then the film file and name of the function, table or cue in parentheses. Try `wanted poster, flyer (paper.lua wanted)`. Then `./gia reference find flyer` points to it. While the line is unfinished GIA suggests some of the largest new pieces. It checks the alternative words and the destination. Check that someone could guess those words.

## Ready-made pieces

Use these from any film. In the examples `d` means `require("house.drawing")` and `s` is the sound session. `./gia help helpers` is a short list and `./gia help drawing.ride` shows one call. The Lua tables are live. `./gia direct actions` gives the current names.

| Piece | How to use it |
|---|---|
| **Series shirts** | The two agents arrive in their usual shirts, Marv with his coiled earpiece. If the owner asks for different words, put `M={adapter="shirt",words="OTHER\nWORDS"}` under `cast` in `checks.lua`. Check the whole print in close-up. |
| **Other clothes** | Only on the owner’s instructions. Use `M="tux"` for Marv’s midnight-blue tuxedo or `M="marv"` and `G="gus"` for old suits. A table can set `crown=false,tie=false,ring=false`. `m:earpiece(p)` in `set.details` adds the small earpiece. |
| **A shirt of your own** | [Part 31’s cast](../films/31/checks.lua) chooses cuffs, band, cloth, print width and offset. Its [shader](../films/31/office.glsl) paints material −23. For a different dress, see [Adding a character](#adding-a-character). |
| **Hands** | `./gia help holds` supplies complete examples. Choose named shapes such as `loose`, `flat`, `two`, `pinch`, `hold`, `cup`, `type`, `offer`, `wheel`, `lap` or `fist`. `d.touching` aims a fingertip, `d.repose` solves an arm again, `d.grip` tells you where the hand arrived. Use `grip="wrap"` for a handle. |
| **Sitting at a table** | `sit` and `surfaces` in `scene.lua`. Give a surface X, Z, width, depth, height and optional turn. The crew adjusts hands and clothing. [Check the edge too.](#extra-checks) |
| **The coupe** | Set `car=true` on the stage. The pink finish, windows and shadow come with it. Set `travel` in metres and `wheel_spin`, `front_steer`, `door_left`, `door_right` and `boot_angle` in degrees under `controls`. Move the car with `pos` and `rot` as well. |
| **Riding in it** | In `set.pose`, `d.ride(f,true,controls,pos,rot,channels)` seats the driver with hands on the wheel. Use false for a passenger. `d.in_car(p,driver,controls,pos,rot)` moves a pose. `m:belt`, `m:wipers` and `m:ticket` add fittings. Keep the controls and position the same as in `set.car`. |
| **Marv’s pistol** | `props={pistol=d.pistol("moment.bang")}` in `set.lua` draws the prop with its flash at that moment. For a silent prop use `d.pistol()`. The old painted insert `m:pistol(f,"take")` includes the tuxedo sleeve. With the shirt use the prop. The shot sound is `s.raw("marv_pistol/sync.wav")`. Check the picture, both hands and the line of fire as in [Part 53](../films/53/checks.lua). |
| **Paper and screens** | Try `d.sign("FIRST NATIONAL",1056,188,"372331","ffda8a","e6bf80")`. For a phone use `local p=d.page(680,1400,"142139")` and `p:status("fff4dc","10:47")`. Try `p:text("12:05",340,338,"ffbd61",185,nil,"mm")`, `p:fit(words,box,colour)` or shapes. Keep text within the page. Finish with `p:grain(3)` and return it under a name from `set.maps`. `m:hang("bank",2.6,.46,{0,2.4,.5})` puts a map named bank in the set. |
| **A camera on a phone, car or walker** | Put `with="phone"` or `follow="car"` on a [camera](#the-scene-file). |
| **The radio and engine** | Use `s.radio` and `s.engine`. See [Sound](#sound). |
| **Footsteps** | `s.contacts({"G"})` gives the solved landing frames for Gus. `s.contacts()` includes everyone. Make the sound with `s.shoe(stream,actor)`. Give a third argument in Hz for a new person. |
| **People and traffic** | Use `street=true` and `m:walker(i,f,at,angle,still,period)` in `set.moving`. Give each passer-by a different index. Place `m:vehicle("van",2)` inside `m:at`. The other vehicles are a tram, truck and car. In a story test `play.crowd(f,draw)` counts the walkers still visible. The function `draw(m,f)` must include the walls, traffic and other things that hide them. The default minimum is 15 pixels at 360 × 640. |
| **Keeping objects apart** | Supply the pairs under `crossings` as in [Extra checks](#extra-checks). Use the drawn shapes on the frame that matters. |

**Seat belt.** Call `m:belt(p,1,pos,rot)` for the driver in `set.details` after dressing. Use `-1` for the passenger. The strap follows the shirt, turns over the shoulder and runs back to the pillar. Look at that turn in close-up. Seen edge on, a continuous strap can look pinched to a point. In one view the middle section was only 4.5 pixels wide. Moving the camera down by 8.8 cm made it 21 pixels wide. Check the new angle against the hands and wheel too.

For the driver in a car at the origin facing +Z, `./gia direct N where 42 --at .522,.975,-.21 --at .54,.98,-.31` locates both ends of that short section. Use a frame in your shot. If the car has moved, turn and move the points with it first.

**Reaching for the wheel or radio.** In the car’s own coordinates the wheel turns about `vec(.37,.879,.318)`. The middle of the rim runs on a circle of radius `.174` m, tilted by `rx(23)`. The rim itself is `.016` m thick from its centre to the leather. With the steering straight, the top of that circle is `vec(.37,.879,.318)+rx(23)*vec(0,.174,0)`. The two radio knobs are centred on `vec(-.088,.744,.419)` and `vec(.088,.744,.419)`. Each has radii `vec(.015,.015,.012)`. Turn and move these points with the car.

Use `./gia help --no-films Model.Cabin.Radius` for the radius, tilt and floor height. `./gia help --no-films Model.Cabin.Hub` and `./gia help --no-films Model.Cabin.SeatX` give the centre. Check against the actual fittings in a close view.

**Footfalls.** A foot can land between two pictures. This gives the sound the nearest sample. Pick the steps the audience should hear. Adjust the level and position in the stereo field.

```lua
local stream = rng(2471)
for _,step in ipairs(s.contacts({"M","G"})) do
    local sample = math.floor(step.frame*s.spf+.5)
    local where = step.side=="L" and -.08 or .08
    s.add("foley",s.shoe(stream,step.actor),{offset=sample,db=-37,pan=where})
end
```

If a gesture or prop is only for this film, write it here. Adding to the shared engine is [maintenance](MAINTENANCE.md).

## Adding a character

Put new people in this film’s folder and give each one a short ID. Keep the shared cast as it is. Before `./gia build N voices`, put the person under `actors` in `scene.lua` and give them a place in the cast in `checks.lua`. Someone heard from the next room still needs both entries. For a speaking part, put the same ID in `voices.lua` with an available guest voice. The voice and the figure are separate choices.

The quickest way to borrow a figure is to put `D={}` in `actors` and `cast={D={adapter="women",seed=1806}}` in the table that `checks.lua` returns. Leave D out of `visible` if only her voice matters. See `films/47/checks.lua` for another borrowed figure. For clothes alone, see `films/53/checks.lua`, `set.lua` and `dates.lua`. That film keeps the usual acting, face and hands, gives two guests different colours and draws their dresses in `set.dress`.

For a guest with her own movement, paint or body, write a Lua module beside `scene.lua`. In this example V is an usher. Put `V={stand={0,0,0}}` under `actors`, include `"V"` in the shot’s `visible` list and put this in `checks.lua`. If the file already returns a table, add the fields to that table.

```lua
return {
    cast=ordered{"V",{module="usher"}},
    poses={V={12}}
}
```

Name the new file `usher.lua`. Here the first 24 frames show the usher turn her head, smile and tip her hat. GIA numbers frames from zero. If she stays longer, choose where the motion should stop.

```lua
local d = require("house.drawing")
local g = require("house.guest")
local usher = {}

function usher.paint(id)
    local page = d.page(32,32,"aa203a")
    page:rectangle({0,12,31,19},"ffd657")
    return {ribbon=page:image()}
end

function usher.cast(id, maps)
    return {id=id, fit={adapter="women",seed=4204}, ribbon=maps.ribbon}
end

function usher.pose(row, f)
    local t = math.sin(math.pi*f/24)
    row.yaw = row.yaw + 28*t - 12
    local p = g.pose(row, f)
    p.smile, p.tip = .6*t, 6*t
    return p
end

function usher.build(m, actor, p)
    g.build(m, actor, p)
    m:ball(p.H+p.R.head*{.035,-.046,.094},.003,"3a1619","flat",6)
end

function usher.dress(m, actor, p)
    g.dress(m, actor, p)
    m:at(p.H,p.R.head*rz(p.tip),function()
        m:lathe({0,.108,0},{{0,.114},{.069,.129},{.076,0}},"ffffff",actor.ribbon,32)
        m:ball({0,.111,.086},{.112,.007,.066},"29233b","cloth",24)
    end)
end

return usher
```

* `paint` names completed pages. GIA gives each character separate texture names, even if two people use the same module. For no new paint use `usher.paint=g.paint`.
* `cast` returns plain values for the other functions. Put the borrowed figure’s settings in `fit`. For a guest try `women` or `formal`. Keep the same ID. Use `maps.ribbon` wherever that painting belongs. The ID comes from `actors`, so one module can dress several people.
* `pose` gets a fresh row with named values in metres and degrees. You can change a channel before solving the body or add a field like `tip` after it. Keep the four speech channels as the take supplied them. The crew finishes feet, reaching hands and seat contact. In `set.pose` start from `d.crew(key,f)` to keep that work.
* `build` draws the face, eyes, hair and hands and adds a beauty spot. `dress` draws the clothes and adds the hat in head coordinates. `p.P["wrist.R"]` gives a joint position. `p.R.head` turns the hat with the head. The same bones and expression are available to checks through `play.pose("V",12)`. `set.details` runs after the outfit.
* Borrow a whole function by assigning `usher.pose=g.pose`, `usher.build=g.build` or `usher.dress=g.dress`. Keep all five functions and the argument lists above. Save plain values between callbacks. A page, pose or mesh handle belongs to one call. Several workers can draw the film in a different order. Use the frame number and a seed so that returning to a frame gives the same picture.

Check the face moving under the film’s light. For this entrance, use `./gia direct N rehearse 0,6,12,18,23` once dialogue choices are ready and `./gia direct N preview welcome` if the shot is named `welcome`. After preparation, `./gia build N fit 288 0 6 12 18 23` makes a five-picture board at `films/N/out/work/detail/board.jpg`. Choose frames that include the smile and the return to rest.

## Places to copy from

Search before you build. `./gia reference find "wanted poster"` names the earlier film and, for many from Part 37 on, its file and function. The older studio keeps those films as history. View the pictures with `./gia reference frames 28 287,342`. For Lua that runs here, start with these four. Keep your own functions in your film. Choose the light, place, costume and rhythm for your story.

| For | Where to look |
|---|---|
| A marked sheet passing between two seated people, a timed silence and a line to the audience | [The edit of Part 31](../films/31/scene.lua), [the office](../films/31/office.lua) and [its checks](../films/31/checks.lua) |
| A street, a guest, a tray, a pocket, bill and car | [Part 47’s street](../films/47/street.lua), [stage](../films/47/set.lua), [paths](../films/47/blocking.lua) and [guest cast](../films/47/checks.lua) |
| A screen, hands on a pistol, faces in a display and a couple with linked arms | [Part 53’s operations](../films/53/operations.lua), [profiles](../films/53/profiles.lua), [duet](../films/53/duet.lua) and [clothing](../films/53/dates.lua) |
| Rooms, a telephone, lamp switch, sign turning on its hook, watering can, trailing water and a seat belt | [Part 56’s apartment](../films/56/apartment.lua), [props](../films/56/things.lua), [stage](../films/56/set.lua) and [sound](../films/56/sound.lua) |

**Earlier films to study.** Look for busy old streets in Parts 19, 20 and 25. Part 25 also has the stakeout at night, lit windows, a bedroom, shadows on a curtain, a laptop, bottle, cake and a sung line. Part 23 has a landing, stairs, a sofa carried for real, spectacles and a moustache. Part 22 has a cat and three differently lit rooms. For a club with a stage see Part 24. For hotel toilets and luggage see 21. For gala guests and a control room see 15. The bus in Part 18 works with its far side out of shot. Part 16 has shallow focus, a night street and music that steps back under speech.

**Earlier acting.** Try Part 28 for five people at a table with three forks and a dish changing hands. `./gia help holds` includes the handoff as Lua cues. Part 19 has a florist with a fringe, an apron and rolled sleeves. Part 24 shows two people made from the same figure. Check the guest on screen as well as in a still portrait.

## Reference clips

For an earlier design, including one requested in a later note, try `./gia reference find "no plans today"`. The words can match more than one costume. Compare `./gia reference frames 26 90,910` with `./gia reference frames 28 287,342` for black and white versus green and red. The labels are master frame numbers. Confirm the version with the owner if the evidence leaves a real choice.

These are other people's films, kept for studying movement, framing and light. They stay on this computer, and nothing from them goes into a GIA movie. Paths start in `/workspace/ref/`.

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
