# Part 16 improvement queue

The order below reflects gaps in the [Part 15 review](../out/part15/verification/review-notes.txt). Choose the first item that applies to the script. These are testable proposals. No Part 16 result has been measured.

| Priority | Change to try | Evidence needed to keep it |
|---|---|---|
| 1 · Hand contact | Measure one visible touch through approach, hold and release. Use clearance for a near miss. | [Twelve control frames](../experiments/part16/hand-contact/STUDY.md), a failing offset pose, and passing live measurements over the full hold. Check an unaffected gesture. |
| 2 · Dialogue clarity | Test the quietest important line in the full mix. Part 15's faucet line was missed in one continuous transcription. | Compare the same line with and without competing effects, then listen to the whole scene. Preserve timing, opening silence outside the voice, loudness, peak and sync. Disclose monitoring limits. |
| 3 · Acting and geometry | Review a visible background reaction and the heaviest dressed figure. Simplify hidden geometry before compromising a silhouette. | Record triangles, joints and duplicates. Compare the same moving camera, gaze and expression against the unchanged character. Reject new seams or loss of clarity. |
| 4 · Speed | Time a repeated shot only if a real bottleneck appears. | Match the [performance controls](../benchmarks/BENCHMARKS.md). Report spread, image drift and playback. Reject texture stepping or weakened contact shadows. |

## Close a study

Keep a short entry in the active review notes with the hypothesis, controlled inputs, before and after hashes, shot and frame numbers, metric, human judgment, trade-off and decision. Link a failing test and its fix for a reusable improvement. Keep the evidence even for an inconclusive result. At handoff, add durable lessons to [DECISIONS.md](../history/DECISIONS.md) and carry forward only unresolved questions.
