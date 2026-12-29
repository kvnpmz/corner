# Building GIA

The owner asked for all eleven stages of [TASK.md](TASK.md), under [PLAN.md](PLAN.md). Work started on 29 December 2026. The lock test failed with `Permission denied` as required. The only Git repository we write to is here. The starter and the original workspace stay intact.

## Where to resume

Stage 1 passed from a clean checkout. Stage 2 is in progress, with exact random and arithmetic comparisons. All later work, films and final measurements remain open. For a shell here, first run `. ./.env` from GIA. Use `./gia bootstrap`, `./gia doctor`, `./gia test`. The CLI sets its own environment. Reference data and private copies go in `.golden/`, temporary comparison programs and written helper briefs in `.work/`, compiler and runtime files in `.build/`, packages and model in `.deps/`. These are not committed. Read TASK.md, PLAN.md and this record again after a context trim. Run the tests and resume at the earliest unfinished stage.

## 1. Plumbing

* .NET SDK 10.0.403, Zig 0.17.0, FFmpeg 6.1.6. `gia bootstrap` builds the single C# application, Zig library and the separate xUnit and Reqnroll test project. NuGet packages have pinned versions. .NET and Reqnroll telemetry are disabled in the launcher. The first test run created a local Reqnroll identifier before its specific opt-out was set. It is excluded from Git.
* `./gia doctor` passed. The Iris Xe rendered a triangle without a window using the unchanged light shader. Turning the normal toward the light increased red from 92 to 246. I viewed the decoded frame. FFmpeg received 30 RGB frames via the Zig readback, and FFprobe counted 30 decoded frames in 1.000 seconds. The doctor checks a real test result receipt for O02.
* Silk.NET.OpenGL 2.23.0 works. Only the 1.x EGL package was available, so the small EGL lifecycle uses LibraryImport on libEGL.so.1. The three supplied shaders remain byte-identical, including their existing annotations as requested. No new code comments.
* `/workspace/venv/bin/python3 .golden/Packed/compare.py` compares a private build of packed.c with the new Zig library. Exact agreement on 224 mesh cases, 224 out-of-range rejections, the intermediate doubles, 8,029,440 floats and 3,571,917 pixels. Real pose and geometry comparisons are still pending.
* Lua 5.4 runs in a private state per film or worker. Forbidden services, bytecode, links, escaping names and circular loads fail. The test probe checks a repeatable seed across two states. In `.work/Lua/LuaProbe.csproj` both ordinary and explicitly ordered table conversions round-trip all 78 archived voice and cue files without data loss. Stage 2 brings in the compatible random source and vector operators.
* All original 217 scenario IDs are copied. 46 document-only cases have `@ignore`. O02 is live. The remaining 170 measured scenarios have temporary `@porting @ignore` labels until backed by real steps. Count only passing tests. These labels must be gone in stage 8.
* No releases, live reviews or external collections have been made. No unapproved numbers have been claimed.


The first clean build used `git checkout-index` into `.work/clean/`, with empty package and compiler caches. Restore, compilation and the doctor passed. The nested copy has no Git history, so its optional Git probe reported the parent folder. The clean suite passed 49 tests and skipped 216 scenarios. The original shader bytes match. Full commands and logs are in `.work/clean-run.log` and `.work/clean/checks.log`.

## Oddities

None confirmed so far.
