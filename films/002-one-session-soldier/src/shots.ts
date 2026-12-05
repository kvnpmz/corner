// Frozen six-shot table and the only authorised clip kit.
// Coordinates are raea-native 3D metres, Y up. Screen-right for a camera facing +Z is world -X.
export const W = 720;
export const H = 1280;
export const FPS = 30;
export const TOTAL_FRAMES = 900;
export const SHOT_FRAMES = 150;
export const HERO_HEIGHT = 1.823;

export type Vec3 = [number, number, number];
export type Quat = [number, number, number, number];

/** Exactly four action clips. `idle` below is the rig's required fifth hold. */
export const ACTION_CLIPS = ["walk", "crouch", "aim", "fire"] as const;
export type ActionClip = (typeof ACTION_CLIPS)[number];
export type ClipName = ActionClip | "idle";
export const REQUIRED_IDLE_CLIP: ClipName = "idle";

export interface ClipPose {
  /** the glTF clip that drives the skeleton */
  source: "Walk" | "Idle";
  /** seconds into that source clip */
  time: number;
  /** vertical squash, never negative: crouch is 0.78, every other clip is 1 */
  squash: number;
  /** joint rotations, by the rig's own glTF node names */
  nodes: Record<string, Quat>;
  /** short recoil translation along the facing axis */
  recoil: number;
}

const IDENTITY: Quat = [0, 0, 0, 1];

/** Euler XYZ in radians to the quaternion order raea's `nodes` prop takes. */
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

/** Both hands come up onto the rifle; authoring only, no new source clip. */
const AIM_NODES: Record<string, Quat> = {
  LeftArm: quatEuler(-0.12, -1.34, 0.05),
  LeftForeArm: quatEuler(0, -0.24, 0),
  RightArm: quatEuler(0.08, 1.28, -0.05),
  RightForeArm: quatEuler(0, 0.22, 0),
  Spine2: quatEuler(-0.04, 0, 0),
};
const CROUCH_NODES: Record<string, Quat> = {
  LeftArm: quatEuler(0, -0.25, 0),
  RightArm: quatEuler(0, 0.25, 0),
  Spine: quatEuler(0.10, 0, 0),
};

/** The clip kit: four action clips plus the rig's required idle hold. */
export function clipPose(clip: ClipName, time: number, firePulse = 0): ClipPose {
  switch (clip) {
    case "walk":
      return { source: "Walk", time, squash: 1, nodes: {}, recoil: 0 };
    case "crouch":
      return { source: "Walk", time: time * 0.72, squash: 0.78, nodes: CROUCH_NODES, recoil: 0 };
    case "aim":
      return { source: "Idle", time: 0, squash: 1, nodes: AIM_NODES, recoil: 0 };
    case "fire":
      return { source: "Idle", time: 0, squash: 1, nodes: AIM_NODES, recoil: -0.075 * firePulse };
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

/** A fire beat: three short flashes inside a shot, zero outside. */
function fireEnvelope(t: number, start: number, end: number): number {
  if (t < start || t > end) return 0;
  const p = (t - start) / (end - start);
  const strike = Math.exp(-p * 7.0);
  const flicker = 0.82 + 0.18 * Math.sin(t * 2.7);
  return Math.min(1, strike * flicker);
}

const RED_POSITION: Vec3 = [0, 0, 16.45];

/** Pure state for any frame 0..899. No clock, no random, no hidden state. */
export function shotState(frame: number): ShotState {
  const f = Math.max(0, Math.min(TOTAL_FRAMES - 1, Math.floor(frame)));
  const shot = Math.min(5, Math.floor(f / SHOT_FRAMES));
  const local = f - shot * SHOT_FRAMES;
  const t = local / (SHOT_FRAMES - 1);
  const breath = Math.sin(local * 0.075);
  const micro = Math.sin(local * 0.21);

  if (shot === 0) {
    // S1 low wide: blue crouch-walks from the entrance to the first crate.
    const p: Vec3 = [mix(-2.45, -1.15, smooth(t)), 0, mix(1.2, 4.35, smooth(t))];
    return {
      shot, local,
      cameraPosition: [mix(2.95, 2.55, t), 0.72 + 0.02 * breath, mix(-1.15, 0.10, t)],
      cameraAim: [p[0] - 0.10, 1.02, p[2] + 1.1],
      blue: { position: p, heading: -0.10, clip: "crouch", time: local / FPS + 0.35, firePulse: 0 },
      red: { position: RED_POSITION, heading: Math.PI, clip: "idle", time: 0, firePulse: 0 },
      key: { position: [3.6, 3.1, -0.8], target: [-0.7, 1.0, 4.4], color: "#FFD2A1", lux: 9500 },
      ambientColor: "#7793AC", ambientNits: 120,
      flash: 0, spark: 0,
    };
  }
  if (shot === 1) {
    // S2 over-shoulder: blue raises the rifle on a distant, motionless red shape.
    const p: Vec3 = [-0.88 + 0.035 * breath, 0, 5.85 + 0.05 * t];
    return {
      shot, local,
      cameraPosition: [mix(-1.85, -1.62, t), 1.42 + 0.012 * breath, mix(4.55, 4.95, t)],
      cameraAim: [0.02, 1.16, 16.35],
      blue: { position: p, heading: 0.035 * micro, clip: "aim", time: 0, firePulse: 0 },
      red: { position: RED_POSITION, heading: Math.PI, clip: "idle", time: 0, firePulse: 0 },
      key: { position: [0.2, 3.4, 6.2], target: [0, 1.0, 16.4], color: "#A8C8E8", lux: 9500 },
      ambientColor: "#6C86A4", ambientNits: 130,
      flash: 0, spark: 0,
    };
  }
  if (shot === 2) {
    // S3 side medium: one rifle shot, flash on the wall, concrete chips.
    const p: Vec3 = [-0.42 + 0.02 * micro, 0, 8.95];
    const flash = fireEnvelope(local, 10, 34);
    return {
      shot, local,
      cameraPosition: [3.35 + 0.03 * breath, 1.34, 8.35 + 0.02 * micro],
      cameraAim: [p[0], 1.18, p[2] + 0.4],
      blue: { position: p, heading: 0.02, clip: "fire", time: 0, firePulse: flash },
      red: { position: RED_POSITION, heading: Math.PI, clip: "idle", time: 0, firePulse: 0 },
      key: { position: [2.9, 3.0, 5.6], target: [-0.4, 1.15, 9.2], color: "#FFD6AB", lux: 8500 + 4200 * flash },
      ambientColor: "#7C93AA", ambientNits: 130,
      flash, spark: flash,
    };
  }
  if (shot === 3) {
    // S4 follow: advance, crouch behind cover, fire again, advance.
    const z = mix(7.4, 14.1, smooth(t));
    const x = -0.35 + 0.42 * Math.sin(t * Math.PI * 3.0);
    const p: Vec3 = [x, 0, z];
    const flash = fireEnvelope(local, 88, 108);
    const clip: ClipName = local < 42 ? "walk" : local < 88 ? "crouch" : local < 112 ? "fire" : "walk";
    return {
      shot, local,
      cameraPosition: [p[0] + 0.18, 2.95 + 0.03 * breath, z - 2.55],
      cameraAim: [p[0], 1.05, z + 0.6],
      blue: { position: p, heading: 0.06 * micro, clip, time: local / FPS + 1.1, firePulse: flash },
      red: { position: RED_POSITION, heading: Math.PI, clip: "idle", time: 0, firePulse: 0 },
      key: { position: [3.0, 4.0, 7.8], target: [0, 1.0, 11.2], color: "#AEC8DE", lux: 14000 + 3200 * flash },
      ambientColor: "#7890AA", ambientNits: 220,
      flash, spark: flash,
    };
  }
  if (shot === 4) {
    // S5 slow push: red does not move while blue closes the last metres.
    const p: Vec3 = [mix(-0.62, -0.12, smooth(t)), 0, mix(10.9, 14.15, smooth(t))];
    return {
      shot, local,
      cameraPosition: [mix(-2.05, -1.12, t), 1.38 + 0.012 * breath, mix(10.35, 13.35, t)],
      cameraAim: [mix(-0.1, 0.0, t), 1.15, 16.4],
      blue: { position: p, heading: 0.02, clip: "walk", time: local / FPS + 2.2, firePulse: 0 },
      red: { position: RED_POSITION, heading: Math.PI, clip: "idle", time: 0, firePulse: 0 },
      key: { position: [2.6, 3.0, 13.2], target: [0, 1.1, 16.4], color: "#FFD2A1", lux: 9000 },
      ambientColor: "#6D8EAD", ambientNits: 140,
      flash: 0, spark: 0,
    };
  }
  // S6 tight insert: the camera pans off the hologram onto the wall panel.
  const pan = smooth((local - 12) / 60);
  const hold = Math.min(t, 0.62);
  const p: Vec3 = [-0.75 + 0.02 * breath, 0, 15.2];
  return {
    shot, local,
    cameraPosition: [mix(-1.55, -1.25, hold), 1.42 + 0.008 * breath, mix(13.65, 13.95, hold)],
    cameraAim: mix3([0.04, 1.18, 16.45], [-1.90, 1.12, 17.92], pan),
    blue: { position: p, heading: 0.15, clip: "idle", time: local / FPS, firePulse: 0 },
    red: { position: RED_POSITION, heading: Math.PI, clip: "idle", time: 0, firePulse: 0 },
    key: { position: [1.9, 2.55, 15.0], target: [-1.9, 1.1, 17.9], color: "#FFD2A1", lux: 9000 },
    ambientColor: "#7793AC", ambientNits: 140,
    flash: 0, spark: 0,
  };
}

/** Still-frame contract, also used by the numeric checks. */
export const SPEC_STILL_FRAMES = [15, 165, 315, 465, 615, 885] as const;
