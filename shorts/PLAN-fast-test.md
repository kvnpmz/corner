# Plan: fast test now, cold-start /shs at the end

Two lanes, one code path. Only numbers differ.

| knob | test lane (now) | ship lane (the goal) |
|---|---|---|
| runtime | `smoke` (new): 6-8 s, ~22 words, 3 beats | `fast`: 28-32 s, 80 words, 8 beats |
| resolution | `draft`: 360x640, 15 fps | `hd`: 720x1280, 30 fps |
| frames | ~105 | 900 |
| render time | ~4 s | ~35 s |
| whole run | 2-3 min | 8-12 min |

`smoke` and `draft` are new values in `shorts.yaml`. Nothing else about the run changes:
same team, same board, same `STEP` lines, same gates.

---

## Part A — build the fast path (about 1.5 h)

1. **`kit/film.tsx` — the template.** One composition that reads `scene/spec.json` and
   builds every beat: `Stage` per beat, camera rig from `shot`, props by id at real size,
   marks, word-synced `Caption`, `Kicker`, `Badge`. c writes the spec, never TSX.
   Why: it removes the slowest, most error-prone step and makes every video consistent.
2. **`frames.py` — stills and ranges.** `--stills` renders one frame per beat (8 frames,
   ~2 s) into `frames/stills/`. `--range A B` renders only those beats, for a fix.
3. **Media by link.** `shelf.py link <project> <id>...` hard-links the asset folder into
   `<project>/media/<id>/`. No copying, no disk churn.
4. **`review.py` — stills only.** Reads `frames/stills/`, answers per beat: blank? subject
   too small? too dark? text outside the safe area? Writes findings JSON. c reads it once.
5. **Gates.** `check.py` accepts `hd` for raea projects (`publish.res: hd`, `min_mbps` 2.5);
   `verify.py` skips the old actor-palette test when the look is raea.
6. **Docs.** `CONTRACT.md` and the role-c brief point at the template, the spec and the
   stills step.

---

## Part B — test in four checkpoints (10-15 min total)

**T1 — template only, no agents.** Hand-written spec, 3 beats, `draft`.
`raea render film.tsx --stills` -> look at 3 stills.
Proves: kit, props, captions, marks, safe areas. Fix art here, it is cheapest.

**T2 — picture lane, no b.** Scratch project: real `vo/words.json` and `edit/mix.wav`
from 003, spec I write, `frames -> export -> check --strict` at 720p/30 s.
Proves: the shipping resolution, the gates, the encode. Expect one published file.

**T3 — words lane, no c.** New idea, `runtime smoke`, run b's stages only
(`compile -> clauses -> vo -> retime -> facts -> textcheck -> subs -> seal`).
Proves: 3 beats, 6-8 s, timings that match. Voice is the long pole here.

**T4 — cold start.** `/shs "<idea>"` with `runtime smoke`, draft res, all agents and the
watchdog. Read the findings, fix, repeat once. Then the same command with
`runtime fast`, hd res — that is the shipped behaviour.

---

## Success criteria

- T1: 3 readable stills, captions inside the safe area, props at true size.
- T2: `STEP ok check ... 720x1280 ... strict`, 30 s +/- 1, file in `publish/<date>/`.
- T3: 3 beats, 6-8 s, `STEP ok textcheck`.
- T4: one cold-start run under 8 min at `smoke`, under 15 min at `fast`, no hand edits.

---

## Risks

| Risk | Answer |
|---|---|
| Template too rigid for some ideas | it takes shot kind, props, marks and camera numbers from the spec; anything odd becomes a `diagram` shot |
| raea crashes mid-render | frames.py retries once, then falls back to `render2.mjs` |
| smoke narration too short to time | `durations.smoke` sets the word budget; b is told to write 20-24 words |
| stills look fine, motion is wrong | T2 renders the full shipping video before we trust it |
