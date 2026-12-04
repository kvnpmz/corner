# g3 T3 — two bounded diagnostic stills, decoded-pixel vision review

Harness: `rebuild2/look/render_stills.py` **used unchanged** with `--out` and
`--checkpoint` redirected to `rebuild3/diagnostics`; `--shots 7,8` in one bounded
chunk (`--max-seconds 285`, wall 8.946 s, exit 0). All pixels are generated; the
reference thumbnails were decoded only beside them for comparison. No third still,
no final pass, no frozen file edit.

Choice: **shot 7** is the worst void (g2 median lum 13.00, p10 0.70, edge 0, no
actor/set read) while the build audit sees 16,404 in-frustum triangles and 0.372
union coverage — geometry is present. **Shot 8** is the readable control (median
36.18, actors/set/concrete/sun reads) with a comparable 16,054 triangles and 0.978
coverage. The two-still cap forbids a second void shot.

## Raw-pixel observations (ffmpeg rgb24, 720x1280)

| shot | PNG SHA-256 | mean RGB | lum mean/p10/p50/p90 | edge(gx+gy) | strong edge frac | actor px | modal RGB (frac) | near-modal tol2 |
|---:|---|---|---|---:|---:|---:|---|---:|
| 7 | `43ec2217f2a6781861cf25fb1d0d6b6713cb482fbfc67d433f73152e6c931621` | [12.44, 15.01, 17.32] | 14.51 / 0.7 / 13.0 / 14.0 | 1.615 | 0.02083 | 1752 | [8, 14, 21] (0.2857) | 0.5882 |
| 8 | `902ae23a587d93434cfb0913e70b2c50098c77c429d10853d6c0e34aedfcf38b` | [45.21, 37.57, 27.52] | 38.71 / 13.0 / 36.18 / 68.84 | 2.973 | 0.07781 | 10335 | [8, 14, 21] (0.0106) | 0.0249 |

Reference thumbnails (comparison only, native sizes):

| shot | reference size | mean RGB | lum p10/p50/p90 | edge(gx+gy) |
|---:|---|---|---|---:|
| 7 | [960, 426] | [101.46, 100.09, 103.49] | 35.15 / 105.31 / 194.1 | 6.013 |
| 8 | [720, 426] | [111.83, 112.38, 121.11] | 50.66 / 107.54 / 199.35 | 7.452 |

## ASCII luminance thumbnails (generated)

```text
shot 7 generated (20x40, ramp ' .:-=+*#%@')
                                        
                                        
                                        
                                        
                                        
                                        
                                        
:...                                    
-:::.                                   
.....                                   
                            .           
                           ..          .
       .                   .:.:::::----:
     .                    ....:...::--::
.....                        ...:..::::.
 :.                                .....
.                                      .
                                        
      .                                 
....:.: .                               
```

```text
shot 7 reference thumbnail (comparison only)
.. ======:.. ..-----.. ......... -------
-===+++==:.....-----.........:=======---
+##%%%%%+:.....-------------=========-:-
%%%%%%#*:......-------==-============-:-
*#####*-::----===++*=---======+******-:-
======-::.--=====++*==######*=%%%####:.-
======-::.+=-==--++*--+#############=:.-
======-:..##+==--=+*:::++=-=++#####+::.-
======-:..=+++=:.+++*##+:-.--=####*-::.-
======:...--=++..=++-::::=.---####+::..-
======::. :---+::+++:..:::.---###*-::..:
======:...:-==+:===+:......:--##*=:::...
======:...-=+++-----:. ....:--##+-::....
==+=+=-:..+++++--===:. -:::.--#*+----: .
======:...++++==++++......-+*+*+-::...  
======:...+++==+++++--:::+**##+=:::.....
======:...====++++++========**=-:::.....
======:...====++++++======---=:::::.....
======:...====++++++======---=:::::.....
======....====++++++==========:::::.....
```

```text
shot 8 generated (20x40, ramp ' .:-=+*#%@')
      .:::::::::::         .:::.....::::
      .:::::::::::        ..::....:::::-
    ..::::::::::::::::::::..::....::::::
  ..:---:::::::::::::::::..::....::.    
....::-:::::::::::::::::..........::::::
....:::::::::...:.......::....  .. ...::
......::.......     ....:..............:
     ........    ..... ....:...  ......:
     ......::.   :::::.   ..  ..........
.....:::::::::...::::::::...............
.......................................:
  ..............:......................:
......::::::.:::::.:::::::::::::..:..::.
.......:::.....::..:..:::.::.....::..:..
........:...:.::.:::::::.:............  
...............::...................... 
                                      . 
                                        
                                        
                                        
```

```text
shot 8 reference thumbnail (comparison only)
... ---------:.. :--------:..  ........:
----------------------:-:::.......::::::
==========---------------::...::::::::::
==========-----------------:::::::::::::
==++++++++---*########**+=-:::::::::::::
######%%#%-:-=============::::::::::::::
##########-:-=========*###=:::::::::::::
##########=.-==========*##*:::::::::::::
##########=:-:==-==-====+#*-------------
##########=:-:-----=======++++===--=----
##########=::..-:-==-=====+###*+-===::::
##########=...:-:-:--=====+#*+=+***+--::
##########=...:=:.:-===========+**######
######*#**=. .----===========-=======++*
########**-...==============+-===-:--===
########**-:.:=============-=====-  :===
########*+-:.-=======+=====-=====:  :===
++******+=:..-+++====+=====--====:  :===
===+++++=-:..-+++===========--===:  :===
========--:..-++++============-===..-===
```

## Sheets

| shot | sheet | SHA-256 |
|---:|---|---|
| 7 | `/root/.agentcraft/bunker-rebuild/worktrees/workspace/kit-t19/shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild3/diagnostics/sheets/shot_07.jpg` | `71927873afe0e67e3a152512395a79f733ec1c95724d9569961fc2a17cee20da` |
| 8 | `/root/.agentcraft/bunker-rebuild/worktrees/workspace/kit-t19/shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild3/diagnostics/sheets/shot_08.jpg` | `361d0937c5482ebc00abb28a8cc7a1bc513c024d6787ea975f990faea429d0eb` |

## Vision review / t8 answer

- Both generated PNGs decode to pixels **exactly equal** to g2's stills (shot 7 and shot 8 mean absolute pixel difference 0.0, max 0, different-pixel fraction 0.0);
  their file SHA-256 differs only because the PNG container bytes differ. The same harness,
  render settings, world, camera dot (>=0.999999914) and actors were used, so the observed near-void is
  reproducible, not a stale or mismatched render state.
- Shot 7 is a flat world-colour floor: median lum 13.0, p90 14.0, contrast 13.3, only 6809 exact colours, 0.5882 of pixels within ±2 of modal RGB [8, 14, 21], edge 1.615, strong-edge fraction 0.02083, 1752 actor-colour pixels.
- Shot 8, with the same renderer and materials, is readable: median lum 36.18, p90 68.84, contrast 55.84, 14822 exact colours, edge 2.973, strong-edge fraction 0.07781, 10335 actor-colour pixels. Reference thumbnails have 6.013 / 7.452 edge signal, so generated detail is far below reference.
- Verdict on t8 hypotheses: **supported** = inverted SUN illumination (audit: rays travel upward,
  14/14 shots) plus world strength 0.20 too weak to rescue it. **Not supported by pixels** =
  render-state mismatch (identical decoded pixels under identical harness), global shader/material
  darkness (shot 8 reads with the same materials), inverted normals/backface culling and occluding
  wall interiors (audit: ~50/50 front/back on closed solids, no camera-inside or cross-object
  occluders, all GLBs imported/visible/scaled/material-assigned).
- Global state observed by the build audit (g3-only copy, frozen files untouched): engine
  `BLENDER_EEVEE`, view transform `AgX`, harness look `AgX - Medium High Contrast`, exposure 0.0,
  gamma 1.0, world `WLD_BunkerSky` colour [0.045, 0.062, 0.092] strength 0.20, SUN
  `LGT_Sun_HardUpperRight` energy 3.45, shadow=True, hide_render=False (visible) but aiming
  upward; area fills 55.0 / 72.0. Fixes must flip the SUN aim into the set; world strength and
  exposure should only be raised if shot 7 remains a world-colour floor after the flip.
- Scene-side fix list for t4: flip the SUN aim so rays point down into the set (target
  `-sun_direction`, not `+sun_direction`), then raise ambient/world strength and/or exposure only
  as needed; keep current AgX view transform, `AgX - Medium High Contrast` look, gamma 1.0, camera
  mapping and actor placement, which the pixels show are working in shot 8. Re-check that shot 7's
  triangle-rich frame becomes non-void before the single final pass.

Evidence JSON: `rebuild3/diagnostics/evidence/diagnostic_pixels.json`.
