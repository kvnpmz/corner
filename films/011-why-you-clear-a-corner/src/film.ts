// The film: blue walks up to the corner of the compound wall, hugs it once, backs off, and swings wide around
// it — the enemy's rifle is zeroed on the corner's mouth the whole time. Every frame is a pure function of the
// frame number: the blocking comes from scene.json's keys, the camera from its cameraKeys, the captions from
// the measured voice in src/timing.ts.

import { cameraPath, type CameraPath } from "raea/camera";
import { SCENE as structure } from "./sceneData.ts";
import { AIM_POINT, BOXES, aabbDistance, beamThrough, insideBox, type Vec3 } from "./set.ts";
import {
  CROUCH,
  KNEEL,
  RIG_HEIGHT,
  STAND,
  actorRig,
  blendLegs,
  chestPoint,
  type ActorRig,
  type LegPose,
} from "./pose.ts";
import { BEATS, CAPTIONS, FPS, SPEECH, TOTAL_FRAMES, TOTAL_SECONDS } from "./timing.ts";

export { FPS, TOTAL_FRAMES };

const S = structure as unknown as {
  cameraKeys: { at: number; pos: Vec3; look: Vec3 }[];
  blocking: { blue: [number, number, number, number, string][]; red: [number, number, number, number, string][] };
};

const clamp01 = (v: number): number => (v < 0 ? 0 : v > 1 ? 1 : v);
const smooth = (t: number): number => {
  const x = clamp01(t);
  return x * x * (3 - 2 * x);
};
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const lerp3 = (a: Vec3, b: Vec3, t: number): Vec3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];

/** angles close the short way round */
function lerpAngle(a: number, b: number, t: number): number {
  let d = ((b - a + Math.PI) % (2 * Math.PI)) - Math.PI;
  if (d < -Math.PI) d += 2 * Math.PI;
  return a + d * clamp01(t);
}

const LEGS: Record<string, LegPose> = { stand: STAND, crouch: CROUCH, kneel: KNEEL };

type Key = { at: number; pos: Vec3; yaw: number; legs: LegPose };

function keysOf(list: [number, number, number, number, string][]): Key[] {
  return list.map(([at, x, z, yawDeg, legs]) => ({
    at,
    pos: [x, 0, z] as Vec3,
    yaw: (yawDeg * Math.PI) / 180,
    legs: LEGS[legs] ?? STAND,
  }));
}

function sample(keys: Key[], frame: number): Key {
  const f = Math.max(0, Math.min(TOTAL_FRAMES - 1, frame));
  if (f <= keys[0].at) return keys[0];
  for (let i = 0; i < keys.length - 1; i++) {
    const a = keys[i];
    const b = keys[i + 1];
    if (f <= b.at) {
      const t = smooth((f - a.at) / (b.at - a.at));
      return { at: f, pos: lerp3(a.pos, b.pos, t), yaw: lerpAngle(a.yaw, b.yaw, t), legs: blendLegs(a.legs, b.legs, t) };
    }
  }
  return keys[keys.length - 1];
}

const BLUE_KEYS = keysOf(S.blocking.blue);
const RED_KEYS = keysOf(S.blocking.red);

export function blueAt(frame: number): Key {
  return sample(BLUE_KEYS, frame);
}

export function blueRig(frame: number): ActorRig {
  const k = blueAt(frame);
  return actorRig(k.pos, k.yaw, k.legs);
}

// --- the enemy: fixed, and zeroed on the corner's mouth -------------------------------------------------------

const RED = RED_KEYS[0];
export const RED_ROOT: Vec3 = RED.pos;

/** the rifle's barrel sits 17.5 degrees across the body, so the body turns that much off the aim line */
const BODY_OFFSET = Math.atan2(0.3, 0.954);

export function redYaw(): number {
  return Math.atan2(AIM_POINT[0] - RED_ROOT[0], AIM_POINT[2] - RED_ROOT[2]) - BODY_OFFSET;
}

export function redRig(): ActorRig {
  return actorRig(RED_ROOT, redYaw(), STAND);
}

export interface BeamState {
  from: Vec3;
  end: Vec3;
  blocked: boolean;
  by: string | null;
  target: Vec3;
}

/** The rod from red's muzzle to the corner's mouth, stopped by the first solid if one is in the way. */
export function beamAt(): BeamState {
  const red = redRig();
  const hit = beamThrough(red.muzzle, AIM_POINT, BOXES);
  return { from: red.muzzle, end: hit.end, blocked: hit.blocked, by: hit.by, target: AIM_POINT };
}

// --- the camera: one continuous move -------------------------------------------------------------------------

export const FOV_DEG = 45.5;

export const CAMERA_KEYS = S.cameraKeys.map((k) => ({ at: k.at, pos: k.pos, look: k.look, fov: FOV_DEG }));

export const path: CameraPath = cameraPath(CAMERA_KEYS);

export function cameraAt(frame: number) {
  return path.at(frame);
}

export function cameraProps(frame: number) {
  return path.camera(frame);
}

// --- captions -------------------------------------------------------------------------------------------------

export interface Caption {
  from: number;
  to: number;
  text: string;
  beat: number;
}

/** Each fragment's window: its share of the beat's spoken words, held to the next fragment. A caption is on
 *  every delivered frame, from frame 0 to the last. */
export const CAPTIONS_WINDOWS: Caption[] = (() => {
  const out: Caption[] = [];
  CAPTIONS.forEach((frags, beat) => {
    const [t0, t1] = SPEECH[beat] ?? BEATS[beat];
    const words = frags.map((s) => s.split(" ").length);
    const total = words.reduce((a, b) => a + b, 0) || 1;
    let t = t0;
    frags.forEach((text, i) => {
      const start = t;
      t += ((t1 - t0) * words[i]) / total;
      const end = i === frags.length - 1 ? Math.max(t1, (BEATS[beat]?.[1] ?? t1)) : t;
      out.push({ from: Math.round(start * FPS), to: Math.round(end * FPS), text, beat });
    });
  });
  out[0].from = 0;
  for (let i = 0; i < out.length - 1; i++) out[i].to = out[i + 1].from;
  out[out.length - 1].to = TOTAL_FRAMES;
  return out;
})();

export function captionAt(frame: number): Caption | null {
  const f = Math.max(0, Math.min(TOTAL_FRAMES - 1, frame));
  let found: Caption | null = null;
  for (const c of CAPTIONS_WINDOWS) {
    if (f >= c.from) found = c;
    else break;
  }
  return found && f < found.to ? found : null;
}

// --- the whole shot -------------------------------------------------------------------------------------------

export interface ShotState {
  frame: number;
  blue: ActorRig;
  red: ActorRig;
  beam: BeamState;
  caption: Caption | null;
}

export function shotState(frame: number): ShotState {
  const f = Math.max(0, Math.min(TOTAL_FRAMES - 1, frame));
  return { frame: f, blue: blueRig(f), red: redRig(), beam: beamAt(), caption: captionAt(f) };
}

// --- the checks that must hold on every frame -----------------------------------------------------------------

/** project a world point through the camera at a frame: [x px, y px, depth m] on the delivered frame */
export function projectAt(p: Vec3, frame: number, width = 1080, height = 1920): [number, number, number] {
  const cam = cameraAt(frame);
  const eye = cam.pos;
  const fwd: Vec3 = [cam.look[0] - eye[0], cam.look[1] - eye[1], cam.look[2] - eye[2]];
  const fl = Math.hypot(fwd[0], fwd[1], fwd[2]);
  const f: Vec3 = [fwd[0] / fl, fwd[1] / fl, fwd[2] / fl];
  const r: Vec3 = [f[1] * 0 - f[2] * 1, f[2] * 0 - f[0] * 0, f[0] * 1 - f[1] * 0];
  const rl = Math.hypot(r[0], r[1], r[2]);
  r[0] /= rl;
  r[1] /= rl;
  r[2] /= rl;
  const u: Vec3 = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]];
  const d: Vec3 = [p[0] - eye[0], p[1] - eye[1], p[2] - eye[2]];
  const z = d[0] * f[0] + d[1] * f[1] + d[2] * f[2];
  const x = d[0] * r[0] + d[1] * r[1] + d[2] * r[2];
  const y = d[0] * u[0] + d[1] * u[1] + d[2] * u[2];
  const tanv = Math.tan((FOV_DEG * Math.PI) / 360);
  return [width / 2 + (x / (z * tanv * (width / height))) * (width / 2), height / 2 - (y / (z * tanv)) * (height / 2), z];
}

export const FRAME_FACTS = (() => {
  let minFrac = Infinity;
  let maxFrac = 0;
  let minFracAt = 0;
  let maxFracAt = 0;
  let minSubject = Infinity;
  let minSubjectAt = 0;
  let minBodyClear = Infinity;
  let bodyClearAt = 0;
  for (let f = 0; f < TOTAL_FRAMES; f++) {
    const blue = blueRig(f);
    const red = redRig();
    for (const rig of [blue, red]) {
      const feet = projectAt([rig.root[0], 0, rig.root[2]], f);
      const head = projectAt([rig.root[0], RIG_HEIGHT, rig.root[2]], f);
      const frac = (feet[1] - head[1]) / 1920;
      if (frac < minFrac) {
        minFrac = frac;
        minFracAt = f;
      }
      if (frac > maxFrac) {
        maxFrac = frac;
        maxFracAt = f;
      }
      const eye = projectAt([rig.root[0], 1.1, rig.root[2]], f);
      if (eye[2] < minSubject) {
        minSubject = eye[2];
        minSubjectAt = f;
      }
      const chest = chestPoint(rig.root, rig.legs);
      for (const b of BOXES) {
        const dd = aabbDistance(chest, b);
        if (dd < minBodyClear) {
          minBodyClear = dd;
          bodyClearAt = f;
        }
      }
    }
    const beam = beamAt();
    for (const q of [beam.from, beam.end]) {
      for (const b of BOXES) {
        if (insideBox(q, b)) throw new Error(`film: the beam's end is inside ${b.name} at frame ${f}`);
      }
    }
  }
  if (minFrac < 0.1 || maxFrac > 0.16) {
    throw new Error(`film: a soldier reads at ${(minFrac * 100).toFixed(1)}%..${(maxFrac * 100).toFixed(1)}% of frame height (10-16% required)`);
  }
  if (minSubject < 3.0) throw new Error(`film: the camera comes within ${minSubject.toFixed(2)} m of a soldier at frame ${minSubjectAt}`);
  if (minBodyClear < 0.3) throw new Error(`film: a soldier's chest comes within ${minBodyClear.toFixed(2)} m of a solid at frame ${bodyClearAt}`);
  return {
    minFrameFraction: minFrac,
    maxFrameFraction: maxFrac,
    minFrameFractionAt: minFracAt,
    maxFrameFractionAt: maxFracAt,
    minSubjectDistance: minSubject,
    minBodyClearance: minBodyClear,
    bodyClearanceAt: bodyClearAt,
    seconds: TOTAL_SECONDS,
  };
})();

export const CAMERA_FACTS = (() => {
  const lurch = path.check();
  if (lurch.length > 0) throw new Error(`camera: ${lurch.join(" ")}`);
  let minClear = Infinity;
  let minClearAt = 0;
  let minStep = Infinity;
  let maxStep = 0;
  let prev: Vec3 | null = null;
  for (let f = 0; f < TOTAL_FRAMES; f++) {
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
      minStep = Math.min(minStep, step);
      maxStep = Math.max(maxStep, step);
    }
    prev = pos;
  }
  if (minClear < 0.4) throw new Error(`camera: ${minClear.toFixed(2)} m from a solid at frame ${minClearAt}`);
  return { minBoxClearance: minClear, minBoxClearanceAt: minClearAt, minStep, maxStep };
})();
