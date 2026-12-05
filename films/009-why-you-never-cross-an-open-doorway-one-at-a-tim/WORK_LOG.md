# WORK LOG — 009-why-you-never-cross-an-open-doorway-one-at-a-tim

All commands run from the project dir unless noted. Times are wall clock, exit codes in brackets.

| step | command | time | exit |
|---|---|---|---|
| scaffold | `python3 scripts/new_episode.py --topic "Why you never cross an open doorway one at a time"` (in /workspace/.agents/skills/tactical-explainer) | <1 s | 0 |
| audio v1 | `python3 scripts/build_audio.py .` | 23.8 s | 0 |
| apply v1 | `python3 scripts/apply_episode.py .` | <1 s | 0 |
| preflight v1 | `python3 scripts/preflight.py .` | <1 s | 1 (79 words) |
| audio v2 | `python3 scripts/build_audio.py .` | ~24 s | 0 |
| apply v2 | `python3 scripts/apply_episode.py .` | <1 s | 0 |
| preflight v2 | `python3 scripts/preflight.py .` | <1 s | 0 (PASS, 80 words, 27 fragments) |
| stills | `python3 scripts/render_stage.py stills .` | 8.8 s | 0 (still_gates PASS) |
| workprint | `python3 scripts/render_stage.py workprint .` | 80.3 s | 0 (1170 frames) |
| master | `python3 scripts/render_stage.py master .` | 141.9 s | 0 |
| verify | `python3 scripts/verify.py .` | 65.5 s | 0 (PASS, raea check 0 findings) |

Fixes made (3 total, all content-only):
1. Word count 79 -> 80: line 4 became "…the last spot where it saw him." (preflight gate).
2. Nothing else needed at the stills gate — composition, captions and line of sight read correctly on first pass.
3. Workprint review: no caption, timing or choreography defect; kept the scaffolded variant.

Notes:
- Topic fits the fixed demonstration: the doorway is the "open" ground, the jamb is the partial fix that
  still leaves half a silhouette, the crate is solid cover, the beam holds the last-seen spot, and the low
  move plus one-second wait to the far side is the payoff.
- Observed, accepted: for ~0.5 s in beat 2 the blue soldier's boot/left shoulder touches the left frame
  edge. Cause is the scaffolded +12° camera orbit; camera/pose are frozen, so it was not "fixed".
- Warnings in render: known `air` notices (grid-h-1.5/3/4.5, grid lines, held rifles) and the `zfight`
  note on the read-only rifle.glb. `raea check final.mp4` = 0 findings.
- final.mp4: 7,850,853 bytes, 39.000 s, 1080x1920, 30 fps, 1170 frames, yuv420p, AAC 48 kHz stereo.

## Layout B pass (same film, different room)
Built the room system so a second episode is a second place, not a second framing.
```
src/variant.ts      += layout: "A" | "B"
src/arena.ts        += PALETTE per layout, CRATES_A / CRATES_B, LAYOUT export
src/shots.ts        += ANCHORS per layout (blue start/cover/end, red root, MID_A)
scripts/novelty.py  new gate: fails if two episodes share a layout, plus an RMSE tripwire
```
Rough edges hit and fixed while moving the set:
- soldier 10-16% assert at 10.0% -> red root pulled in from z -4.05 to -3.5, blue start to z 3.65
- chest-inside-solid at 869/875 -> blue's route moved to x >= 2.15 so it clears the ridge end
- 0.20 m chest clearance at frame 0 -> crate-far moved off red's corner to [-3.95, 0.5, -1.55]
- a perpendicular blue side wall was tried for a corner and dropped: the 18 m wall shaded half the floor
Novelty: 009 vs 008 mean RMSE 0.183, layout B vs A; 008 vs 007 fails the same gate (layout A vs A), which is
exactly the complaint this pass fixes.
```
render_stage.py master -> 1170 frames, 2m24s, raea check 0 findings, final.mp4 6.92 MB
```
