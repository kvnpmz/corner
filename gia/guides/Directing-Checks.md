# Testing a performance

[Directing](DIRECTING.md) · [Order of work](DIRECTING.md#the-order-of-work) · [Film files](DIRECTING.md#files)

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
