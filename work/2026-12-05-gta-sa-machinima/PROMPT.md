# ONE-SHOT PROMPT — “The Corner”, a 30 s GTA:SA-style machinima

ROLE
You are a one-shot 3D film builder working in raea + forma on this machine. Build and deliver the film below in one session. Do not ask questions. Read the referenced files before writing code. If a clause is impossible, say which and why in REPORT.md; do not reinterpret it silently.

GOAL
A 30.000 s silent vertical machinima that reads, at 100%, as a 2004 PlayStation 2 open-world game: a man waits at a street corner at golden hour, a car pulls up, he gets in, it drives away. Style, not IP. Everything is code-built or comes from the licensed Polyfork GLBs already on disk. No retail GTA assets, no downloads, no image or video generation.

HOUSE RULES
- Use `execute_javascript` with `async function run()` and `await tools.call("shell", { ... })`. Never call `shell` directly.
- Write files with `write` or `edit`. Never use heredocs, `cat >`, `sed -i`, `grep`, or script writes. Search only with `rg`.
- Never pass `tool_graph`.
- Render with `/workspace/tools/raea-dist/raea/bin/raea`; build hard surfaces with `/workspace/tools/forma/target/release/forma` (read `tools/forma/SKILL.md` first).
- Read raea 3D docs before code: `/workspace/tools/raea-dist/raea/share/raea/skills/raea/3d.md`, then `3d/scene.md`, `3d/lights.md`, `3d/materials.md`, `3d/animation.md`, `3d/shots.md`, `3d/assets.md`, `3d/characters.md`.
- You are running on a text-only model: `read_image` output is NOT visible to you. Use the installed vision toolkit for every visual check:
  `/workspace/tools/agent-vision-toolkit/bin/glance IMAGE -q "QUESTION"` (pass several images to compare them).
  Read `/workspace/tools/agent-vision-toolkit/skills/vision-skills/SKILL.md` first. Quote every answer into `evidence/vision.txt`.
  Never claim you looked at an image unless `glance` produced the observation.
- A claim without a measured file is not a pass.

TIMEBOX — 2 to 3 hours
  0:00–0:15  setup, copy assets, read specs
  0:15–0:45  golden-hour look test: one 540x960 frame, palette solved
  0:45–1:20  characters: load, pose arms down, bake/verify, place
  1:20–1:45  block 3 shots, render 9-frame framing sheet
  1:45–2:20  render 900 frames, upscale, encode
  2:20–2:40  measure, one fix pass, re-render affected shots only
  2:40–3:00  report and repro

STEP 0 — SETUP
    DIR=/workspace/work/2026-12-05-gta-sa-machinima
    mkdir -p "$DIR"/{src,media,out,stills,crop,pal,light,evidence,repro,shots,ref}
    cp /workspace/work/2026-12-05-gta-sa-still/{set.forma,edit.tsx,build.sh} "$DIR"/
    cp -r /workspace/work/2026-12-05-gta-sa-still/src/. "$DIR"/src/
    cp /workspace/work/2026-12-05-gta-sa-still/final.png "$DIR"/ref/era-anchor.png
    cp /workspace/work/2026-12-05-gta-sa-still/{REPORT.md,ERA.md,PAL.md,LIGHT.md} "$DIR"/ref/
    cp /workspace/tmp/char-1205-1548-285908/{pilot.glb,commuter.glb,lib.py,body_build.py} "$DIR"/
    cp /workspace/work/2026-12-05-ps2-style/style-v2.md "$DIR"/ref/
    cp /workspace/tools/raea-dist/raea/share/raea/skills/raea/3d/prompts.md "$DIR"/ref/raea-prompts.md

Verify every source path exists before building. `/workspace/tmp` may be cleaned; the copies are now the sources of truth.

STEP 1 — LOOK
Start from the copied `set.forma` and `src/`. Keep its solved albedos; do not re-pick colours by eye. Change only light, sky, grade and the albedos that miss the gate below.

LIGHT
- One `DirectionalLight`, elevation 14–16°, azimuth 35–40° camera-left-rear, colour #FFC07A, illuminance 7000–7600, 4096 shadow map. Shadows point toward camera-right and away, 18–25 m long.
- One `AmbientLight`, colour #6C7FA0, brightness = 28% of key.
- No second sun, no point lights, no rim light, no ground bounce.

SKY
Five unlit horizontal bands, screen-space like the existing `Sky()`:
#F3C89E horizon → #EFB98D → #D9A08A → #A78FA2 → #6E8CB2 top. No fog.

GRADE
#FFB877 at 12% via `src/grade.py`. Shadows stay neutral-warm; no teal.

PALETTE — measured after grade, each ΔE ≤ 25, no other colour > 8% of frame
asphalt #46423C, pavement #9C8B74, kerb #B3A18A, stucco lit #DFC29B, stucco shade #8C6A4E, foliage #4E6A33, car paint #7C3024, skin #9C6642, shirt #DCD3C1, denim #3F5675, road paint #D8C6A4.

ERA RULES
Flat facets, flat colour, no texture maps on set or car. No DOF, no bloom, no grain, no motion blur, no chromatic aberration, no vignette > 4%. Render the engine frame at 540x960 and Lanczos-upscale to 720x1280; the softness is the era read, not a defect.

STEP 2 — CHARACTERS
Use `pilot.glb` as the waiting man and `commuter.glb` as the driver. Keep each GLB’s own head. Do NOT transplant a MakeHuman head; at this distance the coherent low-poly head is the correct choice and avoids neck seams and skin mismatch.

- Heights: waiting man 1.80 m, driver 1.76 m. Feet on the ground, clearance 0 ± 1 cm.
- Pose the waiting man arms-down: arms ≤ 30° from vertical. The GLB is rigged but shipped in T-pose. Read its JOINTS/WEIGHTS and apply linear-blend skinning to rotate the upper-arm bones down 70–80°. If weights are missing, rotate arm vertices about the shoulder with a distance-based falloff; a rigid rotation tears the shoulder and is forbidden.
- Held poses only, no walk cycle: stand, weight shift, head turn, one 0.8 m step to the car, hand on the door handle. Cuts cover every transition.
- Driver: upper body only behind tinted glass, arms forward, face never readable. If the silhouette reads as a mannequin, darken the glass before changing the model.
- Bake vertex colours to a 256x256 atlas with RGB565 + 4x4 Bayer only if `<Model>` ignores COLOR_0; otherwise keep vertex colours. Check a test frame before committing.
- Licence: Polyfork free GLBs are CC BY 4.0. Record the credit line in REPORT.md; do not put text on screen.

STEP 3 — SHOTS
30 fps, 900 frames, one Composition, three Sequences, three static cameras switched at the cuts. Hard cuts only; no dissolves. No camera move except ≤ 2 px idle drift in shot 2.

SHOT 1 — THE CORNER — frames 0–329 (11.0 s), 24 mm, camera 1.60 m high, 7.5 m back in the road, looking down the street
Man on the left pavement at the kerb, lower-left third, head and shoulders against the sky. He shifts weight once, turns his head 15° down-street at 3.0 s and back at 8.0 s. Car enters depth at 4.0 s, slows, stops at the kerb at 9.5 s. Palm shadow crosses the road.

SHOT 2 — THE DOOR — frames 330–629 (10.0 s), 35 mm, camera 1.45 m high, 2.4 m from the car’s rear-right quarter
Car idles. Man steps 0.8 m to the door in two held poses, right hand lands on the handle at 19.5 s. Driver is a dark silhouette behind glass. No door opening.

SHOT 3 — THE DEPARTURE — frames 630–899 (9.0 s), 24 mm, camera 1.65 m high, 6 m behind the car
Hard cut: door is closed, car pulls away down the street, tail lights on, then 3 s of empty street and palm shadow. Hold to frame 899.

Door-open and getting-in happen between shots 2 and 3. Do not animate them.

CAR
Split the existing car out of `set.forma` into `car.forma` at the same coordinates, export `media/car.glb`, and place it per shot as an Entity so it can move. Keep the proven 660-triangle, 6-material, 10-sided-wheel pickup. Wheels touch the road at z = 0. No new car design.

SET
Reuse the street, buildings, shopfronts, palm, lamp, hydrant, low wall, railing, power pole, wires, bin and awning. For each new camera, check for exposed empty backs or unfinished street ends; add only filler that is already on the prop list. No new props that are not on the list. No HUD, no captions, no signage text, no logos, no readable plate.

STEP 4 — RENDER
    /workspace/tools/forma/target/release/forma eval --scene --out media/set.glb set.forma
    /workspace/tools/forma/target/release/forma eval --scene --out media/car.glb car.forma
    /workspace/tools/raea-dist/raea/bin/raea scene stage edit.tsx
    # framing sheet first: frames 0,164,329,330,479,629,630,764,899
    /workspace/tools/raea-dist/raea/bin/raea render edit.tsx --frame N -o stills/fNNNN.png
    # full render, engine frame 540x960
    /workspace/tools/raea-dist/raea/bin/raea render edit.tsx -o out/raw.mp4 --w 540 --h 960 --fps 30 --frames 900 --quality master
    # deliver 720x1280, silent
    ffmpeg -y -i out/raw.mp4 -vf "scale=720:1280:flags=lanczos" -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -movflags +faststart -an out/master.mp4

Before the full render: `raea scene stage` must pass, and the 9-frame sheet must show the subject in frame, nothing through a wall, horizon 45–60%, character lower third.

STEP 5 — MEASURE
Print and save under `evidence/`:
- `format.txt`: ffprobe master — 720x1280, 30/1, 900 frames, 30.000 s, h264, yuv420p, faststart, **no audio stream**.
- `pal/regions.txt`: 9 named regions per shot at stated pixel coordinates, hex, ΔE to the target; plus a 12-colour quantisation showing no off-palette colour > 8%.
- `light/histogram.txt`: p5/p50/p95 luminance, target 25/85/155 ±15; sun angle and fill/key ratio.
- `char.md`: arm angle from vertical, head-to-height ratio, feet clearance, neck seam check at 200%, hand present.
- `shots.md`: cut frames, camera heights, lenses, horizon row, character bbox, max drift in shot 2.
- `era/compare-100.png`: shot 1 mid-frame beside `ref/era-anchor.png` at 100%, plus 200% crops of head, hand, car and a shadow edge.
- `repro/DIFF.txt`: re-render frame 0 and frame 450 into `repro/`, compare to the master frames; ≤ 1% of pixels may differ by > 8/255.

GATES — all must pass
FMT-1 720x1280, 30/1, 900 frames, 30.000 s, h264/yuv420p/faststart, silent.
ERA-1 blind 100% comparison answers yes to “is this a 2004 PS2 open-world game, not modern low-poly?”
PAL-1 11 tones ΔE ≤ 25; no off-palette colour > 8%; grade 12%.
LIGHT-1 one sun 14–16°, ambient 28%, p5/p50/p95 25/85/155 ±15, penumbra ≤ 3 px at 720.
CHAR-1 arms ≤ 30° from vertical, feet contact 0 ± 1 cm, head 1/7–1/6.8 of height, hands present, no neck seam at 200%.
CAM-1 exactly 3 shots, heights 1.45–1.65 m, 24/35/24 mm, cuts at 330 and 630, horizon 45–60%, drift ≤ 2 px.
POST-1 no DOF/bloom/grain/motion blur; 540→720 upscale softness visible at 200%.
PURITY-1 no HUD, captions, logos, readable text, modern signage, or extra characters.
REPRO-1 one command chain rebuilds the master; ≤ 1% pixel diff.

STOP RULES
- At most two fix passes. Stop the moment all gates pass.
- If arms are not posed by minute 60, abandon Polyfork for the waiting man: copy `src/character.ts` and `src/char_count.ts` from the still project, use the code-built character for shot 1, and keep Polyfork only for the silhouetted driver.
- If render is slower than 1.5 s/frame, switch to 24 fps / 720 frames at the same 30.0 s.
- If golden hour pushes tones outside ΔE 25, raise the sun to 18° and reduce the grade to 10%; do not change the palette targets.
- If a shot still fails ERA-1 after two passes, cut it (wide + departure only) rather than adding detail.
- Never rewrite the target to match the output.

DELIVERABLES
    work/2026-12-05-gta-sa-machinima/
      PROMPT.md
      SPEC.md            this brief, frozen after the first render
      set.forma  car.forma  edit.tsx  build.sh  src/
      media/             set.glb, car.glb, character GLBs/atlases
      out/master.mp4     the deliverable
      out/poster.png     frame 479, 720x1280
      stills/f0000 f0164 f0329 f0330 f0479 f0629 f0630 f0764 f0899.png
      pal/ light/ evidence/ repro/ shots/ era/
      REPORT.md
      COMMANDS.md

REPORT.md must contain: a clause-by-clause pass/fail table with evidence paths; palette/light/char measurements; the three largest mismatches against `ref/era-anchor.png`, honestly ranked; the Polyfork CC BY 4.0 credit; the exact render and encode commands; and a statement of which fallbacks were used, if any. Do not claim a pass without a file.
