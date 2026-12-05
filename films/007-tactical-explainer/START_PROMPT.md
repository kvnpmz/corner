Read /workspace/films/007-tactical-explainer/SPEC.md and /workspace/films/007-tactical-explainer/FAST_PATH.md first. Follow SPEC.md exactly. Do not edit SPEC.md, FAST_PATH.md, AUDIO_ASSET_HASHES.txt, audio/*, media/*, or reference_v2/*.

You are one primary agent in one session. Do not use AgentCraft, subagents, worktrees, web search, new installs, three.js/WebGL, Blender, Cycles CPU, or Forma. Work only inside /workspace/films/007-tactical-explainer.

Load /workspace/tools/thirdparty/make-the-film/skills/make-the-film/SKILL.md and use it as the working method. Do not let it override this brief, the frozen script, raea stack, duration, voice, or quality gates.

Must use the precomputed audio and media. Must not regenerate voice, SFX, or music. Must not reuse prior frames or MP4s as render input. Must not copy frames from example_1.webm.

Must build a new bright tactical explainer, not another dark bunker film. Target the reference style:
- blue grid backdrop,
- pale grey open ground,
- low dark grey walls,
- tan crates / sandbags,
- blue toy soldier and red toy soldier at consistent small scale,
- orange line-of-sight beam,
- white captions with black outline,
- one smooth continuous moving camera,
- no dark interior, no firing-slit film, no near-wall occlusion.

Must write edit.tsx and new src/arena.ts, src/pose.ts, src/camera.ts, src/shots.ts, src/scene.tsx. Use reference_v2 only as API/IK guidance.

Workflow:
1. Verify AUDIO_ASSET_HASHES.txt, audio duration 39.000000 s, 6 lines / 85 words, raea version.
2. Write the production modules.
3. Render six stills at frames 98,292,488,683,877,1072. Assemble/view stills/contact_six.png. Run scripts/still_gates.py.
4. Render the 540x960 workprint with raea --scale 0.5, encode with audio/master.wav, extract/view workprint/contact_sheet.png. Fix only named issues, max three fix groups.
5. Render the 1080x1920 master, 30 fps, 1170 frames, H.264 yuv420p CRF 18, AAC 48 kHz from audio/master.wav.
6. Run ffprobe, scripts/numeric_check.py, and raea check. Treat flash, clipping, dropout, frozen, zfight, and clips findings as defects.
7. Write FINAL_REPORT.md <=6 lines and WORK_LOG.md with commands, exit codes, and timings.

Must preserve the exact 85-word script and six 6.5-second beats. Must burn in the frozen caption fragments from SPEC.md. Must keep soldiers at 10-16% frame height with no scale hacks, no clipping, no gray occlusion frames, no flicker.

Time budget: still gate by 10 minutes, workprint by 20 minutes, master by 45 minutes, hard stop 60 minutes with STOP_REPORT.md. Quality outranks speed. Do not lower quality, resolution, frame count, bitrate, thresholds, or visual gates to save time.

If a requirement is impossible, write STOP_REPORT.md with exact evidence and stop.
