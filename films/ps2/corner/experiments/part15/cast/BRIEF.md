# Cast lane brief

You are one of five agents in the Part 15 parallel asset scratch trial. Read `experiments/part15/README.md` first. Write only inside `experiments/part15/cast/`. Everything else is read only.

## Goal

Prove the existing V4 rigged Marv can leave the seated table and hold a confident standing action pose in a new black tie look, with the painted face, neck, shoulders, hands and clothes intact, and render it through the live `look.Look` with 4x MSAA. This proves action capable cast is reachable while four other agents work alongside you.

## Allowed sources

Read `part15/play.py`, `part15/room.py`, `part15/closeups.py`, `part15/test_figure.py`, `part15/characters/men.py`, `marv.py`, `figure.py`, `bones.py`, `perform.py`, `suit.py` and `part15/characters/episode.glsl`. They are read only. `part15/characters` modules import directly because `run` puts `part15` on `PYTHONPATH`. If you need to change a function, copy it into `cast/` and edit the copy.

The Part 15 look test stills are in `out/part15/detail/final` and `out/part15/comparisons/cast.png`. Look at one to see the painted style and the red sclera with Marv's brown iris.

## Deliverables

- `cast/cast.py` with your pose builder and mesh builder for Marv. Run through `LANE=cast sh experiments/part15/run experiments/part15/cast/render.py` from `/workspace/films/ps2/corner`.
- `cast/stills/marv_stand.png`: vertical 720 x 1280 full body, shoes to hair, standing at ease or in slight contrapposto on a simple dark studio floor and wall. One hand can hold a simple pistol or briefcase prop if cheap; otherwise a strong relaxed hand. Head turned about 15 degrees, confident half smile, eyes visible.
- `cast/stills/marv_close.png`: vertical 720 x 1280 head and shoulders close up, to show the V4 paint, the neck and the collar are intact.
- Optional `cast/stills/marv_stand_side.png` from another side if time allows.
- `cast/REPORT.md` with files, run command, triangle count from `lab`, renderer name from `scope.ctx.info`, how the standing pose was solved, what reads, any seam, clipping or wardrobe problem, and your start and finish time.

## Standing pose and look

- The existing rig is a full 163 bone skeleton. `perform.pose` is only the seated table solver; `figure.Figure.dress` already has a standing path through `Figure.lower` and `Figure.jacket` when a pose has no `seat_key` and a small or zero `sit`. Build a standing pose in your lane with `characters.bones.Rig`: set a root at standing hip height near 0.95 to 1.0 m, ease the spine to a chest rotation, set the neck and head, call `rig.plant` for both ankles on the floor at y 0.092 with a natural foot spacing and toe angle, then `rig.reach` for both wrists with elbow guides. Set the hand fingers with `rig.hand`. Return the same pose keys the figure expects: `t`, `frame`, `row`, `R`, `P`, `S`, `C`, `H`, `turn`, `rail`, `sit`, `blink`, `smile`, `brow`, `gaze`, `look`, `talk`, `round`, `wide`, plus `hands` come from `R` and `P`. Read `perform.pose` and `Figure.dress` carefully for what is read.
- Start from `marv.py` (`DESIGN`, `paint`, `cast`) and `men.py`. `men.paint("M")` fills `men.LIBRARY` with Marv maps and returns the eye sampler and bind map. Call `men.upload(scope)` or the parts you need after `lab.open_look()`. `Figure` head, face maps, hair and hands must remain the V4 source. Eyes stay the series eye: red sclera and Marv's brown iris via `men.series_eye("M")` and `suit.eyeball`.
- Wardrobe: a sharp black or charcoal dinner suit with white shirt and black bow tie, or a slim black tie without text, and no crown. Easiest is to reuse `suit.weave`, `suit.front` and `suit.cuffs` with a new palette dict shaped like `suit.MARV` and no icing, and do not attach the `Crown` or the old `Tie`. If a full repaint is slow, recolor the existing suit maps toward charcoal and skip crown and tie. Distinguish yourself from the old look clearly: no gold paper crown, no NO PLANS TODAY tie. Keep it simple and legible.
- If you cannot get a convincing standing pose after a serious attempt, fall back to a seated or three quarter upper body Marv in the new black tie wardrobe and say plainly what blocked standing. Do not spend the whole session on one blocker.

## Working style and limits

- Keep the folder clean: lane code, stills and report only. Do not write GLB exports unless tiny.
- Get the first full body still early, view it with `read_image`, fix the largest problem first and repeat. Two or three correction passes are enough.
- Aim to finish inside about 30 minutes of work. Report holes, missing parts or collisions honestly.
- Check you wrote nothing outside `experiments/part15/cast/` when done.
