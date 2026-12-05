# WORK LOG — 008 why cover beats concealment

Project: `/workspace/films/008-why-cover-works`
System: `/workspace/.agents/skills/tactical-explainer`
R: `/workspace/tools/raea-dist/raea/bin/raea`

## 0. Scaffold and content
```
python3 scripts/new_episode.py --topic "Why cover beats concealment" --slug why-cover-works -> exit 0
episode.json: 6 lines / 88 words / 25 caption fragments; variant B (mirror, 2.0 m grid, no front wall, omit right-far crate)
python3 scripts/build_audio.py .     -> exit 0, master.wav 39.000000 s, voice + room tone + shot
python3 scripts/apply_episode.py .   -> exit 0, wrote src/episode.ts, SPEC.md, FAST_PATH.md
python3 scripts/preflight.py .       -> exit 0, PASS
```

## 1. Stills
```
python3 scripts/render_stage.py stills . -> exit 0, 8 s
$R render --at 98,292,488,683,877,1072 -> 0 errors, 6 frames at 1080x1920
still_gates.py -> PASS 6/6 (no dark/blank, captions, blue, red, orange)
```

## 2. Workprint
```
python3 scripts/render_stage.py workprint . -> exit 0, 1m17 s
$R render --scale 0.5 --fps 30 --frames 1170 -> 1170/1170, 0 errors
ffmpeg x264 CRF 18 + AAC 48 kHz -> 39.000000 s, 540x960, 1170 frames
contact_sheet.png -> viewed
```

## 3. Master
```
python3 scripts/render_stage.py master . -> exit 0, 2m18 s
$R render --fps 30 --frames 1170 -> 1170/1170, 0 errors, 10 known warnings
ffmpeg x264 CRF 18 yuv420p + AAC 48 kHz -> final.mp4 39.000000 s, 1080x1920, 1170 frames
```

## 4. Verify
```
python3 scripts/verify.py . -> exit 0, PASS (38 s)
ffprobe: h264 1080x1920, 1170 frames, aac, 39.000000 s
numeric_check.py: PASS (no black/blank/duplicate/flashy frames)
$R check final.mp4: 0 errors / 0 warns / 0 notes
```

Known warnings: raea’s “air” notices for wall-mounted grid lines and held rifle; internal doubled faces in the read-only rifle GLB. No delivered-file defects.

## 5. Variant pass — camera orbit (the fix for "same as 007")
Mirroring alone still read as the same film, so the variant gained `azimuthDeg`: the camera rig orbits the
arena centre about Y, which swings the vantage round the set instead of moving it closer or further.
```
swept azimuth 0 ±10 ±14 ±18 with raea render --at 98 -> +10/+14/+18 break the soldier 10-16% assert, -10/-12/-18 pass
chose -12 (veneer: the arena's corner and the diagonal wall both enter frame; soldiers stay off the edge)
```
Costs paid by the orbit: the near crates drop into the caption band, so
- captions moved from y=1490 to y=1600 in edit.tsx (template too);
- `type-over-part` on 'concealment' (488) and 'The moment' (592-626) cleared; 0 errors after.
```
raea render --fps 30 --frames 1170 -> 1170 frames, 0 errors, 10 known warnings (1m44 s)
ffmpeg x264 CRF 18 + AAC -> final.mp4 39.000000 s, 1080x1920, 1170 frames, 6.81 MB
verify.py -> PASS, raea check 0 findings
```
