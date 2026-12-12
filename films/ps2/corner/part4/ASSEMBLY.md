# Part 4 — assembly brief (read this, then build)

Everything Part 4 needs is decided and checked. The job is to build `lift.tsx`, render it, and mix it.
The script, shots, timing, lines and sound are fixed: do not change them without asking.

## Sources of truth
- `part4/shots.json` — per shot: frames, lens, `cam`/`tgt` (car frame, see below), `cam1` (7 % push), props, and
  `figs[]` with `model`, `clip`, `scale`, `origin`, `yaw`, and `jaw: "vo_envelope"` where the mouth moves.
- `part4/storyboard/storyboard.json` + `STORYBOARD.md` — timing, lines, what is in frame, music, sfx, voices.
- Change anything only in `make_shots.py` / `make_board.py`, then rerun both (they validate the rules).

## The cast (animated)
- `media/cast_sh2/{marv,gus,destiny}.glb`: rigged SH2 look, ~7.5k tris. Play with raea `Model`:
  `<Entity transform={Transform.fromXyz(...origin).withRotation(Quat.fromEuler("XYZ",0,yaw,0)).withScale(scale)}>`
  `<Model src=... animation={clip} time={t} allowOverlap/></Entity>` — working example: `part4/probe/edit.tsx`
  (`cd part4/probe && raea render edit.tsx -o OUT --frame 0 --props '{"shot":"12"}'`).
- Held clips loop a 2 s breath; `time` = seconds into the shot. Jaw swap: while a figure with `jaw` speaks
  (from the VO take's envelope, threshold ~-30 dB, hold >= 3 frames), play `clip + "Jaw"`. No lip-sync.
- Placement is already solved in `origin`: seated figures put the hip joint on the seat hip point (front
  seats crown ~1.18 under the 1.19 roof underside — do not raise them), standing ones put soles on y 0.
- Per-clip measurements: `media/cast_sh2/<who>.clips.json` (`kit/cast_sh2_manifest.py` regenerates them).

## Frames and sets
- Car shots (04-24): world = the car's own frame (`media/part2/car_cut.glb`, forward +z, driver +x).
  Use Part 2's car treatment from `edit_part2.tsx` (`Car`, `Glass` — the windscreen MUST get `Glass`:
  07, 21, 23 shoot through it). Door: `car_door_w.glb` on the Part 2 hinge at 75 deg (04-06, 22), closed
  elsewhere. The car moves/street passes as in Part 2's driving shots (07-21, 23-24); parked at the kerb 04-06, 22.
- Club shots (01-03): Part 3's club (`club.tsx`, `media/part3/club_set.glb`) in Part 3 coordinates, plus the
  `mop_bucket` prop.
- New props to build (in `club/make_set.py`, output `media/part4/`): `rear_bench` (cushion top y 0.31,
  z -1.25..-0.85, x +-0.6), `passenger_seat_tipped` (car_seat_back_p rotated 30 deg forward, 04-06),
  `destiny_hand` (rigid forearm+hand, one 90 deg dial turn at 1.0-1.3 s of shot 09), `radio_dial`, `mop_bucket`.

## Sound
Per STORYBOARD.md "Sound": TTS voices jean (Marv) / javert (Gus) / eponine (Destiny) to `audio/vo/part4/sNN.wav`;
radio A to the dial click at 19.7 s, radio B to 55.8 s; door slam on the cut into 23.

## Known limits (accepted)
- Destiny/Gus hair is a low-poly baked shell (smooth vs Marv's strand cards).
- Don't use `StandDoor` on Destiny or Gus (the raised arm tears through Destiny's top); only Marv holds the door.
- The rig's pose-battery side views look reclined; that's the battery camera (sit_car torso is 25 deg).

## Done means
`out/part4.mp4`, 720x1280, 30 fps, 1746 frames (58.2 s), mixed audio; a contact sheet of one frame per shot.
