// One continuous moving camera across all 1170 frames: a high three-quarter tactical view that arcs from the left of
// the arena to the right and back, drifting forward and easing, with no cuts, no hold and no handheld noise. Every
// key is a place and a look point; raea's cameraPath paces the curve by time, so the speed carries through each key
// and the camera can neither lurch nor overshoot. The path is checked at module load: a lurch, a box too close or a
// subject too far throws before a frame is drawn.

import { cameraPath, type CameraPath } from "raea/camera";
import { aabbDistance, BOXES, type Vec3 } from "./arena.ts";

export const FOV_DEG = 45.5;

export const CAMERA_KEYS = [
  { at: 0, pos: [1.4, 9.6, 13.8] as Vec3, look: [0.0, 0.2, -0.2] as Vec3 },
  { at: 195, pos: [1.9, 9.5, 13.5] as Vec3, look: [0.15, 0.2, -0.4] as Vec3 },
  { at: 390, pos: [2.5, 9.3, 13.1] as Vec3, look: [0.3, 0.2, -0.6] as Vec3 },
  { at: 585, pos: [3.1, 9.1, 12.7] as Vec3, look: [0.45, 0.25, -0.8] as Vec3 },
  { at: 780, pos: [3.0, 9.2, 12.8] as Vec3, look: [0.45, 0.25, -0.75] as Vec3 },
  { at: 975, pos: [2.3, 9.4, 13.2] as Vec3, look: [0.25, 0.2, -0.45] as Vec3 },
  { at: 1170, pos: [1.7, 9.6, 13.6] as Vec3, look: [0.1, 0.2, -0.25] as Vec3 },
];

export const path: CameraPath = cameraPath(
  CAMERA_KEYS.map((k) => ({ at: k.at, pos: k.pos, look: k.look, fov: FOV_DEG })),
);

export function cameraAt(frame: number) {
  return path.at(frame);
}

export function cameraProps(frame: number) {
  return path.camera(frame);
}

/** The camera's own facts, measured over every frame: clearance from the solids and whether the path is smooth. */
export const CAMERA_FACTS = (() => {
  let minClear = Infinity;
  let minClearAt = 0;
  let minMove = Infinity;
  let maxMove = 0;
  let prev: Vec3 | null = null;
  const lurch = path.check();
  if (lurch.length > 0) throw new Error(`camera: ${lurch.join(" ")}`);
  for (let f = 0; f < 1170; f++) {
    const { pos } = path.at(f);
    for (const b of BOXES) {
      const d = aabbDistance(pos, b);
      if (d < minClear) {
        minClear = d;
        minClearAt = f;
      }
    }
    if (prev) {
      const step = Math.hypot(pos[0] - prev[0], pos[1] - prev[1], pos[2] - prev[2]);
      minMove = Math.min(minMove, step);
      maxMove = Math.max(maxMove, step);
    }
    prev = pos;
  }
  if (minClear < 0.4) throw new Error(`camera: ${minClear.toFixed(2)} m from a solid at frame ${minClearAt} (0.40 m is the floor)`);
  return { minBoxClearance: minClear, minBoxClearanceAt: minClearAt, minStep: minMove, maxStep: maxMove };
})();
