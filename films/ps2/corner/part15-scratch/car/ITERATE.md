# Shape passes (preview.py clay sheet, 2x2 grey)

- Pass 2: mismatch — the GT3 RS rear wing is tiny and sits below the roof; changed `wing_y` 1.13 -> 1.30 and `wing_chord` 0.40 -> 0.46. Result: wing now reads as a big high swan-neck wing from side/rear, slightly too high at 1.38 bounds top (tune later).
- Pass 3: mismatch — beltline too high and body slab too deep, glasshouse shallow; lowered `belt` keys at cowl/doors/rear quarter (0.84/0.90/0.87/0.84 -> 0.79/0.84/0.82/0.81). Result: slightly taller glasshouse band, silhouette still a rounded hump with high hood and drooping tail.
- Pass 4: mismatch — side silhouette was one rounded hump with a drooping tail and high bulbous hood; rewrote `top` key table (lower long hood 0.47/0.56/0.66/0.76/0.86, flatter roof plateau 1.19/1.28/1.27, straight fastback to a short raised chopped tail 0.99/0.95/0.93/0.90). Result: high tail/chopped deck now reads, hood lower, roofline still soft.
- Pass 5: mismatch — wheels sat flush in the body and arch lips floated well above the tyres; tightened `arch_clearance` 0.075 -> 0.035 and pushed `wheel_inset` -0.005 -> -0.020. Result: arch lips hug the tyres and wheels sit more outboard.
- Pass 6: mismatch — plan view was a uniform-width pod with a pointed nose and no haunches; rewrote `width_keys` to full nose (0.64/0.80/0.88), wide front fenders (0.925), pinched doors (0.875/0.86), rear haunches (0.95/0.935), tail 0.64. Result: front 3/4 and rear 3/4 show wider shoulders/haunches, still a soft snout.
- Pass 7: mismatch — front end floated as a high oval snout above a gap; lowered `floor` nose/chin (0.25/0.20/0.16 -> 0.15/0.14/0.14) and lifted/flattened hood `top` keys at nose/cowl (0.47/0.56/0.66/0.86/0.90 -> 0.53/0.61/0.69/0.88/0.92). Result: front sits planted on the splitter, hood line flatter, front 3/4 reads lower and wider.
- Pass 8: mismatch — roof peak sat too far back and the fastback ran into a long flat high tail; rewrote `top` keys to move the peak forward (0.05,1.20 / -0.12,1.28 / -0.40,1.275) with a longer straight fastback to a shorter high tail (0.92) and lowered wing_y 1.30 -> 1.24. Result: cabin hump shifted forward, wing sits just below/at roof line; side and front 3/4 now read as the 992-style fastback within the fixed loft.
- Style 1: 360x640 painted tag 20 on stock `plaster` map (`car/style.glsl`, `car/style_test.py`, `car/style.png`): turquoise body read flat muted teal on a dark floor, weak warm/cool separation. Compared `out/part15/comparisons/ferry-match-000.png` and a `table.mp4` frame (warm amber key, cool violet shade, low contrast).
- Style 2 (corrected, only colour/roughness): warm key vec3(.60,.45,.35)*1.06 -> (1.02,.72,.46)*1.20, cool fill slightly bluer, softer wider spec exponent 18 -> 13 with warm tint .16 -> .22, floor colour 2a2732 -> 35313a. Result: lit faces read warm-turquoise, shade cooler, floor warm; still a little brighter than the muted ferry palette.

# Hand-built takeover (Claude, `car/gt3.py`)

The PARAMS-only recipe above was rejected and replaced by a hand-built multi-part mesh.
Passes run against the 1.3 s clay sheet (`preview.py`) and the 1 s look harness (`hero.py`):

- Pass 1: fixed tables rewritten to a 992-like profile with raised front fender barrels and rear
  haunches beside a tapered backlight; body regions split into paint/glass/trim/cavity; multi-part
  wheels, wing, intakes, lights, scoop, script. Result: 13.8k tris, clay still a smooth pod, wheels looked pasted on.
- Pass 2: wheel-well recess added (body side pulled 0.34 m inboard inside each arch); arch gap ring
  and slim rolled lip; wheels moved inboard under the fenders; rear beltline/haunch raised (YB to 1.004);
  tail light bar widened to ±0.59, cap reshape. Result: wheels sit in arches, rear haunch visible.
- Pass 3: fastback glass re-cut into a tapering trapezoid backlight plus quarter windows tapering to a
  point; roof paint / header trim; script rebuilt with capped, resampled strokes (found and fixed an
  HW scaling bug that made strokes 1 cm wide); door seams moved clear of the script; seams and hood
  lines resampled and lifted so they no longer clip into the body; front cap flattened, nose raised,
  headlights slimmed to dark oval lenses with silver bezel and projector.
- Pass 4: look pass — glass shader rewritten to a painted sunset reflection (found the pale backlight
  was the broad key-light glint on the flat fastback; narrowed it), warm lantern falloff `_lan` on
  paint/glass/rims, paint deepened and grounded with a height gradient, mirror caps flattened, camera
  raised to the reference angle. Final stills rendered at 1080 internal 4x MSAA to 720x1280.

## Two-shell redesign after the shape was rejected (Claude, `car/gt3.py`)

The user said the single-loft car did not look like a Porsche and that the reference photo was
not the problem. The fix was structural, not cosmetic:

- Pass 5: single ring-loft body split into two shells — hull ring loft (new `YCH` hull centreline
  table, `YB`, waisted `W`, `_pod`/`_bell` with fender crest moved out to a = 0.80 and wider bell
  sigma 0.24; all top faces paint) plus a separate canopy arch loft `_cabin` (`CAB` top table,
  arch y = base + h*(1-|s|^4), half width 0.88 W, base paint/trim only). 24.4k tris. Clay: dome on a
  shelf, cabin too narrow and bulbous.
- Pass 6: canopy widened to 0.97 W (glass base at 0.90 W, shelf almost gone), flatter roof profile
  (-|s|^4), denser canopy grid (3 cm ribs / 0.04 s steps) to kill staircase glass edges, stronger
  front pod 0.095, rear pod re-centred; caps re-rounded. Clay: cabin still reads as a bubble in
  grey because glass is invisible in clay; colour look renders began showing a 992-like cabin.
- Pass 7: proportions corrected against the 992 photos: the greenhouse was sitting ~20 cm too far
  back (cowl at 0.62 while the front arch ends at 0.94). Whole `CAB` moved forward (cowl 0.82,
  header 0.26, roof peak -0.14, fastback foot -1.34); rear pod 0.085 at z -1.55, gate removed so
  the hips flank the long engine deck; front door seam moved to z 0.91-1.01 behind the arch; mirror
  to z 0.80; hood vents, hood seam, antenna fin, script shifted to match; windscreen made nearly
  straight, roof flatter, fastback a long straight slope.
- Pass 8: glass rebuilt as separate conformal panes on the canopy (`_screen`, `_side_win`): windscreen,
  rear screen, door window, quarter window, each with a black trim seal sheet under a glass sheet,
  rounded corners, analytic arch normals (`_cab_n`) and 3 mm / 6 mm lifts. A-pillars are body colour;
  roof rail, sill, B-pillar, header and cowl stay as base trim bands. Found and fixed two artifacts:
  a cyan paint sliver at the windscreen base (bottom edge bowing from the full-span corner rounding —
  rounding now only in the outer 10% of v; base trim extended slightly under the pane edges).
  Headlights made conformal to the barrel with a domed lens (`dome`), bigger oval (a 0.21, b 0.10),
  chrome bezel 0.92-0.82; tail cap rounded further (valance narrowed to match, light bar ±0.57);
  front cap rounded further. Removed the 3 small side vents (not in the reference photo).
- Pass 9: fender-top outlet louvres added: three slanted `cavity` slats per side on the fender crest
  behind the front arch (a 0.68-0.89, z 0.985-1.14) as in the turquoise reference; first placed on
  the outer slope (0.82-0.955) where the crest hid them from the hero camera at its 12 degree
  elevation, moved inboard onto the crest top. Final: 33,112 tris car (33,386 with stage); clay
  sheet, clay probes, mid views and all three stills re-rendered. `REPORT.md` rewritten for the
  two-shell build.
- Pass 10: tail and nose caps rounded stronger — front cap now leans back (5 shrink steps, cy
  0.24, fx to 0.75, fy to 0.88), rear cap raked forward (fy to 0.895) and the hull raised into a
  ducktail (YCH tail 0.985 / 0.992 / 0.955, YB 0.920 / 0.928 / 0.935); light-bar rows lowered
  (0.842 / 0.823 / 0.804), valance narrowed to ±0.47, fins to ±0.44. Canopy grids thinned: 17 S
  ribs with the 0.60 / 0.64 / 0.92 material boundaries kept, 31 z stations plus detail keys, pane
  overlays nu 16 / nv 21 (screens) and nv 13 (side windows) -> 23,756 tris car, 24,030 with stage.
  Quarter glass shortened to a teardrop (top -0.42, sill -0.76) so the C-pillar reads wide body
  colour; side-window seal margin formula fixed (it had been shrinking inside the glass) so the
  black seal now frames each pane; mirror cap slightly larger and flatter. Re-rendered hero / side
  / rear stills, front mid, clay sheet and all five probes; stills confirm clean seals and pane
  edges on the final mesh.
