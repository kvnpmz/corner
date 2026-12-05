# WORK_LOG.md — exact commands, exit codes, measured timings

Working directory for every command below is `/workspace/films/003-soldier-v2` unless shown otherwise.
`R=/workspace/tools/raea-dist/raea/bin/raea`, `PY=/workspace/venv/bin/python`. One Goose session, one agent, no subagents, no AgentCraft, no worktrees, no web, no new installs, no three.js/WebGL, no Cycles CPU. `SPEC.md` was read only and not edited.

## 0. Preflight and reference reads

1. `cat /workspace/films/003-soldier-v2/SPEC.md` — exit 0.
2. `cat /workspace/films/003-soldier-v2/FAST_PATH.md` — exit 0.
3. `"$R" --version | head -2` — exit 0; printed `0.1.14`.
4. `ffmpeg -version | head -2` — exit 0; printed `ffmpeg version 6.1.6`.
5. `$PY -c 'import PIL,numpy;print(PIL.__version__,numpy.__version__)'` — exit 0; `13.0.0 2.5.5`.
6. `mkdir -p media stills frames/probe frames/final src evidence scripts frames/audio` — exit 0.
7. Reference reads from v1 (read-only): `edit.tsx`, `src/scene.tsx`, `src/shots.ts`, `WORK_LOG.md`, `frames/numeric.json`, `frames/check.json`, `audio006.py`, `probe006.py` — exit 0.

## 1. Layout and assets

8. `write layout_path.svg` (one spline, six beat markers, hero path, crates, key direction, panel) — success.
9. `convert -background none layout_path.svg layout_path.png` — exit 0; `identify` reported `900x1600`.
10. `read_image layout_path.png` — success; six markers and one camera path confirmed.
11. Five FAST_PATH `cp` commands into `media/blue-soldier.glb`, `media/red-soldier.glb`, `media/bunker.glb`, `media/crate.glb`, `media/panel.glb` — exit 0 each.
12. `sha256sum media/*.glb > ASSETS.md` — exit 0; five GLB hashes recorded.
13. Targeted GLB bbox inspection with `$PY` — exit 0; soldier bbox height 1.8231 m, crate bbox about 0.88 × 0.263 × 0.67 m, panel bbox 1.46 × 1.6 × 0.21 m.
14. `write src/shots.ts`, `write src/scene.tsx`, `write edit.tsx` — success; hero set to constant 0.46 m miniature, 42° VFOV, one Catmull spline camera, no sine-based character jitter.

## 2. Six stills and three fix groups

15. `"$R" render edit.tsx --at 15,165,315,465,615,885 -o stills/ 2>&1 | tee stills/stills.log` — exit 1 in 3.326 s; six PNGs written; raea error `type-small` on panel type; exposure mean luma 0.37.
16. `convert stills/frame-*.png -tile 3x2 -geometry 640x360+4+4 stills/contact_six.png` — exit 1; ImageMagick 7 no longer accepts `-tile` on `convert`.
17. `magick stills/frame-*.png -tile 3x2 -geometry 640x360+4+4 stills/contact_six.png` — exit 1; same targeted incompatibility.
18. `magick montage stills/frame-*.png -tile 3x2 -geometry 640x360+4+4 stills/contact_six.png` — exit 0; `1944x736`.
19. `read_image stills/contact_six.png` — success; first sheet viewed.

**Fix group 1:** compacted the far-end reveal (red z=11.8, panel z=13.3), moved camera keys off the entrance jamb, enlarged panel text, retargeted the warm fill, and rewrote `layout_path.svg` to match.
20. `write layout_path.svg` then `convert -background none layout_path.svg layout_path.png` — success/exit 0; `900x1600`.
21. `read_image layout_path.png` — success; revised markers and single path confirmed.
22. `edit src/shots.ts`, `edit src/scene.tsx`, `edit edit.tsx` — success; group 1 applied.
23. `"$R" render edit.tsx --at 15,165,315,465,615,885 -o stills/ 2>&1 | tee stills/stills_fix1.log` — exit 0 in 2.890 s; exposure 0.34; 0 errors, 1 `type-time` warn.
24. `magick montage ... stills/contact_six.png` — exit 0.
25. `read_image stills/contact_six.png` — success; panel text readable, red visible in B6, B5 reveal still late.

**Fix group 2:** accelerated the B5 red resolve, moved B5/B6 camera points closer, and pulled B3/B4 camera x inward to keep adjacent beat hero-size jumps ≤3 pp.
26. `edit src/shots.ts` (four edits) — success; group 2 applied.
27. Analytic check with `$PY` — exit 0; min clearance 0.475 m, hero 9.7–15.6%, blue travel 1.861 m.
28. `"$R" render edit.tsx --at 15,165,315,465,615,885 -o stills/ 2>&1 | tee stills/stills_fix2.log` — exit 1 in 2.773 s; raea `type-small`/`type-angle` error on the distant B5 panel label.
29. `magick montage ... stills/contact_six.png` — exit 0.
30. `read_image stills/contact_six.png` — success; red now visible in B5 and B6.

**Fix group 3:** targeted `grep -R "read?:" .../text3d.tsx` — exit 0, confirming `read?: boolean`; added `read={false}` to both panel `Text3D` nodes as raea's own error advised, keeping them visually enlarged.
31. `edit src/scene.tsx` (two edits) — success; group 3 applied. Cap reached; no later visual source fix.
32. `"$R" render edit.tsx --at 15,165,315,465,615,885 -o stills/ 2>&1 | tee stills/stills_final.log` — exit 0 in 2.690 s; exposure mean luma 0.34, p01 0.18; 0 errors, 0 warns, 0 notes.
33. `magick montage ... stills/contact_six.png` — exit 0.
34. `read_image stills/contact_six.png` — success; final six stills viewed.

## 3. Still-side gates

35. `write scripts/still_gates.py` — success.
36. `$PY scripts/still_gates.py` — exit 1 twice on checker unit errors (0–1 luma compared to 0–255 thresholds); checker thresholds corrected, not the render.
37. `$PY scripts/still_gates.py > stills/gates_stdout.json` — exit 0; `stills/gates.json`: passed all gates; min luma 0.2951, min background 0.2794, hero 9.7–15.6%, 761/900 in band, max beat jump 2.88 pp, travel 1.861 m, clearance 0.475 m, red pixels B5 8211 / B6 35921, no gray occluder.

## 4. Probe and 900-frame render

38. `"$R" render edit.tsx --at 0,1,2,3,4,5,6,7,8,9 -o frames/probe/ 2>&1 | tee frames/probe.log` — exit 0 in 3.789 s; 10 PNGs; projected 900-frame time 341.1 s (≤600 s).
39. `"$R" render edit.tsx --frames 0:149 -o frames/final/` — exit 1 in 0.039 s; exact error `REFUSED  --frames takes a number`.
40. Fallback to the recorded v1 chunk pattern with exact global `--at` lists:
    - `"$R" render edit.tsx --at <0..149> -o frames/chunk_0_149/` — exit 0 in 11.581 s; 150 PNGs; normalized to `frames/final/frame_%04d.png`.
    - `"$R" render edit.tsx --at <150..299> -o frames/chunk_150_299/` — exit 0 in 12.044 s.
    - `"$R" render edit.tsx --at <300..449> -o frames/chunk_300_449/` — exit 0 in 11.447 s.
    - `"$R" render edit.tsx --at <450..599> -o frames/chunk_450_599/` — exit 0 in 10.998 s.
    - `"$R" render edit.tsx --at <600..749> -o frames/chunk_600_749/` — exit 0 in 11.052 s.
    - `"$R" render edit.tsx --at <750..899> -o frames/chunk_750_899/` — exit 0 in 11.394 s.
41. `$PY` filename normalization and count check — exit 0; 900 `frames/final/frame_0000.png` … `frame_0899.png`; `MISSING_FRAMES 0`.

## 5. Voice and mix

42. `write frames/audio/script.txt` — success. Final 84 words, counts `[16,13,15,13,13,14]`, every line 13–17 words.
43. `"$R" voice say "$line" -o frames/voice_raw_$i.wav` — run with no `--voice` and no `--pause`. Several early drafts were rejected by the in-loop duration guard; final raw durations were 4.720, 4.240, 4.560, 4.560, 4.880, 4.720 s. No line exceeded 5.0 s and no `atempo` above 1.00 was used.
44. `ffmpeg -i frames/voice_raw_$i.wav -filter:a "atempo=1.00,apad,atrim=0:5" -ar 48000 -ac 2 frames/voice_$i.wav` — exit 0 each.
45. `"$R" voice hear frames/voice_$i.wav > frames/voice_$i.asr.json` — exit 0 each; all six final transcripts exact after punctuation/case normalization.
46. `write scripts/voice_check.py`; `$PY scripts/voice_check.py` — exit 0; 84 words, average 3.035 w/s, all six ASR exact, all six raw durations under 5.0 s.
47. `ffmpeg -f concat -safe 0 -i frames/voice_list.txt -filter:a "loudnorm=I=-14:TP=-1.5:LRA=11" frames/audio/master.wav` — exit 0 but 192 kHz; rerun with `-ar 48000 -ac 2` — exit 0; 30.000000 s, 48 kHz stereo, -14.2 LUFS.

## 6. Encode, mux, verification, critic

48. `ffmpeg -framerate 30 -start_number 0 -i frames/final/frame_%04d.png -frames:v 900 -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -movflags +faststart frames/video_only.mp4` — exit 0 in 9 s.
49. `ffmpeg -i frames/video_only.mp4 -i frames/audio/master.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart final.mp4` — exit 0; 3,120,412 B.
50. `$PY` wrote `render.json` with 900 frames and six narration lines — exit 0.
51. `ffprobe -v error -count_frames ... final.mp4 > frames/ffprobe_final.json` — exit 0; 30.000000 s, 720x1280, 30/1, 900 decoded frames, H.264, AAC 48 kHz stereo.
52. `"$R" check final.mp4 --manifest render.json -o frames/check.json` — exit 0 in 3.301 s; 0 errors, 0 warns, 0 notes; -14.3 LUFS, -1.7 dBTP.
53. `write scripts/numeric_check.py`; first run exit 1 on missing `BLANK_MEAN` constant; fixed and rerun — exit 0; `frames/numeric.json`: 900 frames, min mean luma 0.2848, min background 0.2738, min p01 0.1465, 0 black, 0 blank, 0 exact duplicates, 161 near-duplicate pairs.
54. `ffmpeg -i final.mp4 -vf "select='eq(n,15)+...+eq(n,885)'" ... frames/critic/graded_%02d.png` — exit 0.
55. `"$R" media sheet final.mp4 --n 12 --width 240 -o frames/critic/contact_final.png` — exit 0.
56. `magick montage frames/critic/graded_*.png -tile 3x2 -geometry 360x640+4+4 frames/critic/contact_graded.png` — exit 0.
57. `read_image` on both critic sheets — success; `frames/critic/report.md` and `.json` recorded 8.2/10 mean, core met, two cosmetic residuals.
58. `$PY` SHA256 comparison of all 900 delivered PNGs against 1826 v1 PNG files — exit 0; overlap 0, `reused_v1_frame: false`.

## 7. Reports

59. `write FINAL_REPORT.md` — success; exactly 6 lines.
60. `write WORK_LOG.md` — success.
61. `write frames/critic/report.md`, `write frames/critic/report.json` — success.
62. No `STOP_REPORT.md` was needed; no requirement was impossible.
