# Marv

The cast member from the lounge still: 720x1280, PS2-era style of `_refs` — "NO PLANS TODAY"
tee, slouched in a lounger with a mug, `CERTIFICATE OF COMPLETION` on the patio table, suburban
house and hedge behind. Compared against `ref/reference.jpg`.

Gus is the same build with different character knobs — see `../gus`.

## Deliverables

| file | what |
| --- | --- |
| `out/still.png` | the finished still (graded, pixel-gridded) |
| `out/compare.jpg` | reference (left) vs ours (right), full frame |
| `out/compare_head.jpg` | the same pair, cropped to the head |
| `out/raw.png` | the raw render before `finish6.py` / `post.py` |
| `out/pose_sit_car.png` | `sit_car` seated in the coupe, side elevation, head/roof gap calipered |
| `out/pose_stand_door.png` | `stand_door` in the neutral studio |

## Rebuild

```bash
./build.sh     # the still: hair shell -> hero glb -> render -> grade -> sheets
./poses.sh     # the posed characters (sit_car, stand_door)
```

`build.sh` runs four steps: the hair shell in Blender (`blend/hair.py`), the body + texture + hair
assembly (`kit/hero.py` → `media/hero_lounge.glb`), the render (`edit.tsx`), the grade
(`kit/finish6.py`, `kit/post.py`) and the comparison sheets (`kit/sheet.py`).

## Poses

`kit/poses.py` holds the rig angles; each pose is also exported as its own glb
(`media/hero_<pose>.glb`) so a scene can drop it in:

| pose | what |
| --- | --- |
| `lounge` | the still: slouched in the lounger, mug hand |
| `booth` | sitting upright in a diner booth |
| `sit_car` | low in the coupe: legs forward along the pan, torso reclined; **passenger** — both hands resting on his thighs, arms relaxed |
| `stand_door` | standing at a door, right hand out to the handle, head turned to it |

### sit_car has to fit the cabin

The coupe's cabin, measured on `media/car.glb`: floor-pan top **0.254**, seat-cushion top
**0.310**, roof underside over the seats **1.219**. An upright seated man does not fit, so the
pose reaches the legs forward and reclines the torso — the same solution as the corner film's
`kit/seat_fit.py`, solved here on this character's own mesh:

```
kit/seat_solve.py               sweep thigh/shin/recline, report crown-in-car
kit/seat_check.py sit_car       the chosen pose, both placements
  butt on seat : crown y 1.171   roof 1.219   gap +0.048   (target < 1.200)
  soles on pan : crown y 1.192   roof 1.219   gap +0.027
```

`pose_sit_car.tsx` places the figure with his buttocks on the cushion (`HERO y = 0.2737`, i.e.
`0.310 - 0.036`, his lowest vertex under the seat) in the passenger seat at car-local
`(-0.42, -0.04)`, and draws the gap as two horizontal calipers at the crown (1.172) and the roof
underside (1.219). It loads `media/car_cut.glb`, which is `car/car_body.glb`: the body with the
west door aperture cut out **plus the interior from `car/interior.py`** (seats, dash, headliner,
door cards, wheel) — so the seated figure is visible in a side elevation from `x = -3.4` and the
hands can be placed against the real seat and rim. Gus drives (his own copy of this scene, camera
angled from the cut door past the passenger seat).

Arm angles are solved, not eyeballed: `kit/hand_solve.py <side> X Y Z` grid-searches
upper/lower arm rotations for a wrist target with a penalty for an elbow that swings off the
torso. Passenger hands land on the thighs at model `(±0.16, 0.25, 0.23)`; the driver's on the
rim at car `(±0.19, 0.79, 0.33)` (9 and 3 o'clock, upper arms in).

`pose_stand_door.tsx` uses `studio.tsx` (neutral backdrop, floor at the model's own foot height
`y = -0.83`). `kit/joints.py <pose>` prints posed joint tips — faster than rendering when an arm
angle needs finding.

## How the head is built

`kit/hero.py` poses the MakeHuman base mesh (`blend/body.npz`) with `kit/rig.py` +
`kit/poses.py`, paints skin / tee / jeans into a texture, and — when `HAIRMESH` is set — merges a
hair shell built separately in Blender.

`blend/hair.py` takes the scalp dump (`blend/scalp.npz`: rest verts, faces, per-vertex hair
mask) and extrudes the faces under the mask into a thick chunky cap. Two things were tuned there:

- **the painted hair is cut on the front** (`hero.py`, `front_skin`) so it cannot stipple dark
  dots onto the forehead — the shell's own hem is the hairline;
- **one hem line for the side of the head** — `yline = 8.06 + 0.30 * sst(0.35, 0.95, z)` — sits
  just above the ear (8.06 behind, 8.36 at the temple), filling the temple notch in front of the
  ear without wrapping the shell onto the ear.

**Jeans:** the denim mask comes from the *skeleton weights*, not a guessed `|x|` window — every
vertex weighted to `upperleg*` / `lowerleg*` / `pelvis*` is denim, cut at the waistband
(`smoothstep(1.18, 1.06, y)`) and at the ankle joint (`rig.head["foot.L"][1]`), so the legs are
covered to the hem and the hands never are. The UV atlas pinches the crotch between the two leg
islands, so the mask is bridged row by row there and grown a few texels past the island border
(`grey_closing` / `grey_dilation`) — otherwise bare skin shows under the fly. Seam and grain are
per-leg angles taken from the surface normal (`atan2(n_z, ±n_x)`), so they run down the leg
whichever way the UV islands are rotated.

**Eyes:** the eyeballs are painted vertex-colour spheres. The iris starts at `d > 0.92` and the
pupil at `d > 0.975` (local sphere depth), which leaves visible sclera at the corners — with a
wide iris the whole eye opening is pupil and reads demonic.

## Character knobs (`kit/hero.py`, set in `build.sh` / `poses.sh`)

| env | default | what |
| --- | --- | --- |
| `SKINMUL` | `0.92,0.84,0.76` | multiplies the MakeHuman skin diffuse (tone) |
| `SKINSAT` | `1.0` | `<1` pulls the skin toward neutral, kills the ruddy cast |
| `HAIRCOL` | `#3a2c20` | hair colour, both the painted hair and the shell tint |
| `TEECOL` | `#3a3a3f` | tee colour |
| `JEANSCOL` | `#3f5675` | denim colour of the jeans (ankle-length, solid, faint vertical grain, one seam down each leg) |
| `PRINTMUL` | `1.0` | darkens the chest print for light tees |

## Layout

```
edit.tsx            the still scene (camera, house, hedge, lounger, table, hero)
pose_sit_car.tsx    the seated figure in the coupe, with the head/roof calipers
pose_stand_door.tsx stand_door on studio.tsx
build.sh            rebuild the still
poses.sh            rebuild the posed characters
blend/              hair.py, face.py and the npz inputs (body, scalp mask, hair shell)
kit/                hero/rig/poses, textures, grade and sheet scripts, seat_check/seat_solve
media/              hero glbs + textures, scene textures, layout.json, car_cut.glb
ref/                reference frame
out/                finished stills and pose renders
```

The still scene tilts the hero (`layout.json`: tilt -0.663 rad, position [0, 0.364, 0.084]); any
point picked on the body has to go through the head pose and that transform before it lines up
with a rendered pixel.

Known limitation: the hairline follows the scalp's face rings, so at extreme close crop the
temple edge is one-face quantized (chunky steps). A subdivided scalp would smooth it.
