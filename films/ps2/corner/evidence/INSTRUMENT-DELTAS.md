# INSTRUMENT-DELTAS — the two verified patches landed, measured

Run 2026-12-08 02:15–02:35 CST by the landing session. Read-only with respect to `car.sculta`
(md5 `393a63a8a397604d0a3e3b66cd442140` unchanged, before and after). Three files changed:
`kit/glbmesh.py`, `kit/car_audit.py`, `kit/_coupe.py`.

    python3 kit/car_audit.py        before: exit 1 (7/9)   after: exit 1 (7/9)
    python3 kit/seat_margin.py      before: exit 0 PASS    after: exit 0 PASS
    fordma eval --strict --scene car.sculta   exit 0 (read-only, unchanged)

Patches applied exactly as shipped; both `git apply --check` clean from the repo root, no hunk
rejected, no hand-merge:

    evidence/PROPOSED-glbmesh.patch      applied cleanly
    evidence/PROPOSED-car_audit.patch    applied cleanly

---

## 0. Read this first: the two measurements are on different exports

The gates read **`media/car.glb`** (md5 `21ea744a…`, 22:56, **26 nodes / 13 meshes**).
`evidence/PROPOSED-gate-deltas.md` says its figures were measured on **`/tmp/verify-proven/now.glb`**
(md5 `32cf31ef…`, **29 nodes / 13 meshes**), freshly exported from the same `car.sculta`.

Same source file, different export generation. So the proposal's tables are right about its own
export and **do not line up row-for-row with what the live gates print**. Both are reproduced below;
the table the gates will actually show is §2 (`media/car.glb`), and §3 is the proposal's export for
comparison against `PROPOSED-gate-deltas.md`.

---

## 1. Defects fixed, confirmed independently on `media/car.glb`

All four are instrument corrections. Confirmed by direct measurement here, not taken on trust.

| defect | evidence on `media/car.glb` |
|---|---|
| node names keyed by **mesh** index | pre-patch `glbmesh` reported **13 names for 26 nodes**; `part_triangles("b1")` = 0 tris. Post-patch: **26 distinct names, no name shared by 2 nodes**; `part_triangles("car_roof")` = 12 tris. |
| XOR-multiply vertex hash collides | `car_body` 132 points → **122** hashes (10 lost); `car_hub_fl` 64 points → **52** hashes (12 lost). Post-patch `exact_point_ids` (lexicographic `np.unique`, cannot collide): 132 and 64. |
| substring name filtering | **NOT FIXED — see §6.** `part_triangles(path,"car_tail")` still returns **36** tris (car_tail 12 + car_taillights 24) because the filter is still `name not in t["name"]`. The patch does not touch `part_triangles`. |
| `islands()` same collision | `car_hub_fl` 2 islands pre-patch → **1** post-patch; `car_hubs` on now.glb 2 → **4** (the 4 wheels). |

---

## 2. `kit/car_audit.py` on `media/car.glb` — the export the gates read

### 2a. Part rows that change

| part | row | before | after | why |
|---|---|---|---|---|
| car_apillar | tris/edges/isl | 24 / 36 / 2 | 24 / 36 / 2 | unchanged |
| car_body | edges, **nm** | 387, **3** | 390, **0** | hash collision corrected: 3 "non-manifold" edges were a false weld |
| car_bumper_nose | tris/edges/isl | 36 / 54 / 3 | 12 / 18 / 1 | node-name fix: the row no longer merges both bumpers |
| **car_bumper_tail** | **new row** | *absent* | 12 / 18 / 1 | node-name fix: tail bumper was unreadable |
| car_cowl | tris/edges/isl | 60 / 90 / 5 | 12 / 18 / 1 | row no longer merges car_cowl + others sharing mesh 0 |
| car_deck | new row | *absent* | 12 / 18 / 1 | node-name fix |
| car_deck_seam | new row | *absent* | 12 / 18 / 1 | node-name fix |
| car_glass_band | tris/edges/isl | 24 / 36 / 2 | 12 / 18 / 1 | row no longer merges with windscreen |
| car_hub_fl | tris/edges/**nm**/isl | 112 / 160 / **8** / 2 | 28 / 42 / **0** / 1 | 12 hash collisions removed |
| car_hub_fr | new row | *absent* | 28 / 42 / 0 / 1 | node-name fix |
| car_hub_rl | new row | *absent* | 28 / 42 / 0 / 1 | node-name fix |
| car_hub_rr | new row | *absent* | 28 / 42 / 0 / 1 | node-name fix |
| car_roof | new row | *absent* | 12 / 18 / 0 / 1 | node-name fix (was glued to car_swing) |
| car_sill | new row | *absent* | 12 / 18 / 0 / 1 | node-name fix |
| car_tail | new row | *absent* | 12 / 18 / 0 / 1 | node-name fix |
| car_tyre_fl | tris/edges/isl | 176 / 264 / 4 | 44 / 66 / 1 | row no longer merges all four tyres |
| car_tyre_fr / _rl / _rr | new rows | *absent* | 44 / 66 / 0 / 1 each | node-name fix |
| car_windscreen | new row | *absent* | 12 / 18 / 0 / 1 | node-name fix |

Totals: **13 part rows → 26**. Total triangles unchanged at **832**. Total open edges unchanged at
**0**. Total `nm` **11 → 0**.

### 2b. Gate rows that flip on `media/car.glb`

| gate row | before | after | why |
|---|---|---|---|
| R3_open_edges_zero | PASS | PASS | |
| R3_no_floating_parts | FAIL | FAIL | unchanged (contact test still reports everything floating — §6) |
| **R4_wheels_4** | **PASS** | **FAIL** | **real pass/fail flip — see §4** |
| R4_arch_cut_at_every_wheel | PASS | PASS | but it now examines **1** arch, not 4 (§4) |
| R4_bumper_at_nose | PASS | PASS | |
| R4_bumper_at_tail | PASS | PASS | |
| **R4_boot_deck_or_deck_seam** | **FAIL** | **PASS** | `car_deck` / `car_deck_seam` became readable; the parts were always in the file |
| R4_wing_above_body | PASS | PASS | |
| R4_named_parts_ge_6 | PASS | PASS | |
| **score** | **7/9** | **7/9** | |

### 2c. Contact rows (nearest other part) — changed

| part | before | after |
|---|---|---|
| car_backlight | 0.023 car_cowl | 0.023 car_deck |
| car_bonnet | 0.020 car_glass_band | 0.020 car_windscreen |
| car_bumper_nose | 0.052 car_tyre_fl | 0.061 car_bonnet |
| car_bumper_tail | — | 0.097 car_tail |
| car_cowl | 0.015 car_glass_band (touching) | **0.034 car_bpillar (FLOATING)** |
| car_deck / car_deck_seam | — | 0.023 car_backlight / 0.081 car_backlight |
| car_glass_band | 0.015 car_cowl (touching) | 0.015 car_roof (touching) |
| car_hub_fl | 0.170 car_bumper_nose | 0.170 car_sill |
| car_hub_fr/_rl/_rr | — | 0.170 car_sill each |
| car_roof | — | 0.015 car_glass_band (touching) |
| car_sill | — | 0.052 car_tyre_fl |
| car_tail | — | 0.041 car_deck |
| car_tyre_fl/fr/rl/rr | 0.052 car_bumper_nose | 0.052 car_sill |
| car_windscreen | — | 0.020 car_bonnet |

Floating count **11 of 13 → 24 of 26** — a consequence of splitting merged rows apart, not a model
change.

---

## 3. Same patches on the proposal's export (`now.glb`) — for comparison with PROPOSED-gate-deltas.md

| gate row | before | after | proposal predicted (both) | agree? |
|---|---|---|---|---|
| R3_open_edges_zero | PASS | PASS | PASS | yes |
| R3_no_floating_parts | FAIL | FAIL | FAIL | yes |
| R4_wheels_4 | PASS | PASS | PASS | yes |
| R4_arch_cut_at_every_wheel | FAIL | FAIL | FAIL | yes |
| R4_bumper_at_nose | **PASS** | **FAIL** | FAIL | yes |
| R4_bumper_at_tail | **FAIL** | **PASS** | PASS | yes |
| R4_boot_deck_or_deck_seam | FAIL | FAIL | FAIL | yes |
| R4_wing_above_body | PASS | PASS | PASS | yes |
| R4_named_parts_ge_6 | PASS | PASS | PASS | yes |
| score | 5/9 | 5/9 | 5/9 | yes |

Part rows on `now.glb`:

| part | before | after | proposal | agree? |
|---|---|---|---|---|
| car_hubs | isl 2 nm 24, e288 | isl **4** nm **0**, e312 | "isl 2 nm 0 e312" | **DISAGREE on islands: 2 → 4, not 2 → 2** |
| car_trim | isl 3 nm 6, e44 | isl 3 nm 0, e54 | isl 3 nm 0 e54 | yes |
| car_roof | isl 2, e36 | isl 1, e18 | isl 1 e18 | yes |
| car_swing | absent | isl 1, e18 | isl 1 e18 | yes |
| a1 … e1 | merged into "a1" (192 tris) | 16 separate rows | 16 rows | yes |

`car_hubs` islands **2 → 4 is the correct instrument reading** (there are four wheels). The
proposal's own `PROPOSED-gate-deltas.md` §3 says isl 2 → 2 and §7 says "car_hubs islands going
2 → 4" — §7 is right, its §3 table cell is a typo. Recorded, not silently reconciled.

---

## 4. Flags — pass/fail changes other work may have depended on

**(a) `R4_wheels_4` PASS → FAIL on `media/car.glb`. This is the row to look at.**

The check is `len(islands(parts[wheel_names[0]]["T"])) == 4`. Pre-patch, one node name carried all
four tyres (mesh keying), so `wheels[0]` = `car_tyre_fl` had 4 islands and the count was 4. Now the
four tyres are four rows and `wheels[0]` = `car_tyre_fl` is **one wheel with 1 island**, so the check
fails — even though `media/car.glb` genuinely has **four** wheel parts (`car_tyre_fl/fr/rl/rr`).

So the *row* now fails while the *car* still passes the intent. The instrument is still wrong: it
asks "how many islands does the first wheel have" when it means "how many wheels are there". That
bug was masked by the name bug. **Before this patch the row passed for the wrong reason; after it
fails for the wrong reason.** Any earlier claim that "the car has 4 wheels, R4_wheels_4 PASS" was
not measuring wheel count. Not fixed here — out of scope (three files, and it is a logic change, not
one of the four verified defects). Flagging it rather than explaining it away.

**(b) `R4_arch_cut_at_every_wheel` still PASS but now samples one arch.** Same root cause: `centres`
is built from `wheels[0]` only. Pre-patch that node held all four tyres → 4 arches; post-patch it
holds one → **1 arch, `[('left','cut')]`**. The row passes on a single wheel. It previously covered
four. Not a flip, but a coverage loss that the PASS hides.

**(c) `R4_bumper_at_nose` / `_tail` are both PASS on `media/car.glb` after the patch, so the
nose/tail fix is invisible in the gate rows here.** It is visible in the printed lists: before,
`nose: ['car_bumper_nose','car_cowl']  tail: ['car_bumper_nose']` (the *same* part reported at both
ends — the pre-patch nose was reading the tail z); after, `nose: ['car_bumper_nose']
tail: ['car_bumper_tail','car_tail']`. On the proposal's export it does flip exactly as it predicted
(§3). Geometry confirms the fix: `car_lights` (headlights) sit at glTF z **+2.220..+2.270**, so
**+z is the nose**, and the patch's `("nose", body_hi[2]), ("tail", body_lo[2])` maps that correctly.

**(d) `R4_boot_deck_or_deck_seam` FAIL → PASS** is also a correction, not progress: `car_deck` and
`car_deck_seam` were in the file all along and were unreadable. Do not read this as the boot deck
being modelled tonight.

**Housekeeping:** I briefly clobbered the pre-existing untracked `evidence/car_audit.txt` with a
post-patch run. It has been restored byte-for-byte from the pre-patch run (43 output lines,
`diff`-identical, matching the surviving `evidence/car_audit.json` from the same 22:56 run). Recorded
here so it is not mistaken for an untouched artifact.

---

## 5. `kit/_coupe.py` — `cabin_check` and the roof reference

### New behaviour

`Car.__init__(path, allow_fallback=False)`:

1. `car_roof` yields triangles → `roof_under` = its underside, `roof_src = "car_roof part underside"`.
2. `car_roof` yields none and `allow_fallback` is False → **raises `RoofMissing`**, naming the file
   and every node name found, and returns no number.
3. `car_roof` yields none and `allow_fallback=True` → glass band top, else whole-car bbox, with
   `roof_src` prefixed `"FALLBACK (explicit):"`.

Guard exercised by monkeypatching `car_roof` away on `media/car.glb`:

    RoofMissing: no car_roof part in media/car.glb: C2/R6 have no roofline to measure heads
    against, so this gate cannot return a number.  Node names found (26): car_apillar,
    car_backlight, car_body, car_bonnet, car_bpillar, car_bumper_nose, car_bumper_tail,
    car_cowl, car_deck, car_deck_seam, car_glass_band, car_hub_fl, car_hub_fr, car_hub_rl,
    car_hub_rr, car_lights, car_roof, car_sill, car_tail, car_taillights, car_tyre_fl,
    car_tyre_fr, car_tyre_rl, car_tyre_rr, car_windscreen, car_wing.  Pass allow_fallback=True
    only to measure against a knowingly different surface (glass band top, else whole-car bbox).

    allow_fallback=True  -> roof_under 0.715  roof_src "FALLBACK (explicit): glass band top …"

### `roof_under` / `roof_src`, before vs after

| | roof_under | roof_src |
|---|---|---|
| pre-patch `_coupe.Car("media/car.glb")` | **0.7707** | glass band top (car_roof part absent from this export) |
| post-patch `_coupe.Car("media/car.glb")` | **0.7200** | **car_roof part underside** |

**New ceiling: `roof_under = 0.7200` m, `roof_src = "car_roof part underside"`.** The 0.0507 m
correction is the silent fallback being removed — the glass band ran to 0.7707, the roof underside
is 0.7200 (glass band top itself measures 0.7150; the pre-patch 0.7707 came from a `glass` substring
match that also pulled in the windscreen and backlight up to 0.777).

### `cabin_check(data, car_glb)`

    R7 driver: {"ok": false, "why": "no pose glb or no seat in blocking.json"}
    R7 carl:   {"ok": false, "why": "no pose glb or no seat in blocking.json"}

Both seats report `ok: false` for a reason unrelated to this patch: `blocking.json` has no
`car_box.seat` (only `half_len/half_w/height`), so `cabin_check` never reaches the roof comparison
at all. The 0.7200 reference is therefore in place and correct but **not exercised by a real seat on
current blocking.json** — `cabin_check` returns "cannot measure", not "pass". Worth knowing before
anyone quotes R7 as green.

Full `_coupe.py` run on `out/master.mp4` completes; print line:
`_coupe: out/master.mp4, 30 of 900 frames sampled; roof 1.610 m (car.glb roof 0.720 m)`.

---

## 6. What the patches did NOT fix (do not assume otherwise)

**Substring name filtering is still live.** The brief lists it as defect #3 and both patches are
supposed to fix four defects, but `PROPOSED-glbmesh.patch` contains no change to `part_triangles`,
which still reads:

    for t in triangles(path):
        if name and name not in t["name"]:      # <- substring, not equality
            continue

Measured on the patched tree: `part_triangles("media/car.glb", "car_tail")` = **36 tris**
(`car_tail` 12 + `car_taillights` 24). Likewise `"car_roof"` would match any future
`car_roof_x`, and `"glass"` matches `car_glass` + `car_glass_band` + `car_windscreen` + `car_backlight`
— which is exactly the 0.7707 figure above. This defect is **open**, it just no longer shows up on
`car_roof` because that node is now readable in its own right. I did not change it: it is a
behaviour change to a shared reader that other live gates depend on, and it is not in either patch.

**The contact test is unchanged** (PROPOSED-gate-deltas.md §6): every part still reports floating
because it is a vertex-to-vertex minimum, not point-to-triangle.

**One new failure mode in the name fix, not a defect on these files.** `mesh_nodes` is built from
*all* nodes, but the transform comes from `mats[ni]` (`node_mats`, which walks the scene roots). A
mesh node that is not reachable from the scene graph would now raise `KeyError` where the old code
fell back to identity. Verified **0 unreachable mesh nodes** on both `media/car.glb` (26/26) and
`now.glb` (29/29), so it cannot fire today. Noted for whoever next exports with an orphan node.

---

## 7. `evidence/` files touched

    evidence/INSTRUMENT-DELTAS.md         this file (new)
    evidence/car_audit.txt                restored to its pre-patch content (see §4 housekeeping)

Source changes (`git diff --no-index orig kit`):

    kit/glbmesh.py      +20 −10  (node-name keying, exact_point_ids, unique_edges)
    kit/car_audit.py    +2 −5    (islands uses exact_point_ids; nose/tail mapping)
    kit/_coupe.py       +20 −6   (RoofMissing, allow_fallback, explicit FALLBACK labels)

(`git diff --no-index` stats; comment lines count, so the two patches' own `@@` hunks are smaller.)
