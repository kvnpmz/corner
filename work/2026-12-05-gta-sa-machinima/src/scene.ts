export type Vec3 = [number, number, number];

export const FPS = 30;
export const FRAMES = 900;

export function lensFov(mm: number): number {
  return (2 * Math.atan(12 / mm) * 180) / Math.PI;
}

export interface Shot {
  name: string;
  from: number;
  dur: number;
  lens: number;
  cam: Vec3;
  target: Vec3;
  horizonRow: number;
  drift?: boolean;
}

export const SHOTS: Shot[] = [
  {
    name: "corner", from: 0, dur: 330, lens: 24,
    cam: [-3.25, 1.6, -70.6],
    target: [-3.05, 1.16, -88.0],
    horizonRow: 0.455,
  },
  {
    name: "door", from: 330, dur: 300, lens: 35,
    cam: [-1.30, 1.45, -71.60],
    target: [-3.05, 1.22, -77.30],
    horizonRow: 0.455,
    drift: true,
  },
  {
    name: "departure", from: 630, dur: 270, lens: 24,
    cam: [-3.00, 1.65, -86.4],
    target: [-2.85, 1.02, -70.0],
    horizonRow: 0.455,
  },
];

export const SUN = {
  illuminance: 7300,
  color: "#FFC07A",
  ambientColor: "#8A7A6A",
  ambientBrightness: 479,
  fromDir: [0.387, 0.530, 0.756] as Vec3,
  subject: [-3.0, 1.2, -76.0] as Vec3,
};

export const SKY_BANDS: { color: string; top: number; bot: number; d: number }[] = [
  { color: "#6E8CB2", top: -0.30, bot: 0.062, d: 320 },
  { color: "#A78FA2", top: 0.062, bot: 0.136, d: 330 },
  { color: "#D9A08A", top: 0.136, bot: 0.208, d: 340 },
  { color: "#EFB98D", top: 0.208, bot: 0.272, d: 350 },
  { color: "#F3C89E", top: 0.272, bot: 0.334, d: 360 },
];

export const SKY_BOTTOM = 0.334;

export const HORIZON_TONE = "#F3C89E";

export function skyBandsFor(shot: Shot) {
  const h = shot.horizonRow;
  const span = h - SKY_BOTTOM;
  return SKY_BANDS.map((b) => ({ ...b, top: b.top + span, bot: b.bot + span }));
}

export const MAN = {
  start: [-4.38, 0.16, -78.0] as Vec3,
  end: [-3.62, 0.16, -77.9] as Vec3,
  yawRad: Math.PI / 2,
  scale: 1.0604,
  stepFromT: 14.4,
  stepToT: 15.2,
  clip: "Stand",
  stepClip: "Step",
};

export const CAR = {
  screenYaw: 0,
  screenAt: [-2.30, 0, -78.0] as Vec3,
  modelOffset: [-2.45, 0, 8.6] as Vec3,
  enterZ: -150,
  enterT: 4.0,
  stopT: 9.5,
  departT: 21.0,
  departCruiseT: 25.0,
  cruiseSpeed: 16,
  driver: {
    pos: [2.55, -0.35, -8.0] as Vec3,
    yawRad: 0,
    scale: 1.0368,
    clip: "Drive",
  },
};

export function forward(shot: Shot): Vec3 {
  const d: Vec3 = [
    shot.target[0] - shot.cam[0],
    shot.target[1] - shot.cam[1],
    shot.target[2] - shot.cam[2],
  ];
  const n = Math.hypot(d[0], d[1], d[2]);
  return [d[0] / n, d[1] / n, d[2] / n];
}

export function upAxis(shot: Shot): Vec3 {
  const f = forward(shot);
  const r: Vec3 = [f[1] * 0 - f[2] * 1, f[2] * 0 - f[0] * 0, f[0] * 1 - f[1] * 0];
  const rn = Math.hypot(r[0], r[1], r[2]);
  const u: Vec3 = [
    r[1] * f[2] - r[2] * f[1],
    r[2] * f[0] - r[0] * f[2],
    r[0] * f[1] - r[1] * f[0],
  ];
  const un = Math.hypot(u[0], u[1], u[2]);
  return [u[0] / un, u[1] / un, u[2] / un];
}

export function rowOffset(shot: Shot, r: number, d: number): number {
  return (0.5 - r) * 2 * Math.tan((lensFov(shot.lens) * Math.PI) / 360) * d;
}

export function sunTransform(): { pos: Vec3; look: Vec3 } {
  const s = SUN.subject;
  const dist = 40;
  const pos: Vec3 = [
    s[0] + SUN.fromDir[0] * dist,
    s[1] + SUN.fromDir[1] * dist,
    s[2] + SUN.fromDir[2] * dist,
  ];
  return { pos, look: s };
}
