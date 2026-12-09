# FINAL REPORT — 007 tactical open-exposure explainer
`final.mp4`: 39.000 s · 1080×1920 · 30 fps · 1170 frames · H.264 CRF 18 yuv420p + AAC 48 kHz from `audio/master.wav` · 6.48 MB; frozen 85-word script, six 6.5 s beats, all 24 caption fragments burnt in white/black lower-centre with hard cuts (390 → “still a target”, 585 → “anything solid”).
Look verified by eye: blue grid backdrop, pale grey ground, low dark walls, 7 tan crates/sandbags, blue + red toy soldiers at 11–13 % frame height, orange line of sight, one continuous camera, no cuts.
Gates: `scripts/still_gates.py` PASS 6/6 (1080×1920, mean luma 0.65–0.66) · `scripts/numeric_check.py` PASS (1170 frames, no duplicates/flash/frozen) · `raea check final.mp4` 0 errors / 0 warns / 0 notes (−14.1 LUFS, true peak −3.6 dBTP).
Camera/pose guards asserted at load and passing: box clearance ≥ 0.40 m, camera–subject ≥ 3.0 m, body clearance ≥ 0.30 m, soldiers 10–16 % frame height.
Known non-scene notices: the read-only `media/rifle.glb` carries 3 internal 1.1 cm² doubled faces (1.4 px, asset-internal, uneditable), and raea calls the wall-mounted grid lines and the held rifle “air”; no scene z-fight, clipping, dropout, freeze or flash.
