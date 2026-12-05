// The soldier's rig, its arm pose solved once, and the rifle's place in the world. Constant scale, no squash,
// no per-frame object scaling: the pose is a set of joint rotations computed from two-bone IK, and the rifle is a
// rigid body whose muzzle point is the same pure function of the actor's offset that the mesh is drawn with.

import type { Vec3 } from "./bunker.ts";

export type Quat = [number, number, number, number];

/** The blue soldier model is authored at 1.8231 m; it is drawn at 1.0 of that, every frame. */
export const RIG_HEIGHT = 1.8231;
export const RIG_SCALE = 1;

/** Where the soldier stands: on the sunken firing floor, 0.38 m behind the wall's inner face. */
export const ACTOR_POS: Vec3 = [-0.30, -0.32, 0.78];
/** Turned to face the slit (the model faces +Z at yaw 0), bladed so his left hand reaches the handguard. */
export const ACTOR_YAW = Math.PI - 0.50;

/** Shoulder joints in the model's own frame (bind pose: arms straight out along ±X at 1.3427 m). */
export const SHOULDER_R: Vec3 = [-0.2128, 1.3427, 0];
export const SHOULDER_L: Vec3 = [0.2128, 1.3427, 0];
export const UPPER_ARM = 0.2550;
export const FORE_ARM = 0.2249;

/** The rifle: a bolt-action 1.10 m long, its butt at the right shoulder, its barrel through the slit.
 *  Model local +X is the muzzle; turning it by RIFLE_YAW about Y lays it along the world's -Z. */
export const RIFLE_BUTT: Vec3 = [-0.16, 1.05, 0.84];
export const RIFLE_MUZZLE: Vec3 = [-0.29, 1.09, -0.26];
export const RIFLE_HALF = 0.55;
const RIFLE_DIR: Vec3 = [
  RIFLE_MUZZLE[0] - RIFLE_BUTT[0],
  RIFLE_MUZZLE[1] - RIFLE_BUTT[1],
  RIFLE_MUZZLE[2] - RIFLE_BUTT[2],
];
const RIFLE_LEN = Math.hypot(...RIFLE_DIR);
const RIFLE_HAT: Vec3 = [RIFLE_DIR[0] / RIFLE_LEN, RIFLE_DIR[1] / RIFLE_LEN, RIFLE_DIR[2] / RIFLE_LEN];
export const RIFLE_YAW = Math.atan2(-RIFLE_HAT[2], RIFLE_HAT[0]);
export const RIFLE_CENTER: Vec3 = [
  (RIFLE_BUTT[0] + RIFLE_MUZZLE[0]) / 2,
  (RIFLE_BUTT[1] + RIFLE_MUZZLE[1]) / 2,
  (RIFLE_BUTT[2] + RIFLE_MUZZLE[2]) / 2,
];

/** Where each hand's wrist sits on the rifle, measured from the butt along the barrel. */
const RIGHT_GRIP_FROM_BUTT = 0.24;
const LEFT_GRIP_FROM_BUTT = 0.46;
const RIGHT_HAND_DROP = 0.11;
const LEFT_HAND_DROP = 0.10;
const HAND_BACK = 0.05;

function onRifle(fromButt: number, drop: number, back: number): Vec3 {
  return [
    RIFLE_BUTT[0] + RIFLE_HAT[0] * (fromButt - back),
    RIFLE_BUTT[1] + RIFLE_HAT[1] * (fromButt - back) - drop,
    RIFLE_BUTT[2] + RIFLE_HAT[2] * (fromButt - back),
  ];
}

/** Wrist targets in world coordinates. */
export const WRIST_R_WORLD: Vec3 = onRifle(RIGHT_GRIP_FROM_BUTT, RIGHT_HAND_DROP, HAND_BACK);
export const WRIST_L_WORLD: Vec3 = onRifle(LEFT_GRIP_FROM_BUTT, LEFT_HAND_DROP, HAND_BACK);

/** World offsets into the model's own frame, which is turned by ACTOR_YAW about the actor's root. */
function toLocal(p: Vec3): Vec3 {
  const dx = p[0] - ACTOR_POS[0];
  const dz = p[2] - ACTOR_POS[2];
  const c = Math.cos(-ACTOR_YAW);
  const s = Math.sin(-ACTOR_YAW);
  return [dx * c + dz * s, p[1] - ACTOR_POS[1], -dx * s + dz * c];
}

// --- quaternion helpers ---------------------------------------------------------------------------------------

export function quatNormalize(q: Quat): Quat {
  const n = Math.hypot(q[0], q[1], q[2], q[3]) || 1;
  return [q[0] / n, q[1] / n, q[2] / n, q[3] / n];
}

export function quatMul(a: Quat, b: Quat): Quat {
  return [
    a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1],
    a[3] * b[1] + a[1] * b[3] + a[2] * b[0] - a[0] * b[2],
    a[3] * b[2] + a[2] * b[3] + a[0] * b[1] - a[1] * b[0],
    a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2],
  ];
}

export function quatConjugate(q: Quat): Quat {
  return [-q[0], -q[1], -q[2], q[3]];
}

export function quatRotate(q: Quat, v: Vec3): Vec3 {
  const [x, y, z, w] = q;
  const ix = w * v[0] + y * v[2] - z * v[1];
  const iy = w * v[1] + z * v[0] - x * v[2];
  const iz = w * v[2] + x * v[1] - y * v[0];
  const iw = -x * v[0] - y * v[1] - z * v[2];
  return [
    ix * w + iw * -x + iy * -z - iz * -y,
    iy * w + iw * -y + iz * -x - ix * -z,
    iz * w + iw * -z + ix * -y - iy * -x,
  ];
}

/** The shortest rotation that takes unit vector a to unit vector b. */
export function quatFromTo(a: Vec3, b: Vec3): Quat {
  const d = a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  if (d > 0.999999) return [0, 0, 0, 1];
  if (d < -0.999999) {
    // opposite: turn half a circle about any axis square to a
    const axis: Vec3 = Math.abs(a[0]) < 0.9 ? [0, -a[2], a[1]] : [-a[2], 0, a[0]];
    const n = Math.hypot(...axis);
    return [axis[0] / n, axis[1] / n, axis[2] / n, 0];
  }
  const cx = a[1] * b[2] - a[2] * b[1];
  const cy = a[2] * b[0] - a[0] * b[2];
  const cz = a[0] * b[1] - a[1] * b[0];
  const q: Quat = [cx, cy, cz, 1 + d];
  return quatNormalize(q);
}

const sub = (a: Vec3, b: Vec3): Vec3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const add = (a: Vec3, b: Vec3): Vec3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const scale = (a: Vec3, k: number): Vec3 => [a[0] * k, a[1] * k, a[2] * k];
const norm = (a: Vec3): Vec3 => {
  const n = Math.hypot(...a) || 1;
  return [a[0] / n, a[1] / n, a[2] / n];
};
const dot = (a: Vec3, b: Vec3): number => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

/** Two-bone IK: the shoulder keeps its joint, the wrist reaches `target`, the elbow swings toward `pole`. */
function solveArm(shoulder: Vec3, target: Vec3, restDir: Vec3, pole: Vec3): { upper: Quat; lower: Quat } {
  const delta = sub(target, shoulder);
  const raw = Math.hypot(...delta);
  const reach = Math.min(Math.max(raw, Math.abs(UPPER_ARM - FORE_ARM) + 1e-4), UPPER_ARM + FORE_ARM - 1e-4);
  const u = norm(delta);
  const cosA = (UPPER_ARM * UPPER_ARM + reach * reach - FORE_ARM * FORE_ARM) / (2 * UPPER_ARM * reach);
  const angle = Math.acos(Math.min(1, Math.max(-1, cosA)));
  // the elbow's swing plane: the pole, made square to the shoulder-to-wrist line
  let w = sub(pole, scale(u, dot(pole, u)));
  if (Math.hypot(...w) < 1e-5) w = Math.abs(u[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
  w = norm(w);
  const elbow = add(shoulder, add(scale(u, Math.cos(angle) * UPPER_ARM), scale(w, Math.sin(angle) * UPPER_ARM)));
  const u1 = norm(sub(elbow, shoulder));
  const u2 = norm(sub(target, elbow));
  const upper = quatFromTo(restDir, u1);
  const localSecond = quatRotate(quatConjugate(upper), u2);
  const lower = quatFromTo(restDir, localSecond);
  return { upper, lower };
}

const R_ARM = solveArm(
  SHOULDER_R,
  toLocal(WRIST_R_WORLD),
  [-1, 0, 0],
  [-0.6, -1.0, 0.35],
);
const L_ARM = solveArm(
  SHOULDER_L,
  toLocal(WRIST_L_WORLD),
  [1, 0, 0],
  [0.9, -1.0, -0.35],
);

/** The joint rotations the model is drawn with, every frame: constant, because the soldier only settles. */
export const SOLDIER_NODES: Record<string, { rotation: Quat }> = {
  RightArm: { rotation: R_ARM.upper },
  RightForeArm: { rotation: R_ARM.lower },
  LeftArm: { rotation: L_ARM.upper },
  LeftForeArm: { rotation: L_ARM.lower },
  Spine2: { rotation: [0, 0, 0, 1] },
  Head: { rotation: [0, 0, 0, 1] },
};

/** The mesh's origin sits on the underside of the stock, 0.09 m below the bore the rifle line names. */
const RIFLE_MODEL_DROP = 0.09;

/** The rifle's transform for an actor offset (recoil and settle move soldier and rifle together). */
export function rifleTransform(offset: Vec3): { position: Vec3; rotation: Vec3 } {
  return {
    position: [
      RIFLE_CENTER[0] + offset[0],
      RIFLE_CENTER[1] - RIFLE_MODEL_DROP + offset[1],
      RIFLE_CENTER[2] + offset[2],
    ],
    rotation: [0, RIFLE_YAW, 0],
  };
}

/** The exact point the flash starts from: the barrel's muzzle, moved with the rifle. */
export function muzzlePoint(offset: Vec3): Vec3 {
  return [RIFLE_MUZZLE[0] + offset[0], RIFLE_MUZZLE[1] + offset[1], RIFLE_MUZZLE[2] + offset[2]];
}

/** Where the flash sits inside the slit's aperture when the rifle recoils 2 cm: still inside, checked by the gates. */
export const MUZZLE_AT_REST: Vec3 = RIFLE_MUZZLE;

/** Sanity numbers the gates read: both wrists reachable, both hands behind the wall's inner face. */
export const POSE_FACTS = {
  rigScale: RIG_SCALE,
  rightReach: Math.hypot(...sub(toLocal(WRIST_R_WORLD), SHOULDER_R)),
  leftReach: Math.hypot(...sub(toLocal(WRIST_L_WORLD), SHOULDER_L)),
  armSpan: UPPER_ARM + FORE_ARM,
  rightHandZ: WRIST_R_WORLD[2],
  leftHandZ: WRIST_L_WORLD[2],
  rootBehindInnerFace: ACTOR_POS[2] - 0.40,
  rifleLen: RIFLE_LEN,
};
