# Shot plan

Planned before any geometry is written. The gates below are run by `check.py`, so a
plan that collapses into one motif fails the build instead of shipping.

| # | id | dur | kind | scale | angle | motion | camera |
|---|----|-----|------|-------|-------|--------|--------|
| 1 | s01 | 3.51 s | diagram | medium | eye | reveal |  |
| 2 | s02 | 3.11 s | detail | close | high | parts |  |
| 3 | s03 | 3.30 s | title | wide | eye | pan |  |

Total 9.92 s.

## Variety gates

- ✅ **every shot declares kind/scale/angle/motion** — all 3 declared
- ✅ **shot vocabulary is known** — all values in vocabulary
- ✅ **declared scale matches the camera** — all shots honest
- ✅ **no two neighbouring shots share kind+scale+angle** — all cuts change the motif
- ✅ **at least 3 distinct shot kinds in 3 shots** — 3 kinds: detail, diagram, title
- ✅ **no kind takes more than 40 % of the film** — diagram is 1/3
- ✅ **at least two scales, and a close shot when n ≥ 8** — scales: close, medium, wide
- ✅ **the first three shots use at least two angles** — first three: eye, high, eye
- ✅ **a parts-only beat is under 4 s** — ok
