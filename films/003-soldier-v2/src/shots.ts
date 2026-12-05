// Soldier v2: one continuous camera spline, six beat markers, constant miniature scale.
// Coordinates are raea-native 3D metres, Y up. No sine jitter, no scale-based crouch.
export const W = 720;
export const H = 1280;
export const FPS = 30;
export const TOTAL_FRAMES = 900;
export const SHOT_FRAMES = 150;
export const HERO_HEIGHT = 0.46;

export type Vec3 = [number, number, number];
export type Quat = [number, number, number, number];

export const ACTION_CLIPS = ["walk", "crouch", "aim", "fire"] as const;
export type ActionClip = (typeof ACTION_CLIPS)[number];
export type ClipName = ActionClip | "idle";
export const REQUIRED_IDLE_CLIP: ClipName = "idle";

export interface ClipPose {
  source: "Walk" | "Idle";
  time: number;
  squash: number; // always 1: v2 never squashes object scale for crouch
  nodes: Record<string, Quat>;
  recoil: number;
}

const IDENTITY: Quat = [0, 0, 0, 1];

export function quatEuler(x: number, y: number, z: number): Quat {
  const c1 = Math.cos(x / 2), s1 = Math.sin(x / 2);
  const c2 = Math.cos(y / 2), s2 = Math.sin(y / 2);
  const c3 = Math.cos(z / 2), s3 = Math.sin(z / 2);
  return [
    s1 * c2 * c3 + c1 * s2 * s3,
    c1 * s2 * c3 - s1 * c2 * s3,
    c1 * c2 * s3 + s1 * s2 * c3,
    c1 * c2 * c3 - s1 * s2 * s3,
  ];
}

const AIM_NODES: Record<string, Quat> = {
  LeftArm: quatEuler(-0.14, -1.30, 0.05),
  LeftForeArm: quatEuler(0, -0.22, 0),
  RightArm: quatEuler(0.10, 1.24, -0.05),
  RightForeArm: quatEuler(0, 0.20, 0),
  Spine2: quatEuler(-0.04, 0, 0),
};
const CROUCH_NODES: Record<string, Quat> = {
  LeftArm: quatEuler(0, -0.22, 0),
  RightArm: quatEuler(0, 0.22, 0),
  Spine: quatEuler(0.16, 0, 0),
  Head: quatEuler(-0.05, 0, 0),
};

export function clipPose(clip: ClipName, time: number, firePulse = 0): ClipPose {
  switch (clip) {
    case "walk":
      return { source: "Walk", time, squash: 1, nodes: {}, recoil: 0 };
    case "crouch":
      return { source: "Walk", time: time * 0.62, squash: 1, nodes: CROUCH_NODES, recoil: 0 };
    case "aim":
      return { source: "Idle", time: 0, squash: 1, nodes: AIM_NODES, recoil: 0 };
    case "fire":
      return { source: "Idle", time: 0, squash: 1, nodes: AIM_NODES, recoil: -0.055 * firePulse };
    case "idle":
      return { source: "Idle", time, squash: 1, nodes: { Head: IDENTITY }, recoil: 0 };
  }
}

export interface ActorState {
  position: Vec3;
  heading: number;
  clip: ClipName;
  time: number;
  firePulse: number;
}

export interface KeyLight {
  position: Vec3;
  target: Vec3;
  color: string;
  lux: number;
}

export interface ShotState {
  shot: number;
  local: number;
  cameraPosition: Vec3;
  cameraAim: Vec3;
  blue: ActorState;
  red: ActorState;
  key: KeyLight;
  ambientColor: string;
  ambientNits: number;
  flash: number;
  spark: number;
}

const clamp01 = (v: number): number => Math.max(0, Math.min(1, v));
const smooth = (v: number): number => {
  const t = clamp01(v);
  return t * t * (3 - 2 * t);
};
const mix = (a: number, b: number, t: number): number => a + (b - a) * t;
const mix3 = (a: Vec3, b: Vec3, t: number): Vec3 => [
  mix(a[0], b[0], t), mix(a[1], b[1], t), mix(a[2], b[2], t),
];

function catmull(points: readonly Vec3[], u: number): Vec3 {
  const last = points.length - 1;
  const s = clamp01(u) * last;
  const i = Math.min(last - 1, Math.floor(s));
  const t = s - i;
  const p0 = points[Math.max(0, i - 1)];
  const p1 = points[i];
  const p2 = points[i + 1];
  const p3 = points[Math.min(last, i + 2)];
  const t2 = t * t;
  const t3 = t2 * t;
  const out: Vec3 = [0, 0, 0];
  for (let k = 0; k < 3; k += 1) {
    out[k] = 0.5 * (
      2 * p1[k] +
      (-p0[k] + p2[k]) * t +
      (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2 +
      (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3
    );
  }
  return out;
}

/** One spline through the six beat positions; no cuts and no sine jitter. */
const CAMERA_KEYS: readonly Vec3[] = [
  [1.15, 0.88, -1.05],  // C0 entrance
  [1.70, 1.02, 0.75],   // B1 low doorway glide
  [3.00, 1.18, 2.75],   // B2 past first crate
  [2.90, 1.34, 4.15],   // B3 arc around crate
  [3.25, 1.46, 6.30],   // B4 cover lane
  [0.45, 1.42, 9.00],   // B5 push toward red
  [-0.45, 1.36, 9.50],  // B6 panel insert
];

const BLUE_START: Vec3 = [-1.60, 0, 1.70];
const BLUE_MID: Vec3 = [-1.50, 0, 2.60];
const BLUE_END: Vec3 = [-1.40, 0, 3.55];
const RED_POSITION: Vec3 = [-1.00, 0, 11.80];
const PANEL_AIM: Vec3 = [-1.90, 0.98, 13.30];

const AIM_KEYS: readonly Vec3[] = [
  [BLUE_START[0], 0.25, BLUE_START[2]],
  [BLUE_MID[0], 0.27, BLUE_MID[2]],
  [BLUE_MID[0] + 0.08, 0.29, BLUE_MID[2] + 0.25],
  [BLUE_MID[0], 0.27, BLUE_MID[2] + 0.12],
  [BLUE_END[0], 0.27, BLUE_END[2]],
  [RED_POSITION[0], 0.27, RED_POSITION[2]],
  PANEL_AIM,
];

function fireEnvelope(local: number, start: number, end: number): number {
  if (local < start || local > end) return 0;
  const p = (local - start) / (end - start);
  return clamp01(smooth(p / 0.18) * Math.exp(-2.6 * p));
}

/** Pure state for every frame 0..899. */
export function shotState(frame: number): ShotState {
  const f = Math.max(0, Math.min(TOTAL_FRAMES - 1, Math.floor(frame)));
  const shot = Math.min(5, Math.floor(f / SHOT_FRAMES));
  const local = f - shot * SHOT_FRAMES;
  const u = f / (TOTAL_FRAMES - 1);

  const cameraPosition = catmull(CAMERA_KEYS, u);
  let cameraAim = catmull(AIM_KEYS, u);
  if (shot === 4) {
    // B5 resolves onto the stationary red figure early in the push.
    cameraAim = mix3(AIM_KEYS[4], AIM_KEYS[5], smooth((local - 2) / 12));
  }
  if (shot === 5) {
    // The red figure is held first; the panel tighten follows it.
    cameraAim = mix3(AIM_KEYS[5], PANEL_AIM, smooth((local - 14) / 62));
  }

  let bluePosition: Vec3 = BLUE_MID;
  let blueClip: ClipName = "aim";
  let flash = 0;
  if (shot === 0) {
    const step = smooth((local - 8) / 70);
    bluePosition = mix3(BLUE_START, BLUE_MID, step);
    blueClip = local < 84 ? "walk" : "idle";
  } else if (shot === 1 || shot === 2) {
    bluePosition = BLUE_MID;
    blueClip = shot === 1 ? "aim" : local >= 12 && local <= 34 ? "fire" : "aim";
    if (shot === 2) flash = fireEnvelope(local, 12, 34);
  } else if (shot === 3) {
    const step = smooth((local - 20) / 85);
    bluePosition = mix3(BLUE_MID, BLUE_END, step);
    blueClip = local < 105 ? (local >= 50 && local < 86 ? "crouch" : "walk") : "idle";
  } else {
    bluePosition = BLUE_END;
    blueClip = "idle";
  }

  const blueHeading = 0.015;
  return {
    shot,
    local,
    cameraPosition,
    cameraAim,
    blue: {
      position: bluePosition,
      heading: blueHeading,
      clip: blueClip,
      time: local / FPS + shot * 0.37,
      firePulse: flash,
    },
    red: {
      position: RED_POSITION,
      heading: Math.PI,
      clip: "idle",
      time: 0,
      firePulse: 0,
    },
    key: {
      position: [3.60, 2.95, 5.20],
      target: [0.00, 0.55, 7.20],
      color: "#DCE8F2",
      lux: 26000,
    },
    ambientColor: "#AFC7D8",
    ambientNits: 900,
    flash,
    spark: flash,
  };
}

export const SPEC_STILL_FRAMES = [15, 165, 315, 465, 615, 885] as const;
