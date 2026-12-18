# R3 baseline (measured 2026-12-07, seen before any set change)

Instrument: `kit/_r3.py` (purpose-built; kit/measure.py is owned by another session).
Frame source: `out/master.mp4` decoded at frames 0 and 719, normalised to 960 px wide.

| frame | far-mass contrast (median) | coverage of the central band |
|---|---|---|
| 0   | **0.0 /255** (no built mass in the vanishing region) | 0.00 |
| 719 | **0.0 /255** | 0.00 |

Both wides end on open haze: the street's last metres are road meeting sky at the vanishing
point, with the far terraces stopping at the frame edges. This is F2 measured, and it is the
gate the rest of the plan depends on.

Also measured on the current master (gates.py, 07:54 build):
G-FLAT 0.262-0.459 · G-SAT 0.399-0.415 · G-SKY 2.2-2.4 · G-PAL 11.9 (asphalt) ·
G-FRAME **fail**: shot-1 subject 0.2146 < 0.22 (shot 2 reads 0.379, so the detector is fine;
the rebuilt cast is 1.5 % shorter in frame). The 6/6 baseline in the brief is the 07:03 build;
the current tree is 5/6 and that shot-1 number must be repaired by this work (R5).
