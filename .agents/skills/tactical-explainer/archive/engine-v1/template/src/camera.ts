// One continuous moving camera across all 1170 frames. The visual language is fixed: a high
// three-quarter tactical view, no cuts, no handheld noise. Each episode picks a camera preset
// (A/B/C); mirroring the staging also mirrors the path, so consecutive films do not repeat the frame.

import { cameraPath, type CameraPath } from "raea/camera";
import { aabbDistance, BOXES, mirrorVec, orbitVec, type Vec3 } from "./arena.ts";
import { VARIANT } from "./variant.ts";

interface Key {
  at: number;
  pos: Vec3;
  look: Vec3;
}

const PRESETS: Record<string, { fov: number; keys: Key[] }> = {
  A: {
    fov: 45.5,
    keys: [
      { at: 0, pos: [1.4, 9.6, 13.8], look: [0.0, 0.2, -0.2] },
      { at: 195, pos: [1.9, 9.5, 13.5], look: [0.15, 0.2, -0.4] },
      { at: 390, pos: [2.5, 9.3, 13.1], look: [0.3, 0.2, -0.6] },
      { at: 585, pos: [3.1, 9.1, 12.7], look: [0.45, 0.25, -0.8] },
      { at: 780, pos: [3.0, 9.2, 12.8], look: [0.45, 0.25, -0.75] },
      { at: 975, pos: [2.3, 9.4, 13.2], look: [0.25, 0.2, -0.45] },
      { at: 1170, pos: [1.7, 9.6, 13.6], look: [0.1, 0.2, -0.25] },
    ],
  },
  B: {
    fov: 45.5,
    keys: [
      { at: 0, pos: [1.0, 9.7, 13.6], look: [0.0, 0.15, -0.3] },
      { at: 195, pos: [1.6, 9.6, 13.3], look: [0.15, 0.15, -0.45] },
      { at: 390, pos: [2.3, 9.4, 12.9], look: [0.3, 0.15, -0.65] },
      { at: 585, pos: [3.0, 9.2, 12.5], look: [0.4, 0.2, -0.85] },
      { at: 780, pos: [2.9, 9.3, 12.6], look: [0.4, 0.2, -0.8] },
      { at: 975, pos: [2.1, 9.5, 13.0], look: [0.2, 0.15, -0.5] },
      { at: 1170, pos: [1.4, 9.7, 13.4], look: [0.05, 0.15, -0.3] },
    ],
  },
  C: {
    fov: 46.5,
    keys: [
      { at: 0, pos: [0.2, 8.7, 13.0], look: [0.0, 0.25, -0.2] },
      { at: 195, pos: [0.9, 8.6, 12.7], look: [0.2, 0.25, -0.45] },
      { at: 390, pos: [1.8, 8.4, 12.3], look: [0.4, 0.25, -0.7] },
      { at: 585, pos: [2.7, 8.2, 11.9], look: [0.55, 0.3, -0.95] },
      { at: 780, pos: [2.6, 8.3, 12.0], look: [0.55, 0.3, -0.9] },
      { at: 975, pos: [1.5, 8.5, 12.5], look: [0.3, 0.25, -0.55] },
      { at: 1170, pos: [0.6, 8.7, 12.9], look: [0.1, 0.25, -0.3] },
    ],
  },
};

const chosen = PRESETS[VARIANT.camera] ?? PRESETS.A;

export const FOV_DEG = chosen.fov;

export const CAMERA_KEYS = chosen.keys.map((k) => ({
  at: k.at,
  pos: orbitVec(mirrorVec(k.pos)),
  look: orbitVec(mirrorVec(k.look)),
}));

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
