# Props lane brief

You are one of five agents in the Part 15 parallel asset scratch trial. Read `experiments/part15/README.md` first. Write only inside `experiments/part15/props/`. Everything else is read only.

## Goal

Build the hero props for the Part 15 Bond style episode in the live V4 painted look and render them through the live `look.Look` with 4x MSAA. This proves props can be made quickly in the new engine while four other agents work alongside you.

## Deliverables

- `props/props.py` with `make()` returning one `model.Mesh` that holds all the props laid out in a row, and separate `case()`, `pistol()` and `crate()` builders if you prefer. Metres, Y up, ground at y 0. State the axes and sizes in your report.
- `props/render.py` that opens the look with `lab.open_look()`, builds the props and renders the stills. Run it with `LANE=props sh experiments/part15/run experiments/part15/props/render.py` from `/workspace/films/ps2/corner`.
- `props/stills/props.png`: vertical 720 x 1280 group view of all props on a simple dark studio table or floor with a plain wall behind. Two or three close up stills are welcome if time allows, for example `case.png`, `pistol.png` and `crate.png`.
- `props/REPORT.md` with files, run command, triangle count and bounds from `lab` for the whole mesh and for each prop, renderer name from `scope.ctx.info`, what reads, what is weak or missing, and your start and finish time.

## Props

- Budget: 1,500 triangles or fewer in total. Low poly geometry with strong masses and painted colour reads better than fine trim.
- Minimum set:
  - The gadget briefcase: about 0.46 m wide, 0.32 m tall, 0.13 m deep, dark leather or charcoal shell, brass clasps and corner guards, a handle, a slim light or brass emblem. Make it feel expensive and secret agent rather than ordinary luggage.
  - One suppressed pistol or compact action pistol: about 0.20 m long, dark steel slide, dark grip, short cylinder or suppressor muzzle, readable side profile, lying flat or propped on a small stand.
  - One explosive crate: about 0.45 m cube, olive drab or dark green painted wood or steel, stencil stripes and a small brass or red charge light or timer, clearly dangerous and readable.
- Optional if time allows: one small gold coin or champagne cork sized trinket for Marv's charm beat, or a grappling hook. Only after the three minimum props read clearly.
- Materials: use the Part 15 maps from `lab.open_look`. `metal`, `elm`, `flat`, `cloth`, `twill`, `grain`, `panel`, `plaster` are available; `paint` is a figurative study painting, avoid it. Stock V4 light classes 0 to 8 work for most surfaces. For glowing lamps, brass glints or glass, copy `part15/characters/episode.glsl` into `props/episode_props.glsl`, add tags inside `episode()` and pass it to `open_look(episode=...)`. For a final colour return below zero. Extra uniform samplers go in `open_look(samplers=("key", ...))`.
- Look: V4 painted finish, soft warm key light, clear silhouettes, readable at a glance in a vertical frame.

## Working style and limits

- Keep the folder clean: lane code, stills and report only.
- Get one rough still early, view it with `read_image`, name the biggest read problem and fix only the cause. Two or three correction passes are enough.
- Aim to finish inside about 20 minutes of work. If a detail cannot be reached, stop, report it honestly and keep what reads.
- Check you wrote nothing outside `experiments/part15/props/` when done.
