---
videomd: 1
part: remake
tokens: 5198
---

## Remake plan

### Step by step

This is a 3D / animation. Do the steps in this order; the detail for each is in the matching subsection below. 29% of the time is a screen tutorial / software demo; its steps are included.

1. **Write the content**: one picture of your own for each of the 18 shots in the shot list
2. **Collect material**: the real material in the picture (screen recording, live footage) needs the original files, listed under “What to prepare”
3. **Generate**: 7 calls (51 s), several shots each. Each shot gets one source frame for composition (subtitles erased, in `remake/refs/`), the swapped-in people, animals and products get reference images, and the prompt lists the shots in order
4. **Adapt the prompts to your model**: each unit's draft is already laid out in MiniMax H3 / H3 Max's shot, tag and audio format; refine it against the model's prompt guide before generating, or have the agent rewrite it against the guide
5. **Live shots**: 2 shots to film yourself; camera and light under “Shoot” below
6. **Motion graphics**: have the agent make an editable first version and change the text and pictures on top of it rather than starting from scratch; the first version is only a start, where it differs from the original is under “Code build”
7. **Voice**: the original is TTS voice-over; record it yourself or use TTS
8. **Edit**: follow the order and lengths in the shot list; the original has 18 shots at 5.2s each; 13 transitions under “Edit”
9. **Subtitles and styled text**: import `packaging/subtitles.srt` and replace the words; timing and style under “Packaging layer”
10. **Sound effects**: 18; place similar ones from a library at the times under “Sound”
11. **Put it together and compare**: hand the shots you made to the agent; it places them on the original timeline, keeps the original where yours are missing, and renders a side-by-side comparison with the original

**3 AI video shots + 8 3D render shots → 7 generation units, 7 MiniMax H3 / H3 Max calls; live action 2 shots → 1 scene, 2 camera setups; code render / screen capture 5 shots → 1 code project (4 parts)**

### Generation units

- **How it is generated**: multi-shot from key frames

| Part | Shots | Time | Length | Prepare |
|---|---|---|---|---|
| G1 | #5 | 25.2–36.5s | generate 12s, trim to 11.3s | reference images |
| G2 | #7, #8 | 44.8–52.2s | generate 8s, trim to 7.3s | reference images |
| G3 | #9, #10 | 52.2–55.7s | 3.5s | reference images |
| G4 | #11 | 55.7–63.9s | generate 9s, trim to 8.2s | reference images |
| G5 | #12, #13 | 63.9–72.5s | 8.7s | reference images |
| G6 | #16, #17 | 81.8–90.9s | generate 10s, trim to 9.2s | reference images |
| G7 | #18 | 90.9–93.9s | generate 4s, trim to 3.0s | reference images |

**Why it is split this way**

- Grouping: consecutive shots share a call where they fit, ≤10s per call, ≤4 shots; a long stretch is cut at a scene change first
- Inputs: the model also takes reference video, but key frames are used here: one key frame per shot fixes composition and look, swapped-in things get their own images
- Audio: the model can generate action sound effects and ambience along with the picture; voice-over is better done as separate TTS and mixed in, so copy and timing stay editable
- Packaging: the subtitle, text label, styled text on the generated shots is post-production packaging: keep it out of the prompts (erased from source references) and lay it back on from the packaging timeline after generation

**Frames to make first (11)**

When swapping people or products, or switching to shot-by-shot image-to-video, prepare each shot's first frame as below:

| Shot | Role | How | Reference images | Save as |
|---|---|---|---|---|
| #5 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_005_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot005.png` |
| #7 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_007_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot007.png` |
| #8 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_008_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot008.png` |
| #9 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_009_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot009.png` |
| #10 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_010_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot010.png` |
| #11 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_011_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot011.png` |
| #12 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_012_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot012.png` |
| #13 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_013_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot013.png` |
| #16 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_016_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot016.png` |
| #17 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_017_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot017.png` |
| #18 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_018_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot018.png` |

- **#5 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the upper middle of the frame, camera push-in. Long mixed passage: manual page dissolves to game footage of infantry closing on the tank, then a smoke cloud. Likely two or three cuts merged; see split_suggestion
- **#7 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject centred in frame, camera push-in. Studio render: King Tiger on a seamless grey backdrop, turntable-style orbit. Clean product lighting, no environment, no grain until the film overlay
- **#8 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the lower middle of the frame, camera push-in. Close-up of the roof launcher on the same studio tank, cutaway highlighting the hatch; caption 'around, locked at 50 degrees'
- **#9 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the upper middle of the frame, camera pull-out. Studio tank, wider, firing smoke: white plume from the barrel on the grey backdrop
- **#10 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the upper middle of the frame, camera pull-out. Large white smoke cloud enveloping the tank, grainy and soft. Reads as generated or a heavy particle composite; no hard edges, no set
- **#11 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the lower middle of the frame, camera push-in. Black stage: studio tank, red trajectory arc and a white starburst burst drawn on top. Pure diagram shot
- **#12 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the left of the frame. Black stage plus '1.0 SEC' type card over the tank and starburst; the burst is the timed beat
- **#13 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject centred in frame, camera pan / track. Top-down game footage with red ring, '18 YD' measurement line and a red paint-highlight over the tank
- **#16 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the upper middle of the frame, camera pan / track. Studio shot of an open wooden ammo crate of stick grenades on grey, '10 YARDS' stencilled on the lid. Product-style lighting
- **#17 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject centred in frame, camera push-in. Game footage of a tank under a ruined facade with the warning text 'ONLY FIRE FROM TANKS OR EQUAL COVER' burned in
- **#18 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the upper middle of the frame, camera pull-out. Game footage under a paper/document texture with German warning text 'Achtung! ... Brennzeit 1 Sek.'

**G1 · shots #5 · 11.3s**

- reference images: source frames of shots #5 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, neutral tones, background clearly blurred.
[Shot 1] Long mixed passage: manual page dissolves to game footage of infantry closing on the tank, then a smoke cloud. Likely two or three cuts merged; see split_suggestion. (composition: <Picture 1>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

**G2 · shots #7, #8 · 7.3s**

- reference images: source frames of shots #7, #8 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, neutral tones, background clearly blurred.
[Shot 1] Studio render: King Tiger on a seamless grey backdrop, turntable-style orbit. Clean product lighting, no environment, no grain until the film overlay. (composition: <Picture 1>)
[Shot 2] At 00:05.467, the camera cuts to: Close-up of the roof launcher on the same studio tank, cutaway highlighting the hatch; caption 'around, locked at 50 degrees'. (composition: <Picture 2>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

**G3 · shots #9, #10 · 3.5s**

- reference images: source frames of shots #9, #10 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, neutral tones, background clearly blurred.
[Shot 1] Studio tank, wider, firing smoke: white plume from the barrel on the grey backdrop. (composition: <Picture 1>)
[Shot 2] At 00:01.167, the camera cuts to: Large white smoke cloud enveloping the tank, grainy and soft. Reads as generated or a heavy particle composite; no hard edges, no set. (composition: <Picture 2>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

**G4 · shots #11 · 8.2s**

- reference images: source frames of shots #11 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, neutral tones, background clearly blurred.
[Shot 1] Black stage: studio tank, red trajectory arc and a white starburst burst drawn on top. Pure diagram shot. (composition: <Picture 1>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

**G5 · shots #12, #13 · 8.7s**

- reference images: source frames of shots #12, #13 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, neutral tones, background clearly blurred.
[Shot 1] Black stage plus '1.0 SEC' type card over the tank and starburst; the burst is the timed beat. (composition: <Picture 1>)
[Shot 2] At 00:02.967, the camera cuts to: Top-down game footage with red ring, '18 YD' measurement line and a red paint-highlight over the tank. (composition: <Picture 2>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

**G6 · shots #16, #17 · 9.2s**

- reference images: source frames of shots #16, #17 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, neutral tones, background clearly blurred.
[Shot 1] Studio shot of an open wooden ammo crate of stick grenades on grey, '10 YARDS' stencilled on the lid. Product-style lighting. (composition: <Picture 1>)
[Shot 2] At 00:04.133, the camera cuts to: Game footage of a tank under a ruined facade with the warning text 'ONLY FIRE FROM TANKS OR EQUAL COVER' burned in. (composition: <Picture 2>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

**G7 · shots #18 · 3.0s**

- reference images: source frames of shots #18 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, neutral tones, background clearly blurred.
[Shot 1] Game footage under a paper/document texture with German warning text 'Achtung! ... Brennzeit 1 Sek.' (composition: <Picture 1>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

**Prompt guides for MiniMax H3 / H3 Max**

- https://huggingface.co/MiniMaxAI/MiniMax-H3/raw/main/docs/VIDEO_PROMPT_WRITING_GUIDE_base_en.md
- https://huggingface.co/MiniMaxAI/MiniMax-H3/raw/main/docs/VIDEO_PROMPT_WRITING_GUIDE_ref_en.md
- https://platform.minimax.io/docs/api-reference/video-generation-v2-create
- https://docs.comfy.org/tutorials/video/minimax/minimax-h3-prompt-guide.md

### Shooting scenes

Shoot every shot of one scene before moving to the next; within a scene, shoot the wider sizes first and the close-ups last so the lighting is set only once. Leave about 1s of handle at both ends of every take.

**S1**: shots #3, #15 (11.6s on screen); Top-down game capture of a road with a tank, plus a red ring graphic drawn over it (overlay, not in-engine).
- Lighting: soft frontal light (flat light), key light frontal, neutral (about 5000K)
- Setup medium shot · moving camera (gimbal / handheld pan) · pull-out: shots #3, 3.4s on screen, shoot about 5.4s
- Setup medium close-up · moving camera (gimbal / handheld pan) · push-in: shots #15, 8.2s on screen, shoot about 10.2s

### Code composition

Have a strong coding model (such as Claude Opus 5.5 or later, or the Gemini 4 series) rebuild it in code as one project, optionally on an HTML video framework such as HyperFrames or Remotion: cuts, transitions and each shot's key frames from "Rhythm and key frames", layout, colours and elements from the scenes below. Text and UI are 100% controllable, changing copy is a data change.

- Part 1: shots #1, #2 (0.0–17.9s); #1, #2 use real screen recordings
- Part 2: shots #4 (21.3–25.2s)
- Part 3: shots #6 (36.5–44.8s); #6 use real screen recordings
- Part 4: shots #14 (72.5–73.6s); #14 use real screen recordings

Remake assets (all in the report folder; hand them over together with the data below to whoever writes the code, or to an LLM):
- `shots/shot_XXX_first.jpg` / `_last.jpg`: first / last frame of each shot at full size, for layout, type size and margins
- `shots/shot_XXX_strip.jpg`: key frames about every 0.5 s, to follow the animation
- `shots/shot_XXX_elements.jpg` and `_el_NN.jpg` / `_st_NN.jpg` / `_ly_NN.jpg`: full-size crop of every element once settled, numbered as in the motion timeline; redraw shapes from them, cut out icons, logos and illustrations that cannot be redrawn
- `packaging/overlays.ass`, `packaging/timeline.json`: timing, position and colour of the text

How to build the pictures (by the measured picture type):
- vector shapes: SVG shapes + interpolate() / spring() keyframes, positions and timing measured from the frame
- kinetic type: Word-by-word spring() entrances (offset + scale + opacity), highlight boxes on key words; match font, size and leading from the frame

| Shot | Time | Build | Picture | Camera | Colours | On-screen text |
|---|---|---|---|---|---|---|
| #1 | 0.0–9.0s | vector shapes | Game-engine capture: tank roof close-up, camera pulls out to a ruined street. Flat game lighting, no sensor noise, cloth/foliage textures repeat. Film-grain + paper overlay added in post. | pull out 5%/s, picture drifts right | white, yellow | 324 |
| #2 | 9.0–17.9s | vector shapes | Same game capture, street level: King Tiger '324' parked beside rubble, five crew figures. Slow lateral move; gameplay-scale detail. | pull out 2%/s, picture drifts down | white | TIG / PZ.KPI |
| #4 | 21.3–25.2s | kinetic type | Aged paper page (German manual 'Panzer nahbekampfung') with typewriter text and a line-art tank diagram animating on. Scanned texture + motion-graphics text. | pull out 6%/s, picture drifts down | ground #c9bca8 · #aa9e90 #000002 #baad9d #2c3339 · drawn #35383d #010101 #d7ccbd #6c6152 | 20 YARDS / 20YARDS |
| #6 | 36.5–44.8s | vector shapes | Game capture over the shoulder as a white smoke plume swallows the tank; camera drifts. | static frame, elements move inside it | white, yellow | 4 |
| #14 | 72.5–73.6s | vector shapes | Top-down game footage, red disc highlight on the tank on the road. | static frame, elements move inside it | white, yellow, orange | — |

Per-shot motion timeline (measured: positions in % of frame width / height, colours sampled once the element settles; read together with the key-frame strip)

**Motion #1 0.0–9.0s · 0 events**

- No element motion measured (still picture or only slight changes)

**Motion #2 9.0–17.9s (dissolve in) · 0 events**

- No element motion measured (still picture or only slight changes)

**Motion #4 21.3–25.2s (dissolve in) · 0 events**

- Ground #c9bca8; other main colours #aa9e90 #000002 #baad9d #2c3339; drawn layer #35383d #010101 #d7ccbd #6c6152
Element crops (numbers match the motion list below; L = the continuously moving layer mid-shot and at the end, S = elements that never move), full-size files in `shots/`:

- S1. never moves: shape / text block · x 80%–98%, y 18%–25% · #424346 · [crop](shots/shot_004_st_01.jpg)
- [crop L1](shots/shot_004_ly_01.jpg) [crop L2](shots/shot_004_ly_02.jpg) · Continuous layer: 9% of the frame moves through the whole shot (x 0%–100%, y 16%–95%), e.g. drifting gradients, particle flow, breathing glow

**Motion #6 36.5–44.8s (dissolve in) · 0 events**

- No element motion measured (still picture or only slight changes)

**Motion #14 72.5–73.6s · 0 events**

- No element motion measured (still picture or only slight changes)

### Real material in the picture (the original files are needed)

6 shots, 38.87s (41%) contain real material (screen recordings, screenshots, photos, embedded video); a model cannot stand in for them:

- **screen recording** (whole frame): shots #1, #2, #6, #14, 27.3s in all
- **live footage** (whole frame): shots #3, #15, 11.6s in all
