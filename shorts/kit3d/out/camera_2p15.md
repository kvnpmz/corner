# Camera solve — reference frame at 2.15 s

Source: `/workspace/shorts/ref/fs-ytP2dzZs/video.mp4`, frame at 2.15 s, 720x1280.
Solver: `shorts/kit3d/grid_camera.py` (deterministic; LSD segments + per-family
RANSAC vanishing point). No angle is guessed.

## Detected lattice

The wireframe grid lies on a horizontal plane (both families' vanishing points
share the horizon at y ~ -193 px, which is above the frame: the camera looks
down). 105 long LSD segments in the top 22% split into two orthogonal families:

| family | segments | inliers | vanishing point (px) | RMS fit |
|---|---|---|---|---|
| shallow (world +X) | 61 | 44 | (1095.50, -192.09) | 1.23 px |
| steep   (world +Y) | 41 | 38 | (-1739.21, -194.54) | 1.76 px |

## Solved camera

Orthogonality: `f^2 = -(u_shallow . u_steep)` with the principal point at the
image centre.

- focal: **921.72 px** = **25.92 mm** on a 36 mm sensor (vertical FOV 69.55 deg)
- pitch: **-42.10 deg** (down)
- roll: **-0.04 deg** (level)
- yaw: **59.39 deg** (from world +Y; the grid's shallow family is taken as
  world +X, so yaw carries the conventional 90-degree family relabelling)
- forward (world): (0.6387, 0.3778, -0.6704)

Reprojection fit error: **1.23 px** (shallow) and **1.76 px** (steep), RMS of the
per-segment perpendicular distance from the fitted vanishing point.

## Assumptions / limits

- Square pixels, no skew, principal point exactly at the image centre.
- The lattice directions are orthogonal and horizontal; this is what the shared
  horizon of the two vanishing points shows.
- Swapping which family is world X or Y rotates yaw by 90 degrees; pitch, roll
  and focal are invariant. The consumer must anchor the family labels to the set.
- Synthetic round-trip test (`shorts/kit3d/test_grid_camera.py`) recovers focal
  within 1% and pitch within 0.2 deg on three known cameras.
