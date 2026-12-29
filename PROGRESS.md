# Building GIA

The owner asked for all eleven stages of [TASK.md](TASK.md), under [PLAN.md](PLAN.md). Work started on 29 December 2026. The lock test failed with `Permission denied` as required. The only Git repository we write to is here. The starter and the original workspace stay intact.

## Where to resume

Stages 1 and 2 passed. Stage 3 is in progress. Next, port the cue graph and compare the board, gesture specifications, movement and camera samples against the 39 film folders. All later work, films and final measurements remain open. For a shell here, first run `. ./.env` from GIA. Use `./gia bootstrap`, `./gia doctor`, `./gia test`. The CLI sets its own environment. Reference data and private copies go in `.golden/`, temporary comparison programs and written helper briefs in `.work/`, compiler and runtime files in `.build/`, packages and model in `.deps/`. These are not committed. Read TASK.md, PLAN.md and this record again after a context trim. Run the tests and resume at the earliest unfinished stage.

## 1. Plumbing

* .NET SDK 10.0.403, Zig 0.17.0, FFmpeg 6.1.6. `gia bootstrap` builds the single C# application, Zig library and the separate xUnit and Reqnroll test project. NuGet packages have pinned versions. .NET and Reqnroll telemetry are disabled in the launcher. The first test run created a local Reqnroll identifier before its specific opt-out was set. It is excluded from Git.
* `./gia doctor` passed. The Iris Xe rendered a triangle without a window using the unchanged light shader. Turning the normal toward the light increased red from 92 to 246. I viewed the decoded frame. FFmpeg received 30 RGB frames via the Zig readback, and FFprobe counted 30 decoded frames in 1.000 seconds. The doctor checks a real test result receipt for O02.
* Silk.NET.OpenGL 2.23.0 works. Only the 1.x EGL package was available, so the small EGL lifecycle uses LibraryImport on libEGL.so.1. The three supplied shaders remain byte-identical, including their existing annotations as requested. No new code comments.
* `/workspace/venv/bin/python3 .golden/Packed/compare.py` compares a private build of packed.c with the new Zig library. Exact agreement on 224 mesh cases, 224 out-of-range rejections, the intermediate doubles, 8,029,440 floats and 3,571,917 pixels. Real pose and geometry comparisons are still pending.
* Lua 5.4 runs in a private state per film or worker. Forbidden services, bytecode, links, escaping names and circular loads fail. The test probe checks a repeatable seed across two states. In `.work/Lua/LuaProbe.csproj` both ordinary and explicitly ordered table conversions round-trip all 78 archived voice and cue files without data loss. Stage 2 brings in the compatible random source and vector operators.
* All original 217 scenario IDs are copied. 46 document-only cases have `@ignore`. O02 is live. The remaining 170 measured scenarios have temporary `@porting @ignore` labels until backed by real steps. Count only passing tests. These labels must be gone in stage 8.
* No releases, live reviews or external collections have been made. No unapproved numbers have been claimed.


The first clean build used `git checkout-index` into `.work/clean/`, with empty package and compiler caches. Restore, compilation and the doctor passed. The nested copy has no Git history, so its optional Git probe reported the parent folder. The clean suite passed 49 tests and skipped 216 scenarios. The original shader bytes match. Full commands and logs are in `.work/clean-run.log` and `.work/clean/checks.log`.

## 2. The same numbers

* `GIA_EXTENDED_VECTORS=1 ./gia test` passed 69 tests with 216 scenarios still skipped. `./gia doctor` repeats a seven-distribution mixed stream, checks the digest of 896 doubles against `.golden/doctor-values.py`, and checks the rig axes and easing.
* I ran the two comparisons in `.work/Rng/RngProbe.csproj`, normal and `-- long`. All 55,558,299 samples matched the venv NumPy 2.5.5 bytes, including rare normal tails in both precisions, very small beta shapes, negative bounds, multiword seeds and sampling without replacement. C# holds the PCG64 state and lookup tables. NumPy notices are in guides/NumPy.md. Unused NumPy facilities such as weighted choice and arbitrary broadcasting are outside the film API.
* `GIA_EXTENDED_VECTORS=1 ./gia test --no-build --filter FullyQualifiedName~MathsTests` checked 767 shared and 487,295 private values from motion, model, rotations and the fitted skeleton. Maximum difference 1.33 × 10⁻¹⁵. The original number limits are unchanged.
* Each Lua state gets the PCG64 stream and double vectors, 3 by 3 matrices, rotations, slerp, ranges, interpolation, trigonometry, ease, pulse, keys and callback bindings. The Lua bridge's mixed sequence matches NumPy. In the first two stages 46 tests cover Lua, including attempted access to files and clocks.
* Early startup comparison in `.work/speed`, median of 15 warmed help invocations in milliseconds, quiet and JSON respectively. Normal managed build with launcher 62 and 87, ReadyToRun 112 and 111, Native AOT 8 and 14 directly. AOT stripped JSON fields on the full doctor. With the root assembly preserved, a generic JSON converter failed instead. The normal build stays live. Measure the full CLI again with generated serialization or a fast command path at stage 8.

## 3. The clock and the film language

Shared API in `.work/scene-api.md`. Main work is the resolver, gestures, acting, compile, tests and command. The picture helper owns Footwork, Ground, Perform and the needed body solve. The packed helper owns Business and Crew. The Lua helper owns FilmHooks, Part 56 blocking and the private probes that call each older film's authored hooks. Their briefs and handoffs are in `.work/`. Only old authored hook inputs may feed the comparison of older films. The archived outputs are the answer key. No stage 3 proof yet.

## Oddities

* NumPy uses different fused and unfused accumulation orders for a single dot product, a matrix acting on a column and a batch of rows. The original fitted skeleton slerp copies the first orientation for angles below 10⁻⁶ radians and can yield undefined axes for an exact diagonal half turn. The separate SciPy interpolation used by film hooks handles that half turn.
* Double.LogP1 differed in the rare distribution tails. A range-reduced implementation reproduces the reference. The single-precision normal sampler still uses double precision in its final acceptance comparison.
