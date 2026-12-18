# Car lane brief

You are one of five agents in the Part 15 parallel asset scratch trial. Read `experiments/part15/README.md` first. Write only inside `experiments/part15/car/`. Everything else is read only.

## Goal

Build Marv's new car as an original low poly model in the live V4 painted look and render it through the live `look.Look` with 4x MSAA. This proves the hero vehicle can be made quickly in the new engine while four other agents work alongside you.

## Reference

View `/workspace/films/ps2/corner/car/2026-12-16_22-15-28.png` with `read_image`. It is a bright turquoise sports coupe with the proportions of a Porsche 911 GT3 RS: low and wide, rounded fastback roof, glass greenhouse, black multi spoke wheels with yellow brake calipers, a large black fixed rear wing on two uprights, black side script along the lower door, black side intakes, black front splitter and front fenders, hood vents, round headlights, black mirror caps, rear diffuser and exhausts. It is a style reference only. Do not put the photo in any render and do not copy pixels from it.

## Deliverables

- `car/car.py` with `make()` returning a `model.Mesh`. Ground is y 0, car centred near the origin, +Z is the front. Real proportions around 4.5 m long, 1.9 m wide without mirrors, 1.3 m tall. State the axes you used in your report.
- `car/render.py` that opens the look with `lab.open_look()`, builds the car and renders the stills. Run it with `LANE=car sh experiments/part15/run experiments/part15/car/render.py` from `/workspace/films/ps2/corner`.
- `car/stills/front34.png` and `car/stills/rear34.png`, each vertical 720 x 1280. The front view should echo the reference three quarter angle. Add a simple ground plane and a dark garage wall or doors if it helps the read. A third side or profile still is welcome if time allows.
- `car/REPORT.md` with files, run command, triangle count and bounds from `lab`, renderer name from `scope.ctx.info`, what matches the reference, what is weak or missing, and your start and finish time.

## Form and materials

- Target 2,500 to 6,000 triangles total. Use `model.Mesh` strongly: longitudinal `rings` for the body shell, `lathe` for tyres and rims, `tube` or `box` for the wing, mirrors, exhausts and intakes, small meshes for lights. Smooth shading and a strong silhouette matter more than part count.
- You need a readable fastback coupe silhouette, wheel arches that sit around the wheels, a distinct greenhouse in dark glass, the large rear wing, four black wheels with yellow calipers, bright round headlights, a red rear light strip and the black side script run. A dark interior is optional.
- Use the Part 15 maps in `lab.open_look`. For the body use `flat` or `metal` with a saturated turquoise colour near the reference, for glass use a dark blue grey `flat`, for rubber use a near black `flat` or `cloth`, for lamps and calipers use bright colours. If the stock V4 light classes are too matte or too flat for glossy paint, chrome, rubber or glowing lamps, copy `part15/characters/episode.glsl` into `car/episode_car.glsl`, add your own tags inside `episode()` and pass it to `open_look(episode=...)`. Do not edit `part15/`.
- Read the style guardrails in `README.md` and study `out/part15/comparisons/ferry-match-000.png` and `out/part15/comparisons/cast.png` before you model. The car must feel like it lives in that painted world, not like a photoreal car dropped into it. Use the reference photo for the fastback silhouette, the turquoise hue, black wheel and wing shapes, yellow calipers, side script and lights. Keep the finish painterly and the palette a little warm and soft rather than neon. The stock 0 to 8 light classes carry saloon tuned local light terms, so for a 4.5 m car a custom tag that keeps the painted `tex` map, applies a soft key and cool fill and returns below zero is usually cleaner; contact shading and the finishing pass still run. Do not grade the frame outside the engine.

## Working style and limits

- Keep the folder clean: lane code, stills and report only. No reference image copies.
- First render should arrive early. Then look at it with `read_image`, name the biggest read problem and fix only the cause. Two or three correction passes are enough.
- Aim to finish inside about 25 minutes of work. If a detail cannot be reached, stop, report it honestly and keep what reads.
- Check you wrote nothing outside `experiments/part15/car/` when done.
