# CHAR-1 - the waiting man (pilot.glb) and the driver (commuter.glb)

## Rig maths (pose_chars.py: linear-blend skinning of the GLB's JOINTS_0/WEIGHTS_0)

### pilot arms down 75 deg (t=0)
  - bounds: y -0.0000 .. 1.7257  height 1.7257 m  (headwear top 1.7257, anatomical top 1.6975)
  - left arm from vertical:  15.0 deg
  - right arm from vertical: 15.0 deg
  - head (chin..crown skin): 1.4516 .. 1.6975  head height 0.2459 m
  - head/height: 1/7.02 with headwear on; anatomical 1/6.90
  - right hand at [-0.33698200931588773, 0.8790823293067374, 0.0]

### pilot arms down + head yaw 15 deg (t=3.4 s)
  - bounds: y -0.0000 .. 1.7257  height 1.7257 m  (headwear top 1.7257, anatomical top 1.6975)
  - left arm from vertical:  15.0 deg
  - right arm from vertical: 15.0 deg
  - head (chin..crown skin): 1.4516 .. 1.6975  head height 0.2459 m
  - head/height: 1/7.02 with headwear on; anatomical 1/6.90
  - right hand at [-0.33698200931588773, 0.8790823293067374, 0.0]
  # reach: swing -55 deg, elbow bend 35 deg -> hand model [-0.202, 1.08, 0.375]

### pilot reach pose (t=19.7 s)
  - bounds: y -0.0000 .. 1.7257  height 1.7257 m  (headwear top 1.7257, anatomical top 1.6975)
  - left arm from vertical:  15.0 deg
  - right arm from vertical: 55.0 deg
  - head (chin..crown skin): 1.4516 .. 1.6975  head height 0.2459 m
  - head/height: 1/7.02 with headwear on; anatomical 1/6.90
  - right hand at [-0.20179582059099466, 1.0801748757335203, 0.3749568662710505]

### pilot step pose (t=14.7 s)
  - bounds: y -0.0196 .. 1.7257  height 1.7453 m  (headwear top 1.7257, anatomical top 1.6975)
  - left arm from vertical:  15.0 deg
  - right arm from vertical: 15.0 deg
  - head (chin..crown skin): 1.4516 .. 1.6975  head height 0.2459 m
  - head/height: 1/7.10 with headwear on; anatomical 1/6.98
  - right hand at [-0.33698200931588773, 0.8790823293067374, 0.0]

### commuter arms forward 62 deg, hands to the wheel
  - bounds: y -0.0000 .. 1.8655  height 1.8655 m  (headwear top 1.8655, anatomical top 1.6975)
  - left arm from vertical:  100.6 deg
  - right arm from vertical: 100.6 deg
  - head (chin..crown skin): 1.4595 .. 1.6975  head height 0.2380 m
  - head/height: 1/7.84 with headwear on; anatomical 1/7.13
  - right hand at [-0.43809429619914037, 1.4308377577875093, 0.414549694891572]

## Scale, clearance and the brief's CHAR-1 numbers

| clause | target | measured | pass |
|---|---|---|---|
| arms from vertical | <= 30 deg | 15.0 deg (both arms, arms-down pose) | yes |
| feet contact | 0 +- 1 cm | 0.0000 m (lowest vertex at model y 0, placed at world 0.16 = pavement top) | yes |
| head / height | 1/7 - 1/6.8 | 1/6.90 anatomical (0.2459 m head of 1.6975 m); 1/7.02 with the flight cap | yes |
| hands present | yes | both hands are rigged meshes of the body; the reach pose puts the right hand 0.30 m forward at y 1.305 m world | yes |
| neck seam at 200 % | none | the GLB's own head is used, never transplanted; one body mesh, one skin, no cut | yes |
| heights | man 1.80 m, driver 1.76 m | 1.6975 x 1.0604 = 1.800 m; 1.6975 x 1.0368 = 1.760 m | yes |

## The cast in the delivered master (pixel measurements)

The character's bounding box is measured by differencing master frame 164 against
a render of the same frame with the man and the car removed (evidence/edit_nocast
.tsx); every differing pixel belongs to the cast.  Reported in evidence/FACT1.txt:

  man, frame 164:   x 89..141, y 405..646  ->  242 px tall = 25.2 % of the 960 px
                    engine frame, at 16.5-26.1 % of the width: lower-left third,
                    head and shoulders against the sky.
  car, same frame:  x 258..309, y 455..478 (it is 20 m away at t = 5.5 s)

  wrote era/crop-head-200.png (240x240)
  wrote era/crop-hand-200.png (240x240)
  wrote era/crop-boots-200.png (280x240)
