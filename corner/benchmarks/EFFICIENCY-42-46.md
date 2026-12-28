# Earlier warnings and shorter rebuilds for Parts 42–46

Measured 27 December 2026 in private copies, starting with `5d82e7b` and each film's original sound module. See the [plan](PLAN-42-46.md). No film was in production. This measures time inside builds. Only the next production audit can measure the effect on the 64.9 minutes from kickoff to first review.

## Warnings before drawing

The tests replayed the saved sources and matched every compiled output against the original hashes. I ran motion separately even after a mouth failure, so that one fault could not hide another.

| Part | Saved version | Finding |
|---|---|---|
| 40 | `b0c8433` | `medal` had **one frame** in `introduce`. The count alone was enough to fail. |
| 45 | `6d83c33`, `8470f9c`, `c45e5c1` | `bill` had **seven frames** in `collect` each time. The actual first workprint command stopped after 5.3 s during its first check. |
| 45 | `8470f9c` | `payment` jumped at 1525–1526. The changed-shot scan found it in 41.5 s. |
| 46 | `fde4387` | The earlier workprint also had a one-frame appearance for `volunteer` in `regular`. |
| 46 | `56572cc` | `sisters` jumped at 905–907. The changed-shot scan found it in 21.6 s. |
| 45 and 46 | `2f209b4`, `9215866` | Both passed, including a scan of every shot. |
| 42–46 | All five releases | No warnings from either test. All 122 line counts matched the archived measurements. All 164 shots passed. |

On the five releases, comparing shot inputs took 0.05–0.29 s. Counting up to eight clear frames per visible line took 0.72–2.99 s after loading. Scanning **every** shot took 29–47 s per release. A first workprint scans none. Shared staging changes can require all shots. Each camera edit below selected one shot. The scans took 5.3 and 13.3 s alone, then 6.6 and 7.9 s inside the commands. Both finished during direction verification. The decoded check still measures every sample and keeps its jaw, pixel, hidden-shot, subtitle and custom rules.

Fresh workprint times swung from 173.0 to 294.2 s for 43 and 369.7 to 445.1 s for 44 with different competing jobs. I started two Part 28 rehearsals together to get a closer comparison. The six checks took **102.06 → 102.02 s**, including a 0.27 s mouth count inside the first check. The whole workprint took 193.52 → 199.24 s and the candidate 150.62 → 151.03 s. One pair cannot establish zero overhead.

Both Part 28 candidates matched (`83ee9d8467c0…`). Repeating the build untouched left the movie, sidecar and verification record unchanged on both engines. The original release (`496bf7011d3b…`) used an older engine.

**Part 28's workprint varied on a fresh draw.** The paired workprints had identical compiled scene files and all 2,451 audio packets matched, but 79 of 1,568 video packets differed. Two further fresh draws on the unmodified engine differed from each other (`61cef0dd5489…` and `657f15ef8236…`), as did two on the revised engine (`dfdc973b9b11…` and `99a3ddbf1a6e…`). I compared raw RGB before encoding at frames 67–104 and 562–639. Repeat draws on the original engine differed in 29 channel values across 17 frames, and repeats on the revised engine in 48 across 26 frames. Every difference was one level out of 255. The variation predates this change.

## Rebuilds

I started 43 then 44 at each step, keeping the preceding edit. Both began with a checked workprint. I widened the lens by one degree in `lock` and `watch` respectively, changed a period to an exclamation mark in `linda` and `escaped`, then lowered the room sound by 1 dB. I timed `prepare --candidate`, including preparation, drawing and review, from Corner's job and verification records. Rechecking take choices for the caption was separate. Each pair below is one run with each engine.

### Seconds before → after

| Check or stage, seconds | 43 shot | 44 shot | 43 text | 44 text | 43 mix | 44 mix |
|---|---:|---:|---:|---:|---:|---:|
| Direction ready | 2.6 → 3.4 | 3.2 → 6.3 | 4.6 → 3.1 | 3.5 → 3.2 | 3.5 → 8.9 | 2.2 → 3.5 |
| Recompile and compare | 3.4 → 5.9 | 4.2 → 7.0 | 5.7 → 4.5 | 5.6 → 4.5 | 5.0 → 10.4 | 3.1 → 4.9 |
| Video, normal | 20.1 → 15.5 | 33.1 → 7.8 | 29.8 → 15.6 | 78.5 → 8.8 | 20.6 → 13.9 | 28.4 → 8.6 |
| Video, deep | 35.6 → 24.0 | 154.8 → 11.8 | 42.5 → 15.2 | 98.8 → 10.0 | 37.0 → 11.0 | 63.4 → 8.4 |
| Clearance, story, captions and stems | 29.3 → 38.7 | 44.1 → 36.5 | 27.7 → 8.2 | 58.2 → 6.3 | 56.0 → 4.8 | 27.4 → 5.3 |
| Models and eyes | 19.2 → 31.7 | 29.6 → 19.1 | 17.5 → 42.5 | 52.4 → 19.4 | 61.0 → 3.0 | 15.8 → 2.6 |
| **Before drawing, with overhead** | 113.4 → 123.5 | 273.6 → 91.9 | 133.0 → 94.7 | 304.2 → 57.4 | 190.2 → 58.9 | 142.8 → 37.1 |
| Draw or copy, and encode | 57.3 → 61.0 | 73.5 → 51.5 | 56.4 → 63.9 | 91.7 → 47.7 | 98.8 → 2.7 | 42.1 → 2.2 |
| Direction ready again | 5.3 → 2.7 | 5.3 → 3.1 | 2.6 → 4.1 | 5.4 → 2.7 | 3.3 → 2.9 | 2.1 → 2.8 |
| Bind candidate | 5.6 → 3.2 | 4.3 → 3.9 | 3.1 → 5.9 | 2.9 → 3.0 | 6.1 → 3.1 | 2.3 → 2.3 |
| Decode picture and sound | 16.2 → 11.1 | 10.0 → 9.8 | 12.7 → 18.7 | 8.6 → 9.3 | 9.8 → 9.4 | 7.6 → 7.6 |
| Delivery settings | 0.4 → 0.3 | 0.3 → 0.3 | 0.2 → 0.5 | 0.3 → 0.3 | 0.3 → 0.2 | 0.2 → 0.2 |
| Screening and dialogue | 50.2 → 48.8 | 52.2 → 64.3 | 41.1 → 44.0 | 76.9 → 37.3 | 83.4 → 103.7 | 66.1 → 85.4 |
| Sidecar | 4.8 → 4.3 | 7.2 → 5.0 | 5.9 → 4.5 | 11.2 → 4.1 | 4.3 → 5.2 | 4.1 → 3.1 |
| Preflight | 0.9 → 0.8 | 0.8 → 0.7 | 0.8 → 0.8 | 1.5 → 0.7 | 0.7 → 0.9 | 0.6 → 0.5 |
| **Review, with overhead** | 91.5 → 76.2 | 87.6 → 92.7 | 79.8 → 94.8 | 125.2 → 82.5 | 117.5 → 135.3 | 94.0 → 110.3 |
| **Whole command** | 278.4 → 280.3 | 454.3 → 285.8 | 293.2 → 304.9 | 561.9 → 236.0 | 429.8 → 230.4 | 295.7 → 217.6 |

**Four commands finished sooner.** For 43, the camera edit took 1.9 s longer and the caption edit 11.7 s longer. The latter saved 38.3 s before drawing, but preparation, drawing and review cost more. The six command times added up to 2,313.3 s before and 1,554.9 s after. This sum includes overlapping jobs. Machine load differed, including other tests on this machine. It cannot predict time in the production queue.

I compared the MP4 files byte for byte. Both workprints matched, as did all six candidates. In shot, text, mix order the SHA-256 prefixes are `9f4ccffdf8db`, `f89d0d7abebf`, `122238549404` for 43 and `b1235a5bd218`, `79cf8ecc90c1`, `dc406ab6896e` for 44.

The camera edit changed only `cameras.json` among the compiled files. The caption changed one event's text and the SRT. The mix changed no compiled file. Before this change both video probes repeated every timing trial. The deep check tried 174 retimings in 43 and 195 in 44. Clearance alone took 23.9 and 51.4 s on the caption edits. Each film's `craft.py` reads actual words and face coverage depends on the lettering. Those checks have to follow the text. Both video probes also test the current PCM samples.

### Which failure to check first

I replayed the three failed drafts with the original compiled outputs. Running the failing stage alone after preparation found the two intersections in Part 42 at 1375 and 1417 (`195b079`) in 34.9 s, and the missing actor D (`3f8297f`) in 10.5 s. The original logs put 139.5 and 185.7 s of video probes ahead of those errors. I moved clearance and models ahead of both probes on the ordinary six-check plan. The actual workprint commands now stopped at **98.5 and 79.8 s**, against 215 and 249 s in the audit. Both stopped before the first video probe.

I also tried drawing Part 43 (`c5d7969`) before the probes. The draft failed at 282–284 after 32.3 s including decoding. That would have helped once. It would also have drawn two doomed drafts of Part 42. I kept drawing behind verification. The original Part 43 normal probe already warned about frame 282, and a warning alone cannot reject a movie.

### What can carry forward

Only a previous complete scene pass with intact evidence can supply results. A saved counterexample, changed timing or changed camera move still gets new trials. Custom check plans stay on the full path.

* **One shot.** A static lens change left the hypothetical edits unchanged. I kept their results. The real scene probes, meshes, shooting positions and decoded frames still run. I left general per-shot reuse out. A move can refer to a line in another shot and custom staging can use the whole cut. Only the early motion scan runs by changed shot.
* **Caption.** Keep clearance and the checked poses. Check current script, stem and subtitle rules, eye samples, faces and subtitle masks. Render with the new lettering.
* **Mix.** When the picture inputs, captions, engine, preset and prior movie match, copy the checked video packets and encode the new audio. Run the complete movie review. A new performance, animation or changed shared dependency can require a redraw.

Across the test runs, 213 Corner tests and 33 shared video tests passed. All 206 scenarios parsed, expanding to 329 examples, and all 373 named test references resolved. Five films per batch and the two drawing slots are unchanged.
