# Staging the action

[Directing](DIRECTING.md) · [Order of work](DIRECTING.md#the-order-of-work) · [Film files](DIRECTING.md#files)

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

Inspect the exact frame for a crucial glance, handoff or landing. Add [a check](Directing-Checks.md#extra-checks) that would catch a mistake there.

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
