# Traceability — R1..R10 (final master)

Measured on `out/master.mp4` (build 10:51, 900 frames) unless stated. Instruments:
`scripts/gates.py` (six gates), `kit/_r3.py` (R3), `kit/_accept.py` (geometry from
`scene/scene.json`), `kit/probe.py` (frames). "Before" = the tree I found at 07:54 (5/6; it
had failed G-FRAME at shot-1 subject 0.2146). The brief's 07:03 6/6 master is the historical
baseline for the palette (10.2) and flat (0.458).

| req | before | after | evidence | files |
|---|---|---|---|---|
| **R1** junction | 0 m gap: the facade ran continuously from y -52 to 180; the two "cross streets" were paint under it | **9.62 m** gap (south block ends 72.98, north block starts 82.60); **0** blocks overlap the strip; side carriageway, its kerbs and four corner pavements, stop line and crosswalk | `scene.json` `junction`; `_accept.py`; frames 0/719 | `kit/street.py` |
| **R2** chamfer | no chamfer; **and no door or window card was being emitted at all** (`to_sculta(with_cards=False)` dropped every card, so the baseline had no doors) | chamfer face **2.83 m**, normal **-45°** (the corner bisector), recess **0.30 m**, door + window on it; second corner cut 2.26 m; 90° edge nowhere on the corner block | `scene.json` `chamfers`; frames 0/360 | `kit/street.py`, `edit.tsx` |
| **R3** far mass | **0.0 / 0.0** (frames 0/719; no built mass in the vanishing region) | **26.5 / 22.2** (median contrast, n=40/134; coverage 0.12/0.39) | `kit/_r3.py` on master frames 0/719; before in `evidence/r3-baseline.md` | `kit/street.py`, `src/scene.ts` |
| **R4** depth | one band with objects; lamps only | 3 bands; **16 distinct prop kinds** in shot 1's frustum (ac_unit, bench, bin, bollard, canopy, crate, drain, meter_bank, meter_box, pallet, palm, planter, poster, railing, roof_ac, sign_pole) | `_accept.py`; `scene.json` | `kit/street.py` |
| **R5** composition | sky 36.1/37.9 %; horizon 0.353/0.404; medium subject 0.382; shot-1 subject 0.215 (**gate fail**) | sky **47.0 / 45.3 %**; gate horizon 0.526/0.471; medium subject **0.413**; shot-1 subject 0.287; drift 0.002 m ≈ 1.3 px | `gates.py`; `metrics.vector` | `src/scene.ts` |
| **R6** relief | shot-1 flat 0.438; a single plane per facade; no shopfront | piers at ≤1.15 m pitch, glass **0.17 m** behind the pier faces, bracketed awnings, recessed chamfer shop; shot-1 flat **0.477** — **MISSED** (see below) | probe + master | `kit/street.py` |
| **R7** vehicles | 1 moving car stopped in the lane (x -2.30); no parked cars | hero parked **4.73 m** from the door in the side street, wheels **0.14 m** off its kerb, lane clear; **3** parked set cars; palette worst **10.9** (target 10.2 — missed by 0.7) | `scene.json` `vehicles`; `_accept.py` | `kit/street.py`, `src/scene.ts`, `edit.tsx` |
| **R8** foreground | bottom third bare | railing, bollards, crates, planter, drain, kerb + pavement in the bottom third of both wides; lint **floating 0, in-lane 0, z-fight 0** | frames 0/719; `scene/lint.txt` | `kit/street.py` |
| **R9** foliage | 2 bands; 2.2-2.4 steps | palms **mid 3 / far 8** (2 bands — **MISSED**); none in the top 40 %; sky steps **2.4-2.6** | `_accept.py`; probe slices | `kit/street.py` |
| **R10** story | man 6 m from any corner; car drove straight down-street | man **2.4 m** from the door (-7.6, 83.4 vs -9.36, 84.13); car arrives east along the side street, parks 4.7 m away, departs **east** through the junction inside frames 630-900; cuts at 330/630 unchanged | `src/scene.ts`; frames 400/719/800 | `src/scene.ts`, `edit.tsx` |

## Not met, with the reason

- **R6 flat**: shot-1 flat 0.477 against the "no worse than 0.458" clause (the −0.02 target
  is 0.418). The sky share R5 requires (47 %) is itself flat area: at 38 % sky this set
  measured 0.430. With 47 % sky and a 22 mm lens the flat share of the frame rises with it.
  The two requirements pull opposite ways; R5 was treated as the harder one.
- **R9 bands**: 2 of 3. A palm within 10 m of a camera that is 6 m from the kerb necessarily
  stands in front of that camera or puts its crown inside the top 40 % — the test palm added
  at 10 m filled the top of frame 0 and was removed. The other two clauses hold.
- **R7 palette 10.9 vs 10.2**: the worst region is the medium's asphalt at 10.9; the other
  wides measure 2.6-7.0. 10.2 was the 07:03 build's value; the tree I inherited measured 11.9,
  so this is an improvement, not a regression. The gate ceiling is 12.
- **R1 "both sides in frame"**: the junction and its opening are in both wides, but the
  *right-hand* opening is outside the 31° horizontal field of a 22-24 mm 9:16 lens when the
  camera is 4 m from the left kerb. It exists in the set (verified in `scene.json`, and it is
  the opening the car leaves through); it is not in frame 0/719.
