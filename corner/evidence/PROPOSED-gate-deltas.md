# PROPOSED — before/after for the two held patches

**Re-measured 2026-08-12 02:10 CST against car.sculta `md5 393a63a8…` (01:51)**, after cross-checking
against session 28 (`#7/#27 car export dedupe`). Supersedes the 01:58 version, whose export claims
were wrong. **No repo source was modified.**

    car.sculta   393a63a8a397604d0a3e3b66cd442140   (01:51, 29 nodes, 13 meshes)
    export      /tmp/verify-proven/now.glb

Patches, both `git apply --check` clean from the repo root:

    evidence/PROPOSED-glbmesh.patch      3 changes in kit/glbmesh.py
    evidence/PROPOSED-car_audit.patch    2 changes in kit/car_audit.py

---

## 0. Corrections to my own earlier report

Session 28 was right on two things and I was wrong. Recorded here rather than quietly dropped.

**(a) "The export draws a cylinder wrong / deforms parts" — FALSE.** I claimed
`cyl(0.10,1.00)` sharing a mesh with `cyl(0.50,0.20)` at scale `[0.2,5,5]` becomes an ellipse.
It does not: **both** cross-section axes get ×5, so the circle stays circular (r 0.10→0.50) and
only the height changes (1.00→0.20) — exactly the target cylinder. Measured volume ratio
**1.000** on same-axis and cross-axis cases alike. The shell is right and I misread the shape.

**(b) "The shipped `media/car.glb` is a wrong export with 0.53 m errors" — FALSE.** Its source is
`scratch/coupe/car_rebuild_r1r4.sculta`, not `final5.sculta`, and against that file it is
**26/26 parts, worst deviation 1.000 → 0.0000**. The differences I reported were my comparing it
to the wrong source file. It is *stale* (22:56, an older generation of the car) but not
*malformed*.

Neither correction touches the two patches below, which are the instrument fixes.

---

## 1. This is the one that matters: the name bug got much worse

`glbmesh.triangles()` keys the name by **mesh** index (`glbmesh.py:93-96`), so every node sharing a
mesh is labelled with the first node's name. On the current car the export is **29 nodes, 13
meshes** — mesh 0 is shared by **16** parts (the `a1..a8, b1..b3, c1, c2, d1, d2, e1`
staircase), mesh 8 by `car_roof` and `car_swing`.

    glbmesh reports 13 names for 29 parts:
      a1 (192 tris = 16 parts merged), car_body, car_cabin_void, car_flare, car_glass,
      car_hinge, car_hubs, car_lights, car_roof, car_taillights, car_trim, car_tyres, car_wing

    part_triangles("b1")        ->   0 tris     (present in the file, unreadable)
    part_triangles("e1")        ->   0 tris
    part_triangles("car_swing") ->   0 tris
    part_triangles("car_roof")  ->  24 tris     (roof + door)
    part_triangles("a1")        -> 192 tris     (16 staircase parts)

**Nothing is missing from the file.** Verified on a controlled case (`twin.sculta`): two identical
same-material boxes at x ±3 give 2 nodes, 24 triangles, both at the right positions, both named
`a`. It is a reader bug.

### The consequence that breaks #7's headline test

`_coupe.py:166` takes the C2 roofline from `part_triangles("car_roof")`:

    C2 roofline as measured today : 0.400 m   <- the open door's bottom edge
    true roof underside           : 0.747 m
    error                         : 0.347 m

R6/E2 — "no head above the roof" — is measuring heads against a door edge, 0.35 m too low. That is
the single largest consequence of either patch and it is in #7's instrument.

## 2. Gate rows on the current car

Current car.sculta scores 5/9, not the 3/9 I reported at 01:58 (the car changed underneath that
measurement).

| gate row | now | +glbmesh | +car_audit | both |
|---|---|---|---|---|
| R3_open_edges_zero | PASS | PASS | PASS | PASS |
| R3_no_floating_parts | FAIL | FAIL | FAIL | FAIL |
| R4_wheels_4 | PASS | PASS | PASS | PASS |
| R4_arch_cut_at_every_wheel | FAIL | FAIL | FAIL | FAIL |
| R4_bumper_at_nose | **PASS** | PASS | **FAIL** | FAIL |
| R4_bumper_at_tail | **FAIL** | FAIL | **PASS** | PASS |
| R4_boot_deck_or_deck_seam | FAIL | FAIL | FAIL | FAIL |
| R4_wing_above_body | PASS | PASS | PASS | PASS |
| R4_named_parts_ge_6 | PASS | PASS | PASS | PASS |
| **score** | 5/9 | 5/9 | 5/9 | 5/9 |

The score does not move, but **which bumper check passes flips**. That is the nose/tail bug being
corrected: today the audit finds a bumper at the tail and reports it as the nose. On this car one
end has a bumper, so exactly one row passes — and it is the wrong row.

## 3. Part-level rows that change

| part | now | +both | why |
|---|---|---|---|
| car_hubs | isl 2 **nm 24** e288 | isl 2 **nm 0** e312 | 24 hash collisions |
| car_trim | isl 3 nm **6** e44 | isl 3 **nm 0** e54 | 4 collisions |
| car_roof | isl **2** e36 | isl **1** e18 | roof + door → roof only |
| **car_swing** | **ABSENT** | isl 1 e18 | **new row** — the open door |
| a1..e1 staircase | **absent as rows** | 16 separate rows | 16 parts unreadable today |

28 distinct points are currently lost to the hash (hubs 24, trim 4). `car_body` and `car_tyres`
were colliding on the 01:43 file but are clean on this one.

## 4. Nose/tail: proven

`evidence/probe-noseonly.sculta` (bumper at the nose only):

| | nose | tail |
|---|---|---|
| current | `[]` | `['car_bumper_nose']` |
| patched | `['car_bumper_nose']` | `[]` |

## 5. Blast radius

| consumer | functions | affected by |
|---|---|---|
| `kit/car_audit.py` (R3/R4) | `unique_edges`, `triangles`, `bbox` | all three changes |
| `kit/_coupe.py` (R6–R10) | `part_triangles(path, name)` | **name fix — 0.35 m C2 shift** |
| `kit/coupe_landmarks.py` (R1) | `triangles` | name fix (grouping by part) |
| `kit/seat_margin.py` | `triangles` | name fix (labels) |

The total triangle count is unchanged; only labels and row grouping move.

## 6. Not in this patch

`car_audit.py`'s vertex-to-vertex contact test reports every part floating (point-to-triangle says
most are touching within 0.015 m). Third change, own re-baseline.

## 7. Scheduling note

Land `PROPOSED-glbmesh.patch` first, then re-run both instruments before comparing anything.
Expect 16 new `a1..e1` rows, `car_swing` to appear, `car_roof` to halve, `nm` to go to 0, and
`roof_under` **0.40 → 0.747**. Any R6/C2 figure quoted before the swap is measured against the
door.
