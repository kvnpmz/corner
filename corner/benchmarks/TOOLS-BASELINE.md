# Corner tooling baseline, 23 December 2026

This is a measurement record. The [filmmaking guide](../FILMMAKING.md) and [CLI reference](../../tools/corner/README.md) cover production.

## Comparable production records

Run these from `corner/` with the workspace venv on PATH.

    corner metrics --episodes 20-25 --json
    corner metrics --discover 26

Check discovery candidates against kickoff text, timestamps and the release turn before adding them to [sessions.toml](../../tools/corner/metrics/sessions.toml). Include each production backend ID once in `codex.prod` or `claude.prod`, even when `goose.prod` has only one entry. A replay may mention several films. Timing matches can be ambiguous during concurrent work. Keep planning and unrelated helper sessions separate. Use `--write` for an intentional snapshot. The normal report leaves the measurement ledger alone.

| Part | Model | Calls | Input M | Cached M | Active min | Read calls¹ | Read text bytes¹ | Compactions |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 20 | GPT-6.3 Astra | 522 | 74.79 | 73.76 | 177.7 | 240 | 1,146,883 | 3 |
| 21 | GPT-6.3 Astra | 384 | 57.49 | 56.77 | 100.8 | 182 | 928,799 | 2 |
| 22 | GPT-6.3 Astra | 285 | 36.90 | 36.53 | 81.8 | 111 | 542,528 | 1 |
| 23 | GPT-6.3 Astra | 416 | 54.45 | 53.65 | 153.2 | 179 | 877,708 | 2 |
| 24 | GPT-6.3 Astra | 527 | 72.13 | 71.20 | 178.0 | 194 | 1,012,681 | 3 |
| 25 | Claude Opus 5.5 | 701 | 147.28 | 145.10 | 251.0 | 459 | 1,269,170 | 3 |

¹ A read includes structured read tools and shell cells matching common read commands. A single cell can return logs, listings and source together. Inline Python and some compound commands can be missed. This deliberately broad measure differs from the audits' manually classified calls (358 for Part 25). `read_input_M` counts the complete input of subsequent model calls, including cached context. It cannot measure the incremental cost of those reads. Poll estimates cover Codex only. A missing measurement is shown as a dash.

* Codex uses rollout usage records and completed or aborted turns with `duration_ms`. Part 20 spans two threads. Their wall clock sums to 531.7 minutes including suspension, while the backend reports 177.7. The old single-thread mapping could also omit release.
* Claude uses main transcript assistant message IDs, the last usage per ID and distinct tool blocks. Input includes new, cache-read and cache-created tokens. Thinking is already inside output. Part 25 had 727 tools, 147,283,697 input (145,104,884 cache reads and 2,177,389 cache writes) and 823,496 output (523,713 thinking) across two backends. Goose supplies human messages and the separate short-gap `busy_h` measure only. Parts 5–12 retain their older workspace-wide comparison windows.
* Active minutes include tool execution within turns and exclude time between owner requests. Claude has no equivalent suspend-safe duration here. The parser joins a matching background task notification within 15 minutes. An interrupted Claude turn counts through its last observed activity and remains marked partial. A long command can look like sleep. For wall-clock timing, investigate `review_gaps` (at least 15 minutes inside a turn) and `incomplete` before using a result. Unknown gaps remain included. Enter confirmed intervals as UTC pairs in `sleep` under `[episodes.PN]`. Only the overlap with wall-clock turns is removed. Never subtract from backend durations.
* Part 25's rehearsal call spans the known overnight suspension. Its surrounding records bound 21:52:53.823 UTC on Dec 22 to 02:09:06.507 UTC on Dec 23. Removing 256.2 minutes gives 251.0 minutes including the short final exchange. The audit estimates 251.2. The bounds can include seconds of actual work.

## Reading and recovery

The 12,288-byte guide budget raises a fitness warning. Six releases had accumulated 8,437 bytes of continuity in an 18,962-byte guide. Retaining the latest handoff, linking earlier stories, moving rig detail into Directing and leaving enforced checks, evidence and promotion rules with their owners reduced the guide to 7,746 bytes. That saves 11,216 bytes per full read. Part 25 ran a full `cat FILMMAKING.md` in each backend. Its actual historical guide differed. The earlier map optimizations and these changes postdate these productions.

Counting Directing as well, the pair fell from 30,008 bytes at `2bf5162` to 20,006 bytes. For a lookup of the new pause measurement, `corner inspect engine/soundstage.py --outline` plus `--symbol internal_quiet_ms` returned 830 bytes including CLI messages. The complete file was 9,984 bytes. The map includes dynamic dependencies and caller lookup. `python3 -B repo_map.py N` prints only to stdout, so two editors can each locate their own hooks. Bare invocation still publishes the newest fork atomically.

In Part 25 the replacement Claude transcript started with the original kickoff, the new note and turn context, about 1,000 characters, with no preceding assistant transcript. Goose still had the conversation. In-session compactions carried summaries. These observations establish what reached these transcripts, without attributing the restart to a specific cause. `corner status N --resume` recovers the slot state, paths and recent notes without depending on either form of replay. Check the current owner message separately.

For later comparisons record the engine revision, model, number of backend sessions, compactions, shot count, render load, owner revisions and confirmed suspensions. Compare read volume, repeated guide reads, active minutes and speech corrections on comparable films with the same parser. One pre-change Opus film cannot establish a model effect. There is no post-change production sample yet.

## Dialogue evidence

`engine/soundstage.py` calls `sound.hear` and the local `tools/parakeet/hear` (v0.12.0, TDT 0.6B v3 int8). It transcribes the decoded mix and isolated lines. `inspect` lists line IDs with a normalized transcript mismatch or take correlation below 0.90. A retry with 200 ms of silence on both sides records another transcript without clearing the flag. Processing a voice can lower correlation. The audio level, synchronization and opening checks address separate questions.

The Parts 22–25 records give 2, 7, 3 and 5 marked IDs respectively. The audit associated three with later complaints. Two match directly, `what` and `budget` in Part 24. Part 22's archived `SCRIPT.md` (lines 57 and 65) separates `meat` (“Meatball?”) from the criticized `daddy` take. The pause in the latter fell from about 510 to 70 ms in the auditions. Part 25's singing complaint also escaped the list. Review notes relied on transcripts and measurements and treated some warnings as monitoring limits. Silence from the owner cannot establish that the remaining lines sounded right.

* `corner review N --speech` adds long internal pauses (350 ms or more between active blocks in the decoded mix) and produces a listening page with line and context WAVs. Deliberate rests can appear and music can mask pauses. Use `--line ID` for unflagged speech or song. The report needs the new sample bounds and matching movie hash. No warning alone rejects a take.
* The archived `encore/before` and `diction/before` reports for Part 24 predate the new fields. In temporary fixtures the regression test supplied them from each cut's own `performance.json`. All three line WAVs (`card`, `what`, `budget`) matched the corresponding decoded 48 kHz stereo samples byte for byte.
* The old trim already padded the first and last 10 ms blocks above 3.6% of peak RMS by 20 and 40 ms. The new search preserves nearby pairs above 0.5%, with a further 10 ms margin. Using Part 24's archived night options, `budget-1` starts 60 ms earlier, `card-1` starts 60 ms earlier and ends 100 ms later, and `what-6` ends 210 ms later. Isolated Parakeet output for `card` changed from “Under my dream” to “Under my drink”. Both versions of `budget` and `what` transcribed correctly in isolation. Historical repairs also changed gain. Check timing, noise and delivery again after trimming. Rebuild historical cuts with their recorded engine.
* An independent local faster-whisper small.en run (CPU int8, beam 3, 16 kHz mono) returned identical words before and after each of the Part 24 “She's” and Part 25 “Happy birthday” fixes. The earlier encodes start with hashes `c0e3df` and `fc8de3`, with line bounds from `bc73ae1` and `90a060d`. Matching words do not establish consonant quality, prosody, emphasis, naturalness or pitch.

### Can the agent hear the clip?

Run `python3 -B ../tools/corner/tests/probe_acp_audio.py` after adapter updates. The probe uses disposable homes, dummy credentials and a loopback provider. It sends a 400 ms, 770 Hz PCM WAV as an ACP audio block. Both Codex ACP 2.14.1 (Astra selected) and Claude Agent ACP 0.115.1 advertised image and embedded context, then returned JSON-RPC −32602 rejecting audio before model inference. A Part 23 Codex rollout also recorded an omitted audio tool result. The Claude rejection precedes model selection for this test.

These routes cannot demonstrate native listening. The underlying models' ability remains untested. No production audio was sent to an external evaluator. A future route should first pass randomized blind controls with identical text and metadata, such as ranking tone pitches and distinguishing versions of the same words with different stress, before relying on it for dialogue. Until then, a listener is needed for subjective judgments. ASR and signal measurements can narrow the list.

## Motion and workspace safety

The repeated one-off helpers extracted native frames, assembled numbered sheets, previewed a short beat or rendered a few poses before mixing. The CLI now supports each from the selected slot. Sparse rehearsal needs compiled staging. Custom camera experiments still belong to the episode. Existing job waits and reattachment cover long builds. No polling layer was added.

For Part 25 compare `versions/user-notes-shake-song.mp4` in the archive with the released film at the same first three shot boundaries, frames 0, 198, 246 and 405. Peak 95th-percentile reversal counts per half second fell from **11, 10, 12** to **1, 0, 4**. The advisory highlights six or more reversals at 30 fps. This example informed the threshold. Optical flow can include camera movement and intentional motion, and small details may be missed. This measures a screen region, with no automatic creative decision.

At 02:35:58.840 UTC on Dec 23 the Part 25 Bash record for rerunning prep and the workprint contains the following **unsafe historical excerpt**.

    … | tail -2 && rm -f /dev/null 2>/dev/null; mv …

The shell opened the error redirection before executing the explicit unlink. Pipeline success could come from `tail`. The transcript does not explain why the operand was added. The prep program did not delete the device. Recreating it with `mknod` failed under the container's existing permissions. A regular file can retain discarded data.

Use shell redirection alone or `subprocess.DEVNULL`. `corner doctor` checks the character device and major/minor 1,3 before its probes. This detects damage after the fact. Stop affected work and restore the container from the host if damaged. An optional shell-tool safeguard could reject destructive device operands while permitting redirection. No privilege, resource limit or host configuration change is required by these tools.
