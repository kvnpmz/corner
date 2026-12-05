// The toy soldiers' rig: a fixed two-bone arm solve that puts both hands on the rifle, a leg chain that folds for the
// crouch and the kneel (feet kept on the ground), and the rifle's exact placement — the same arithmetic gives the
// drawn rifle and its muzzle point, so a flash can never drift off the barrel.
//
// The model is 1.8231 m tall with its origin at the feet and faces +Z at yaw 0. Scale is 1.0 on every frame: the
// soldier only turns and folds at the joints, never stretches.

import type { Vec3 } from "./arena.ts";

export const RIG_HEIGHT = 1.8231;
export const RIG_SCALE = 1;

export type Quat = [number, number, number, number];

export const SHOULDER_R: Vec3 = [-0.2128, 1.3427, 0];
export const SHOULDER_L: Vec3 = [0.2128, 1.3427, 0];
export const UPPER_ARM = 0.255;
export const FORE_ARM = 0.2249;
const ARM_SPAN = UPPER_ARM + FORE_ARM;

const HIPS_Y = 0.9;
const THIGH = 0.43;
const SHIN = 0.38;

/** The rifle: 1.10 m from butt to muzzle, its bore 0.131 m above the mesh origin, modelled along +X. */
export const RIFLE_LEN = 1.1;
export const RIFLE_MODEL_DROP = 0.131;
const GRIP_R = 0.24;
const GRIP_L = 0.36;
const DROP_R = 0.062;
const DROP_L = 0.05;
const HAND_BACK = 0.035;

/** The stock sits at the right shoulder; the barrel runs forward, a touch across the body toward the left hand. */
export const BUTT_LOCAL: Vec3 = [-0.12, 1.275, 0.1];
export const RIFLE_DIR_LOCAL: Vec3 = normalize([0.3, 0, 0.954]);

// --- small vector and quaternion helpers ----------------------------------------------------------------------

export function normalize(v: Vec3): Vec3 {
  const n = Math.hypot(v[0], v[1], v[2]) || 1;
  return [v[0] / n, v[1] / n, v[2] / n];
}

const sub = (a: Vec3, b: Vec3): Vec3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const add = (a: Vec3, b: Vec3): Vec3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a: Vec3, k: number): Vec3 => [a[0] * k, a[1] * k, a[2] * k];
const dot = (a: Vec3, b: Vec3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
export const dist = (a: Vec3, b: Vec3) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);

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
  const d = dot(a, b);
  if (d > 0.999999) return [0, 0, 0, 1];
  if (d < -0.999999) {
    const axis: Vec3 = Math.abs(a[0]) < 0.9 ? [0, -a[2], a[1]] : [-a[2], 0, a[0]];
    const n = Math.hypot(axis[0], axis[1], axis[2]) || 1;
    return [axis[0] / n, axis[1] / n, axis[2] / n, 0];
  }
  const cx = a[1] * b[2] - a[2] * b[1];
  const cy = a[2] * b[0] - a[0] * b[2];
  const cz = a[0] * b[1] - a[1] * b[0];
  return quatNormalize([cx, cy, cz, 1 + d]);
}

const QUAT_ID: Quat = [0, 0, 0, 1];

/** A rotation of `a` radians about X (the axis a leg folds on). */
export function quatX(a: number): Quat {
  return [Math.sin(a / 2), 0, 0, Math.cos(a / 2)];
}

/** A rotation of `a` radians about Y (the axis a body turns on). */
export function quatY(a: number): Quat {
  return [0, Math.sin(a / 2), 0, Math.cos(a / 2)];
}

// --- arm IK ---------------------------------------------------------------------------------------------------

/** Two-bone IK: the shoulder keeps its joint, the wrist reaches `target`, the elbow swings toward `pole`. */
function solveArm(shoulder: Vec3, target: Vec3, restDir: Vec3, pole: Vec3): { upper: Quat; lower: Quat; reach: number } {
  const delta = sub(target, shoulder);
  const raw = Math.hypot(delta[0], delta[1], delta[2]);
  const reach = Math.min(Math.max(raw, Math.abs(UPPER_ARM - FORE_ARM) + 1e-4), ARM_SPAN - 1e-4);
  const u = normalize(delta);
  const cosA = (UPPER_ARM * UPPER_ARM + reach * reach - FORE_ARM * FORE_ARM) / (2 * UPPER_ARM * reach);
  const angle = Math.acos(Math.min(1, Math.max(-1, cosA)));
  let w = sub(pole, mul(u, dot(pole, u)));
  if (Math.hypot(w[0], w[1], w[2]) < 1e-5) w = Math.abs(u[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
  w = normalize(w);
  const elbow = add(shoulder, add(mul(u, Math.cos(angle) * UPPER_ARM), mul(w, Math.sin(angle) * UPPER_ARM)));
  const u1 = normalize(sub(elbow, shoulder));
  const u2 = normalize(sub(target, elbow));
  const upper = quatFromTo(restDir, u1);
  const localSecond = quatRotate(quatConjugate(upper), u2);
  const lower = quatFromTo(restDir, localSecond);
  return { upper, lower, reach: raw };
}

function wristOnRifle(grip: number, drop: number): Vec3 {
  const along = grip - HAND_BACK;
  return [
    BUTT_LOCAL[0] + RIFLE_DIR_LOCAL[0] * along,
    BUTT_LOCAL[1] - drop,
    BUTT_LOCAL[2] + RIFLE_DIR_LOCAL[2] * along,
  ];
}

const R_ARM = solveArm(SHOULDER_R, wristOnRifle(GRIP_R, DROP_R), [-1, 0, 0], [-0.6, -1.0, 0.35]);
const L_ARM = solveArm(SHOULDER_L, wristOnRifle(GRIP_L, DROP_L), [1, 0, 0], [0.9, -1.0, -0.35]);

/** The arm and head rotations: the same on every frame (the soldier holds the rifle; the body turns under it). */
export const ARM_NODES: Record<string, { rotation: Quat }> = {
  RightArm: { rotation: R_ARM.upper },
  RightForeArm: { rotation: R_ARM.lower },
  LeftArm: { rotation: L_ARM.upper },
  LeftForeArm: { rotation: L_ARM.lower },
  Head: { rotation: QUAT_ID },
};

/** Both wrists reach the rifle: the left arm is at its full span (a handguard grip), the right is bent at the elbow. */
export const POSE_FACTS = {
  rigScale: RIG_SCALE,
  rightReach: R_ARM.reach,
  leftReach: L_ARM.reach,
  armSpan: ARM_SPAN,
  rifleLen: RIFLE_LEN,
};

// --- legs -----------------------------------------------------------------------------------------------------

export interface LegPose {
  /** the root's height above the ground is -drop */
  drop: number;
  /** each thigh's angle from straight down (negative: knee forward) and each shin's (positive: ankle back) */
  pR: number;
  wR: number;
  pL: number;
  wL: number;
}

export const STAND: LegPose = { drop: 0, pR: 0, wR: 0, pL: 0, wL: 0 };
/** A deep crouch: knees forward, ankles under the hips, feet flat. */
export const CROUCH: LegPose = { drop: 0.446, pR: -1.15, wR: 1.05, pL: -1.15, wL: 1.05 };
/** One knee down: the left knee on the ground with the shin back, the right foot planted forward. */
export const KNEEL: LegPose = { drop: 0.4, pR: -1.0, wR: 1.08, pL: 0.0, wL: 1.44 };

export function blendLegs(a: LegPose, b: LegPose, t: number): LegPose {
  const k = clamp01(t);
  return {
    drop: a.drop + (b.drop - a.drop) * k,
    pR: a.pR + (b.pR - a.pR) * k,
    wR: a.wR + (b.wR - a.wR) * k,
    pL: a.pL + (b.pL - a.pL) * k,
    wL: a.wL + (b.wL - a.wL) * k,
  };
}

/** Each knee folds by its shin's angle less its thigh's; each foot turns back by its shin's world angle, so it
 *  stays flat on the ground. */
function legNodes(legs: LegPose): Record<string, { rotation: Quat }> {
  return {
    RightUpLeg: { rotation: quatX(legs.pR) },
    RightLeg: { rotation: quatX(legs.wR - legs.pR) },
    RightFoot: { rotation: quatX(-legs.wR) },
    LeftUpLeg: { rotation: quatX(legs.pL) },
    LeftLeg: { rotation: quatX(legs.wL - legs.pL) },
    LeftFoot: { rotation: quatX(-legs.wL) },
  };
}

export function soldierNodes(legs: LegPose): Record<string, { rotation: Quat }> {
  return { ...ARM_NODES, ...legNodes(legs) };
}

// --- the actor in the world -----------------------------------------------------------------------------------

export interface ActorRig {
  /** the model's root (feet) */
  root: Vec3;
  /** the body's yaw, radians (model faces +Z at 0) */
  yaw: number;
  legs: LegPose;
  nodes: Record<string, { rotation: Quat }>;
  /** the rifle mesh's transform */
  rifle: { position: Vec3; rotation: Vec3 };
  /** the bore's exact tip */
  muzzle: Vec3;
}

/** Rotate a local offset by the actor's yaw about Y. */
export function yawRotate(yaw: number, v: Vec3): Vec3 {
  const c = Math.cos(yaw);
  const s = Math.sin(yaw);
  return [v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c];
}

/** The rifle's world placement for a body at `root` turned by `yaw`. The mesh rotation is a pure Y turn, so the
 *  bore offset stays vertical: the muzzle is butt + 1.10 m along the barrel. */
export function rifleFor(root: Vec3, yaw: number): { position: Vec3; rotation: Vec3; muzzle: Vec3; butt: Vec3; dir: Vec3 } {
  const buttLocal = BUTT_LOCAL;
  const dirLocal = RIFLE_DIR_LOCAL;
  const buttWorld = add(root, yawRotate(yaw, buttLocal));
  const dirWorld = yawRotate(yaw, dirLocal);
  const boreCenter = add(buttWorld, mul(dirWorld, RIFLE_LEN / 2));
  const position: Vec3 = [boreCenter[0], boreCenter[1] - RIFLE_MODEL_DROP, boreCenter[2]];
  // world angle of the barrel, then the mesh's +X laid along it: a = theta - pi/2
  const theta = Math.atan2(dirWorld[0], dirWorld[2]);
  const rotation: Vec3 = [0, theta - Math.PI / 2, 0];
  const muzzle = add(buttWorld, mul(dirWorld, RIFLE_LEN));
  return { position, rotation, muzzle, butt: buttWorld, dir: dirWorld };
}

/** A soldier's whole rig for this frame. */
export function actorRig(root: Vec3, yaw: number, legs: LegPose): ActorRig {
  const r = rifleFor(root, yaw);
  return {
    root: [root[0], -legs.drop, root[2]],
    yaw,
    legs,
    nodes: soldierNodes(legs),
    rifle: { position: r.position, rotation: r.rotation },
    muzzle: r.muzzle,
  };
}

/** Where the body's chest sits (the aim target): on the root, at chest height above the folded legs. */
export function chestPoint(root: Vec3, legs: LegPose): Vec3 {
  return [root[0], 1.18 - legs.drop * 0.85, root[2]];
}

/** The body's yaw that turns the rifle's local barrel onto a world direction (the stock rides the right shoulder). */
export function yawToFace(from: Vec3, to: Vec3): number {
  const dx = to[0] - from[0];
  const dz = to[2] - from[2];
  return Math.atan2(dx, dz);
}

const clamp01 = (v: number): number => (v < 0 ? 0 : v > 1 ? 1 : v);
