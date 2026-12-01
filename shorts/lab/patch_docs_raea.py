from pathlib import Path

# ---- CONTRACT.md: document the raea renderer ----
c = Path("/workspace/shorts/scripts/CONTRACT.md")
s = c.read_text()
ADD = '''
## Addendum 2026-12-01 - raea renderer (optional)

A project may draw its picture with **raea** (Bevy 0.20 + React/TypeScript, GPU) instead of
the three.js look. Nothing else in the pipeline changes.

- Put the composition at `<project>/scene/EDIT.tsx`. It is a normal raea composition:
  `registerRoot(() => <Composition id=... component=... width=... height=... fps=... durationInFrames=.../>)`.
- `frames.py` sees that file and runs
  `raea render scene/EDIT.tsx -o frames_raea --w W --h H --fps F`,
  then renames `frame-NNNNN.png` to `frames/f_%05d.png` and writes `frames/frames.json`.
  Without the file it runs the old three.js path, unchanged.
- `look.json` still carries `format` (width, height, fps, dur) and `lookHash`: the gate and
  `check.py` read the size and duration from there, and `frames.json` records the hash.
  Keep `durationInFrames` in EDIT.tsx equal to `round(dur * fps)`.
- Binary: `RAEA_BIN` (default `/workspace/tools/raea-dist/raea/bin/raea`).
  Docs and the SDK live in `/workspace/tools/raea-dist/raea/share/raea/`
  (`skills/raea/SKILL.md`, `skills/raea/3d/*.md`, `sdk/`).
- GPU: this machine only renders raea on the Intel Vulkan driver. `frames.py` sets
  `VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/intel_icd.x86_64.json` unless it is already set.
  The default virtio Vulkan driver fails with `DownlevelFlags(VIEW_FORMATS) are required`.
- Speed, measured here at 1080x1920: about 50 ms a frame (944 frames in about 47 s),
  against about 500 ms a frame for the three.js look.
- `export.py` burns captions for a v2 look. A raea composition draws its own text, so give
  `look.json` no `v2` key when EDIT.tsx exists; the ASS burn then stays in charge of captions,
  or set `"v2": true` if the composition draws them and you want the burn skipped.
- Licence: raea is FSL-1.1-ALv2 (source-available, non-compete, Apache 2.0 after two years).
  The engine is free; check the licence before selling a service around it.
'''
if "raea renderer (optional)" not in s:
    s = s.rstrip() + "\n" + ADD
c.write_text(s)
print("contract ok")

# ---- brief_video.md: tell worker c about the option ----
b = Path("/workspace/shorts/scripts/brief_video.md")
t = b.read_text()
OLD = '''2. Run the picture stages:
   python3 shorts/scripts/pipeline.py --project {project} --only picture
   A diorama look draws its own captions and arrows, so export.py skips the
   subs burn for it. Do not add captions or text overlays yourself.'''
NEW = '''2. Run the picture stages:
   python3 shorts/scripts/pipeline.py --project {project} --only picture
   A diorama look draws its own captions and arrows, so export.py skips the
   subs burn for it. Do not add captions or text overlays yourself.

   You may draw the picture with raea instead of the three.js scene. Put a raea
   composition at {project}/scene/EDIT.tsx (React + TypeScript, GPU). frames.py
   then renders it to frames/f_%05d.png and the rest of the pipeline is the same.
   Read the skill first: /workspace/tools/raea-dist/raea/share/raea/skills/raea/SKILL.md
   and skills/raea/3d/{scene,lights,materials,post}.md. Keep durationInFrames
   equal to round(look.json format.dur * fps), keep the width and height, and do
   not set "v2" in look.json unless your composition draws the captions.
   Check one frame before the full render:
     raea render scene/EDIT.tsx -o /tmp/f.png --frame 30
   raea runs about 50 ms a frame at 1080x1920 on this machine.'''
assert t.count(OLD) == 1
t = t.replace(OLD, NEW, 1)
b.write_text(t)
print("brief ok")
