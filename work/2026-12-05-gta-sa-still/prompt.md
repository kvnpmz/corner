# Prompt to hand the model

Paste everything below the line. It assumes the model can run shell commands in
`/workspace`.

---

You are building one still frame. Read `/workspace/work/2026-12-05-gta-sa-still/SPEC.md`
in full before you touch anything. It is the contract; this message is only the framing.

**Goal.** A single 1600×1200 PNG that reads as a 2004 PlayStation 2 open-world game: one
low-poly male character seen over the shoulder at street level, in a sun-bleached low-rise
town, with the game's HUD burned in. Style, not IP — no Rockstar assets, no imitation of a
named character, everything code-built.

**Tools.**

- `forma` (`/workspace/tools/forma/target/release/forma`, v0.4.5) for the hard-surface set.
  Read `tools/forma/SKILL.md` first. Export with `--scene` or you will export only the
  last-modified part. Check `WT=ok`, `NM=0` on every eval.
- `raea` (`/workspace/tools/raea-dist/raea/bin/raea`, v0.1.14) for the character, the lights,
  the materials, the HUD and the render. Read `tools/raea-dist/raea/share/raea/skills/raea/3d/`
  — `meshes.md`, `materials.md`, `lights.md`, `post.md` — before writing `edit.tsx`. Render one
  frame with `raea render edit.tsx -o out.png --frame 0`.
- Style evidence is in `/workspace/subtitles/MODELING-PROCEDURE.md` and
  `/workspace/subtitles/ps2-era-blender/all-transcripts.txt`. The polygon and texture numbers
  in the spec come from there; if you need a number the spec doesn't give, look it up in the
  transcripts rather than guessing.

**Method — spec driven, one pass.**

1. Confirm the frozen inputs exist (`forma --version`, `raea --version`). If a path is wrong,
   stop and say so.
2. Plan against the spec: for each MUST clause, write down how you will satisfy it and how you
   will measure it. Do this before modelling.
3. Build, in this order: set → car → character → lights/grade → HUD → render.
4. Measure every clause yourself, against the PNG you actually produced — not against what you
   intended. Crop to 200% for the ones that say 200%.
5. Fix at most twice. Stop when all MUSTs pass or when the second pass is spent.

**Rules.**

- A clause with no evidence file did not pass. Produce the evidence, or mark it FAIL.
- Do not edit SPEC.md to match your output. If a clause is genuinely impossible with these
  tools, say which one and why in the report — that is a legitimate outcome, a silent
  reinterpretation is not.
- Do not add things the spec didn't ask for (extra characters, logo, motion blur, a caption).
  Purity is a scored clause.
- The softness of the 2× upscale is required. Do not render natively at 1600 or downsample to
  fake it.

**Deliverables:** the file layout in §7 of the spec, `final.png` first, then `REPORT.md` with the
clause table, the rubric scores, and the three largest mismatches against
`work/2026-12-05-ps2-style/frames/ps2_refstyle4-7.43.png`, ranked honestly.

Start by reading the spec and the forma skill, then report your plan in one message if your
context allows it; otherwise go straight to step 3.
