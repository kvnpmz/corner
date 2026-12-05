# Reading a film — watch-skill and rea-video, measured on 011

Two third-party tools that give an agent eyes on a *delivered* video. Neither one looks at the
scene while it is being built, so neither one removes the authoring bottleneck. They change what
"look at it" costs. Numbers below are from running both against
`/workspace/films/011-why-you-clear-a-corner/final.mp4`.

## watch-skill 1.4.3 — `/workspace/tools/watch-skill/bin/watch-skill` (and linked at `/root/.local/bin/watch-skill`)

```
watch-skill watch final.mp4 "<question>" --max-frames 18 --detail efficient
```

Gives timestamped frames (512 px default, near-duplicates dropped), OCR of burned-in text, and a
transcript if captions or whisper exist. Local-only; no API key needed.

| | result on 011 |
|---|---|
| cost | ~20 s cold (incl. one-time OCR model download), **0.43 s cached** |
| frames | 11 kept from 18, "0 scenes, 7 near-duplicates dropped" — correct, the film is one shot |
| OCR | read the caption text off the frames: *"a slice of / the room"*, *"Hug the wall"*, *"is in the way"*, *"take a / step back"*, *"then take it"* |
| OCR errors | one garble (*"tuop os / hug it"*), the heavy stroke costs it on some frames |
| scene description | none — `vision.no_api_key`, so it cannot say what the set is |
| transcript | none — whisper extra not installed |

**Use it for:** a cheap contact sheet + an independent read of what text is actually on screen.
`montage` over its frames gives an 11-up sheet in under a second.

**Don't use it for:** judging composition, space or blocking. Without a vision model it is a frame
extractor with OCR, not a viewer.

## rea-video — `/workspace/tools/bin/rea-video`

Workspace-local install: `/workspace/tools/rea-video/` (gitignored), pinned to upstream commit
`966fe40a3ca22bb15d3fab7935f0e24727163e20`; the tracked wrapper rebuilds it if deleted.
Prefs, source mappings and models stay in `/workspace/tools/rea-video/home/` via
`REA_VIDEO_HOME` / `REA_VIDEO_MODELS`, so no state is written outside the workspace.

```
/workspace/tools/bin/rea-video decompose final.mp4 -o out/ --lang en
/workspace/tools/bin/rea-video summary out/breakdown.json
```

Reverse-engineers how a video was made: shot boundaries, live/AI/3D/code-render verdict, packaging
layer, stems, sound provenance, and a remake plan.

| | result on 011 |
|---|---|
| cost | **714 s** (12 min) for 39 s of video — stems, packaging, frames, storyboard |
| verdict | `code / template render 100%` — correct (raea), though only 56 % confidence, runner-up `cg_3d` 0.29 |
| shots | 1 — correct, one continuous move |
| motion | `smooth_move`, 5 motion events |
| voice | "TTS voice-over (leaning)" — correct |
| SFX | 1, at **t = 0.22 s** — exactly where `shot.wav` is placed |
| packaging | **"no overlaid text or stickers detected" — wrong.** 24 caption fragments are burned in over the whole film; watch-skill OCR'd them fine |

**Use it for:** one-off reverse-engineering of a *reference* film (007, 009) — it is a Step-2 tool,
not a per-film gate. Its strengths (shot count, render type, stems, SFX placement) are things our
own renderer already tells us for our own films, but it is genuinely useful on footage we did not
author.

**Don't use it for:** structure or geometry comparison. It reports shots and sound, never the room;
it would call 011 and 009 "1 shot, code render" and be right about both, which tells you nothing
about whether they are the same place.

## Where each belongs in v2

1. **Per-film, cheap loop:** after every render, `watch-skill watch` (cached rerun ≈ 0.4 s) →
   contact sheet + OCR. Diff the OCR against `film.json`'s caption strings: that catches a caption
   that was clipped, mistyped or never drawn, independently of `raea check`.
2. **Once per reference film:** `/workspace/tools/bin/rea-video decompose` on 007 and 009 → `VIDEO.md` → evidence for
   `STYLE_CARD.md` §1. One-time cost, ~12 min each, not in the loop.
3. **Neither replaces `novelty.py`.** Structure has to be compared from the authored spec; pixel
   classifiers are blind to layout, and a 12-minute tool that cannot see a caption will not notice
   that two rooms are the same room.
4. `watch-skill loop` (capture → critique → fix → re-capture) is the closest thing either offers to
   a viewport, but it needs the `loop` extra + Playwright, and it still critiques frames, not the
   scene graph.
