# tank3d — how a tank's dead zone works

A 30 s, 1080×1920, 30 fps 3D explainer. One sentence in, one finished short plus a scorecard out.

The gun can only depress 10°. From a trunnion 2.28 m up that puts the first possible impact at
12.93 m, so a ring of ground inside 13 m can never be hit — and on a 7.8° crest the ring stretches
to 60 m. Every number on screen is computed from those three constants in `render.js` and is checked
against `audit.json` by the gate script.

## Output

| file | what |
|---|---|
| `out/tank-dead-zone.mp4` | the film, 29.964 s, 25.8 MB |
| `out/tank-dead-zone.scorecard.md` | gates, measures, blind-review scores, weakest axes |
| `out/contact.jpg` | contact sheet, 2 fps |

## Files

| file | role |
|---|---|
| `script.json` | 10 shots: set, camera, label, narration, readout rows, hand-split caption cards |
| `make_vo.py` | kokoro voice → one wav per shot → `timeline.json` (real durations, card timings). Re-runs speed until the total hits 30.0 s |
| `timeline.json` | generated: start/dur/SET/cam/label/chunks per shot |
| `render.js` | the whole film: tank, ground, dead-zone ring + cone, 10 camera presets, overlay |
| `index.html` | two canvases, import map for three.js |
| `shoot.mjs` | puppeteer frame grabber, `window.__shoot(t)` then screenshot |
| `audit.mjs` | dumps `audit.json`: caption metrics, contrast measured on the composited frame, object presence, geometry |
| `stills.py` | one still per shot into `stills/` for review |
| `probe.mjs` | render a single time with a camera override (`?t=&cam=&look=&fov=`) |
| `mix.py` | synth bed + ticks on cuts, VO:bed to 10 dB, two-pass loudnorm to −16 LUFS, limiter at −2.2 dBFS |
| `check.py` | the 23 gates; exit 0 only when all pass |

## Rebuild

```bash
cd /workspace
python3 -m http.server 8123 --bind 127.0.0.1 &

/workspace/venv/bin/python tank3d/make_vo.py 30     # audio first: the voice sets the clock
/workspace/venv/bin/python tank3d/mix.py
IMG=jpg node tank3d/shoot.mjs http://127.0.0.1:8123/tank3d/index.html \
  /workspace/tank3d/frames 899 30 0 1080 1920
node tank3d/audit.mjs http://127.0.0.1:8123/tank3d/index.html /workspace/tank3d/audit.json
cd tank3d
ffmpeg -y -framerate 30 -i frames/f_%05d.jpg -i vo/mix.wav \
  -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p -profile:v high \
  -movflags +faststart -c:a aac -b:a 192k -shortest out/tank-dead-zone.mp4
/workspace/venv/bin/python check.py
```

Frame count = round(`timeline.json.total` × 30) — 899 for 29.964 s.

## Measured cost

- frames: 80 ms per frame at 1080×1920 JPEG, 899 frames in 73 s
- x264 slow / crf 19: 40 s
- voice: 10 clips, 3 attempts to land the 30 s target, ~40 s
- mix: 8 s; check: 25 s including the three determinism re-renders

## How the visuals are made

- **Tank** — extruded side profiles for hull and turret, box tracks with twelve road wheels, cupola,
  smoke launchers, thermal sleeve, muzzle brake. Gun is a child group at the trunnion, rotated to
  −10°.
- **Dead zone** — for each azimuth a ray leaves the trunnion at the depression limit and is marched
  against the ground height function; where it lands is a point on the limit loop. Those points
  become the amber tube, the ground fill, the cone shell (truncated 20 % out from the apex so it
  does not veil the turret) and twelve radial rays.
- **Two ground functions** — flat `0`, and a crest `(z − CREST_Z)·tan(7.82°)` for z beyond the
  break. The same code produces a 12.93 m circle and a 59.9 m ellipse; the kink where the ring
  crosses the crest line is real geometry, and the cyan hairline marks that break.
- **Overlay** — chrome, label, 2–3 word cards at 66 %, a two-column readout, a footer strip and
  timcode, grain and vignette. One soft elliptical pool sits under the captions so white type keeps
  ≥ 10:1 contrast over lit ground and over the amber ring.

## Rules this build follows

- Every frame is a pure function of `t`; all randomness is `mulberry32` with a fixed seed, so
  re-rendering any frame gives an identical md5.
- Caption cards are authored in `script.json`, not auto-wrapped: 15 characters is the widest card
  that still renders at the full 112 px (4.27 % cap height) inside the 94 % width limit.
- The voice is generated first and the timeline is measured from the files, never estimated.
- Nothing is reported as done until `check.py` exits 0.
