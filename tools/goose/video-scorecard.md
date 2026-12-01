---
name: one-sentence-video
description: Cold-start a complete short video from a one-sentence brief (~16 words). Fixed defaults, fixed file layout, fixed acceptance gates, and an improve loop. Use when a session starts with only a topic sentence and must end with a finished 9:16 video that passes the scorecard.
when: starting a video from a one-line prompt; judging or improving a render; writing a brief for a worker agent.
---

# One sentence → one video

Input is one sentence, ≤ ~16 words: `"why GPS needs four satellites and a very accurate clock"`.
Output is a finished vertical short plus a scorecard. No interview, no exploration. Derive
everything else from that sentence; ask only if the topic is unsafe or physically impossible.

## Start here — the pipeline already exists

Do not rebuild stages 1–6. On this box they are in `/workspace/vidkit/`:

    read  vidkit/README.md                        the contract, the numbers, what to trust
    read  tank3d/lessons.md  tank3d/dead-ends.md   measured traps; mostly engine, not subject

    vidkit/new.sh <name> 3d|2d                    scaffold: script.json, scene.js, theme.json
    edit  projects/<name>/script.json             narration, caption cards (≤15 chars, 2–3 words),
                                                  and a `shot` block per beat (kind/scale/angle/motion)
    plan  vidkit/engine/plan.py <project>         variety gates + plan.md. Plan beats before geometry:
                                                  ten orbits is one shot, not ten.
    edit  projects/<name>/scene.js                the subject: sets, cameras, presence, facts
    vidkit/engine/build.sh <project> --still      ~30 s: stills + fast gates. Iterate here.
    vidkit/engine/build.sh <project>              ~3 min: frames, encode, all gates (29–32)

The engine owns timing, captions, audio, encoding and every gate below, so only `script.json` and
`scene.js` change per video. If a subject genuinely cannot fit the contract, say so in the report
rather than forking the pipeline. `tank3d/` is the 30 s reference build.

## 0. Defaults (do not re-litigate)

| | |
|---|---|
| length | 30 s (25–35) |
| shots | 10, ~3 s each, never > 4 s without motion |
| sets | 3–4 reusable 3D sets, re-framed across shots |
| format | 1080×1920, 30 fps, h264 + AAC, −16 LUFS |
| script | ~72 words, 2.4 words/s, one idea per shot |
| captions | 2–4 words per card, y ≈ 66 %, white, ~4–6 % cap height, shadow not outline |
| structure | hook ≤ 3 s → premise → mechanism (2–3 beats) → payoff in last 15 % |
| render | headless Chromium, `window.__shoot(t)`, deterministic |

## 1. Pipeline

1. **Beats.** Split the sentence into 6–10 claims. Each becomes one shot with one idea and one image.
2. **VO.** Local TTS, one clip per shot, measure real durations with `ffprobe`. Never estimate.
3. **Timeline.** `timeline.json`: `{duration, fps, shots:[{id, start, dur, set, cam, label, text, chunks:[{w,t0,t1}]}]}`.
   Caption chunks are weighted by characters across each shot's measured duration.
4. **Scene.** One `render.js`, `window.__shoot(t)` sets camera, animates, renders, then draws the overlay
   (chrome, label, captions, grain, vignette). Sets are groups toggled per shot.
5. **Audio.** VO → synth bed → tick on each cut → mix → loudnorm.
6. **Encode.** `ffmpeg -framerate 30 -i frames/f_%05d.jpg -i mix.wav` → mp4.
7. **Score → fix.** Run the gates. Fail ⇒ fix and re-render the affected range only.

## 2. Gates — pass/fail, reject on any miss

duration ±0.3 s · fps/res exactly per defaults · −16 LUFS ±1, TP ≤ −1.5 · A/V within 1 frame ·
caption ≥6 % margin, ≤94 % width, no clipped glyphs · same spec+seed ⇒ identical frames · no
duplicate-frame runs > 2, no black/NaN frames.

## 3. Measures — no model

| Axis | Target |
|---|---|
| caption contrast | ≥ 4.5:1 |
| cap height | 4–6 % of frame |
| reading speed | 2.0–2.8 words/s |
| pacing | 2–4 s/shot, 15–30 cuts/min |
| stillness | ≤ 3.0 s without ≥2 % change |
| empty lower third | ≤ 40 % |
| claim–picture | 100 % of named objects present |
| VO : bed | 8–14 dB |

## 4. Perception — survivors only

Blind reviewer, 1–5 per axis, timestamp + visible evidence below 5: clarity, craft, motion,
claim–picture match, hook, sound. **No composite score** — the average hides the trade-off.

## 5. Selection and mutation

Gates decide eligibility; **pairwise** ("which 4 s clip is clearer, and why") decides the winner,
aggregated to Elo. Champion replaced only on gates + pairwise win. One structural mutation per
generation. 1 in 10 accepted renders gets a human 20 s look. Mutate `style.json` (pacing, framing,
type, light, structure, sound), never the renderer; sweep one axis at a time.

## 6. Briefs and escalation

```
goal / read / do / done when: <a command or visible fact>
```

The orchestrator re-runs the check itself and never trusts a worker's report. The same gate failing
twice escalates the tier (cheap → standard → frontier); no third retry at the same level. Multi-agent
costs ~15× the tokens of one chat, so tier only on jobs big enough to amortize it.

## 7. Memory

`progress.md` (where we are) · `lessons.md` (`caption 76→84 px: +0.8 clarity`) · `dead-ends.md`
(`camera shake on globe: lost 6/6`). Read all three at session start, append at the end. Improvement
is a proposed edit plus human approval, never autonomous rewriting.

## 8. Done means

Gates pass, scorecard is written next to the mp4, and the report lists the three weakest axes with
the one change that would raise each. Do not report "done" on a render whose gates failed.

## 9. Anti-patterns

Reward hacking (metrics up, pairwise down) · mode collapse (diversity quota) · drift (hash spec+seed)
· composite scores · authors grading themselves · trusting a worker's report · copying surface style
while losing pacing and claim–picture discipline.

---
Thresholds calibrated on this box: 80 ms/frame at 1080×1920, ~90 s for a 30 s render, ~2 min with
audio. Briefs, re-check and two-strike escalation consolidated from public agent-harness write-ups;
evidence rule and no-composite-score from public agent-skill collections (MIT). Rest is specific to
this pipeline.
