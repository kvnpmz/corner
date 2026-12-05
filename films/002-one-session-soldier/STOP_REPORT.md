# STOP_REPORT.md — explicit failed checklist items (no stop invoked)

This file records checklist items that did **not** meet the frozen SPEC. Under the user's explicit override,
the stills approval stop was skipped and the run continued to final delivery. No missing capability, no >600 s
render projection and no real blocker was found, so this is evidence, not an instruction to stop.

| Item | Evidence | Status |
|---|---|---|
| Stills gate "stop for human review" | User's first message: "do NOT stop for my approval after the stills. Continue automatically to final delivery." | Overridden; `stills/REVIEW.md` records the visual look and three fixes. |
| Blue and red silhouettes >=15% of frame height in every shot | Delivered frame 885 in `frames/critic/contact_graded.png`: red hologram is outside the S6 frame. | FAILED honestly; no fourth fix after the three-fix cap. |
| No blank or frozen duplicate frames | `frames/numeric.json`: 0 black, 0 exact duplicate pairs, but 26 blank (luma std <2) and 239 near-duplicate pairs (mean abs RGB diff <0.10). `frames/raea_check.log`: warn frozen at frame 323. | FAILED honestly; thresholds were not changed. |
| Visual critic mean >=6/10 | `frames/critic/report.md`: mean 5.87, minimum axis 4.2. | FAILED honestly; verdict `did-not-meet`. |
| Audio ~30 s / -14 LUFS | `frames/ffprobe_final.json` AAC 30.000 s; `frames/raea_check.log` -13.8 LUFS, -1.5 dBTP. | PASS. |
| Duration/frames/resolution/fps/codecs | `frames/ffprobe_final.json`: 30.000000 s, 900 read frames, 720x1280, 30/1, H.264 yuv420p, AAC 48 kHz stereo. | PASS. |

No other checklist item is known to have failed. No SPEC.md, threshold, gate, renderer or profile edit was made.
