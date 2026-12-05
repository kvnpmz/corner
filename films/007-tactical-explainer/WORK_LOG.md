# WORK LOG — 007 tactical open-exposure explainer

Session: one primary agent, one session, no subagents/AgentCraft/worktrees, no web, no installs, raea 0.1.14 native TSX only.
Working dir: `/workspace/films/007-tactical-explainer`. R=`/workspace/tools/raea-dist/raea/bin/raea`.

## 0. Input verification
```
sha256sum -c AUDIO_ASSET_HASHES.txt            -> 18/18 OK, exit 0
ffprobe -v error -show_entries format=duration -of csv=p=0 audio/master.wav -> 39.000000
script.txt lines/words                          -> 6 lines, 85 words
$R --version                                    -> 0.1.14
```

## 1. New production files
`src/arena.ts` (arena data + AABBs + ray/box helpers), `src/pose.ts` (quat + two-bone arm IK + leg fold + rifle/muzzle),
`src/camera.ts` (cameraPath, 7 keys, clearance/lurch guard), `src/shots.ts` (beats, blue path/legs/yaw, red aim freeze,
beam, captions, load-time frame facts), `src/scene.tsx` (arena, lights, soldiers, rifles, beam, flash), `edit.tsx`
(1080x1920, 30 fps, 1170 frames, layered Canvas3D + SVG captions). Frozen inputs untouched.

## 2. Stills (frames 98, 292, 488, 683, 877, 1072)
```
$R render edit.tsx --at 98,292,488,683,877,1072 -o stills/     -> exit 0, 6 frames, ~0.6 s/frame
(montage to stills/contact_six.png)
/workspace/venv/bin/python scripts/still_gates.py               -> exit 0, passed:true (6/6 1080x1920,
   mean luma 0.646-0.661, captions 9.7k-29.6k px, blue 560k-591k, red 7.5k-12k, orange 2.7k-6.8k px)
```
Fixes made after looking: caption font (usvg has no Helvetica -> Inter), kneel/crouch leg sign + depth, wall/lid/ground
z-fight (sink + 5 mm joints), grid density 1.5 m, beam tip vs rod overlap.

## 3. Workprint (540x960, 1170 frames, audio/master.wav)
```
$R render edit.tsx --scale 0.5 --fps 30 --frames 1170 -o workprint/frames/   -> exit 0, real 1m18.188s,
   1170/1170 PNG, raea render: 0 errors
python scripts/encode_frames.py ... (run as ffmpeg x264 crf18)               -> exit 0, 5.7 s
ffmpeg -i workprint_video.mp4 -i audio/master.wav ... aac 48k                 -> exit 0
   ffprobe: 39.000000 s, 540x960, h264 + aac, 1170 frames
ffmpeg select not(mod(n,39)) tile 6x5 -> workprint/contact_sheet.png          -> exit 0 (viewed)
```
Workprint fixes (3 groups): (1) caption seam bug — first fragment flashed at 13.0/19.5/26.0/32.5 s; windows made
contiguous, verified 390/585; (2) beam-tip part-snap 41 % width at 16.07/20.13 s — red now freezes on the last visible
chest instead of the raw ray hit, and never re-acquires (verified 877/1072); (3) beam bead sunk 48.6 mm into the rod and
39.8 mm into the rifle — beads removed, rod exact length. Workprint re-rendered after fixes (1m18).

## 4. Master (1080x1920, 1170 frames)
```
$R render edit.tsx --fps 30 --frames 1170 -o frames/final/     -> exit 0, real 1m45.408s, 1170/1170 PNG
ffmpeg ... libx264 -preset medium -crf 18 -pix_fmt yuv420p     -> exit 0, 29 s
ffmpeg mux audio/master.wav -c:a aac -b:a 192k -ar 48000       -> exit 0
ffprobe -count_frames ... > frames/ffprobe_final.json          -> exit 0: 39.000000 s, 1080x1920, 30/1,
   1170 frames, h264 + aac, 6,482,992 bytes
/workspace/venv/bin/python scripts/numeric_check.py            -> exit 0, passed:true (1170 frames, min luma
   0.6462, max diff 0.02116, no black/blank/duplicate/flashy)
$R check final.mp4 -o frames/check.json                        -> exit 0, 0 errors 0 warns 0 notes
   ok loudness -14.1 LUFS / true peak -3.6 dBTP; ok clipping; ok dropout; ok sound; ok frozen; ok flashing;
   ok flash-frame
```
Looked at frames decoded from the delivered file (19.5 s and 35.733 s): captions, soldiers, crate cover and the orange
beam all survive the encode.

## 5. Known warnings (not defects of the scene)
- `raea render` notices 10 warns: `air` for the three upper grid lines and the held rifle (both are attached to the wall /
  the soldier, the lint can't see contact), and `zfight` for 3 doubled faces inside `media/rifle.glb` itself
  (1.1 cm², 1.4 px, confidence 0.56) — the asset is read-only and the faces are internal to it.
- `raea check final.mp4`: none of flash/clipping/dropout/frozen/zfight/clips was found.
