# How to evaluate a change or a replacement

This is a proposed evaluation procedure. [Current safeguards](behavior.md) already run in production. The [evidence log](evidence.md) states exactly what was exercised here. The features are readable specifications with pointers to tests. There are no Gherkin step definitions. Parser success only checks form.

## First choose the claim

| Claim | Independent comparison | Pass condition |
|---|---|---|
| Refactor with no change in behavior | Same fixture against old and new in separate processes and private roots | Same public outcome, allowed side effects, timing, identities, warnings and refusals. Disagreements require a decision, including if the old implementation has a bug |
| Optimize a stage | Reference path versus optimized path on identical inputs and environment, then fresh versus warm | Equivalent semantic outputs and negative cases, no new stale passes, measured gain beyond run variability |
| Extend the current profile | Previously accepted and rejected corpus, plus new valid and invalid examples | Preserve v1 compatibility and reject incompatible versions. Define the migration separately where compatibility cannot hold |
| Replace a component | Contract examples and external readers independent of the replaced code | Meet the supported profile, or identify exactly which new profile requires approval. Do not issue release evidence using a comparison harness |
| Recover a release | Hash delivery, check record and archived manifest, separately check availability of inputs and source history | Preserve the exact master. A successful rebuild or replay is insufficient as delivery evidence |

For each result record scenario ID, profile, fixture and input hash, revision and local changes, tool and device versions, expected outcome, observed outcome, artifacts, elapsed time and reviewer where needed. Use pass, fail, unsupported, blocked or awaiting human review. Missing facilities and unrun checks do not count as passes.

## A small independent oracle

[scene.json](vectors/scene.json) has two hand-computed outcomes and six single-fault inputs. Its shot rows mean ID, first frame, exclusive end, line IDs and offscreen speakers. Camera rows mean frame, shot, eye XYZ, aim XYZ and vertical field of view. The expected edit follows directly from arithmetic. With reply ending at 110, the cut is 100, the nod peaks at 108 and the film ends at 1510. The second case shifts only the line end. A replacement need only map its output into this projection.

From the workspace root, this read-only example exercises the current resolver. It does not instantiate an episode, read a take or invoke a GPU. The diagnostic fragments below distinguish rejection reasons in this revision. A different resolver can map its own errors to the same reasons.

```sh
PYTHONPATH=corner/engine venv/bin/python3 -B -c 'import json, copy
from directions import resolve, camera_frames
v = json.load(open("corner/specs/vectors/scene.json"))
for e in v["expected"]:
    data = copy.deepcopy(v["input"])
    data["events"][0]["end"] = e["reply_end"]
    board, beats, _ = resolve(**data)
    shots = board["shots"]
    cams = camera_frames(data["scene"], board)
    assert len(cams) == board["frames"] == e["frames"]
    assert board["frames"] * 1600 == e["samples_per_channel"]
    assert [[s[k] for k in ("id","start","end","lines","offscreen")] for s in shots] == e["shots"]
    assert [shots[1]["hold"][k] for k in ("start","end")] == e["hold"]
    assert beats["notice"]["peak"] == e["notice_peak"]
    assert [[r[0], *cams[r[0]]] for r in e["cameras"]] == e["cameras"]
diagnostics = {
    "short film": "got 1499 frames",
    "long film": "got 1801 frames",
    "cycle": "circular timing",
    "hold outside shot": "inside its shot",
    "invalid lens": "fix position, aim or lens",
    "unknown speaker": "include the speaker",
}
for case in v["reject_one_change_to_original"]:
    data = copy.deepcopy(v["input"])
    target = data
    for key in case["path"][:-1]:
        target = target[key]
    target[case["path"][-1]] = case["value"]
    try:
        camera_frames(data["scene"], resolve(**data)[0])
    except ValueError as exc:
        assert diagnostics[case["reason"]] in str(exc), (case, str(exc))
    else:
        raise AssertionError(case)
print("scene vectors pass")'
```

Future fixtures should include a speechless scene with audible environment, a one-frame shot, a sample-boundary interruption, custom cast, subpixel glare and text across a cut. Pair a valid case with a change that should fail. Keep small synthetic data in Git and large approved material under existing local backup practices.

### Word and moment timing

[word-cues.json](vectors/word-cues.json) is a second, hand-calculated projection for the six verbs, an ordinary nod and two uses of `until`. Both events start on picture 20. The second occurrence of “that” is 48,048 samples into the take. Adding the first sample gives 80,048 or 81,647, which puts the word on picture 50 or 51. Only dependent timings shift. The nod's exclusive end includes its fall. The hand's contact persists beyond the end of its arrival beat. These checks cover resolution and readback only. The [study overlays](evidence.md#cue-probes) exercise larger edits.

```sh
PYTHONPATH=corner/engine venv/bin/python3 -B -c '
import copy, json
from directions import resolve, at
v = json.load(open("corner/specs/vectors/word-cues.json"))
for case in v["expected"]:
    data = copy.deepcopy(v["input"])
    data["events"][0]["startSample"] = case["startSample"]
    board, beats, _ = resolve(**data)
    assert board["moments"]["hit"] == board["shots"][1]["start"] == case["hit"]
    assert board["shots"][0]["end"] == case["hit"]
    fields = ("start", "peak", "end", "until")
    assert {k: [row.get(f) for f in fields] for k, row in beats.items()} == case["beats"]
    saved = json.loads(json.dumps([board, beats, data["events"]]))
    for key, _, _, ref, settings in data["scene"]["actions"]:
        assert at(ref, *saved) == case["beats"][key][1]
        if "until" in settings:
            assert at(settings["until"], *saved) == case["beats"][key][3]
print("word cue vectors pass")'
```

## What to test below Gherkin

| IDs | Method and deliberate perturbation | Oracle |
|---|---|---|
| P03–P12, Q05, O03–O07 | Stateful tests over free, planned, interrupted, occupied and published slots. Race two saves, claims or job starts. Disconnect the waiting client and vary the requested mode | At most one winning claim or writer per number, compatible job rejoined, unrelated slot and staged files intact. A stale revision cannot win |
| T06–T15, C01–C09 | Generate acyclic timing expressions and edge cases. Compare with a simple interval calculation. Translate an anchor by six frames, seek backwards, change one anchor into a cycle | Exact sets of visible speakers, offscreen lines, bounds and camera endpoints. No mutation of source events. Invalid real edits fail. Retain reduced failing cases with seed and scope |
| T16–T21, Q09 and Q11 | Compare hand-labelled word onsets with the placed event using exact sample arithmetic. Perturb timing without moving the start frame, remove measurements, repeat a word, cycle a moment and clip a look | Check ambiguity, offsets, hold and fall, each reader's interpretation and whether the source of timing is visible. Measure recognition error separately from deterministic frame math |
| A01–A08, A18–A19 | Play the same fixture from fresh inputs twice. Move one look, rotate a seated actor and change only one mood. Repeat with a custom base and isolated gestures | Compare unaffected tracks, head direction and angle to known targets, suppression of idle motion and speech ownership. Keep a gesture-only control |
| A09–A17, C14–C18, Q10 | Track a point in the prop's own axes through contact, release and transfer. Measure planted feet against world coordinates. Remove a drawing, shift one finger for one frame and test a place without a starting position | Measure joints and actual skin against a separately defined target. Distinguish warnings, sampled misses and hard errors. Compare automatic samples with explicit frame checks, including a frame between samples |
| S01–S11 | Read WAV headers and samples independently. Sum float layers in the specified order, count samples, inspect silence, parse SRT with a separate parser and compare ordered tokens with the script | Clock, exact premix, PCM format, allowed spelling and line coverage. Fail offset, changed word, late entry and lingering text. Decode expected lettering at active frames and neighbors. Have a reviewer judge readability |
| C10–C13 | Analytic shapes with known separation, just-inside and just-outside grip and shoe tolerances, transformed floor, degenerate mesh. Compare serial and worker results and independently import selected GLBs | Same offending frame sets and labels, expected sign and depth bounds, no missing surfaces silently accepted. Verify exclusions separately |
| B01–B08, B14, Q04 | Force write errors and worker failures. Vary completion order, buffer pressure, batch sizes and repeated input keys. Check results on native and portable paths and with cold caches | Last good bundle survives handled failure. Picture order and precision survive. A cached answer never changes correctness. Keep Q04 as a passing regression control. Mix an old hit with new items, duplicate it and exceed the unused-entry allowance |
| B09–B13 | Decode the file outside Corner. Count frames, check stream times, read actual encoder settings, measure loudness, cross-correlate PCM and decoded AAC. Freeze a moving shot, repeat a frame at a cut, add a small unexpected mark | [Media limits](behavior.md#time-and-media-profile). Verify each third has signal, measure actual lag and correlation. No unexplained picture flags. Check the intentional hold as a negative control |
| V01–V11 | Change exactly one dependency at a time and compare normal, full, development and replay. Remove a required review, truncate a report and change a file during a run | Equivalent fresh and reused judgments, stale proof rejected, warnings retained. No development or replay-only certification. Gate makes no repairs |
| R01–R12 | Use fixed frame lists and a local fake listener. Reverse answer order, rename clips, repeat with byte-equivalent samples, simulate service loss and forbidden origin | Same frame indices and fields, no real sends, refusal or uncertainty preserved. Advice cannot promote a candidate |
| L02–L12 | Use real Git in disposable repositories. Inject a stop before and after each publication boundary. Retry same and different hashes, conflict a tag, remove a durable file, overlap two releases | Exactly one matching delivery commit and tag per successful episode, no changed master, preserved index and foreign material. Ambiguity stops recovery. Compare with [recovery tests](../../tools/corner/release/tests/test_recovery.py) |
| R13–R16 | Snapshot the action catalogue as JSON and text, query a stowed prop alone and with an actor, inspect a take with and without measurements | Validate field names, shapes, defaults, coordinates, filtering and units. Test readers that expect the earlier positional arrays explicitly |
| L13–L15 | Use an isolated Git fixture with original, mapped, missing and incorrect commits. Alter a source blob while leaving movie and approval intact | Original approval and manifest agree before lookup. Verify the resolved commit, exact content and size independently. Never update a historical record to force a pass |
| W01–W07 | Temporary trees, SQLite fixtures and offline geometry samples. Interrupt an operation and change a survivor or tracked file | Verified restore or explicit refusal, bounded history results and stable diagnostics. Never experiment on actual discard or session data |

### Cross-checks that deserve separate readers

1. **CLI compatibility.** Capture exit, final token, JSON fields, artifacts and filesystem changes. For ordinary commands inspect `ok`, `result`, `cmd`, `episode`, `secs`, `summary`, `artifacts`, `errors`, `next` and `log`. Normalize paths, runtime, PIDs and timestamps only. Check the release subprocess separately. Its command name and status vocabulary differ. A zero exit on a wait may mean the job continues. Record `progress` and verify completion independently. Use the same fixture for preview and execution with no intervening writer.
2. **Schemas.** Before adopting new schemas, collect valid v1 examples from the template, synthetic tests and read-only releases. Specify types, units, required fields, unknown version handling and permitted extensions for scene, take decisions, receipts, evidence and delivery. Validate shape independently of readers. Use cross-record predicates for path, hash, order and timing relationships. Do not infer a single schema from a legacy movie.
3. **Freshness.** At fixed inputs compare results with a cold run. Mutate a chosen take, hook-declared asset, shader, new media file, font, tool, GPU identity, review output, sidecar and candidate in turn. Record which check must rerun or refuse. Verify preflight is still run, approval never reused across hashes, and a corrupt cache causes recomputation or explicit failure. Test deletion, replacement and interruption during publication. Keep hashes of mandatory inputs and final proof separate from cache entries.
4. **Independent media checks.** `evidence --check-audio` evaluates recorded measurements. Re-measure from decoded samples for a new implementation. Inspect presentation timestamps and metadata placement separately from the frame count. A perceptual image comparison cannot replace delivery byte equality. In the same environment require exact repeat seeks. Across hardware report per-frame maximum, mean, p99, changed regions and temporal difference, with approved comparisons at normal speed. Current screening uses mean absolute RGB difference below 5 plus local checks on selected frames. That threshold alone is insufficient to establish an unchanged look.
5. **Recovery drill.** Assemble a read-only inventory of separate backup, current delivery, archived manifest, original and resolved Git IDs, source files and saved input blobs. Restore only to a private directory. Verify each file hash, report missing classes separately and record whether that source checkout can actually run. Leave historical materials untouched.

## Reference set

| Reference | Stable fact or use | Limitation |
|---|---|---|
| [Part 18 style manifest](../reference/manifest.json) | Master fingerprint, 1672 frames and three intervals `call [112,216)`, `across [410,491)`, `ride [1351,1430)` with image and sound identities. Compare faces, action and glass in motion | Approved style anchor. The old reference command refuses. A new renderer still needs owner review |
| [Part 23](../films/part23.checks.json) | 1800 frames and −13.8 LUFS. Useful inclusive upper boundaries | Its record names an older commit ID, see [commits.json](../history/commits.json) |
| [Part 25](../films/part25.checks.json) | Valid delivery and archive. Its record names an older commit ID | Recovery control for a rewritten Git history. Without [commits.json](../history/commits.json) its archive check refuses |
| [Parts 26](../films/part26.checks.json), [27](../films/part27.checks.json) and [28](../films/part28.checks.json) | Verified movies and local durable archives. Exercise vehicle motion, detailed contacts and a crowded table. Part 28 has a declared `evidence` hold over `[409,471)` and four lines crossing cuts | Records describe specific releases. Their hashes identify those masters only |
| [Cue overlays for Parts 25–28](../../test/virtual_crew/README.md) | Partial reuse, a custom drive, a phone, a passing dish and joint timing. Compare the originals and variants separately | Rehearsal only. The study reports full runs for 26–28. Both versions of 25 encounter newer checks on the push-up shoes and extras' clothing. That issue is independent of the verified archive |
| [Synthetic release fixture](../../tools/corner/release/tests/test_release.py) | Known bytes, committed source, controllable failures and private locks | Doubles stand in for media checks. This proves release behavior only |

## Performance and agent work

Performance budgets beyond existing configured limits are **proposals**. Get agreement on the target workload and acceptable variance before setting a blocking threshold. The [production audit](../benchmarks/AUDIT-26-28.md) reports candidate medians of 268 seconds alone and 588 seconds under three concurrent builds. Its Part 27 subtitle change took 295 seconds of successful build time including 241 seconds in verification and 39 seconds in the picture pipeline. These historical observations motivate measuring stages separately. The [later replay report](../benchmarks/EFFICIENCY-26-28.md) attributes gains mainly to checking poses and the rendered result. Establish a new baseline at the revision under evaluation.

* Use the [existing benchmark practice](../benchmarks/BENCHMARKS.md) with a stable host, CPU and GPU settings, resolution, sampling, encoder, inputs and tool versions. Separate cold and warm conditions. Record thermal and background activity. Alternate orders A/B and B/A, warm up first and collect at least five paired observations per condition as an initial design. Report median, range and paired differences. Repeat when the gain is within run-to-run noise.
* Workloads should include cold preparation, early cut, full candidate, unchanged repeat, one caption edit, one take edit, a single-shot geometry edit and interrupted review. Start with one film, then measure concurrent independent films separately if safe. Capture time to first useful preview and to verified result, frame throughput, peak memory, disk growth, rechecked steps, cache hits and correctness deltas. A faster launch with slower completion is visible in this protocol.
* The opt-in [production cycle](../../tools/corner/tests/production_cycle.py) copies an archived film into a private repository, uses its recorded sound module with the current engine and transcriber, and checks repeat reuse including timestamps and hashes of movie, sidecar and proof. Use `--current-sound` to exercise changes in today’s `sound.py` after checking the historical inputs. The default still restores the original module and adds only the three definitions that ask today’s speech model. It needs local assets and source history. Run only as a deliberate render rehearsal with those resources available. With `--with test/virtual_crew/part28` on a Part 28 rehearsal it overlays just the changed study files on the private copy. These runs have no release authority. They test today's pipeline. A byte-identical historical rebuild requires a separate comparison.
* For agent usability, give the same brief, baseline and time allowance to independent sessions. Ask for one actor's change of gaze, a prop handoff, a reveal and a surprise revision. Use the [filmmaking audit's experiment](../benchmarks/FILMMAKING-AUDIT-19-28.md#7-a-controlled-test-of-directing-effort) to compare the earlier hooks, equivalent guidance and current cues. Hold the build and polling tools fixed. Measure elapsed active time, calls, context consumed, unneeded polls, changed files, new tests, number of rebuilds, false assurances and retained creative variations. Inspect a blind playback and document uncertainty. The [configured targets](../../tools/corner/corner.toml) are goals. Measure performance separately to establish whether they were met.

**Decision rule.** Require no newly accepted unsafe examples, no loss of an approved capability and no unexplained adverse change in the chosen quality comparisons. A speed claim additionally needs a repeatable gain on the agreed workload without displacing unacceptable cost to another stage. If readers disagree, retain both results, explain which authority settles the case and leave it open until reviewed.
