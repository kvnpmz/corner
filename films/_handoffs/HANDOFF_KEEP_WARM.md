# Handoff — Keep Warm reusable film style + `/kwm` Goose command

> **Stale paths (checked 2026-12-05).** The repo moved to `archive/legacy/keep-warm/`
> and the Foreman to `archive/legacy/agentcraft/foreman/`; `/workspace/agentcraft/foreman`
> no longer exists, and no `agentcraft` CLI is installed. Read `/workspace/tools/thirdparty/...`
> below as `/workspace/archive/legacy/...`. There is also no `/workspace/tools/goose/`: goose
> config is user state at `~/.config/goose/`, and the retired recipes are in
> `archive/goose-recipes/` (`keep-warm.yaml` among them).

## 0. Ground truth

- Repo: `/workspace/tools/thirdparty/keep-warm`
- Checked-out commit observed: `9d7b3b0 Keep Warm: a 20-second animated short generated entirely by code`
- AgentCraft port for this session: **7881**
- Existing foremen on ports 7878, 7879 and 7880 are unrelated. Do not stop, pause, answer for, or edit them.
- This repo has **no `.blend` file**. It is a code-generated Blender 5.1/Cycles film: Python builds geometry, fur, rigs, animation, materials, lighting, render, finishing and score. Treat the source as the editable 3D scene.
- The README says the original build was written by Claude from one brief. That is authorship, not a guarantee that the repo runs as-is here.
- `media/Keep_Warm.mp4` and `media/*.jpg` are visual references only. Never copy or extract frames from them into render inputs.

## 1. Outcome

Turn this one-film pipeline into a reusable procedural style system, and add a Goose slash command named **`/kwm`** ("Keep Warm Maker") so the user can type:

```text
/kwm "<scene or film instruction / prompt>"
```

and get a new generated video in the same visual language: cold blue night, warm golden glow, soft procedural fur, stylized SDF-built characters, wind/snow atmosphere, restrained camera moves, and simple four-note musical storytelling.

The command must build the video from code. It must not copy reference frames.

## 2. Required work

### A. Reverse-engineer and document the pipeline

Work only inside worktrees of `/workspace/tools/thirdparty/keep-warm`.

Produce:

- `docs/ARCHITECTURE.md` — file-by-file map of the build chain and render chain.
- `docs/STYLE_SPEC.md` — concrete style controls: palette, materials, fur density/groom, SDF character shaping, rig/shape keys, camera grammar, lighting, snow/aurora/haze, shot timing, finishing, and score motif.

Cover at least:

- `src/geo.py` — SDF/noise geometry, quad-sphere meshes, fur groomer.
- `src/chick.py` — SDF-sculpted body, fur, eyelids, eyes, cornea, beak, rig and shape keys.
- `src/world.py` — star, snow, ice, mountains, aurora, fog/haze, snowfall and light effects.
- `src/anim.py` — splines, spring follow-through, foot planting and eye aim.
- `src/film.py` — `shot1()` through `shot6()`, cameras, acting and lighting.
- `src/render_final.py`, `src/rend.py`, `src/final.py`, `src/comp.py`, `audio/score.py`.

### B. Make the pipeline portable enough to run here

Local machine facts:

- Blender is `/usr/sbin/blender`, version 5.0.0.
- The repo expects macOS/Apple Silicon, Blender 5.1 at `/Applications/Blender.app`, Metal GPU, Python 3.11 and about 10 GB free space.
- `src/bl.py` currently hardcodes `METAL` and `prefs.metalrt = 'ON'`.
- `src/rebuild.sh` hardcodes `/Applications/Blender.app/Contents/MacOS/Blender`.

Required fixes:

- Make the Blender executable configurable, e.g. `KW_BLENDER`, defaulting to `blender`.
- Make device selection configurable, e.g. `KW_DEVICE=METAL|CUDA|CPU`, with a CPU fallback that can build low-res lookdev stills here.
- Remove or guard macOS-only paths and commands so the build can run headless on Linux.
- Add a small smoke path that builds one low-resolution still without a full render.

Do not weaken scene fidelity just to pass. If a full Cycles render is too slow, say so and keep the lookdev gate honest.

### C. Build the preset-driven generator

Create a reusable entry point, for example `bin/kwm` or `src/kwm.py`, that accepts:

- `--prompt` — the user's scene/film instruction. Free text.
- `--preset` — default `keep-warm`.
- `--name` — optional project name.
- `--seconds` — optional target duration; default a short proof length, not the full 20 s unless authorized.
- `--pictures` — `hold|true|false`, modeled on `/shs`: `hold` renders stills and stops, `true` gates then builds, `false` skips the still gate.
- `--out` — output directory.

Create `style/presets/keep-warm.json` and make it the frozen style contract. After writing the preset, freeze it; do not change thresholds or style constants silently during the run.

The generator must:

1. Turn the prompt into a shot list and story.
2. Select and parameterize character/world modules from the preset.
3. Build the Blender scene from code.
4. Render low-res lookdev stills.
5. Gate the stills against the style spec and the provided stills in `media/` as visual targets only.
6. Only after the gate passes, render the full frame sequence and assemble an MP4.
7. Report exact paths and scores.

### D. Add the Goose slash command `/kwm`

Create `/workspace/tools/goose/recipes/keep-warm.yaml` using the same recipe shape as `/workspace/tools/goose/recipes/shorts.yaml`.

It must have:

- `version`, `title`, `description`.
- `instructions` that tell Goose to call the generator with the user's prompt.
- A required `prompt` parameter.
- Optional `preset`, `name`, `seconds`, `pictures` and `out` parameters.
- `extensions` for `code_execution` and `developer`.
- Sensible `settings`, including `max_turns`.

Register it in both Goose config files:

```yaml
- command: kwm
  recipe_path: /workspace/tools/goose/recipes/keep-warm.yaml
```

Files to edit for registration:

- `/root/.config/goose/config.yaml` — this is the active config reported by `goose info`.
- `/workspace/tools/goose/config.yaml` — keep the workspace copy in sync.

Validate the recipe with:

```bash
goose recipe validate /workspace/tools/goose/recipes/keep-warm.yaml
```

Then confirm the config contains the `kwm` entry. Do not assume the command works until the recipe validates.

Expected usage after registration:

```text
/kwm "a lonely penguin chick finds a warm light in a snowstorm"
```

or, when the user supplies a scene/film instruction:

```text
/kwm "<scene/film instruction or prompt>"
```

## 3. Hard rules

- No copied reference frames. `media/` is for comparison only, never render input.
- No threshold/profile edits to force a pass.
- No full render before the still gate passes, unless the user explicitly sets `pictures=false`.
- Cap each shell/tool command at 330 s.
- Cap the first implementation pass at 10 tasks, at most 5 lookdev renders, and at most 3 critic rounds.
- On a real blocker, stop with a 6-line honest report instead of asking a product question.
- No network installs, `sudo`, push, publish, upload or deploy.
- Explicitly authorized: edits inside the keep-warm worktrees plus the two Goose config files named above for `/kwm` registration.
- Do not touch other AgentCraft ports or foremen.

## 4. Definition of done

1. `docs/ARCHITECTURE.md` and `docs/STYLE_SPEC.md` exist and describe real code paths.
2. A Linux-headless one-still smoke test succeeds, or an honest blocker is reported.
3. A preset-driven `kwm` generator exists and can take a free-text prompt.
4. `/workspace/tools/goose/recipes/keep-warm.yaml` validates with `goose recipe validate`.
5. `/root/.config/goose/config.yaml` and `/workspace/tools/goose/config.yaml` both contain `command: kwm`.
6. A sample `/kwm` run produces a generated project, lookdev stills, and either an MP4 or a 6-line honest stop report with exact paths and scores.

## 5. Final report format

Keep it to at most 6 plain lines:

```text
cmd=/kwm recipe=<path> config=<path>
preset=<path> project=<path>
lookdev=<score or honest fail> stills=<paths>
mp4=<path> seconds=<n> size=<MB>
gate=<pass|hold|fail> reason=<one line or none>
status=<done|stopped> next=<one action>
```

## 6. New AgentCraft launch command

Port: **7881**

```bash
cd /workspace/agentcraft/foreman && AGENTCRAFT_BACKEND=goose nohup node --import tsx src/main.ts --profile keepwarm --port 7881 --goose-provider opencode_go --goose-model deepseek-v4.1-flash --goose-worker-model hy4-flash --repo /workspace/tools/thirdparty/keep-warm > /tmp/foreman-keepwarm.log 2>&1 &

sleep 12
AGENTCRAFT_PORT=7881 agentcraft status
```
