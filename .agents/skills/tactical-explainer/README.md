# Tactical explainer system — v2

**A style card and a studio, not a printer.** Fresh session, one topic, one *authored* film.

## Read in this order

1. `STYLE_CARD.md` — the fixed vocabulary (palette, arena grammar, actor read, camera language,
   caption treatment, audio) and the explicit **free** list (set, blocking, beats, camera path, words).
2. `START_PROMPT.md` — the creative brief you paste into the fresh session. It never names a room,
   a route, a beat count, a camera path or a word count, on purpose.
3. `kit/README.md` — the craft you may reuse: `pose.ts`, `vec.ts`, the `.glb` assets, `shot.wav`,
   and a component specimen. There is no room in the kit.

```
tactical-explainer/
  STYLE_CARD.md     the style
  START_PROMPT.md   the brief
  kit/              craft, no content
  scripts/          gates only
  archive/engine-v1/  the old fixed engine, kept so 007 and 008 still build
  archive/reference/  structure records of 007 and 009, for the novelty gate
```

## Make a film

```bash
mkdir -p /workspace/films/NNN-your-topic/{src,media,audio,stills,frames,workprint}
cp kit/pose.ts kit/vec.ts /workspace/films/NNN-your-topic/src/
cp kit/media/* /workspace/films/NNN-your-topic/media/
# then: plan it, write scene.json + film.json, write src/set.ts src/scene.tsx src/film.ts edit.tsx
cd /workspace/films/NNN-your-topic
python3 sync_scene.py                 # scene.json → src/sceneData.ts (raea cannot import JSON)
python3 /workspace/.agents/skills/tactical-explainer/scripts/build_audio.py .
raea render edit.tsx                  # → frames/video_only.mp4 + render.json
ffmpeg -i frames/video_only.mp4 -i audio/master.wav -c:v libx264 -crf 18 -pix_fmt yuv420p \
       -c:a aac -b:a 192k -shortest final.mp4
python3 /workspace/.agents/skills/tactical-explainer/scripts/verify.py .
```

## Fixed vs free

| fixed (the style) | free (decide per film, differently from the last one) |
|---|---|
| palette hexes, hard sun + long shadows, no textures/outlines/vignette | set layout, room size and shape, crate arrangement, props |
| blue friendly / red enemy toy soldiers, 10–16 % of frame height | number of actors, blocking and routes |
| one continuous high three-quarter move, 44–47° vFOV, no cuts or shake | camera path, camera height |
| white bold captions, heavy black stroke, one phrase at a time, lower third | number of beats 4–8, beat lengths, word count, segmentation |
| one voice, −14 LUFS, TP ≤ −1.5 dBTP, room-tone floor | music, effects |
| 1080×1920, 30 fps, H.264 + AAC | duration (within reason), total frames |

## Gates — they judge output, they do not dictate the film

| Script | Purpose |
|---|---|
| `verify.py` | ffprobe (size / frames / fps / duration / audio) + `numeric_check` + `still_gates` + `raea check` (must be 0 findings) |
| `numeric_check.py` | decodes every frame: count, black, blank, luma floor, duplicates, flash diffs |
| `still_gates.py` | per-still look: not dark, not blank, captions present, blue + red soldier, orange line of sight |
| `novelty.py` | compares **authored structure** — wall and cover occupancy footprints, camera keys, blocking paths — against another film's `structure`. Fails on ≤ 0.55 wall/cover IoU, < 0.10 camera separation, < 0.12 blocking separation |
| `build_audio.py` | one TTS line per beat (line count comes from `film.json`), ASR ratio ≥ 0.92, ffmpeg mix, pink noise, loudnorm −14 LUFS, writes `src/timing.ts` |

```bash
python3 scripts/novelty.py /workspace/films/NNN-your-topic --vs archive/reference/009-structure.json
python3 scripts/novelty.py /workspace/films/NNN-your-topic --vs archive/reference/007-structure.json
```

## Notes

- `raea` cannot resolve a `.json` import; keep `scene.json` as the single source and generate
  `src/sceneData.ts` from it. The gate reads the JSON, the composition reads the TS.
- Pink-noise room tone (0.0005) exists so quiet beats do not read as a dropout to `raea check`.
- raea 0.1.14 freezes glTF `nodes` poses after the first frame of a sequence, so an animated leg
  chain will silently hold frame 0. Author one leg pose per film until that is fixed.
- Film 011 (`/workspace/films/011-why-you-clear-a-corner/`) is the v2 reference output: authored
  set, 7 uneven beats, 8-key crane; gates green, novelty PASS against both 007 and 009.
- 007 and 008 remain as delivered on v1. Do not rebuild them from v2.
