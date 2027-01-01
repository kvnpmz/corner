# Cast, props and references

[Directing](DIRECTING.md) · [Order of work](DIRECTING.md#the-order-of-work) · [Film files](DIRECTING.md#files)

## Ready-made pieces

Use these from any film. In the examples `d` means `require("house.drawing")` and `s` is the sound session. `./gia help helpers` is a short list and `./gia help drawing.ride` shows one call. The Lua tables are live. `./gia direct actions` gives the current names.

| Piece | How to use it |
|---|---|
| **Series shirts** | The two agents arrive in their usual shirts, Marv with his coiled earpiece. If the owner asks for different words, put `M={adapter="shirt",words="OTHER\nWORDS"}` under `cast` in `checks.lua`. Check the whole print in close-up. |
| **Other clothes** | Only on the owner’s instructions. Use `M="tux"` for Marv’s midnight-blue tuxedo or `M="marv"` and `G="gus"` for old suits. A table can set `crown=false,tie=false,ring=false`. `m:earpiece(p)` in `set.details` adds the small earpiece. |
| **A shirt of your own** | [Part 31’s cast](../films/31/checks.lua) chooses cuffs, band, cloth, print width and offset. Its [shader](../films/31/office.glsl) paints material −23. For a different dress, see [Adding a character](#adding-a-character). |
| **Hands** | `./gia help holds` supplies complete examples. Choose named shapes such as `loose`, `flat`, `two`, `pinch`, `hold`, `cup`, `type`, `offer`, `wheel`, `lap` or `fist`. `d.touching` aims a fingertip, `d.repose` solves an arm again, `d.grip` tells you where the hand arrived. Use `grip="wrap"` for a handle. |
| **Sitting at a table** | `sit` and `surfaces` in `scene.lua`. Give a surface X, Z, width, depth, height and optional turn. The crew adjusts hands and clothing. [Check the edge too.](Directing-Checks.md#extra-checks) |
| **The coupe** | Set `car=true` on the stage. The pink finish, windows and shadow come with it. Set `travel` in metres and `wheel_spin`, `front_steer`, `door_left`, `door_right` and `boot_angle` in degrees under `controls`. Move the car with `pos` and `rot` as well. |
| **Riding in it** | In `set.pose`, `d.ride(f,true,controls,pos,rot,channels)` seats the driver with hands on the wheel. Use false for a passenger. `d.in_car(p,driver,controls,pos,rot)` moves a pose. `m:belt`, `m:wipers` and `m:ticket` add fittings. Keep the controls and position the same as in `set.car`. |
| **Marv’s pistol** | `props={pistol=d.pistol("moment.bang")}` in `set.lua` draws the prop with its flash at that moment. For a silent prop use `d.pistol()`. The old painted insert `m:pistol(f,"take")` includes the tuxedo sleeve. With the shirt use the prop. The shot sound is `s.raw("marv_pistol/sync.wav")`. Check the picture, both hands and the line of fire as in [Part 53](../films/53/checks.lua). |
| **Paper and screens** | Try `d.sign("FIRST NATIONAL",1056,188,"372331","ffda8a","e6bf80")`. For a phone use `local p=d.page(680,1400,"142139")` and `p:status("fff4dc","10:47")`. Try `p:text("12:05",340,338,"ffbd61",185,nil,"mm")`, `p:fit(words,box,colour)` or shapes. Keep text within the page. Finish with `p:grain(3)` and return it under a name from `set.maps`. `m:hang("bank",2.6,.46,{0,2.4,.5})` puts a map named bank in the set. |
| **A camera on a phone, car or walker** | Put `with="phone"` or `follow="car"` on a [camera](Directing-Script.md#the-scene-file). |
| **The radio and engine** | Use `s.radio` and `s.engine`. See [Sound](Directing-Sound.md#sound). |
| **Footsteps** | `s.contacts({"G"})` gives the solved landing frames for Gus. `s.contacts()` includes everyone. Make the sound with `s.shoe(stream,actor)`. Give a third argument in Hz for a new person. |
| **People and traffic** | Use `street=true` and `m:walker(i,f,at,angle,still,period)` in `set.moving`. Give each passer-by a different index. Place `m:vehicle("van",2)` inside `m:at`. The other vehicles are a tram, truck and car. In a story test `play.crowd(f,draw)` counts the walkers still visible. The function `draw(m,f)` must include the walls, traffic and other things that hide them. The default minimum is 15 pixels at 360 × 640. |
| **Keeping objects apart** | Supply the pairs under `crossings` as in [Extra checks](Directing-Checks.md#extra-checks). Use the drawn shapes on the frame that matters. |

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
