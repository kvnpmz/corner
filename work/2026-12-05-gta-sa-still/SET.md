# SET-1 — the street, and its prop inventory

Evidence: `stills/set-100.png` (the whole frame at 100 %), `set.forma`, `media/set.glb`,
`lint.json`. Every part below is in `set.forma` and in the exported GLB.

## The street

| element | what it is | measured |
|---|---|---|
| asphalt road | `box(7.8, 92, 0.4)`, top at z = 0, running the length of the frame | 7.8 m wide |
| painted centre line | 11 slabs, 0.14 × 2.6 m, 6.6 m pitch, 14 mm thick (sits *on* the road, not in it) | dashes recede to the vanishing point |
| raised kerb | two runs, 0.75 m wide, top 0.17 m | 17 cm above the asphalt, buried 0.1 m into it |
| sidewalk | two runs, 2.5 m wide, top 0.16 m | 1 cm lower than the kerb, overlapping it |
| buildings | 11 blocks, 4.3–6.3 m tall, 5 m deep, both sides of the street | low-rise, no glass towers |
| shopfronts | three recessed niches cut into the facades (L1, L2, R1), dark glass panel set back 0.2 m, sign band above, sill below | 2.48–2.3 m tall openings |
| upper windows | four window openings cut into L1 and R1 with dark panels | 1.1 × 0.95 m |

## The props (9 distinct, from the spec's list — 8 required)

| # | prop | where | built from |
|---|---|---|---|
| 1 | palm tree | left pavement, y = 5.2 | 7-sided trunk, 9 drooping fronds |
| 2 | street lamp | right pavement, y = 8.5 | 6-sided pole, arm, head |
| 3 | fire hydrant | left pavement, y = 1.5 | 8-sided body, bonnet, side nozzle |
| 4 | low wall with railing | right pavement, y = 15–22 | wall, two rails, 6 posts |
| 5 | power pole with wires | left pavement, y = 20 (and y = 44, y = −4) | 6-sided pole, crossarm, 2 sagging wires of 9 points each |
| 6 | parked car | right kerb, y = 8.6 | see `car/stats.json` |
| 7 | shop sign (blade) | L1 facade, y = 2.6 | board + bracket, projecting over the pavement |
| 8 | trash bin | left pavement, y = 3.5 | 8-sided bin + lid |
| 9 | awning | L1 shopfront | 1.7 m slab tipped 12° down, valance |

Plus, not counted as props: dry dirt verge with three scrub tufts (the `dry dirt` and a second
`foliage` surface of the palette), door/gable shading from the booleans, and the sky cards.

Deliberately absent: glass towers, modern street furniture, planted greenery other than palm
and scrub, and any text or logo painted on anything (the set has no textures at all).

## How it was checked

- `forma eval --scene` reports every part `WT=ok NM=0` (watertight, non-manifold edges zero);
  the whole set is 36 parts / 2 660 triangles.
- `forma lint --json` (`lint.json`): no floating part. Its 23 `PART_INTERSECTION` findings are
  all joints: props seated 5 cm into the pavement, the car's panels overlapping its body so no
  seam can open, the awning into its facade, the fronds into their trunk. The one real fault the
  lint found — a palm frond passing through L1's facade — was fixed (fronds shortened to 2.0 m,
  trunk moved out to x = −4.55); it no longer appears.
- `crop/contact-200.png`: the road/kerb/pavement junction at 200 %, no gap, no z-fighting
  (adjacent slabs overlap by 10–15 cm with tops 1 cm apart, so no two faces are coplanar).
