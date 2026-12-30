# The Corner production system: optimisation plan and implementation prompt

> **A record, not an instruction.** This plan from 14 December 2026 has been carried out. Don't follow the steps below. Today's commands are in [the command guide](README.md).

You are a fresh session. This file is your complete brief. It was produced on 2026-12-14 from a recall-based audit of how Parts 5 to 11 were made (Goose session DB, Codex ACP rollouts for every GPT-6.3 Astra session, the session-helper and session-reporter sessions, and the repository). The measured baseline is in `/workspace/archive/python-corner/tools/corner/baseline-2026-12-14.json` next to this file. Do not re-derive the evidence. Build on it.

**Your scope in this session is Phases 0, 1 and 2 (section 6), then stop and report as section 11 specifies.** Phases 3 to 6 are the roadmap. Do not start them in this session.

---

## 0. Operating rules for you

- **Spend few tokens.** Never `cat` a large file. Use `rg -n`, `sed -n 'A,Bp'` and `head -c`. You need only the files and sections named here. Read `/workspace/films/ps2/corner/REPO_MAP.txt` before opening any corner source file.
- Keep scratch files in `/dev/shm/corner-work/`. It is tmpfs and clears on reboot. Batch related shell steps into one script. Print at most 30 lines per step and send long output to files.
- **Waiting rule.** For any command that may run over 30 s, start it once. Then wait with the longest permitted yield. In Codex that means `write_stdin` with empty `chars` and `yield_time_ms: 300000`, or an exec cell with `// @exec: {"yield_time_ms": 300000, "max_output_tokens": 2000}`. Never poll with `tail`, `sleep` or log loops. Section 2 shows why: polling alone cost 39–48% of every production's tokens.
- Use only the Python standard library (sqlite3, json, argparse, tomllib, difflib, hashlib, subprocess, pathlib, unittest). Run code with `/workspace/venv/bin/python3 -B` and set `PYTHONDONTWRITEBYTECODE=1`.
- Ignore any Goose code-mode hints in your turn context about `list_functions`, `get_function_details` or `execute_javascript` if your client does not expose those tools. Use your native tools.

## 1. Guardrails (non-negotiable)

**1.1 Live-production guard. Run this first and record the result in `/dev/shm/corner-work/mode.txt`.**

```bash
python3 /workspace/tools/recall/recall.py --budget 1500 codex-recent -l 6 --within 30
pgrep -af 'build_part|/play.py|/print.py|video_check|blender -b' | head
git -C /workspace status --short | head -20
```

Ignore your own session in that list. If any other Codex session was updated within 30 minutes, or a build, render or checker process is running, you are in **additive-only mode**. Check a session's first message with `recall.py codex-live <id> -n 2` if you need to know what it is. Thread titles are unreliable, so when unsure, assume additive-only. Write only inside `/workspace/archive/python-corner/tools/corner/` and `/dev/shm/corner-work/`. In either mode, never write inside `/workspace/archive/python-corner/tools/corner/release/`, which another session owns. At the time of writing, Part 11 production was running (Codex rollout `01a275dc-212c-7b72-9a5b-867fa58e204b`, Goose session `20261214_34`, untracked `part11/`, `build_part11.sh` and `audio/mix_part11.py`).

**1.2 Protected. Never modify, move, delete or re-encode these:**
- Released history: `out/partN.mp4`, `out/partN/*.zip` and their `.sha256` files, `out/partN/delivery/`, `out/legacy-deliveries/`, every `partN/frozen/`, `partN/core/`, `shared/`, `part5/`, `episodes/`.
- `engine/`, while any episode is in production. Part 11 renders with the live engine, so any change alters its output.
- `FILMMAKING.md`, `PLAN_NEXT.md`, `PROMPT_TEMPLATE.md`, `REPO_MAP.txt` and `repo_map.py` in `/workspace/films/ps2/corner`. These stay untouched until Part 11 is released and the user approves Phase 3. Part 11's release edits the guides and packs them byte-identically.
- Everything the Part 11 session owns: `part11/**`, `build_part11.sh`, `audio/mix_part11.py`, `out/part11/**`, `media/*part11*`.
- `~/.config/goose` (including the `/agt` hub in `recipes/pair/`), `~/.codex`, `/workspace/.agents/**` and `/workspace/tools/recall/**`. These belong to the auto-monitor work and your agent setup. For these, write proposals (diffs) only.

**1.3 No build or release commands against real episodes.** Never run a `build_partN.sh` mode, `partN/rebuild.py`, `release.py`, `package.py` or `deliver.py` for Parts 5 to 11 in this session. They write into `out/` or correctly refuse. Test with fixtures, read-only commands and `--dry-run`.

**1.4 No commits, pushes, branch switches, uploads, network calls or `/mnt` writes.** Leave changes uncommitted and list them in the report.

**1.5 Read session data read-only.** Open `~/.local/share/goose/sessions/sessions.db` as `file:…?mode=ro` with `PRAGMA query_only=1`. Open rollouts with `"rb"`.

**1.6 Protected snapshot.** Before writing anything, record:

```bash
cd /workspace/films/ps2/corner && find engine part10 FILMMAKING.md PLAN_NEXT.md PROMPT_TEMPLATE.md REPO_MAP.txt build_part10.sh -type f -not -path '*/runtime/*' -print0 | sort -z | xargs -0 sha256sum > /dev/shm/corner-work/protected-before.sha256
```

At the end, run `sha256sum -c --quiet` on that file. Also confirm that `sha256sum out/part10.mp4` still equals `95df0b345d82a5a6d42dc4ee152ba9c6a6c66299fc0c571b4ef33b92933f1dac`.

If the code disagrees with this plan, trust the code. Take the lower-risk option and note it in the report.

---

## 2. Evidence (measured; full numbers in the baseline JSON)

### 2.1 Per-episode baseline (Codex production session, plus all sessions in the episode's window)

| Part | Prod active min | Turns | Model calls | Input tokens | Output | Images | Astra $ | Busy h (all sessions) | Human msgs (all sessions) |
|---|---|---|---|---|---|---|---|---|---|
| 5 | 45 | 2 | 182 | 26.9M | 92k | 148 | 4.0 | 1.4 | 39 |
| 6 | 40 | 1 | 175 | 23.1M | 75k | 59 | 11.9 | 1.8 | 73 |
| 7 | 107 | 7 | 508 | 72.8M | 204k | 226 | 19.2 | 3.9 | 193 |
| 8 | 105 | 6 | 539 | 78.7M | 193k | 128 | 16.1 | 2.8 | 146 |
| 9 | 121 | 8 | 544 | 76.6M | 217k | 153 | 23.9 | 7.5 | 390 |
| **10 (reference)** | **110** | **3** | **605** | **93.3M** | **181k** | **111** | **24.3** | **3.0** | **123** |
| 11 (running, partial) | 44+ | 1 | 262+ | 37.6M+ | 77k+ | 70+ | n/a | 1.7+ | 87+ |

Medians for Parts 7–10: 108 production minutes, 542 calls, 77.7M input tokens, $21.5, 3.45 busy hours and 170 human messages. More than 98% of input tokens were cache hits. Total GPT-6.3 Astra spend across all sessions was $105.5.

### 2.2 Where the time goes (Part 10)

- **Compute is small.** A full render of 1,702 frames at 720 × 1280 with MSAA 4 takes 183.6 s. The forced preflights take 26.5 s and 31.7 s. A whole `candidate` build (prep, gates, tests, models, render, checks) takes about 10 minutes.
- **Production turns.** It took 63 minutes and 358 tool calls to reach the first candidate. You reviewed for 9 minutes. One audio note took an 18-minute iteration (130 tool calls). Approval came after an 18-minute wait. Release (tier 2) took 29 minutes and 111 tool calls; Part 9's took 24 minutes and 94 tool calls.
- **Model latency is the critical path.** About 85 of the 110 active minutes were model generation between tool calls: 605 calls at about 8.4 s each with `effort=max`. Tool wall time was about 12 minutes, because builds run in background shells and are polled.
- **Helper sessions dominate busy time, but they cost attention, not money** (free providers). In every episode from 7 to 10, helper and monitoring sessions were busier than production: Part 7 2.9 h against 1.8 h, Part 8 2.2 against 1.4, Part 9 5.9 against 2.1, Part 10 2.3 against 1.8.

### 2.3 Where the tokens go

- **Per turn (Part 10).** Reaching the first candidate took 361 model calls and 52.0M input tokens. One audio note took 132 calls and 20.4M. The release took 112 calls and 20.9M. Tier 2 is deterministic work, yet it cost as much as a creative iteration.
- **Context growth.** Over the first 25 calls, context grows from 21k to 119k tokens (FILMMAKING.md, a 44k-character prompt, scripts and code). The median call then carries 168k tokens, and there are 3 or 4 compactions per production. Cost scales with calls × context, so it grows roughly with the square of the number of calls per context window.
- **Polling.** Model calls triggered by a `wait`, a poll or a log tail took 38.9% of input tokens in Part 8, 46.0% in Part 9 and 47.9% in Part 10 (283 calls, 44.7M tokens). Part 11 is at 28.9% so far. Codex `exec_command` yields after at most 30 s. A 10-minute build therefore costs about 20 calls unless waits use the 300 s `write_stdin` poll.
- **Most-read paths are logs.** `out/part10/verification/build.log` was read 63 times, `out/part8/verification/candidate.log` 58 times and `out/part9/verification/exhaustive.log` 47 times. FILMMAKING.md was read 21 times (about 95k characters) across the Part 7–11 productions.
- **Tool results by category.** Calls following check outputs took 8–14% of tokens, reads 8–13% and media 6–10%. Codex reasoning is encrypted (empty summaries), so only call counts and latency are observable.
- **Minor waste.** Goose appends code-mode instructions to every ACP turn (742 characters), and Codex agents probed for those non-existent tools 5 to 8 times per session. Part 5's second turn replayed 188k characters of earlier Goose conversation into a recreated ACP provider session. Never change provider or model mid-session.

### 2.4 Where the human goes

There were 926 typed messages across Parts 5–11. 868 went to helper, reporter, fix or investigation sessions, 36 to planning sessions, and only 22 to production sessions (3 to 8 each). By intent: 162 drafting prompts, 101 checking progress, 71 fixing tooling (recall, agents, Goose), 59 release or git, 102 story questions and 419 acknowledgements or follow-ups. Typical loops were "update?", "use recall properly", "ugh full!!!" (helper context exhausted) and "still wrong… shorter" (writing a prompt for a prompt). Helpers ran on free providers and used 72–153M tokens per episode window. Those tokens cost nothing, so the only cost is your attention. A separate session is already building an automatic monitor for that (Goose `20261214_36`, Claude Code `8eb6d4f8`, started 2026-12-14 19:56 UTC). It pushes periodic recall-based summaries of active sessions into the Goose UI, probably via the `/agt` hub in `~/.config/goose/recipes/pair/`. **Do not build a competing monitor.** The money and the waiting are in the paid GPT-6.3 Astra production sessions (sections 2.2 and 2.3).

Planning is already lean in Part 11: four one-word answers, about 10 minutes, with the brief written to a file. Part 10, by contrast, needed three planning sessions and regenerated a 36–48k-character prompt in chat at every revision.

### 2.5 Where the code goes (the ratchet's debt)

- **Every episode forks the previous one.** Part 11 shares 37 of its 41 files with Part 10 and carries about 82% of their lines. Six are identical: `villa.py`, `coupe.py`, `tailor.py`, `district.py`, `characters/skip.py` and `transcribe.py`. At least 90% similar: `company.py` (584 lines), `food.py`, `eye_review.py`, `smoke.py`, `plates.py`, `inspect_edit.py`, `performance_review.py`, `words.py`, `audition.py` and `study.py`.
- **What is genuinely new per episode:** `acting.py`, `board.py`, `cut.py`, `readings.py`, `foley.py` and `exhaustive.py`, any new characters or mechanics (`characters/ex.py`, `attack.py`, `contact.py`, `review_cut.py`), plus the data JSON.
- **The wrappers are near-identical.** `build_partN.sh` differs between episodes only in N and its release modes. Part 11 dropped `release.py`, `package.py`, `rebuild.py`, `deliver.py`, `publication.py` and `render_proof.py` and has no `promote`, `verify`, `pack` or `deliver` modes. Its tier 2 would have to re-create about 550 lines of release tooling, the Part 10 total.
- **The Strategy registry is half-adopted.** `engine/registry.py` defines five operations validated by arity. But the strategies import episode-local `company.py`, and legacy actors bypass the registry, so there are two code paths.
- **The docs accrete.** FILMMAKING.md (33.5 KB) gains continuity text every episode. `part10/EPISODE.md` is long prose that duplicates it, while `episodes/part9/EPISODE.md` is the intended card of at most 15 lines.
- **No frame cache.** Parts 10 and 11 have no frame or shot cache, so every iteration re-renders every frame.

---

## 3. Is 100× realistic? Evidence-based targets

| Dimension | Baseline (Part 10) | Realistic after Phases 1–5 | Stretch | Limiting factor |
|---|---|---|---|---|
| Polling tokens | 44.7M | < 2M (> 20×) | ~0 | none |
| Release agent time / tokens | 29 min / 20.9M (112 model calls) | 0–3 min / < 0.5M | 0 (CLI, unattended about 15 min of compute) | isolated rebuild compute |
| Production input tokens | 93.3M | 5–12M (8–18×) | 1–2M (50–90×) for routine episodes | creative authoring and visual-review calls |
| Human messages per episode | 123 (median 170) | 10–15 (10×) | 6–8 (20×) | interview, review notes and SHA approval are deliberate |
| Busy hours per episode | 3.0 (median 3.45) | 0.8–1.2 (3–4×) | 0.6 | sequential continuity, human review, about 10 min per verified candidate, 8 s per model call |
| Episode-local Python | 3.9–4.4k lines, ~80% copied | ≤ 1.5k lines, ≤ 10% copied | ≤ 0.8k lines, data-only routine episodes | genuinely new capabilities |
| Astra cost per episode | $24.3 | $2–5 | < $1 | tokens |
| Growth to episode 1001 | linear (docs, prompt and code grow) | constant per episode | constant | enforced by fitness functions (section 10) |

**Conclusion.** 100× is reachable for the measured waste categories: paid polling and release tokens and progress-check messages can all go to near zero. It is also a fair stretch target for tokens on routine episodes. It is **not** reachable for wall-clock time per episode. Four things bound that at roughly 3–5×: (1) the story is sequential, so episodes cannot run in parallel; (2) the human interview, review and SHA gate are deliberate; (3) each verified candidate needs about 10 minutes of compute on this Iris Xe host; (4) creative steps need max-effort model calls at about 8 s each. The system-level win is **constant marginal cost**: episode 1001 should cost what episode 12 costs, instead of growing. A language rewrite (C# or Rust) would not help. Python compute is about 10 minutes of a 3-hour episode, and model round-trips are the bottleneck.

---

## 4. Architecture verdict

**Strategy is the right tool for interchangeable behaviour selected by ID:** characters (already in place), sets and locations, props, check rules, voice or TTS backends, and render quality profiles. Keep today's shape: plain modules implementing a small function protocol, registered explicitly and validated for arity. Add `typing.Protocol` declarations for documentation and static checks. Do not turn modules into class hierarchies.

**Strategy alone does not fix the measured costs** (orchestration, polling, copy-forward, doc growth). Complement it with these, in priority order:

1. **Facade + Command.** One `corner` CLI is the only interface agents and humans use. Each subcommand is a registered Command module, so adding a command never edits the core.
2. **Template Method / Pipeline.** A fixed stage order (voices → cut → mix → plates → prepare → gates → preflight → tests → models → render → checks → candidate) with episode hooks. Each stage logs input and output hashes, which later allows unchanged stages to be skipped.
3. **Adapter.** Wrap legacy actors (M, G, D and the guests) behind the five-operation protocol from the *episode roster*, not the engine, so there is one dispatch path. Wrap old per-episode wrappers behind the CLI so old episodes keep working unchanged.
4. **Registry + versioned library.** Reusable sets, props, characters, wardrobe and checks live once in `library/` (content), separate from `engine/` (mechanism). Episodes import them and never copy them. A release seals the engine together with the library modules it used.
5. **Specification / Composite.** Checks are named, composable rules with IDs; the hooks in `video_check.py` already approximate this.
6. **Observer / event log.** Every CLI command appends JSON events (phase, seconds, result, hashes) to the episode's `events.jsonl`, so status and metrics need no LLM.
7. **Memento.** Keep sealed release snapshots exactly as they are. Content-addressed deduplication of frozen engines is **not** worth doing, because frozen code is never maintained.
8. **Builder.** An episode manifest assembles cast, sets, props and cameras from the library.

**Principles.**
- Dependency rule: episode → library → engine, and never episode → episode.
- Open/Closed.
- Rule of Two for promotion: promote a module when a second episode reuses it unchanged. This matches make-the-film's "Shared code comes out of two shots that already work."
- Strangler Fig: new episodes adopt the new structure, old ones stay frozen.
- A golden-master check before and after every structural move. Use the existing seam test, which renders Part 9 frames 62, 840 and 1450 with the live engine and compares their raw-RGB SHA-256s with `before.json`. Run it from a `/tmp` copy so nothing is written beside the originals:

  ```bash
  cd /workspace/films/ps2/corner && unset PYTHONOPTIMIZE LIGHT PALE OLD_CAST LABEL ROUGH SILENT
  v=out/part10/verification; d=$(mktemp -d /tmp/corner-seam.XXXXXXXX); cp "$v/seam.py" "$v/before.json" "$d/"
  PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH="$PWD/engine:part9:part5/lib:part9/runtime" /workspace/venv/bin/python -B "$d/seam.py" after "$PWD/engine"
  cmp "$v/seam.py" "$d/seam.py" && cmp "$v/before.json" "$d/before.json" && cat "$d/seam.txt"
  ```
- Fitness functions: automated budgets that stop complexity creeping back.
- One ADR of at most 30 lines per decision.
- YAGNI: no dynamic plugin discovery, no DI framework, no language boundary.

**Avoid:** big-bang refactors; editing frozen releases; moving released paths (it breaks restores); and migrating legacy characters one per episode by hand when one adapter can cover them all.

---

## 5. Target system (end state)

- **The `corner` CLI** at `/workspace/archive/python-corner/tools/corner/corner`, later linked into the project and venv. It starts as a facade over the existing wrappers (v1, zero behaviour change). It becomes a native generic pipeline for new episodes (v2, strangler) and then episode-as-data authoring (v3).
- **An episode** is `partN/` holding data (SCRIPT.md and the shots, cameras, animation and performance JSON), the brief, the roster and novel code only. `library/` holds promoted modules. `engine/` holds mechanisms plus a generic release toolchain that is sealed with it.
- **Docs.**
  - FILMMAKING.md keeps only the stable process (≤ 12 KB).
  - `PRODUCTION_RULES.md` holds the reusable production instructions, referenced by path from every `PROMPT.md`.
  - Continuity lives in the latest `EPISODE.md` card plus a series state file.
  - `PLAN_NEXT.md` keeps its interview protocol unchanged.
- **The per-episode loop you run:**
  1. `corner prompt plan 12`, then paste the result into a fresh session and answer 3 to 6 one-word questions.
  2. `corner prompt produce 12`, then paste the result into a fresh session.
  3. Progress arrives on its own from the auto-monitor in the Goose UI. `corner status 12` supplies the Corner-specific detail.
  4. Watch the candidate. Send notes with `corner prompt iterate 12 --notes "…"`.
  5. Approve with `corner release 12 --sha <sha>`, which runs unattended without an LLM (Phase 4). Until then, use `corner prompt release 12 --sha <sha>`.
  6. `corner metrics` appends the episode's KPIs. The next planning session picks one improvement from the backlog (section 10).

---

## 6. Phases, prioritised by ROI and risk

| # | Item | Evidence | ROI | Risk | Phase |
|---|---|---|---|---|---|
| 1 | `corner metrics` + baseline | needed to prove any gain | high | none | 1 |
| 2 | `corner status --json`: Corner-specific state (stage, candidate SHA, checks, builds, live agent digest) for agents and as one input the auto-monitor can call | recall knows sessions but not episode stage, gate or check results | medium | none (read-only) | 2 |
| 3 | `corner prompt` kickoffs | 162 prompt-drafting messages | high | none | 2 |
| 4 | Blocking build and check wrappers with short digests, plus the waiting rule | 39–48% of tokens follow polls | very high | very low | 2 (tool), 3 (rule) |
| 5 | `PRODUCTION_RULES.md` by reference; slim PROMPT.md | P10 prompt 44k characters, P11 18.5k | high | low (docs) | 3 |
| 6 | FILMMAKING diet (≤ 12 KB) + card-based continuity | 33.5 KB read 21 times | high | low–medium | 3 |
| 7 | Guide drafts at tier 1, so tier 2 is deterministic and planning N+1 can overlap release N | 24–29 min release turns | high | low | 3 |
| 8 | Generic release toolchain + `corner release` (agent-free tier 2) | 94–111 calls per release; Part 11 lacks the tools | high | medium (safety-critical); do dry-run first and reuse Part 10 code | 4 |
| 9 | `library/` + `corner new` (stop copy-forward) | 82% of lines carried, 6 identical modules | high | medium; seam-guarded, new episodes only | 4 |
| 10 | Legacy actor adapter (one dispatch path) | two code paths | medium | medium; requires RGB-identical frames | 5 |
| 11 | Promote shared review and check tooling | 0.84–0.96 similar | medium | low–medium | 5 |
| 12 | Action library + timeline data for acting | `acting.py` rewritten each episode | high long-term | medium–high | 5 |
| 13 | Series state + planning continuity lint | 102 late story-QA messages | medium | low | 5 |
| 14 | Run pre-render checks in parallel with the render | about 5 of a 10-minute build | medium | medium (determinism) | 6 |
| 15 | Incremental preview renders for iterations | 3-minute full render per note | low–medium | medium | 6 |
| 16 | Headless `codex exec --json -o` runs, structured brief via `--output-schema` | turn-context noise, prompt drift | low–medium | low | 6 |

### Phase 0: guard and setup (now)

1. Run 1.1 and 1.6. Create `/workspace/archive/python-corner/tools/corner/{cornerctl/commands,cornerctl/sources,templates,tests/fixtures,metrics,proposals}`.
2. Write `corner.toml`. It sets the project root `/workspace/films/ps2/corner`, the venv Python, the checker `/workspace/archive/python-corner/tools/video_check.py`, the recall path and the budgets from section 10. It also holds per-episode overrides such as the wrapper name and the list of review tools.

### Phase 1: `corner metrics` (read-only; now)

1. Implement `cornerctl/sources/goose.py` and `cornerctl/sources/codex.py` exactly to the definitions in section 8.
2. Seed `metrics/sessions.toml` from `baseline-2026-12-14.json` → `episodes.PN.sessions` and the window starts in `method`.
3. Running `corner metrics --episodes 5-10 --json` must reproduce, within ±2%, the baseline's `prod_calls`, `prod_input_M`, `prod_active_min`, `busy_h` and `human_msgs`, plus Part 10's poll share (0.479). Report Part 11's fresh numbers.
4. `corner metrics --discover N` lists candidate Goose and Codex sessions for a new episode. It matches `/(plan|make|produce).*corner.*part\s*N\b/i` against Goose names, first messages and `~/.codex/session_index.jsonl` thread names, and prints a TOML block to paste into `sessions.toml`.
5. `--write` appends one JSON line per episode to `metrics/episodes.jsonl`. **Done when** the acceptance numbers match, the command runs in under 15 s, and default output is at most 25 lines.

### Phase 2: CLI v1 (now), then STOP

Implement the commands in section 7, in this order. Each needs unit tests with fixtures.

1. **Core.** `cli.py` (argparse), the command registry, the output contract, exit codes, config loading, and `corner help --json`.
2. **`doctor`** (read-only). Reports venv Python, ffmpeg and ffprobe versions, the EGL renderer (one standalone ModernGL context), Blender and raea paths and versions, free disk, project git status counts, and the live-production guard from 1.1.
3. **`status [N]`** (read-only). It must work on the live Part 11 session and on released Part 10, which should show the master SHA verified and the delivery present.
4. **`prompt plan|produce|iterate|release N`.**
   - `corner prompt produce 11` must reproduce byte-for-byte the kickoff you actually pasted: `Make The Corner Part 11 by following /workspace/films/ps2/corner/part11/PROMPT.md to the letter, working autonomously until the checked full-resolution review candidate is ready, then stop for my explicit SHA-256 approval.`
   - `prompt release` refuses with exit 3 unless `--sha` is 64 hex characters and equals `out/partN/candidate.sha256`.
   - `prompt produce` and `prompt iterate` still print when the brief does not exist yet, but add a warning line and `brief=missing` to the RESULT line, with exit 0.
5. **`build N MODE [ARGS…]` and `check N [--deep]`.** Blocking runners with log capture and digests (section 7.3). Test them with `tests/fixtures/fake_build.sh`, which prints PASS, FAIL, Traceback, `Encoded … 183.64` and sha lines. Do not run them against real episodes in this session.
6. **`gate N --sha SHA`** (read-only). `corner gate 10 --sha 95df0b34…` must print PASS, and a wrong SHA must exit 3.
7. **`release N --sha SHA --dry-run`.** If `/workspace/archive/python-corner/tools/corner/release/corner-release` exists (built from `proposals/RELEASE-BRIEF.md` by another session), make `corner release` a thin pass-through to it and skip the rest of this item. Never edit files under `release/`. Otherwise it prints the ordered tier-2 plan derived from the episode wrapper's modes, and checks preconditions without executing. For Part 10 it reports "already released". For Part 11 it lists the missing release modes and scripts.
8. **`lint [N]`.** Report-only fitness functions (section 10). Record the current violation counts as the baseline.
9. **Tests.** Run `cd /workspace/archive/python-corner/tools/corner && /workspace/venv/bin/python3 -B -m unittest discover -s tests`. Fixtures are a synthetic rollout JSONL with every event type from section 8, plus a tiny Goose SQLite database built in `setUp`. The whole suite must finish in under 10 s.
10. **`README.md`** of at most 60 lines: install, commands, output contract and examples.
11. **Proposals.** Write these to `/workspace/archive/python-corner/tools/corner/proposals/` and **do not apply them**:
    - `monitor-integration.md`, at most 20 lines. It explains how the auto-monitor can call `corner status N --json` to add episode stage, candidate SHA and check results to its summaries. Before writing it, check with recall what the monitor session built. If recall gained a JSON or data API, reuse it in `cornerctl/sources` instead of parsing rollouts twice.
    - `PRODUCTION_RULES.md`. Extract the "Reusable production instructions" from `PROMPT_TEMPLATE.md` and add these rules:
      - Use `corner build`, `check` and `gate`.
      - Follow the waiting rule with a `max_output_tokens` of 2000 or less.
      - Read logs only through digests.
      - Keep findings in `out/partN/verification/review-notes.txt`.
      - At each candidate, write `out/partN/verification/guide-draft.md` holding the exact replacement "Continuity facts" text and the EPISODE card, without editing the guides.
      - Ignore Goose code-mode hints.
    - `PROMPT_TEMPLATE.md.diff`. Replaces the reusable section with one line that references `PRODUCTION_RULES.md`. Expected PROMPT.md size is at most 10 KB.
    - `PLAN_NEXT.md.diff`. Continuity comes from the latest EPISODE card. The interview protocol is unchanged. The planner writes only "Episode specifics".
    - `FILMMAKING-split.md`. A section map of what moves where, with resulting sizes. The target is at most 12 KB.
    - `ADR-0001-corner-cli.md`, `ADR-0002-library-and-strategies.md` and `ADR-0003-release-by-cli.md`, each at most 30 lines.
    - `IMPROVEMENTS.md`. The ranked backlog from the table above, for the ratchet protocol.
12. **STOP.** Report as section 11 specifies.

### Phase 3: adopt (after Part 11 is released and delivered, the user approves, and before Part 12 planning)

1. Apply the proposals to the guides and template. Keep the planning protocol and the release gate identical in substance. Regenerate the repo map.
2. Link the CLI: `ln -s /workspace/archive/python-corner/tools/corner/corner /workspace/venv/bin/corner`.
3. If the auto-monitor exists, wire `corner status --json` into it only with the user's OK.
4. Expected Part 12 effect: poll share at most 10%, production calls at most 350, human messages at most 40.

### Phase 4: release and scaffolding (Parts 12–13, one structural step per episode)

1. **Generic release toolchain.** Pulled forward on 2026-12-14 into `/workspace/archive/python-corner/tools/corner/proposals/RELEASE-BRIEF.md`, which seals a copy of the tool into each release instead of changing `engine/`. If that tool exists, this item only adopts it in the template. The original design follows: generalise `part10/{release,package,rebuild,deliver,publication,storage}.py` into `engine/release/`, parameterised by episode. Add an inventory-only mode that reproduces Part 10's recorded package inventory exactly without writing anything; that is the regression test. Then add `corner release N --sha S [--until verify|--from pack]`, which is resumable through `out/partN/release-state.json`. It applies the tier-1 guide draft deterministically after verify and before pack. Its first real use is on Part 12.
2. **`library/`.** Write an ADR deciding the PYTHONPATH order. Promote the six modules that were identical between Parts 10 and 11. Only new episodes import them.
3. **`corner new N`.** Scaffolds `partN/` from templates: `run`, a thin wrapper delegating to `corner build`, the roster, data stubs and a README. It never copies the previous episode.

### Phase 5: structural ratchet (Part 13 onward, one item per episode)

These are items 10 to 13 of the table. Each needs the seam test before and after, RGB-identical matched frames for affected characters, one ADR and the `corner lint` budgets.

### Phase 6: speed experiments

These are items 14 to 16. Measure before and after with `corner metrics`, and keep only the wins. Every approval candidate is a full render. The isolated rebuild's byte-identity check stays as the safety net.

---

## 7. CLI specification

### 7.1 Commands

```
corner [--project DIR] [--json] [--quiet] COMMAND [ARGS]
  doctor                                   environment + live-production guard (read-only)
  status [N] [--watch SECS]                episode stage + live agent digest (read-only)
  metrics [--episodes A-B] [--discover N] [--write]
  prompt plan N [--decision TEXT]...
  prompt produce N
  prompt iterate N --notes TEXT|@FILE
  prompt release N --sha SHA
  build N MODE [ARGS...]                   blocking facade over build_partN.sh MODE
  check N [--deep]                         video_check --force; digest
  gate N --sha SHA                         sidecar + bytes + named SHA (read-only)
  release N --sha SHA --dry-run            tier-2 plan and preconditions (execution: Phase 4)
  lint [N]                                 fitness functions (report-only in v1)
  help [--json]                            catalogue, ≤ 2 KB as JSON
```

Prompt templates live in `templates/`, built from the messages you actually sent:
- **plan:** `Plan The Corner Part {N}, following /workspace/films/ps2/corner/PLAN_NEXT.md to the letter.` Add a paragraph per `--decision`.
- **iterate:** `Continue Part {N} as one more Tier 1 iteration only. Apply these notes: {notes} Then re-render the candidate, refresh candidate.sha256, record findings in out/part{N}/verification/review-notes.txt and stop at the gate. Do not promote, pack, deliver or edit FILMMAKING.md or PLAN_NEXT.md.`
- **release:** `I approve Part {N} for release, SHA-256 {sha}. Verify it, then complete Tier 2 exactly as part{N}/PROMPT.md specifies.`

### 7.2 Output contract

- **Default output:** at most 15 lines (status at most 20). No colour, no progress bars, no prompts. The last line is always `RESULT <ok|fail|refused|error> cmd=<name> ep=<N> secs=<t> [log=<path>] [key=value…]`.
- **`--json`:** exactly one object, `{ok, result, cmd, episode, secs, summary[≤15], artifacts{}, errors[], next[], log}`.
- **Exit codes:** 0 ok, 1 a check or build failed, 2 usage error, 3 refused by a guard (released episode, SHA mismatch, lock held, protected path), 4 environment error.
- **Errors** always name the next command to run. Mutating commands accept `--dry-run`. A lock at `/dev/shm/corner-locks/partN.lock` (holding the pid) prevents concurrent builds of one episode.

### 7.3 Runner and digest

- Run the subprocess with the episode wrapper's environment. Stream the full output to a log, not to stdout. Use `out/partN/cli/<cmd>-<UTC>.log` when writing there is allowed, otherwise `/dev/shm/corner-logs/`.
- Refuse (exit 3) any MODE for a released episode, meaning one where `out/partN.mp4` exists.
- **Digest rules:** lines matching `^(PASS|FAIL)\b`, `Traceback`, `Error|AssertionError`, `^Encoded .* [0-9.]+$`, `status (pass|fail)`, `verification_seconds`, and 64-hex SHA lines. Also include elapsed seconds and the artifact paths that exist afterwards (`candidate.mp4`, `candidate.sha256`, contact sheet).
- **On failure:** print the 20 lines around the first error, capped at 2 KB.
- Append one JSON event per command (`{ts, cmd, ep, mode, secs, result, sha?}`) to `out/partN/cli/events.jsonl`, or to the fallback log directory.

### 7.4 Status

**Stage detection, first match wins:**
1. released: `out/partN.mp4` and the delivery exist.
2. releasing: `partN/frozen/` exists but no master.
3. candidate-ready: the sidecar verifies and the agent's last turn completed.
4. building: a build or render process exists for N.
5. in-production: `partN/` has code.
6. planned: `partN/PROMPT.md` exists.
7. not-started.

**Finding the live agent.** Consider the rollouts modified in the last 48 hours: `~/.codex/sessions/*/*/*/rollout-*<id>.jsonl`, with names from `~/.codex/session_index.jsonl`. Choose the newest whose first `UserMessage` (read from the head of the file) matches `(make|produce)\s+(the\s+)?corner,?\s*(—|-)?\s*part\s*N\b` (case-insensitive), or whose `thread_name` matches `corner.*part\s*N\b` and does not start with "Plan". Codex auto-names threads unpredictably: Part 8 is "The Fourth Burger animated short film" and Part 9 "Part 9 eye approval checkpoint". The kickoff text from `corner prompt produce` is therefore the reliable key. Get counts by streaming the whole file, cached by byte offset under `/dev/shm/corner-cache/`. Recent items come from the last 1 MiB only.

**Report:** age of last activity, turns, model calls, input tokens, compactions, and whether it is waiting for the user (the last event is `task_complete`). Include the last 3 assistant commentary lines (160 characters each) and the last tool command (120 characters). Report running processes, and the candidate SHA prefix with frames and duration from ffprobe (cached by mtime and size). End with a "next" hint, for example `review out/part11/candidate.mp4, then corner prompt release 11 --sha <sha>`.

### 7.5 Extensibility

Each command is `cornerctl/commands/<name>.py` exposing `NAME`, `HELP`, `add_arguments(parser)` and `run(args, ctx) -> Result`. `commands/__init__.py` imports them explicitly into a dict, with no dynamic discovery. Project-specific behaviour lives in `corner.toml`, which keeps the CLI reusable for another series under `films/<style>/<name>`.

---

## 8. Data sources and metric definitions

- **Goose (UTC Unix seconds).**
  - `sessions(id, name, provider_name, model_config_json, accumulated_total_tokens, accumulated_cost)`.
  - `messages(session_id, role, content_json, created_timestamp)`, where `content_json` is a list of parts typed `text`, `toolRequest`, `toolResponse` or `thinking`. For Codex ACP sessions, tool outputs are empty here; use the rollouts.
  - `usage_ledger(session_id, model, input_tokens, output_tokens, cache_read_tokens, cost)`.
- **Human message.** A `role=user` part of type `text`, after removing `<turn-context>…</turn-context>`. It must be non-empty and must not start with `Conversation context from goose`.
- **Busy time.** The union over all Goose sessions (any topic) of intervals formed by consecutive message timestamps less than 300 s apart, clipped to the episode window. The window runs from the first planning or helper session for N to the first for N+1. Count human messages by their own timestamps inside the window. For the baseline reproduction, consider only sessions with `created_at >= '2026-12-12 22:00'`.
- **Codex rollout events** (JSONL, keyed by `type` and `payload.type`):
  - `session_meta`.
  - `event_msg/task_started`, a turn start.
  - `event_msg/task_complete`, a turn end carrying `last_agent_message`.
  - `event_msg/item_completed` with `item.type=UserMessage`, the user text.
  - `response_item/custom_tool_call` named `exec`. Its JavaScript calls shell commands through `load('…')(…)` helpers or `tools.exec_command({cmd:…})`; extract their string arguments.
  - `response_item/custom_tool_call_output`, containing `Wall time X seconds`, or `Script running with cell ID` when the call yielded.
  - `response_item/function_call`, for example `wait`, `spawn_agent` and `sleep`.
  - `response_item/reasoning` (encrypted) and `response_item/message` with `role=assistant` (commentary).
  - `token_usage_record`, one per model call, with `payload.usage.{input_tokens, cached_input_tokens, output_tokens, reasoning_output_tokens}`.
  - `compacted`.
- **Derived values.**
  - Active minutes: Σ(task_complete − task_started).
  - Human wait: the gaps between turns.
  - Model calls: the count of `token_usage_record`.
  - Peak context: the maximum `input_tokens`.
- **Poll share.** Attribute each `token_usage_record`'s input tokens to the category of the most recent tool output before it, or to "prompt" right after `task_started`. A call is poll/wait if its `name == 'wait'` or its input matches this regex (Python, `re.I`): `load\(['"]poll['"]\)|tail -\d+ out/|write_stdin|yield_time_ms":\s*\d{4,}`. Poll share is the poll/wait tokens divided by all input tokens.
- **Tool category.** Apply these regex classes in order (release, voice, render, check, media, write, read) to the command text; anything unmatched is "other".
- **Cost.** Σ `usage_ledger.cost` for `gpt-6.3-astra` over the episode's Goose sessions.
- **Code.** Non-blank Python lines in `partN/`, excluding `frozen/` and `runtime/`. Carried lines are Σ (difflib ratio × lines) over files with the same relative path in the previous episode.
- **Docs.** Bytes of FILMMAKING.md, `partN/PROMPT.md` and PLAN_NEXT.md at release.

---

## 9. KPI targets (measured with `corner metrics`)

| KPI | Baseline (P10) | P12, after Phase 3 | P13–P15, after Phases 4–5 | Stretch |
|---|---|---|---|---|
| Human messages per episode | 123 | ≤ 40 | ≤ 15 | ≤ 8 |
| Progress-check messages you type (auto-monitor's KPI, tracked here) | ~15 per episode (101 classified across Parts 5–11) | ≤ 3 | ~0 | 0 |
| Busy hours per episode | 3.0 | ≤ 2.0 | ≤ 1.2 | ≤ 0.8 |
| Production model calls | 605 | ≤ 350 | ≤ 150 | ≤ 60 |
| Poll share of input tokens | 47.9% | ≤ 10% | ≤ 5% | ~0 |
| Production input tokens | 93.3M | ≤ 45M | ≤ 12M | ≤ 3M |
| Release agent minutes | 29 | 29 | ≤ 3 | 0 |
| Time to first candidate | 63 min | ≤ 50 | ≤ 35 | ≤ 25 |
| Iteration round | 18 min | ≤ 15 | ≤ 12 | ≤ 6 |
| Episode-local Python | 4.4k lines, 82% carried | n/a | ≤ 1.5k lines, ≤ 10% carried | ≤ 0.8k |
| Always-read docs (FILMMAKING + PROMPT) | 33.5 KB + 18.5 KB (Part 11 brief) | ≤ 12 KB + ≤ 10 KB | flat | flat |
| Astra $ per episode | 24.3 | ≤ 12 | ≤ 5 | ≤ 2 |

---

## 10. Ratchet protocol and fitness functions

**Per episode:**
1. Before planning, run `corner metrics --write` for the previous episode and `corner lint`.
2. Planning takes at most one engineering item from `IMPROVEMENTS.md` (the top unblocked one) as a fixed decision, as you did with Part 11's Strategy step. Creatively heavy episodes take none.
3. That item needs behaviour-preservation proof (the seam test plus matched RGB frames), one ADR, a test and an expected metric change.
4. After release, compare KPIs with the previous three episodes. Any regression above 20% gets a one-line reason in the ADR or is reverted in the next episode.

**Fitness functions (`corner lint`).** These warn in v1 and fail from Phase 4.
- **F1.** No imports of another episode's modules, except the documented `part5/lib` bindings and the historical seam harness.
- **F2.** No episode file 95% or more similar to a library or engine file.
- **F3.** Episode-local Python: warn above 1,500 lines, fail above 3,000.
- **F4.** FILMMAKING.md ≤ 12 KB, PROMPT.md ≤ 10 KB, PLAN_NEXT.md ≤ 4 KB, and `repo_map.py --check` passes.
- **F5.** Every roster entry passes `registry.register`, and every character ID in `animation.json` resolves to a strategy or the legacy adapter.
- **F6.** Every CLI command's default output is within its line budget (tested).
- **F7.** The protected manifests verify.

---

## 11. Report, then stop

Reply in at most 40 lines:
1. Mode (additive-only or not) and why.
2. Files created.
3. Test counts and duration.
4. A metrics reproduction table: Parts 5–10 deltas against the baseline, and fresh Part 11 numbers.
5. The first 12 lines of `corner status 11` and of `corner status 10`.
6. The output of `corner prompt produce 12`.
7. One line per proposal.
8. Contradictions found between this plan and the code.
9. Confirmation that `protected-before.sha256` verifies and that `out/part10.mp4` still hashes to `95df0b34…`.
10. The three recommended next actions, each as an exact command or a paste-ready prompt.

Do not proceed to Phase 3.
