# How much of The Corner can an agent direct?

**Filmmaking and reuse audit · Parts 19–28 · 24 December 2026**
Production evidence through *No Plans Today*. Shared tree at `11592e8`. This is a study of existing work. No film, shared code, guide, asset or production record was changed. The experiment below is a proposal.

## Executive summary

**Corner can run a production. Its director still has to build much of the action.** A filmmaker can choose a reading, time a cut to it, call for a blink, preview the result and submit a particular cut for approval. How does Claire give Nell the last potato, then lose her smile as she looks at Marv? In Part 28 the agent had to build the dish, position wrists, program eye and head movements separately and write tests for fingers and camera coverage.

Parts 26–28 reached their first submissions in **31% fewer active minutes** than Parts 22–24. The agents still took slightly more steps and generated slightly more text. Three findings explain why faster production can still leave so much technical work with the director.

1. **The work is substantial even in the fastest films.** The ten films retain 12,057 lines of local Python and shader code after removing unchanged starter files, blank lines and full-line comments. Parts 26, 27 and 28 retain 1,139, 660 and 664 respectively. That includes art, timing and checks. In their first rounds, steps that edited this code or contained signs of inline Python accounted for **53% of model output**. Across all rounds the figure was **45%**. This measures involvement in technical work. The transcripts cannot establish a precise split between direction and programming.
2. **The recurring work is connecting things.** All seven films made after the hand tools were shared used them. Agents still work out who drives a prop, when fingers release it, which surfaces may touch, what the camera must see and when the sound occurs. All three recent films built their own controls for smoothly changing numbers. They supplied **607 frame/value pairs** to just three local curve helpers. Meanwhile 76 of their 84 shots already use the built-in cameras. A new camera system or a catalogue of canned performances would miss the main problem.
3. **A small note can still cost a full production pass.** Removing a dash took 8.2 active minutes in Part 27. Its successful build took 295 seconds, including 241 seconds of verification and only 39 seconds in the picture pipeline. The checks matter. In the same film, a general grip check passed while a fingertip showed through the phone screen. Faster iteration needs better information about what changed and what was actually checked.

**Make existing controls easier to find and give directors quick, full-quality views of crucial moments.** Then let acting, sound and checks share named moments, targets and surfaces. Try it first on a look between two people, a hand moving between two props and a reveal that must stay hidden until a line ends. Keep the ability to change the performance, cheat a shot deliberately, or write a new effect.

**Test the investment before expanding it.** Give independent agents the same historical scenes, then a surprise change and an unfamiliar variation. Compare today's tools, today's tools made easier to find, and that same guidance plus a small set of shared helpers. Count the work through the revision. Viewers who do not know which tools were used should still understand the joke, see convincing contact and find the new takes distinct. Run build and polling changes separately, so a faster computer workflow cannot masquerade as a directing improvement.

[Effort and code](#1-what-was-measured) · [Directing controls](#2-what-directors-already-express) · [Three productions](#3-three-recent-productions-under-the-microscope) · [Findings by craft](#4-what-to-share-by-filmmaking-decision) · [Builds and context](#5-how-much-production-overhead-could-move-out-of-the-directors-way) · [Priorities](#6-where-to-invest-first) · [Experiment](#7-a-controlled-test-of-directing-effort) · [Evidence](#8-evidence-and-reproducibility)

## 1. What was measured

Paths beginning `P26/` mean [archive/corner/part26/](../../archive/corner/part26/), likewise for other parts. `engine/` is [corner/engine/](../engine/), `CLI/` is [tools/corner/cornerctl/](../../tools/corner/cornerctl/). Episode references use final archived source unless a Git revision is given. Frame ranges use an exclusive end at 30 fps unless marked otherwise. Transcript times below are UTC. The prior production audits use Chicago time.

I examined the archived sources, cuts, compiled cameras and take records for all ten films, matched production transcripts to films, and compared them with the current [directing guide](../DIRECTING.md), [filmmaking guide](../FILMMAKING.md), [maintenance policy](../MAINTENANCE.md), [CLI](../../tools/corner/README.md), shared implementations, verification logs and previous audits. For the latest three I also traced patches, revisions, tool payloads, candidate commits, review packets and recorded visual findings. I used existing evidence without screening, listening to or rendering the films again. Reported defects and artistic judgments are attributed to the original reviews.

### The code left in each episode

| Part and film | Files | Physical lines | Filtered lines | Blocking | Staging | GLSL | Sound | Craft | Tests and studies | Other |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [19 · Cover Me](../../archive/corner/part19/) | 12 | 1,114 | 1,055 | 230 | 136 | 62 | 75 | 50 | 137 | 365 |
| [20 · Standing Anywhere](../../archive/corner/part20/) | 14 | 1,937 | 1,806 | 145 | 141 | 87 | 116 | 60 | 303 | 954 |
| [21 · Wait for the Flush](../../archive/corner/part21/) | 15 | 1,429 | 1,330 | 212 | 135 | 106 | 117 | 84 | 235 | 441 |
| [22 · Use the Voice](../../archive/corner/part22/) | 10 | 890 | 817 | 164 | 65 | 65 | 72 | 49 | 147 | 255 |
| [23 · Keep Your Distance](../../archive/corner/part23/) | 14 | 1,486 | 1,397 | 374 | 62 | 235 | 128 | 76 | 208 | 314 |
| [24 · The Drop](../../archive/corner/part24/) | 9 | 874 | 808 | 257 | 47 | 67 | 106 | 97 | 63 | 171 |
| [25 · Feel the Burn](../../archive/corner/part25/) | 16 | 2,827 | 2,381 | 343 | 283 | 164 | 522 | 88 | 70 | 911 |
| [26 · Company Time](../../archive/corner/part26/) | 9 | 1,248 | **1,139** | 153 | 264 | 71 | 128 | 128 | 69 | 326 |
| [27 · Sunday Dinner](../../archive/corner/part27/) | 7 | 746 | **660** | 152 | 110 | 88 | 66 | 122 | 0 | 122 |
| [28 · No Plans Today](../../archive/corner/part28/) | 8 | 717 | **664** | 148 | 178 | 0 | 52 | 45 | 0 | 241 |
| **Total** | **114** | **13,268** | **12,057** | **2,178** | **1,421** | **945** | **1,382** | **799** | **1,232** | **4,100** |

The seven columns on the right partition filtered lines by file. Artistic value varies within each file. Median 1,097 filtered lines per film. The last three total **2,463 lines for 156.2 seconds**. Blocking alone barely varies among them. What changes is the surrounding work. Part 26 has a street and two trick cases. Part 27 has 122 lines of cast and checks in `craft.py`. Part 28 has a feast, a room, fabric lettering and a guest. Its shader is inside `staging.py`, hence the zero in GLSL.

**Counting rule.** Count top-level `*.py` and `*.glsl` plus `characters/*.py`. Exclude any file identical to the [directed-v1 starter](../../tools/corner/templates/directed-v1/) after replacing `@N@` with the episode number. Thus `storage.py` drops out, Part 23's modified `proof.py` stays, and an edited file counts in full. Use physical `splitlines()`, then drop stripped empty lines and lines starting with `#` or `//`. This simple convention retains docstrings, embedded shaders and data literals, and can drop shader directives. Sound is `mix.py` plus P25 `song.py`. Tests and studies include `test_*.py`, `preflight`, `plan`, `positions`, `fittings`, `angles`, `clearance`, `rush_test`, `proof`, `studies`, `rehearse`, `dailies` and `proofcase`. Other includes sets, cast, props, additional blocking, materials and utilities. Counts do not include scripts, cue/voice data, generated timelines, template plumbing, shell wrappers, assets, archived versions or work directories.

Two important corrections to a simple line count follow.

* **Retained is different from newly written.** For example the 3,018 lines for P25 in [AUDIT-22-25](AUDIT-22-25.md#in-short) include 191 unchanged starter lines. And even the remaining 2,827 physical lines include reuse. In a conservative copy check, mark a line if it occurs inside a matching run of at least five consecutive filtered, end-trimmed lines in one file of an earlier numbered film in this sample. Count each receiving line once. Only **393 of 12,057** match. P21 takes 170 lines of `hotel.py` from P19 `rue.py`, 62 of `staging.glsl` and 13 of `characters/dinner.py`. P26 matches 141 of 176 `rue.py` lines and seven shader lines to P19. This misses adaptations, pre-19 material, shared imports and short idioms. Low exact duplication can coexist with a great deal of repeated work.
* **Retained is also smaller than attempted.** P24 alone has 52 additional Python files under `checks/`, 1,751 filtered lines, much of it for diction and comparing revisions. Counting those would more than triple its apparent size. Other agents kept comparable probes in tool calls. P28's 18:17:32 attempt to build the interior failed in the tool cell, then was split across the next two calls. None of that failure is visible in the released source.

### Production effort

| Part | Active min | Model steps | Outer calls | Input M | Input outside read cache M | Output k | Compactions |
|---|---:|---:|---:|---:|---:|---:|---:|
| 19 | 70.3 | 272 | 268 | 34.26 | 0.487 | 88.5 | 1 |
| 20 | 177.7 | 522 | 516 | 74.79 | 1.030 | 155.3 | 3 |
| 21 | 100.8 | 384 | 379 | 57.49 | 0.716 | 113.8 | 2 |
| 22 | 81.8 | 285 | 281 | 36.90 | 0.372 | 77.1 | 1 |
| 23 | 153.2 | 416 | 410 | 54.45 | 0.798 | 127.1 | 2 |
| 24 | 178.0 | 527 | 518 | 72.13 | 0.922 | 151.0 | 3 |
| 25 · Claude | 251.2 | 701 | 727 | 147.28 | 2.179 | 823.5 | 3 |
| 26 | 93.4 | 438 | 430 | 58.56 | 0.795 | 127.6 | 3 |
| 27 | 108.2 | 547 | 540 | 79.47 | 0.725 | 141.8 | 3 |
| 28 | 54.4 | 272 | 267 | 38.76 | 0.374 | 70.4 | 1 |

All but P25 used Codex. I summed raw usage records, including compactions. Active minutes cover the agent's production turns through release, including tool waits and excluding between-turn owner delays. Concurrent episodes overlap. The figures measure each agent’s own time. P20's turn durations already exclude the long sleep. P25 timing and compactions use the prior audit's reconstruction with the 256-minute sleep removed. Its input includes cache writes and reads, its output includes about 524k thinking tokens under different accounting, and several tools can occur per message. Treat it as a separate case. No price or quota conversion is implied. Session locators and counting details are at the end.

**P26–28 together** took 256.0 active minutes, 1,257 model steps and 1,237 outer calls. They processed 176.79M input tokens, about 1.89M outside the read cache, and generated 339,893 output tokens. Listener inference is additional and absent from those totals. The first rounds took 40.3, 52.0 and 44.1 minutes. Later creative and house-style notes took 115.5 minutes, excluding approval and release. A completely different story for P27 accounted for 45.8 of those minutes. A system that programs faster cannot eliminate that decision.

**What changed across comparable first rounds?** The three earlier Codex films P22–24 took 196.4 active minutes to their first submissions. P26–28 took 136.4, down 31%. Yet the earlier group used 646 steps, 87.88M input (0.887M outside the read cache) and 184,464 output. The later group used 667 steps, 93.55M input (1.089M outside the read cache) and 188,558 output. Release itself took just 0.7, 2.3 and 0.8 minutes in P26–28. Production got faster without a corresponding drop in model work. These groups share a provider but differ in stories, load and tools. They establish the problem worth testing, without isolating its cause.

### What the calls actually contained

A tool call can write half a scene, run a test and start a build. The earlier [activity table](AUDIT-26-28.md#where-the-active-time-went) assigns one primary label to each call and puts just 12, 7 and 5 in “editing files, other”. That is a poor measure of programming. I instead matched the observed file changes and tool payloads to model steps.

| Parts 26–28 | 26 | 27 | 28 | Total |
|---|---:|---:|---:|---:|
| Outer calls with a successful file patch of any kind | 45 | 36 | 24 | 105 |
| Of those, touching local Python or GLSL | 33 | 25 | 16 | 74 |
| Additional calls without a patch, containing Python import syntax | 68 | 71 | 25 | 164 |
| Output tokens on the 74 code-patch steps | 32,223 | 27,073 | 23,254 | 82,550 |
| Output tokens on the 164 additional steps | 25,153 | 31,836 | 12,301 | 69,290 |
| Both groups as share of all episode output | 45% | 42% | 50% | **44.7%** |
| Minutes from preceding result to those calls | 24.9 | 24.5 | 14.1 | **63.5** |
| Distinct added code lines by file, across all patches | 1,320 | 1,050 | 798 | 3,168 |
| Of those, absent from final source in that file | 221 | 422 | 151 | **794** |

**Interpretation.** Just 19% of outer calls carried these signals, but they accounted for 151,840 output tokens and 356,090 of 651,899 characters sent as tool arguments. In the first round alone, 137 such calls account for 99,644 of 188,558 output tokens and about 40.8 of 136.4 active minutes before the calls. These are useful measures of exposure to implementation. They include thought, decisions, orchestration and testing in the same steps. They miss source reading, small snippets, reused helpers and edits to data alone. They do not show that half the budget is recoverable. Even restricting the measure to the 74 patch steps still associates 24% of output with editing episode code.

**What was the Python for?** I assigned each of the 164 additional calls one principal subject from the code visible in the arguments. This includes code being drafted as a string for later use, diagnostics, audition and data inspection. The subject of the code is observable. The proportion spent thinking like a director during any such step is unknown.

| Main task in the inline code | Calls in P26 / P27 / P28 | Total | Associated output | Minutes before calls |
|---|---:|---:|---:|---:|
| Acting, eyelines, anatomy, contact and clearance | 14 / 30 / 8 | 52 | 22,254 | 10.5 |
| Sound, readings, dialogue timing and captions | 27 / 21 / 5 | 53 | 14,742 | 7.6 |
| Camera, frame sheets, projection and picture defects | 8 / 12 / 6 | 26 | 12,442 | 5.6 |
| Set, vehicle geometry and street traffic | 12 / 1 / 3 | 16 | 11,881 | 4.9 |
| General checks, debugging, build state and version comparisons | 7 / 7 / 3 | 17 | 7,971 | 3.5 |

For instance, P27 tried different elbow guides and wrist arcs by substituting code in memory, then measured collisions. P28 approximated chroma subsampling to study the eyes. P26 repeatedly examined the dialogue and music levels. In each case, the director used programming to run a short experiment with the scene.

**How often edits cross files.** Of the 74 code-patching calls, 51 changed at least two local code files. Those 51 accounted for 63,362 output tokens. Of 46 calls editing `cues.json`, 39 also changed Python or GLSL. A single tool call often batches unrelated work. The counts show how often a board edit travels with code. The individual diffs below show when one change actually required another.

P27 illustrates why the approved file size misleads. Its 660 lines conceal an abandoned version with a sleeve grab, raised knee and holster. The new story retained the landing and handset but changed the blocking. It touched `blocking.py` in 17 calls, `staging.py` in 11 and `craft.py` in 10. P26 did so in 13, 15 and 11, P28 in 9, 8 and 6. The same calls can touch several files. A dropped line may represent a changed number or a creative rewrite. The 794 figure counts unique file/line-text pairs absent at the end.

The earlier audit's complementary view finds **335 read calls, 197 ad hoc Python probes, 155 Corner calls, 147 frame-viewing calls, 62 listening calls, 24 other edits and 317 pure polls**. Those categories exhaust the 1,237 calls and overlap the new signals above. There were also 489, 646 and 329 completed command-execution records inside the three sessions. No one-to-one conversion between CLI commands, cells, generated lines, thinking time and creative decisions is credible.

## 2. What directors already express

The [starter player](../../tools/corner/templates/directed-v1/play.py#L17) reads the conformed board, camera and animation rows. The agent chooses who is visible and where to cut. The engine resolves anchors, checks conflicts, places speech and samples gestures. The episode can supply a continuous base row and camera. After that, `staging.pose` can solve the limbs again, `details` can attach a prop, and `prepare` and `draw` can change geometry and light. A large share of the visible performance happens after the nominal animation track.

| Part | Shots | Start at a named time | Python camera shots | Actions | Blinks | Actions at named time | Spoken lines | Take options | Selected repairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 19 | 27 | 21 | 4 | 47 | 23 | 22 | 17 | 54 | 1 |
| 20 | 31 | 6 | 28 | 50 | 30 | 16 | 17 | 59 | 0 |
| 21 | 17 | 15 | 16 | 19 | 8 | 19 | 6 | 20 | 2 |
| 22 | 13 | 12 | 3 | 11 | 11 | 11 | 20 | 77 | 1 |
| 23 | 35 | 4 | 35 | 41 | 32 | 5 | 21 | 56 | 3 |
| 24 | 16 | 0 | 16 | 16 | 16 | 0 | 10 | 56 | 5 |
| 25 | 18 | 17 | 18 | 0 | 0 | 0 | 14 | 46 | 2 |
| 26 | 29 | 0 | 5 | 0 | 0 | 0 | 16 | 39 | 1 |
| 27 | 28 | 0 | 0 | 37 | 33 | 0 | 22 | 50 | 0 |
| 28 | 27 | 4 | 3 | 53 | 26 | 2 | 16 | 45 | 0 |
| **Total** | **241** | **79** | **128** | **274** | **179** | **75** | **159** | **502** | **15** |

Counts are from `cues.json` shot rows, their referenced camera values, action rows, `voices.json` picks and the final `checks/night/options.json` lists. String times reference a line, shot or cue. The opening shot must start at zero. Default paired reads count, rejected drafts and previous banks do not. Options include cached audio. They are not a generation count. Numbers in authored JSON can themselves have been computed by the agent. Absence of actions does not imply stillness.

**What a filmmaker can ask for today.** The [direct command](../../tools/corner/cornerctl/commands/direct.py#L12) can list gestures with `actions`, compare `takes`, describe one `actor` or `shot`, resolve timing with `check`, `compile` locked performances, `rehearse` selected frames and `preview` an action or shot. These provide natural places to show what a choice affects. A question such as “what changes if Marv waits longer?” can already be answered in part by tracing a shot and its cues. It becomes difficult once his glance, hand, shirt, phone, rustle and proof windows have their own calculations.

**Good evidence of existing leverage.** P22 uses line-relative starts for every cut after the opening. P25 does too. P27 controls 28 shots with 19 camera definitions and no camera hook. The three newest films use 66 fixed and ten built-in moving shots. All ten use the same speech and playback machinery. None had to write a release pipeline.

**Where the interface loses them.**

* All ten wrote a `blocking.base`. Without one, the zero row puts hips at the origin. The actor profile supports `rest`, `tempo` and `strength`, yet all **36 actor entries** are empty objects. The defaults in `ensemble.perform.row` include seat and finger curl, but no scene placement. Changing the engine's global defaults would risk every existing pose. Offer explicit standing and seated starting poses instead.
* Of 274 actions, 179 are blinks. The rest are 20 `phrase`, 20 nod, 17 almost-speak, 14 glance, 12 turn, eight lean, three settle and one expression. Nineteen of the 20 custom phrases are in P19. In P26–28 there are 59 blinks, 17 nods, eight almost-speeches and six leans. **No** turn, glance, expression, settle or phrase. Yet these are intensely acted scenes.
* Only four of the latest 84 shot starts and two of 90 action peaks use named times, all in P28. P27 has 21 relative voice gaps but zero linked cuts. A take change can move every later line without moving any of those cuts. P26 fixes all 16 line starts by frame, reasonable for a timed count but brittle around a rewritten answer. Preserve deliberate locks and show which other timings will drift.
* Camera coverage is better than a count of Python hooks suggests. Of 128 Python-camera shots, **31 are static and 55 follow an exact straight interpolation** in all seven recorded parameters at the locked duration. For each shot I compared every row of `cameras.json` against a constant and the first-to-last linear and smoothstep forms in [directions.py:182–211](../engine/directions.py#L182), absolute tolerance 1e−8. No further shots matched smoothstep. All 18 of P25 match constant or linear, as do 21 of P20's 28. Some Python is a compact way to derive endpoints, share a lens or track another event. For instance P25 `blocking.py:372–403` divides by duration, while the built-in move divides by duration minus one. A frozen match does not guarantee the same recut. All eight recent Python shots fall outside those simple tests.

**Count the directing data too.** Compact JSON for `cues.json` plus `voices.json` uses 90,256 characters across ten episodes, including 8,595, 9,560 and 11,603 in P26–28. This is a separate measure of retained authoring using Unicode characters with insignificant whitespace removed. It includes valuable explanations of delivery and decisions. For example, [P28's take record](../../archive/corner/part28/voices.json) gives four readings for `badguy` and explains why the chosen pace and emphasis worked in both listening orders. A useful interface encourages that decision while reducing the number of places a new reading has to be wired in.

### What earlier investment bought

The [original directing rehearsal](../../tools/corner/DIRECTING_TESTS.md#original-directing-rehearsal) moved a gap by six frames and the cut, near-answer and blinks followed. It borrowed the earlier rigs, seat, wheel, lens and mix. That demonstrates stable playback and retiming of linked cues. Its [authoring comparison](../../tools/corner/DIRECTING_TESTS.md#authoring-cost) is especially relevant. The matched ending grew from 347 Python characters to 865 scene characters plus a 231-character bridge. Timing replacements fell from 13 to one. The fork supplied 4,291 characters of wiring. Revision got cheaper even when initial expression got longer. The cost of creating the underlying action was outside that test.

| Evidence from the earlier films | Capability now available | Boundary still visible |
|---|---|---|
| P19 `blocking.py:73–158`, `preflight.py:37–43` and `fittings.py`. Pen passes from clip to hand to hand to jacket, nib must meet paper, driver stays on wheel. At 04:01:28 on Dec 21 the agent reports texture replacement, roof occlusion and fingers through the pad. | Current hand targets, car fittings, prop ownership and contact tests, sparse rehearsal. | A handoff still has multiple clocks, hand geometry, sightline and proof functions. The contact sheet also tried alternative lenses. |
| P20 `hands.py:63–208`, `business.py:30–92`, `life.py:91ff` and `clearance.py`. Typing thumbs, arm on sill, passing street traffic, clothed meshes. P21 `contacts.py:7–28` and `blocking.py:93–189`. Wrap fingers, hold a tool, transfer a bug, negotiate a riser. | Dec 21 commits `cf95714`, `20233af`, `a8cca3d`, `ffa3223`, `7460ba3` and `357ad02` shared mesh tests, furniture, hands, car fittings, footfalls and street life **after** these episodes. | Reusing geometry does not decide which edge to grip or keep the cloth clear. Do not charge those early productions with ignoring later tools. |
| P22 `blocking.py:95–180`, `tabby.py` and `test_meatball.py`. The cat stops and Marv falls. Dec 22 at 18:37:03 the apparent ring grip failed a mesh test. At 18:39:12 the agent reported clearance and a gap under 0.75 mm. | Uses shared hands, a floor as furniture and mesh proof. | Preserve the animal and fall. Generalize the fingertip approach, surface and angle tests. |
| P23 `blocking.py:34–136,298–347`, `furniture.py:23–81`, `test_move.py:24–79`. Two men, one sofa, four hand targets, fixed footprints and stairs. At 18:25:26 on Dec 22 a clipboard reach forced a truck move. | The film already separates load transform, rail offsets, stance and foot contacts. | Excellent source for carrying, planted movement and clearance. The particular snag and false escape are story choreography. |
| P24 `blocking.py:118–244`, `preflight.py:24–44` and `craft.py:6–65`. Card, glass, wallet, lapel, pole, dancer and speech repairs. | Shared shapes and furniture, five authored eyeline calls and ownership/continuity checks. | Each business prop still needs a transform, release rule, exclusion surfaces and timing. Keep the choreography and delivery choices. |
| P25 `blocking.py:49–116,255–371`, `staging.py:77–158`, `stakeout.py:207–380` and `song.py`. A cake, candle, push-up, kneel, phone, silhouette and specially treated singing. | Named beats from locked events, feet driven by distance, shared hands, car cabin and walkers. | Promote the recurring controls. The particular push-up deformation, window trick and sung performance are weak reasons to enlarge the core. |

The [20–21 audit](AUDIT-20-21.md#top-time-sinks-with-evidence) measured 64.8 and 44.0 minutes of owner-triggered clipping fixes after passing candidates. The [22–25 audit](AUDIT-22-25.md#in-short) reports no clipping note, and P22–24 already used shared mesh checks. The automatic sweep followed in `a4f4a9a`. Speech-edge, rehearsal and evidence improvements followed too. The [26–28 audit](AUDIT-26-28.md#against-parts-22-to-25) reports no owner speech complaint and no post-render candidate failure. The sequence is encouraging. The films, notes, software and concurrent load changed together, so these differences cannot establish savings caused by any single fix.

## 3. Three recent productions under the microscope

### Part 26 · Make the broken count funny, then get the car moving

**Directorial choices.** Gus works the lock by ear. Marv skips numbers. The viewer should see the failure, the reversal, the label and the bottle in the right order. Later the owner wanted the car to go at about 42 seconds, with the plate still readable. A second note asked for life on the pavement.

**What had to be built.** [cases.py:13–52](../../archive/corner/part26/cases.py#L13) defines two origins, tilt, 21 ticks, a backward turn, catches, hinge, lift and return. [staging.py:25–116](../../archive/corner/part26/staging.py#L25) uses the shared fingertip targets and arm blending, then transforms the actual skin into lid or bottle coordinates, clamps pads, wraps fingers and transforms back. [craft.py:39–94](../../archive/corner/part26/craft.py#L39) builds a lid for checking, selects meshes and tolerances, tests which side of the case the camera can see and checks that the revealing cut at frame 974 is 74 frames into `reply`. `mix.py:53–141` and `craft.py:122–140` attach sounds and tests to this clock. The lock design and the backward tick earn their place. Recreating the same hinge, contact intervals and test shapes by hand is avoidable.

**A concrete retiming cost.** At 17:42:43 the agent constructed a numeric replacement to move a range of late frame literals by 92 in several source files. It also wrote new reactions. [blocking.py:33–80](../../archive/corner/part26/blocking.py#L33) retains both the phase correction and an override for the questioning look. This is a hazard even when successful. A number in the replacement range could refer to an unrelated quantity. Give the answer, owner reveal, lift, return and departure names, with explicit offsets and pinned exceptions. Keep the frames of the count fixed.

**What the car tools did and did not do.** A single distance function, [blocking.py:118–167](../../archive/corner/part26/blocking.py#L118), drives rider bounce, the tracking lens and wheel movement. The shared `Controls`, `layers`, `fittings.ride` and `belt` do substantial work. The agent still synchronized acceleration, road placement, brake fade, body translation, steering-wheel contact, engine pitch, plate scale and four camera moves. `craft.py:95–115` checks travel of 32–35 metres and rider agreement within 1 mm. The shot starts at 1281, the rhyme at 1314. The director chose those 33 frames. A reusable vehicle move should expose distance, speed and local mounts to every consumer. The 11-sample floating point shutter for flickering spokes in `staging.py:201–237,272–283` is a specialized effect. Keep it local until a second moving insert needs it.

**Why a walker command alone is insufficient.** The agent inspected `engine/street_life.py` at 16:54:33 and 16:54:42, before the owner note at 18:17:14. Distant walkers already appeared in the drive. The case sequence still looked empty. From 18:18:33 to 18:22:41 the agent built trials A–E, checked frame sheets, recovered context, then probed obstacles and separations at 18:27. The released [foot_traffic and prepare](../../archive/corner/part26/staging.py#L165) contain ten walker calls across several windows, including a lateral move around the shopper. These calls are spread across time, and the agent clearly knew the helper. The 20.1-minute round included a 588-second candidate. A useful addition is to audition lanes **through the selected lenses** and show which paths remain visible without competing with the lock.

### Part 27 · Let one hand leave the grip while the other stays put

Separate the first cut, *When I Nod*, from the later *Sunday Dinner*. The first included a near-kick, sleeve pull and holster draw. The earlier movement is documented in [review-notes.txt](../../archive/corner/part27/checks/review-notes.txt) and Git `18dff08`. The released blocking omits it. The second round changed the premise, dialogue and physical business. It is misleading to price all 45.8 minutes as tool friction.

**A reusable lesson survived the rewrite.** At 17:14:26 the agent saw a fingertip through the phone at full size despite passing general contact checks. The change from `18dff08` to `cff991d` multiplied finger curl by 0.14, isolated the glass geometry and added a separate crossing test. In the final [blocking.py:105–174](../../archive/corner/part27/blocking.py#L105), Bob holds a receiver to one ear. Marv's left hand releases its support starting at frame 263, comes down, then raises the receiver from 351 to 414. The other hand keeps its prop. The agent calculated head-relative orientation, wrist offsets, elbow guides and a curved approach, then placed props from solved wrists. The shared pistol insert helper aims an insert at a target. It cannot choreograph a two-hand release. The distinction matters.

**A recurring interface problem.** In [craft.py:15–76,97–119](../../archive/corner/part27/craft.py#L15) the episode rebuilds test geometry, separates active and supporting fingers and checks shirt, head, glass, other hand and other prop. Up to 8 mm is allowed for specific grips and 4.5 mm for the handset body. The screen has no such allowance. Some tests run at intervals plus specified frames, others throughout the visible span. At 18:11:36 the agent reported support penetration and a phone passing through a cuff. At 18:21:40 an extra probe found a possible head contact during a cutaway. The final [clearance record](../../archive/corner/part27/checks/clearance.json) has **9,979 pair checks on 1,567 visible figure-frames**. This counts evaluations. Coverage depends on the chosen pairs.

**A directing tool would retain the distinction between a gripping surface and a protected surface** when the prop is moved or mirrored. It would offer a rehearsal through release, first touch and arrival, from the shot and a witness angle. The director still decides how reluctantly the hand lets go, whether a cutaway hides the pickup, and when Gus hears the steps stop. The lever's movement in `hall.py:11–22` and the silence before the warning in `mix.py:55–69` are good models for keeping action, offscreen sound and reaction independent.

### Part 28 · Share the potato, withhold the stocking

This was the fastest production. It is also the clearest example of the distance between cues and direction.

* **Performance.** The film uses 26 blinks, 17 nods, six leans and four aborted replies. [blocking.py:42–132](../../archive/corner/part28/blocking.py#L42) separately programs five diners. Claire's gaze moves before her head and her smile disappears. Marv checks for support around the table. The agent wrote the target choices again as 12 `SIGHTS` groups in [craft.py:12–21](../../archive/corner/part28/craft.py#L12). At 18:15:05 the measurements revealed he was looking past his plate. Keep the choice to seek agreement and the timing of the snub. Let the same target drive a suggested pose and an independent angular check.
* **Contact.** `PLACES` defines headings 0°, 180° and −90°. `dish_z` moves the dish with a pause. `blocking.py:133–159` moves wrists separately. [staging.py:85–111,142–169](../../archive/corner/part28/staging.py#L85) poses the diners, uses furniture hooks, draws forks from solved hands and draws the dish. `craft.py:42–46` checks a finger against a 100 mm radius rim to within 12 mm radially and vertically for 27 + 21 frames. The [packet](../../archive/corner/part28/checks/review-packet.md) reports **zero declared crossing pairs**, alongside 1,583 figure-frames. Both statements can be true. Being near the rim does not establish clearance of the hand, bowl, table or anyone else's fork.
* **Reveal.** The agent projects a box before the reveal and checks a rectangle for size after it. At 18:33:38 the full-size review still caught a curtain bow covering the embroidery. `ee492f4` → `00cb364` removes one bow call from `interior.py` and records the intended potato hold. The second candidate took 261 seconds. Projected size proves framing. Occlusion and legibility need separate checks. The layered lettering in `needlework.py` deserves to stay specific.
* **One extra line.** `00cb364` → `7d79239` adds a line to `SCRIPT.md`. The new reaction is creative work. The camera windows, glances, arched brow, sound accents, sampled proof frames and checks also moved. The diff includes **38 changed lines in blocking, 12 in craft, four in mix, two in staging and 29 in cues** counting additions plus deletions. At 18:49:46 the agent updated five files in one call. The closing cuts now follow `badguy` and `stocking`, while the lens easing still names frames 1504–1541. This is a good revision test for a shared clock.

## 4. What to share, by filmmaking decision

A practical test for promotion is whether two films make different artistic choices with the same underlying operation. Take the operation, give it plain inputs, make the result inspectable and preserve the episode's override. An ordinary function called from today's `base`, `pose`, `camera`, `design` or `check` is enough to test most of these ideas. The examples in quotation marks below are instructions a filmmaker might give. They illustrate the desired degree of control.

**A concrete test of the interface.** Suppose the note on P28 is “Nell waits six frames longer before pulling the dish, but Claire still drops her smile on the line.” Today `dish_z` resumes at 39, Nell's wrist reaches its hold at 37, her rim check runs over [37, 58), and one of the china accents is at 47. Have the director associate those choices with the pull, at offsets 0, −2, −2 to +19 and +8 respectively. Moving the pull to 45 now suggests a hold at 43, a check over [43, 64) and a sound at 53. Show those numbers and the new reach in rehearsal. Keep the smile tied to its own line and flag a cut that hides the hand. A director can pin the sound, change the acceleration, reject the new timing or adjust one elbow. This example proposes the association with the accent, which the source currently schedules independently.

### “Let him almost answer. Cut as she notices.”

**Timing and editing · existing mechanism, awkward to share.** [directions.py:76–180](../engine/directions.py#L76) resolves line boundaries, shot boundaries and gesture starts, peaks and ends, detects cycles and checks edit bounds. `hold` explains an intentional still passage. [scene_checks.Timeline](../engine/scene_checks.py#L75) exercises shifted timing. Yet `motion.anchored` exposes only line starts, the camera hook gets a frame and shot, and the mix gets its own event list. “On the word” generally means an offset measured from a line. A word can move within a new take.

* Promote the pattern in P25 `blocking.marks(events)`. Resolve a small set of named moments once per particular edit, including during retiming tests. Expose frames and exact samples to curves, camera moves, sound, rehearsal and checks. A chosen syllable can be a measured offset tied to the take hash with a warning on replacement. Keep pinning, lead, lag, intentional overlaps, silence and cutaways explicit. Avoid rounding a sample mark to a frame and back.
* Show a before/after list of affected cuts, gestures, dialogue gaps, contact windows and sounds. Flag a pinned action separated from its target. P23 `blocking.py:34–51` applies an inverse shift while `craft.py:19–24` remaps the test frames forward. P26 did a bulk replacement. P28 moved timing in five files. All three could keep deliberate exceptions while sharing the ordinary calculation. Continue to validate end bounds, silent holds, overlap and cycles.

**Acting and gestures · some discovery, some missing control.** [gestures.py:7–115](../engine/gestures.py#L7) already supports eye lead on turns, envelopes, strength, additive overlap and a custom `phrase` on non-speech columns. P19, 21, 22, 24 and 25 use 43, 46, 51, 42 and 64 columns respectively against 34 standard ones. [directions.py:214–250](../engine/directions.py#L214) combines base, profile, speech and gesture deltas. Its gesture conflicts cannot diagnose every contradictory pose already authored in `base` or changed later. Show layer contributions for an actor at the disputed frame, including the post-solve target and actual result.

[motion.py](../engine/motion.py) already has ease, a Gaussian pulse, vector keys and a mix. Six films use its easing. The latest three implement scalar curves again. In `blocking.py` alone, `path` takes 295 explicit tuple arguments in 17 calls in P26, `q` 161 in six in P27 and `at` 151 in eight in P28. These counts use Python call syntax. Many keys encode judgment. A scalar return, convenient arguments, named times and a rise–hold–fall envelope are small worthwhile additions. A Gaussian alone cannot reproduce P27's held pulse.

The more valuable missing operation is **look at a target over time**. Eight films specify `SIGHTS`. [screening.py:62–105,179–195](../engine/screening.py#L62) already locates eyes and tests an angle. Use those landmarks or an object point to suggest eye, head and torso contributions in the actor's frame. Allow a lead, partial turn, drift, delayed return, fixed offscreen point and intentional miss. Report unreachable angles and competing cues. Measure the final pose independently against the intended target. Preserve hand-keyed acting and let two people look at each other without a circular pose dependency. Watching a moving dish should take one target selection and timing choices. Choosing to look past it remains just as easy.

### “Cross the room, pause on the stair and set your end down first.”

**Travel and weight · missing coordination.** [perform.py:42–79](../engine/ensemble/perform.py#L42) knows hip heading, seat, signed walk, stride offset and ankle planting. P19 `blocking.py:152–158` places six paces. P21 `blocking.py:180–189` solves a riser. P25 `blocking.py:99–116` ties phase to distance but `mix.py:224` schedules sounds at a fixed interval. P23 goes further, deriving support, boot positions and sound from planned prints (`blocking.py:108–168`, `mix.py:117`, `test_move.py:67–79`).

Promote two entry points. A route with facing, speed, start foot and stops can generate editable footprints. Explicit prints with elevation, support duration, toe direction and swing clearance cover stairs, sidesteps and carrying. Return pelvis and ankle targets, planted intervals and contact times with surface and load. Test slip during support, floor penetration, reach and separation. Keep weight shift and asymmetry adjustable. [footsteps.contacts](../engine/footsteps.py#L9) already extracts fractional landings from signed walk and `shoe` supplies dry steps. I found no retained use in P22–28. It is well suited to regular strides. A planted carry has better information in the prints, and P27's unseen visitor has no animated feet at all.

**Furniture · an existing helper has a narrow contract.** [furniture.Surface and hooks](../engine/ensemble/furniture.py#L10) use horizontal axis-aligned rectangles and document a seated actor facing +Z. They handle table pressure, clothing and cushion contact. P22 `blocking.py:168` adapts this to the floor, P24 `blocking.py:189` to a rail, P28 to diners facing three ways. This extends beyond the documented orientation. It does not establish a defect. Let a seat expose a local frame, height, usable depth, back and reachable table edges derived from the same dimensions as the rendered object. Transform to that frame for cloth and foot tests, compose existing touch hooks, and allow a timed release for leaning or standing. Test all three headings and a rotated table. The height and silhouette of a particular chair belong to the set designer.

### “He steadies it, lets go with one hand, then reaches for the phone.”

**Hands and objects · strong parts, missing transitions.** Static calls through imports of `ensemble.hands` in P22–28 include **18** `repose`, **35** `blend` and **24** `touching` sites. [hands.py:142–209,254ff](../engine/ensemble/hands.py#L142) provides fingertip offsets, elbow guides, palm orientation, curved approaches, re-solving, actual grip centres and skin wrapping. The wrist solve can clamp an unreachable request. An apparently good target may miss.

1. Give a prop named local points, axes and actual contact regions. Keep the rendered mesh and the corresponding test regions together. A lid rotates, a dish slides, a handset follows the hand, a sofa drives four hands. Express which transform leads in each interval. Reject a cycle or two uncoordinated owners.
2. Let a director select hand, grip, supporting fingers, approach arc, hold, overlap, handoff and departure. Resolve the receiving hand against the object's **current** position and preserve continuity at release. Permit adjustment of wrist twist, curl, elbow and finger offsets. Report achieved error before any cosmetic wrapping. A loose approach, a hard push and an aborted reach can share these operations.
3. Derive proposed checks and key frames from those intervals. Keep a positive contact test, ownership test and separate forbidden intersections for each protected region. Measure on solved, clothed geometry. Include swept transitions and a margin either side of each cut. Print what was skipped, the worst frame and distance, and any changed tolerance. Require a reason for an exception. A zero-pair sweep should be visible next to the prop list.
4. Keep a second way to fail. A wrong coordinate transform used for both drawing and checking can congratulate itself. Use independent screen witnesses, sampled actual mesh distances, every-frame checks for short high-risk spans and deliberately broken contacts in tests.

[video_check.Constraints](../../tools/video_check.py#L384) already checks contact, clearance, Foley onset, ownership, eyeline, continuity and dialogue given callbacks. P19–24 each have `preflight.py`. P25–28 do not. The last three place substantial proof in `craft.check`. [production.py:49–103](../engine/production.py#L49) runs these checks and the automatic visible feet and seam audit with optional crossings. The missing piece is economical setup and coverage reporting. P27's phone and P28's dish make a better joint acceptance test than a new universal grasp solver.

There is already a useful negative control. In the [retrospective clipping trials](../../test/clipping_audit/results/summary.txt#L14), P24 went from zero findings with no pairs to four groups with 5,287 declared pair tests, including the card and glass rim. P23's four apparent floor problems disappeared when the stairs were supplied. Moving its sofa an inch deliberately into the jamb produced three groups. Missing context can hide problems or manufacture them. Preserve these tests when improving setup. The [current floor allowance](../engine/mesh_checks.py#L21) is about 2 mm. Reuse the fixtures with current tolerances.

### “Follow the car. Let people pass, but keep the plate clear.”

**Vehicles · extend the rig around its existing coordinates.** [pink_coupe](../engine/pink_coupe/__init__.py#L21) supplies joints, layers, interior, glass and `through_glass`. Travel turns the wheels. Placement of the car is separate. `fittings.ride` and belts put people in its frame. P25 `stakeout.py:442–483` still uses a tailored two-pass draw for sightlines through the cabin. Let one path return the body transform, distance, speed, wheel state and optional camera or listener mounts. Feed those into the existing fittings, engine sound and follow camera. Let the shot choose obstructions, glass and reflections. Preserve explicit control over cheats, braking, pitch and the camera lag that sells acceleration.

**Background action · audition and continuity are missing.** [street_life.py:237–282,361ff](../engine/street_life.py#L237) offers varied walkers with identity, period, stillness and sideways displacement, plus vehicles. `crowd` counts depth-tested visible IDs given appropriate meshes and occluders. I found no calls to that counter in the sample. P25 `stakeout.py:349` and P26 already use walkers. Offer named paths with entry and exit windows, speed, idle beats, deterministic casting, forbidden zones and separation. Rank a few alternatives by how long extras are actually visible, plate and face obstruction, and continuity through adjacent cuts. Show thumbnails. Let a director place the one person who matters or insist on an empty street. Counting silhouettes alone rewards clutter.

### “Light the table warmly. Keep the present out of sight.”

**Sets, cast and lighting · separate design from repeated setup.** [Mesh](../engine/model.py#L148), [look.Look](../engine/look.py#L101), the shared light, contact and finish shaders and the [five cast functions](../DIRECTING.md#adding-a-character) already handle geometry, drawing, materials, painting and clothing. Yet all ten write `stage`, `prepare` and `draw`. Compare P26 `staging.py:239–257`, P27 `staging.py:81–131` and P28 `staging.py:170–190`. They assemble shader text, upload maps in order, cache static geometry, pack each visible person, bind actor number, anchor, cabin and mouth data, and forward the readback. Even the actor shader lives with the coupe. P19 and P21 reported a texture conflict with the tuxedo (Dec 21, 04:01:28 and 13:35:56).

* Provide an optional shared stage setup for the series look, with visible cast, named static and moving layers, texture-slot checks, documented upload order and a final draw callback. Leave arbitrary shaders and multi-pass rendering available. Give material tags names so a light or decal need not depend on memorized numbers.
* Share the street elements that P19, 21 and 26 actually copied. Expose layout, facade choices, palette, signs, dressing and light separately. P25 `city.py:1–22` takes a different useful route, cropping and remapping `library/set.glb`. Offer examples of both. Keep new places possible. Do not import an archived film at runtime.
* Share placement of garment prints and variations on a cast member's existing palette, hair and wardrobe. P27 `characters/bob.py` adapts Gus's hair. P28 `characters/uncle.py` borrows painting and build functions and adds temples and moustache. These small, distinctive choices are desirable local work.
* Feed solved shoe or prop positions to configurable contact shadows, with per-shot key, fill, rim and practical-light falloff. Compare P25 `staging.py:269–326` and P27 `light.glsl:1–16,46–55`, which needs four shoe uniforms and also tells a story with an unseen visitor's shadow. Keep the visitor, P24's club lighting and P25's candle as artistic effects. Test light on moving faces, cloth, eyes, glass and the final compressed picture against the approved look.

**Cameras and coverage · better framing controls and proof.** Allow fixed or moving endpoints derived from an eye, hand, object or mount, with adjustable margins, look room, lens, lag and independent aim and dolly curves. P28's final camera starts moving its aim six frames ahead of its eye. Preserve this freedom. Use [look.view](../engine/look.py#L72) to preview pixel bounds, subtitle overlap and face clearance across a move. Let a director mark “concealed until the line ends” and “readable for this long”. Check offscreen bounds first, then visible area through depth and occluders, then inspect the actual movie at size and in motion. P26's label and plate and P28's stocking need all three. A text detector or box alone cannot judge the reveal.

### “Let the footsteps stop just before the whisper.”

**Dialogue · effective selection, limited direct control of delivery.** [voicebank.py:26–126,180–248](../engine/voicebank.py#L26) validates readings, picks, explanations and sample timing. In [sound.py:73–148](../engine/sound.py#L73) the voice tool receives voice, delivery text, path and seed. `direction` records intent. Changing those words alone does not change synthesis or its cache key. Expose exactly which controls affect a take. Bring the reading, subtitle, trim, actual gap, repair and neighbouring reactions together in the existing audition. Keep the cached original, comparisons with rotated order and an explicit pick. Use the [listener](../../tools/corner/cornerctl/listening.py#L409) for targeted questions about clarity and rhythm, including apparently clean lines. Its mono input cannot judge stereo placement.

P24 `craft.py:6–65` edits consonant envelopes. P26 `craft.py:25–37` cuts 44 frames from measured quiet regions. A small reversible edit of a selected quiet span with safe edges, a new identity and before/after playback is a stronger candidate than automatic diction repair. After the trim work in `82744cc`, one of 54 selected lines used a repair against 14 of 105 earlier. Different writing, characters and selection also affect that ratio. Preserve deliberate hesitation. The [listening baseline](TOOLS-BASELINE.md#dialogue-evidence) shows missed complaints despite transcript checks. The recent 80, 109 and 34 saved listener answers show real adoption.

**Foley and mixing · a good recorder still needs a sound designer.** [soundstage.Session](../engine/soundstage.py#L22) already places sound by line, frame or sample, with level, pan and fade. It handles dialogue processing, four stems, isolation, premix and master checks. All ten write `levels`, `reflection` and `design`. Nine supply `check_stems`. [sound.add](../engine/sound.py#L166) normalizes the supplied clip to a target RMS. Multiplying an entire clip by a constant gain beforehand can therefore have no audible effect, while a gain change within that clip survives. Show the actual levels after placement. The [guide](../DIRECTING.md#sound) describes mono input. P27 feeds it stereo music. Make channel handling explicit.

* P26 `mix.py:25–58,112ff` builds impacts and brushes and coordinates engine energy with the departure. P28 `mix.py:13–37` builds a room impulse, brush and china strikes. P27 `mix.py:1–11,43–79` identifies **eight** pieces of earlier atmosphere and Foley by source and frames, cuts and varies them, filters the steps through the door and writes a level curve under speech. P23 already links sounds to prints. These are three routes to the same operations.
* Offer approved, traceable source selections with episode-local copies or shared versioned assets, exact offsets, source digest and permitted use. Compose trims, repeats, variation, filter, room send and gain ramps on the existing session. Bind an onset to the solved touch with optional anticipation and let a director break the link. Preview dialogue against individual stems and the decoded mix. Show where an effect masks a line and offer editable gain points around actual speech. Keep silence, offscreen action, timing and overall taste explicit. P26 lowered the engine under two words after hearing the result.
* Check paths as soon as a source is selected. Both recent films adding music had one refusal for an input outside allowed roots. This is a packaging problem. It does not justify loosening input recovery or assuming any soundtrack is available.

### Discovery or a genuinely missing tool?

I searched the final command string of each completed command execution. In P26/27/28, `DIRECTING.md` appears 25/17/9 times and `engine/` 74/99/38. There are **zero** literal hits for `corner inspect`, `REPO_MAP` or `repo_map`, `corner direct actions`, `--contacts`, `--crop` or `--watch`. There is one `direct 27 shot husband` and one `--sheet`. `--resume` appears 11/10/4 times. These are substring observations. They can count source searches, miss aliases and cannot reveal an agent's knowledge.

| Diagnosis | Evidence and response |
|---|---|
| Available and potentially overlooked | [inspect by symbol, outline and caller](../../tools/corner/README.md#L146), live map, action list, contact-event review, motion extremes, native crops and depth-tested crowd count. Put a few relevant invocations and an actual film example next to the current task or error. `--contacts --events` expects supplied integer frames. Link the intervals from blocking so the director need not hand-write yet another file. |
| Available but awkward | P26's [dailies.py](../../archive/corner/part26/dailies.py) was run 39 times. It takes ranges, mixed lists, source, width and columns. P27 made a sheet helper at 16:46:10. P28 used its own render and cut viewers at 18:07–18:08. [Rehearsal](../../tools/corner/cornerctl/previews.py#L19) accepts 1–12 compiled frames at 360 wide without multisampling. [Preview](../engine/directed.py#L291) adds sound and three frames each side of a shot or cue. [Review](../../tools/corner/cornerctl/commands/review.py#L29) can crop a movie. Combine their selectors and let a few frames run at final 720 width and four samples before a whole candidate. |
| Mechanics missing between known tools | A walker needs a route that works in the cut. A fingertip target needs a protected screen. A turn in degrees needs a moving partner. A line needs a reaction and an effect that follow an edit. Examples alone will not supply those relationships. |
| Necessary direction | Writing the joke, choosing whose reaction earns a cut, deciding if a read is kind or menacing, spotting a distracting bow and asking for another take. Count iterations and preserve them when they improve the film. |
| Genuinely unusual | The wheel insert with its special shutter, cat fall, push-up deformation and sung performance warrant escape routes. Extract smaller operations on their second independent use. |

[DIRECTING.md](../DIRECTING.md#ready-made-pieces) already has a good list and a [copy guide](../DIRECTING.md#places-to-copy-from). The [instruction audit](Corner-instruction-audit.md#L254) distinguishes rules, tools and assets. The [map study](REPOMAP-SPANNERCG.md) estimated that cross-code searches were about 3% of calls in its sample. Prefer short worked examples indexed by the intended action, with limits, controls, proof and one failure case. Show them when directing, rehearsing or handling a failed check. Measure whether the agent uses them before paying for another general index or a longer mandatory read.

## 5. How much production overhead could move out of the director's way?

### The expensive part of a revision

I matched `checks/cli/events.jsonl` to `prepare-*.log` within each episode. The 13 successful candidate jobs took **5,119 s (85.3 job-minutes)**. Failed candidate attempts took another 290 s. Nine workprints took 1,027 s, four passed and five failed. Totals include overlapping jobs. In the [time study](AUDIT-26-28.md#where-the-active-time-went), agents were actually blocked for 39.9 minutes on successful candidates. They did other work and checked progress during the rest. The median candidate took 268 s alone and 588 s during the three-way overlap. Neither figure is a controlled measure of hardware capacity.

| Candidate jobs | Pass / fail | Seconds on passes | Verify before render | Picture pipeline | Verify after render | Within verification, screen / models / gates |
|---|---:|---:|---:|---:|---:|---:|
| P26 | 5 / 1 | 1,928 | 548 | 425 | 902 | 626 / 187 / 96 |
| P27 | 5 / 3 | 2,073 | 812 | 268 | 904 | 632 / 335 / 188 |
| P28 | 3 / 0 | 1,118 | 371 | 164 | 537 | 391 / 163 / 65 |
| Total, rounded from logs | 13 / 4 | 5,119 | 1,732 | 857 | 2,344 | 1,649 / 685 / 349 |

**Verification accounts for 79.6%** of successful job time. `PASS pipeline` accounts for 16.7%. About 187 s remain for preparation and other overhead. The final column is a subset of both verification columns. Each pre-render run passed six checks with zero reused. Each post-render run credited five prior passes among twelve. No separate full verify followed those successful builds. Credit the existing improvements before estimating any new savings.

| Final revision | Review packet difference from previous candidate | Verify before / pipeline / verify after | Whole job |
|---|---|---:|---:|
| [P26 street extras](../../archive/corner/part26/checks/review-packet.md#L18) | 278 of 1,533 frames in 9 shots, same mix | 156 / 157 / 260 s | 588 s |
| [P27 subtitle dash](../../archive/corner/part27/checks/review-packet.md#L18) | 228 of 1,584 frames in `marriage` and `wish`, same mix | 102 / 39 / 139 s | 295 s |
| [P28 extra line](../../archive/corner/part28/checks/review-packet.md#L18) | 266 of 1,568 frames in 5 shots, new mix | 99 / 45 / 115 s | 268 s |

These are **observed movie differences after encoding**. They cannot tell a builder what is safe to skip in advance. P27's small note also changed the script, prompt, craft, cues and records. Its [candidate log](../../archive/corner/part27/checks/cli/prepare-20261224T184701Z.log#L30) shows 32.1 s on models, 36.1 s on gates including a reported 21.4 s sweep, and 103.9 s screening the encoded result. Even free rendering would have left over four minutes.

### What already reuses work, and where the boundaries are wrong

* The voice cache, reused maps, matching proof and intact completed render already save work. [render_cut.py:79–116,155–190](../engine/render_cut.py#L79) can resume review of an identical encode. It checks mode, frames, direction, mix, engine, preset and movie digest. A mismatch takes the full encode path. [directed.py:70–118,273–289](../engine/directed.py#L70) binds a broad set of code, cast, media, locks, declared inputs and contract, then binds the direction record to mix and stems. At the last conformed commits, **66 engine files** occur in each of 145, 160 and 129 input paths. This makes sense for provenance.
* [verifyrun.py:149–237,269–325](../../tools/corner/cornerctl/verifyrun.py#L149) distinguishes certified production proof, a changed-input run and forced checks. Candidate builds require all groups and disallow `--changed`. Release checks also exclude it. [verifycache.py:105–158](../../tools/corner/cornerctl/verifycache.py#L105) treats some native probes separately. Custom rules exclude video, review, direction, release and candidate-file checks and add the episode, engine and direction input paths to declared inputs. All ten `verify-inputs.toml` files have empty check tables. Filling those files alone would leave the main bottleneck. [production.proof](../../tools/corner/cornerctl/production.py#L207) also validates the verification plan, runtime, sources and evidence.
* Across the ten adjacent pairs of successful candidates within films, **six** retain identical `animation.json` blobs, **four** identical `cameras.json` and **five** the same mix digest. A dangerous counterexample is P27 `18dff08` → `cff991d`. All three stayed identical while the finger changed. The hand was re-posed downstream. Likewise P26's extras changed staging even though all three stayed fixed. Sound can also read blocking, and `craft.check` can read anything. File names are unreliable dependency declarations.

**A safe order for incremental work**

1. Record why each result would have hit or missed, while running everything. Keep the current whole-film identity. Factor out only deterministic operations with known inputs and independently hashed outputs. A pure stem sum can depend on actual stem bytes, sample count and checker. Caption timing depends on text, sample boundaries, layout and edit. An isolated asset check can key on mesh, materials, rig and validator. A posed model needs the actual post-solve geometry and evaluation conditions. Separate these from arbitrary episode hooks.
2. Build short, disposable previews first. For a changed look, grip or shot, inspect affected spans plus transitions and neighbours. For a subtitle-only change, reuse proven clean frames before subtitle burn, then composite and encode again. For a mix-only change, reuse clean picture only if complete picture inputs match. A changed take may invalidate mouths, timing, props and every later shot. Never splice changed compressed frames by assumption.
3. Admit cached shot or frame work only when the dependency set covers visible and occluding geometry, textures, time and random seeds, camera and temporal samples, light, shaders, settings, driver and runtime. Include spill over a cut, moving shadows and audio tails. Unknown Python, missing outputs, changed proof code, unexplained nondeterminism or an untracked read should force fresh work. Compute full and incremental versions side by side on historical edits before trusting a hit.
4. Retain full decoded picture, captions, motion across cuts, face and eye continuity, final audio and sync, delivery, evidence and exact approval on the actual candidate. Accelerate the expensive screen separately by profiling decode, projection and repeated measurements, then proving identical findings. The wrong-film approval held in P28 is evidence for retaining this boundary. Do not ascribe all 1,649 screen seconds to potential reuse.

### Images, context and waiting

| Review and waiting | P26 | P27 | P28 |
|---|---:|---:|---:|
| Images actually returned to the model | 82 | 103 | 49 |
| Low-text results / images in them | 35 / 47 | 27 / 57 | 22 / 30 |
| Median incremental tokens per image in those results | 3,096 | 1,723 | 2,369 |
| Estimated tokens added once by those results | 156,469 | 80,895 | 70,292 |
| Estimated image context carried across later steps, prior study | 18.3M | 14.2M | 6.5M |
| Calls only checking a job / also doing work | 84 / 84 | 143 / 104 | 90 / 36 |
| Input to steps following those pure checks | 10.6M | 20.8M | 14.4M |

**Three ways of measuring the same context.** Count `input_image` output items, including sheets returned by helpers. A sheet is one image. Tool names and image-view records miss some. To estimate the initial addition, take adjacent usage records with rising input, subtract preceding input and preceding output from current input, and retain image results with under 200 characters of returned text. Divide by images for each result, then take the median across results. The selected 134 images account for approximately **307,656** additional tokens including protocol overhead and any other context changes. This is a proxy, with different filtering from [the prior study](AUDIT-26-28.md#top-token-sinks-with-evidence). Its **39M** carried estimate counts later rereads until compaction. The **45.8M** attributed to pure polls counts all context on the next steps, including images. These quantities overlap. Most input is cached. None is a bill.

**Ask for fewer pixels where they add little.** Start with a compact numbered sheet of just the changed action, cuts and worst measured frames. Return exact frame IDs and paths. Escalate to native crops with a context frame, pairs of before/after views and a short moving clip with sound. Keep the full-size look at small eyes, lettering, fingers, movement and compression. A crop can hide a competing action. P27 and P28 show why shrinking all review images could cost an entire rebuild. Record image dimensions, usage deltas and which finding came from which view.

**Resume the film, including what remains undecided.** Seven compactions took about 635 seconds, some during builds. The [prior audit](AUDIT-26-28.md#top-time-sinks-with-evidence) found five uses of resume after compaction yet six reopens of the brief and contract, 18–63k characters per recovery. P28 repeated recent inspection. [P21's fresh session](AUDIT-20-21.md#L189) carried a 198,221-character replay. [P25's replacement backend](TOOLS-BASELINE.md#reading-and-recovery) received very little. [status --resume](../../tools/corner/cornerctl/commands/status.py#L482) already shows files, shots, flagged lines, approvals and recent notes. Add the current brief version, fixed beats, latest owner changes, affected spans, last actual evidence reviewed and at what resolution, open judgments, job handle and next step. Invalidate stale findings by source and movie identity. Retain a link to full history and read new owner messages directly.

**Stop scheduling model turns as a timer.** The 317 pure polls were 26% of outer calls. During builds the median interval was 21/19/16 seconds. [Wait and rejoin](../../tools/corner/cornerctl/commands/build.py#L13), [configured waits](../../tools/corner/cornerctl/config.py#L25) of 240 s by default up to 280, detached work and [status --watch](../../tools/corner/cornerctl/commands/status.py#L27) already exist. Prefer one wait until change, failure, timeout or result. Surface milestones that let work proceed, such as “movie available for viewing”. Combine independent tasks. Offer safe cancellation of a superseded build at a checkpoint with cleanup and clear ownership. P28 saw the bow before the job finished. Test bounded concurrency separately for throughput and single-film latency. Counting every poll as recoverable elapsed time would double-count the running build.

## 6. Where to invest first

Ranked for the goal of giving the director more time and freedom. The estimates are scenarios to test against these films. They overlap. Do not add them or convert lines directly into minutes.

| Order | First deliverable to try | Plausible benefit and cost | Risk and stop condition |
|---|---|---|---|
| 1 | Put three worked examples beside the existing controls. Give rehearsal the ranges and sizing of P26 dailies, contact frames and selective final-quality shots. Offer current script, duration, open choices, music and house-style checks at take lock without forcing a new approval step. | Low to medium effort. Four visible or audible findings across three first rounds prompted replacement candidates. Catching even one before encoding avoids one 4–10 minute job less the rehearsal cost, only part of that in blocked time. Earlier story feedback is an opportunity, with no assumed saving. | A tiny view hides the issue, a compulsory checklist constrains the scene, or a huge example displaces useful context. Count defects caught before the first candidate and total review effort. |
| 2 | Share marks, scalar curves, explicit rest poses and target-driven gaze. Demonstrate the five diners and the P26 reply retime. | Medium effort. The acting sample below contains 258 lines. Removing even a quarter of the mechanics and definitions by line count would mean about 65 fewer local lines across three films. The larger win would be fewer scattered changes on a note. | Mechanical eyes, flattened timing or lost overrides. Require a deliberate miss, a silent hold and a partial turn to survive retiming. |
| 3 | Pair local prop targets, timed support and release with independent contact, exclusion and visibility checks. Start with the handset, dish and lock. | Medium to high effort. 276 sampled contact lines and 25 projection lines. A quarter is about 75 lines. P27's 30 inline acting and contact calls suggest probe work may be the bigger prize. | Shared mistakes can pass every test. Stop on any undetected seeded intersection, hidden fingertip, bad reach or widened tolerance. |
| 4 | In parallel, improve wait, recovery and compact review. Offer the same brief and evidence on reconnect. | Low to medium effort. Halving pure polls at comparable context would avoid roughly 159 calls and 23M gross input tokens over three films. Reducing low-text image additions by one third would save roughly 103k tokens at insertion. | Most input is cached. Confirm actual extra input, compactions and wait latency. Stop if fewer views increase missed defects. |
| 5 | Log dependency decisions, split pure checks and test reuse in private builds. | Medium to high effort. P27's dash offers up to 53.5 s in model and clearance work **if** both prove unchanged, before lookup and proof costs. The 39 s picture pass is a separate upper bound. Other edits may save nothing. | Stale pixels, samples or proof are unacceptable. Any false hit blocks deployment. Preserve final movie checks. |
| 6 | Share cast/layer setup, a street kit, contact shadows, room sends and cue placement. Add route, seat, carry, vehicle and extras controls when the corresponding shot recurs. | Medium effort per family. In the spans below, a quarter of setup and sound is about 42 lines. Moving 90 of 133 town lines would be plausible for another visit to that street. A new interior gains none of that. | Sets, sound and silhouettes start repeating. Require contrasting treatments in a second film. Reject a helper whose options take as much work as the original. |

**How the estimates were bounded.** I selected disjoint spans by hand, then applied the same filtered-line rule. They are examples of code affected, including choices that will remain local. They are neither a census of reducible work nor measured savings. The quarter assumption is deliberately simple. At 10–40% net replacement of the 726 non-town lines, the result ranges from 73 to 290 lines, about 3–12% of all retained code in P26–28. Configuration, exceptions and tests must be counted again in the treatment. A shorter source with a longer debugging cycle would be a loss.

| Area | Inclusive source lines used | Filtered |
|---|---|---:|
| Acting | P26 `blocking` 21–116, P27 20–104, P28 42–132 | 258 |
| Contact | P26 `staging` 25–104, `craft` 39–69. P27 `blocking` 105–174, `craft` 15–76. P28 `blocking` 133–159, `staging` 85–111, `craft` 42–46 | 276 |
| Projection | P26 `craft` 82–88 and 110–115, P28 33–41 and 47–51 | 25 |
| Stage | P26 `staging` 239–257, P27 81–131, P28 170–190 | 85 |
| Sound | P26 `mix` 12–58, P27 23–53, P28 9–37 | 82 |
| Town | P26 `rue` 1–139 | 133 |

Adopt [Corner's existing maintenance rules](../MAINTENANCE.md#the-shared-engine). Prove a second use, take plain values, keep imports free of side effects and test old results as well as failures. Do shared work between films. Keep `directed-v1` frozen. A changed contract or starter belongs in a compatible new version alongside the old one. Preserve `style-1`, archived inputs, take identities, arbitrary episode hooks and the release guarantees. Start with optional functions and examples. A new language, wholesale rewrite or standard set of performances would need evidence that these smaller changes fail.

## 7. A controlled test of directing effort

**Question.** Given the same cast, props, material, recording and dramatic requirement, can an agent stage and revise unfamiliar action with less implementation work while retaining the ability to surprise the viewer? A historical replay alone can reward memorizing the answer. Include a change of direction and a transfer test.

### Scenes and tasks

| Frozen historical window | What must read in motion | Sealed revision, delivered after first submission |
|---|---|---|
| P26 `miss` through `open`, frames 390–617 | A false catch, one backward tick between “two” and “one”, two clicks, opening, no premature nameplate. Fingertips and onsets agree. | Delay “one” by six frames. Preserve the count before “two”, add a wary look and have just one click lag its contact intentionally. |
| P27 `buzz` through `pocket`, 215–479 | The vibration motivates a look and the support hand leaves, retrieves and raises the handset. Main grip survives. No finger through the screen, cuff or head. | Delay commitment until later in the warning. Show the hesitation clearly from a new angle while retaining the call start. |
| P28 `offer` through `fork`, 0–237 | A dish slides from Claire to Nell. Smiles pass between diners, one shuts off and a fork hits the table. Viewers should identify the new target without subtitles. | Move the recipient one seat, keep the other guest silent, change who notices first and make the fork land later. |
| P28 `guy` through `gift`, 1302–1568 | A new line, a reaction and a pan that holds the reveal until the last word and leaves both words readable. | Use the supplied alternate read with a longer pause and keep the end locked. Change the reveal's emotional emphasis without exposing it early. |

Keep P23 `feel` through `save`, 1356–1550, unseen during development. Test transfer to two actors sharing a sofa on stairs. Also commission a short new variation, for example a standing guest who starts to offer a tray, misreads a look and withdraws it. Supply a different prop and layout with no reference composition. Score inventive staging here separately from reproduction fidelity. If testing street or vehicle helpers later, use P26 `drive` through `away`, 1281–1533, with an extra crossing that must leave the plate readable.

### Treatments and controls

1. **A, the baseline.** Freeze this revision, existing guides, controls, normal starter and ordinary access to permitted examples.
2. **B, discovery alone.** Same executable code, with a short task-indexed route to existing functions, limitations, review commands and examples. Count the tokens needed to read it.
3. **C, composition.** B plus only the small functions under test, initially marks, targets, transition and coverage helpers. Document the additional controls compactly and count their reading cost. Keep raw hooks equally accessible. Use the same preview and build service in every arm. Test improved rehearsal, incremental checks and polling in separate matched trials.

Use isolated scratch copies as in [the rebuild procedure](../MAINTENANCE.md#rebuilding-an-old-film) and [matched comparisons](BENCHMARKS.md). Never release these outputs. Supply a sealed harness with the same verified assets, neutral placement, prop meshes, raw sound choices, locked takes, surrounding shot boundaries and handles. Keep the rest of a valid-length film frozen for whole-cut checks. Give every arm the same written beats and the same limited reference playback for the historical task. Withhold target code, generated curves, solutions, checks, transcripts, revision history, completed dailies and filenames containing answers. Strip target-specific examples from all accessible references. Derive helpers on other scenes or other props where possible. Label any scene used in designing a helper as a development case. Keep the holdout and original tasks private until the design is frozen.

Run fresh, independent contexts for each arm and scene, matched on model, effort, tool access, context limit, hardware, warm caches, runtime, render settings and any controllable seed. Randomize and balance order within blocks. Run builds alone. Start with three blocks per historical window, **36 runs** for the four windows, each including the same surprise note. This pilot estimates variability. Set the equally applied time and token limits before opening results, record timeouts as failures and use pilot variance to size a confirmatory study on unseen tasks. Avoid comparing a treated rerun with the original transcript as its sole control.

### Measure the complete cost and protect the filmmaking

* **Capture every attempt.** From brief to first acceptable submission and again through the note, retain calls and results, diffs including deleted probes, runtime, model input split by cache, output, images, compactions, blocking waits and human interventions. Report per scene and per accepted second. Count local Python, shader, configuration, binding code and temporary scripts separately. Measure helper development, tests and maintenance once, then report break-even uses as one-time cost divided by observed net saving per reuse.
* **Measure the role directly.** Have two reviewers label a sample of mixed calls independently using visible actions and outputs. Distinguish story, performance, camera and editorial judgment, implementation of motion and technical art, sound implementation, debugging and proof, and production administration. Allow mixed or unknown. Resolve disagreements and report agreement and a range for mixed work. Primary effort measures are output tokens on implementation and debugging, and active production minutes through an accepted revision. Also report total output, distinct edits, time to first visible action, notes completed without low-level code and the proportion of choices expressible through existing controls.
* **Require independent proof.** Run identical hidden checks on final solved meshes, slip, sightlines, grip and forbidden surfaces, ownership, continuity, concealment, duration, motion, subtitle placement, sample onset, speech clarity and final mix. Compare against the film's own tolerances and a clean reference run. Test the checkers with a penetrated screen, wrong floor, slipping grip, shifted cue, obscured lettering and uncovered pair. Validate both intended holds and real freezes. Do not allow an arm to weaken the evaluator, omit hard frames or conceal a failure by cutting away.
* **Keep viewers unaware of the tools used.** Randomize unnamed full-speed clips at delivery size and equal playback level, with the original among the references. Have at least five independent viewers per clip answer who noticed what, when the reveal landed and what they heard before discussing it. Collect 1–5 scores for believable motion and contact, readability, character, comic timing, visual finish, sound and overall quality. Review small details in motion and from a witness angle afterward. Have a separate panel judge originality on the novel takes, recurrence of stock solutions and how well the revision changed the performance while keeping fixed choices. Compare variations across runs. Different pixels alone do not demonstrate an original idea.
* **Decide in advance.** Suggested targets for confirmation are at least 25% lower median implementation output and 15% less active time through revision for C against B, no rise in failures or total output, no missed critical defect, and successful execution of all fixed notes. Predeclare a non-inferiority margin of 0.3 on the five-point quality, originality and control scales and five percentage points on comprehension. Report paired effects by scene with uncertainty intervals clustered by run and scene. Require intervals that support the quality bounds. A small inconclusive pilot warrants more trials. If B captures the gain, improve examples first. If only the historical cases win, keep the helpers local.

For the **separate operations test**, replay the logged dash, fingertip, bow, extras, retimed take and mix edits with fixed outputs, changing one optimization at a time. Alternate cold and warm runs. Count actual hits, false hits, overhead, peak storage, job time and time blocked. Compare full and incremental findings, pre-encode frames, stems, decoded frames and sync with repeated full-build variability. Mutate a shader, asset, unlisted hook and adjacent frame to force invalidation. A missed dependency ends that trial. Replay identical job traces for polling and handoff tests. Score time to notice failures, repeated reading, missing decisions and unnecessary turns alongside tokens saved.

## 8. Evidence and reproducibility

The report can be read without the local session stores. Recounting requires the original archives and sessions. The links point into this workspace. Use the numeric prefix under [the archive](../../archive/corner/) and the source revision on each [film card](../films/). For shared interfaces, use the revision at the top of this report. Guide examples, costs and tool availability changed during this series.

| Part | Goose production session | Backend file ID prefix, in production order |
|---|---|---|
| 19 | `20261221_11` | `01a296b6-0fda`, `01a298ac-2ac5` |
| 20 | `20261221_12` | `01a2973f-7b16`, `01a298ac-212a` |
| 21 | `20261221_15` | `01a298c4-fae2`, `01a29b4b-264c` |
| 22 | `20261222_12` | `01a29ef7-8d56` |
| 23 | `20261222_13` | `01a29ef7-a4f3` |
| 24 | `20261222_15` | `01a29f09-2513` |
| 25 | `20261222_20` | `7fcf2582`, `00312cf5` (Claude) |
| 26 | `20261224_18` | `01a2a8e6-30d8` |
| 27 | `20261224_19` | `01a2a8e6-61f7` |
| 28 | `20261224_24` | `01a2a933-f936` |

* **Time and tokens.** Match kickoff, film and release, including later backends. Exclude planning, tool development, monitoring and audits. Read Codex rollout JSONL under `~/.codex/sessions/2026/12/`. Sum `task_complete.duration_ms`, count `compacted`, and sum `token_usage_record.payload.usage` once per step, including compaction. Avoid cumulative counters. Subtract cached input from total input. Count outer `function_call` and `custom_tool_call` items separately from nested completed commands. Use the first `task_started` through its completion for round one. For Claude under `~/.claude/projects/-workspace/` take the last usage per assistant message ID and distinct tool-use IDs. See the [session map](../../tools/corner/metrics/sessions.toml) for P20–25 and the [P25 timing audit](AUDIT-22-25.md#the-four-sessions-at-a-glance). Rounded totals can differ from sums of displayed figures.
* **Patch and inline signals.** Number outer calls from one per recent rollout. Associate completed `FileChange` events with the current call. Match the basename to a counted file. Use new file contents and added diff lines, trim both ends, apply the same filter and deduplicate within a file across all attempts. Compare with the final set in that file. This recovers 1,099/1,099, 628/629 and 647/648 distinct final file/line pairs. It misses edits outside the captured events and repeated work on identical strings. For other calls with no completed patch, flag an `import` or `from … import` statement beginning at a line or quoted-string boundary, allowing whitespace and requiring a line break or statement terminator. Count stored source as well as immediate execution. Assign the following usage record's output to the call. Measure the interval from the previous result or turn start to the call, rounded to tenths of a second. This interval excludes the call's own execution and can include compaction.
* **Judgment calls.** For the subject counts, classify a sightline to another actor with acting, a projection against a lens with camera, a route trial with traffic, a caption/read comparison with dialogue and a whole-version comparison with general checks. These labels are a single reviewer's coding. The call numbers below make borderline cases auditable. For poll, read, carried-context and owner-round attribution I used [the earlier audit's classifications and cautions](AUDIT-26-28.md#where-the-active-time-went). No attempt was made to infer private thought or a cause for each token.
* **Candidate evidence.** Take the conformed revision printed by each passing candidate log. Compare adjacent Git blobs under `corner/episodes/partN/` and `prepared.json` mix field within each row below. Sum `VERIFY ok` seconds and `PASS pipeline` seconds once per job. Use `events.jsonl` for job time. Exclude failed jobs from stage totals. Check the final packets against the previous candidate, keeping SHA identities separate from source commits.

| Part | Passing candidate conform commits in order |
|---|---|
| 26 | `d407f68` → `7e8e866` → `fdd381f` → `ca5ae27` → `1ea22c4` |
| 27 | `18dff08` → `cff991d` → `9c1438c` → `febb129` → `0b7e1dc` |
| 28 | `ee492f4` → `00cb364` → `7d79239` |

<details>
<summary>Call numbers for the 164 inline Python classifications</summary>

| Part | Primary subject | Outer call numbers |
|---|---|---|
| 26 | Acting and contact | 20, 34, 42, 43, 47, 69, 73, 83, 87, 109, 269, 275, 278, 288 |
| 26 | Set and traffic | 8, 9, 15, 290, 347, 349, 354, 367, 370, 386, 387, 389 |
| 26 | Camera and picture | 64, 71, 82, 106, 110, 270, 321, 415 |
| 26 | Sound and lines | 21, 22, 23, 24, 25, 27, 28, 94, 140, 141, 189, 190, 205, 206, 209, 210, 211, 223, 228, 283, 291, 292, 300, 309, 319, 333, 335 |
| 26 | General | 67, 157, 218, 238, 294, 297, 322 |
| 27 | Acting and contact | 14, 42, 49, 74, 77, 92, 98, 99, 110, 114, 115, 200, 202, 204, 208, 222, 272, 275, 303, 310, 326, 329, 335, 337, 343, 362, 367, 378, 388, 397 |
| 27 | Set and traffic | 63 |
| 27 | Camera and picture | 65, 85, 126, 144, 146, 157, 163, 323, 351, 371, 382, 464 |
| 27 | Sound and lines | 44, 45, 86, 111, 137, 177, 178, 179, 217, 241, 244, 246, 273, 312, 316, 358, 418, 419, 426, 499, 508 |
| 27 | General | 5, 106, 431, 440, 442, 509, 529 |
| 28 | Acting and contact | 12, 39, 87, 88, 93, 132, 149, 232 |
| 28 | Set and traffic | 97, 98, 174 |
| 28 | Camera and picture | 48, 105, 127, 130, 178, 185 |
| 28 | Sound and lines | 110, 218, 220, 221, 238 |
| 28 | General | 229, 237, 252 |

</details>

**Bottom line.** Corner is close to director-led work for choosing voices, conventional coverage, linked cuts and getting a finished movie checked and delivered. It is still a programming environment for much of the physical performance and the interaction of props, environments and sound. The next useful milestone is a director who can change who gets the potato, when the smile dies and where the fork lands, then see and hear the revised beat, without opening five source files. Judge success by how well the director can make that second choice.
