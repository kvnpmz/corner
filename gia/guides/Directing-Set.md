# Sets, lighting and props

[Directing](DIRECTING.md) · [Order of work](DIRECTING.md#the-order-of-work) · [Film files](DIRECTING.md#files)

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
