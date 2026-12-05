Read /workspace/films/006-bunker-fastkit/SPEC.md and /workspace/films/006-bunker-fastkit/FAST_PATH.md first. Follow SPEC.md exactly. Do not edit SPEC.md or FAST_PATH.md.

You are one primary agent in one session. Do not use AgentCraft, subagents for building, worktrees, web search, new installs, three.js/WebGL, Blender Cycles CPU, or Forma. Work only inside /workspace/films/006-bunker-fastkit. Use 004/005 only as read-only references when a concrete error names a missing API or import.

Must reuse the deterministic source snapshot already in this project. Must use the copied GLBs and precomputed audio. Must not regenerate voice, wind, shot, or master audio. Must not generate new SFX. Must not reuse any prior frames or MP4s as render input.

Load /workspace/tools/thirdparty/make-the-film/skills/make-the-film/SKILL.md and use it as the working method. Do not let it override this brief, the frozen script, raea stack, duration, voice, or quality gates.

Workflow:
1. Verify the snapshot with sha256sum -c SOURCE_HASHES.txt and verify audio/master.wav is 30.000000 s.
2. Use at most two proof renders. Do not create scratch test files. Do not do broad SDK discovery.
3. Render the full 360x640 workprint using raea --scale 0.5, mux audio/master.wav, extract workprint/contact_sheet.png, and view it.
4. Spawn exactly one read-only QA sub-agent using the prompt in FAST_PATH.md. Write its report to workprint/qa_report.md.
5. Apply at most three concrete QA fixes. Re-render workprint v2 and inspect the contact sheet again.
6. Render the 720x1280 master, 30 fps, 900 frames, H.264 yuv420p CRF 18, AAC 48 kHz from audio/master.wav.
7. Run ffprobe, numeric check, and raea check if a manifest exists.
8. Write FINAL_REPORT.md <=6 lines and WORK_LOG.md with commands, exit codes, and timings.

Must fix or preserve these targets: horizontal firing slit, no square-window recess, exact muzzle flash point, no empty dark doorway, no cropped feet, distinct ground/sky/concrete/soldier/rifle colors, no clipping, continuous camera, natural narration.

Time budget: workprint by 20 minutes, QA fixes by 30 minutes, master by 45 minutes, hard stop at 60 minutes with STOP_REPORT.md. Quality outranks speed. Do not lower quality, resolution, frame count, bitrate, thresholds, or visual gates to save time.

If a requirement is impossible, write STOP_REPORT.md with exact evidence and stop.
