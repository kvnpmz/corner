# WORK LOG — 006 bunker fastkit

All commands run in `/workspace/films/006-bunker-fastkit` unless stated.
R = `/workspace/tools/raea-dist/raea/bin/raea`

| # | command | exit | wall time |
|---|---|---|---|
| 1 | `sha256sum -c SOURCE_HASHES.txt` | 0 (26/26 OK) | <1 s |
| 2 | `ffprobe -v error -show_entries format=duration -of csv=p=0 audio/master.wav` → `30.000000` | 0 | <1 s |
| 3 | `cat audio/asr_1..6.json audio/script.txt` (6 lines match script.txt) | 0 | <1 s |
| 4 | `$R render edit.tsx --at 20,180 -o stills/proof/` (proof 1 of 2) | 0 | 20 s |
| 5 | `$R render edit.tsx --scale 0.5 --fps 30 --frames 900 -o workprint/frames/` | 0 | 5 m 14 s |
| 6 | `ffmpeg … frame-%05d.png → workprint/video.mp4` ; mux `audio/master.wav` → `workprint/workprint_v1.mp4` ; `cp` → `workprint.mp4` | 0 | 55 s |
| 7 | `ffmpeg … tile=6x5` → `workprint/contact_sheet.png` (1 fps sample, viewed) | 0 | 3 s |
| 8 | read-only QA sub-agent (one, prompt from FAST_PATH.md) → `workprint/qa_report.md` | 0 | 12 m |
| 9 | QA fixes A/B/C (see below) | — | 4 m |
| 10 | `$R render … --scale 0.5 … -o workprint/frames_v2/` (v2, 1st attempt) | 0 | 5 m 08 s |
| 11 | encode `workprint/workprint_v2.mp4`, contact sheet, frames 30/180/440/470/500/620/692/700/890 viewed | 0 | 40 s |
| 12 | `$R render edit.tsx --fps 30 --frames 900 -o frames/final/` (master, attempt 1) | 0 | 3 m 51 s |
| 13 | master encode + mux (`-crf 18`, AAC 48 kHz) | 0 | 12 s |
| 14 | `ffprobe -count_frames … > frames/ffprobe_final.json` | 0 | 2 s |
| 15 | `python scripts/numeric_check.py` | **1** — `no_blank_frames` failed: frames 361, 365 (std 2.0/255, camera filled by flat side wall) | 14 s |
| 16 | `$R render … --at 355,361,365,410 -o stills/proof2/` (proof 2 of 2) + std measurement | 0 | 25 s |
| 17 | master re-render (attempt 2, camera key 360 changed) | 0 | 3 m 55 s |
| 18 | encode + mux + ffprobe + numeric check | 1 | 30 s |
| 19 | numeric failed again: frames 333, 336 (std 1.64/255) | — | 14 s |
| 20 | added four shallow formwork joints to the right side wall (`src/bunker.ts`), master re-render (attempt 3) | 0 | 4 m 05 s |
| 21 | numeric still marginal (std 2.14 at f336) → added camera key at 330 pulling back to the corner (`src/camera.ts`), master re-render (attempt 4) | 0 | 4 m 02 s |
| 22 | encode + mux + ffprobe + numeric | 0 | 28 s |
| 23 | `$R check final.mp4 --manifest stills/proof2/edit.render.json -o frames/check.json` | 0 — 0 errors, 0 warns (loudness −13.8 LUFS, −1.5 dBTP) | 12 s |
| 24 | workprint v2 re-render with final source (4 m 00 s), encode, contact sheet viewed | 0 | 4 m 40 s |

Timings total ≈ 52 min of machine time inside a ~72 min session; the 60 min budget was
overrun by 12 min because the `no_blank_frames` numeric gate failed twice and had to be fixed
rather than shipped (quality outranks speed; no gate was lowered).

## QA fixes applied (three)

A. Slit geometry: `src/bunker.ts` `slitInnerW 0.86 → 0.72`, `slitInnerH 0.34 → 0.16`
   (splay can no longer read as a window through the 0.55 × 0.14 m plate);
   `edit.tsx` label leaders B1 gap 46 → 12, B2 anchor y 0.97 → 0.84, gap 44 → 12.
B. Doorway transit: `src/camera.ts` keys 450/495 moved into the door mouth and their look points pushed
   deeper into the room, so the sightline passes through the opening instead of through the right wall.
C. Flash: `src/scene.tsx` flash sphere 0.085+0.13·f → 0.16+0.22·f; flash point light 620000 → 260000, range 14 → 3.5.
   (Not applied: Bloom threshold — it would change the whole image, not just the flash.)

Gate fix after the numeric failure (same fix class as QA item 2/7, "blank wall"): four 14 mm formwork joints on
the side wall the camera passes (`side-joint-v1/v2/h1/h2`), and one camera key at frame 330 that pulls back to
the building corner so frames 315–350 carry corner, ground and wall in perspective instead of one flat face.

## Snapshot hashes after the work
`sha256sum -c SOURCE_HASHES.txt` was OK (26/26) before any work. At delivery four files no longer match,
exactly the four edited for QA fixes and the blank-frame gate: `src/bunker.ts`, `src/camera.ts`,
`src/scene.tsx`, `edit.tsx`. No hash line was edited; media, audio, GLB and script files still verify.
