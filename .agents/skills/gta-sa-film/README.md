# gta-sa-film

Make a short silent vertical film that reads as a 2004 GTA San Andreas PS2 cutscene: painted
procedural surfaces with the light baked in, a flat-luminance gradient sky, alpha-cut foliage
cards, a low-rise street, and a code-built rigged cast.

Start with [SKILL.md](SKILL.md). It is short and it names the order of the work.

## Layout

```
gta-sa-film/
├── SKILL.md                  the instructions; read this first
├── STYLE_CARD.md             the fixed look, measured, and the vary-freely list
├── kit/                      the reusable generators — copy, then edit
├── assets/                   the binding layer and the build chain a film edits
├── scripts/
│   ├── calibrate.py          run EVERY measure over the reference corpus  <- run this first
│   ├── gates.py              measure a delivered master against every gate
│   └── new_film.py           scaffold a film, then get out of the way
└── references/
    ├── MEASUREMENT.md        the gates, and the four measures that were wrong
    └── PIPELINE.md           the six stages, and who does what
```

## The two commands worth remembering

```bash
python3 scripts/calibrate.py                     # does every measure reproduce the reference?
python3 scripts/new_film.py /workspace/films/NNN-slug
```

The first is the cheapest instrument check in the project and the most expensive to skip: four
shipped measures once scored authentic San Andreas frames as *failures*, each while hiding a real
fault behind a fake one. A gate that does not reproduce the reference cannot gate a film.

## Requirements

`python3` with numpy, Pillow, scipy; `ffmpeg`/`ffprobe`; `forma` at
`/workspace/tools/forma/target/release/forma`; `raea` at
`/workspace/tools/raea-dist/raea/bin/raea`. No network access is needed at any point — every
surface and every actor is generated from a seed.

## Provenance

The palette and every threshold in `STYLE_CARD.md` are measured from twelve authentic San
Andreas cutscene frames held outside this skill, used for **analysis only**. No frame, texture,
model, name or location layout from the game is shipped here, and `scripts/calibrate.py` degrades
cleanly when that corpus is absent — the numbers are recorded in `references/MEASUREMENT.md`
either way.
