// One camera path across all 900 frames: an arc around the bunker's front, through the side entrance, and onto the
// soldier at the slit. No cuts, no handheld, no per-frame jitter: every key is a place and a look point, and the
// engine paces the curve by time so the speed carries through a key.

import { cameraPath, type CameraPath } from "raea/camera";
import type { Vec3 } from "./bunker.ts";

export const FOV_DEG = 42;

/** Key frames are the six beat markers plus the last frame. Mirrored exactly by scripts/camera_path.py. */
export const CAMERA_KEYS = [
  { at: 0, pos: [8.4, 2.15, -9.4] as Vec3, look: [-0.3, 1.18, 0.06] as Vec3 },
  { at: 150, pos: [7.55, 2.05, -8.3] as Vec3, look: [-0.3, 1.16, 0.06] as Vec3 },
  { at: 300, pos: [6.2, 1.9, -6.3] as Vec3, look: [-0.3, 1.16, 0.06] as Vec3 },
  { at: 450, pos: [5.3, 1.8, -3.6] as Vec3, look: [-0.3, 1.15, 0.1] as Vec3 },
  { at: 525, pos: [6.30, 1.92, -0.60] as Vec3, look: [2.30, 1.30, 5.00] as Vec3 },
  { at: 600, pos: [4.70, 1.82, 2.20] as Vec3, look: [2.30, 1.35, 4.90] as Vec3 },
  { at: 665, pos: [2.90, 1.72, 4.75] as Vec3, look: [0.20, 1.28, 2.60] as Vec3 },
  { at: 750, pos: [1.40, 1.60, 4.20] as Vec3, look: [-0.30, 1.15, 1.10] as Vec3 },
  { at: 899, pos: [0.90, 1.50, 3.55] as Vec3, look: [-0.30, 1.10, 0.60] as Vec3 },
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

/** Proves the path check at render time: any problem throws before a frame is drawn. */
export const PATH_CHECK = path.check();
if (PATH_CHECK.length > 0) {
  throw new Error(`cameraPath.check() reported ${PATH_CHECK.length} problem(s): ${JSON.stringify(PATH_CHECK)}`);
}
