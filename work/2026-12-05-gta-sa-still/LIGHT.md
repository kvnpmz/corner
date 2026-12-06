# LIGHT-1 — one hard sun, a flat sky fill, a hard-shadowed frame

Evidence: `light/histogram.txt`, `light/ratio.txt`, `crop/shadow-200.png`,
`evidence/scripts/calibrate.tsx`, `evidence/scripts/shadow_ratio.py`, `_measurements.txt`.

## The light in the composition (`src/scene.ts`)

| what | value | how it is placed |
|---|---|---|
| sun | `<DirectionalLight illuminance={9600} color="#FFF4E4" shadow_maps_enabled>` | at the character + (−3.857, 4.86, 4.596) m, looking at his chest |
| elevation | **39.0°** above the horizon (spec 25–40) | atan(4.86 / √(3.857² + 4.596²)) |
| azimuth | **40.0°** round from the character's rear towards his left (spec 30–50) | atan(3.857 / 4.596) |
| shadow direction | +X (the camera's right) and −Z (away from the camera) | so his shadow falls across the road to frame right |
| sky fill | `<AmbientLight brightness={700}>`, one flat term, no bounce, no area light | — |
| fill / key | **0.282** (spec 0.25–0.35) | `light/ratio.txt`: the road's shadowed pixels ÷ its sunlit pixels, grade undone |
| shadows | `<Shadows distance={70} firstCascade={6} mapSize={4096} filter="hardware" />` | 4096² over 70 m = 1.7 cm a texel |

Nothing else emits light: no environment map, no point lights, no spot, no fill card. The
`#FFF4E4` key is a touch warm because the era's sun is; the orange cast itself is the grade.

## Measured on the produced PNG

```
luminance p5 38 (spec 20-45)   p50 105 (85-115)   p95 212 (200-240)     light/histogram.txt
sky fill / key 0.282                                                    light/ratio.txt
shadow edge: 1-2 px of penumbra at 1600 wide (spec <=3)                 scans across x=580..600, y=1100
```

The shadow edge measurement is a horizontal scan across the character's cast shadow on the
sunlit road at y = 1100: shadow `#302F2C` at x = 570, one intermediate pixel `#48453F` at
x = 590, sun `#56524B` from x = 600. `crop/shadow-200.png` is that edge at 200 %.

## How the fill was set

The fill was not guessed. A calibration composition (`evidence/scripts/calibrate.tsx`) put
grey planes of known normal in the same rig and measured the renderer's response per
orientation; the solve for "shadowed ≡ 30 % of sunlit" from those numbers is in
`evidence/scripts/palette_solve.py`, and the road measurement after the fact agrees at 0.282.
Two fits were needed: the first frame (ambient 1470, a straight blend grade) measured 0.44 fill
and a lifted black floor, which is why the grade became a soft light (see `POST.md`).
