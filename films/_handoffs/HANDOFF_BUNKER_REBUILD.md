# Handoff — Bunker visual rebuild (fresh foreman, port 7882)

## 1. Goal

Generate a **new bunker film that visually closely matches** the reference. No copied or extracted reference frames may be used as render inputs. The output must be generated from code/scene data.

This is **not** a continuation of the completed publish goal on port 7878. Do not reuse its gates, decisions, framing, or “motion-consistent primitive kit” conclusion.

Reference:
`/workspace/shorts/ref/fs-ytP2dzZs/video.mp4` — 40.4 s, 1080x1920, 30 fps, 14 shots.

Reference analysis:
`/workspace/shorts/ref/fs-ytP2dzZs/analysis/`

Project:
`/workspace/shorts/projects/2026-12-01/008-blue-soldier-hunts`

Existing published video (preserve; do not overwrite):
`/workspace/shorts/publish/2026-12-02/008-blue-soldier-hunts.mp4`

The previous publish-phase handoff was removed after completion. Do not search for it as an active plan; historical decisions and evidence remain in AgentCraft state, commits, reports, and `sessions.db`.

## 2. Why this rebuild exists

The completed 7878 video passes the chosen numeric/motion gates, but it is **not visually close** to the reference. Earlier attempts were limited by:

- primitive block geometry instead of a real bunker set;
- base camera/staging solved only partially from the reference;
- actor silhouette/blocking that did not match shot by shot;
- weak procedural surface/material detail, so SSIM/edge structure stayed far from the reference;
- an unreachable visual edge bar with the primitive kit.

Earlier diagnostic values: `compare_stills.py` mean about **0.408**, `compare_board.py` mean about **0.397**, with the old loose gate **0.30**. The frozen `two_time`/motion gate was not a substitute for visual similarity.

Do not try to “iterate until pass” by editing thresholds, profiles, gates, or by copying reference frames into inputs. A prior copied-frame score of 0.987 was fake and must never be repeated.

## 3. Required rebuild work

### Set and materials

Replace the primitive kit with a closer bunker/actor environment:

- real stair geometry, landings, cover blocks, alcove/doorway, courtyard;
- concrete/tan/grey material variation, roughness and surface detail;
- hard upper-right sun, contact shadows, occlusions and readable depth;
- procedural texture/noise variation so gradients and edge density resemble the reference;
- no flat primitive-only staging.

### Camera and staging

For each of the 14 shots:

- solve the **base camera and scene layout** from the reference, not only two-time offsets;
- match actor silhouette, crouch/fall/cover use, staging, and visibility;
- ensure every shot is readable in a 1-second glance and at thumbnail scale;
- keep generated content only.

### Look acceptance

Create a clearly named new visual contract before lookdev, e.g.:

`shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/visual_contract.json`

It must contain explicit numeric targets (SSIM/edge/per-shot/overall) and freeze them with SHA-256 before rendering stills. Do not modify old gates (`video-pass/profiles`, `gates/profiles`, `thresholds.json`, `picture_gate.py`, `stylegate.py`) to make a result pass.

Judge real rendered frames with vision and per-shot contact sheets. A text-only critic report is not a visual pass. Report honest did-not-meet if the frozen visual contract fails.

### Render

- Blender 5.0 headless (`/usr/sbin/blender`) is the primary renderer. Cycles CPU/OIDN or EEVEE is acceptable; choose via a bounded spike.
- Do not use raea, React Three Fiber, three.js/WebGL unless a dedicated 10-frame spike proves the path works in this environment. The old WebGL path failed in headless Chromium 158.
- Target output: 40.400 s, 30 fps, 1212 frames, 720x1280, generated frames only.
- Every shell/tool command capped at **330 s**. Render in bounded, resumable chunks.
- Preserve the compliant audio mix SHA `decbb16b16aa971ed8f160a3739cb1c62c93808b216a0b89744c42ea567fcd9a` (11 cues, byte-identical texts/subs) from the completed recovery. Do not regenerate audio unless explicitly authorized.

## 4. Skills and tools

Available Blender skills live in the skills repo at:

`/workspace/tools/blender-skills-arjun988/.claude/skills/`

(There is no `/root/.agents/skills` install and no `tools/thirdparty` path; both were
retired. Read the 94 skills directly from `.claude/skills/`.)

Most relevant for this rebuild:

- `environment-artist`, `hard-surface`, `set-dressing`
- `materials`, `lighting`, `camera-cinematography`, `compositing`
- `character-artist`, `rigging`, `animation`
- `realistic-style`, `dark-gritty-mood`, `qa-review`

Use them as art-direction/bpy checklists. Keep the deterministic code/scene generator as the source of truth. Do not let MCP-driven edits bypass frozen contracts.

Deterministic helpers for this rebuild:

- `shorts/scripts/rebuild_preflight.py` — read-only manifest of handoff/reference/project/published-video/tool/skill SHAs and version facts. Run this before planning or lookdev; do not re-discover the same facts with ad-hoc `find`/`ls` commands.
- `shorts/scripts/visual_contract.py` — freezes a NEW visual contract with a SHA-256 sidecar, checks frozen files, and evaluates real measured metrics. Required before any lookdev or gate review; never edit old gates/thresholds to pass.

Existing helper from the completed work:

`shorts/scripts/verify_publish_inputs.py` — read-only preflight; use only with accepted frame dir/manifest and accepted mix SHA.

## 5. Guardrails

- No copied or extracted reference frames as render inputs.
- No edits to frozen profiles, gates, thresholds, renderer hashes, or old publish outputs.
- No network installs, sudo, push, publish, deploy.
- No threshold edits to force a pass.
- No overwriting `/workspace/shorts/publish/2026-12-02/008-blue-soldier-hunts.mp4`.
- Work in a fresh worktree from `/workspace` on port **7882**.
- Submit changes only when explicitly authorized; final merge decisions belong to Root.

Budget for the first rebuild goal: at most **10 tasks**, **5 look/still renders**, **3 critic rounds**, **330 s per command**, bounded frame chunks. Stop with an honest did-not-meet report if the budget or frozen visual contract cannot be met.

## 6. Deliverables

- New frozen visual contract with SHA-256.
- Per-shot camera/layout/blocking evidence and generated look stills.
- Per-shot contact sheets and real vision reviews.
- Generated 1212-frame sequence with resume/checkpoint evidence.
- Final MP4 at a new path, e.g.
  `shorts/projects/2026-12-01/008-blue-soldier-hunts/rebuild/final_rebuild.mp4`
- ffprobe: 40.400 s, 30 fps, 1212 frames, 720x1280, audio stream present.
- Explicit report of visual scores, honest failures, exact paths, SHAs, exit codes, and what was not achieved.
