# The scene checker

`./gia check N` tries to break the scene before you spend time on a full movie. It draws a few small frames, changes the length and spacing of lines on copies and looks for people, props and sounds that stop fitting together. It never makes a movie.

Work in `/workspace/gia`. Use the film number the owner gave you. Lock your takes, finish `./gia build N prep`, then choose the check you need.

```sh
./gia check N
./gia check N --deep
./gia check N --replay
```

The first is the normal check. It runs `checks.constraints`, including the distances you gave for a touch. A pass from `./gia direct N trial` covers the movement, the pairs of shapes in `crossings`, `checks.check` and the `test_` functions. A hand can clear a glass and still be too far away to pick it up. The deep check tries more cases and compares pictures. The early cut and review run them for you. Use these commands while working on a problem. A failure names the rule and the frame or case. Try the saved cases again with `--replay`. A replay helps find the cause. It never earns a pass.

The checker works with numbers and small raw pictures. Watch and listen to the movie for the mix, lip sync, readable text, acting, how a hand looks around an object and how a movement feels. See [Look at your work](Directing-Review.md#look-at-your-work).

## Rules of your own

Add a rule for something easy to break without noticing. Use `checks.lua` in your film. Here is a complete version for [Late Bus](Directing-Script.md#script-and-voices). It tests a bench creak against the real foley track, follows Gus through the cuts and checks what happens if the driver’s last line changes length. It also asks for two frames and measures the wall behind the bench.

```lua
local checks = {
    cast={M="shirt",G="shirt",D={adapter="women",seed=1806}},
    hidden={reply="Gus watches Marv finish the question outside the frame."}
}

function checks.constraints(play,c)
    local creak = when("line.adopted.start")-9
    c.foley("bench",creak,function()
        return play.onset("foley",.001)
    end,{tolerance_samples=400})
    c.continuity("gus.seated",function(f)
        return play.pose("G",f).S
    end,{max_jump=.025})
    c.dialogue("driver",nil,{duration_frames={-2,4},lines={"moved"}})
end

function checks.properties(play)
    local function answer(f)
        assert(play.shot(f).id=="home","Stay on both men for the answer")
    end
    local a,b = when("line.adopted.start"),when("line.adopted.end")
    return {{"gus.answer",{a,b-1},answer,{required={a,b-1}}}}
end

function checks.frames(play)
    return {20,when("line.adopted.start")}
end

function checks.check_frame(play,f,image)
    if f==20 then
        local rgb = image.pixel(10,10)
        assert(rgb[1]>rgb[3],"Keep the warm colour on the wall")
    end
end

return checks
```

Use `play.N` for the frame count, `play.shots` and `play.events` for the ordered shots and lines, `play.B` for the edit, `play.beats` for the cues, `play.shot(f)` for the current shot, `play.pose(key,f)` and `play.row(key,f)` for a person and `play.lens(f)` for the eye, aim and vertical angle. `when` resolves a named time on the film you have.

**Another example.** These calls would go inside `checks.constraints(play,c)` in a film about a cup. Supply the measuring functions in that film. Use the actual posed hand, rendered prop location, chosen camera and recorded sound. Repeating the value you hoped for proves nothing.

```lua
c.contact("grip",{42,60},grip_points,{tolerance=.003,every=true})
c.clearance("wrist_table",{36,60},wrist_gap,{minimum=.002})
c.ownership("cup",{{0,42,"table"},{42,60,"M"}},cup_owner)
c.continuity("cup_position",cup_position,{max_jump=.025})
c.eyeline("reply",{70,90},sight,{degrees=8})
c.foley("tap",42,tap_onset,{tolerance_samples=400})
c.dialogue("takes",nil,{duration_frames={-2,4},lines={"offer","reply"}})
```

| Rule | What to measure | When it passes |
|---|---|---|
| `contact` | Return two 3D points for frame f. | The distance stays within `tolerance` metres. |
| `clearance` | Return a gap in metres. A negative gap means the surfaces crossed. | The gap stays at least `minimum`. |
| `ownership` | Return a name on each frame. Give “shared” and “in the air” their own names. Make sure two owners cannot look like one. | The right person or place has the object throughout each span. |
| `continuity` | Return a fact such as a costume, or a point for a distance check. | The facts on either side of each cut match or the point moves at most `max_jump` metres. Choose particular cuts with `cuts={51,58}`. |
| `eyeline` | Return the eye, gaze direction and target as three points or vectors. | The gaze stays within the given number of degrees. |
| `foley` | Return the sample number of the sound’s first attack. | It is within `tolerance_samples` of the first sample of the frame plus any `offset_samples`. |
| `dialogue` | With nil, GIA recomputes your actual edit. Or supply a function that returns a new edit for the changed events. | A line that gets shorter or longer still gives a legal cut and changes the total by the same amount. To require a fixed length instead, give `check=function(board,events) return board.frames==play.N end` in the options. |

* A span `{42,60}` covers frames 42 through 59. A single frame is `{f,f+1}`. Use `every=true` for every frame. Otherwise GIA samples the span, always including the two ends, the middle and both sides of cuts inside. Leave deliberate glances and jumps in time out of sight and continuity checks.
* For sound, `play.onset("foley",.002,64000,80000)` finds the first sample above the threshold in either channel. Here it looks from sample 64000 up to 79999. A second is 48,000 samples and a frame is 1,600. If there are other sounds, narrow the window so the one being measured is unmistakable.
* Give each rule a distinct short name using letters, digits, dots, underscores and hyphens. Register the rules without returning anything from `constraints`. The pass line includes `constraints=` and the number registered.
* The prepared performance and audio are included in the proof. List additional files this check relies on in `inputs={"media/detail.wav"}` or a function `inputs()` returning a list relative to the film. Only measure. Never save or mix in a check.

## Other tests

Each `test_` function may use up to 2,048 poses. Read both hands from a single `play.pose(key,f)`. For a long check with several actors, [split the work by shot or gesture](Directing-Checks.md#extra-checks).

Use `properties` for a fact that must hold across many possible values. A row gives the name, choices, function and optional settings. A pair of whole numbers here includes **both** ends, so the example above subtracts one from the end frame. Or use `{choices={"L","R"}}`. `required` lists cases that must run. `budget` sets the usual number of tries, 32 by default. Deep checks try up to four times as many. GIA uses CsCheck for the generated cases.

`frames` adds specific frames to the ones GIA must draw. `check_frame` gets the raw RGB picture. `image.pixel(x,y)` returns a table of red, green and blue from 0 to 255. Pixel coordinates start at zero in the upper left. Check `image.width` and `image.height` before measuring a region. Fail with a short `assert` message or return false.

After a shorter edit, GIA reports a replacement near the end for a saved built-in frame probe that no longer fits. It keeps the original case. An invalid frame explicitly requested by the film still fails.

## What gets checked automatically

GIA checks the real edit, timing of gestures and cameras, limits of the figures, speech and mouth movement, and length and format of the mix. It draws the first and last frame, both sides of every cut and a sample of other frames.

| Word on the pass line | What it counts |
|---|---|
| `scenes` | Up to 64 invented scenes, or 256 with `--deep`. Silent and spoken shots, offscreen voices, camera moves, glances, gestures and mouths. |
| `retimed` | Trials on copies of this film’s dialogue. Each line is tried a frame longer. Others range from two frames shorter to four longer. |
| `unfit` | Timing changes that could not fit and were put aside. The real edit must pass. Give a `dialogue` rule for a range that must work. |
| `readback_runs` | With `--deep`, runs of neighbouring frames drawn in different orders and compared. |

The normal check draws frame zero again after seeking into the middle. `suspect_exposure` reports too little variation or too much black or white outside the subtitles. Check those pictures before rendering. Even a deliberate solid picture fails. The finished movie still gets a full decode.

## Saved results

GIA keeps the evidence under `films/N/out/cache/video-check/` separately for each project and film. A pass counts only while the checker, film, prepared data, shared code, shaders, extra inputs, settings and graphics device still match. Saved failures stay until you fix them. For an independent check of the whole current review movie, run `./gia verify N --full`.

If the scene checker says `inputs changed during preflight, retry`, it saw different files at the beginning and end of its run. Finish the edits and repeat the command. An edit to the card counts here. An edit to `notes.md` counts only if the film names it in `inputs`. The final review still needs notes under the current movie’s fingerprint.

The command supplies the drawing and scene code and the checker comes with it. Use `./gia bootstrap` for a clean project and `./gia test --filter "FullyQualifiedName~Video"` for tests.
