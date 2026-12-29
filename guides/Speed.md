# Timing House Rules

The two studios took turns on the same laptop. A pair is Corner followed by GIA. Each round starts from a separate copy of each prepared film, with no preview sheet, early cut, review movie or checked result. I used the same 31 selected recordings, line clock, word clock and 1,791 frames. Preparation finished before timing. I timed from asking the command to getting its answer, in seconds. No chat started.

| Job | Corner · three runs | GIA · three runs | Corner median | GIA median | Time saved |
|---|---|---|---:|---:|---:|
| Five frames | 7.26 / 7.29 / 6.04 | 5.41 / 5.09 / 5.29 | 7.26 | 5.29 | 27.1% |
| Early cut | 110.85 / 112.55 / 111.92 | 64.68 / 65.81 / 63.84 | 111.92 | 64.68 | 42.2% |
| Review movie | 113.12 / 110.77 / 109.21 | 80.53 / 80.38 / 78.48 | 110.77 | 80.38 | 27.4% |
| Full checks | 127.61 / 128.53 / 125.65 | 74.12 / 73.21 / 72.44 | 127.61 | 73.21 | 42.6% |

Each pair finished before the next one began. The quick look was `direct 56 rehearse 0,39,ride`. Both picked frames 0, 39, 1724, 1757 and 1790. The sheet was new each time. All three 724 × 854 preview sheets matched pixel for pixel after decoding. I also viewed the pair. The next command was `build 56 workprint` at 360 × 640. Then `prepare 56 --candidate` drew and checked the full 720 × 1280 movie after the early cut. Finally `verify 56 --full` checked that movie again, with no reused steps. Do not add this last number to the normal cost of a review.

The scripts checked that both movie passes used three readbacks, native geometry, native colour conversion, a separate encoder thread and exactly two geometry workers. The timing copy of each studio required two workers so the original process pool, rendering process and encoder could share the laptop within the four-process limit. The installed studios normally use three. Both timing projects used two workers for checking geometry and one reader for independent video checks. On the private Corner copy I let Blender finish before encoding eye samples. Both used the same installed Blender binary and isolated caches. These timings apply to this configuration. One short smoke test ran during the first old review. No other films were in production.

I stopped the setup trials when an extra preflight check in the private copy still expected three workers, then refreshed preparation after changing it to require exactly two. On the next run the waiting terminal disappeared during a review and I rejoined it. I left those runs out. The table uses only the three complete rounds after that. The Corner movies have the exact bytes of the release. GIA’s match its checked remake.

## Where the time went

The renderer records its own time, including getting pictures to the encoder. It runs inside the commands above.

| Run | Corner drawing | GIA drawing | GIA listening |
|---|---|---|---|
| Early cut | 24.26 / 24.01 / 23.95 | 11.43 / 11.16 / 11.19 | 14.32 / 14.60 / 14.23 |
| Review movie | 52.36 / 51.86 / 50.39 | 41.21 / 41.10 / 40.15 | 0.00 / 0.00 / 0.00 |

These are the times reported by each of the eleven full checks. Every step ran in each round. Separate medians need not add to the median elapsed time, which includes the command and the wait for the job.

| Step | Corner median | GIA median |
|---|---:|---:|
| direction-ready | 2.22 | 0.30 |
| review-direction-verify | 2.77 | 1.17 |
| review-direction-candidate | 2.42 | 0.43 |
| video-normal | 9.84 | 6.67 |
| video-deep | 12.90 | 4.58 |
| engine-check | 11.85 | 13.07 |
| review-delivery-encode | 0.22 | 0.04 |
| review-production-gates | 27.09 | 5.29 |
| review-production-models | 25.04 | 12.47 |
| review-production-screen | 26.28 | 26.45 |
| preflight | 0.49 | 0.28 |

The checks on the production rules and the import into Blender saved the most time. Two steps took a little longer in GIA, the engine check and screening the encoded film. The checks test different things. I kept all eleven.

## Using the normal settings

The following is one pass with three drawing workers in GIA during the final command checks. I did these films one after another, checking for other productions before drawing. These costs depend on which saved files are still current. The verification column is the usual follow-up and includes reused checks. The full independent check in the paired experiment used none. These four times are wall times, including waiting for each command to finish.

| Film | Prepare | Early cut | Review after early cut | Verify again |
|---|---:|---:|---:|---:|
| 56 · House Rules | 8.52 | 49.59 | 79.16 | 3.17 |
| 31 · Scheduling Conflicts | 6.44 | 48.73 | 66.61 | 3.16 |
| 47 · Wrong Bank | 7.78 | 49.28 | 65.45 | 3.01 |
| 53 · In Your Area | 8.85 | 51.53 | 67.93 | 3.17 |

## What the listener changes

I used the 37 distinct saved answers from Corner only where the decoded waveforms matched byte for byte. The old listener stayed off. The matching and the rest of the old checks still ran. GIA actually asked Nano about the soundtrack, individual lines and any retries. Across the three rounds both the early cut and the full checks had a median of 33 fresh requests. The review reused answers for identical audio. The quick look did no listening. The full checks ran all eleven steps and asked Nano afresh. Those recognition intervals took 7.98 / 8.11 / 8.08 seconds, a median of 8.08 seconds.

**None of the measured time saving depends on letting the old listener run slowly.** Only GIA paid for fresh recognition in this test. In the early cut its median listening time was 14.32 seconds. Subtracting the logged recognition intervals leaves a median 50.35 seconds for the rest of that early cut. This subtraction is an estimate, since the two jobs can share other resources.

On the original successful Part 56 early cut the recorded listening calls took 79.19 seconds, including retries. That was 38 fresh requests. The historical listening time was 64.87 seconds longer. The number of retries, machine load and cache state varied. The historical final review took 510.73 seconds including 64.88 seconds for fresh speech recognition on some clips and 92.91 seconds drawing. Use those historical figures only for scale.

For twenty takes including starts, the earlier listening study recorded 54.4 seconds elapsed for the old method and 10.0 seconds for Nano using graphics. The owner’s processor measurements in TASK.md for that workload are roughly 320 and 10 seconds respectively. Processor seconds add up work on all cores. In GIA, fresh processes with the graphics driver already warm took 4.69, 5.19 and 4.87 seconds for twenty takes, including 2.80, 3.24 and 3.03 processor seconds. The initial calibration was 11.35 seconds elapsed, 9.34 processor seconds.

I also rendered 204 review-size frames while asking Nano about twenty takes. Drawing alone took 2.75, 4.97 and 4.41 seconds. Drawing beside the listener took 4.94, 5.42 and 5.45 seconds. The median drawing time rose by 23%. Concurrent listening took a median 7.76 seconds and about 4.97 processor seconds. The pictures and answers stayed the same. Run the two jobs apart when the graphics chip is busy.

## Repeating the comparison

The local fixtures live under `.golden/Speed`, with the prepared projects, per-command JSON and timings in `.work/Speed`. The comparison versions of GIA and Corner stay there. Read `.golden/Speed/old.py` and `new.py` for the isolated copies and the exact two-worker settings. `command.py` checks the laptop before each run. `pairs.py` alternates jobs and saves each completed project before restoring the two starting copies. The file `.work/Speed/times.jsonl` retains the complete successful timings, including the setup calls. For this table I used `python3 -B .golden/Speed/report.py` and only the labels `measured2` through `measured4`. The speaker and drawing tests have their own inputs in `.golden/Listener`.
