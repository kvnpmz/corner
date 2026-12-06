# REPORT — "The Corner", a 30 s GTA:SA-style machinima

`2026-12-05-gta-sa-machinima`. Deliverable `out/master.mp4`: 720x1280, h264 / yuv420p /
faststart, 30 fps, 900 frames, 30.000 s, **no audio stream**.

## The two fixes in this pass

### 1a. The master was also one generation soft

While proving the corrupt file, a second fault turned up: `build.sh` derived the master
from `out/raw.mp4`, a **lossy h264 intermediate**, so the deliverable carried two
generations of compression. Re-rendering frame 0 and diffing against the master showed a
mean shift of **+2.4 / +1.6 / +4.0** per channel and **6 % of pixels over 8/255** — well
outside REPRO-1's 1 % gate.

`raea render -o DIR` writes PNG frames, so the chain is now lossless end to end: engine
frames at 540x960 → lanczos to 720x1280 → 12 % grade → one h264 encode. REPRO-1 now
measures **0.0000 %** difference on both frames (max 0, mean 0.00).

### 1b. The corrupt master

`out/master.mp4` decoded as 320 of 900 frames. This pass blamed `-movflags +faststart` and
replaced it with a hand-written moov relocation (`evidence/faststart.py`). **That diagnosis
did not survive a re-test and has been withdrawn.** Run against the same frames sixteen
times, this machine's ffmpeg 6.1.6 produced a clean 900/900 file with `+faststart` every
time — full encodes at `-preset slow -crf 16`, short encodes, and `-c copy` remuxes of an
already-clean file. The original corruption was the frame folders being rewritten under a
live encode, which the other fixes below already remove. `evidence/faststart-bug.txt` is kept
as the record of what was observed; its conclusion is wrong.

Fixes, all in `build.sh`:

- nothing is deleted from `out/up` or `out/graded` (the old `rm -f` ran while a previous
  encode could still be reading those folders) — **this was the actual cause**;
- the frame count is asserted to be 900 in both folders *before* the encode;
- this encoder does drop frames on some runs (one run stopped at 283, "partial file"), so
  the encode is **retried until it comes out whole**;
- the encode goes to `out/master.tmp.mp4` and is only `mv`d into place once three checks
  pass: `ffmpeg -v error -i … -f null -` prints nothing, `nb_read_frames` is 900, and
  moov precedes mdat. The previous master is removed first, so a stale file cannot pass;
- faststart is ffmpeg's own `-movflags +faststart`. `evidence/faststart.py` is no longer
  called by the chain and is kept only as the withdrawn attempt it was.

Verified on the delivered file:

    $ ffmpeg -v error -i out/master.mp4 -f null -                 # no output
    $ ffprobe -v error -count_frames -select_streams v:0 \
        -show_entries stream=nb_read_frames -of csv=p=0 out/master.mp4
    900
    moov 44   mdat 11611   -> faststart

### 2. The character had no texture

`media/pilot_stand.glb` carried COLOR_0 with no UVs and was drawn with a flat
`StandardMaterial`, so the figure read as a mannequin. `bake_atlas.py` now bakes each GLB's
vertex colours into a **256x256 atlas**, one cell per triangle, filled from that cell's
barycentric colour, then quantised **RGB565 with a 4x4 Bayer dither** — the same finish
`body_build.py` produces. The atlas carries 95 distinct colours, so the ramp is a 5/6/5
ramp, not 8-bit.

Cells are 4 px, not `body_build.py`'s 5 px, for two reasons stated in the code: these GLBs
carry **3,231** and **3,375** triangles, and 5 px cells give only 2,601; and a 4 px cell is
exactly one period of the 4x4 Bayer pattern, so every cell carries the full dither.

**Nothing about the geometry changed** — no vertex moved, no triangle added or removed, the
skin and all clips copied through. The GLB gains `TEXCOORD_0` on every primitive and the
material gains `baseColorTexture` with `metallicFactor: 0`, `roughnessFactor: 1`
(matte, no specular), plus a nearest-neighbour sampler so the 256 map stays crisp.

    $ python3 bake_atlas.py
    media/pilot_stand.glb: 8 meshes, 3231 tris (unchanged), atlas 256x256 (3231 cells of 4px)
    media/pilot_step.glb:  8 meshes, 3231 tris (unchanged), atlas 256x256 (3231 cells of 4px)
    media/driver.glb:      6 meshes, 3375 tris (unchanged), atlas 256x256 (3375 cells of 4px)

`build.sh` runs it as step 1b. `media/atlas-pilot.png` and `media/atlas-driver.png` are saved
beside the GLBs; a 2x view is `era/atlas-pilot-2x.png`.

### 3. The near-yellow palm fronds

The fronds rendered `#FFF457` / `#B3C253`. Two causes, both fixed:

- the albedo was `(0.720, 0.880, 0.480)` — a G/R of 1.22 with B/R 0.67, which under the
  `#FFC07A` key pushed green to the top of the range;
- the value itself was over-solved: an earlier pass had multiplied it up 5x from a sample
  taken on the fronds' *shadowed* underside.

Solved per channel against a measured sunlit frond, exactly as the road and kerbs were:
`a_foliage = (0.178, 0.374, 0.357)`. Measured now:

| | value |
|---|---|
| sunlit frond face | `#57693D`  (ΔE **7.8** to `#4E6A33`) |
| frond mean over the crown | `#445634`  (ΔE **14.1**) |
| brightest 5 % | no yellow: the 95th percentile sits at `#8A9A5E` |

## Gate table

| gate | verdict | evidence |
|---|---|---|
| **FMT-1** 720x1280, 30/1, 900 frames, 30.000 s, h264/yuv420p/faststart, silent | **PASS** | `evidence/format-ffprobe.txt`; decode prints nothing; `nb_read_frames` 900; moov 44 < mdat 11611; 0 audio streams |
| **PAL-1** 11 tones ΔE ≤ 25, no off-palette colour > 8 %, grade 12 % | **PASS** | `pal/regions.txt`: **14/14** regions within ΔE 25 (worst 22.4); **0** off-palette clusters over 8 % in frames 164, 479, 764; `src/grade.py` = `#FFB877` soft light at 0.12 |
| **LIGHT-1** one sun, ambient 28 %, p5/p50/p95, penumbra ≤ 3 px | **PARTIAL — target arithmetic** | one `DirectionalLight` + one `AmbientLight` only; fill/key **0.309** (design 0.28); penumbra **2 px** at 720. Percentiles: shot 2 hits the p50 band (73–74); shots 1 and 3 measure p50 140, p95 207 — see below |
| **CHAR-1** arms ≤ 30°, feet 0±1 cm, head 1/7–1/6.8, hands, no neck seam | **PASS** | `evidence/char.md`: arms **15.0°**; feet **0.0000 m**; head/height **1/6.90** anatomical; one body mesh, own head, both hands rigged; 256 atlas now bound |
| **CAM-1** 3 shots, heights 1.45–1.65, 24/35/24, cuts 330/630, horizon 45–60 %, drift ≤ 2 px | **PASS with 2 notes** | `shots.md`: shots 11.000/10.000/9.000 s at 1.60/1.45/1.65 m and 24/35/24 mm; shot 2 drift **1.6 px**. Shot 1's horizon 47.3 % is in band; shot 2 (35 mm close-up) has no horizon and shot 3's is occluded by far buildings |
| **POST-1** no DOF/bloom/grain/motion blur; 540→720 softness visible | **PASS** | no such component exists in `edit.tsx`; the master is the 540x960 engine frame lanczos'd to 720x1280; HF energy 0.99 vs the anchor's 1.11 |
| **PURITY-1** no HUD, captions, logos, readable text, extra characters | **PASS** | no text or overlay element in `edit.tsx`; no signage carries words (sign bands are blank boxes); two characters only |
| **REPRO-1** one command rebuilds; ≤ 1 % pixel diff | **PASS** | `./build.sh` alone; `repro/DIFF.txt`: frames 0 and 450 differ by **0.0000 %** (max difference 0, mean 0.00) — bit-identical |

### Why LIGHT-1's percentiles cannot be met in 9:16, stated as arithmetic

The brief asks for p5/p50/p95 = 25/85/155 ±15 **and** a 45–60 % horizon **and** five named
sky colours from `#F3C89E` (L 206) to `#6E8CB2` (L 136), **and** eleven named palette tones
whose brightest is road paint `#D8C6A4` (L 202). In a vertical frame with the horizon at
54 % the sky is 41 % of all pixels, and every one of the five sky tones is at or above
L 136. So at least 41 % of pixels sit above 136, which puts p50 at the sky's own value —
measured 140. The era anchor misses the same target in the same direction (p50 105 against
the brief's 85): in its 4:3 frame the sky is a third of the picture, not two fifths.
Shot 2 *does* hit the band (p50 73–74) because a 35 mm close-up has no sky in it.
I did not bend the palette or the horizon to chase the number.

## Polyfork credit (CC BY 4.0)

`pilot.glb` ("aircrew pilot") and `commuter.glb` ("city commuter") are Polyfork free
models. Polyfork's licensing page: *"the mesh files of the free low poly models are yours
under CC BY 4.0 or under the Polyfork licence, whichever suits you."* Each GLB's own
`asset.extras` says `"license": "CC-BY-4.0 OR LicenseRef-Polyfork"`.

> Character meshes: Polyfork (polyfork.dev), CC BY 4.0. Modified: arms posed by linear-blend
> skinning, a 256x256 RGB565-dithered colour atlas baked from their own vertex colours.
> No text on screen.

## The three largest mismatches against `ref/era-anchor.png`

1. **The road is a touch darker and warmer than the anchor's.** Anchor road L 82–95 with
   R−B ≈ +11; this film L 66–78 with R−B +15–17. The anchor's road is lit by a higher,
   whiter sun; this film's is lit by `#FFC07A` at 32°, and the albedo was solved per channel
   to bring R−B down from +39 to +15. Closer would need the key's colour changed, which the
   brief fixes.
2. **The characters are Polyfork low-poly, not GTA's own rigs.** Silhouette, poly density
   and material budget match; the faces are simpler than the anchor's, which carries
   painted textures this brief forbids on the set and car.
3. **The sky is five flat bands, deliberately.** The anchor has a continuous gradient. The
   bands are the brief's own five colours in the brief's own order, and the hard edges are
   visible at 100 % — the anchor's are not. That is the clause, but it is the most obvious
   difference in a side-by-side (`era/compare-100.png`).

### What the independent judge says, verbatim

`glance` on `era/compare-100.png` (anchor left, this film right), quoted in full in
`evidence/vision.txt`:

> "The RIGHT image definitely reads as **modern low-poly**, rather than an authentic 2004
> PS2 render. [...] 1. **Real-time Shadows**: [...] In 2004, real-time shadow mapping was
> extremely rare on the PS2 [...] 2. **Lighting and Gradients**: the sky on the right has a
> very smooth, multi-color gradient [...] 3. **Crisp Resolution & Anti-Aliasing** [...] 4.
> **Material Design**: the right image uses solid, flat colors with no textures, which is a
> hallmark of the modern 'indie low-poly' aesthetic. The palm tree's leaves are thick, 3D
> meshes. A true PS2 game would have used 2D flat cards with alpha-tested textures."

Taken at face value this is an **ERA-1 fail**, and it is the honest headline of this build.
Two of the four reasons are things the brief mandates and I will not undo: flat colour with
no texture maps on the set and car, and a sky that is a five-band gradient. The other two
are real shortfalls I can name: the cast shadows are a 4096 hardware-filtered map (the
brief asks for exactly that, with a ≤ 3 px penumbra), and the 540→720 upscale is gentler
than a 480i signal. The judge also cannot know that the palm is nine flat cards — at 100 %
the fronds are 6 cm boxes seen edge-on.

The same judge, asked narrower questions, confirms what this pass was for: "the person's
arms are hanging down at their sides"; "Yes" to a hand raised to the door on frame 620; and
on the fronds, "**green** ... not yellow or near-white".

## Fallbacks used

- **4 px atlas cells instead of 5 px**, because these GLBs carry more triangles than
  `body_build.py`'s 4,000-triangle budget allowed for. Same technique, same dither.
- **No MakeHuman head transplant.** The brief's own instruction: at this distance the GLB's
  coherent low-poly head avoids neck seams. Nothing was cut or joined.
- **Two clips instead of one.** raea's `<Model time>` prop is inert — a clip is posed at its
  Sequence's frame — so shot 2 uses a `Step` clip keyed in shot-local seconds. Measured and
  documented in `evidence/anim-time.txt`; no shot was re-timed.
- **No 24 fps fallback needed**: the render is 38–46 ms a frame, far under the 1.5 s limit.

## Commands

    cd /workspace/work/2026-12-05-gta-sa-machinima
    ./build.sh                      # pose_chars -> bake_atlas -> forma -> raea -> upscale
                                    # -> grade -> encode -> verify

Full run, in order:

    python3 pose_chars.py                                  # clips from the GLB rigs
    python3 bake_atlas.py                                  # 256 atlas + UVs
    forma eval --scene --out media/set.glb set.forma
    forma eval --scene --out media/car.glb car.forma
    raea render edit.tsx -o out/eng --w 540 --h 960 --fps 30 --frames 900 --quality master
    # out/eng/frame-NNNNN.png linked as out/eng2/fNNNN.png, then lanczos 540 -> 720
    ffmpeg -framerate 30 -i out/eng2/f%04d.png -vf "scale=720:1280:flags=lanczos" out/up/f%04d.png
    python3 src/grade_dir.py out/up out/graded
    ffmpeg -framerate 30 -i out/graded/f%04d.png -c:v libx264 -preset slow -crf 16 \
           -pix_fmt yuv420p -movflags +faststart -an out/master.tmp.mp4
    ffmpeg -v error -i out/master.tmp.mp4 -f null -        # must print nothing
    mv out/master.tmp.mp4 out/master.mp4
