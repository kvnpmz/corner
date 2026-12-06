# PAL-1 — the ten tones, and the grade over them

Evidence: `pal/palette.png` (the frame with every sample marked, beside the spec's tone and the
measured swatch), `pal/regions.txt`, `light/histogram.txt`, `evidence/scripts/palette_solve.py`,
`evidence/scripts/correct.py`.

## Region samples, 9×9 mean of the finished PNG, CIE76 ΔE to the spec hex

| tone | spec | where | sampled | ΔE | pass (≤25) |
|---|---|---|---|---|---|
| asphalt | `#55524B` | sunlit road, (980,1010) | `#59554E` | 1.8 | yes |
| pavement | `#9C9384` | right pavement, (1400,830) | `#A69D8C` | 4.0 | yes |
| dry dirt | `#B99A63` | dirt verge, (1511,829) | `#D29A60` | 11.8 | yes |
| foliage | `#4E6A33` | palm frond, (351,377) | `#3A4B2F` | 19.0 | yes |
| stucco | `#D8C7A6` | sunlit facade, (1460,380) | `#E5D4B3` | 4.8 | yes |
| sky upper | `#5C8FC4` | (800,120) | `#5B8EC3` | 0.1 | yes |
| sky horizon | `#C6D3D6` | far haze, (900,640) | `#C6D3D6` | 0.0 | yes |
| skin | `#8A5A3B` | forearm, (512,828) | `#885433` | 3.2 | yes |
| shirt | `#E4DFD2` | back, (470,790) | `#E8E6DC` | 3.1 | yes |
| denim | `#3F5675` | trouser leg, (500,960) | `#314E71` | 4.3 | yes |

The two weakest are honest: the dry dirt verge takes the sun at a grazing angle and reads a
little hotter than the tone (ΔE 11.8), and the palm's fronds are seen from below — their
*undersides* are what fills the sample (ΔE 19.0); the sunlit tops of the same fronds read
`#6F8B45`, ΔE ≈ 13 the other way. Both are within the 25 the spec allows.

## Nothing else owns the frame

Ten-colour median-cut quantisation of the master (`pal/regions.txt`): every cluster over 8 % of
the frame is within ΔE 25 of a tone — the largest are `#5C8FC4` sky 22.1 %, `#5D554D` road
15.2 %, `#635E54` road 14.9 %, `#C9C3B3` sunlit walls 12.2 %, `#2F2C28` shopfront glass and
cast shadow 10.9 %, `#504E48` shaded road 10.9 %. The worst offender is the darker of the two
"nothing" clusters at ΔE 16.8, still inside the limit. The only colours outside the list are the
HUD's ink, the road paint and the car's paint — all under 3 % each.

## The grade

`#FFD2A0` soft-lit over the whole frame at **12 %** (`src/grade.py`, run by `build.sh` after the
2× upscale). Soft light, not a straight blend: at 12 % a blend would have flooded the blacks to
`#1F1A14` and pulled `p5` from 38 up to 53, outside the histogram the spec asks for; soft light
leaves black at black and tints only what has light in it, which is also how the era's warm cast
behaves. The unlit sky cards carry the pre-grade value of their tone (`src/palette.ts`,
`SKY_PRE_GRADE`) so they land exactly on `#5C8FC4` / `#C6D3D6` after it.

## How the albedos were solved

Every material is the spec's tone divided by what its surface actually returns, measured on the
frame and corrected once (`evidence/scripts/palette_solve.py`, then `correct.py`):

```
albedo_linear = srgb_to_lin( (tone - strength * grade) / (1 - strength) ) / k(surface)
```

`k` was measured per orientation in a calibration rig (`evidence/scripts/calibrate.tsx`), the
sun/fill change was folded in as a per-surface factor, and the result was checked against the
render: asphalt's first pass rendered `#746D65` (ΔE 11.8), the correction took it to ΔE 1.8.
