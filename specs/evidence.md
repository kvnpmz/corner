# Review evidence · 24 December 2026

## Baseline and limits

The review began at `8c931246aeed5b4131b54978752fd436b5287d59` with 1,352 tracked paths, no live episodes, 62 modified tracked files and 11 untracked files. Another session changed the status implementation and a test, added an efficiency report and committed the implementation as `d1a3b16de06237c09dddbe59c2204a8664e7e165` during the review. That commit is the comparison point. The tests ran on a moving working tree. I ran the new resume test separately and rechecked the guide suite after that commit.

The following read-only identifier covers 173 implementation, template and configuration files. It matched before and after `d1a3b16` was committed. It excludes tests, local media, Git modes and installed dependencies.

```sh
git ls-files -co --exclude-standard -z -- corner/engine corner/kit/glb.py tools/corner/cornerctl tools/corner/templates tools/corner/release/cornerrelease tools/video_check.py tools/corner/corner.toml | LC_ALL=C sort -z | xargs -0 sha256sum | sha256sum
```

Observed `32f980cb1b59c0f37c72a4acae5aa94a32cd384b8d22c40b2bb28b263ed5652e`.

Changes since Part 28 include production brief revision, bounded searches and scene diagnostics, more detailed resume and wait behavior, cancellation, subtitle and screening refinements, painted-map reuse and the new measurement cache. `@post28` points out selected affected scenarios. A checkout of the earlier revision lacks some features and test references.

Sources of intent were the [product README](../corner/README.md), [contract](../corner/CONTRACT.md), [planning rules](../corner/PLAN_NEXT.md), [directing guide](../corner/DIRECTING.md), [maintenance guide](../corner/MAINTENANCE.md) and command guides. I traced corresponding readers, writers and tests, inspected release cards, archived boards and manifests, and compared local movie bytes. The review did not modify or release a production, send real listening requests, run a full archived render, call real voice generation providers, evaluate creative quality or verify an independent backup.

## Checks run

The workspace Python reported 3.14.10. The following are results for this session. The test counts are separate from scenario counts. Fixture tests include temporary projects, injected failures, subprocesses, test doubles and synthetic media. Listener tests use a [fake local service](../tools/corner/tests/fixtures/fake_codex.py) even when printing the transmission notice.

| Suite | Observed outcome | Interpretation |
|---|---|---|
| [Corner](../tools/corner/tests/) | 416 passed, 993.807 s | Includes command, drift, production, engine, proof and review tests |
| Additional resume case | 1 passed separately | `test_repairs.test_resume_names_what_changed_since_the_newest_movie` appeared after discovery |
| [Release](../tools/corner/release/tests/) | 41 passed, 188.041 s | Disposable Git and synthetic candidates, including interruption and concurrency |
| [Scene checker](../tools/test_video_check.py) and [constraints](../tools/test_video_constraints.py) | 33 passed, 108.958 s | Includes generated cases, cache and replay, clock and hook tests |
| Workspace file and link tools | 191 passed, 1 skipped | The temporary filesystem did not support block sharing. The real-kernel refusal case passed |
| Recall and monitor | 15 and 30 passed | Monitor emitted resource warnings for unclosed SQLite connections and a file. This run does not establish a production leak |
| Lock-in transactions and Sculta checker | 13 and 18 passed | Historical migration safety fixtures and offline model checker tests |
| Shared `corner lint --strict` | Exit 0 | Guides and map passed. Episode-only results were pending with no live film |

Total across these distinct test cases was **758 passed, one skipped**. Times describe this run on a shared machine. They are unsuitable for performance comparisons. No claim is made that all tools or all example rows are covered.

From `/workspace`, run suites serially. The last single-case invocation need not be repeated when it is already included in discovery. Respect [host guidance](../corner/MAINTENANCE.md#before-you-change-anything-shared) on concurrent tests.

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
(
  cd tools/corner
  /workspace/venv/bin/python3 -B -m unittest discover -s tests
  /workspace/venv/bin/python3 -B -m unittest discover -s release/tests
  /workspace/venv/bin/python3 -B -m unittest lockin.test_transaction
  /workspace/venv/bin/python3 -B -m unittest discover -s tests -p test_repairs.py -k test_resume_names_what_changed_since_the_newest_movie
)
venv/bin/python3 -B -m unittest tools.test_video_check tools.test_video_constraints
venv/bin/python3 -B -m unittest tools.test_check_links tools.test_move tools.test_unique_files tools.test_dedupe_media tools.test_remove_duplicate_media
venv/bin/python3 -B -m unittest discover -s tools/recall
venv/bin/python3 -B -m unittest discover -s tools/session-monitor
venv/bin/python3 -B tools/sculta-check/tests/run_tests.py
```

## Delivered movies

Independent read-only checks found matching byte counts and hashes across **all 13** records from Parts 16–28. Part 16 has no approval commit field. The recorded commits for 17–25 did not resolve here. The recorded commits for 26–28 resolved. This script deliberately avoids the production proof reader.

```sh
venv/bin/python3 -B -c '
from pathlib import Path
import hashlib, json, subprocess
for n in range(16,29):
    stem = Path(f"corner/films/part{n}")
    record = json.loads(stem.with_suffix(".checks.json").read_bytes())
    movie = stem.with_suffix(".mp4")
    a, c = record["approval"], record["checks"]
    with movie.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    assert digest == a["candidate_sha256"] == a["approved_sha256"] == c["sha256"] == record["verified"]["master_sha256"]
    assert movie.stat().st_size == c["bytes"]
    commit = a.get("commit")
    present = bool(commit) and subprocess.run(["git","cat-file","-e",commit+"^{commit}"], capture_output=True).returncode == 0
    print(n, "movie verified", "source available" if present else "source unavailable" if commit else "no source field")'
```

The current CLI also verified the local archives of 26, 27 and 28 with 350, 443 and 300 durable entries respectively. Part 25 delivery passed but its archive check refused at the missing source blob described in [D1](findings.md#confirmed-discrepancies). Historical tags or contemporary copies should not be substituted for missing source revisions.

For [Part 28](../corner/films/part28.checks.json), FFprobe independently counted 1568 H.264 High pictures at 720 × 1280, yuv420p, BT.709 and 30/1 fps. It found 48 kHz AAC-LC stereo. Video duration was 52.266667 seconds, audio 52.266000. The master was 18,500,276 bytes with SHA-256 `496bf7011d3b9e49381d01bcbb852babef18c4d11d09f419945fef9667444a21`. The record reports 27 shots, 16 spoken lines, 2,508,800 mix samples per channel, −14.9 LUFS, −3.7 dBTP and zero measured delay in all three windows. I read the mix measurements from the record. I did not repeat the listening or loudness test.

```sh
ffprobe -v error -count_frames -show_entries stream=codec_name,profile,width,height,pix_fmt,color_space,r_frame_rate,sample_rate,channels,duration,nb_read_frames -of compact corner/films/part28.mp4
(
  cd corner
  for n in 26 27 28
  do
    /workspace/venv/bin/python3 -B /workspace/tools/corner/corner evidence "$n" --check-archive
  done
  /workspace/venv/bin/python3 -B /workspace/tools/corner/corner evidence 25 --check-delivery
  /workspace/venv/bin/python3 -B /workspace/tools/corner/corner evidence 25 --check-archive
)
```

## Specification integrity

The [small scene comparison](verification.md#a-small-independent-oracle) passed both timing examples and rejected each of six single changes for the expected reason. D2–D5 were probed separately in temporary fixtures or in memory. D6 follows from guide and source comparison.

Run this syntax and reference check from the root with uv. It needs the Gherkin parser, installed in an isolated tool environment. It parses and expands examples, checks IDs, evidence classifications and named test methods, and runs the existing Markdown link checker. Each reference links to a test. Executing individual Gherkin steps would require additional bindings.

```sh
uv run --no-project --with gherkin-official==43.1.2 --python /workspace/venv/bin/python3 python -B -c '
import ast, re
from collections import Counter
from pathlib import Path
from gherkin.parser import Parser
from gherkin.pickles.compiler import Compiler
folders = ["", "corner/tests", "corner/release/tests", "corner/lockin", "recall", "session-monitor", "sculta-check/tests"]
tests = set()
for folder in folders:
    for path in (Path("tools")/folder).glob("test_*.py"):
        for item in ast.walk(ast.parse(path.read_bytes())):
            if isinstance(item, ast.FunctionDef):
                tests.add(path.stem + "." + item.name)
seen, counts, refs, total = set(), Counter(), set(), 0
for path in sorted(Path("specs/features").glob("*.feature")):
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
print(len(seen), "scenarios", total, "examples", len(refs), "test references", counts)'
venv/bin/python3 -B tools/check_links.py specs
```

## Performance evidence still to reproduce

Two local studies, `corner/benchmarks/AUDIT-26-28.md` and `FILMMAKING-AUDIT-19-28.md`, describe frequent polling, repeated manual staging work and verification time. They were untracked at review. The [subsequent efficiency report](../corner/benchmarks/EFFICIENCY-26-28.md) reports paired Part 28 replay times of 207 to 144 seconds for one shot change and 222 to 148 seconds for an added line, with matching encoded bytes. These are reported replays. Agent savings were estimated. Neither the timings nor the estimates were independently reproduced in this exercise. See also [benchmark guidance](../corner/benchmarks/BENCHMARKS.md) and [tool measurements](../corner/benchmarks/TOOLS-BASELINE.md).
