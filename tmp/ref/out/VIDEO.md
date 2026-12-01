---
videomd: 1
name: ref
description: 'Game-engine capture: tank roof close-up, camera pulls out to a ruined street. Flat game lighting, no sensor noise, cloth/foliage textures repeat. Film-grain + paper overlay added in post.; Same game capture, street level: King Tiger ''324'' parked beside rubble, five crew figures. Slow lateral move; gameplay-scale detail. Made with (inferred): 3D render 33%, screen recording / screenshot 29%, AI-generated video 21%, live action 12%, code / template render 4%'
source:
  file: ref.mp4
  sha256: ce39322273c3e45383400f09e5a8f962ef7720183b38c200d2677cc40af574bb
  duration: 93.933
  size: 608x1080
  fps: 30.0
  aspect: '9:16'
shots: 18
lang: en
made_mix:
  cg_3d: 0.3318
  screen_capture: 0.2903
  ai_video: 0.2129
  live_action: 0.1235
  code_render: 0.0415
confidence: 0.52
readers:
- tools
- agent
open_questions: 13
generator:
  name: rea-video
  version: 0.1.0
---

# ref.mp4

**Verdict** (inferred): Mixed production: 3D render 33% + screen recording / screenshot 29% + AI-generated video 21% + live action 12% + code / template render 4%; overlays: styled text, text labels, subtitles, title (composited in code / an editor); real material used: screen recording (27.3s), live footage (11.6s); audio: voice + 18 sound effects; packaging: 110 subtitle lines, styled text ×2, text labels ×15, 5 sound effects land on text / sticker pops
**Made with** (inferred, by duration): 3D render 33%, screen recording / screenshot 29%, AI-generated video 21%, live action 12%, code / template render 4%
**Remake**: 3 AI video shots + 8 3D render shots → 7 generation units, 7 MiniMax H3 / H3 Max calls; live action 2 shots → 1 scene, 2 camera setups; code render / screen capture 5 shots → 1 code project (4 parts)
**Real material to collect**: 6 shots (41% of the duration), list in `video/remake.md`

## Next steps

- Remake: Capsule Cinema does the generation, assembly and checks. `rea-video remake <this dir>` hands over to it, does what can be done automatically and keeps the original elsewhere; `remake/status.md` says per shot what is left. Add incoming clips to `remake/mine.json` and run it again
- Code-rendered shots are best rebuilt in code by a strong coding model (such as Claude Opus 5.5 or later, or the Gemini 4 series), optionally on HyperFrames or Remotion, from the rhythm and key frames in `video/rhythm.md`; `rea-video code-remake <this dir>` only makes a quick draft for particles / data-visualisation pictures
- AI shots: prompts are in the generation units of `video/remake.md`; for automatic generation use Capsule Cinema: `scripts/remake_reference.py prepare <this dir>`, then `run <jobs.json> --dry-run` (paid: ask the user first)

## Open questions

- Shot #1 (0.0–9.0s): screen recording / screenshot at only 38% confidence, runner-up 3D render
- Shot #2 (9.0–17.9s): screen recording / screenshot at only 37% confidence, runner-up 3D render
- Shot #3 (17.9–21.3s): Tools say live action, the image review says screen recording / screenshot; on the AI / live-action axis the fusion follows the tools (eva…
- Shot #5 (25.2–36.5s): Tools say AI-generated video, the image review says screen recording / screenshot; on the AI / live-action axis the fusion follows the too…
- Shot #6 (36.5–44.8s): screen recording / screenshot at only 36% confidence, runner-up 3D render
- Shot #6 (36.5–44.8s): photo / image: real material or generated, to confirm
- Shot #10 (53.3–55.7s): Tools say 3D render, the image review says AI-generated video; on the AI / live-action axis the fusion follows the tools (eval-calibrated…
- Shot #13 (66.8–72.5s): Tools say AI-generated video, the image review says screen recording / screenshot; on the AI / live-action axis the fusion follows the to…
- 5 more, see the `flag` lines in `video/timeline.md`

## Map

Read this page first; for detail, open only the file you need. Each line is `path | ~tokens | what is in it · when to read it`; paths are relative to this directory.

```videomd-map
video/timeline.md | 1501 | Timeline: one line per shot · what a stretch says, which shots need review, how a shot was made
video/content.md | 87 | Content and structure · what it says, the narrative line, structure, the script
video/cast.md | 32 | Cast, scenes and props · reference images for characters, first-frame prompts
video/sound.md | 549 | Sound · voice, music, sound effects, beats and sources
video/rhythm.md | 1083 | Rhythm and key frames · when cuts and transitions happen, shot lengths, the change curve, key frames of each shot
video/look.md | 626 | Camera, lighting and editing · for filmed shots: framing, camera, lighting, kit
video/packaging.md | 4309 | Packaging · subtitles, styled text, stickers, picture-in-picture: timing and style
video/remake.md | 5209 | Remake plan · generation units, shoots, code builds, real material to collect, acting and emotion
video/shots/*.md | 650 | Per-shot detail, tokens per file on average · checking one shot: what is seen, the inference and its basis, prompts, frames
breakdown.json | 117015 | Full raw data · for programs; a model rarely needs it
shots/ | - | contact sheet, first and last frame of each shot · checking by eye
storyboard.jpg | - | storyboard of the whole video · the whole video at a glance
stems/ | - | voice, music and effects stems · listening, remaking the sound
sfx/ | - | a clip of each sound effect · finding matching effects
packaging/ | - | subtitle files, packaging timeline, sticker frames · remaking subtitles and packaging
frames/ | - | picture scenes: full-size frames, the drawn layer cut out and sampled, measurements · remaking rendered pictures
audio.png | - | waveform and beat chart · seeing the rhythm
```

## How to read

- One shot per line: `#<n> start-end (s) | key value | …`. A key ending in `~` is the tools' inference; keys without it are visible on screen or measured directly.
- `story` job in the story and the point · `seen` what is on screen · `act` acting (emotion, strength, face) · `camera` camera move · `overlay` overlays · `made~` how it was made (inferred) · `material~` where the material came from (inferred) · `remake` remake route · `flag` needs a second look
- Full detail for a shot is in `video/shots/<n>.md` (e.g. `video/shots/07.md`).
- What is “seen” can be checked against the frames; what is “inferred” is the tools' and image readers' judgement, with the basis in each shot file. When they disagree, trust the frames.
