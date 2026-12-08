import {
  BOXES,
  CRATES,
  LAYOUT,
  aabbDistance,
  beamThrough,
  mirrorVec,
  MIRROR,
  type Vec3,
} from "./arena.ts";
import { EPISODE } from "./episode.ts";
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
import { FOV_DEG, cameraAt } from "./camera.ts";

export const FPS = 30;
export const TOTAL_FRAMES = 1170;
export const BEAT_FRAMES = 195;
export const STILL_FRAMES = [98, 292, 488, 683, 877, 1072] as const;

const ANCHORS = {
  A: {
    blueStart: [-1.9, 0, 2.4] as Vec3,
    blueCover: [0.95, 0, 1.5] as Vec3,
    blueEnd: [2.55, 0, -0.6] as Vec3,
    redRoot: [2.4, 0, -4.15] as Vec3,
  },
  B: {
    blueStart: [2.45, 0, 3.65] as Vec3,
    blueCover: [0.2, 0, 1.45] as Vec3,
    blueEnd: [2.15, 0, -1.5] as Vec3,
    redRoot: [-1.9, 0, -3.5] as Vec3,
  },
} as const;

const A0 = ANCHORS[LAYOUT];

export const BLUE_START: Vec3 = mirrorVec(A0.blueStart);
export const BLUE_COVER: Vec3 = mirrorVec(A0.blueCover);
export const BLUE_END: Vec3 = mirrorVec(A0.blueEnd);
export const RED_ROOT: Vec3 = mirrorVec(A0.redRoot);

export const LAST_SEEN: Vec3 = [BLUE_START[0], 1.18, BLUE_START[2]];

const clamp01 = (v: number): number => (v < 0 ? 0 : v > 1 ? 1 : v);
const smooth = (t: number): number => {
  const x = clamp01(t);
  return x * x * (3 - 2 * x);
};
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const lerp3 = (a: Vec3, b: Vec3, t: number): Vec3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];

function lerpAngle(a: number, b: number, t: number): number {
  let d = ((b - a + Math.PI) % (2 * Math.PI)) - Math.PI;
  if (d < -Math.PI) d += 2 * Math.PI;
  return a + d * clamp01(t);
}

const MID_A: Vec3 = mirrorVec(LAYOUT === "B" ? [2.25, 0, 1.5] : [2.8, 0, 1.1]);

export function blueRoot(frame: number): Vec3 {
  const f = Math.max(0, Math.min(TOTAL_FRAMES - 1, frame));
  if (f <= 460) return BLUE_START;
  if (f <= 585) return lerp3(BLUE_START, BLUE_COVER, smooth((f - 460) / 125));
  if (f <= 795) return BLUE_COVER;
  if (f <= 855) return lerp3(BLUE_COVER, MID_A, smooth((f - 795) / 60));
  if (f <= 900) return lerp3(MID_A, BLUE_END, smooth((f - 855) / 45));
  return BLUE_END;
}

export function blueLegs(frame: number): LegPose {
  const f = Math.max(0, Math.min(TOTAL_FRAMES - 1, frame));
  if (f <= 200) return STAND;
  if (f <= 235) return blendLegs(STAND, KNEEL, smooth((f - 200) / 35));
  if (f <= 395) return KNEEL;
  if (f <= 455) return blendLegs(KNEEL, CROUCH, smooth((f - 395) / 60));
  if (f <= 895) return CROUCH;
  if (f <= 945) return blendLegs(CROUCH, STAND, smooth((f - 895) / 50));
  return STAND;
}

const YAW_KEYS: { at: number; yaw: number }[] = [
  { at: 0, yaw: Math.atan2(RED_ROOT[0] - BLUE_START[0], RED_ROOT[2] - BLUE_START[2]) },
  { at: 430, yaw: Math.atan2(RED_ROOT[0] - BLUE_START[0], RED_ROOT[2] - BLUE_START[2]) },
  { at: 480, yaw: (Math.PI / 2) * MIRROR },
  { at: 815, yaw: (Math.PI / 2) * MIRROR },
  { at: 875, yaw: Math.PI * MIRROR },
  { at: 955, yaw: Math.PI * MIRROR },
  { at: 1000, yaw: Math.atan2(RED_ROOT[0] - BLUE_END[0], RED_ROOT[2] - BLUE_END[2]) },
  { at: 1170, yaw: Math.atan2(RED_ROOT[0] - BLUE_END[0], RED_ROOT[2] - BLUE_END[2]) },
];

export function blueYaw(frame: number): number {
  const f = Math.max(0, Math.min(TOTAL_FRAMES - 1, frame));
  for (let i = 0; i < YAW_KEYS.length - 1; i++) {
    const a = YAW_KEYS[i];
    const b = YAW_KEYS[i + 1];
    if (f <= b.at) return lerpAngle(a.yaw, b.yaw, smooth((f - a.at) / (b.at - a.at)));
  }
  return YAW_KEYS[YAW_KEYS.length - 1].yaw;
}

export function blueRig(frame: number): ActorRig {
  return actorRig(blueRoot(frame), blueYaw(frame), blueLegs(frame));
}

const BODY_OFFSET = Math.atan2(0.3, 0.954);

export const AIM_TARGETS: Vec3[] = (() => {
  const out: Vec3[] = [];
  let target: Vec3 = chestPoint(BLUE_START, STAND);
  let frozen = false;
  for (let f = 0; f < TOTAL_FRAMES; f++) {
    if (!frozen) {
      const chest = chestPoint(blueRoot(f), blueLegs(f));
      const dx = target[0] - RED_ROOT[0];
      const dz = target[2] - RED_ROOT[2];
      const muzzle = actorRig(RED_ROOT, Math.atan2(dx, dz) - BODY_OFFSET, STAND).muzzle;
      if (beamThrough(muzzle, chest, BOXES).blocked) frozen = true;
      else target = chest;
    }
    out.push([target[0], target[1], target[2]]);
  }
  return out;
})();

export function redAimPoint(frame: number): Vec3 {
  const f = Math.max(0, Math.min(TOTAL_FRAMES - 1, frame));
  return AIM_TARGETS[f];
}

export function redYaw(frame: number): number {
  const aim = redAimPoint(frame);
  const dx = aim[0] - RED_ROOT[0];
  const dz = aim[2] - RED_ROOT[2];
  return Math.atan2(dx, dz) - BODY_OFFSET;
}

export function redRig(frame: number): ActorRig {
  return actorRig(RED_ROOT, redYaw(frame), STAND);
}

export const FLASH_FRAME = 585;

export function flashEnvelope(frame: number): number {
  const d = frame - FLASH_FRAME;
  if (d < 0 || d > 15) return 0;
  if (d <= 2) return smooth(d / 2);
  return Math.exp(-(d - 2) / 3.2) * (1 - smooth((d - 2) / 13));
}

export interface BeamState {
  from: Vec3;
  end: Vec3;
  blocked: boolean;
  by: string | null;
  target: Vec3;
}

export function beamAt(frame: number): BeamState {
  const f = Math.max(0, Math.min(TOTAL_FRAMES - 1, frame));
  const red = redRig(f);
  const target = redAimPoint(f);
  const hit = beamThrough(red.muzzle, target, BOXES);
  return { from: red.muzzle, end: [target[0], target[1], target[2]], blocked: hit.blocked, by: hit.by, target };
}

const SPEECH: [number, number][] = EPISODE.speech;
const FRAGMENTS: string[][] = EPISODE.captions;

export interface Caption {
  from: number;
  to: number;
  text: string;
  beat: number;
}

export const CAPTIONS: Caption[] = (() => {
  const out: Caption[] = [];
  FRAGMENTS.forEach((frags, beat) => {
    const [t0, t1] = SPEECH[beat];
    const words = frags.map((s) => s.split(" ").length);
    const total = words.reduce((a, b) => a + b, 0);
    let t = t0;
    frags.forEach((text, i) => {
      const start = t;
      t += ((t1 - t0) * words[i]) / total;
      const end = i === frags.length - 1 ? (beat + 1) * 6.5 : t;
      out.push({
        from: Math.round(start * FPS),
        to: Math.round(end * FPS),
        text,
        beat,
      });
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
  for (const c of CAPTIONS) {
    if (f >= c.from) found = c;
    else break;
  }
  return found && f < found.to ? found : null;
}

export interface ShotState {
  frame: number;
  blue: ActorRig;
  red: ActorRig;
  beam: BeamState;
  flash: number;
  flashPoint: Vec3;
  caption: Caption | null;
}

export function shotState(frame: number): ShotState {
  const f = Math.max(0, Math.min(TOTAL_FRAMES - 1, frame));
  const red = redRig(f);
  return {
    frame: f,
    blue: blueRig(f),
    red,
    beam: beamAt(f),
    flash: flashEnvelope(f),
    flashPoint: red.muzzle,
    caption: captionAt(f),
  };
}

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
    const red = redRig(f);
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
        const d = aabbDistance(chest, b);
        if (d < minBodyClear) {
          minBodyClear = d;
          bodyClearAt = f;
        }
      }
    }
    const beam = beamAt(f);
    for (const q of [beam.from, beam.end]) {
      for (const b of BOXES) {
        if (
          q[0] > b.center[0] - b.half[0] &&
          q[0] < b.center[0] + b.half[0] &&
          q[1] > b.center[1] - b.half[1] &&
          q[1] < b.center[1] + b.half[1] &&
          q[2] > b.center[2] - b.half[2] &&
          q[2] < b.center[2] + b.half[2]
        ) {
          throw new Error(`shots: the beam's end is inside ${b.name} at frame ${f}`);
        }
      }
    }
  }
  if (minFrac < 0.1 || maxFrac > 0.16) {
    throw new Error(`shots: a soldier reads at ${(minFrac * 100).toFixed(1)}%..${(maxFrac * 100).toFixed(1)}% of frame height (10-16% required)`);
  }
  if (minSubject < 3.0) throw new Error(`shots: the camera comes within ${minSubject.toFixed(2)} m of a soldier at frame ${minSubjectAt}`);
  if (minBodyClear < 0.3) throw new Error(`shots: a soldier's chest comes within ${minBodyClear.toFixed(2)} m of a solid at frame ${bodyClearAt}`);
  return {
    minFrameFraction: minFrac,
    maxFrameFraction: maxFrac,
    minFrameFractionAt: minFracAt,
    maxFrameFractionAt: maxFracAt,
    minSubjectDistance: minSubject,
    minBodyClearance: minBodyClear,
    bodyClearanceAt: bodyClearAt,
    crates: CRATES.length,
  };
})();
