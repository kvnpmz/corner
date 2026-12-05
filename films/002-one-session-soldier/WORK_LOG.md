# WORK_LOG.md — exact commands and exit codes

Working directory for every command below is `/workspace/films/002-one-session-soldier` unless the command shows `cd`.
`R=/workspace/tools/raea-dist/raea/bin/raea`, `PY=/workspace/venv/bin/python`. Every command ran in one session with no subagent.

## 0. Freeze and capability checks

1. `cat /workspace/films/002-one-session-soldier/SPEC.md` — exit 0 (read only; SPEC.md not edited).
2. `pwd; ls -la /workspace; ls -la /workspace/films; ls -la /workspace/films/002-one-session-soldier; ls -la /workspace/tools | head -50` — exit 0.
3. `find /workspace/films/001-first-3d-film/fast-lane-006 -maxdepth 3 -type f -printf '%p %s bytes\n' | sort | head -200` — exit 0.
4. `find /workspace/films/001-first-3d-film -maxdepth 2 -printf '%y %p %s\n' | sort | head -200` — exit 0.
5. `find /workspace/tools/raea-dist -maxdepth 3 -printf '%y %p %s\n' | sort | head -200` — exit 0.
6. `for f in .../AGENTS.md .../README .../fast-lane-006/README.md .../FILM_ARGS.json .../package.json .../FINAL_REPORT.md; do echo "===== $f ====="; cat "$f"; echo; done` — exit 0.
7. `find .../fast-lane-006/src .../fast-lane-006/tests -type f -printf '%p %s\n' | sort` — exit 0.
8. `timeout 60 "$R" --version || true` — exit 0; printed `0.1.14`.
9. `timeout 60 "$R" help 2>&1 | head -200 || true` — exit 0.
10. `timeout 60 "$R" guide 2>&1 | head -200 || true` — exit 0.
11. `for g in bevy bevy/animation bevy/lights bevy/meshes bevy/rooms bevy/shots 3d; do echo "========== GUIDE $g =========="; timeout 60 "$R" guide "$g" 2>&1 | head -300; done` — exit 0 (output truncated by the tool, no command failure).
12. `find /workspace/assets -maxdepth 3 -type f -printf '%p %s\n' | sort | head -250` — exit 0.
13. `find /workspace/tools/polyfork -maxdepth 3 -type f -printf '%p %s\n' | sort | head -250` — exit 0.
14. `find /workspace -name '*.glb' -type f -printf '%p %s\n' 2>/dev/null | sort | head -300` — exit 0.
15. `grep -R ... ModelProps ... /workspace/tools/raea-dist/raea/share/raea/sdk --include='*.ts' ... | head -100` — exit 0.
16. `sed -n '1,260p' .../sdk/render/src/3d/model.tsx` — exit 0.
17. `tail -160 .../fast-lane-006/LEARNINGS.md` — exit 0.
18. `sed -n '1,240p' .../fast-lane-006/scripts/probe006.py; cat .../scripts/proxy_parallel_resume.py` — exit 0.
19. `sed -n '1,260p' .../fast-lane-006/scripts/audio006.py` — exit 0.
20. `timeout 60 "$R" guide sound 2>&1 | head -160; timeout 60 "$R" guide music 2>&1 | head -140` — exit 0.
21. `command -v rsvg-convert || true; command -v convert || true; ...; "$PY" - <<'PY' (cairosvg/PIL/numpy/lxml import check) PY` — exit 0; cairosvg/lxml missing, ImageMagick `convert` and PIL/numpy present.
22. `sed -n '1,220p' .../008-blue-soldier-hunts/rebuild/assets/ASSETS.md` — exit 0.
23. `$PY - <<'PY' (offline PolyFork catalog id lookup) PY` — exit 0.
24. `$PY - <<'PY' (GLB JSON animation/material/bbox/SHA inspection for candidate assets) PY` — exit 0.
25. `timeout 120 "$R" voice say "One soldier. One bunker. One target." -o frames/voice_test.wav 2>&1 | tail -40; ec=${PIPESTATUS[0]}; echo ...; ls -l frames/voice_test.wav` — exit 0; local Pocket TTS works, 3.36 s.
26. `for v in alba marius ...; do timeout 90 "$R" voice say --voice "$v" "$LINE" -o "frames/v_$v.wav" ...; done` — exit 0 but those `--voice` takes were unintelligible; not used.
27. `timeout 120 "$R" voice hear frames/v_alba.wav ...` — exit 0; ASR heard only "Voice.", proving the `--voice` path unsuitable.
28. `timeout 120 "$R" voice say "$LINE" -o frames/v_default2.wav ...; ffprobe ...; timeout 120 "$R" voice hear frames/v_default2.wav ...` — exit 0; default voice ASR matched all words, 6.16 s.
29. `for p in 0 40 100; do timeout 120 "$R" voice say --pause "$p" ...; done` — exit 0 but unintelligible; not used.
30. `$PY - <<'PY' (node/skin/animation inspection of media/blue-soldier.glb) PY` — exit 0; node names captured.
31. `grep -R "interface Text3DProps" -A 90 .../text3d.tsx | head -140` — exit 0.
32. `grep -R "export function PointLight\|..." .../3d/lights.tsx ...` — exit 0.
33. `sed -n '1,200p' .../sdk/render/src/3d/lights.tsx` — exit 0.
34. `cat .../sdk/raea/src/light.ts; grep -R "export function PointLight" -A 20 .../bevy3d/lights.tsx` — exit 0.
35. `grep -R "interface MeshStandardMaterialProps" -A 80 .../materials.tsx | head -120` — exit 0.
36. `grep -R "fog_enabled\|base_color" .../bevy3d/materials.tsx | head -60` — exit 0.

## 1. Six-panel 2D layout

37. `convert -background none layout_2d.svg layout_2d.png 2>evidence_convert.err; ec=$?; echo "CMD convert ... EXIT $ec"; cat evidence_convert.err; rm -f evidence_convert.err` — exit 0; only ImageMagick deprecation warning.
38. `identify layout_2d.png; echo "CMD identify layout_2d.png EXIT $?"` — exit 0; `1080x1280`.
39. `read_image` on `layout_2d.png` — tool success; all six panels visually inspected.

## 2. Asset lock

40. `mkdir -p media stills frames evidence src` — exit 0.
41. Five `cp` commands from the local PolyFork GLB caches into `media/blue-soldier.glb`, `media/red-soldier.glb`,
    `media/bunker.glb`, `media/crate.glb`, `media/panel.glb` — exit 0 each.
42. `sha256sum media/*.glb` — exit 0; hashes matched those recorded in `ASSETS.md`.

## 3. Clip kit, bunker kit and six shots

43. `edit` tool created `src/shots.ts` with `ACTION_CLIPS = walk/crouch/aim/fire`, `idle`, six-shot state, and clip poses — success.
44. `edit` tool created `src/scene.tsx` with one bunker kit, two rig instances, crate instances, panel model/text, muzzle flash — success.
45. `edit` tool created `edit.tsx` with the 720x1280 / 30 fps / 900-frame composition — success.
46. `edit` tool replaced `fog={false}` with `fog_enabled={false}` in `src/scene.tsx` — success.

## 4. Stills, look and three fixes

47. `timeout 300 "$R" render edit.tsx --at 15,165,315,465,615,885 -o stills/ > frames/stills_render.log 2>&1; ec=$?; echo ...; tail -60 ...; find stills ...` — exit 1. First composition threw at frame 314 because `MuzzleFlash` read a nonexistent `state.blue.recoil` (`TypeError: ... got [...,null]`).
48. `edit` tool changed `z = p[2] + 0.62 + state.blue.recoil` to `z = p[2] + 0.62 + clipPose(...).recoil` — success.
49. `timeout 300 "$R" render edit.tsx --at 15,165,315,465,615,885 -o stills/ > frames/stills_render2.log 2>&1; ec=$?; echo ...; tail -80 ...; find stills ...` — exit 1 on raea stage guards (`type-small`, `type-angle` for panel text at frame 465); six PNGs written.
50. `$PY - <<'PY' (PIL contact_six.png assembly with six labels) PY; echo "CMD contact sheet EXIT $?"; ls -l stills/contact_six.png` — exit 0.
51. `read_image` on `stills/contact_six.png` — tool success; visual pass attempted; darkness, S4 invisibility and panel cropping recorded.
52. Two `execute_javascript` `edit` batches applied **fix 1 (lighting/palette)** and **fix 2 (panel relocation/visibility/sizing)**: 13 edits then a partially failed batch. The partial batch applied one floor-color edit and then refused an ambiguous wall-color match; the remaining BunkerKit block was replaced by a full-function `edit` — success.
53. `edit` tool passed `state` to `<BunkerKit>` and retargeted the S6 key light — success.
54. `timeout 300 "$R" render edit.tsx --at 15,165,315,465,615,885 -o stills/ > frames/stills_render3.log 2>&1; ec=$?; echo ...; tail -60 ...` — exit 0; 0 errors, 8 warns, mean luma 0.08.
55. `$PY - <<'PY' (rebuild contact_six.png) PY; echo ...` — exit 0; `read_image` inspected the sheet; S4 hero still missing and panel still cropped.
56. `execute_javascript` `edit` batch applied **fix 3 (S4 camera/light, S6 hold/panel text/hero idle)**: 11 edits — success.
57. `timeout 300 "$R" render edit.tsx --at 15,165,315,465,615,885 -o stills/ > frames/stills_render4.log 2>&1; ec=$?; echo ...; tail -35 ...` — exit 0; final frozen stills, 0 errors, 8 warns.
58. `$PY - <<'PY' (final contact_six.png rebuild) PY; echo ...` — exit 0; `read_image` inspected it; three-fix cap reached, residuals accepted honestly.

## 5. 10-frame probe and 900-frame render

59. `mkdir -p frames/probe; start=$(date +%s.%N); timeout 300 "$R" render edit.tsx --at 0,1,2,3,4,5,6,7,8,9 -o frames/probe/ > frames/probe.log 2>&1; ec=$?; end=$(date +%s.%N); elapsed=$(...); echo ...; tail -20 ...; find frames/probe ...; $PY -c "print('projected_900_s', round(float('$elapsed')*90,1))"` — exit 0; 10 PNGs in 2.422 s; projection 218.0 s for 900 frames (<600 s).
60. Chunks 0–2, exact shell loop: `head=$(date +%s); for c in 0 1 2; do start=$((c*150)); end=$((start+149)); outdir="frames/chunk_$c"; mkdir -p "$outdir"; at=$($PY - "$start" "$end" <<'PY' ... missing-frame list ... PY ); if [ -z "$at" ]; then echo "CHUNK $c RESUME all_valid"; continue; fi; n=$($PY -c "print(len('$at'.split(',')))"); timeout 280 "$R" render edit.tsx --at "$at" -o "$outdir/" > "frames/chunk_${c}.log" 2>&1; ec=$?; echo "CMD raea render edit.tsx --at <$n frames $start-$end> -o $outdir/ EXIT $ec"; tail -3 ...; if [ "$ec" -ne 0 ]; then exit "$ec"; fi; $PY - "$start" "$end" "$outdir" <<'PY' ... rename rendered local PNGs to global frames/final/frame_%04d.png ... PY ; done; tail=$(date +%s); echo "CHUNKS_0_2_WALL_S $((tail-head))"; $PY -c "..."`.
    Chunk invocations: frames 0–149 exit 0, 150–299 exit 0, 300–449 exit 0; `CHUNKS_0_2_WALL_S 31`; `valid_frames 450`.
61. Same exact loop for `for c in 3 4 5` — chunk invocations 450–599 exit 0, 600–749 exit 0, 750–899 exit 0; `CHUNKS_3_5_WALL_S 30`; `valid_frames 900`.
62. No valid frame was re-rendered; the missing-frame filter was evaluated before each chunk.

## 6. Audio and mux

63. `$PY - <<'PY' (150-word script count assertion) PY` — exit 1 first attempt: counts `[25,25,25,24,24,23]`, total 146, assertion failed. No audio was generated from that attempt.
64. `$PY - <<'PY' (corrected script, 150 words) PY; for i in 1 2 3 4 5 6; do line=$(sed -n "${i}p" frames/audio/script.txt); timeout 120 "$R" voice say "$line" -o "frames/audio/voice_raw_${i}.wav" > ...; ec=$?; dur=$(ffprobe ...); echo ...; ffmpeg -y -v error -i ... -filter:a "atempo=1.4,apad,atrim=0:5" ...; echo ...; ffprobe ...; done` — exit 0; but line durations showed atempo 1.4 would truncate long lines.
65. `for i in 1 4 6; do ffmpeg -y -v error -i ... -filter:a "atempo=2.0,apad,atrim=0:5" ...; timeout 120 "$R" voice hear ...; done` — exit 0; ASR at 2.0x read back the full lines.
66. `for i in 1 2 3 4 5 6; do ffmpeg -y -v error -i ... -filter:a "atempo=2.0,apad,atrim=0:5" -ar 48000 -ac 2 "frames/audio/voice_${i}.wav"; echo ...; done; for i in 1 2 3 4 5 6; do timeout 120 "$R" voice hear ...; done` — exit 0; all six beats ASR-checked.
67. `$PY - <<'PY' (deterministic score/room tone/footsteps/rifle/panel SFX mix with voice at six 5 s beats) PY; echo "CMD synth mix EXIT $?"; ffmpeg -y -v error -i frames/audio/mix.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -ac 2 frames/audio/master.wav; echo ...; ffprobe ...; ffmpeg -hide_banner -i frames/audio/master.wav -af ebur128 -f null - 2>&1 | tail -12` — exit 0; master 30.000000 s, -13.8 LUFS, -1.5 dBTP.
68. `$PY - <<'PY' (write render.json manifest: 720x1280, fps 30, length/frames 900, six narration lines) PY; echo ...; $PY -c "..."` — exit 0; manifest verified `720 1280 900 900 6`.
69. `start=$(date +%s); ffmpeg -y -v error -framerate 30 -start_number 0 -i frames/final/frame_%04d.png -frames:v 900 -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -movflags +faststart frames/video_only.mp4; ec=$?; echo ...; end=$(date +%s); echo "ENCODE_WALL_S $((end-start))"` — exit 0; 7 s.
70. `ffmpeg -y -v error -i frames/video_only.mp4 -i frames/audio/master.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart final.mp4; ec2=$?; echo ...; ls -l final.mp4` — exit 0; 3,436,088 B.

## 7. Final checks

71. `ffprobe -v error -count_frames -show_entries format=duration,size:stream=index,codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate,nb_read_frames,sample_rate,channels -of json final.mp4 > frames/ffprobe_final.json; ec=$?; echo ...; cat ...` — exit 0; 30.000000 s, 900 frames, 720x1280, 30/1, H.264, AAC 48 kHz stereo.
72. `timeout 300 "$R" check final.mp4 --manifest render.json -o frames/check.json > frames/raea_check.log 2>&1; ec2=$?; echo ...; tail -60 ...` — exit 0; 0 errors, 1 warn (frozen frame 323), loudness -13.8 LUFS / -1.5 dBTP.
73. `$PY - <<'PY' (ffmpeg raw RGB pipe over all 900 frames; black/blank/duplicate statistics to frames/numeric.json) PY; echo "CMD numeric check EXIT $?"` — exit 0; 0 black, 0 exact duplicates, 26 blank and 239 near-duplicate pairs (<0.10 mean abs RGB diff).
74. `ffmpeg -y -v error -i final.mp4 -vf "select='eq(n,15)+eq(n,165)+eq(n,315)+eq(n,465)+eq(n,615)+eq(n,885)'" -vsync 0 frames/critic/graded_%02d.png; echo ...` — exit 0.
75. `timeout 120 "$R" media sheet final.mp4 --n 12 --width 240 -o frames/critic/contact_final.png > frames/critic/sheet.log 2>&1; ec=$?; echo ...; tail -5 ...` — exit 0; 12 tiles.
76. `$PY - <<'PY' (assemble frames/critic/contact_graded.png) PY; echo ...; ls -l frames/critic/*.png` — exit 0.
77. `read_image` on `frames/critic/contact_graded.png` and `frames/critic/contact_final.png` — tool success; honest visual critic written to `frames/critic/report.md` / `.json`: mean 5.87/10, min 4.2/10, verdict `did-not-meet`.
78. `mv render.json frames/render.json; echo "CMD mv render.json frames/render.json EXIT $?"` — exit 0 (manifest moved into frames evidence so the top-level new-file budget stays <=10).
79. `$PY - <<'PY' (write frames/critic/report.json) PY; echo ...` — exit 0.
80. `echo '=== top-level files ==='; find . -maxdepth 1 -type f -printf '%f %s\n' | sort; echo "count=$(find . -maxdepth 1 -type f | wc -l)"; echo '=== src files ==='; find src -maxdepth 1 -type f -printf '%f %s\n' | sort; echo '=== FINAL_REPORT lines ==='; wc -l FINAL_REPORT.md; echo '=== asset hashes ==='; sha256sum media/*.glb; echo "CMD final inventory EXIT $?"` — exit 0; 9 top-level files including the original SPEC.md, 2 src files (10 new files outside frames/stills evidence), FINAL_REPORT.md exactly 6 lines, five GLB hashes unchanged.

## 8. Non-shell tool actions

- `write` created `layout_2d.svg`, `ASSETS.md`, `stills/REVIEW.md`, `frames/critic/report.md`, `STOP_REPORT.md`, `WORK_LOG.md`, `FINAL_REPORT.md`; each returned success.
- `edit` tool applied the source fixes listed above; each returned success except the one ambiguous wall-color match in step 52, which was immediately replaced by the full-function edit in the same step.
- `read_image` was available and used for `layout_2d.png`, both `stills/contact_six.png` versions inspected, and both delivered-film critic sheets. No text-only proxy claim is made.
