# Handoff — Build the one-command 3D film system, and prove it with one 30 s film

> **Stale dependency (checked 2026-12-05).** The Lemo-Opuscar library this handoff is built
> on (`tools/thirdparty/lemo-opuscar`, `tools/thirdparty/skills/lemo-opuscar/`) is **not on
> disk anywhere** — `tools/thirdparty/` itself is gone. The rest of this file describes a run
> that assumed it; treat the style library as unavailable unless it is cloned again.

## 0. Outcome

Deliver **both** of these in one focused run:

1. A real, playable **~30 s high-quality 3D animated film** about any suitable topic, in a style drawn from the local Lemo-Opuscar library.
2. The **repeatable system** that made it: a frozen `SPEC.md`, an evolving `PLAYBOOK.md`, a reusable style/engine preset, and a single command shape like `/film "<topic>" --style <name> --seconds 30`.

The video proves the system. The system is the residue of the video. Do not build the system in the abstract.

**Done means:**

- `final.mp4` plays at 30 fps, ~30 s, with no copied or extracted reference frames.
- Every shot has look/check evidence; a fresh critic either scores it ≥ 6 or you deliver an honest stop report.
- `film-system/` contains `spec-template.md`, `playbook.md`, `preset.json`, a `film` wrapper and `REPLAY.md`.
- A second film invocation is demonstrated or fully specified with exact commands.

## 1. Context you can assume

- Working dir: `/workspace`.
- Existing local assets:
  - `/workspace/tools/thirdparty/lemo-opuscar` — 99 code-film styles. The local `styleboard/opuscar98_styles.json` lists 98 films, **17 with `render: "3D"`**. Real tooling lives in `core/render/` (`still.mjs`, `video.mjs`, `mux.sh`, `sheet.py`), plus three.js helpers, TTS/score/SFX. Its workflow is explicitly one sentence → brief → treatment → look → produce → self-check → deliver, with **no stops unless the user asked for a storyboard**.
  - `/workspace/tools/thirdparty/skills/lemo-opuscar/SKILL.md` — agent instructions. Run `setup.sh` from the local clone so it uses that clone; start `setup.sh deps` early.
  - `/workspace/rea-video` — deterministic video decomposition and `compare` (`place/shape/offset/advice`).
  - `/workspace/reverse-engineer-video` — REV: 7-stage code-style pipeline, `style.md`, control frames, blind critic, Mode B reuse. Borrow process, not its weaker metrics.
  - `/workspace/obscura/` — headless browser for **extraction only**, not search. It works on arXiv/GitHub/API URLs; search engines CAPTCHA it.
  - `/workspace/frameloop` and the two running AgentCraft sessions are background context, not this session's deliverable.
- Current AgentCraft foremen are slow mainly because of **228 permission decisions**, serial G0–G6 gates, repeated per-video re-solving, and cheap flash models doing art direction. Do not reproduce that here.
- Lemo-Opuscar warns it is built for strong Claude models; other models "may not reproduce the styles well." Use a strong model for director/critic if available; use flash models only for mechanical work. If only flash models are available, reduce scope and say so honestly.

## 2. Non-goals and hard constraints

- **Do not** replicate the bunker soldier video in this session. No frozen-threshold fights, no GLB re-solve, no pixel-SSIM 0.833 gateway.
- **Do not** edit `gates/profiles/default.json`, any threshold, or any existing repo's source outside the new project folder.
- **Do not** copy, extract, or reference-copy frames into render inputs. Generated frames only.
- **Do not** ask the user any question. If something is genuinely unavailable, choose a sensible default, record the assumption in `SPEC.md`, and continue or stop with a report.
- **Do not** install system software silently. Run the skill's setup check, list what is missing, and use declared venvs/runtimes already present.
- **Do not** leave background processes running or kill processes you did not start.
- Work only in a new project folder, e.g. `/workspace/films/001-first-3d-film/`, plus a `film-system/` folder for reusable artifacts.
- This file does **not** grant OS permissions. Root must run a decision-autopilot watcher (`agentcraft decisions` + `agentcraft answer <id> <option>`) with the allowlist below, or workers will park on `waiting_user`.

## 3. Autonomy policy

- **Auto-allow**: reads anywhere in the listed local assets; all commands inside the new project folder and its worktrees; declared venvs; `node core/...` from the lemo library; `git` inside the new project; render/gate/compare/mux commands.
- **Auto-deny + report**: network installs, sudo, push/publish/deploy, threshold/profile edits, writes outside the new project, copied reference frames.
- **Default answer to any decision prompt**: allow if it matches the allowlist, deny otherwise. Never park on `waiting_user`.
- **Failure policy**: stop with a compact report when a budget is exhausted. Do not lower criteria to continue.

## 4. Plan

### Phase 0 — Preflight (≤ 10 min)

1. Read `/workspace/tools/thirdparty/skills/lemo-opuscar/SKILL.md`, then `$LIB/AGENTS.md`, `$LIB/TECHNIQUE.md`, `$LIB/DIRECTOR.md`.
2. Run `setup.sh` from the local clone; start `setup.sh deps` early. Run `setup.sh demo <slug>` only after `TREATMENT.md` exists.
3. Pick one 3D style from `styleboard/opuscar98_styles.json` (`render == "3D"`). Recommended first candidates: `Oppenheimer` (particle fireball), `The Shape of Water` (teal caustics), `Rocky` (sunrise), `No Country for Old Men` (Deakins dusk). Avoid styles marked as needing an image generator unless one is already available.
4. Choose a topic that suits the style. Keep the story simple: 6–10 shots, 30 s, no facts that require unverified sources.

### Phase 1 — Freeze the spec

Write `<project>/SPEC.md` with:

- duration 30 s, fps 30, resolution, style id and source path;
- topic, one-line logline, shot table (start/end, what happens, camera/light note);
- palette/light/camera rules taken from the style's `STYLE.md`;
- pass criteria: generated frames only; no blank/black frames; every shot readable in 1 s; critic mean ≥ 6 with no axis < 4, or an honest "did not meet" report;
- budgets: 330 s per command, ≤ 5 look/still renders, ≤ 3 evaluator rounds, ≤ 10 shots, ≤ 900 frames, render wall cap 90 min;
- model policy: strong model as director/critic, flash models only for mechanical tasks;
- decision policy from §3.

**The spec is frozen after writing. Agents may not edit it.**

### Phase 2 — Treatment and look

1. Write `TREATMENT.md` per lemo `DIRECTOR.md`.
2. Render style/model-sheet stills with the real drawing code. Compare against the style's `STYLE.md`.
3. Self-check first; then run a fresh critic agent. If a vision-capable reviewer exists, use paired frames and six axes (palette, shapes, characters/objects, typography, light, composition). If not, use rea-video `compare` advice + numeric checks as a text-only proxy and label it.
4. Apply at most the top 3 concrete fixes, ≤ 3 rounds. If still failing, continue only if the look is usable; otherwise stop and report.

### Phase 3 — Produce in parallel where safe

- One worker per shot **only if** worktree/state isolation exists; otherwise do shots sequentially with the same frozen spec.
- Every worker reads `SPEC.md`, the style `STYLE.md`, and its shot's evidence before writing code.
- No worker invents new palette/light/camera rules. Deviations go into `LEARNINGS.md`, not the code.
- Voice, score and SFX can be prepared in parallel with animation, then muxed.

### Phase 4 — Evaluate and converge

For each shot or contact sheet:

1. Numeric/structural checks (blank frames, frame count, resolution, timing).
2. rea-video `compare` or equivalent: `place/shape/offset/advice`.
3. Independent critic verdict: `PASS / FIX / STOP` + concrete fixes.
4. Apply top fixes, max 3 rounds. Then accept with an honest residual list.

Use an independent reviewer agent, not the builder. "No user" does not mean "no judge".

### Phase 5 — Render, mix, deliver

1. Full render with resumable frame cache and parallel chunks. Skip completed frames.
2. Mix audio without re-rendering video (`mux.sh` or equivalent).
3. Strict final check: duration, fps, no gaps, loudness if applicable, provenance audit.
4. Deliver `final.mp4` plus a **≤ 6-line** report: what was made, style, wall time, critic result, what still differs, artifact paths.

### Phase 6 — Capture the system

Write `<project>/film-system/`:

- `spec-template.md` — the frozen fields from this run, with topic/style left blank;
- `playbook.md` — at most 10 evidence-backed rules, each with "what failed / what fixed it / evidence path"; prune stale rules;
- `preset.json` — style id, library commit/path, renderer pins, font/asset hashes, venv/runtime paths;
- `film` wrapper — one command accepting `--topic`, `--style`, `--seconds`, optional `--ref`, `--no-user`; it must create a new project from `spec-template.md` and run phases 1–5;
- `REPLAY.md` — exact commands to run the same film and to start a second film.

The system is done only if a second, different 30 s film can start from `film --topic … --style …` without re-deriving the pipeline.

## 5. Definition of done

- [ ] `final.mp4`: ~30 s, 3D animated, generated not copied, playable.
- [ ] `SPEC.md` unchanged after freeze.
- [ ] `TREATMENT.md`, look frames, per-shot artifacts, evaluation reports present.
- [ ] `film-system/` contains spec template, playbook, preset, wrapper, replay instructions.
- [ ] No user decisions were opened; every blocker became either an allowed action or a stop report.
- [ ] Final report is ≤ 6 plain lines, no tables or JSON dumps.
- [ ] A second film invocation is demonstrated or at least fully specified with exact commands.

## 6. If you get stuck

Prefer, in order:

1. A simpler shot or style.
2. A stronger director/critic model.
3. Fewer shots at the same duration.
4. Stop with an honest report.

Do **not** prefer: lowering thresholds, copying reference frames, adding more agents, or opening user decisions.

---

## Appendix A — Suggested AgentCraft goal

```text
Outcome: In /workspace/films/001-first-3d-film, deliver (a) a ~30 s generated
3D animated film in a Lemo-Opuscar style and (b) a reusable film-system/ that
can start a second, different film from one command without re-deriving the
pipeline.

Done means: final.mp4 plays at 30 fps with no copied/extracted reference frames;
every shot has look/check evidence; a fresh critic either scores it >=6 or you
deliver an honest stop report; film-system/ contains spec-template.md,
playbook.md, preset.json, a `film` wrapper and REPLAY.md; and a second film
invocation is demonstrated or fully specified with exact commands.

Context: read /workspace/HANDOFF_FILM_SYSTEM.md. Library:
/workspace/tools/thirdparty/lemo-opuscar. Use a strong director/critic model if
available; flash models only for mechanical work.

Non-negotiables: freeze SPEC.md after writing; never edit thresholds/profiles;
no user questions; no writes outside this repo; no network installs, push,
publish or deploy; 330 s max per command; <=10 tasks; <=5 look renders; <=3
critic rounds. On any blocker, stop with a 6-line report instead of asking.

You choose the task decomposition and production method. Report commands,
exit codes, artifacts and scores — not intentions.
```

## Appendix B — Preparation commands (run outside AgentCraft)

```bash
mkdir -p /workspace/films/001-first-3d-film
cd /workspace/films/001-first-3d-film
git init
git commit --allow-empty -m "init film system run"
```

Use a foreman/profile that is **not** 7878 or 7879; those boards are busy with the bunker and FrameLoop sessions. Register the new repo with that foreman before submitting the goal:

```bash
AGENTCRAFT_PORT=<NEW_PORT> agentcraft repo add /workspace/films/001-first-3d-film
AGENTCRAFT_PORT=<NEW_PORT> agentcraft goal '<paste Appendix A>'
```

Remember: the "no user questions" rule needs a decision-autopilot watcher using `agentcraft decisions` + `agentcraft answer <id> <option>` with the §3 allowlist. A goal alone does not change tool permissions.
