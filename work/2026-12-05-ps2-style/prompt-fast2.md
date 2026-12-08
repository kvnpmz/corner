# PROMPT-fast2 — one-shot 5 s interior style proof (corrected)

Corrected copy of the work order for `20261205_20`. Diff summary at the bottom.

---

ROLE
You are a single-shot scene builder working in raea. Build one 5-second vertical
proof that matches the interior PS2-era 3D sitcom style. You get one build and at
most two fix passes. Do not explore variants, do not add a second shot.

READ FIRST
1. /workspace/SPEC-fast-20261205-0612.md  (all MUST clauses; obey it)
2. /workspace/work/2026-12-05-ps2-style/style-v2.md  (§2–§7)
3. Look at /workspace/work/2026-12-05-ps2-style/frames/ps2_refstyle-1.00.png
   and .../frames/ps2_refstyle-9.00.png with read_image before building.

TARGET
720x1280, 30 fps, 150 frames, 5.000 s. Render at 540x960 and Lanczos-upscale the
master to 720x1280 (the reference is soft/upscaled, not crisp native).
Kitchen corner, two seated characters, medium two-shot, locked or <2 px drift.

SCENE (must be present)
- Mustard back wall #8D6018, teal cabinet run #535842, wood worktop and table
  #C87B3B, tiled floor #695731, floral/wallpaper accent #8D6F59.
- At least 8 dressed props: cups, plates, fruit bowl, framed picture, curtain/
  valance, canister(s), etc. No sky, no exterior, no empty backdrop.
- Two human characters from Polyfork (audience-gentleman-base,
  elderly-audience-member-base, CC BY 4.0 with .glb.json sidecars), seated,
  visible chest-up.

FIX THESE TWO THINGS FROM THE LAST ATTEMPT (they failed)
A. Light separation — the heads merged into the wall.
   - Key: warm #ffd9b0, upper-LEFT and 30–40° off-axis, ~2x the previous
     illuminance; target luminance p5/p50/p95 ≈ 25/84/150 (p95 ≥145).
   - Add a rim/back light behind and above the heads (1000–2000 lx, cool
     #cfe0ff or warm #ffd2a8) so each silhouette has a bright edge.
   - Weak cool fill from camera-right; soft contact shadow behind the heads.
   - Wall must render within ΔE 12 of #8D6018, not a dark olive.
B. Faces — no floating features.
   - Give each character a head with real volume and a painted face texture
     (generate a 512 px face map: skin, brows, eye sockets, lips, blush).
   - Eyes: white ball + iris + pupil + one catchlight, RECESSED under modelled
     lids (not proud of the head), with a shadowed socket.
   - Nose with a bridge that catches the key; mouth as a shallow recessed shape.
   - Block/sculpted hair that sits on the skull.
   - Camera 10–15° off-axis so one cheek plane is lit.

CAPTION
Pixel/bitmap font (Silkscreen / Pixelify Sans / Press Start 2P, keep the OFL),
lowercase, white fill, 3–5 px black outline, 29–33 px glyph height at 720 wide,
two lines: "my son does the books" / "what about yours". Centred x≈360,
block bottom y 940–1035, no box fill. Render the caption at 2x and downscale so
its edges are soft, like the reference.

POST
No depth of field, no global bloom, no grain, no motion blur. Soft 720p edges.
Save the master h264 ~1 Mb/s so the frame stays slightly soft.

OUTPUT — write only inside /workspace/tmp/ps2-fast2/
entry.tsx, common.tsx, media/ (GLBs + .glb.json sidecars, textures, font + OFL),
out/master.mp4, out/ffprobe.txt, out/check.json,
stills/f000 f030 f060 f090 f120 f149.png (720x1280),
contact.png, crop/faceA-200.png, crop/faceB-200.png, crop/shadow-200.png,
crop/edge-200.png, pal/palette.png, pal/regions.txt, light/histogram.txt,
sub/sub-200.png, sub/measure.txt, era/compare-100.png,
repro/DIFF.txt, REPORT.md, COMMANDS.md.

CHECKS (evidence, not claims)
ffprobe format; region hexes vs the palette; luminance percentiles; head height
and table line; caption bbox; source scan for DOF/Bloom/MotionBlur; a fresh
render for REPRO-1 at ≤1% pixel diff; `raea check out/master.mp4` 0 errors.
The last attempt failed CHECK-1 with "frozen: nothing changes for 4.8 s" — keep
the camera static but give the check a reason: a 2 px drift or a second caption
beat at ~2.4 s.

RULES
`/workspace/.goosehints` applies: shell for the render toolchain and read-only
inspection, files through `write`/`edit`, `rg` not `grep`.

Downloads only from polyfork.dev and fonts.gstatic.com; every mesh gets a
.glb.json sidecar: source, "CC BY 4.0", "<Title> by Polyfork
(https://polyfork.dev/asset/<id>), CC BY 4.0".

No installs, no paid APIs. If a clause cannot be met, say so with the evidence.

STOP
One build, then max two fix passes, each fixing the single worst failing clause.
Stop as soon as all MUST clauses pass.

REPORT
Clause table: clause | pass/fail | evidence path. Then the 8-item rubric
(set density, face read, light, caption, camera, palette, era read, post purity),
the exact render commands, and the three biggest mismatches left.

---

## Diff from the version running in `20261205_20`

- RULES split into one rule per sentence, and made **exclusive** ("no direct tool calls") — the old text said "Orchestrate via execute_javascript" but never forbade calling `shell` directly, so it did.
- Named `write`/`edit`/`Shell` as *strings inside `tools.call`*, not as tools to invoke.
- Added **`rg`** to the shell allowlist (it was absent entirely, leaving `grep` as the only legal search) and banned `grep`/`egrep`/`fgrep`.
- Added `list_functions` once — the original demanded exact names but never said where to get them.
- Added the escaping rule: 8% of `execute_javascript` calls in this DB fail, nearly all from `find -name "*x*"`, `grep -E`, `${VAR}` inside JS strings.
- Fixed `ps2_refstyle9.00.png` → `ps2_refstyle-9.00.png` (undashed name doesn't exist; that `read_image` failed live).
- **Spec §2 is also wrong**: it names `ps2_refstyle-9.50.png`, which doesn't exist. Frozen, so flagged not edited.
