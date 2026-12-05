# WORK LOG — 011-why-you-clear-a-corner

Chronological, with the commands actually run. Exit codes are what the shell returned; the
clock is the mtime of the file each step wrote (all times 2026-12-04, local).

---

## 0. Rebuild the studio (no film yet)

```
$ cd /workspace/.agents/skills/tactical-explainer
$ cat SCRAP_AND_REBUILD.md                     # read first, as instructed
```

Archive, don't delete:

```
$ mkdir -p archive/engine-v1/{template/src,scripts,docs}
$ git mv …                                     # not a repo → plain mv, listed below
archive/engine-v1/template/src/arena.ts
archive/engine-v1/template/src/shots.ts
archive/engine-v1/template/src/camera.ts
archive/engine-v1/template/src/variant.ts
archive/engine-v1/template/src/episode.ts
archive/engine-v1/scripts/apply_episode.py
archive/engine-v1/scripts/preflight.py
archive/engine-v1/scripts/new_episode.py       # variant rotation archived with it
archive/engine-v1/docs/SPEC_TEMPLATE.md
archive/engine-v1/docs/FAST_PATH_TEMPLATE.md
$ cp template/media/{blue-soldier.glb,rifle.glb,shot.wav} archive/engine-v1/template/media/
$ rm -rf scripts/__pycache__ template           # ← first failure below
```

```
rmdir: failed to remove 'template/scripts': Directory not empty      (a __pycache__)
```
Fixed by `rm -rf scripts/__pycache__ template`. 007 and 008 were not touched: the md5s of the
three assets under `archive/engine-v1/template/media/` match `films/007-tactical-explainer/media/`
(`72422ce8…`, `ca8f1bba…`, `a5dd8fef…`).

Then written, no film content in any of them:

- `STYLE_CARD.md` — §1 fixed vocabulary (palette hexes, arena grammar, 10–16 % actor read,
  one continuous high three-quarter move at 44–47° vFOV, caption treatment, audio, delivery),
  §2 explicit free list (set layout, crate arrangement, actor count, blocking, beats 4–8, beat
  lengths, camera path/height, music, effects, word count, caption segmentation).
- `START_PROMPT.md` — creative brief. Names no room, route, beat count, camera path or word count.
- `scripts/verify.py`, `scripts/still_gates.py`, `scripts/numeric_check.py`,
  `scripts/novelty.py`, `scripts/build_audio.py`.
- `archive/reference/007-structure.json`, `archive/reference/009-structure.json` — hand-built
  structure records so the novelty gate can be run against the old films without reading source.
- `kit/` — `pose.ts`, `vec.ts`, `media/` (3 assets, md5s identical), `components.example.tsx`,
  `README.md`. Created at the end, because `START_PROMPT.md` pointed at it and it did not exist.

### novelty.py — the bug, and the fix

Old gate compared pixels with RMSE and scored the *identical* 008-vs-007 pair at 0.18 and passed
it. New gate loads each film's `structure` (walls / crates / cameraKeys / blocking), builds a union
bounding box, a 48×48 occupancy grid for walls and for cover, samples 17 points along each camera
key list and 33 points along each actor path, and compares:

| row | metric | fail above |
|---|---|---|
| wall footprint | IoU | 0.55 |
| cover footprint | IoU | 0.55 |
| camera keys | mean nearest-key distance × 0.5 look distance / scene scale | pass below 0.10 |
| blocking | mean nearest-point distance on actor paths / scene scale | pass below 0.12 |

First run reported `011 vs 009: wall IoU 1.00 — TOO SIMILAR`. That was a self-inflicted bug: the
helper `iou()` returned `1 - inter/union` and the row printer then read it as similarity. Replaced
with `overlap()` returning `inter/union` and reworked the rows loop. After the fix:

```
$ N=/workspace/.agents/skills/tactical-explainer/scripts/novelty.py
$ R=/workspace/.agents/skills/tactical-explainer/archive/reference
$ python3 $N . --vs $R/009-structure.json
  wall footprint 0.00 · cover footprint 0.03 · camera 0.419 · blocking 0.200   PASS  (exit 0)
$ python3 $N . --vs $R/007-structure.json
  wall footprint 0.00 · cover footprint 0.04 · camera 0.419 · blocking 0.150   PASS  (exit 0)
```

Sanity check on the pair the gate was built to catch — 007 against 009 — still fails
`wall footprint 1.00`, `camera keys 0.000`, so the gate is not passing everything.

---

## 1. Plan the film

Watched 007 and 009 **as delivered frames only** (`ffmpeg -ss 3/10/17/25/31/36 … final.mp4` into
`/tmp`), never their source, and sorted every property into style vs choice. Then wrote the plan
for this topic before any code:

- **Lesson.** A corner hides a slice of the room — an angular sector that closes as you hug the
  wall. Hugging minimises your exposure *to the near wall* and maximises it *to the far side*.
  Standing off rotates that sector so the far side opens before you commit.
- **Place.** A walled yard with an L-shaped dark corner wall standing free in it, a plinth, an
  east crate stack, sandbags east, two crates west. One blue grid plane at the back — the side
  grid wall is switched off so the yard reads as open sky-lit ground, not a box.
- **Blocking.** Blue hugs the corner at arm's length (this is the mistake being taught), backs
  off, then swings wide. Red is static behind the corner and never moves — the whole lesson is
  about what blue can see from where, so the target must not help.
- **Structure.** 7 uneven beats (5.2 / 6.5 / 5.7 / 5.2 / 6.2 / 5.6 / 4.6 s), 39.0 s total.
- **Camera.** 8 keys, one continuous crane from high-right down and in toward the corner; 45.5°
  vFOV. No cuts, no shake.

Files authored from scratch: `scene.json` (data), `sync_scene.py`, `src/set.ts`, `src/scene.tsx`,
`src/film.ts`, `edit.tsx`, `film.json`. Copied craft only: `src/pose.ts`, `src/vec.ts`,
`media/*` from `kit/`.

---

## 2. Build the audio

```
$ python3 scripts/build_audio.py .             # first run: SyntaxError, see below
$ python3 scripts/build_audio.py .
```

```
  File "scripts/build_audio.py", line 118
SyntaxError: closing parenthesis ')' does not match opening parenthesis '['
```
Cause: a stray `}` inside an f-string conversion —
`f"[{float(b['start']):.3f}, {float(b['end']):.3f}"` had been written as
`f"[{float(b['start']:.3f}, …}"`. Fixed both fields to `float(b[...]):.3f`; `ast.parse` → ok.

Second run, 7 lines, 16:29:40 → 16:30:11 (31 s total; TTS + ASR per line ≈ 4 s each):

```
raw_1 .. raw_7.wav   written 16:29:40 .. 16:30:06
asr_1 .. asr_7.json  ratio ≥ 0.92 on all seven
master.wav           7,488,078 B = 39.000 s @ 48 kHz stereo 16-bit   (asserted == film duration)
timing.ts            FPS 30, TOTAL_FRAMES 1170
```

Loudness `-14.0 LUFS`, true peak `-1.5 dBTP`, pink-noise room tone at 0.0005 so `raea check` does
not call the gaps a dropout. Speech windows came back as 0.22–4.70, 5.42–10.14, 11.92–15.04,
17.62–20.98, 22.82–25.94, 29.02–32.46, 34.62–37.34 — each inside its own beat.

---

## 3. Render — five refusals, in order

```
$ /workspace/tools/raea-dist/raea/bin/raea render edit.tsx -o frames
```

1. **Bundle refused.**
   `REFUSED couldn't bundle edit.tsx: Could not resolve './scene.json' in src/set.ts | src/film.ts`.
   `import … with { type: "json" }` did not help — raea's bundler does not resolve JSON at all.
   Fixed by `sync_scene.py`, which writes `src/sceneData.ts`
   (`export const SCENE = … as const;`) from `scene.json`; both `set.ts` and `film.ts` import that.
   One source, two readers: the gate reads `scene.json`, the composition reads `sceneData.ts`.
2. **clips + zfight at frame 78.**
   `error clips frame 78 corner-b, corner-a: 0:02.6 corner-b passes 0.16 m into corner-a`
   `error zfight frame 78 corner-a and corner-b have faces in one plane (289.0 cm² shared)`.
   The two halves of the L-wall met at a face. Moved `corner-b` to centre `[0.885, 0.77425,
   -3.645]`, half `[0.185, 0.77425, 1.845]` so it only *meets* `corner-a`, and gave `Solid`
   `allowOverlap={spec.kind === "corner"}` so raea knows the join is intended. Caps only on
   `kind === "wall"` (killed a 196.2 cm² cap zfight).
3. **air warning.** `warn air frame 78 beam: beam is in the air, 1152.0 mm above ground`.
   `floating` added to the Beam `Mesh3d`. (It is a line of sight, not a prop.)
4. **type-over-part.** `error type-over-part frame 610: 'take a step back' covers 'sandbags-near'
   (27 %)`, same at frame 800 for 'you get there' (22 %). The caption is sacred, the prop is not:
   removed `sandbags-near`, and later `crate-near-left`, rather than moving the caption.
5. **frame-pure.** The expensive one.
   `error frame-pure frame 1169: 158 pixels (x 344-382, y 422-465) differ from the frame rendered alone`
   `error frame-pure frame 900: 474 pixels`.
   Reduced to a 90-frame `dbg.tsx` with one soldier going STAND → CROUCH → KNEEL:
   `frame-pure frame 89: 5188 pixels (x 220-310, y 581-765) differ`. Tried `key` on `Model`,
   `key` on `Refinish`, and a second physical copy `media/red-soldier.glb` — none fixed it.
   Diagnosis: **raea 0.1.14 freezes a glTF's `nodes` poses after the first frame of a sequence**,
   so an animated leg chain would hold frame 0 in the delivered film and disagree with a
   single-frame render. Decision: author one leg pose (`stand`) for the whole film and keep root
   position + yaw animated. frame-pure then passed with 0 errors. This is the one place where the
   renderer constrained the film; the `legs` field is still in `scene.json` per key so the film
   can be re-timed on a fixed raea without re-blocking.
6. **subject-cut (warn, accepted).** `corner-a, the part the shot shows most, is cut by the frame's
   edge 0:00.00–0:23.05`. Shortened `corner-a` from half 3.3 to 2.435 (centre x −1.365) so it ends
   inside the frame; the warn fell back to frames 0–686 and `raea check` on the mp4 stayed at 0.

Render output: `frames/video_only.mp4` (37,289,858 B) + `render.json` at 17:17.

```
$ ffmpeg -i frames/video_only.mp4 -i audio/master.wav -c:v libx264 -crf 18 -pix_fmt yuv420p \
         -c:a aac -b:a 192k -shortest final.mp4
```

`final.mp4` 38,255,360 B at 17:17.

---

## 4. Gates

```
$ python3 scripts/build_audio.py .              # 0   (regenerates timing from film.json)
$ raea render edit.tsx --at 78,240,330,470,610,800,1100  # 0 → stills/ (renamed frame-NNNN.png)
$ python3 scripts/verify.py .                   # 0   PASS
```

`verify.py` → PASS. Its parts:

| gate | result |
|---|---|
| ffprobe | 1080×1920, 30/1, 39.000000 s, 1170 frames, h264 + aac |
| numeric_check | 1170/1170 decoded, no black, no blank, min mean luma 0.6221 (floor 0.18), no duplicate frames, max frame diff 0.02293 (limit 0.35) |
| still_gates | 7/7 stills pass: no dark, no blank, captions ≥ 12,918 px, blue ≥ 557,173, red ≥ 7,555, orange LOS ≥ 2,084 |
| raea check | **0 findings** — −14.0 LUFS / −1.5 dBTP, no clipping, no dropout, no frozen hold, no flashing, 37/37 text blocks fit, no safe-area hit, reading times ok |
| novelty | 009: 0.00 / 0.03 / 0.419 / 0.200 PASS · 007: 0.00 / 0.04 / 0.419 / 0.150 PASS |

Caption safe area bit twice and both fixes were layout, not content:

```
error safe-area … sits in the app's UI zone at the bottom (keep 420 px clear)   ×29
  BASELINE 1610 → 1400
error safe-area … sits in the app's UI zone at the right (keep 140 px clear)    ×3
  MAX_W 950 → 800
```

Also: `raea render --frames 30` was ignored — `NOT APPLIED --frames 30: the composition says its
durationInFrames is 1170`. And `raea render --at` names its output `frame-00000…frame-0000N`, so
the seven stills were renamed to `frame-0078.png … frame-1100.png` before `still_gates.py` ran.

---

## 5. Look at it

```
$ ffmpeg -ss 12.0 -i final.mp4 -frames:v 1 /tmp/n1.png   ; ffmpeg -ss 30.0 … /tmp/n2.png
$ ffmpeg -ss 12.0 -i ../009-*/final.mp4 -frames:v 1 /tmp/o1.png ; … /tmp/o2.png
$ magick montage /tmp/n1.png /tmp/n2.png /tmp/o1.png /tmp/o2.png \
      -tile 4x1 -geometry 480x853+6+6 -background '#141414' /tmp/side_by_side.png
```

Verdict (recorded, because the bar for "done" includes it): **two different places.** 011 is a
wide open yard — one dark L-corner standing alone in pale ground, a plinth, a single crate stack to
the right, sandbags low; the eye reads horizon and a free-standing wall. 009 is a boxed corner room
packed with tan crates and a long low ridge that crosses the whole frame. Different silhouette,
different cover density, different camera height and different actor position within frame. No set
or blocking change was needed.

Total wall clock: studio rebuild 16:11–16:27, film authored 16:27–17:16, render + mux 17:16–17:17,
stills + gates 17:18–17:19.
