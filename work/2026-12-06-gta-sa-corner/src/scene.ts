export type Vec3 = [number, number, number];

export const FPS = 30;
export const FRAMES = 1800;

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
    name: "corner", from: 0, dur: 330, lens: 22,
    cam: [-6.00, 1.78, -76.80],
    target: [-7.30, 3.35, -83.40],
    horizonRow: 0.455,
  },
  {
    name: "door", from: 330, dur: 300, lens: 35,
    cam: [-4.50, 1.45, -77.20],
    target: [-8.30, 1.50, -83.60],
    horizonRow: 0.455,
    drift: true,
  },
  {
    name: "departure", from: 630, dur: 270, lens: 24,
    cam: [4.20, 1.65, -60.0],
    target: [-1.30, 2.40, -78.0],
    horizonRow: 0.455,
  },
];

export const SUN = {
  illuminance: 7300,
  color: "#FFF0DC",
  ambientColor: "#9C9890",
  ambientBrightness: 520,
  fromDir: [0.387, 0.530, 0.756] as Vec3,
  subject: [-3.0, 1.2, -76.0] as Vec3,
};

export const SKY = {
  radius: 320,
  pitch: 6.5,
};

export const MAN = {
  start: [-7.60, 0.16, -83.40] as Vec3,
  end: [-7.50, 0.16, -83.25] as Vec3,
  yawRad: Math.PI / 2,
  scale: 1.0,
  stepFromT: 14.4,
  stepToT: 15.2,
  clip: "Stand",
  stepClip: "Reach",
};

export const CAR = {
  screenYaw: Math.PI / 2,
  screenAt: [-9.50, 0, -79.40] as Vec3,  modelOffset: [-2.45, 0, 8.6] as Vec3,
  enterX: -38.0,
  enterZ: -150,
  enterT: 4.0,
  stopT: 9.5,
  departT: 21.0,
  departCruiseT: 25.0,
  cruiseSpeed: 16,
  driver: {
    pos: [2.55, -0.35, -8.0] as Vec3,
    yawRad: 0,
    scale: 1.0,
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
  return {
    pos: [
      s[0] + SUN.fromDir[0] * dist,
      s[1] + SUN.fromDir[1] * dist,
      s[2] + SUN.fromDir[2] * dist,
    ],
    look: s,
  };
}
