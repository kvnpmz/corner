# Writing and timing the scene

[Directing](DIRECTING.md) · [Order of work](DIRECTING.md#the-order-of-work) · [Film files](DIRECTING.md#files)

## Script and voices

Here is a small working exercise called Late Bus. The seven blocks marked **Sample file** in this chapter, [the set](Directing-Set.md#drawing-the-scene), [sound](Directing-Sound.md#sound) and [the card](Directing-Review.md#the-films-card) belong together. The studio tests actually run these blocks with fixed-length readings. The example deliberately leaves a long wait before Gus answers. It teaches the clock, sound, cast and set. A real episode needs a full story, activity during that wait, the opening exchange and Marv’s last rhyme from [MASTER.md](MASTER.md). Use your own film number and words. Never claim the example number.

**Sample file** `script.md`

```markdown
**M / minutes** It said 4 minutes.
**G / adopted** We live here now.
**D / moved** Stop's moved, gentlemen.
```

Write other screenplay notes however you like. Give each spoken cue one line with the speaker, a short unique name and the exact words. The words after the second `**` become the caption. Write numbers in figures and keep dashes out of the subtitle. Spell a figure out for the performer in `reads`.

M is Marv and G is Gus. C and F can use the earlier Claire and Nell figures. Give every other person a [cast entry](Directing-Cast.md#adding-a-character), even if you only hear them. Here D is the driver.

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

**Actors.** List everyone seen or heard. `sit` and `stand` take X, Z and the turn in degrees. `idle` gives a resting motion. `tempo` scales gesture speed, `strength` scales motion and `rest={yaw=-8}` sets a continuing pose. See [looks and hands](Directing-Movement.md#looks-hands-props-and-walks). `D={}` is enough for the offscreen driver if you also add this registration.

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
