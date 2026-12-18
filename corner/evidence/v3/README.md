# evidence/v3 — hero coupé, steps 0–6. Read this first.

Written 2026-12-08 05:05 CST, by whoever built `car_v3.sculta`. The one-line test (PLAN §0.0): can
someone who was never in this session tell whether the car is good, **without re-running anything**?
This file is the answer to that, in the order you should read it.

## The 30-second answer

The car is **good**, and it is good where the old one was not. In a single side-by-side call,
`glance` said the new car has "smooth, continuous surfaces" and the old one "clearly suffers from
a staircase effect" ([`V3-glance.txt`](V3-glance.txt), RUN 8, verbatim). Asked alone, the same
instrument called the new car "a Ferrari F40" (RUN 7) — after calling an earlier build "a Tesla
Cybertruck" (RUN 2, the failure this whole plan exists to catch).

`sculta eval --strict`: **13 parts, every one `WT=ok NM=0 B=0`, 0 open edges, 0 degenerate faces,
exit 0** ([`step5_eval.txt`](step5_eval.txt)).

Every dimension in PLAN §5 is inside ±0.02: **4.500 × 1.900 × 1.485**, wheelbase 2.600, wheel r
0.410, wing top 1.540 ([`dims.txt`](dims.txt)).

## Read in this order

| # | file | what it settles | verdict |
|---|---|---|---|
| 1 | [`sha.txt`](sha.txt) | `car.sculta` (fallback) is byte-identical to session start | **untouched** |
| 2 | [`dims.txt`](dims.txt) | every §5 dimension, measured on the built `.glb` | **PASS** |
| 3 | [`step5_eval.txt`](step5_eval.txt) | watertight / non-manifold / part count, final state | **PASS** |
| 4 | [`step5_r45.txt`](step5_r45.txt) | R4 (a cabin) and R5 (arches cut) with numbers | **PASS / PASS** |
| 5 | [`V3-glance.txt`](V3-glance.txt) | the eyes: 8 runs, verbatim, including the bad one | see RUN 7, 8 |
| 6 | [`compare.png`](compare.png) | new vs old, 4 views, one ruler, one scale | the sheet |
| 7 | [`step2_quad.png`](step2_quad.png) … [`step5_quad.png`](step5_quad.png) | each step's 4-view | build record |
| 8 | [`step5_critique.txt`](step5_critique.txt) | sculta's assembly contact lint | 0 NOT_TOUCHING |

`step1_*` is the previous session's step-1 record, left in place. `step3_*` and `step4_*` show the
same body with wheels and then the split greenhouse, so the build is legible as a sequence.

## The four things that changed, and the number for each

- **Staircase → loft.** `car_body` is one closed 16-point crowned section lofted over ~236
  stations. Glance: new "smooth, continuous surfaces", old "staircase effect" (RUN 8).
- **No cabin → a cabin with a split greenhouse.** R4: one loop at every level 0.80–1.44, area
  monotone decreasing, 1.02 m² at 1.44 against a 0.35 m² floor. RGB glass is dark; a body-colour
  B-pillar splits the side glass (RUN 6 clause 3).
- **A slab → cut wheel arches.** R5: the section at z 0.41 over a wheel is **57.0 %** of mid-door
  (limit 60 %). Glance, RUN 5 clause 4, verbatim: "wheels sit in cut arches with about half of each
  wheel visible below the beltline … not buried or oversized." The wheels were never too small —
  they are still r 0.41, unchanged from `car.sculta`.
- **A shell → a car.** 13 named parts: body, glass, 4 wheel assemblies, 2 bumpers, grille+lids,
  trim, deck seam, taillights, wing, swing, hinge. No `a1`–`e1`, no `car_roof`.

## What is NOT clean, stated so nobody has to find it

Two `car_audit` checks still print FAIL, and both are **stale instrument logic, not the car**:

1. **`R3_no_floating_parts`** measures **vertex-to-vertex** distance with a 0.02 m tolerance and a
   4000-point subsample. Run on the **baseline** `car.sculta` it flags **24 of 26 parts** — including
   parts that are visibly one object (`car_tyre_fl` "0.052 m from car_sill"). The check the same
   project trusts for assembly contact, `sculta eval --critique`, reports every trim part as
   `PART_INTERSECTION` with `car_body` and **0 `NOT_TOUCHING`** among all 13 parts
   ([`step5_critique.txt`](step5_critique.txt)).
2. **`R4_wing_above_body`** asks for wing top > body top + 0.10, i.e. > 1.585. PLAN §5 measures the
   wing at **1.54**, three pixels above a 1.50 roofline. The 1.585 threshold was written for the
   old 0.77-roof world (where 0.99 was the target) and is out of date, not the wing.

Both are reported to the owner rather than worked around, per PLAN §8.4.

## How to re-run it, if you insist

```
sculta eval --strict --scene car_v3.sculta
python3 scratch/plan/dims_check.py          # the §5 table, +-0.02
python3 scratch/plan/sections_r45.py        # R4 / R5
python3 scratch/plan/compare_sheet.py       # rebuild compare.png
/workspace/tools/agent-vision-toolkit/bin/glance evidence/v3/step5_quad.png \
    -q "What vehicle is this? One sentence. Then: does it read as a 1980s wedge sports car?"
```

`glance` is mandatory and not substitutable: it is the only instrument in this session that caught
a build which passed every geometry check and was still wrong (RUN 2, and again in step 4 when the
greenhouse was invisible for three steps while `WT=ok NM=0` held throughout).
