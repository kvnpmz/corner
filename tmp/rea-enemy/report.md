# How this video was made: enemy1080.mp4

**How it was made**: Mixed production: live action 87% + AI-generated video 8% + code / template render 3% + 3D render 3%

- 0:48 · vertical 9:16 · 18 shots, 2.7s each on average
- Confidence 63%, based on: tool measurements
- ⚠️ **Nobody has looked at the picture yet**: live action / AI / 3D / code render come from pixel statistics only and are often wrong across the board after platform transcoding. Turn on a VLM or have an agent review the shots before remaking from this report
- ⚠️ 10 points are uncertain, see “Open questions”

![storyboard](storyboard.jpg)

# Part one · Breakdown: how this video is built

## Production pipeline at a glance

| Stage | What this video uses | Remake approach |
|---|---|---|
| **Base picture** | live action 14 shots (87%), AI-generated video 2 shots (8%), code / template render 1 shot (3%), 3D render 1 shot (3%); includes real material in 14 shots (86%) | filmed in 2 scenes; AI in 3 generations; screen recording / motion graphics in code |
| **Packaging** | 6 subtitle lines (middle, up to 2 rows): white text, black outline, line height 6.1%; entrance: hard in×4, type-on×1, fade in×1; styled text ×1 (large size, multi-colour / gradient): "R"; text label ×75 (3 of them follow an object): "IF YOUR RADIO", "TURNEDTO", "STATIC IN THE", "WOULD BE TO", "KEEP CALLING", "BUTA JAMMER" …; Stickers / GIFs: animated sticker / GIF ×3; SFX hits on: text label in ×12, sticker in ×1, cut ×1; Placed by spoken line ×9 (with new wording they follow the line, not the old second): text label "2 HANDS 1RADIO" → 0.5s before "1RADIO 2 HANDS", on "2hands", text label "2 hANDS" → 1.0s into "2 HANDS", on "2hands", text label "3 FLARE" → 0.4s before "3 FLARE", on "3flare" …; 3 persistent layers (unchanged across cuts: lay each on once for its span, not per shot): animated sticker / GIF 1.9–5.4s, animated sticker / GIF 11.4–23.3s, animated sticker / GIF 21.7–26.8s | export `packaging/subtitles.srt` for timeline alignment |
| **Sound** | voice（human recording）, 11 distinct effects (15 hits) | voice: record it yourself; effects: add from a library at the listed times |

## Content and structure

- The whole video's content was not analysed this time (needs AI image reading); subtitle text is under “Packaging layer”

- No narrative line this time (what each shot is doing in the story needs AI image reading); the “Picture” column of the shot list is a start

## Shot list

| # | Frame | Time | Picture | Camera | Made with |
|---|---|---|---|---|---|
| 1 | ![#1](shots/shot_001_first.jpg) | 0:00.0 · 1.8s | — | smooth move | live action |
| 2 | ![#2](shots/shot_002_first.jpg) | 0:01.8 · 1.3s | — | smooth move | code / template render |
| 3 | ![#3](shots/shot_003_first.jpg) | 0:03.1 · 2.4s | — | smooth move | live action |
| 4 | ![#4](shots/shot_004_first.jpg) | 0:05.5 · 3.3s | — | smooth move | live action |
| 5 | ![#5](shots/shot_005_first.jpg) | 0:08.8 · 1.7s | — | smooth move | AI-generated video |
| 6 | ![#6](shots/shot_006_first.jpg) | 0:10.5 · 0.7s | — | smooth move | live action |
| 7 | ![#7](shots/shot_007_first.jpg) | 0:11.2 · 0.1s | — | smooth move | live action |
| 8 | ![#8](shots/shot_008_first.jpg) | 0:11.3 · 10.3s | — | smooth move | live action |
| 9 | ![#9](shots/shot_009_first.jpg) | 0:21.6 · 1.8s | — | smooth move | live action |
| 10 | ![#10](shots/shot_010_first.jpg) | 0:23.4 · 3.5s | — | smooth move | live action |
| 11 | ![#11](shots/shot_011_first.jpg) | 0:26.9 · 3.4s | — | smooth move | live action |
| 12 | ![#12](shots/shot_012_first.jpg) | 0:30.3 · 1.2s | — | smooth move | 3D render |
| 13 | ![#13](shots/shot_013_first.jpg) | 0:31.5 · 1.5s | — | smooth move | live action |
| 14 | ![#14](shots/shot_014_first.jpg) | 0:33.0 · 3.5s | — | smooth move | live action |
| 15 | ![#15](shots/shot_015_first.jpg) | 0:36.5 · 2.8s | — | smooth move | live action |
| 16 | ![#16](shots/shot_016_first.jpg) | 0:39.3 · 4.2s | — | smooth move | live action |
| 17 | ![#17](shots/shot_017_first.jpg) | 0:43.5 · 2.3s | — | smooth move | AI-generated video |
| 18 | ![#18](shots/shot_018_first.jpg) | 0:45.8 · 2.5s | — | smooth move | live action |

## Cast, scenes and props

- No cast extracted this time (needs AI image reading)

## Camera and lighting

- Framing: shot size medium close-up 88%, medium shot 12%; subject is the in-focus region (no face; shot size is an estimate)
- Camera: moving camera (gimbal / handheld pan) 100%; typical move push-in
- Lighting: soft frontal light (flat light). Key light frontal (from the camera side; both sides of the subject about equally bright), at subject height; lighting ratio about 1.1:1 (0.1 stops); soft light (wide lit-to-shadow ramp); colour temperature warm (about 3000–4000K); background clearly blurred (shallow depth of field / portrait mode)
- Grade: natural (close to the original colours); high saturation, normal contrast, normal blacks, overall warm
- Format: handheld product shots (unboxing / selling / POV) (face as subject 0%, objects / hands as subject 100%, handheld 100%)

<details class="ref"><summary>Per-item measurements and image readings (6)</summary>

| Aspect | Item | Verdict | Sources |
|---|---|---|---|
| Framing | shot size | medium close-up | measured |
| Camera | camera support | moving camera (gimbal / handheld pan) | measured |
| Lighting | soft / hard | soft light (wide lit-to-shadow ramp) | measured |
| Lighting | colour temperature | warm (about 3000–4000K) | measured |
| Grade | colour grade | natural (close to the original colours) | measured |
| Format | video format | handheld product shots (unboxing / selling / POV) | measured |

- Note: lighting ratio, soft / hard, colour temperature and shot size are measured on the subject's pixels (the face when there is one, otherwise the in-focus region, which is an estimate); platform transcodes crush the shadows, so hardness and fill read conservative; camera angle, light source, catchlight and rim light follow the image readers. Where measurement and readers disagree, both are listed.

</details>

## Packaging layer (subtitles / styled text / stickers / sound-effect hits)

- 6 subtitle lines (middle, up to 2 rows): white text, black outline, line height 6.1%; entrance: hard in×4, type-on×1, fade in×1
- styled text ×1 (large size, multi-colour / gradient): "R"
- text label ×75 (3 of them follow an object): "IF YOUR RADIO", "TURNEDTO", "STATIC IN THE", "WOULD BE TO", "KEEP CALLING", "BUTA JAMMER" …
- Stickers / GIFs: animated sticker / GIF ×3
- SFX hits on: text label in ×12, sticker in ×1, cut ×1
- Placed by spoken line ×9 (with new wording they follow the line, not the old second): text label "2 HANDS 1RADIO" → 0.5s before "1RADIO 2 HANDS", on "2hands", text label "2 hANDS" → 1.0s into "2 HANDS", on "2hands", text label "3 FLARE" → 0.4s before "3 FLARE", on "3flare" …
- 3 persistent layers (unchanged across cuts: lay each on once for its span, not per shot): animated sticker / GIF 1.9–5.4s, animated sticker / GIF 11.4–23.3s, animated sticker / GIF 21.7–26.8s

<details class="ref"><summary>text timeline (82 rows)</summary>

| Time | Kind | Text | Style | In / out | SFX |
|---|---|---|---|---|---|
| 0.00–0.30s | text label | IF YOUR RADIO | white text, black outline, line height 4.8% (about 93px) | hard out | — |
| 0.30–0.70s | text label | TURNEDTO | white text, black outline, line height 4.8% (about 93px) | hard out | pop |
| 0.90–1.80s | text label | STATIC IN THE | white text, line height 5.2% (about 100px) | fade in | — |
| 4.00–4.10s | text label | WOULD BE TO | white text, black outline, line height 5.1% (about 98px) | hard in / hard out | — |
| 4.50–4.60s | text label | KEEP CALLING | white text, black outline, line height 4.6% (about 89px) | hard in / hard out | pop |
| 5.00–5.60s | text label | BUTA JAMMER | white text, black outline, line height 5.1% (about 97px) | hard in / fade out | — |
| 5.80–6.10s | text label | ISJUSTA | white text, black outline, keywords highlighted in orange, line height 5.4% (about 103px) | hard out | — |
| 6.50–7.20s | text label | LOUDER RADIO | white text, black outline, line height 4.8% (about 93px) | fade in / fade out | — |
| 7.50–7.80s | text label | PARKED ON | white text, black outline, brown box, line height 5.0% (about 96px) | hard in | — |
| 7.90–8.80s | text label | YOUR CHANNEL | white text, black outline, brown box, line height 4.8% (about 93px) | — | — |
| 8.80–9.20s | text label | AND EVERY | black text, white outline, line height 4.9% (about 94px) | hard out | — |
| 9.40–9.70s | text label | SECONDYOU | white text, black outline, line height 4.7% (about 90px) | hard in / fade out | — |
| 9.90–10.10s | text label | TRANSMIT | white text, black outline, line height 4.9% (about 94px) | hard in / hard out | — |
| 10.50–10.70s | text label | HELPS THE | white text, line height 4.1% (about 79px) | hard in / fade out | pop |
| 11.00–11.80s | text label | ENEMY FIND | white text, black outline, line height 4.5% (about 86px) | slide in / hard out | — |
| 11.90–12.60s | text label | YOU SEE | white text, black outline, black box, line height 5.2% (about 100px) | fade out | — |
| 13.00–13.60s | text label | A SQUAD NEVER | white text, black box, line height 4.6% (about 89px) | hard in / hard out | — |
| 13.50–13.60s | text label | HE | brown text, keywords highlighted in black, line height 11.2% (about 214px) | hard in / hard out | — |
| 14.00–14.10s | text label | GOESINTO A | white text, black outline, line height 4.6% (about 89px) | hard in / hard out | — |
| 14.50–14.60s | text label | FIGHT WITH | white text, black outline, line height 4.6% (about 89px) | hard in / hard out | — |
| 15.00–15.60s | text label | ONE WAY TO | white text, black outline, line height 4.3% (about 82px) | fade in / hard out | — |
| 16.00–16.10s | text label | TALK | white text, black outline, line height 4.8% (about 92px) | hard in / hard out | — |
| 16.40–16.70s | text label | IT GOES IN | white text, black outline, line height 4.5% (about 85px) | hard in / hard out | — |
| 17.00–18.60s | text label | 2 HANDS ⏎ 1RADIO | white text, black outline, keywords highlighted in orange, line height 4.8% (about 92px) | fade in / hard out (bounces / changes colour midway) | — |
| 17.00–17.70s | text label | WITHFOUR | white text, black outline, line height 4.3% (about 83px) | fade in / fade out | — |
| 17.40–18.10s | text label · follows an object | 4RUNNER | white text, black outline, line height 7.9% (about 151px) | hard in | — |
| 17.50–17.60s | subtitle | 1RADIO ⏎ 2 HANDS | white text, black outline, keywords highlighted in orange, line height 5.1% (about 97px) | hard in / hard out | — |
| 17.90–18.20s | text label | RANKED BEFORE | white text, black outline, line height 4.1% (about 78px) | hard in / hard out | — |
| 18.00–19.60s | text label · follows an object | 2 HANDS ⏎ 3FLARE ⏎ 4RUNNER | white text, black outline, line height 4.9% (about 94px) | hard out | pop |
| 18.50–19.20s | text label | THE FIRST | white text, black outline, line height 4.6% (about 89px) | fade in / fade out | — |
| 19.40–19.70s | text label | SHOT | white text, black outline, line height 5.0% (about 96px) | hard in / fade out | — |
| 19.50–20.10s | text label · follows an object | UNNER | grey text, black outline, line height 5.0% (about 97px) | hard in / fade out | — |
| 19.90–20.10s | text label | SO YOU'D LET | white text, black outline, line height 5.2% (about 99px) | hard out | — |
| 20.30–20.60s | text label | GO OFTHE | white text, black outline, line height 5.2% (about 100px) | hard in / hard out | — |
| 21.00–21.60s | text label | HANDSETAND | white text, black outline, line height 4.3% (about 83px) | fade in / hard out | other |
| 21.80–22.30s | text label | WATCH THE | white text, line height 3.9% (about 75px) | hard in | — |
| 22.00–23.20s | subtitle | 2 HANDS | white text, black outline, line height 6.1% (about 116px) | type-on / shrink out | — |
| 22.30–22.80s | text label | LEADER'S ARM | white text, line height 3.8% (about 74px) | — | — |
| 22.80–23.10s | text label | AND HIS | white text, line height 3.9% (about 75px) | hard in / hard out | — |
| 23.00–23.10s | text label | 2 hANDS | white text, black outline, line height 6.7% (about 129px) | hard in / hard out | — |
| 23.40–23.60s | text label | SIGNAL WOULD | white text, black outline, line height 4.9% (about 94px) | hard out | — |
| 23.90–24.10s | text label | PASSFROMS | white text, black outline, line height 4.9% (about 94px) | hard in / hard out | — |
| 24.50–25.60s | text label | SOLDIERDOWN | white text, black outline, line height 5.6% (about 108px) | hard in / fade out | — |
| 26.30–27.10s | text label | AND WHEN THE | white text, black outline, line height 4.5% (about 86px) | fade in / fade out | — |
| 27.40–27.80s | text label | MACHINE GUN | white text, black outline, line height 4.6% (about 89px) | hard in / fade out | pop |
| 27.90–28.20s | text label | ON THEFAR | white text, black outline, line height 4.9% (about 94px) | hard in / hard out | — |
| 28.40–28.70s | text label | HILLHAD TO | white text, black outline, line height 4.9% (about 94px) | hard in / hard out | — |
| 29.00–29.70s | text label | STOP SO YOU | white text, black outline, line height 4.6% (about 88px) | fade in / fade out | pop |
| 29.80–30.30s | text label | COULD GO IN | white text, black outline, line height 4.7% (about 90px) | hard out | — |
| 30.50–30.60s | text label | 3 FLARE | white text, blue outline, line height 4.9% (about 94px) | hard in / hard out | pop |
| 30.50–31.50s | text label | ONE GREEN | white text, black outline, line height 5.0% (about 96px) | hard in | — |
| 30.90–31.30s | subtitle | 3 FLARE | white text, black outline, line height 6.5% (about 124px) | hard in / fade out | — |
| 31.50–31.70s | text label | FLAREWOULD | white text, black outline, line height 5.2% (about 99px) | hard in / hard out | — |
| 31.90–32.10s | text label | SAY IT | white text, line height 4.5% (about 87px) | hard in / hard out | — |
| 32.50–33.10s | text label | FOR ANYTHING | white text, black outline, line height 4.7% (about 90px) | hard in / fade out | — |
| 33.40–33.60s | text label | LONGER THAN A | black text, white outline, line height 4.4% (about 84px) | hard in / hard out | — |
| 33.50–34.20s | text label | @armyanimated | orange text, line height 1.3% (about 26px) | hard in / fade out | — |
| 34.00–34.10s | text label | SIGNAL | white text, black outline, line height 4.3% (about 83px) | hard in / hard out | — |
| 34.50–35.10s | text label | ARUNNER | white text, black outline, line height 4.7% (about 90px) | hard in / hard out | pop |
| 35.00–36.10s | subtitle | 4RUNNER | white text, black outline, line height 6.1% (about 116px) | hard in / hard out | — |
| 35.00–36.50s | text label | 4 RUNNER | white text, black outline, line height 7.0% (about 133px) | hard out | — |
| 35.50–35.60s | text label | WOULD CARRY | white text, black outline, line height 4.6% (about 89px) | hard in / hard out | — |
| 36.00–36.10s | text label | IT ON FOOT | white text, black outline, line height 4.7% (about 90px) | hard in / hard out | — |
| 36.50–36.70s | text label | THE WAY | white text, black outline, line height 4.9% (about 94px) | hard in | — |
| 36.70–37.20s | text label | ARMIESDID | white text, black outline, line height 4.4% (about 84px) | hard in / hard out | pop |
| 37.10–37.70s | text label | 100 YEARS | white text, black outline, line height 6.5% (about 124px) | pop / hard out | — |
| 37.50–38.60s | text label | 100 YEARS AGO | white text, black outline, line height 4.5% (about 85px) | hard in | pop |
| 37.80–38.90s | subtitle | 100 YEARS | white text, black outline, line height 6.1% (about 116px) | hard in / hard out | — |
| 38.90–39.20s | text label | ANDIF | white text, black box, line height 4.8% (about 93px) | hard in / hard out | — |
| 39.50–40.10s | text label | NOTHING GOT | white text, black outline, line height 5.0% (about 96px) | hard in / hard out | — |
| 40.50–40.60s | text label | ALL | white text, black outline, line height 5.1% (about 98px) | hard in / hard out | — |
| 41.00–41.60s | text label | EVERY SOLDIER | white text, black outline, line height 4.8% (about 93px) | hard in / hard out | pop |
| 42.00–42.60s | text label | ALREADY KNEW | white text, black outline, line height 4.8% (about 92px) | hard in / hard out | — |
| 42.50–43.30s | subtitle | The GOAL | white text, black outline, line height 6.4% (about 122px) | fade in / hard out | — |
| 43.00–43.10s | text label | THEGOAL | white text, black outline, line height 5.2% (about 99px) | hard in / hard out | — |
| 43.50–44.20s | text label | MEANING THE | white text, black outline, orange box, line height 4.6% (about 89px) | hard in / hard out | — |
| 44.30–44.70s | text label | JAMMER KILLED | white text, black outline, line height 4.4% (about 84px) | hard out | — |
| 45.00–45.80s | text label | THE RADIOS | white text, line height 4.4% (about 84px) | — | — |
| 45.80–46.20s | text label | ATTACK | white text, black outline, line height 4.8% (about 92px) | hard out | — |
| 45.80–48.30s | styled text | R | black text, brown outline, keywords highlighted in orange, line height 13.6% (about 260px) | hard in | — |
| 46.50–46.70s | text label | ARRIVED | white text, black outline, line height 4.5% (about 85px) | hard in / hard out | — |
| 46.90–47.20s | text label | ANYWAY | white text, black outline, line height 4.8% (about 92px) | hard in / hard out | — |

</details>

**Stickers / GIFs / picture-in-picture**

| Time | Kind | Position | Motion | Confidence | Crop |
|---|---|---|---|---|---|
| 1.90–5.40s | animated sticker / GIF | x0% y63% w20% h20% | animated | medium (unchanged across a cut) | ![sticker_01](packaging/sticker_01.jpg) |
| 11.40–23.30s | animated sticker / GIF | x25% y86% w15% h9% | animated | medium (unchanged across a cut) | ![sticker_02](packaging/sticker_02.jpg) |
| 21.70–26.80s | animated sticker / GIF | x50% y40% w15% h6% | animated | medium (unchanged across a cut) | ![sticker_03](packaging/sticker_03.jpg) |

| Time | Layer | Spoken line |
|---|---|---|
| 17.00s | text label "2 HANDS 1RADIO" | 0.5s before "1RADIO 2 HANDS", on "2hands" |
| 21.70s | animated sticker / GIF | 0.3s before "2 HANDS" |
| 23.00s | text label "2 hANDS" | 1.0s into "2 HANDS", on "2hands" |
| 30.50s | text label "3 FLARE" | 0.4s before "3 FLARE", on "3flare" |
| 31.50s | text label "FLAREWOULD" | 0.2s after "3 FLARE", on "flare" |
| 34.50s | text label "ARUNNER" | 0.5s before "4RUNNER", on "runner" |
| 35.00s | text label "4 RUNNER" | 0.0s into "4RUNNER", on "4runner" |
| 37.50s | text label "100 YEARS AGO" | 0.3s before "100 YEARS", on "100years" |
| 43.00s | text label "THEGOAL" | 0.5s into "The GOAL", on "thegoal" |

- Remake: import `packaging/subtitles.srt` into your editor and replace the words; styled version in `packaging/overlays.ass`; find matching stickers and GIFs in an asset library

## Sound

**Voice**

- Source: human recording
- Remake: record it yourself: phone or lavalier mic close to the mouth, in a quiet room; rewrite the lines from the script table

**Sound effects** (15 hits, 11 distinct sounds)

| Sound | Listen | Type | Times used | At | On screen |
|---|---|---|---|---|---|
| F1 | [listen](sfx/sfx_01.wav) | pop | 1 | 0.3s | text label "TURNEDTO" appears |
| F2 | [listen](sfx/sfx_02.wav) | pop | 2 | 1.2s, 4.5s | text label "KEEP CALLING" appears |
| F3 | [listen](sfx/sfx_03.wav) | ding | 1 | 2.0s | animated sticker / GIF appears |
| F4 | [listen](sfx/sfx_04.wav) | pop | 2 | 10.5s, 30.4s | text label "HELPS THE" appears; text label "3 FLARE" appears |
| F5 | [listen](sfx/sfx_05.wav) | pop | 1 | 18.1s | text label "2 HANDS 3FLARE 4" appears |
| F6 | [listen](sfx/sfx_06.wav) | other | 1 | 20.9s | text label "HANDSETAND" appears |
| F7 | [listen](sfx/sfx_07.wav) | pop | 3 | 27.4s, 29.0s, 32.8s | text label "MACHINE GUN" appears; text label "STOP SO YOU" appears; cut |
| F8 | [listen](sfx/sfx_08.wav) | pop | 1 | 34.3s | text label "ARUNNER" appears |
| F9 | [listen](sfx/sfx_09.wav) | pop | 1 | 36.8s | text label "ARMIESDID" appears |
| F10 | [listen](sfx/sfx_10.wav) | pop | 1 | 37.4s | text label "100 YEARS AGO" appears |
| F11 | [listen](sfx/sfx_11.wav) | pop | 1 | 41.0s | text label "EVERY SOLDIER" appears |

- Remake: play each sound, find a similar one in your editor's library and place it at the times under “At”

**Listen to the tracks**

- voice: [stems/vocals.wav](stems/vocals.wav)

<details class="ref"><summary>Sound measurements and evidence</summary>

![audio](audio.png)

- Loudness -17.3 dBFS, peak -2.2 dBFS
- each clip carries its own sound (background jumps 11.8dB at cuts vs 6.0dB within shots)
- Voice on 66% of the duration, pitch about 173.6Hz
- Voice source: human recording (human recording 73%, TTS voice-over 20%, native dialogue from the AI video model 7%)
  - 87% of the picture is live footage: the voice is most likely location sound or a human voice-over

</details>

## Open questions

- The VLM did not run (No VLM; live action / AI / 3D are told apart from pixel statistics only, so confidence is limited. An agent that can see images: run rea-video review, look at each shot and merge with apply-review; otherwise configure a VLM: set GEMINI_API_KEY to use Gemini directly; for another multimodal model (GPT-4o, Doubao, Qwen-VL...), set REA_VLM_BASE_URL, REA_VLM_API_KEY and REA_VLM_MODEL. Then rerun with --vlm): live action / AI / 3D is decided by signal forensics alone; configure a multimodal model and rerun with --vlm, or have an agent review the frames
- Shot #2 (1.8–3.1s): code / template render at only 39% confidence, runner-up 3D render
- Shot #2 (1.8–3.1s): photo / image: real material or generated, to confirm
- Shot #5 (8.8–10.5s): Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Shot #6 (10.5–11.2s): live action at only 56% confidence, runner-up AI-generated video
- Shot #9 (21.6–23.4s): live action at only 52% confidence, runner-up AI-generated video
- Shot #12 (30.3–31.5s): 3D render at only 55% confidence, runner-up AI-generated video
- Shot #17 (43.5–45.8s): Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Shot #18 (45.8–48.3s): live action at only 59% confidence, runner-up AI-generated video
- No AI listened to the soundtrack: real voice versus TTS is inferred from the waveform; the effects were found on the separated effects track and their types are estimated from the sound. Play the stems and each effect under “Sound” to check

# Part two · Remake plan

Planned for **MiniMax H3 / H3 Max**: ≤15 s per call, several shots per call, takes reference video (3 clips, ≤15 s in all), ≤9 reference images, first / last frame, native sound. Name another model and the split, lengths and prompts are redone for it.

## Remake it yourself: do it in this order

Copy the method and the rhythm, not the pictures: keep what each part does and fill it with your own content and material.

This is a tabletop / unboxing / product. Do the steps in this order; the detail for each is in the matching subsection below.

1. **Write the content**: one picture of your own for each of the 18 shots in the shot list
2. **Shoot**: 2 scenes, shoot each scene in one go; phone held vertical, mostly medium close-up; light: soft frontal light (flat light) — a large source from the camera side, almost no shadow on the subject: facing a window, a ring light, or a big softbox behind the camera, one large soft light straight above the desk / behind the camera (or two, symmetrical at 45°); grade: natural (close to the original colours) (setups under “Shoot”)
3. **Fill in the prompts**: this run had no image reading, so the shot descriptions in the units are empty; have the agent read the shots first
4. **Generate**: 3 calls (5 s), several shots each. Each shot gets one source frame for composition (subtitles erased, in `remake/refs/`), the swapped-in people, animals and products get reference images, and the prompt lists the shots in order
5. **Adapt the prompts to your model**: each unit's draft is already laid out in MiniMax H3 / H3 Max's shot, tag and audio format; refine it against the model's prompt guide before generating, or have the agent rewrite it against the guide
6. **Voice**: the original is human recording; record it yourself or use TTS
7. **Edit**: follow the order and lengths in the shot list; the original has 18 shots at 2.7s each
8. **Subtitles and styled text**: import `packaging/subtitles.srt` and replace the words; timing and style under “Packaging layer”
9. **Sound effects**: 15; place similar ones from a library at the times under “Sound”
10. **Put it together and compare**: hand the shots you made to the agent; it places them on the original timeline, keeps the original where yours are missing, and renders a side-by-side comparison with the original

### Shoot

Shoot every shot of one scene before moving to the next; within a scene, shoot the wider sizes first and the close-ups last so the lighting is set only once. Leave about 1s of handle at both ends of every take.

**S1**: shots #1, #3, #6–#11, #13–#16, #18 (38.5s on screen)
- Lighting: soft frontal light (flat light), key light frontal, neutral (about 5000K)
- Setup medium shot · moving camera (gimbal / handheld pan) · push-in: shots #3, #15, 5.23s on screen, shoot about 9.2s
- Setup medium close-up · moving camera (gimbal / handheld pan) · pull-out/push-in: shots #1, #6–#11, #13, #14, #16, #18, 33.27s on screen, shoot about 55.3s

**S2**: shots #4 (3.3s on screen)
- Lighting: coloured ambient light (RGB lights / neon), key light frontal, warm (about 3000–4000K)
- Setup medium close-up · moving camera (gimbal / handheld pan) · push-in: shots #4, 3.3s on screen, shoot about 5.3s

Gear (inferred from the measured light):
- one large soft light straight above the desk / behind the camera (or two, symmetrical at 45°)
- white desk or white cards to bounce; shadows go lighter

### AI generation

**3 generations, 5 s in total**

> ⚠️ G1, G2, G3: the prompts are the tool's drafts, already in MiniMax H3 / H3 Max's layout. Check them against the model's conventions and good prompts for similar shots, then put the finals into `remake/prompts.json` and have the agent check the format.

- **How it is generated**: multi-shot from key frames

| Part | Shots | Time | Length | Prepare |
|---|---|---|---|---|
| G1 | #5 | 8.8–10.5s | generate 4s, trim to 1.7s | reference images |
| G2 | #12 | 30.3–31.5s | generate 4s, trim to 1.2s | reference images |
| G3 | #17 | 43.5–45.8s | generate 4s, trim to 2.3s | reference images |

<details class="ref"><summary>Why it is split this way</summary>

- Grouping: consecutive shots share a call where they fit, ≤10s per call, ≤4 shots; a long stretch is cut at a scene change first
- Inputs: the model also takes reference video, but key frames are used here: one key frame per shot fixes composition and look, swapped-in things get their own images
- Audio: the model can generate action sound effects and ambience along with the picture; the voice was recorded by a person: record it separately and mix it in rather than having the video model speak, so copy and timing stay editable
- Packaging: the text label, subtitle on the generated shots is post-production packaging: keep it out of the prompts (erased from source references) and lay it back on from the packaging timeline after generation

</details>

<details><summary>Frames to make first (3)</summary>

When swapping people or products, or switching to shot-by-shot image-to-video, prepare each shot's first frame as below:

| Shot | Role | How | Reference images | Save as |
|---|---|---|---|---|
| #5 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_005_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot005.png` |
| #12 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_012_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot012.png` |
| #17 | first frame | text-to-image (or low-denoise I2I from source frame) | `shots/shot_017_first.jpg` (source first frame: composition and style reference) | `remake/redrawn/shot017.png` |

- **#5 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium close-up, subject in the lower left of the frame, camera push-in
- **#12 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject in the lower middle of the frame
- **#17 first frame (text-to-image (or low-denoise I2I from source frame))**
  - Image prompt: Vertical 9:16. medium shot, subject centred in frame, camera push-in

</details>

<details><summary>G1 · shots #5 · 1.7s</summary>

- reference images: source frames of shots #5 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, warm tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

</details>

<details><summary>G2 · shots #12 · 1.2s</summary>

- reference images: source frames of shots #12 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, warm tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

</details>

<details><summary>G3 · shots #17 · 2.3s</summary>

- reference images: source frames of shots #17 (subtitles erased)

Draft prompt (in MiniMax H3 / H3 Max's layout; check it and put the final into remake/prompts.json before generating):

```text
integrated_multimodal_description: Generate the shots below in order in one go, hard cuts between them; each shot takes composition, size and camera from its source frame image. Vertical 9:16; soft frontal light, warm tones, background clearly blurred.
[Shot 1] (no description: write one in the image review) (composition: <Picture 1>)
overall_soundscape: Only the natural sounds of the actions on screen.
non_diegetic_music: N/A
```

</details>

<details><summary>Prompt guides for MiniMax H3 / H3 Max</summary>

- https://huggingface.co/MiniMaxAI/MiniMax-H3/raw/main/docs/VIDEO_PROMPT_WRITING_GUIDE_base_en.md
- https://huggingface.co/MiniMaxAI/MiniMax-H3/raw/main/docs/VIDEO_PROMPT_WRITING_GUIDE_ref_en.md
- https://platform.minimax.io/docs/api-reference/video-generation-v2-create
- https://docs.comfy.org/tutorials/video/minimax/minimax-h3-prompt-guide.md

</details>

### Code build

Have a strong coding model (such as Claude Opus 5.5 or later, or the Gemini 4 series) rebuild it in code as one project, optionally on an HTML video framework such as HyperFrames or Remotion: cuts, transitions and each shot's key frames from "Rhythm and key frames", layout, colours and elements from the scenes below. Text and UI are 100% controllable, changing copy is a data change.

- Part 1: shots #2 (1.8–3.1s)

Remake assets (all in the report folder; hand them over together with the data below to whoever writes the code, or to an LLM):
- `shots/shot_XXX_first.jpg` / `_last.jpg`: first / last frame of each shot at full size, for layout, type size and margins
- `shots/shot_XXX_strip.jpg`: key frames about every 0.5 s, to follow the animation
- `shots/shot_XXX_elements.jpg` and `_el_NN.jpg` / `_st_NN.jpg` / `_ly_NN.jpg`: full-size crop of every element once settled, numbered as in the motion timeline; redraw shapes from them, cut out icons, logos and illustrations that cannot be redrawn
- `packaging/overlays.ass`, `packaging/timeline.json`: timing, position and colour of the text

How to build the pictures (by the measured picture type):
- particles / point cloud: Three.js particle system (points sampled on the target shape, morph between shapes, bloom), rendered frame by frame with @remotion/three

Particle shots: what shape the particles form in each shot and how it moves decides whether the remake works; chapter cards, labels and counters go in an HTML layer on top. Build shot by shot from the table below, not one shared background.

| Shot | Time | Build | Picture | Camera | Colours | On-screen text |
|---|---|---|---|---|---|---|
| #2 | 1.8–3.1s | particles / point cloud | (to fill from the images: what the elements form and how they move) | push in 11%/s, picture drifts left | ground #000206 · #1a1f1b #31332e #4c4e49 #754b2b · drawn #8f683d #9a9370 #554938 #d9c3a5 | — |

**Picture scenes** (a new scene whenever what is drawn moves or changes shape as a whole inside a shot. `frames/` holds first / middle / last full-size frames per scene, `scene_XX_layer.png` the drawn layer of the middle frame (background and text removed, alpha by how strongly it stands out), `frames/points/scene_XX.json` samples of that layer, one `x y r g b a` per row with x, y in 0–1. Place particles, trace lines or redraw shapes from these instead of guessing from a description. `track` in `frames/scenes.json` follows the layer's centre and spread over time)

| Scene | Shot | Time | Ground | Background glow | Drawn colours | Pieces | Area (x0 y0 x1 y1) | Motion |
|---|---|---|---|---|---|---|---|---|
| scene_01 | #2 | 1.8–3.1s | #231511 | #756c62, centre (0.44, 0.26), radius 0.28 | #7b5b3c #b29d68 #7e838d | 543 | 0.01 0.01 0.98 0.96 | zoom in 15%/s, pans (+2.1%, -2.3%)/s, points wander |

Per-shot motion timeline (measured: positions in % of frame width / height, colours sampled once the element settles; read together with the key-frame strip)

<details class="ref"><summary>Motion #2 1.8–3.1s · 3 events</summary>

![#2 1.8–3.1s](shots/shot_002_strip.jpg)

- Ground #000206; other main colours #1a1f1b #31332e #4c4e49 #754b2b; drawn layer #8f683d #9a9370 #554938 #d9c3a5
Element crops (numbers match the motion list below; L = the continuously moving layer mid-shot and at the end, S = elements that never move), full-size files in `shots/`:

![#2 1.8–3.1s](shots/shot_002_elements.jpg)

- [crop L1](shots/shot_002_ly_01.jpg) [crop L2](shots/shot_002_ly_02.jpg) · Continuous layer: 60% of the frame moves through the whole shot (x 0%–100%, y 0%–100%), e.g. drifting gradients, particle flow, breathing glow
1. 1.83–2.97s · bottom left (x 24%–31%, y 72%–84%) · disappears, moves upward, ease-in-out · #130c04 · [crop](shots/shot_002_el_01.jpg)
2. 1.83–2.57s · bottom left (x 24%–31%, y 85%–90%) · disappears, moves leftward, ease-in-out · #532716 · [crop](shots/shot_002_el_02.jpg)
3. 2.63–2.97s · bottom right (x 64%–100%, y 60%–77%) · appears, slides rightward, ease-in-out · #111117 · [crop](shots/shot_002_el_03.jpg)

</details>

### Edit

- Cut in the order and lengths of the shot list
- Rhythm: 21.1 cuts per minute, 2.99s average live-action shot; 6 camera set-up(s) / location(s); 0 jump cut(s) and 1 punch-in(s) within the same set-up; inserts (screenshots / screen recordings / cards / stock) take 14%; 33% of cuts land in pauses of the speech; transitions cut×17

## Appendix

### Shot by shot

Each shot has two parts: what is visible on screen, and how the tools infer it was made (with the basis); remake prompts last. Folded by default.

<details class="ref"><summary>#1 00:00.000–00:01.767 · live action + code / editor overlays (subtitles); brings in real material (live footage)</summary>

![shot_001](shots/shot_001.jpg)

**Visible on screen** (check against the frames)
- Camera / lighting: medium close-up; moving camera (gimbal / handheld pan); soft frontal light (flat light); key light frontal (from the camera side; both sides of the subject about equally bright); lighting ratio about 1.1:1 (0.1 stops); soft light (almost no lit / shadow edge)
- Text track (subtitle/middle): IF YOUR RADIO / TURNEDTO / STATIC IN THE

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: live action 67%, AI-generated video 21%, 3D render 3% (deterministic)
- Material: the user's real material: live footage
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=1.93, 159 colours, 4% flat blocks
  - Temporal noise 1.23, 26% of pixels unchanged frame to frame: sensor noise is present, consistent with live action

- Remake: Source is live action: reshoot per the shooting plan (shot size / camera setup / lighting); it can also be remade with AI instead; real material the user must supply: live footage (whole frame)

</details>

<details class="ref"><summary>#2 00:01.767–00:03.067 · code / template render + code / editor overlays (animated sticker / GIF)</summary>

![shot_002](shots/shot_002.jpg)

**Visible on screen** (check against the frames)
- Text track (text in the picture/middle): WIDEBAND NFTWORKING / CH03
- Text track (text in the picture/middle): 1ABC / (3GH / 4 LKL / CLR
- Text track (text in the picture/middle): 6PQK / ENT / 7STU / 8VWX
- Text track (text in the picture/middle): MIDDLE OF AN / ATTACK / YOUR INSTINCT

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: code / template render 39%, 3D render 26%, AI-generated video 16% (deterministic)
- Material: rendered by the creator; real or not, to confirm: photo / image
- Basis (tool measurements, not necessarily visible to the eye):
  - On a dark ground the lit part is almost all fine dots / thin lines (with the smooth background taken out, only 27% of lit pixels shade gently, 8 bright peaks per 100 lit pixels): particle / point-cloud / wireframe graphics, not a shaded photo, 3D surface or AI picture
  - Rendered texture: 34% flat colour blocks, 95% of pixels use only 132 colours, 13% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Code render: have a strong coding model (such as Claude Opus 5.5 or later, or the Gemini 4 series) rebuild it in code from the rhythm, key frames and layout, optionally on an HTML video framework such as HyperFrames or Remotion; 100% controllable, no video model needed

</details>

<details class="ref"><summary>#3 00:03.067–00:05.500 · live action + code / editor overlays (subtitles, animated sticker / GIF); brings in real material (live footage)</summary>

![shot_003](shots/shot_003.jpg)

**Visible on screen** (check against the frames)
- Camera / lighting: medium shot; moving camera (gimbal / handheld pan); soft frontal light (flat light); key light frontal (from the camera side; both sides of the subject about equally bright); lighting ratio about 1.1:1 (0.1 stops); soft light (almost no lit / shadow edge)
- Text track (subtitle/middle): YOUR INSTINCT / WOULD BE TO / KEEP CALLING / BUTA JAMMER

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: live action 67%, AI-generated video 21%, 3D render 3% (deterministic)
- Material: the user's real material: live footage
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=3.46, 128 colours, 3% flat blocks
  - Temporal noise 1.19, 28% of pixels unchanged frame to frame: sensor noise is present, consistent with live action

- Remake: Source is live action: reshoot per the shooting plan (shot size / camera setup / lighting); it can also be remade with AI instead; real material the user must supply: live footage (whole frame)

</details>

<details class="ref"><summary>#4 00:05.500–00:08.800 · live action + code / editor overlays (subtitles); brings in real material (live footage)</summary>

![shot_004](shots/shot_004.jpg)

**Visible on screen** (check against the frames)
- Camera / lighting: medium close-up; moving camera (gimbal / handheld pan); coloured ambient light (RGB lights / neon); key light frontal (from the camera side; both sides of the subject about equally bright); lighting ratio about 1.0:1 (0.0 stops); soft light (almost no lit / shadow edge)
- Text track (subtitle/middle): BUTA JAMMER / ISJUSTA / LOUDER RADIO / PARKED ON

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: live action 66%, AI-generated video 18%, 3D render 6% (deterministic)
- Material: the user's real material: live footage
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=2.61, 98 colours, 0% flat blocks
  - Temporal noise 1.80, 16% of pixels unchanged frame to frame: sensor noise is present, consistent with live action

- Remake: Source is live action: reshoot per the shooting plan (shot size / camera setup / lighting); it can also be remade with AI instead; real material the user must supply: live footage (whole frame)

</details>

<details class="ref"><summary>#5 00:08.800–00:10.500 · AI-generated video + code / editor overlays (subtitles)</summary>

![shot_005](shots/shot_005.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium close-up; left of centre; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); cool tone
- Text track (subtitle/middle): AND EVERY / SECONDYOU / TRANSMIT

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: AI-generated video 40%, live action 33%, 3D render 16% (deterministic)
- ⚠️ To confirm: Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Material: AI-generated
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=0.34, 141 colours, 17% flat blocks
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Source is AI-generated: remake it with a video model; which shots share a call and what it is fed (the source clip, keyframes or first / last frames) depend on the chosen model, see the generation units in the remake plan

</details>

<details class="ref"><summary>#6 00:10.500–00:11.167 · live action + code / editor overlays (subtitles); brings in real material (live footage (own footage or a film / drama clip, confirm by looking))</summary>

![shot_006](shots/shot_006.jpg)

**Visible on screen** (check against the frames)
- Camera / lighting: medium close-up; moving camera (gimbal / handheld pan); backlit / background brighter than subject; key light frontal (from the camera side; both sides of the subject about equally bright); lighting ratio about 1.0:1 (0.1 stops); soft light (almost no lit / shadow edge)
- Text track (subtitle/middle): HELPS THE / ENEMY FIND

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: live action 56%, AI-generated video 22%, 3D render 11% (deterministic)
- Material: the user's real material (own footage or a film / drama clip, confirm by looking): live footage (own footage or a film / drama clip, confirm by looking)
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=1.35, 100 colours, 11% flat blocks
  - Temporal noise 1.15, 29% of pixels unchanged frame to frame: sensor noise is present, consistent with live action

- Remake: Source is live action: reshoot per the shooting plan (shot size / camera setup / lighting); it can also be remade with AI instead; real material the user must supply: live footage (own footage or a film / drama clip, confirm by looking) (whole frame)

</details>

<details class="ref"><summary>#7 00:11.167–00:11.300 · live action + code / editor overlays (text labels); brings in real material (live footage)</summary>

![shot_007](shots/shot_007.jpg)

**Visible on screen** (check against the frames)
- Camera / lighting: medium close-up; moving camera (gimbal / handheld pan); soft frontal light (flat light); key light frontal (from the camera side; both sides of the subject about equally bright); lighting ratio about 1.2:1 (0.3 stops); soft light (almost no lit / shadow edge)
- Text track (text/middle): ENEMY FIND

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: live action 68%, AI-generated video 20%, 3D render 3% (deterministic)
- Material: the user's real material: live footage
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=6.66, 124 colours, 2% flat blocks
  - Temporal noise 1.40, 26% of pixels unchanged frame to frame: sensor noise is present, consistent with live action

- Remake: Source is live action: reshoot per the shooting plan (shot size / camera setup / lighting); it can also be remade with AI instead; real material the user must supply: live footage (whole frame)

</details>

<details class="ref"><summary>#8 00:11.300–00:21.567 · live action + code / editor overlays (subtitles, title, animated sticker / GIF); brings in real material (live footage)</summary>

![shot_008](shots/shot_008.jpg)

**Visible on screen** (check against the frames)
- Camera / lighting: medium close-up; moving camera (gimbal / handheld pan); soft frontal light (flat light); key light frontal (from the camera side; both sides of the subject about equally bright); lighting ratio about 1.2:1 (0.2 stops); soft light (almost no lit / shadow edge)
- Text track (subtitle/middle): ENEMY FIND / YOU / YOU SEE / A SQUAD NEVER
- Text track (subtitle/middle): 2 HANDS / 2HANDS
- Text track (subtitle/middle): 4RUNNER / 3FLARE / 3.FLARE
- Text track (subtitle/middle): 4RUNNER / 4 RUNNER / UNNER

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: live action 69%, AI-generated video 19%, 3D render 3% (deterministic)
- Material: the user's real material: live footage
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=4.31, 117 colours, 0% flat blocks
  - Temporal noise 2.08, 8% of pixels unchanged frame to frame: sensor noise is present, consistent with live action

- Remake: Source is live action: reshoot per the shooting plan (shot size / camera setup / lighting); it can also be remade with AI instead; real material the user must supply: live footage (whole frame)

</details>

<details class="ref"><summary>#9 00:21.567–00:23.400 · live action + code / editor overlays (text labels, subtitles, title, animated sticker / GIF); brings in real material (live footage (own footage or a film / drama clip, confirm by looking))</summary>

![shot_009](shots/shot_009.jpg)

**Visible on screen** (check against the frames)
- Camera / lighting: medium close-up; moving camera (gimbal / handheld pan); backlit / background brighter than subject; key light frame left, three-quarter front; lighting ratio about 1.4:1 (0.5 stops); soft light (wide lit-to-shadow ramp)
- Text track (text/middle): 2 HANDS
- Text track (subtitle/middle): WATCH THE / LEADER'S ARM / AND HIS
- Text track (title/top): 2 hANDS

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: live action 52%, AI-generated video 23%, 3D render 14% (deterministic)
- Material: the user's real material (own footage or a film / drama clip, confirm by looking): live footage (own footage or a film / drama clip, confirm by looking)
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=1.43, 119 colours, 16% flat blocks
  - Temporal noise 0.98, 35% of pixels unchanged frame to frame: sensor noise is present, consistent with live action

- Remake: Source is live action: reshoot per the shooting plan (shot size / camera setup / lighting); it can also be remade with AI instead; real material the user must supply: live footage (own footage or a film / drama clip, confirm by looking) (whole frame)

</details>

<details class="ref"><summary>#10 00:23.400–00:26.900 · live action + code / editor overlays (subtitles, animated sticker / GIF); brings in real material (live footage)</summary>

![shot_010](shots/shot_010.jpg)

**Visible on screen** (check against the frames)
- Camera / lighting: medium close-up; moving camera (gimbal / handheld pan); soft frontal light (flat light); key light frontal (from the camera side; both sides of the subject about equally bright); lighting ratio about 1.1:1 (0.1 stops); soft light (almost no lit / shadow edge)
- Text track (subtitle/middle): SIGNAL WOULD / PASSFROMS / SOLDIER TOS / SOLDIER TO

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: live action 70%, AI-generated video 19%, 3D render 2% (deterministic)
- Material: the user's real material: live footage
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=5.99, 168 colours, 1% flat blocks
  - Temporal noise 1.79, 14% of pixels unchanged frame to frame: sensor noise is present, consistent with live action

- Remake: Source is live action: reshoot per the shooting plan (shot size / camera setup / lighting); it can also be remade with AI instead; real material the user must supply: live footage (whole frame)

</details>

<details class="ref"><summary>#11 00:26.900–00:30.267 · live action + code / editor overlays (subtitles); brings in real material (live footage)</summary>

![shot_011](shots/shot_011.jpg)

**Visible on screen** (check against the frames)
- Camera / lighting: medium close-up; moving camera (gimbal / handheld pan); backlit / background brighter than subject; key light frontal (from the camera side; both sides of the subject about equally bright); lighting ratio about 1.0:1 (0.0 stops); soft light (almost no lit / shadow edge)
- Text track (subtitle/middle): AND WHEN THE / MACHINE GUN / ON THEFAR / HILLHAD TO

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: live action 66%, AI-generated video 22%, 3D render 3% (deterministic)
- Material: the user's real material: live footage
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=1.90, 128 colours, 3% flat blocks
  - Temporal noise 1.13, 31% of pixels unchanged frame to frame: sensor noise is present, consistent with live action

- Remake: Source is live action: reshoot per the shooting plan (shot size / camera setup / lighting); it can also be remade with AI instead; real material the user must supply: live footage (whole frame)

</details>

<details class="ref"><summary>#12 00:30.267–00:31.500 · 3D render + code / editor overlays (text labels, title)</summary>

![shot_012](shots/shot_012.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; centred; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (wide lit-to-shadow ramp); cool tone
- Text track (text/middle): ONE GREEN
- Text track (text/middle): 3 FLARE
- Text track (title/top): 3 FLARE

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: 3D render 55%, AI-generated video 14%, code / template render 13% (deterministic)
- Material: rendered by the creator
- Basis (tool measurements, not necessarily visible to the eye):
  - Rendered texture: 24% flat colour blocks, 95% of pixels use only 64 colours, 38% axis-aligned edges
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: 3D render: a video model gives an approximation (see the generation units); for precise multiple angles, model in 3D and render in Blender

</details>

<details class="ref"><summary>#13 00:31.500–00:33.000 · live action + code / editor overlays (subtitles); brings in real material (live footage)</summary>

![shot_013](shots/shot_013.jpg)

**Visible on screen** (check against the frames)
- Camera / lighting: medium close-up; moving camera (gimbal / handheld pan); backlit / background brighter than subject; key light frontal (from the camera side; both sides of the subject about equally bright); lighting ratio about 1.1:1 (0.2 stops); soft light (almost no lit / shadow edge)
- Text track (subtitle/middle): FLAREWOULD / SAY IT / FOR ANYTHING

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: live action 68%, AI-generated video 20%, 3D render 3% (deterministic)
- Material: the user's real material: live footage
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=2.01, 170 colours, 4% flat blocks
  - Temporal noise 1.43, 21% of pixels unchanged frame to frame: sensor noise is present, consistent with live action

- Remake: Source is live action: reshoot per the shooting plan (shot size / camera setup / lighting); it can also be remade with AI instead; real material the user must supply: live footage (whole frame)

</details>

<details class="ref"><summary>#14 00:33.000–00:36.467 · live action + code / editor overlays (subtitles, text labels, title); brings in real material (live footage)</summary>

![shot_014](shots/shot_014.jpg)

**Visible on screen** (check against the frames)
- Camera / lighting: medium close-up; moving camera (gimbal / handheld pan); soft frontal light (flat light); key light frontal (from the camera side; both sides of the subject about equally bright); lighting ratio about 1.0:1 (0.0 stops); soft light (almost no lit / shadow edge)
- Text track (subtitle/middle): FOR ANYTHING / LONGER THAN A / SIGNAL / ARUNNER
- Text track (text/middle): 4RUNNER
- Text track (title/top): @armyanimated / 4 RUNNER

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: live action 68%, AI-generated video 19%, 3D render 4% (deterministic)
- Material: the user's real material: live footage
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=4.09, 109 colours, 0% flat blocks
  - Temporal noise 1.81, 6% of pixels unchanged frame to frame: sensor noise is present, consistent with live action

- Remake: Source is live action: reshoot per the shooting plan (shot size / camera setup / lighting); it can also be remade with AI instead; real material the user must supply: live footage (whole frame)

</details>

<details class="ref"><summary>#15 00:36.467–00:39.267 · live action + code / editor overlays (subtitles, text labels, title); brings in real material (live footage)</summary>

![shot_015](shots/shot_015.jpg)

**Visible on screen** (check against the frames)
- Camera / lighting: medium shot; moving camera (gimbal / handheld pan); backlit / background brighter than subject; key light frontal (from the camera side; both sides of the subject about equally bright); lighting ratio about 1.1:1 (0.2 stops); soft light (almost no lit / shadow edge)
- Text track (subtitle/middle): THE WAY / ARMIESDID / 100 YEARS AGO / ANDIF
- Text track (text/middle): 100 YEARS
- Text track (title/top): 100 YEARS

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: live action 64%, AI-generated video 23%, 3D render 4% (deterministic)
- Material: the user's real material: live footage
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=2.10, 160 colours, 6% flat blocks
  - Temporal noise 1.05, 34% of pixels unchanged frame to frame: sensor noise is present, consistent with live action

- Remake: Source is live action: reshoot per the shooting plan (shot size / camera setup / lighting); it can also be remade with AI instead; real material the user must supply: live footage (whole frame)

</details>

<details class="ref"><summary>#16 00:39.267–00:43.500 · live action + code / editor overlays (subtitles); brings in real material (live footage)</summary>

![shot_016](shots/shot_016.jpg)

**Visible on screen** (check against the frames)
- Camera / lighting: medium close-up; moving camera (gimbal / handheld pan); soft frontal light (flat light); key light frontal (from the camera side; both sides of the subject about equally bright); lighting ratio about 1.0:1 (0.1 stops); soft light (almost no lit / shadow edge)
- Text on objects in the scene (not subtitles): @armyanimated, @armyarimated
- Text track (subtitle/middle): @armyanimated / @armyarimated
- Text track (subtitle/middle): NOTHING GOT / ALL / EVERY SOLDIER / ALREADY KNEW
- Text track (subtitle/middle): The GOAL / ThE GOAL

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: live action 66%, AI-generated video 22%, 3D render 3% (deterministic)
- Material: the user's real material: live footage
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=2.29, 151 colours, 3% flat blocks
  - Temporal noise 1.08, 26% of pixels unchanged frame to frame: sensor noise is present, consistent with live action

- Remake: Source is live action: reshoot per the shooting plan (shot size / camera setup / lighting); it can also be remade with AI instead; real material the user must supply: live footage (whole frame)

</details>

<details class="ref"><summary>#17 00:43.500–00:45.767 · AI-generated video + code / editor overlays (subtitles)</summary>

![shot_017](shots/shot_017.jpg)

**Visible on screen** (check against the frames)
- Framing / light: medium shot; centred; camera push-in; key light frontal (from the camera side; both sides of the subject about equally bright); soft light (almost no lit / shadow edge); cool tone
- Text track (subtitle/middle): MEANING THE / JAMMER KILLED / THE RADIOS

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: AI-generated video 42%, live action 35%, 3D render 12% (deterministic)
- ⚠️ To confirm: Live action / stop motion or AI, to confirm: no AIGC label; 24fps-source marks appear in AI video, stop motion and cinema-camera footage alike
- Material: AI-generated
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=0.19, 121 colours, 13% flat blocks
  - Platform transcode (YouTube) has compressed the sensor noise away: noise cues no longer apply, live action vs AI rests on frame rate and picture content

- Remake: Source is AI-generated: remake it with a video model; which shots share a call and what it is fed (the source clip, keyframes or first / last frames) depend on the chosen model, see the generation units in the remake plan

</details>

<details class="ref"><summary>#18 00:45.767–00:48.300 · live action + code / editor overlays (subtitles, styled text); brings in real material (live footage (own footage or a film / drama clip, confirm by looking))</summary>

![shot_018](shots/shot_018.jpg)

**Visible on screen** (check against the frames)
- Camera / lighting: medium close-up; moving camera (gimbal / handheld pan); soft frontal light (flat light); key light frontal (from the camera side; both sides of the subject about equally bright); lighting ratio about 1.1:1 (0.1 stops); soft light (almost no lit / shadow edge)
- Text track (text/middle): @armyanimated
- Text track (subtitle/middle): ATTACK / ARRIVED / ANYWAY
- Text track (subtitle/middle): R / MR

**How it was made, as inferred by the tools** (inferred, not seen)
- Inference: live action 59%, AI-generated video 28%, 3D render 4% (deterministic)
- Material: the user's real material (own footage or a film / drama clip, confirm by looking): live footage (own footage or a film / drama clip, confirm by looking)
- Basis (tool measurements, not necessarily visible to the eye):
  - Photographic texture: noise σ=1.40, 128 colours, 5% flat blocks
  - Temporal noise 0.92, 35% of pixels unchanged frame to frame: sensor noise is present, consistent with live action

- Remake: Source is live action: reshoot per the shooting plan (shot size / camera setup / lighting); it can also be remade with AI instead; real material the user must supply: live footage (own footage or a film / drama clip, confirm by looking) (whole frame)

</details>

### Metadata clues

- Encoder: `Lavf60.16.101`
- platform: YouTube

### Notes

- Deterministic forensics is reliable on motion, whole-frame pan/zoom, rendered texture and 24→30 fps conversion; telling live action from AI from 3D needs image reading (a VLM or an AI assistant's review), and a look at the frames yourself.
- Platform transcoding usually strips metadata; missing metadata proves nothing.
- The full data is in `breakdown.json`; the package for models starts at `VIDEO.md`.

---

Made with [REA-VIDEO](https://github.com/JuneYaooo/rea-video) · https://github.com/JuneYaooo/rea-video
