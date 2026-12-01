# demo2d — 2D explainer video pipeline

A self-contained, deterministic 2D explainer build. No 3D, no scene rig, no GPU.
Every frame is drawn on a canvas from a time value, screenshotted, then encoded.

## Output

`out/gps-explainer.mp4` — 1080x1920, 30 fps, 77.4 s, ~8.3 MB, H.264 + AAC 48 kHz.

Topic: how GPS finds you (31 satellites, signal delay, trilateration, the 4th
satellite as a clock, relativity drift).

## Files

| file | role |
|---|---|
| `script.json` | narration per scene + layout name + layout data (titles, chips, numbers) |
| `vo.py` | kokoro voice: one clip per scene, `timeline.json`, `vo/all.wav` |
| `timeline.json` | scene start/dur, derived from the real audio length (generated) |
| `render.js` | the whole visual system: background, chrome, 8 layouts, grain, vignette |
| `scene.html` | canvas page, loads `render.js` |
| `shoot.mjs` | puppeteer frame grabber: `window.__shoot(t)` then screenshot |
| `bed.py` | ambient music bed + voice/music mix, loudness-safe |
| `frames/` | 2322 JPEG frames (generated) |
| `out/` | final mp4 |

## Rebuild

```bash
cd /workspace
python3 -m http.server 8123 --bind 127.0.0.1 &

/workspace/venv/bin/python demo2d/vo.py      # audio first: the voice sets the clock
/workspace/venv/bin/python demo2d/bed.py     # bed + mix
IMG=jpg node demo2d/shoot.mjs \
  "http://127.0.0.1:8123/demo2d/scene.html" \
  /workspace/demo2d/frames 2322 30 0 1080 1920

cd demo2d
ffmpeg -y -framerate 30 -i frames/f_%05d.jpg -i vo/mix.wav \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -profile:v high \
  -movflags +faststart -c:a aac -b:a 192k -shortest out/gps-explainer.mp4
```

Frame count = `timeline.json.total * 30`.

## Measured cost

- draw + screenshot: 68–100 ms per frame at 1080x1920 (JPEG). PNG is ~300–450 ms.
- 2322 frames: ~2.6 min.
- x264 slow, crf 18: ~50 s.
- voice: 8 clips, ~35 s.
- Full build after the script is fixed: **under 5 minutes**.

## Layouts

`title`, `orbit`, `signal`, `formula`, `geometry`, `unknowns`, `drift`, `outro`.

Each layout is a function `sN(u, dur, data)` in `render.js`, where `u` is local
seconds. All motion is a function of `u`, so any frame can be rendered alone.
Layout data comes from `script.json` under the same scene id.

## Design rules used here

- One idea per scene, one dominant type size, one accent colour per idea.
- Entrance motion only: 0.45–0.7 s ease-out rise, 40–90 px.
- Reveal order follows the narration clause, not a fixed timer.
- Persistent chrome: section ticker, step kicker, scene index, progress bar.
- Film grain at 30 % overlay + radial vignette on every frame. This hides JPEG
  banding and unifies the look.
- Numbers are set in a mono face, statements in Inter Display 800–900.

## New topic

1. Rewrite `script.json`: 8 scenes, text plus layout data.
2. Run `vo.py` to get real durations.
3. Render. No code change if the layouts fit.

Word budget: about 200 words for 75 s. Kokoro speaks at ~160 words per minute.
