---
videomd: 1
name: enemy1080
description: '“enemy1080”. Made with (inferred): live action 87%, AI-generated video 8%, code / template render 3%, 3D render 3%'
source:
  file: enemy1080.mp4
  sha256: b1e04907cae14b2a18fb3d072e18149526b73a7609aa6ec8c6b12fc790fc6df9
  duration: 48.3
  size: 1080x1920
  fps: 30.0
  aspect: '9:16'
shots: 18
lang: en
made_mix:
  live_action: 0.8654
  ai_video: 0.0821
  code_render: 0.0269
  cg_3d: 0.0255
confidence: 0.63
readers:
- tools
open_questions: 10
generator:
  name: rea-video
  version: 0.1.0
---

# enemy1080.mp4

**Verdict** (inferred): Mixed production: live action 87% + AI-generated video 8% + code / template render 3% + 3D render 3%; overlays: animated sticker / GIF, styled text, text labels, subtitles, title (composited in code / an editor); real material used: live footage (36.8s), live footage (own footage or a film / drama clip, confirm by looking) (5.0s); audio: voice + 15 sound effects; packaging: 6 subtitle lines, styled text ×1, text labels ×75, stickers / GIFs ×3, 13 sound effects land on text / sticker pops
**Made with** (inferred, by duration): live action 87%, AI-generated video 8%, code / template render 3%, 3D render 3%
**Remake**: 2 AI video shots + 1 3D render shot → 3 generation units, 3 MiniMax H3 / H3 Max calls; live action 14 shots → 2 scenes, 3 camera setups; code render / screen capture 1 shot → 1 code project
**Real material to collect**: 14 shots (86% of the duration), list in `video/remake.md`

## Next steps

- No VLM ran: if you can see images, review first: `rea-video review <this dir>` → fill `review_answers.json` → `rea-video apply-review <this dir>`
- Remake: Capsule Cinema does the generation, assembly and checks. `rea-video remake <this dir>` hands over to it, does what can be done automatically and keeps the original elsewhere; `remake/status.md` says per shot what is left. Add incoming clips to `remake/mine.json` and run it again
- Code-rendered shots are best rebuilt in code by a strong coding model (such as Claude Opus 5.5 or later, or the Gemini 4 series), optionally on HyperFrames or Remotion, from the rhythm and key frames in `video/rhythm.md`; `rea-video code-remake <this dir>` only makes a quick draft for particles / data-visualisation pictures
- AI shots: prompts are in the generation units of `video/remake.md`; for automatic generation use Capsule Cinema: `scripts/remake_reference.py prepare <this dir>`, then `run <jobs.json> --dry-run` (paid: ask the user first)

## Open questions

- The VLM did not run (No VLM; live action / AI / 3D are told apart from pixel statistics only, so confidence is limited. An agent that can see images: run rea-vi…
- Shot #2 (1.8–3.1s): code / template render at only 39% confidence, runner-up 3D render
- Shot #2 (1.8–3.1s): photo / image: real material or generated, to confirm
- Shot #5 (8.8–10.5s): Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage al…
- Shot #6 (10.5–11.2s): live action at only 56% confidence, runner-up AI-generated video
- Shot #9 (21.6–23.4s): live action at only 52% confidence, runner-up AI-generated video
- Shot #12 (30.3–31.5s): 3D render at only 55% confidence, runner-up AI-generated video
- Shot #17 (43.5–45.8s): Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage …
- 2 more, see the `flag` lines in `video/timeline.md`

## Map

Read this page first; for detail, open only the file you need. Each line is `path | ~tokens | what is in it · when to read it`; paths are relative to this directory.

```videomd-map
video/timeline.md | 1099 | Timeline: one line per shot · what a stretch says, which shots need review, how a shot was made
video/content.md | 87 | Content and structure · what it says, the narrative line, structure, the script
video/cast.md | 32 | Cast, scenes and props · reference images for characters, first-frame prompts
video/sound.md | 507 | Sound · voice, music, sound effects, beats and sources
video/rhythm.md | 750 | Rhythm and key frames · when cuts and transitions happen, shot lengths, the change curve, key frames of each shot
video/look.md | 740 | Camera, lighting and editing · for filmed shots: framing, camera, lighting, kit
video/packaging.md | 3296 | Packaging · subtitles, styled text, stickers, picture-in-picture: timing and style
video/remake.md | 3100 | Remake plan · generation units, shoots, code builds, real material to collect, acting and emotion
video/shots/*.md | 525 | Per-shot detail, tokens per file on average · checking one shot: what is seen, the inference and its basis, prompts, frames
breakdown.json | 87114 | Full raw data · for programs; a model rarely needs it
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
