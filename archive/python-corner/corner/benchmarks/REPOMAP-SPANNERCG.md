# SpannerCG and the repo map

Checked on 22 December 2026 against SpannerCG 0.1.19 and the tree at commit 87bd834, while a Part 24 session was active. Nothing from SpannerCG was installed or run. No source or guide was changed, so numbers about our tree may have moved since.

## Verdict: skip for now

SpannerCG is real, free and open source, published by Google's Spanner team. It reads a codebase, works out which functions call which, stores that in a database, and lets a coding agent ask "how does X work" or "what breaks if I change Y" in one call. It was built for companies that share one cloud database across many engineers.

It would not improve our repo map, and replacing the map with it would cost more than it saves:

- **It needs a database we don't run.** The supported options are a paid Google Cloud database, from about $90 a month, or Google's database in Docker. Docker isn't installed here, Google suggests 16 GB of memory for it, and its free edition is for non-commercial use. An undocumented local mode exists, but the authors call its file a scratch copy, not something to rely on.
- **It would guess wrong on our code.** Every episode has its own `staging.py`, `craft.py`, `play.py` and so on, the same function names recur across files, and the engine only learns which episode it serves while a film is running. SpannerCG links code by matching names, so it would mix episodes up. For two real engine functions, matching by name finds 30 and 20 calls, where only 17 and 5 are real.
- **The saving is small for us.** Searching across code is about 3 in every 100 tool calls in recent film sessions. Most code work is reading files the session is about to change or use, and no index removes that.
- **It changes how sessions behave.** Its tool tells the agent to call it first, before reading any file, which overrides the map-first rule in our guides.

The map does have a real problem, and it is ours to fix cheaply. It has outgrown its size limit, so the next rebuild will keep only file names and drop every function name. Listing just the engine and the episode being made, without the copied template files, brings it back under the limit with names and line numbers. That fix, plus two small additions to `corner inspect` (see [What would actually fix the map](#what-would-actually-fix-the-map)), covers most of what SpannerCG offers this repo.

Revisit SpannerCG if it gains a supported single-machine mode without Docker or cloud, and if its Python linking can be told how our runner finds episode files.

## What SpannerCG is

| | Confirmed |
|---|---|
| Name and home | SpannerCG, short for Spanner Code Graph. Repo [cloudspannerecosystem/spannercg](https://github.com/cloudspannerecosystem/spannercg), npm package `@google-cloud/spannercg`. Copyright Google LLC, contributions under Google's contributor agreement. Derived from CodeGraph by Colby Mchenry. |
| Age | Repo created 30 Nov 2026, first npm release 2 Dec, version 0.1.19, announced on the Google Cloud blog on 19 Dec. No preview or GA label. About 2,100 stars and 33 open issues and pull requests on the day checked. |
| Licence | MIT for the tool. The database has its own terms, covered in the "Where the graph lives" row. |
| What it indexes | Files, functions, methods, classes, variables and imports, with line numbers, Python signatures and docstrings. Links: calls, imports, extends, contains, instantiates, references and decorates. Optionally the source text itself (`--store-source`). |
| How it reads code | tree-sitter grammars and a Rust extractor. Calls across files are linked by best-effort name matching, unless you also supply a SCIP index from a compiler-grade tool such as scip-python. |
| Languages | 34, including Python. Compiler-checked links through SCIP for TypeScript/JavaScript, Python, Java, Kotlin, C#, Go, Rust, Ruby and C/C++. Nothing for GLSL, JSON or TOML, so our shaders, `cues.json` and `cameras.json` carry no structure for it. |
| Install and run | Node 22.16 or later. This machine has 24.22.1. `npm i -g @google-cloud/spannercg`, then `census`, `index`, `sync` and `status --dashboard`. Terminal queries: `explore`, `query`, `node`, `callers`, `callees`, `impact`, `affected` and `files`. The agent server is `spannercg serve --mcp`. |
| Agent side | By default one tool, `spannercg_explore`, plus a repo lister. A question goes in. Line-numbered source from up to 12 files, call paths and dependents come out. Seven more tools (search, callers, callees, impact, node, files, status) are behind `SPANNERCG_MCP_TOOLS`. Plugins exist for Claude Code, Codex and Antigravity. The installer also knows Cursor, Gemini CLI, opencode, Hermes and Kiro, but not Goose. |
| Where the graph lives | **Cloud Spanner, Enterprise edition.** The smallest size, 100 processing units, lists at $1.23 per node-hour in us-central1. That is about $0.12 an hour or $90 a month before storage. Google's own setup wizard defaults to 1 to 3 autoscaling full nodes, which starts near $900 a month. **Spanner Omni in Docker** on Linux x86-64 with host networking. Google recommends 4 GB of memory per CPU (16 GB at 4 CPUs) and about 20 GB of disk. Its local port has no password and its data isn't encrypted at rest. The free Developer edition never expires on one server with up to 4 CPUs, but is for "non-production and non-commercial workloads". **Undocumented standalone mode.** With no database configured, `index` leaves a SQLite index in `.spannercg/` and `explore` answers from it. Its own code calls that file "an ephemeral build scratch … not a second source of truth". |
| Keeping current | `sync` re-reads only files whose content changed. A background helper can watch folders and sync by itself, using one inotify watch per folder on Linux, or opt-in git hooks can trigger it. In the shared setup the graph shows the last indexed commit, not uncommitted work. |
| Generated files | A list of filename endings such as `.pb.go`, `_pb2.py` and `.min.js`, used to rank those files last. Census uses the same list plus fixture folder names. It respects `.gitignore` and extra excludes in `spannercg.json`. |
| Claimed benefit | "Up to 50% fewer tokens and up to 65% fewer tool calls", from Google's internal A/B tests on unnamed open-source repos. |

## What we have today

[repo_map.py](../repo_map.py) writes [REPO_MAP.txt](../REPO_MAP.txt) using Python's own parser. It covers the root scripts, `engine/`, `episodes/` without their output folders, and `kit/glb.py`. Each file gets one line listing its functions and classes with line numbers. The output is byte-for-byte repeatable and capped at 4,000 tokens. When the cap is hit, the script drops parameter lists first, then everything but file names. `--check` takes 1.6 s.

The guides lean on it. [FILMMAKING.md](../FILMMAKING.md) line 46 says to read it before opening any source file and to rebuild it if the check fails, and line 40 says to follow it with `corner inspect FILE.py --outline`. [PROMPT_TEMPLATE.md](../PROMPT_TEMPLATE.md) and every episode `PROMPT.md` say to read it before any other file. `corner doctor` fails its F4 check when the map is stale.

Here is how sessions actually used it, from the Goose history of the four latest Codex film sessions, 1,097 tool calls in all. Goose keeps the commands for these sessions but not their output, so these are counts, not tokens.

- 30 commands read, checked or rebuilt the map.
- `corner inspect` ran 3 times, despite the guide.
- 287 commands read Python files directly, about 26 in every 100 calls. The files they named were engine files 306 times, the episode being made 203 times, `tools/corner` 50 times and archived episodes 44 times.
- 29 commands searched across code with rg or grep, about 3 in every 100.

State on the day:

- The committed map lists 59 files. The working copy, last written at 12:35 and not committed, lists 91. The tree now has 111 live files, so 20 are missing: 16 from Part 24, plus a preflight script and a test each in Parts 22 and 23. `--check` fails.
- Part 24's template files are stamped 12:35, the same minute as the map. The guide asks for the map first and `corner fork` second, so a new episode's files are never in the map.
- A fresh build without parameter lists would be about 4,386 tokens, over the 4,000 cap. The script would then fall back to file names only, about 1,184 tokens. The next session that follows the rebuild rule will lose every function name and line number.
- 20 of the 111 files are byte-identical copies of the templates that `corner fork` lays down: `board`, `play`, `prepare`, `proof`, `readings`, `roster` and `table_render`. The map lists each copy again for every episode.

## The four tasks

### 1. Finding shared engine code

The map shows names and line numbers, which is enough to pick a file, but it doesn't show what uses what.

- `engine/paint.py` and `engine/control/paint.py` both define `repaint` and `eyes`, and neither tool can say which one matters. The second file is loaded by path through `runpy` inside `control_texture` ([engine/paint.py](../engine/paint.py) line 122), with no import. SpannerCG would most likely show it with no dependents, which makes a live file look dead. A plain search for `control` finds it.
- `engine/wardrobe.py` is used only through `from wardrobe import *` in [engine/snapshot.py](../engine/snapshot.py). The map can't show that. SpannerCG records wildcard imports and might link it, but that is untested.
- SpannerCG's `explore` would genuinely beat the map at a question like "how does an episode's cast get built". It returns the relevant source and call path in one answer, as long as its links are right. Task 2 shows where they aren't.

### 2. Tracing callers and imports across engine, tools and episodes

Our side has no links at all. `corner inspect --callers` searches one file only ([inspect.py](../../tools/corner/cornerctl/commands/inspect.py) line 19). `tools/corner` isn't in the map, even though the engine imports it 13 times and it imports 8 engine modules 24 times.

The table compares the true answers with matching by name alone, which is SpannerCG's default. The true answers were worked out with Python's parser and the search path the runner sets ([direct.py](../../tools/corner/cornerctl/commands/direct.py) line 41).

| Question | Real calls | Calls with the same name | Extra links from name matching |
|---|---|---|---|
| Who calls `registry.lookup`? | 17 in 8 files: 8 in episodes, 5 in the engine, 4 in tools | 30 in 10 files | 13 |
| Who calls `castmaps.build`? | 5 in 5 files: 3 in episodes, 2 in tools | 20 in 15 files | 15 |
| Who calls `sound.speech`? | 6 in 4 files | 7 in 5 files | 1 |
| Who makes a `model.Mesh`? | 20 in 13 files | 20 in 13 files | 0 |

Why name matching struggles here:

- 130 of the 578 function and class names are defined in two or more files. For example, `draw`, `pose` and `inputs` are each defined 9 times and `cast` 8 times.
- 13 episode module names exist three times, once per episode, including `staging`, `craft`, `blocking`, `play` and `mix`. Our code imports them by bare name, and the runner decides which folder wins. SpannerCG matches a module by the end of its path and takes the first hit (`findPythonModuleFile` in its `import-resolver.ts`), so a link can land on the wrong episode.
- The engine imports episode-supplied modules 22 times and reads 24 optional episode hooks such as `getattr(craft, "SIGHTS", ())`. Those links exist only while a film runs. No static tool can see them, ours included.

A scip-python index would remove most of the name noise. It would need a search path set up for each episode, and an extra build step before every sync. Whether scip-python accepts a separate setup per episode folder is unverified.

Meanwhile, our code calls functions through their module (`castmaps.build(...)`), so plain search is already precise. One rg for all three module-qualified calls returns 30 lines, about 2.6 KB, in 17 ms.

### 3. Spotting generated files

Our tree generates `REPO_MAP.txt` itself, the 20 template copies from `corner fork` (templates in [tools/corner/templates/directed-v1](../../tools/corner/templates/directed-v1/)), prep results such as `prepared.json`, captions, and the output folders `work/`, `checks/`, `media/`, `versions/` and `audio/`.

- The map skips the output folders but lists the template copies as if they were new code. Our tools already know which files are templates: `contracts.template_rows()` hashes them, and `corner doctor` excludes them as "managed template" ([fitness.py](../../tools/corner/cornerctl/fitness.py) line 53). The map script doesn't use that knowledge.
- SpannerCG's list of filename endings catches none of ours. It would skip the git-ignored output folders. It would also skip the git-ignored `/archive/`, which sessions read 44 times for reference. Our map doesn't cover the archive either.

Neither tool wins here, and the cheap fix is on our side.

### 4. Keeping the map current after edits

- Ours is a snapshot. Rebuilding is instant, needs no services, and leaves a diff anyone can review. It goes stale as soon as a session adds files. Today it was rebuilt just before Part 24 was forked, and the 13:14 staging commit left it stale and uncommitted.
- SpannerCG's background helper notices changed files and refreshes them, uncommitted ones included. That is its clearest advantage. It needs the helper running and a database behind it, and the linking limits from task 2 still apply.

SpannerCG wins on freshness. Rebuilding our map inside `corner fork` and in the staging commit would close most of that gap.

## Side by side

| | Our map today | SpannerCG on this repo |
|---|---|---|
| What you get | One text file, read once per session | A question-and-answer service the agent calls |
| Function and class names | Yes, until the next rebuild drops them | Yes, with signatures and docstrings |
| Who calls what | No | Yes, but guessed from names in our layout |
| Links set at run time (episode hooks, `runpy`, `import *`) | No | No, though `import *` may be recorded |
| `tools/corner` and its links to the engine | Not covered | Covered if indexed together |
| Generated and copied files | Output folders skipped, template copies listed | None of ours recognised |
| Uncommitted work | Only after a rebuild | Yes, while its helper runs |
| Running cost | Nothing | A database: about $90 a month in the cloud, Docker with up to 16 GB, or an undocumented local file |
| Repeatable and reviewable | Byte-identical, with diffs in git | A database, not reviewable in git |
| Cost to each session | About 3,900 tokens up front | Its tool text in every session, and answers of up to 12 files of source. Not measured here |
| Maturity | Ours and stable | Three weeks old, version 0.1.x |
| Licence | Ours | MIT, plus Spanner or Omni terms |

## Effort and risks if we adopted it

Effort:

- **Local standalone.** Install the CLI and index `corner/` and `tools/corner`, excluding `test/` and `downloads/`. Decide what to do with the `spannercg.json` it writes at the root and its `.spannercg/` folder. Wire the server into Codex, which our film sessions run inside Goose. The plugin targets plain Codex and is untested under Goose. Rewrite FILMMAKING, PROMPT_TEMPLATE and the agent notes to say when to use it instead of the map, and keep the map for sessions without it. About half a day, plus a film session to judge it.
- **Omni.** Everything above, plus installing Docker and giving the container 4 CPUs and up to 16 GB of memory, on a laptop that already slows down under long renders. Also check whether the non-commercial terms fit the channel.
- **Cloud.** A Google Cloud project with billing and credentials, about $90 a month or more. Our code structure would be stored with Google, and the source too if `--store-source` is used.

Risks:

- **Confidently wrong answers.** Name matching links the wrong episode's copy, and `explore` presents its source as "safe to edit from".
- **Behaviour we don't control.** Its tool text says "PRIMARY TOOL — call FIRST for almost any question OR before an edit". Its plugin rule says to use it "BEFORE grep, find, or reading source files". That collides with our map-first guide, and an answer of up to 12 files of source can cost more than the map plus two targeted reads.
- **A moving target.** It is version 0.1.x and three weeks old. The only Docker-free local mode is undocumented and described as scratch.
- **Another background process.** It keeps one helper per project and watches folders, on a machine that renders for hours.

## What would actually fix the map

These are suggestions only. No source was changed.

1. Narrow the scope to the engine and the episode being made, and leave out the template copies. Simulated in memory with the script's own build, names only, that comes to about 3,527 tokens, or 3,411 without the copies. Both fit the 4,000 cap. Full signatures would still be about 8,300.
2. Teach `corner inspect --callers` to search the engine, the current episode and `tools/corner` using the runner's search path. The parser check behind the task 2 table, about 40 lines, gave exact answers.
3. Add a short footer naming the links no static tool can see: the `runpy` load of `control/paint.py`, the `import *` in `snapshot.py`, and the engine's optional episode hooks.
4. Rebuild the map in `corner fork` and in the staging commit, so it is never left stale and uncommitted.

## Smallest trial worth running, if you want to test the claims anyway

Not recommended now. Allow one hour, connect it to no agent, and change no sources or guides.

1. Make `/workspace/test/spannercg_trial/`, give it to uid 1000, and add it to `PRUNE_PREFIXES` in [tools/lint_no_comments.py](../../tools/lint_no_comments.py).
2. Export the committed code to a scratch folder with `git archive HEAD corner tools/corner | tar -x -C <scratch>`. Install the pinned CLI into the trial folder with `npm install --prefix /workspace/test/spannercg_trial @google-cloud/spannercg@0.1.19`.
3. In the scratch copy, with no database configured, run `census` and then `index`. Decline any watcher or git-hook prompt. Note the time taken and the index size.
4. Run `callers lookup`, `callers build`, `callers speech` and `impact Mesh`, compare the results with the task 2 table, and count the wrong-episode links. Then run one `explore "how does an episode cast get built"` and compare its output size with the map plus two file reads.
5. Change one engine file, then run `sync` and time it.
6. Keep SpannerCG only if callers are at least 90% right with no more than 10% extra links, and `explore` answers the question in fewer tokens. Otherwise delete the trial folder and the scratch copy.

## Sources

- SpannerCG [README](https://github.com/cloudspannerecosystem/spannercg), [agent guide](https://github.com/cloudspannerecosystem/spannercg/blob/main/using-spannercg.md), [plugin README](https://github.com/cloudspannerecosystem/spannercg/blob/main/plugin/README.md), LICENSE and CONTRIBUTING. Source files `import-resolver.ts`, `generated-detection.ts`, `census.ts`, `codegraph.ts`, `tools.ts`, `python.rs` and `sync/`, read on main on 22 Dec 2026. The npm registry entry for `@google-cloud/spannercg`.
- Google Cloud blog, [Cut AI coding agent token costs with code graphs on Spanner](https://cloud.google.com/blog/products/databases/cut-ai-coding-agent-token-costs-with-code-graphs-on-spanner), 19 Dec 2026, and the [SpannerCG codelab](https://codelabs.developers.google.com/spannercg-code-graphs-ai-agents).
- [Spanner Omni editions](https://docs.cloud.google.com/spanner-omni/editions-overview) and [Cloud Spanner pricing](https://cloud.google.com/spanner/pricing).
- A third-party review on [korben.info](https://korben.info/en/spannercg-or-codegraph-code-graph-agents.html), not relied on. The standalone mode was confirmed in SpannerCG's own source.

## How this was measured

Everything was read-only, and nothing from SpannerCG was installed or run. Our numbers come from `repo_map.py --check`, in-memory builds of the map, small parser scripts that only printed to the terminal, and the Goose session database opened read-only. The recall tool refreshed its own search index under `~/.local/share/goose`.
