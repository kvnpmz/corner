# The Corner • local prompt audit

## Scope and method

Target per the brief is GPT Astra via Goose with Codex ACP. Project root is `/workspace`. I assessed the Part 6 production prompt, the planning handoff and the film instructions they rely on. The checks concern repository evidence. Claude-specific API tuning would require a different target.

The actual entry is **`/claude-api prompt-audit`**. See `tools/anthropic-skills/skills/claude-api/SKILL.md` lines 53–61 and its `shared/prompt-audit.md` (SHA-256 prefix `d30a3bbafe2c`). Its subject is stale prompts, skills, tool descriptions and agent configuration. The sibling `harness-audit` covers agent loops. I found no `/doctor audit` definition. Goose 1.62.0's `doctor --help` only describes setup checks. Claude Code 2.1.346 is installed, but the vendored skill is absent from `goose skills list`. I executed the original Markdown procedure locally, using its inventory, path, pattern, evidence, retention and diff rules. No Claude session, slash-command execution, API request or external upload took place.

Inventory before applying the pattern tests

- `prompt.txt` (SHA-256 prefix `73d42658666d`), `README.md` lines 1–28, `.agents/agents/planner.md`, `films/ps2/corner/part5/{README,CHECKPOINT}.md`.
- `tools/make-the-film/skills/make-the-film/{SKILL,TOOLING}.md` at the regular source path. The discovery alias under `.agents/skills` is a symlink, excluded as an audit path.
- The film instructions define one planning role, zero API request builders and zero model calls in the build entry point. Speech synthesis uses local voice takes. Other projects, transcripts, user settings and unrelated agent roles were outside scope.

The guide's ownership check excluded Git history because the worktree and `.git` belong to a different UID. No attribution or ordering was inferred. The repository link listing exceeded the output limit, so I used individual path checks. Absolute references, wildcards, examples and proposed output paths were outside static existence tests, including `prompt.txt` lines 5–11, 140, 401, 486–524, 612, 783–862, 902–904, 1047, 1256, 1565–70, 1963–84, 2099–2198, 2288, 2405, 2418, 2500–04, 2517, 2572, 2679 and 3000–20, the system paths in the Part 5 README and the GPU example in TOOLING. Production checks are separate.

.env files, credential files, private keys, and a coding agent's settings and MCP files are outside this audit, so a prompt or model ID kept in one may not have been checked.

## Results

The root guide sends a fresh worker to an absent reference film and lists unavailable tools. The planning prompt also needs to preserve the user's interview rules when used separately. The current brief already distinguishes planning from execution.

| Audit group | Result |
|---|---|
| 1 • dated prompting | Zero actionable findings |
| 2 • brittle configuration | Three high-confidence stale facts |
| 3 • tool schemas | Inapplicable |
| 4 • request construction | Inapplicable. Zero redundant specialists in scope |

I ran the guide's signal searches with `grep -nE` and `grep -nEi`, then checked the matches in context. The five uppercase keywords and `!!` hit two section headings. Reasoning scaffolds and obsolete request parameters returned zero matches. The broad prohibition search hit 98 lines, including the no-upload rule, historical-production protections and explicit interview waits. Those have operational purposes. Keep the reference order, 100× artistic ambition, screenwriting order, actual listening, frame inspection and rebuild checks. No reduction in reasoning cost or model behavior change was measured.

| Evidence and pattern | Why it matters | Action |
|---|---|---|
| `README.md:7–11` • “Film 011 is the current reference film.” | `ls -d` found neither endpoint directory. `build_part5.sh:11–19` uses Python and `part5/print.py:5` pipes frames to FFmpeg. | High • rewrite the film pointer |
| `README.md:18–20` • “`reverse-engineer-video`, `tactical-explainer`” | Neither exists in the stated skills folder. A user searching there misses the working film skill. | High • rewrite discovery guidance |
| `README.md:24–27` • “`archify`, `blender-skills-arjun988`, `cli-anything`” | These and `obscura` are archived. `tools/video-pass` is absent too. | High • rewrite tool locations |

### Proposed workspace diff

These edits stay proposals under the guide's volatile-facts rule. They affect other productions. The project guide can route Corner sessions independently.

```diff
--- a/README.md
+++ b/README.md
@@ -5,9 +5,6 @@
 ## Films
-
-`films/002` … `films/011`. Each has `final.mp4`, `edit.tsx` (the raea composition) and, from 011
-on, `film.json`. Film 011 is the current reference film.
-
-    raea render edit.tsx -o final.mp4 --manifest render.json
-    raea check final.mp4 --manifest render.json --words words.json --perception perception.json
-
+
+For The Corner see `films/ps2/corner/FILMMAKING.md` for the current
+workflow and `films/ps2/corner/part5/README.md` for Something Borrowed.
+
 `raea` lives in `tools/raea-dist`; `tools/rea-video` analyses a finished video (shots, real
@@ -16,7 +13,6 @@
 ## Skills
-
-`.agents/skills/` holds the standalone skills: `delete-comment`, `reverse-engineer-video`,
-`tactical-explainer`. Skills that belong to a tool stay in that tool's repo — `TOOL-SKILLS.md`
-indexes all 240 of them across 8 tools.
-
+
+Check `.agents/skills/` for project skills. The production method lives
+in `tools/make-the-film/skills/make-the-film/SKILL.md`.
+
 ## Tools
@@ -22,6 +18,5 @@
 ## Tools
-
-`tools/` — `agent-vision-toolkit`, `archify`, `blender-skills-arjun988`, `cli-anything`, `sculta`,
-`make-the-film`, `obscura`, `polyfork`, `raea-dist`, `rea-video`, `video-pass`, `watch-skill`.
-`video-pass` is profile-driven and ships no profile; its solver modules are not in the tree.
+
+Check `tools/` for installed tools and `archive/tools-unused/` for
+retired tools. Check the episode requirements before selecting a renderer.
 `tools/bin` holds the wrappers that are on `PATH`.
```

## Changes for the next handoff

Use a small project guide with a paste-ready interview prompt. The Part 6 brief has 15,045 words in 108,049 bytes, plus 18,004 bytes across the seven starter files at lines 415–421. Those counts are a baseline for startup reading only. Let shared code own deterministic checks. In particular, Part 5's `review.py:28` stops after three 540-frame pages and `verify.py:52` assumes one matching shot per performance. A different edit needs coverage driven by its actual length and a separate map of visible cast and audio.

The general planner's lines 8–12 say “Do not make a prompt until we agree on the spec.” The Corner's specific instructions at `prompt.txt:2135–37,3093–3131` take precedence here. Keep that planner intact. Put the ordinary-chat question, explicit wait, ban on background investigation and single post-interview handoff directly in the pasted prompt. Test the text before delivery. A future live session should test that the first response contains exactly one question and no tool calls.

`goose run --help` supports recipe files and interactive continuation. Neither ensures that interview behavior. A versioned Markdown playbook can retain the archived playbook's useful failure, correction and evidence format without its old production limits. Make the Film already exists in discovery. A second skill and user-level recipe add installation work. Skill Distill's fresh student trials would suit a later controlled test of shot repair by another model. No transfer campaign was needed here.

## Changes applied for The Corner

The local FILMMAKING.md supersedes the historical film directions for this series. Its 4,438 bytes lead to rendering code, quality requirements, dependency locations and selective restoration details. The scoped 1,272-byte PLAN_NEXT.md replaces the general planner for new Corner interviews. It retains the explicit wait and ordinary-chat-only requirement. The smoke test checks for those instructions. This tests prompt contents, not the behavior of a future model. Commands now perform the repeated scheduling, take validation, frame-clock, review and sync work. No edits to unrelated instructions, global configuration or user recipes were needed.

The evaluated workspace exposes make-the-film in .agents/skills. Goose recipes and the older archived playbook require extra discovery or installation. Plain repository documentation and the two-session handoff travel with the archive. Skill Distill would add repeated fresh student trials for a different goal. Consider that later only for transferring a narrowly testable procedure such as reproducing a preset preview in a different harness. Keep editorial judgment and listening in the filmmaker's hands.
