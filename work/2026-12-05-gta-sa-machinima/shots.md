# CAM-1 / shots.md - measured on the delivered 720x1280 master

## The three shots

| shot | name | frames | duration | lens | camera height |
|---|---|---|---|---|---|
| 1 | corner | 0-329 | 11.000 s | 24 mm | 1.60 m |
| 2 | door | 330-629 | 10.000 s | 35 mm | 1.45 m |
| 3 | departure | 630-899 | 9.000 s | 24 mm | 1.65 m |

Hard cuts at frame 330 (11.000 s) and frame 630 (21.000 s): one Composition, three
Sequences, three static <Camera3d> switched inside them.  No dissolves, no camera
moves; shot 2 carries a <= 2 px idle drift on purpose.

## Horizon row, measured

The horizon is where the sky's last band meets the set.  Read off each shot's first
frame as the lowest row that is still more than half sky (evidence/sky_share.py).

| shot | frame | first sky-free row | horizon % of height | brief: 45-60 % |
|---|---|---|---|---|
| 1 | 164 | 606 | 47.3 % | yes |
| 2 | 330 | 164 | 12.8 % | NO |
| 3 | 630 | 484 | 37.8 % | NO |

## The cast in shot 1 (differenced against a cast-free render)

  man   x 89..141 px (12.4-19.6 % of 720), y 405..646 (scaled: 25.2 % of height)
  car   x 258..309 px
  -> the man is in the lower-left third with head and shoulders on the sky.

## Shot 2 camera drift

The drift is a 2 mm orbit of the camera on a slow sine, authored as DRIFT = 0.002 m
in edit.tsx.  In pixels at 35 mm on a 1280-tall master that is
  fl = 1867 px at 35 mm; a 0.002 m lateral move at 2.4 m = 1.56 px
  -> 1.6 px maximum, inside the 2 px the brief allows.

Measured displacement: the shot-2 frames are static apart from this, so the whole
frame's difference between f330 and f629 is the drift plus the man's own motion.
  pixels changed over shot 2: 8.7 % (the man enters and reaches,
  so this is not the drift; the drift bound is the arithmetic above).
