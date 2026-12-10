# Gus

Marv's build with a different look: blond hair, darker skin, white tee (dark chest print).
Same rig, pose, hair mesh and paint code — only the character knobs in `build.sh` differ:

```bash
export SKINMUL="0.80,0.68,0.60"   # darker skin tone
export SKINSAT="0.45"            # desaturate: straight tone multiplication goes ruddy, not brown
export HAIRCOL="#b98a3f"         # blond
export TEECOL="#e9e6de"          # white tee
export PRINTMUL="0.20"           # chest print has to go dark on a light tee
```

The jeans take a colour knob too (`JEANSCOL`, default `#3f5675`); ankle-length, solid denim,
faint vertical grain, one seam down each leg.

Everything else (scene, camera, hair shell, eyes) is identical to `../marv`, including the
sclera fix: iris at `d > 0.92`, pupil at `d > 0.975` on the eyeball sphere, so the whites show.

## Deliverables

| file | what |
| --- | --- |
| `out/still.png` | the finished still |
| `out/compare.jpg` | reference vs ours, full frame |
| `out/compare_head.jpg` | reference vs ours, head crop |
| `out/raw.png` | raw render before the grade |

## Poses

`./poses.sh` builds `sit_car` and `stand_door` (`media/hero_sit_car.glb`,
`media/hero_stand_door.glb`) and renders `out/pose_sit_car.png`, `out/pose_stand_door.png`.

Gus **drives**: `pose_sit_car.tsx` puts him in the driver's seat (car-local `x +0.42`)
with both hands on the rim at 9 and 3 o'clock — forearms forward, elbows bent, upper arms
tucked against his torso, solved with `kit/hand_solve.py` against the wheel at car
`(0.42, 0.79, 0.33)` from `car/interior.py`. Marv rides passenger with his hands on his
thighs. The scene loads `media/car_cut.glb` (`car/car_body.glb`: body with the west door
aperture cut, interior and wheel included).
Same pose table as `../marv/kit/poses.py`, so `sit_car` fits the coupe the same way: legs
forward along the pan, torso reclined, crown at **1.171** in car coords against the roof
underside **1.219** (**+0.048 m** clearance, under the 1.200 target). `kit/seat_check.py`
reports it for this character.


## Rebuild

```bash
./build.sh
```

See `../marv/README.md` for the pipeline and the knob table.
