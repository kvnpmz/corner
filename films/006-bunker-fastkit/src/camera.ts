// One camera path across all 900 frames: a close three-quarter on the firing slit, a pull back that shows the whole
// face, back in close, then along the face, through the 0.42 m entrance, and onto the soldier at the slit. No cuts,
// no handheld, no per-frame jitter: every key is a place and a look point, and the engine paces the curve by time so
// the speed carries through a key. The entrance transit looks INTO the room, so the camera never crosses a doorway
// that shows nothing.

import { cameraPath, type CameraPath } from "raea/camera";
import type { Vec3 } from "./bunker.ts";

export const FOV_DEG = 42;

/** Key frames. Mirrored by scripts/camera_path.py, which reads the same numbers from this file. */
export const CAMERA_KEYS = [
  { at: 0, pos: [4.95, 1.40, -4.75] as Vec3, look: [-0.30, 1.16, 0.10] as Vec3 },
  { at: 60, pos: [3.90, 1.34, -3.55] as Vec3, look: [-0.30, 1.12, 0.08] as Vec3 },
  { at: 120, pos: [3.05, 1.30, -2.65] as Vec3, look: [-0.30, 1.11, 0.06] as Vec3 },
  { at: 150, pos: [2.95, 1.30, -2.55] as Vec3, look: [-0.30, 1.11, 0.06] as Vec3 },
  { at: 215, pos: [3.55, 1.36, -3.20] as Vec3, look: [-0.30, 1.12, 0.06] as Vec3 },
  { at: 300, pos: [3.30, 1.34, -1.60] as Vec3, look: [-0.30, 1.14, 0.10] as Vec3 },
  { at: 330, pos: [5.60, 1.75, -1.60] as Vec3, look: [1.60, 1.20, 0.60] as Vec3 },
  { at: 360, pos: [5.05, 1.70, 0.15] as Vec3, look: [1.10, 1.18, 3.70] as Vec3 },
  { at: 410, pos: [5.00, 1.46, 2.30] as Vec3, look: [1.70, 1.28, 4.20] as Vec3 },
  { at: 450, pos: [2.85, 1.50, 4.62] as Vec3, look: [0.45, 1.16, 2.30] as Vec3 },
  { at: 495, pos: [2.05, 1.52, 4.62] as Vec3, look: [0.10, 1.12, 2.10] as Vec3 },
  { at: 550, pos: [1.85, 1.51, 4.30] as Vec3, look: [-0.12, 1.10, 1.30] as Vec3 },
  { at: 610, pos: [1.40, 1.49, 3.95] as Vec3, look: [-0.28, 1.07, 1.00] as Vec3 },
  { at: 690, pos: [1.22, 1.50, 3.70] as Vec3, look: [-0.30, 1.04, 0.92] as Vec3 },
  { at: 750, pos: [1.30, 1.52, 3.76] as Vec3, look: [-0.30, 1.00, 0.92] as Vec3 },
  { at: 830, pos: [1.58, 1.55, 3.95] as Vec3, look: [-0.30, 0.97, 0.93] as Vec3 },
  { at: 899, pos: [1.86, 1.58, 4.10] as Vec3, look: [-0.30, 0.94, 0.92] as Vec3 },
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
