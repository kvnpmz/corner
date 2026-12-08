# START — hero coupé (one-shot)

Read `/workspace/GTA-SA-SYSTEM/PLAN-hero-coupe.md` in full and execute it end to end. It is the
spec; do not re-interview the owner, every answer is already in §0 and `recall` (`_85`, `_87`).

**You own `car.forma` and `build.sh` exclusively.** Touch nothing else outside the files listed
in §5: `kit/textures.py`, `kit/street.py`, `scratch/cast_export_local.py`, `kit/blocking.py`,
`edit.tsx`, plus the three new instruments in `kit/`. No other session's files, no set rebuild
beyond the parked cars, no shot 4, no cast head changes.

Order, no exceptions:
1. I4 — make two `build.sh` runs byte-identical, or record why not. Nothing else counts until then.
2. Write `kit/car_audit.py`, `kit/coupe_landmarks.py`, `kit/_coupe.py`; show each **red** on the
   current master in `evidence/`.
3. `Seat` pose → measure the crown margin (§4.1). If it is not ≥ 2.6 mm, stop (§9 stop 2).
4. Rebuild the car per §4.2, then textures, set cars, blocking, `edit.tsx`.
5. Full build. Run V1–V7. Quote file paths, never memory.

Load the skills named in §0.5 before the step that needs them — `forma`, `make-the-film`, vision
(`glance`), `recall`. Use `forma eval --strict --scene` after every part and `kit/probe.py` before
any 900-frame build. Do not trust `kit/preview.py` colours or `src/scene.ts`.

Write `evidence/REPORT-coupe.md`: every R and V as pass/fail with its number, and every
disagreement with the plan stated plainly. Stop at §9 rather than improvising.
