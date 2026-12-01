# /shs v4 — plan (raea picture tier, 720p, 30 s)

One command: `/shs "why a curveball drops"` → a 30 s, 720x1280, 30 fps short that looks
like the reference videos in `/workspace/tmp/ref`, in about 10-15 minutes of wall clock.

---

## 1. What does not change

| Thing | Stays as it is |
|---|---|
| Layout | `/workspace/shorts/projects/<date>/<seq>-<slug>/` with `pilot/` inside |
| Stages | `doctor compile clauses vo retime facts textcheck subs seal` then `doctor guard frames verify edit export check` |
| Files | `frames/f_%05d.png` -> `out/<id>.mp4`, `frames.json`, `seal.json`, `story.json`, `look.json` |
| Gates | `check.py --strict`, `guard.py`, `verify.py`, `selftest.py` |
| Team | router `a`, watchdog `w`, words `b`, picture `c`, `board.md`, `status.py` findings, resume rules |
| Entry | recipe `/shs` (`tools/goose/recipes/shorts.yaml`), `team.py`, `pilot/brief.md` |
| Shell | every command through `execute_javascript` -> `tools.call("shell", …)` |
| Output | publish to `shorts/publish/<date>/`, row in `catalog.csv` |

Nothing above is edited except where this plan says so.

---

## 2. What changes

### 2.1 Picture engine: raea (already wired)
- `frames.py` renders `scene/EDIT.tsx` with raea when that file exists. Done and tested.
- 720p at 30 fps: about 25-40 ms a frame, so 900 frames in under 40 s.
- `render2.mjs` stays as the fallback (`style: diorama`).

### 2.2 Asset shelf (new)
A build-time script, not per video:

```
/workspace/assets/shelf/<category>/<name>/
    model.glb
    textures/*.jpg|png
    meta.json     {name, tags[], size_m, licence, source, url, triangles}
    LICENCE.txt
/workspace/assets/shelf/index.json     # one row per asset, searched by tag
```

- Sources: Poly Haven, ambientCG, Quaternius, Kenney, Poly Pizza, Sketchfab CC0,
  glTF-Sample-Assets, Mixamo (people, animated). Skills doc:
  `share/raea/skills/raea/3d/sources.md`.
- `shelf.py fetch <pack|url>` downloads, converts to `.glb` (Blender or `gltf-transform`),
  writes `meta.json` with **real-world size** and licence, adds the row to `index.json`.
- `shelf.py find "chair, wood"` -> paths for the agents.
- Target first shelf: 40-60 assets — 12 props, 8 household, 6 plants/trees, 4 vehicles,
  3 weapons, 3 people (rigged), 10 surfaces.

### 2.3 House style kit (new, the quality lever)
`/workspace/shorts/kit/` — raea components every video imports:

- `Type.tsx` — caption, kicker, badge, label with leader line, watermark. One type scale,
  one set of colours, safe areas enforced.
- `Marks.tsx` — ground ring, arc, angle wedge, arrow, dashed path, measure bar, crosshair,
  all drawn in 3D so they lie on the floor and take occlusion.
- `Stage.tsx` — floor, backdrop, three light rigs (studio / overcast / night), fog, grade,
  grain, vignette, bloom, tone mapping.
- `Rig.tsx` — camera rigs: `Orbit`, `Push`, `Crane`, `Top`, `Macro`, `CutIn`, `Handheld`.
- `Model.tsx` — loads a shelf asset by tag, sets scale from `meta.size_m`, casts shadows.

Result: every `/shs` video shares one look, and the agent never invents a layout.

### 2.4 Shot plan (words side gains a column)
`project.yaml` scenes gain:

```yaml
- shot: macro            # one of: macro, product, top, orbit, cut_in, insert, wide, diagram
  props: [baseball_01, plate]        # shelf tags
  marks: [ring@plate, arrow(lift)]
  caption: "the ball drops because it spins"
  text: "..."
```

`compile.py` writes `scene/spec.json` (the shot plan) next to `look.json`.
`look.json` keeps `format`, `fps`, `dur`, `lookHash` so the gates still work.

### 2.5 Worker c builds the composition
1. read `scene/spec.json`, `story.json`, `vo/words.json`, `subs/subs.ass`
2. write `scene/EDIT.tsx` from the kit: one `<Sequence>` per beat, camera rig per shot kind,
   marks on the floor, captions from the words
3. check one frame per beat: `raea render scene/EDIT.tsx -o /tmp/f.png --frame N`
4. `raea check scene/EDIT.tsx --quick` (text clipping, safe areas)
5. full render through `pipeline.py --stage frames`
6. fix and re-render at most twice

### 2.6 Self-review (new step, cheap)
`review.py` on the rendered frames: for each beat take 2 frames, ask a judge model
(or `raea render --review` stills) five questions: is the subject readable, is anything
clipped, is it too dark, is it empty, does it look like the house style. Failures come back
to c as a `silent`-style finding with numbers. This is what stops "it renders, so it is done".

### 2.7 Gates
- `publish.res` moves from `fhd` to `hd` (720x1280), `min_mbps` 2.5.
- `check.py` picture gate for raea projects: frames exist, count exact, per beat not blank,
  moves, subject area above a floor, no text in the platform UI zone (from `raea check`).
- `selftest.py` gains cases for the new spec → look conversion.

---

## 3. Time budget for one run (720p, 30 s)

| Step | Time |
|---|---|
| plan + brief + board | 10 s |
| b: story, clauses, voice, subs, seal | 2-4 min (kokoro per clause) |
| shot plan + compile | 10 s |
| c: write EDIT.tsx, 8 stills, 2 fixes | 3-5 min |
| frames (900 at 720p) | 40 s |
| review pass | 30 s |
| edit + export + check + publish | 40 s |
| **total** | **8-12 min** |

---

## 4. Work items to execute (in order)

1. **Shelf** — `shorts/scripts/shelf.py` (fetch, convert, meta, index), first 40 assets, licences.
   Test: `shelf.py find "chair"` returns a path; every row has size and licence.
2. **Kit** — `shorts/kit/{Type,Marks,Stage,Rig,Model}.tsx` + one demo composition.
   Test: one frame at 720p that looks like the house style.
3. **Spec** — `project.yaml` shot/marks/props keys; `compile.py` writes `scene/spec.json`.
   Test: selftest passes, spec matches scenes.
4. **c's job** — rewrite the role-c section of `brief_video.md` for raea + kit + review loop.
5. **frames.py hardening** — temp dir, timeout, exact frame count, one retry, clear error line.
6. **review.py** — the judge step, wired as a `c` finding.
7. **Gates** — `check.py` picture gate, 720p publish profile, `shorts.yaml` values.
8. **Watchdog** — `w` watches: frames progress (frames/ count), raea crashes, stalled beats.
9. **Rehearsal** — two ideas end to end, measure wall clock, fix what breaks.
10. **Docs** — CONTRACT.md, brief, recipe text updated to match.

---

## 5. Risks and what we do about them

| Risk | Answer |
|---|---|
| raea is 0.1.x and can crash | frames.py retries once, watchdog catches a dead render, fallback to `render2.mjs` |
| GPU driver (virtio) rejects raea | frames.py pins the Intel ICD; documented |
| Licence FSL-1.1-ALv2 | fine for your channel; noted in CONTRACT.md |
| Asset licences | every file carries `LICENCE.txt` and a row in `index.json` |
| 720p looks soft | kit uses 2x supersampling in raea where cheap; text is CSS, stays sharp |
| Agents drift from the style | kit only: no raw numbers in TSX, everything through components |

---

## 6. Acceptance test for the new session

```
/shs "why a curveball drops when it spins"
```
must end with:

- `STEP ok check ... 720x1280 ... strict`
- file at `shorts/publish/<date>/<seq>-<slug>.mp4`, 30.0 s +/- 1.0
- 8 beats, captions inside the safe area, one mark per beat, subject readable
- whole run under 15 minutes
