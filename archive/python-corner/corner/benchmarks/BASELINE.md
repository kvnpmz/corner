# Part 15 · Open Channel

This is a record of Part 15, which was the style reference until [Part 18](../films/part18.md) was approved as [`style-1`](../MAINTENANCE.md#the-look). What it did well is still worth studying: the painted surfaces, readable silhouettes, warm key light, cool shadows and moving performances. Use [the live engine](../engine/) with the [character look](../../../../archive/corner/part15/part15/characters/episode.glsl) as a reference. Preserve the [V4 control](../../../../test/afterrain/v4/) and [Part 15 cast](../../../../archive/corner/part15/media/cast_part15/).

Run `corner ratchet 15` from `/workspace/archive/python-corner/corner` to compare the released film’s SHA-256 with the [Part 15 benchmark](part15.json). For the original evidence, see the [measurements](../../../../archive/corner/part15/out/part15/candidate/checks.json), [render settings](../../../../archive/corner/part15/out/part15/render.json), [approval](../../../../archive/corner/part15/out/part15/release/approval.json) and [release state](../../../../archive/corner/part15/out/part15/release/state.json). The approved SHA-256 for Part 15 is

```
bf6ab1b6c06f0b6b7c09b78140a9354c640e18fefff93791f06a28f8ce270e94
```

| Area | Measured on Part 15 | How to use it |
|---|---|---|
| Edit | 58 s, 1,740 frames, 35 shots, 20 lines | Context for pace. Choose timing from the performance. |
| Look | 720 × 1280 at 30 fps, 4× MSAA, internal width 720, four map taps, fast preset | Retain sampling quality. Inspect texture motion on pans and contact shadows on hands. |
| Motion | Zero exposure flags, unexpected duplicates, near freezes, large changes or still non-cut frames | Inspect each flagged frame against the board. Cuts and intentional holds need context. |
| Sound | −15.3 LUFS, −2.0 dBTP, max absolute delay 0 samples, minimum correlation 0.999792 over three windows | Keep dialogue clear. Louder does not score higher. |
| [Captions](../../../../archive/corner/part15/out/part15/verification/channel/captions.json) | 20 cues, largest boundary error 16 samples | Check every cue against trimmed speech and the separate subtitle file. |
| [Posed cast](../../../../archive/corner/part15/out/part15/verification/channel/cast.json) | M 7,962 triangles, G 8,642, O 9,298. No flagged joins, duplicate or degenerate faces. | The guide aims for roughly 7,500 per character. Review dressed meshes, silhouettes and seams at delivery size. |
| Reproducibility | 218.23 s recorded for the isolated rebuild. Approved and rebuilt hashes agree. Delivery listed 1,962 files. | Historical wall time only. Use a matched workload on the same machine for speed claims. |

## Where Part 15 leaves room

The [review notes](../../../../archive/corner/part15/out/part15/verification/review-notes.txt) describe incomplete finger contact coverage, simplified background acting and a line missed by continuous transcription. There was no speaker monitoring. Treat each as a question to test on the next story. The hash check identifies the released film. It cannot assess acting, hear dialogue, verify every delivery file or certify the encoder's CRF.

See [matched comparisons](BENCHMARKS.md) for the actual frame ranges and review procedure.
