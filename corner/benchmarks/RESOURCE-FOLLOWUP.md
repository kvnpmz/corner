# Resource coordination after Parts 37–41

26 December 2026 · [Benchmark guide](BENCHMARKS.md) · [How to count production time](../AUDITING.md)

**Check the mastered mix early and share duplicate answers within each recognition batch. Keep the existing worker policy and unlimited local recognition by default.** Four mesh workers helped simultaneous surveys but cost time alone. One local recognition slot eliminated model overlap but made the median pair finish later.

All media and inputs were copied into private storage with disposable outputs, caches and locks. No takes were generated, no advisory listening was requested and no film was delivered. The host exposed 12 processors, affinity and effective CPU set 0–11, and cgroup v2 `cpu.max` of `800000 100000` (eight CPUs). Host load varied. The figures below describe these workloads only.

## Check the audio before drawing

First, independently encode each copied PCM master alone with the movie settings (AAC-LC, stereo, 48 kHz, 256k, exact frame duration). Compare it with the matching retained movie using FFmpeg EBU R128 on the decoded track and the union of the sample intervals in that copy of `performance.json`. Check padding before taking the exact film length for separation. **All eight pairs had identical decoded float samples over the film and identical measurements.** Then run the blocking probe twice per input. The first call measures the added work on a cache miss. The repeat includes hashing and applying the limit again.

| Part and copy | LUFS | dBTP | Speech lead, dB | Required, dB | Probe | First / repeat, s |
|---|---:|---:|---:|---:|---|---:|
| 39 draft 1798242870982063079 | −14.3 | −0.7 | 7.949 | >10 | Peak and separation failed | 2.139 / .033 |
| 39 draft 1798243334413962934 | −15.0 | −3.1 | 8.229 | >10 | Separation failed | 2.073 / .029 |
| 41 draft 1798245224304310278 | −14.8 | −2.0 | 2.544 | >10 | Separation failed | 2.186 / .036 |
| 37 released | −15.4 | −1.9 | 11.131 | >10 | Pass | 2.653 / .053 |
| 38 released | −14.2 | −1.7 | 11.844 | >10 | Pass | 3.197 / .046 |
| 39 released | −15.1 | −3.4 | 10.878 | >10 | Pass | 2.641 / .043 |
| 40 released | −15.5 | −2.3 | 10.780 | >10 | Pass | 2.693 / .043 |
| 41 released | −14.8 | −2.0 | 2.703 | >−3 | Pass | 3.001 / .044 |

The draft numbers identify `night-previous-*` directories under the respective discarded workprints. Each used its own original limit. Only the released Part 41 used −3. Its additional stem checks remain in the mastering path. Median incremental cost was **2.65 s cold and 0.043 s warm** across eight mixes. A measurement can never prove a movie passed. The probe makes no speech requests and final checks still use the movie.

## Mesh work under load

Repeat the Part 33 sample from `6a46e31` with frames [190, 270), cached cast, `play.data()` and `production.survey`. For the mixed run, follow each survey with `movie.encode` using the real subtitles, silent audio, a 360-wide draft and a 720-wide four-sample full encode. Start `corner direct 33 rehearse 200 --json` one second into the pair. Only the survey worker count varied. Both encodes retained three production workers and three readbacks. All surveys had the same ordered findings and warnings after excluding elapsed time and worker count.

Elapsed seconds run from launching each command to observing its exit, sampled about every 40 ms. A pair ends with the slower command. Short jobs ran directly in the private episode wrapper with no outer admission queue. Rehearsal time starts at its own request. Each row gives observations in order within an arm. The five pairs alternated control first, experiment first, control first, experiment first, control first. One- and two-worker reference runs came first.

| Work | Workers | Seconds per run | Median |
|---|---:|---|---:|
| Solo survey | 6 | 2.688, 3.826, 5.125, 4.437, 4.665 | 4.437 |
| Solo survey | 4 | 4.373, 4.333, 5.693, 5.057, 4.951 | 4.951 |
| Two surveys | 6 each | 6.722, 6.651, 6.668, 6.821, 6.853 | 6.722 |
| Two surveys | 4 each | 6.286, 6.285, 6.311, 6.295, 6.372 | 6.295 |
| Draft and full with direction | 6 each | 12.365, 12.944, 12.460, 12.941, 13.092 | 12.941 |
| Draft and full with direction | 4 each | 11.904, 12.196, 12.978, 13.195, 12.632 | 12.632 |
| Rehearsal during that pair | 6 each | 8.417, 9.214, 8.123, 8.858, 9.011 | 8.858 |
| Rehearsal during that pair | 4 each | 7.519, 7.421, 7.691, 7.295, 7.526 | 7.519 |

With one and two workers the solo trials took 5.567 and 3.561 s, the concurrent pairs 10.527 and 7.846 s (one observation each). Part of the initial solo series overlapped the independent audio comparison. A second solo run using the implemented policy took 9.268 s on first use with six workers. Subsequent warm observations were 4.623, 4.647, 4.391, 4.606 s with six and 5.117, 4.946, 5.087, 5.087, 4.639 s with four. A later unpaired six-worker run took 2.706 s. This variation makes small differences hard to interpret.

Paired survey throughput at the medians rose from 17.9 to 19.1 surveys/min, and mixed throughput from 9.3 to 9.5 short encodes/min. Cgroup `cpu.stat` deltas include other work on the machine. Throttled seconds can accumulate across processors. Each column gives its own median, except the sampled peak live thread counts for the whole group of commands. FFmpeg alone reached 64 threads per process.

| Work | Workers | CPU seconds | Throttled periods / periods | Throttled seconds | Peak threads |
|---|---:|---:|---:|---:|---:|
| Solo | 6 | 22.12 | 0 / 44 | 0 | 10 |
| Solo | 4 | 21.01 | 0 / 50 | 0 | 8 |
| Two surveys | 6 | 43.33 | 43 / 68 | 13.73 | 20 |
| Two surveys | 4 | 36.21 | 36 / 63 | 1.45 | 16 |
| Mixed | 6 | 83.06 | 74 / 129 | 18.54 | 153 |
| Mixed | 4 | 71.73 | 50 / 127 | 6.16 | 148 |

## Local speech recognition

Use two simultaneous wrapper processes with different existing Part 33 recordings. One runs trimmed-sample alignment and independent WAV transcription, the other the soundtrack cache and transcriber. In each process repeat two clips once, deliberately stressing duplicates. Each pair made 12 cold input requests across three batches, sent six distinct inputs to the models and started two private servers. After forcing the cold lookup with `CORNER_FRESH`, the warm soundtrack lookup returned four answers with zero misses in 0.9–1.3 ms. Output digests were stable for both workloads. The private server used up to 28–30 threads per run with `-workers 1`.

Use the same alternating order as above with admission disabled as control. Pair time includes startup and waits. Occupancy sums admitted batch executions. Overlap is their measured intersection. The nested wait is already inside elapsed time. All times are seconds.

| Measure | Unlimited, five runs | One slot, five runs |
|---|---|---|
| Pair elapsed | 11.072, 11.337, 11.152, 11.368, 12.404 | 11.833, 13.500, 11.933, 11.606, 17.901 |
| Audition process | 11.072, 11.337, 11.152, 11.368, 12.404 | 6.931, 13.500, 7.526, 11.606, 10.477 |
| Soundtrack process | 7.404, 7.943, 7.795, 7.820, 8.854 | 11.833, 6.401, 11.933, 5.450, 17.901 |
| Occupancy | 15.898, 16.237, 16.282, 16.369, 18.472 | 10.887, 12.159, 10.868, 10.194, 16.107 |
| Overlap | 6.463, 6.795, 6.898, 6.622, 7.417 | 0, 0, 0, 0, 0 |
| Nested waits | 0, 0, 0, 0, 0 | 6.048, 5.516, 6.764, 4.514, 8.799 |
| Cgroup CPU | 62.90, 63.12, 64.14, 66.30, 74.68 | 58.30, 63.88, 54.05, 49.34, 94.48 |
| Throttled seconds | 19.59, 19.50, 19.64, 21.93, 23.18 | 15.64, 16.93, 12.39, 11.30, 22.84 |

Median pair time rose from **11.337 to 11.933 s** (10.6 to 10.1 processes/min). Median summed occupancy fell from 16.282 to 10.887 s, overlap from 6.795 to 0 s, and the one-slot median wait was 6.048 s. Synthetic tests also ran during the last pair. Keep that observation in the comparison. Five pairs cannot establish tail latency.

### What sharing duplicate answers saved

In a separate five-pair comparison, run the audition workload alone with unlimited admission. In the control, send every position to both models. In the experiment, send each distinct input once per model. Keep the same hashing, server and answer handling. Every run used one server and produced the same digest of all four ordered transcripts and four sets of word starts.

| Inputs sent | Launch to result, seconds | Median | Median time inside both calls | Median cgroup CPU seconds |
|---|---|---:|---:|---:|
| All eight | 9.531, 8.577, 8.778, 9.507, 9.193 | 9.193 | 8.226 | 43.45 |
| Four distinct | 6.564, 6.559, 6.712, 6.459, 7.271 | 6.564 | 5.728 | 24.48 |

Another test process was finishing during the first pair and documentation checks began near the end. The retained banks have 291 alternatives and 279 distinct within-film clip hashes. Those records cannot establish how many duplicates were pending together. The measured saving applies to the deliberately repeated workload.

## Rehearsal and rollout

One full private rehearsal with `venv/bin/python -B tools/corner/tests/production_cycle.py 33 --current-sound` exercised today’s sound module. Prepare, workprint, candidate, repeat preparation with candidate and verify took 10.68, 207.90, 92.68, 15.38 and 7.91 s respectively under variable load. The workprint passed all six checks and the candidate all twelve. The workprint requested 22 first-pass transcriptions and two padded retries. The candidate reused the answers for matching decoded inputs. Repeat verification passed all eleven checks, reusing nine. Movie, SHA sidecar and proof kept both their bytes and timestamps. This checks compatibility and reuse. It supplies no before/after production speed estimate.

Keep one voice job, two render jobs and the existing deadlines. For an experiment set `sizing = "quota"` or `transcribe_slots = 1` under `[limits]` in the [shared configuration](../../tools/corner/corner.toml). Restore `sizing = "current"`, `mesh_workers = 0`, `cpu_threads = 0` and `transcribe_slots = 0` for the defaults. The separate audition recognizers, advisory seats, rendering pipeline and exact-SHA approval remain in place.

The historical audit still gives **59.4 then 63.7 minutes** mean active round-one time to first review. Parts 37–40 alone averaged 51.1 minutes and Part 41 took 113.88. The three failed sound drafts used 13.9 minutes of execution. Recovering 3–5 active minutes per similar batch remains a hypothesis. Queues, parallel work and agent waiting overlap. When the films exist, run `corner metrics --audit 42-46 --against 37-41`. Report the complete cohort first, then compare matched workloads including agent mix, shots, dialogue, duration and revisions.
