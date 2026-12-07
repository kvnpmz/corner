# SPEC — The Corner, overcast rebuild

Status: **specification, not code. No source changed. Awaiting approval.**
Target: `/workspace/work/2026-12-06-gta-sa-corner/`
Master under test: `out/master.mp4` (900 frames, 30.000 s, silent) — the 11:01 build.
Reference: `work/ref/mpv-shot0003.jpg` (overcast street, the chosen look), and
`work/ref/top-downview.png` (the blocking the film was never shot to).

Every number below was measured today on the delivered file, not asserted. Where a number is
missing I say so; I do not fill the gap with a guess.

---

## 1. What the owner decided

| decision | value |
|---|---|
| look | **overcast day street** (`mpv-shot0003`) |
| structure | 3 shots, 30 s total, **durations may be re-timed** |
| cameras | may move |
| buildings | **raised to 4–5 storeys** |
| story | car drives in and parks (§R4) → he walks to the door and **gets in** (§R5) → car leaves **with him** (§R6) |
| cast | him + **4–6 background people** |
| faults to kill | **the black slab on the pavement only** — hard shadows deferred (R3) |

## 2. Why today's gates passed a film with these faults

`kit/measure.py` samples **six frames** (0/180/360/539/719/899). Frames 0, 30, 60 … 300 of the
current master are pixel-identical (mean |Δ| **0.000/255**, 11 samples), and shot 2 changes by
0.2–1.6/255 per 30 frames. Six frames cannot see a dead shot or a missing car. So:

> **Instrument rule for this spec: every requirement is measured on every 30th frame (30 of 900),
> at 960 px wide, by one named instrument. An instrument that has not shown red on the 11:01
> master is not an instrument.**

---

## 3. Requirements

Format: requirement — **instrument** (where it lives) — **today** — **target**.

### R1 — The street is tall
Both facades are 4–5 storeys (12–16 m) for the whole visible run; nothing in frame is a
one-storey shed.
**Instrument** `kit/_accept.py` extended: max and per-block `h` of `placed` blocks in
`scene.json`. — **today: max 4.9 m** — **target: ≥ 12.0 m on every block within 40 m of either
wide camera.**

### R2 — The sky is a slot, not half the frame
**Instrument** `src/metrics.py:vector().sky_share` on both wide shots. — **today: 0.470 (f0),
0.453 (f719)** — **target: ≤ 0.25 on every wide frame.**

### R3 — **DEFERRED by the owner (12:27).** Hard shadows are not a requirement.
The black cable stripes and the slab on the pavement stay unless they are removed incidentally
as part of another change. No instrument, no target, not scored. The ID is kept so it cannot be
silently reused for something else.

*Consequence, recorded: this removes the only conflict between R3 and R8. Shot 2's texture may
continue to come from shadow, and its `flat` of 0.202 stays well inside R8's ceiling.*

### R4 — Shot 1 shows the car arriving
The wide opens on an empty kerb; the hero car drives in and parks.
**Instrument** new `kit/_blocking.py`: (a) consecutive-frame mean |Δ| inside shot 1, (b) the hero
car's `scene.json` bbox projected through the shot camera, counted present when the projected
region's pixel change vs a car-absent frame exceeds threshold. — **today: (a) 0.000 across all of
shot 1; (b) car present in 0 frames of shot 1** — **target: (a) ≥ 1 frame pair > 0.5/255;
(b) present in ≥ 90 % of shot 1's last third, absent in its first 10 %.**

### R5 — He walks to the car and gets in
Shot 2 is no longer a man standing still against a wall.
**Instrument** `src/metrics.py:subject_box()` per frame (it already exists and already fails).
— **today: subject found in **0 of 300** shot-2 frames (`subj_h` 0.000 at 360/400/539/600);
horizontal travel 0.000** — **target: subject found in ≥ 90 % of shot-2 frames; its centre x
travels ≥ 0.12 frame width; on the final frame its bbox overlaps the car's projected bbox by
≥ 0.6 of its own area (he is inside it).**

### R6 — The car leaves with him, and it was always there
No pop-in at the frame edge; shot 3 is the car pulling away from the kerb with him in it.
**Instrument** `kit/_blocking.py` car-presence trace over shot 3 + the driver's projected
position. — **today: car absent frames 630–~759 (empty road, 52 % coverage), driver present in the
car as a static mesh** — **target: car present in ≥ 95 % of shot-3 frames; centroid travels ≥ 6 m
of street; driver inside the car bbox on every shot-3 frame.**

### R7 — The street has people in it
Him plus 4–6 others. The cast already has five built characters (`carl`, `driver`, `lenny`,
`rosa`, `wes`) and `edit.tsx` uses two.
**Instrument** new `kit/_crowd.py`: count of figure-shaped components per frame, and their depth
band from `scene.json`. — **today: 1 figure; 3 cast members never placed** — **target: ≥ 5
figures in ≥ 60 % of wide frames; ≥ 1 figure in each of the three depth bands (near <10 m, mid
10–30 m, far >30 m).**

### R8 — The palette is overcast, not noon desert
**Instrument** `src/metrics.py:vector()` — `sat_mean`, `p50`, `flat`. Reference 3 measures
sat 0.328, p50 130, flat 0.264. — **today: sat 0.482/0.485/0.345; p50 160/192/153; flat
0.477/0.202/0.456** — **target: `sat_mean` 0.26–0.40 and `p50` 90–140 on every sampled frame;
`flat` ≤ 0.40 on every frame.**

### R9 — Palms are palms
No detached cuboids around a trunk, no vertical gaps in a trunk, fronds a continuous crown.
**Instrument** `kit/_accept.py`: (a) no solid whose material is not `palm_frond`/`bark` lies
within 1.2 m of a trunk axis above 3.0 m; (b) no vertical gap > 0.03 m between consecutive trunk
segments. — **today: both fail — the frames show separated brown cuboids at trunk height and
gaps between segments** — **target: (a) 0, (b) 0, for all palms within 60 m.**

### R10 — Re-timed so the action fits
The walk to the car needs ~3 s at 1.4 m/s over 4.2 m; it does not fit in a shot that also has to
establish.
**Instrument** `src/scene.ts` parsed: shot list `from`/`dur`. — **today: 330 / 300 / 270** —
**target: 900 frames total at 30 fps; every shot ≥ 180 frames (6 s); shot 2 ≥ 330 frames (11 s);
cuts only at the three declared boundaries, no intra-shot |Δ| > 25/255.**

---

## 4. Invariants (must not move)

| id | invariant | check |
|---|---|---|
| I1 | 720×1280, 30/1, 900 frames, 30.000 s, h264/yuv420p/faststart, **no audio** | `G-FMT` |
| I2 | no Rockstar asset, name, logo, readable lettering on screen | `G-PURE` |
| I3 | reproducible from `build.sh` in one command; two runs byte-identical | sha256 of 10 frames |
| I4 | resolution chain unchanged: engine 540×960 → lanczos 720 → one warm grade ≤ 14 % | `out/raea-render.txt`, `src/grade.py` |
| I5 | cast proportions and atlases unchanged (`kit/cast.py` torso/head/1:6.87) — **clips may be added**, characters may not be reshaped | `evidence/cast-atlas.txt` |
| I6 | textures: existing maps only, or procedural ones generated by `kit/textures.py`; nothing sourced from `work/ref/` | `tex/manifest.json`, no ref file in any build path |
| I7 | build under 15 min | `build.log` |

## 5. Known tensions (stated up front, not discovered later)

1. **~~R3 vs R8~~ — dissolved.** The owner deferred R3, so shadow stays as texture and this
   tension no longer exists. Kept as a line so the record shows it was considered and closed by
   decision, not by omission.
2. **R1 vs R2 vs R8.** Five storeys fills the frame with wall; unrelieved wall is flat. The
   windows and balconies are load-bearing, not decoration.
3. **R7 vs I4.** Six figures in frame at 540×960 costs render time. Budget: currently ~40 ms per
   frame; six figures plus five storeys is expected to be ~2×. If the build exceeds 15 min (I7),
   I reduce background figure count to 4 before I reduce anything else.

## 6. Out of scope

Sound. The cast's proportions and faces. The street beyond the visible 40 m. Grade recipe beyond
"one warm pass ≤ 14 %" — though its warmth constant will need to come down for overcast, and that
is a permitted parameter change (I4), not a new look.

## 7. What I need from you

Approve, or change a number. If nothing here is wrong, the next step is to write the seven
instruments and show them red on the 11:01 master — no set changes until that table is on screen.
