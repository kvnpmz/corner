# Environment lane brief

You are one of five agents in the Part 15 parallel asset scratch trial. Read `experiments/part15/README.md` first. Write only inside `experiments/part15/environment/`. Everything else is read only.

## Goal

Build a small fortified compound set for the Part 15 Bond style episode in the live V4 painted look and render it through the live `look.Look` with 4x MSAA. This proves the world can be made quickly in the new engine while four other agents work alongside you.

## Deliverables

- `environment/environment.py` with `make_set()` and `make_vault()` returning `model.Mesh` values. The compound set and the small vault interior are one file. Metres, Y up. State the axes and origin in your report. The compound sits on a flat ground plane.
- `environment/render.py` that opens the look with `lab.open_look()`, builds the set and vault and renders the stills. Run it with `LANE=environment sh experiments/part15/run experiments/part15/environment/render.py` from `/workspace/films/ps2/corner`.
- `environment/stills/compound.png`: vertical 720 x 1280 night establishing view of the compound, human height or just above, looking through the open gate or across the courtyard so the gate, wall, guard tower, searchlight and main block all read in one frame.
- `environment/stills/vault.png`: vertical 720 x 1280 interior of the holding room, with a heavy round steel vault door, concrete walls, one hanging lamp and a simple cot or chair. This can be a second small mesh in the same file.
- `environment/REPORT.md` with files, run command, triangle count and bounds from `lab` for each mesh, renderer name from `scope.ctx.info`, what reads, what is weak or missing, and your start and finish time.

## Set

- Budget: 4,500 triangles or fewer for both meshes together. Low poly geometry with strong masses and painted colour reads better than fine trim.
- Compound minimum: perimeter wall at least 3.5 m high with capped pillars and a span of barbed wire, a steel double gate about 4.5 m wide with lamps on the pillars, a guard tower on legs or a platform 5 to 7 m up with a searchlight, a main block of two or three storeys with barred windows, a lit doorway and roof line, a wet looking dark asphalt courtyard with painted lines, and two or three plain crates or barrels as set dressing. Add a stair or ramp only if it helps the read. Do not build the hero props here; the props lane owns the gadget briefcase, gun and explosive crate.
- Vault minimum: concrete room about 6 m by 4 m, a heavy round steel vault door about 2.4 m across with a wheel or locking bars, dark corridor or wall beyond it if cheap, one hanging lamp with a warm pool, a simple cot or chair against the wall, floor markings.
- Materials: use the Part 15 maps from `lab.open_look`. `plaster`, `elm`, `metal`, `panel`, `twill`, `flat`, `cloth`, `grain` are available; `paint` is a figurative study painting, avoid it. Stock V4 light classes 0 to 8 work for most surfaces. For lit windows, the searchlight beam, lamps, wet ground highlights or night sky, copy `part15/characters/episode.glsl` into `environment/episode_environment.glsl`, add tags inside `episode()` and pass it to `open_look(episode=...)`. For a final colour return below zero. Extra uniform samplers go in `open_look(samplers=("key", ...))`.
- Night mood matters: dark blue sky or backdrop, warm lit windows and lamps, a pale searchlight shaft or bright pool, wet ground reflections or stripes. Keep everything readable and do not let the frame go black.

## Working style and limits

- Keep the folder clean: lane code, stills and report only.
- Get one rough still early, view it with `read_image`, name the biggest read problem and fix only the cause. Two or three correction passes are enough.
- Aim to finish inside about 25 minutes of work. If a detail cannot be reached, stop, report it honestly and keep what reads.
- Check you wrote nothing outside `experiments/part15/environment/` when done.
