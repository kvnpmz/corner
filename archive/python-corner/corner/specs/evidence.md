# Review evidence · 24 December 2026

## Baseline and limits

This update covers the five commits from `a9694ca` (exclusive) through `0657520b3acc53dd29b61adb4d5eca018424eaf8` (inclusive). The starting checkout was clean, with 1,411 tracked paths and no production under `corner/episodes`. The review follows the [original scope](workspace.md) and focuses on the 61 paths in that diff.

| Commit | Material reviewed |
|---|---|
| `8765547` | Scene and word resolution, poses, contacts, gaze, directing commands, guide, [four study overlays](../../test/virtual_crew/README.md) and tests |
| `1fc1186` | Measurement retention, shared brief replacement checks, brief history wording and corrected verification flags |
| `d340791` | Source ID translation, durable checks, rehearsal, guides and prior updates to this specification |
| `01dcf73` | Tracked production and filmmaking audits. Both describe earlier workloads |
| `0657520` | Comment-linter exclusions, including the study overlays. No change to film execution |

A read-only fingerprint covers 178 Corner implementation, template and configuration files including the new source map. It excludes tests, installed dependencies, Git modes, local media, overlays and unrelated tooling.

```sh
git ls-files -co --exclude-standard -z -- corner/engine corner/kit/glb.py tools/corner/cornerctl tools/corner/templates tools/corner/release/cornerrelease tools/video_check.py tools/corner/corner.toml corner/history/commits.json | LC_ALL=C sort -z | xargs -0 sha256sum | sha256sum
```

Observed `dc3e9d135a9ff5b82081743d2847978eefd093effb5f2f2c24af300ec9ac99ed`.

Product intent still comes from the [contract](../CONTRACT.md), [planning rules](../PLAN_NEXT.md), [directing guide](../DIRECTING.md) and owner decisions. The [maintenance guide](../MAINTENANCE.md) distinguishes private study work from delivery. No production, archive or released record was changed. No GPU film rebuild, real voice generation or remote listening, independent backup restore, creative assessment or benchmark replay was performed in this update.


## Checks run

The workspace Python reported 3.14.10. The following are results for this session. The test counts are separate from scenario counts. Fixture tests include temporary projects, injected failures, subprocesses, test doubles and synthetic media. Listener tests use a [fake local service](../../tools/corner/tests/fixtures/fake_codex.py) even when printing the transmission notice.

| Suite | Observed outcome | Interpretation |
|---|---|---|
| [Corner](../../tools/corner/tests/) | 467 passed, 448.150 s | Single discovery including resume, cue, CLI, measurement, planning and historical source tests |
| [Release](../../tools/corner/release/tests/) | 41 passed, 127.050 s | Disposable Git and synthetic candidates, including interruption and concurrency |
| [Scene checker](../../tools/test_video_check.py) and [constraints](../../tools/test_video_constraints.py) | 33 passed, 57.070 s | Includes generated cases, cache and replay, clock and hook tests |
| Workspace file and link tools | 191 passed, 1 skipped out of 192 | This temporary filesystem could not share blocks. I confirmed the real-kernel refusal passed and the sharing case skipped |
| Recall and monitor | 15 and 30 passed | The monitor emitted resource warnings for unclosed SQLite connections and a file. This run does not establish a production leak |
| Lock-in transactions and Sculta checker | 13 and 18 passed | Historical migration safety fixtures and offline model checker tests |
| Shared `corner lint --strict` | Exit 0 | Guides and map passed. Episode checks were pending without a live film |

**808 passed and one skipped across 809 distinct test cases.** The counts include each discovered test once. The focused filesystem diagnostic and read-only probes below add no cases to this total. One Corner process ran alongside the other suites in sequence. These times describe the run on a shared host. Do not use them as performance comparisons.

All 50 added test methods are linked from the features. There are 42 in [test_crew](../../tools/corner/tests/test_crew.py), two in [test_direct](../../tools/corner/tests/test_direct.py), two in [test_movie](../../tools/corner/tests/test_movie.py), one in [test_planning](../../tools/corner/tests/test_planning.py) and three in [test_sources](../../tools/corner/tests/test_sources.py). The existing resume case is now in the normal discovery count.

Run the following from `/workspace`. Sequential execution is sufficient. Respect [host guidance](../MAINTENANCE.md#before-you-change-anything-shared) on concurrent tests.


```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
(
  cd tools/corner
  /workspace/venv/bin/python3 -B -m unittest discover -s tests
  /workspace/venv/bin/python3 -B -m unittest discover -s release/tests
  /workspace/venv/bin/python3 -B -m unittest lockin.test_transaction
)
venv/bin/python3 -B -m unittest tools.test_video_check tools.test_video_constraints
venv/bin/python3 -B -m unittest tools.test_check_links tools.test_move tools.test_unique_files tools.test_dedupe_media tools.test_remove_duplicate_media
venv/bin/python3 -B -m unittest discover -s tools/recall
venv/bin/python3 -B -m unittest discover -s tools/session-monitor
venv/bin/python3 -B tools/sculta-check/tests/run_tests.py
(cd corner && /workspace/venv/bin/python3 -B /workspace/archive/python-corner/tools/corner/corner lint --strict)
```


## Delivered movies

I independently verified the size and SHA-256 of all 13 local movies from Parts 16–28 against their records. Part 16 has no approval commit field. The nine approval records for Parts 17–25 resolved through [commits.json](../history/commits.json). They use eight distinct source commits because Parts 20 and 21 share one. Parts 26–28 resolved directly. The following check bypasses the production lookup and proof reader. It also verifies the ten manifest hashes and all **1,201 Git-backed file entries** from those manifests. Counts are per manifest and can include the same file across films.

```sh
venv/bin/python3 -B -c '
from pathlib import Path
import hashlib, json, subprocess
rename = json.loads(Path("corner/history/commits.json").read_bytes())
for n in range(16, 29):
    stem = Path(f"corner/films/part{n}")
    record = json.loads(stem.with_suffix(".checks.json").read_bytes())
    movie = stem.with_suffix(".mp4")
    a, c = record["approval"], record["checks"]
    with movie.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    assert digest == a["candidate_sha256"] == a["approved_sha256"] == c["sha256"] == record["verified"]["master_sha256"]
    assert movie.stat().st_size == c["bytes"]
    old = a.get("commit")
    commit = rename.get(old, old)
    assert bool(commit) == (n >= 17)
    assert (commit != old) == (17 <= n <= 25)
    if commit:
        subprocess.run(["git","cat-file","-e",commit+"^{commit}"], check=True)
    print(n, "movie verified", "mapped" if commit != old else "direct" if old else "no source field")
    assert (record.get("schema") == 2) == (n >= 19)
    if record.get("schema") == 2:
        raw = Path(f"archive/corner/part{n}/checks/delivery.json").read_bytes()
        assert hashlib.sha256(raw).hexdigest() == record["manifest_sha256"]
        manifest = json.loads(raw)
        assert old == manifest["source"]
        files = [f for f in manifest["files"] if f["storage"] == "git"]
        for f in files:
            blob = subprocess.check_output(["git","show",commit+":corner/"+f["path"]])
            assert len(blob) == f["size"] and hashlib.sha256(blob).hexdigest() == f["sha256"], f["path"]
        print(n, len(files), "Git files verified")'
```

The current `evidence --check-archive` command verified 5,373 durable entries across ten archives. For Part 25 the JSON result also reported `archive_verified=true` and `source=07716730e554dca9b78847c2036d06dbc50566da`. Parts 16–18 each returned 3 because their records predate durable manifests. Historical source availability and schema support are separate results.

| Part | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Durable entries verified by CLI | 565 | 603 | 387 | 451 | 678 | 1072 | 524 | 350 | 443 | 300 |
| Git entries checked independently | 117 | 128 | 116 | 109 | 111 | 109 | 148 | 125 | 126 | 112 |

The [maintenance account](../MAINTENANCE.md#rebuilding-an-old-film) reports byte-identical historical renders for 19–25. It discusses a checker incompatibility and encoder thread counts. Those results are historical evidence. Verifying source bytes here did not rerun those renders or establish a new release pass.


For [Part 28](../films/part28.checks.json), FFprobe independently counted 1568 H.264 High pictures at 720 × 1280, yuv420p, BT.709 and 30/1 fps. It found 48 kHz AAC-LC stereo. Video duration was 52.266667 seconds, audio 52.266000. The master was 18,500,276 bytes with SHA-256 `496bf7011d3b9e49381d01bcbb852babef18c4d11d09f419945fef9667444a21`. The record reports 27 shots, 16 spoken lines, 2,508,800 mix samples per channel, −14.9 LUFS, −3.7 dBTP and zero measured delay in all three windows. I read the mix measurements from the record. I did not repeat the listening or loudness test.

```sh
ffprobe -v error -count_frames -show_entries stream=codec_name,profile,width,height,pix_fmt,color_space,r_frame_rate,sample_rate,channels,duration,nb_read_frames -of compact corner/films/part28.mp4
(
  cd corner
  for n in 19 20 21 22 23 24 25 26 27 28
  do
    /workspace/venv/bin/python3 -B /workspace/archive/python-corner/tools/corner/corner evidence "$n" --check-archive
  done
  /workspace/venv/bin/python3 -B /workspace/archive/python-corner/tools/corner/corner evidence 25 --check-archive --json
  for n in 16 17 18
  do
    if /workspace/venv/bin/python3 -B /workspace/archive/python-corner/tools/corner/corner evidence "$n" --check-archive
    then
      exit 1
    else
      test "$?" = 3 || exit 1
    fi
  done
)
```

## Cue probes

**Study overlays.** I read the four [rehearsal scenes](../../test/virtual_crew/README.md) with the archived performance events. All 219 actions resolved, including 67 with `until`. The check compared durations, re-read shot and cue anchors, checked `until` separately and round-tripped the board and beats through JSON. It uses today's resolver and local voice files where an unmeasured word requires one. It does not load the full staging, validate the drawn poses or render a movie.

| Overlay | Frames | Actions | With `until` | Example |
|---|---:|---:|---:|---|
| [25](../../test/virtual_crew/part25/cues.json) | 1530 | 8 | 3 | A walk carrying a cake in a partly rewritten scene |
| [26](../../test/virtual_crew/part26/cues.json) | 1533 | 67 | 26 | Cases, hinges, bend and a handoff to Python for driving |
| [27](../../test/virtual_crew/part27/cues.json) | 1584 | 50 | 15 | Named moments and a pocketed phone |
| [28](../../test/virtual_crew/part28/cues.json) | 1568 | 94 | 23 | A dish, forks, moving gaze and repeated words |

```sh
(
  cd corner
  PYTHONPATH=engine /workspace/venv/bin/python3 -B -c '
from pathlib import Path
from types import SimpleNamespace
import json, directions, scene_checks
for n in range(25, 29):
    folder = Path(f"../../corner/part{n}")
    data = directions.read(f"../test/virtual_crew/part{n}/cues.json")
    events = directions.read(folder / "performance.json")
    plan = directions.resolve(data, events)
    board, beats, _ = plan
    actions = directions.action_rows(data["actions"])
    scene_checks.Timeline.anchors(SimpleNamespace(scene=data, actions=actions), events, plan)
    assert board["frames"] == directions.read(folder / "shots.json")["frames"]
    assert [board, beats] == json.loads(json.dumps([board, beats]))
    assert len(beats) == len(actions)
    for row in actions:
        if "until" in row:
            assert beats[row["id"]]["until"] == directions.at(row["until"], board, beats, events)
    print(n, board["frames"], len(beats), sum("until" in b for b in beats.values()))'
)
```

**Stabilization checks.** The [D7–D11 results](findings.md#stabilization) have focused regressions. Run these from the workspace root without a render. They cover both film edges, starting poses, relative and placed words, the machine catalogue and coverage wording.

```sh
PYTHONPATH=tools/corner/tests venv/bin/python3 -B -m unittest \
  test_crew.Scenes.test_cue_edges_agree_in_the_graph_hooks_and_saved_edit \
  test_crew.Scenes.test_a_cue_can_still_determine_the_film_end \
  test_crew.Walks.test_place_needs_an_initial_pose_and_a_heading \
  test_crew.Commands.test_word_inspection_and_cues_share_the_sample_clock \
  test_direct.DirectCLI.test_take_shows_current_picks_before_compile \
  test_crew.Commands.test_action_catalogue_json_names_fields_and_choices \
  test_packet.PageTests
```

**Original counterexamples at `0657520`.** The following historical probe stops at the missing starting position on the corrected engine. The placement rows were `[0,0,0]` without an initial position and `[1,−0.75,1]` with one. The clipped look gave a nod at 28 with 30 expected. The control at 15 agreed at 41. The last two lines compare the former inspection fallback and placed-word calculation on the same synthetic signal. They gave `[0,8,17,26,34,43,51]` and `[0,8,17,25,34,42,51]`.

```sh
PYTHONPATH=tools/corner/tests venv/bin/python3 -B -c '
from test_crew import Film, scene, STANDING, directions, words, np
from scene_checks import Timeline
from types import SimpleNamespace
import subtitles
for actors in ({"M": {}}, STANDING):
    film = Film(scene(actors, [["seat","M","place",50,{"sit":[1,-0.75,0]}]], end=1500))
    print("placement", actors, [float(film.column("M", k)[60]) for k in ("x","z","seat")])
for t in (2, 15):
    s = scene(STANDING, [["face","M","look",t,{"to":[1,1,2]}],["yes","M","nod","cue.face.start+30"]], end=1500)
    plan = directions.resolve(s, [])
    print("look", t, "start", plan[1]["face"]["start"], "nod", plan[1]["yes"]["peak"])
    try:
        Timeline.anchors(SimpleNamespace(scene=s,actions=directions.action_rows(s["actions"])), [], plan)
    except ValueError as err:
        print(err)
x = np.random.default_rng(1).normal(0, 0.1, 96000).astype("f")
text = "Well, that is all that I did."
print("inspection", [round(t*30) for t,_ in subtitles.starts(x, text.split())])
print("word cues", [words.frame(dict(text=text, id="all", start=0, end=60, path="clip"), w, lambda _:x) for w in words.names(text)])
'
```

I also checked a 40-frame walk anchored at 60 with both departure and arrival semantics (A16), inspected `direct actions --json` (R16) and repeated the in-memory draft checks for D4. D10 compares that JSON with the former command implementation. D11 follows from the sampling rules in source and tests.

## Specification integrity

The [original scene comparison](verification.md#a-small-independent-oracle) passed two timing examples and rejected six single changes for the expected reasons. The [word cue comparison](verification.md#word-and-moment-timing) passed both sample placements including seven beat projections each. After stabilization the 13 features have **172 scenarios and outlines, 290 expanded cases and 298 distinct named test references**. Classification counts are 129 tested, 28 observed, 9 policy, 2 inferred and 4 proposed.


Run this syntax and reference check from the root with uv and the `a9694ca` Git history. The final comparison is specific to this review range. It needs the Gherkin parser, installed in an isolated tool environment. It parses and expands examples, checks IDs, evidence classifications and named test methods, and runs the existing Markdown link checker. Each reference links to a test. Executing individual Gherkin steps would require additional bindings.

```sh
uv run --no-project --with gherkin-official==43.1.2 --python /workspace/venv/bin/python3 python -B -c '
import ast, re, subprocess
from collections import Counter
from pathlib import Path
from gherkin.parser import Parser
from gherkin.pickles.compiler import Compiler
folders = ["", "corner/tests", "corner/release/tests", "corner/lockin", "recall", "session-monitor", "sculta-check/tests", "showrunner/tests"]
tests = set()
for folder in folders:
    for path in (Path("tools")/folder).glob("test_*.py"):
        for item in ast.walk(ast.parse(path.read_bytes())):
            if isinstance(item, ast.FunctionDef):
                tests.add(path.stem + "." + item.name)
seen, counts, refs, total = set(), Counter(), set(), 0
for path in sorted(Path("corner/specs/features").glob("*.feature")):
    data = path.read_text()
    doc = Parser().parse(data)
    doc["uri"] = str(path)
    cases = Compiler().compile(doc)
    total += len(cases)
    for case in cases:
        assert not any(re.search(r"<[A-Za-z]+>", s["text"]) for s in case["steps"]), case
    for child in doc["feature"]["children"]:
        s = child["scenario"]
        tags = [t["name"] for t in s["tags"]]
        key, = [t for t in tags if re.fullmatch("@[A-Z][0-9]{2}", t)]
        assert key not in seen, key
        seen.add(key)
        status, = [t for t in tags if t in ("@tested","@observed","@policy","@inferred","@proposed")]
        counts[status] += 1
        if status == "@tested":
            assert data.splitlines()[s["location"]["line"]-3].strip().startswith("# test_"), key
    refs.update(re.findall(r"# (test_\w+\.test_\w+)", data))
assert not refs - tests, refs - tests
def methods(source):
    return {node.name for node in ast.walk(ast.parse(source))
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")}
added = set()
for path in Path("tools/corner/tests").glob("test_*.py"):
    old = subprocess.run(["git", "show", "a9694ca:" + str(path)], capture_output=True)
    if old.returncode:
        assert path.stem in ("test_crew", "test_sources"), old.stderr
    added.update(path.stem + "." + name for name in methods(path.read_bytes()) - methods(old.stdout))
assert not added - refs, added - refs
print(len(added), "new test methods referenced since a9694ca")
print(len(seen), "scenarios", total, "examples", len(refs), "test references", counts)'
venv/bin/python3 -B tools/check_links.py corner/specs
```

## Performance evidence still to reproduce

The [production audit](../benchmarks/AUDIT-26-28.md) and [filmmaking audit](../benchmarks/FILMMAKING-AUDIT-19-28.md) are tracked as of `01dcf73`. They document earlier polling, manual staging and verification costs. The [efficiency report](../benchmarks/EFFICIENCY-26-28.md) reports paired Part 28 replay times of 207 to 144 seconds for one shot change and 222 to 148 seconds for an added line, with matching encoded bytes. Its estimates of agent savings and the [cue study's](../../test/virtual_crew/README.md) code counts have different baselines. Neither establishes today's elapsed time, agent effort or perceived quality. See [benchmark guidance](../benchmarks/BENCHMARKS.md) and the [comparison plan](verification.md#performance-and-agent-work).
