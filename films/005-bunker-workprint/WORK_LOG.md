# WORK LOG — 005-bunker-workprint

All commands run in `/workspace/films/005-bunker-workprint` unless shown otherwise. Times are wall-clock.
raea: `/workspace/tools/raea-dist/raea/bin/raea` (0.1.14). ffmpeg/ffprobe system build. Work started 09:38.

## Source and audio

| # | command | exit | time |
|---|---------|------|------|
| 1 | `raea voice say "<line 1..6>" -o frames/audio/raw_N.wav` (six, no `--voice`, no `--pause`) | 0 | 2-3 s each |
| 2 | line 2 measured 5.44 s > 5.0 s → shortened only that line ("A firing slit lets you see out, shoot out, expose almost nothing."), regenerated | 0 | 1.8 s |
| 3 | `raea voice hear frames/audio/raw_N.wav` ×6 | 0 | ASR matches all six lines (`logs/asr_*.json`) |
| 4 | `raea make sao "light wind over dry open ground, distant" --seconds 8` | 0 | 90.5 s |
| 5 | `raea make sao "a single rifle shot inside a concrete bunker, sharp crack with a short echo" --seconds 3` | 0 | 40.1 s |
| 6 | ffmpeg mix: six voices at 0.25/5.25/10.25/15.25/20.25/25.25 s, wind −21.4 dB, shot at 23.000 s, `loudnorm I=-14 TP=-1.5 LRA=11` | 0 | 4 s |

`frames/audio/master.wav`: 30.000 s, 48 kHz stereo, measured −13.8 LUFS integrated.

## Picture

| # | command | exit | time |
|---|---------|------|------|
| 7 | `raea render edit.tsx --at 20,180 -o stills/proof/` (the two permitted proof stills) | 0 | 5 s |
| 8 | geometry/camera/light rewritten from what the proofs showed (slit ⇒ letterbox niche, dark rifle, brighter interior) | — | — |
| 9 | `raea render edit.tsx --scale 0.5 --fps 30 -o workprint/frames/` (900 frames, 360×640) | 0 | 5 m 33 s |
| 10 | `ffmpeg … -i workprint/frames/frame-%05d.png … crf 23 … workprint/video.mp4` + mux `master.wav` | 0 | 12 s |
| 11 | `cp workprint/workprint.mp4 workprint/workprint_v1.mp4` (baseline kept) | 0 | — |
| 12 | frames decoded from v1 → `workprint/contact_sheet_v1.png`; inspected 20 frames | 0 | 20 s |
| 13 | one read-only QA sub-agent (`20261204_94`) on v1 → `workprint/qa_report.md` | — | ~6 min |
| 14 | top three QA fixes applied (camera 300–520, brow/sill/splay + dark rifle, beat-5 drift + larger flash) | — | — |
| 15 | `raea render edit.tsx --scale 0.5 --fps 30 -o workprint/frames/` (v2) | 0 | 7 m 10 s |
| 16 | `ffmpeg … workprint/video_v2.mp4` + mux → `workprint/workprint_v2.mp4` (900 frames, 30.000 s) | 0 | 12 s |
| 17 | frames decoded from v2 → `workprint/contact_sheet.png`; inspected 120/315/420/470/530/600/690/750/885 | 0 | 25 s |
| 18 | 10-frame probe `raea render edit.tsx --at 0..9 -o frames/probe/` | 0 | 36.4 s (incl. 20 s startup) |
| 19 | chunk 0: `--at 0..149` → `frames/final/` | 0 | 95.8 s |
| 20 | chunks 150–299 & 300–449, two processes in parallel | 0 | ~80 s |
| 21 | chunks 450–599 & 600–749, two processes in parallel | 0 | ~80 s |
| 22 | chunk 750–899 | 0 | 74.1 s |
| 23 | assemble 900 frames, `x264 -preset medium -crf 18 -pix_fmt yuv420p`, mux AAC 192 kbps 48 kHz stereo → `final.mp4` | 0 | 55 s |

Projection from chunk 0: (95.8 − 20) × 6 ≈ 455 s ≤ 600 s budget. Every chunk: `0 errors`.

## Checks

| # | command | exit | result |
|---|---------|------|--------|
| 24 | `raea render edit.tsx --at 15,165,315,465,615,885 -o stills/` | 0 | six 720×1280 stills |
| 25 | `python scripts/still_gates.py` | 0 | 15/15 gates pass → `stills/gates.json` |
| 26 | `ffprobe -count_frames final.mp4` | 0 | 720×1280, 30 fps, 900 frames, 30.000 s, H.264 yuv420p + AAC 48 kHz stereo |

Gate values: min mean luma 0.244 (≥0.18); min background luma 0.270 (≥0.12); min std 0.052;
camera clearance 0.452 m (≥0.40, nearest `wall-right-front` at frame 848); `cameraPath.check()` empty;
muzzle vs flash max error 0.00000 m; soldier root 0.78 m, 0.36 m behind the inner face; feet at 0.72 of frame
height at 750/800/885 (≤0.86); built slit 3.93:1, projected 2.33:1 at frame 15 and 2.11:1 at 165 (≥2.0);
B1 label ink 2.6 %, B6 title ink 1.4 % above threshold band.

## Workprint v2 vs master

`workprint_v2.mp4` (10:30) carries fixes 1 and 2 (camera 300–520, brow/sill and splay, dark rifle). Fix 3's beat-5
weight shift and the enlarged flash were written at 10:33, after that encode, so they are in `final.mp4` only; the
workprint still shows the smaller flash. Stated rather than implied.

## Known limitations

- The 300–395 s transit still crosses ~95 frames of wall and door jamb before the room opens at ~420; the v2
  camera fixed the worst of it (frame 360 and the 480–516 soldier clip are gone) but not all of it.
- The soldier's rig is low-poly; the left arm reads stiff against the body from the final angle.
