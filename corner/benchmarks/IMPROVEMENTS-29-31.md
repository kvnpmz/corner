# The Corner after Parts 29–31

**The crew is taking over routine acting and timing. Technical work still occupies a large part of a production.** The clearest example is Part 31. Two grips and three prop moves direct the paper exchange. Its three lines of blocking only declare inputs. Part 30 still needed 150 lines in the same file for the salute, surrender, wallet and release. Priorities here follow the observed failures in `AUDIT-29-31.md` and the following measurements, taken before implementation.

## What the episodes retained

The [earlier filmmaking audit](FILMMAKING-AUDIT-19-28.md) supplies the counting rule. In [the archive](../../archive/corner/) count top-level Python and GLSL plus `characters/*.py`, excluding unchanged directed-v1 starters after number substitution. Filter blanks and whole lines starting with `#` or `//`. Python totals include embedded shaders and docstrings. Count shot starts and action times written as strings in the final cues, and cameras by use. Audition options include reused recordings.

| Part | Files | Physical lines | Filtered Python + separate GLSL | Blocking | Named starts / shots | Python cameras | Named times / actions | Look + feel | Lines / options |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 29 | 6 | 564 | 511 + 0 | 32 | 24/25 | 1 | 36/39 | 14 + 14 | 20/44 |
| 30 | 9 | 1,150 | 878 + 165 | 150 | 3/31 | 1 | 2/32 | 6 + 19 | 22/47 |
| 31 | 7 | 683 | 538 + 105 | 3 | 24/26 | 0 | 44/48 | 10 + 23 | 20/46 |
| 29–31 | 22 | 2,397 | 1,927 + 270 | 185 | 51/82 | 2 | 82/119 | 30 + 56 | 62/137 |
| 26–28 | 24 | 2,711 | 2,304 + 159 | 453 | 4/84 | 8 | 2/90 | — | 54/134 |

Filtered code fell 10.8% to 2,197 lines. At least 588 lines match earlier films in runs of five or more (26, 262, 300 respectively). Compare stripped filtered lines with each earlier file since Part 19 using SequenceMatcher with autojunk off, counting each receiving line once. This includes all 176 lines of `rue.py` and 250 of `street.py`. Matching text measures reuse imperfectly. It cannot measure new writing.

**Estimated purpose of retained lines** from assigning each block its main job. Art includes authored scenery, props and textures. Mechanics includes movement, contact, costume fitting and camera hooks. Shading includes embedded material code. Lighting, art and timing choices also occur inside technical code.

| Part | Art | Mechanics | Shading | Stage integration | Sound | Craft and checks |
|---|---:|---:|---:|---:|---:|---:|
| 29 | 176 | 121 | 51 | 42 | 67 | 54 |
| 30 | 352 | 261 | 165 | 82 | 91 | 92 |
| 31 | 309 | 70 | 105 | 60 | 41 | 58 |
| Total | 837 | 452 | 321 | 184 | 199 | 204 |

For example, the office and chair in 29 count as art, the seated rise, planted foot, moving chair and clipboard grip as mechanics. The rise and 30's changing two-handed contacts, finger guards and debris need choreography beyond the current cues. Both use existing hand or pose helpers. The eased doorway move in 29 and background walkers in 31 have close built-in alternatives. The files cannot tell us whether the author missed them or preferred custom timing or figures. Repeated shirt fitting and manual calculations of take spans are clearer opportunities for reuse.

All six profiles choose idle behaviour, five choose seated or standing placement. Of 82 shots, 71 use fixed cameras and nine use built-in moves. There are 16 explicit look manners, 56 mood settings, 64 strength settings and seven blink cues (59 blinks previously). Part 29 adjusts step, bob and sway on the only walk. Part 31 uses touch and tap. Three custom phrases remain. Selection and parameter changes dominate over writing new strategies. The two batches had different stories, tools and revision counts.

## How much work still involved code

I reapplied the previous call measure to the six original session logs. Count completed patches touching episode code and additional outer calls with Python import syntax and no completed patch. Associate each with the following usage record and the interval from the preceding result or turn start, excluding tool waits. This reproduces both prior output totals below.

| Part | Patch + additional calls | Associated / total output tokens | Share | Minutes before calls |
|---|---:|---:|---:|---:|
| 29 | 13 + 22 | 20,866 / 52,445 | 39.8% | 8.5 |
| 30 | 24 + 11 | 25,621 / 60,495 | 42.4% | 10.1 |
| 31 | 0 + 36 | 24,311 / 54,360 | 44.7% | 10.1 |
| 29–31 | 37 + 69 | 70,798 / 167,300 | 42.3% | 28.7 |
| 26–28 | 74 + 164 | 151,840 / 339,893 | 44.7% | 63.5 |

Through first handoff the share fell from 99,644 / 188,558 (52.8%) to 63,542 / 142,614 (44.6%). These steps mix programming, visual decisions, diagnostics and reasoning. The remaining output includes reading, coordination and review. A precise directing percentage is unavailable. Part 31 used shell edits with no completed patch events. Including six visibly missed edits adds 1,774 tokens and raises the newer full-session share to 43.4%. The first-round shift and cue adoption are more convincing than a small difference across whole sessions.

## Changes and evidence

* **Eyes.** All first candidates failed. The model check now passes flagged live samples through the delivery colour conversion and codec with subtitles, reusing existing draws. A grouped warning survives log truncation. `corner direct N eyes ID` samples the current edit after a fix. On preserved workprint inputs, nine frames per shot reproduced all three risks. Median vivid red counts per eye were 20/4 in `labour`, 11/0 in `promotion` and 0/0 in `desk`. Sparse encoding changes frame neighbours and can miss or overstate problems. Custom checks and the full decoded screen remain.
* **Early picture checks.** Five workprint failures cost 7.67 blocked minutes. A small first-frame seek caught 29's texture state leak at commit `b07ddcd`. The shared exposure test rejected its solid frame 1552 despite the allowance and flagged 30's frame 1605 at spread 11.4 (decoded 11.2). Non-solid risks warn. An obsolete saved frame 1552 now exercises 1551 on a shortened cut, preserving the case. Explicit invalid requests fail. A failed but fully decoded workprint can supply diagnostic frames only.
* **References.** The wrong shirt revision took 8.14 active minutes. `corner reference find "no plans today"` found 11 cards, including ties. Verified master frames distinguish Parts 26 and 28. Search results are leads, and an ambiguous request still needs the owner's intent. The reusable print matched 29's two artwork arrays and sample texture coordinates exactly. Its shader compiled. Caption rehearsals show lettering near cuts.
* **Rehearsal and context.** The first rehearsal can use its own compiled inputs for costume paint. Removing the saved receipt in a private copy of 31 reproduced the failure, then painting and reuse worked with no receipt written. `takes --timing` matched all 20 recorded spans through frame 1,727. Its summary was 543 bytes versus 29,914 for the options file. The directing index is 392 bytes versus 11,124 for the first 135 guide lines. These are smaller answers to narrower questions. Short resume retains the hash, requirements, references and notes. The audit found 89 short non-image polls. The command already waits up to four minutes and rejoins. Fork and brief guidance now address the calling tool's wait.

**Expected benefit.** The three failed candidates blocked 424 seconds. Preventing all three with 20–40 seconds of extra checks per film would recover roughly 5–6 minutes, the audit's scenario. No wall time or token saving has been demonstrated in a new batch. No full film, voice run or new approval was needed.

**Verification.** 175 focused tests passed across scene and movie checks, cache use, CLI output, directing, planning and guide consistency. Shared lint and the generated map check passed. Historical reproductions used isolated copies and released pictures. No production blocker surfaced in this scope. End-to-end cost under load remains unmeasured.

**Deferred.** Keep concurrent jobs, full delivery checks and procedural hooks. The evidence does not warrant a queue, cross-run proof changes, automatic conversation resets, a general street builder or a new physical interaction system. Check actual warning precision, retries and polling on the next films.
