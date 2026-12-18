# Car lane report — hand-built 992 GT3 RS hero

Claude took over the car build directly after the DeepSeek PARAMS-only recipe was rejected.
`car/recipe.py`, `style.glsl`, `style_test.py` and `style.png` are kept only as history and
are no longer loaded. The car is `car/gt3.py`, a multi-part mesh generated in code from our
own math and the turquoise reference photograph `car/2026-12-16_22-15-28.png`.
No external geometry, vertex data or GLB was imported (the COREVIS GLB download page sits
behind a Cloudflare Turnstile iframe and was not fetched).

## Run

```
cd /workspace/films/ps2/corner
LANE=car sh experiments/part15/run experiments/part15/car/preview.py              # 720x1280 clay 2x2 sheet
LANE=car sh experiments/part15/run experiments/part15/car/probe.py side           # 720 clay single view
LANE=car sh experiments/part15/run experiments/part15/car/hero.py fast hero       # 360x640 look
LANE=car sh experiments/part15/run experiments/part15/car/hero.py mid  hero       # 720x1280 look, no AA
LANE=car sh experiments/part15/run experiments/part15/car/hero.py still hero      # 1080x1920 internal 4x MSAA -> 720x1280
```

Probe views: `side`, `front34`, `rear34`, `front`, `top`. Hero views: `hero`, `side`, `rear`, `front`.
`crop.py src x0 y0 x1 y1 scale out` is a small zoom helper for inspecting renders.

## Final numbers (after the two-shell redesign, thinned grids)

| item | value |
|---|---|
| triangles (car) | **23,756** |
| triangles (car + look-test stage) | 24,030 |
| bounds | x ±1.087 (mirrors; body ±0.965), y 0.000..1.460, z -2.420..2.350 m |
| length / width / roof | 4.57 m body (+ splitter and wing), 1.90 m body, roof 1.324 m, wing endplate top 1.46 m |
| wheelbase | 2.457 m: front axle z +1.355, rear axle z -1.102 |
| wheels | front R 0.360 / width 0.275, rear R 0.375 / width 0.315; rim radius 0.722 R; tyre tucked inside painted arch |
| renderer | `Mesa Intel(R) Iris(R) Xe Graphics (ADL GT2)` |
| axes | metres, Y up, +Z front, +X car's left, ground y = 0 |

## Build (`car/gt3.py`) — two shells

The earlier single ring-loft read as a generic sports car, so the body is now two shells:

- **Hull** (`_body`): 44-vertex rings over 70 z stations driven by the PCHIP tables `YCH`
  (hull centreline: ducktail, engine deck, cabin shelf, hood, nose), `YB` (beltline/shoulder),
  `W` (waisted door, wide hips: 0.965 at the rear axle, 0.862 at the doors, 0.945 front fenders)
  and `FLOOR`. `_top_y = yc + (yb-yc)*a^2 + _pod(z)*_bell(a)` lifts fat fender barrels:
  front pod 0.095 around z 1.45, rear haunches 0.085 around z -1.55, bell peak a = 0.80.
  All top faces are paint; the side quads inside each arch are pulled inboard 0.34 m and
  tagged cavity (wheel wells). Front cap leans back (5 shrink steps, fx to 0.75, fy to 0.88,
  apex z 2.332); rear cap is raked forward (fy to 0.895) under a raised ducktail (YCH tail
  0.985 / 0.992, YB 0.920 / 0.928).
- **Canopy** (`_cabin`): a separate arch loft from z -1.34 to +0.99 whose top line comes from
  the `CAB` table (fastback foot 0.975, roof peak 1.324 at z -0.14, header 1.272 at 0.26,
  cowl 0.905 at 0.82, foot buried at 0.99). Cross-section is a superellipse arch
  y = base + h*(1-|s|^4) with base = beltline - 0.045 and half width 0.97 W, so the greenhouse
  sits wide on the body with tumblehome into a flat roof. Base faces are paint or trim only:
  cowl band, header band, roof rail (|s| 0.60..0.64), sill band (> 0.92), B-pillar (-0.26..-0.21).
  A-pillars are body colour. Base grid is thin (17 S ribs x 31 z stations plus detail z keys)
  because the pane overlays carry the glass edges.
- **Glass panes** (`_cab_glass`): windscreen, rear screen and, per side, door window and
  tapering quarter window (short teardrop: top z -0.42, sill -0.76) are separate conformal sheets
  laid on the canopy: a black trim seal sheet (3 mm lift, margin grown outward by 2.5 cm in a
  and 3 cm in z) under a dark glass sheet (6 mm lift). Grids use analytic arch normals and
  rounded corners, so glass edges are clean curves instead of grid steps.
- **Front**: rounded fascia with wide central intake and body-colour blade, side intakes with
  vertical fins, amber markers, splitter, arch exit blades, slanted hood vents, hood crest badge,
  hood shut line drifting in toward the nose plus a nose cross seam, and oval headlights
  conformal to the fender barrel: dark gasket, chrome bezel, domed dark-blue lens (lifts 12 -> 29 mm),
  projector disc and lamp.
- **Rear**: full-width light bar in a black band (rows y 0.842 / 0.823 / 0.804), black lower
  valance matched to the rounded tail (±0.47), five diffuser fins, twin centre exhausts,
  engine-deck louvres.
- **Sides**: black skirts, slanted door shut lines (front seam now behind the front arch), flush
  handle, rear-quarter scoop with body lip, mirrors on the A-pillar base (z 0.80, slightly larger
  flatter dark cap), roof antenna fin at the roof rear, bold italic `GT3 RS` stroke script on the
  door, three-slat fender-top outlet louvres behind each front arch.
- **Wheels**: lathed tyre, rim lip and barrel, dark backing, brake disc, hub and centre-lock nut,
  10 forked spokes, yellow caliper at the rear-upper of the disc; arch gap ring and rolled lip.
- **Wing**: cambered main plane (paint top, dark underside) spanning ±0.96 m at y 1.305, tall black
  endplates, swan-neck uprights anchored in the deck.

Material batches use the stock map library (`plaster`, `flat`, `grain`, `metal`) and tags 20..35:
paint, glass, trim, tire, rim, caliper, lens, tail, chrome, amber, disc, cavity, lamp, script, badge, under.
Triangle count is 23.8k (24.0k with the look-test stage); the canopy base grid and pane overlays
were thinned from 33.1k with no visible loss in the 4x MSAA stills.

## Look (`car/look.glsl`, `car/hero.py`)

Unchanged in this pass: Claude's episode shader paints tags 20..35 and a small dusk stage
(`-20` sky and ridge silhouette, `-21` stone concourse with lantern pool and cyan car bounce,
`-22` lantern glass, `-23` iron post). Warm amber key `KD` plus a positional lantern falloff
`_lan` on paint, glass and rims; cool violet shade `FD`; world-space mottling through `mapAt`;
dark tinted glass reflecting a painted sunset gradient with a narrow glint; turquoise metallic
paint with warm lantern glow and cool rim fresnel. Rendered through the live Part 15 `Look`
with the Part 15 finish passes.

## Stills

- `look_hero_still.png`, `look_side_still.png`, `look_rear_still.png` — 1080x1920 internal, 4x MSAA, 720x1280 deliver.
- `look_hero_mid.png`, `look_side_mid.png`, `look_rear_mid.png`, `look_front_mid.png` — 720 no AA.
- `preview.png` — 2x2 clay contact sheet of the current mesh.
- `inspect_side.png`, `inspect_front34.png`, `inspect_rear34.png`, `inspect_top.png` — 720 clay probes.

## Two weakest remaining points (honest)

1. **Still a stylised 911, not a replica.** The two-shell split, cab-forward greenhouse, body-colour
   A-pillars, fender barrels with louvres, domed frog-eye lamps and raised ducktail now read as a
   992 in the hero still, but the nose and tail are still simpler and rounder than the real car
   in clay, and the rear tail face is a flat panel above the valance.
2. **Detail is still matte-level.** No interior behind the glass, flat glass reflections, blocky
   stroke-font script, simple ellipsoid mirror caps, no real panel gaps or cut arches; the swan
   necks read as dark slabs when seen face-on from the rear three-quarter.

## Suggested next passes

- Add a dark interior blocker and seat/roll-cage silhouette inside the greenhouse; refine mirror
  cap shape and the swan-neck upright blade so it reads slimmer from the rear.
- Slim the swan-neck blades and refine the wing endplate shape; refine the ducktail lip above the
  light bar if the stills still read flat at the tail.
- Only after shape is approved: promote into Part 15 assets with real material separation and save tri budget.
