# FROZEN SPEC — one-session 30 s soldier film

Status: **frozen after creation**. The agent may not edit this file. Corrections go in `LEARNINGS.md` or `STOP_REPORT.md`.

Date: 2026-12-04
Working directory: `/workspace/films/002-one-session-soldier`
Mode: **one Goose session, one agent, no AgentCraft, no subagents, no extra foremen, no merge decisions.**

## 1. Outcome

Deliver one original 30.000 s vertical 3D short:

> A blue soldier clears a bunker room by room while hunting a red soldier. In the last second, a wall panel reads `SIMULATION 47 — FAILED`: the “enemy” was a training hologram.

The film must be readable in 1 s per shot, have one premise and one twist, and reuse a small reusable soldier/bunker kit. This is **not** a reference-video replication. Do not copy or extract frames from any existing MP4.

## 2. Non-goals / hard rules

- No AgentCraft, no `agentcraft` CLI, no ports, no worktrees, no other agents.
- No web searches, no new skill installation, no model changes mid-run.
- No three.js/WebGL, no Cycles CPU renders, no copied/reference frames.
- No rewriting the whole pipeline. Use what already exists in `/workspace`.
- No threshold, gate, profile, renderer, or `SPEC.md` edits.
- No network installs, sudo, push, publish, or deploy.
- If a required capability is missing, write `STOP_REPORT.md` with exact evidence and stop. Do not improvise a new stack.

## 3. Stack — frozen

- **Renderer:** local raea native 3D, already available under `/workspace/tools/raea-dist`. Use the proven fast path from `/workspace/films/001-first-3d-film/fast-lane-006` as the reference implementation.
- **Asset prep:** Blender headless only if needed for GLB conversion/cleanup. No Blender frame rendering.
- **Assets:** one rigged humanoid soldier GLB, one bunker kit, props from PolyFork only if already local and free. Record every asset ID/hash in `ASSETS.md`.
- **Audio:** existing local TTS/score/SFX tooling only. No external services.
- **Output:** H.264 MP4 + AAC, vertical.

## 4. Delivery target

- Duration: **30.000 s**
- FPS: **30**
- Frames: **900**
- Resolution: **720×1280** vertical (9:16)
- Video: H.264, yuv420p
- Audio: AAC, ~30 s, loudness around -14 LUFS if the local checker supports it
- No black, blank, frozen, or duplicate consecutive frames
- Final path: `/workspace/films/002-one-session-soldier/final.mp4`

## 5. Story contract

One sentence premise: **a soldier thinks he is hunting an enemy in a bunker, but the hunt was a simulation.**

One twist: **the red soldier is a hologram; the wall panel says `SIMULATION 47 — FAILED`.**

Voiceover target: 150–180 words, cold open in the first 2 s. Last line lands on the reveal.

Tone: tense, clean, readable, not gory. Dark humor only in the final reveal.

## 6. Six-shot table

| Shot | Frames | Time | 2D layout panel | 3D action | Camera / light | Audio beat |
|---|---:|---:|---|---|---|---|
| S1 | 0–149 | 0–5 s | Wide bunker entrance, blue enters right | Blue crouch-walks to first crate | Low wide, hard warm key from doorway | “One soldier. One bunker. One target.” |
| S2 | 150–299 | 5–10 s | Corridor, red silhouette at far end | Blue raises rifle, aims | Over-shoulder, red rim light | “He had been told the red soldier was armed.” |
| S3 | 300–449 | 10–15 s | Side angle, muzzle flash | Blue fires; sparks hit concrete | Side medium, flash lights wall | “He fired first.” |
| S4 | 450–599 | 15–20 s | Top-down-ish lane between crates | Blue advances, crouches, fires again | Follow cam, alternating cover shadows | “Every room was empty. Except the one ahead.” |
| S5 | 600–749 | 20–25 s | Doorway reveal, red figure still standing | Blue closes in; red does not move | Slow push-in, warm/cool split | “Red never ran. Red never even blinked.” |
| S6 | 750–899 | 25–30 s | Panel close-up beside red hologram | Camera pans to wall panel: `SIMULATION 47 — FAILED` | Tight insert, blue soldier out of focus | “The test wasn’t whether he could kill. It was whether he would.” |

No new shot, no shot splitting, no extra location. If a shot fails, simplify it within the same frame range.

## 7. Required checklist — in order

1. **Freeze**
   - [ ] Read this `SPEC.md`.
   - [ ] Create `LEARNINGS.md` and `STOP_REPORT.md` only if needed.
   - [ ] Confirm the single working directory is `/workspace/films/002-one-session-soldier`.

2. **2D layout first**
   - [ ] Create `layout_2d.svg` and `layout_2d.png`: six panels, one per shot.
   - [ ] Each panel shows camera box, horizon/vanishing direction, hero path, cover props, light direction, and on-screen text if any.
   - [ ] Do not start 3D until all six panels exist.

3. **Asset lock**
   - [ ] Write `ASSETS.md` with exact GLB/model paths, source, and SHA-256 for soldier, bunker, crate, rifle, panel.
   - [ ] Use exactly one blue soldier rig and one red soldier/hologram rig.
   - [ ] No more than 10 assets total.

4. **Clip kit**
   - [ ] Author exactly four action clips: `walk`, `crouch`, `aim`, `fire`.
   - [ ] Add one `idle` clip if the rig requires it.
   - [ ] No new action without updating `LEARNINGS.md` first.

5. **Scene blockout**
   - [ ] Build one bunker kit: entrance, corridor, crates, doorway, wall panel.
   - [ ] All meshes in metres, pivot at floor, no negative scale.
   - [ ] Blue and red silhouettes must occupy at least 15% of frame height in every shot.

6. **Look lock**
   - [ ] Palette: cold blue concrete, warm doorway key, red hologram accent.
   - [ ] One key light direction per shot; no random light changes inside a shot.
   - [ ] Do not add fog, DOF, particles, or bloom unless the frozen stills prove readability fails without them.

7. **Stills gate — stop for human review**
   - [ ] Render six stills at frames `15, 165, 315, 465, 615, 885`.
   - [ ] Assemble `stills/contact_six.png`.
   - [ ] Write `stills/REVIEW.md` with what each panel should show.
   - [ ] **Stop here** and ask the human to approve or request at most three concrete fixes.
   - [ ] If no visual reviewer is available, label the result `TEXT-ONLY PROXY` and do not claim a visual pass.

8. **Full render**
   - [ ] Run a 10-frame target-resolution probe first.
   - [ ] If the probe projects >600 s for 900 frames, simplify the scene or stop with `STOP_REPORT.md`.
   - [ ] Render 900 frames in chunks of 150 frames or less.
   - [ ] Every command must finish in <=330 s.
   - [ ] Resume from completed frames; never re-render valid frames.
   - [ ] Verify 900/900 frames exist before encode.

9. **Audio**
   - [ ] Voiceover matches the six audio beats.
   - [ ] Add low pulse music and three SFX types: footsteps, rifle, panel reveal.
   - [ ] Do not let audio cover the final line.

10. **Final checks**
    - [ ] `ffprobe` confirms 30.000 s, 720×1280, 30/1, 900 video frames, AAC audio.
    - [ ] Numeric check: 0 black, 0 blank, 0 frozen duplicate pairs.
    - [ ] Visual critic: mean >=6/10, no axis <4, **or** honest `did-not-meet`.
    - [ ] Write `FINAL_REPORT.md` <=6 lines: artifact path, ffprobe, critic, assets, residuals, status.

## 8. Budgets

- One session, one agent.
- Wall clock: 90 min soft cap; 120 min hard stop.
- <=10 new files outside frames/stills evidence.
- <=6 look stills.
- <=1 still-review round.
- <=3 concrete fixes after review.
- <=900 final frames.
- <=10 assets.
- No threshold edits, no new renderers, no new agents.

## 8b. Speed budget — measured, not guessed

- Proven raea baseline: `fast-lane-006` rendered **900 frames / 1280×720 in 83.731 s**, about **90 ms/frame**, plus ~1.5 s mux and ~9 s checks.
- This spec uses **720×1280**, the same pixel count as 1280×720, so orientation alone does not increase render time.
- Expected full render for this film: **90–180 s** if the kit stays near the baseline complexity; **3–5 min** with more characters/props.
- Expected chunk time: **15–30 s per 150-frame chunk**.
- Expected six stills: **seconds**, not minutes.
- Hard stop: if the 10-frame probe projects **>600 s** for 900 frames, stop and simplify. Never solve a slow scene by lowering thresholds or switching renderers.
- Do not use Cycles CPU. Measured Cycles CPU was **31.9–34.4 s/frame**, projecting roughly **8 h** for 900 frames.

## 9. Definition of done

- `final.mp4` exists at the path above and plays.
- `layout_2d.png`, `ASSETS.md`, `stills/contact_six.png`, and `FINAL_REPORT.md` exist.
- All checklist items are checked or explicitly failed in `STOP_REPORT.md`.
- The film has one premise, one twist, six shots, one soldier kit, and four action clips.
- No copied/extracted reference frames.
- No AgentCraft session touched.

## 10. Copy-paste starting goal for the single agent

```text
Read /workspace/films/002-one-session-soldier/SPEC.md and follow it exactly.
You are one agent in one session. Do not use AgentCraft, subagents, worktrees, or extra foremen.
Do not edit SPEC.md. Do not search the web. Do not install software. Do not use three.js/WebGL or Cycles CPU rendering.

Deliver the frozen 30.000 s vertical raea-native film described in SPEC.md:
- Start with the six-panel 2D layout.
- Lock assets and write ASSETS.md.
- Author only walk/crouch/aim/fire clips.
- Build the one bunker kit.
- Render six stills, assemble contact_six.png, write stills/REVIEW.md, then stop for my visual approval.
- After approval, render 900 frames in <=150-frame chunks, mux audio, run ffprobe, numeric checks, and an honest critic.
- Write FINAL_REPORT.md <=6 lines.

If any required capability is missing, write STOP_REPORT.md with exact evidence and stop.
Do not lower thresholds, add agents, switch renderers, or invent a new pipeline.
```

## 11. Note on fast-anything

Do not use `fast-anything` in this run. The reported 100× gains apply to specific profiled hot functions with verified ports, not to a whole render pipeline. If the agent later proves a Python hot loop is the bottleneck with a profile and a correctness harness, record that in `LEARNINGS.md` for the **next** film, not this one.
