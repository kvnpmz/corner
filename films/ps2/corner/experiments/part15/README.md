# Part 15 parallel asset scratch

This folder is a small supervised trial of five agents working separately on Part 15 asset prep, one session per lane. It is scratch. It is not the Part 15 episode, not a release candidate and not release evidence. Good output can be promoted into `part15/` later by a separate session.

## Ground rules

- Work only inside `experiments/part15/`. Never edit `engine/`, `part15/`, `out/part15/`, `media/`, `audio/`, `build_part*.sh`, `FILMMAKING.md`, `PLAN_NEXT.md`, `PROMPT_TEMPLATE.md`, or the shared files `experiments/part15/lab.py`, `run`, `README.md` and `PROMPT.md`. A lane may copy what it needs into its own lane folder and edit the copy.
- No `corner build`, `corner check` or `corner release`. No git commit, checkout or clean. No uploads, network or `/mnt` writes. Do not pass `tool_graph`.
- Read only sources allowed: the live `engine/`, `part15/room.py`, `part15/play.py`, `part15/characters/*`, `media/cast_part15/*`, the car reference `car/2026-12-16_22-15-28.png`, the Part 15 look test `out/part15/look/table.mp4` and the look proof stills `out/part15/comparisons/ferry-match-000.png` and `out/part15/comparisons/cast.png`. Use root `engine/` only.
- Each lane owns one folder: `car/`, `environment/`, `props/`, `cast/` or `script/`. Its files, stills and `REPORT.md` stay there. The `LANE` value matches the folder name so per lane temp files and cache do not collide.

## Layout

- `run` is the environment wrapper. From `/workspace/films/ps2/corner` run `LANE=car sh experiments/part15/run experiments/part15/car/render.py`. Paths are relative to the corner root, like `part15/run`.
- `lab.py` holds the shared render helpers: `open_look()`, `render()`, `save()`, `triangles()`, `bounds()`. Its `smoke()` already renders `out/smoke.png` on the Iris Xe.
- `car/preview.py`, `car/preview.glsl` and `car/recipe.py` are the fast shape loop. `preview.py` renders a 2x2 grey clay sheet of the parametric car in about a second. The shape knobs all live in `PARAMS` at the top of `recipe.py`; the loft and part code below stay fixed.
- `car/`, `environment/`, `props/`, `cast/` and `script/` each hold a brief, lane code, stills and `REPORT.md`. The script lane writes text only.
- `out/` holds per lane temp files, cache and shared proof images.
- `PROMPT.md` holds the five paste ready session prompts, one per lane.

## Look path quick start

```python
import lab, model
scope = lab.open_look()   # 1080 x 1920 internal, 720 x 1280 delivered, 4x MSAA, Part 15 episode shader
m = model.Mesh()
m.box([0, 0.5, 0], [1, 1, 1], "b8b0a0", "flat", scale=1.0, spec=0)
lab.render(scope, m, ([0, 1.2, 3.4], [0, 0.5, 0], 37), "car/stills/test.png")
print(lab.triangles(m), scope.ctx.info["GL_RENDERER"])
```

`model.Mesh` is metres, Y up, +Z in front of a face. The `tex` names come from the Part 15 study map library uploaded by `open_look`: `grain`, `flesh`, `metal`, `elm`, `cloth`, `rib`, `flat`, `sleeve`, `shell`, `locks`, `head`, `twill`, `paint`, `panel`, `plaster`, `tie`, `paper`. `paint` is a figurative study painting, so use `flat`, `metal`, `cloth`, `plaster`, `elm`, `grain` or `twill` for clean surfaces. The `spec=` value is the material tag read by `light.glsl`: 0 to 8 are the built in V4 light classes; 17 to 19 and -10 belong to the Part 15 episode. A lane can copy `part15/characters/episode.glsl` into its folder, add its own tags of 20 and above or -20 and below inside `episode()`, and pass `open_look(episode="lane/episode_lane.glsl")`. Extra uniform samplers go in `open_look(samplers=("key", ...))`.

Every final still is a vertical 720 x 1280 PNG saved in the lane's `stills/` folder. View your own stills with `read_image` before calling a lane done.

## Style guardrails

The visual style is the Part 15 V4 look: painted maps, soft warm light, cool shadows, contact shading, glow, soft focus and a filmic grade. `lab.open_look()` gives all of that from the live engine. Keep these rules so the scratch lanes stay in that world.

- Render only through `lab.open_look()`. Do not bypass `finish.glsl`, do not add external image grading or filters after the engine frame, and do not use the legacy engine or Part 14 tools.
- Use the Part 15 map library for surfaces so painted dab texture stays visible. Do not feed photos or reference pixels into textures. Geometry is chunky low poly with smooth shading, not dense fine detail.
- The stock 0 to 8 light classes were tuned around the V4 figure and the saloon. For a large vehicle or set it is usually cleaner to copy the episode shader, add a tag that reads the painted `tex` map with `mapAt`, applies a simple soft key and cool fill in the V4 palette, then returns a value below zero for final colour. Contact shading and the finishing pass still run on it. Reserve colours below zero for true final surfaces, but keep them painted rather than flat.
- Compare your result with `out/part15/comparisons/ferry-match-000.png` and a frame from `out/part15/look/table.mp4`. The palette is amber warm on lit faces, teal violet in shade, low contrast and never neon. The photo reference for the car guides silhouette, colour and details only, never photorealism.

## Lane deliverables

See `car/BRIEF.md`, `environment/BRIEF.md`, `props/BRIEF.md`, `cast/BRIEF.md` and `script/BRIEF.md`. The four asset lanes end with `REPORT.md` containing the run command, files, triangle count and bounds, what reads, what is weak and what remains. The script lane ends with `REPORT.md` containing its choices, running time, shot count and open questions. Include your start and finish time in every report.

## Review

Each session writes only its own lane and reports back with the paths of its stills or text and its `REPORT.md`. The five sessions do not coordinate with each other, so the user compares the reports and stills afterwards. Record any cross lane need in your own report instead of editing another lane.
