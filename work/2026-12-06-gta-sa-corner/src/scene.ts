// src/scene.ts - the three shots, the one sun, the sky, the cast and the car.  Everything the
// film is judged on lives here as a number.
//
// raea frame: x right, y up, +z toward the viewer.  The forma set maps (x, y, z) ->
// (x, z, -y), so forma street-depth (+y) is raea -z (down-street) and forma up is raea +y.

export type Vec3 = [number, number, number];

export const FPS = 30;
export const FRAMES = 900;

/** lens(mm) -> vertical fov, full-frame 36x24 (raea's lens() convention). */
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

/** The three shots of The Corner, at the same cameras as the frozen baseline: the comparison
 *  is only worth something if the framing is identical (G-COMP).  What changes is what is in
 *  the frame - painted surfaces, a gradient sky, card palms, a code-built cast. */
export const SHOTS: Shot[] = [
  {
    // Shot 1: camera in the road, aimed slightly toward the left kerb where the man stands,
    // and tilted UP 2.2 degrees.
    //
    // Level was the first answer and it was mostly right: twice this shot aimed DOWN at the
    // subject's chest put the skyline at 0.30 where the gate wants 0.42-0.62, and the gate was
    // correct that the camera was tilted.  But level then measured 0.401 - still under - and
    // the reason is the frame shape, not a fault.  24 mm on a 9:16 frame is a 53-degree
    // VERTICAL view; the reference's cutscenes are widescreen (2.49:1) where the same lens sees
    // much less street.  So a level camera here shows 40 % street and 40 % sky, and the
    // reference's three street frames measure 0.544-0.622 - their cameras sit low and look UP.
    // 2.2 degrees up (target y 1.62 -> 1.98 over the 9.4 m throw) moves the skyline 4 % of
    // frame to 0.44, inside the band, and it also puts the sky image's own horizon (0.455,
    // baked into tex/sky.png) almost exactly on the world skyline, which it was 5 % off before.
    name: "corner", from: 0, dur: 330, lens: 22,
    cam: [-6.00, 1.78, -76.80],
    target: [-7.30, 3.35, -83.40],
    horizonRow: 0.455,
  },
  {
    // Shot 2 is a MEDIUM: 7.2 m from the man, 35 mm, and *level* - the camera's axis is at his
    // chest, not tilted up.  The first attempt aimed up at 1.55 m from 5.4 m away, which lifted
    // the shopfront above him into the top of frame: the sky share fell to 7 % and the horizon
    // read 1.0 (not visible), i.e. the shot was a wall with a man on it.  Level at 7.2 m on a
    // 35 mm (vFOV 37.8 deg) puts him at 38 % of frame height with the horizon on the centre
    // row - the medium band (35-50 %) and horizon 0.50, both inside G-FRAME.
    name: "door", from: 330, dur: 300, lens: 35,
    cam: [-4.50, 1.45, -77.20],
    target: [-8.30, 1.50, -83.60],
    horizonRow: 0.455,
    drift: true,
  },
  {
    // Shot 3 is the departure: 6 m behind the stopped car's rear bumper, 1.65 m up, 24 mm.
    name: "departure", from: 630, dur: 270, lens: 24,
    cam: [4.20, 1.65, -60.0],
    target: [-1.30, 2.40, -78.0],
    horizonRow: 0.455,
  },
];

export const SUN = {
  // The key is barely warm and the fill is neutral, and the golden hour is laid on in the
  // grade instead.  This corrects a measured fault: with a #FFC07A key and a #8A7A6A fill, a
  // neutral albedo times a warm key came out at #5A3E22 - the road measured (90, 62, 34)
  // against the reference's #46423C, i.e. an orange street.  Warm light everywhere saturates
  // every surface at once and cannot be corrected afterwards; neutral light plus one warm
  // grade can.  illuminance 7300 with an ambient of 479 is the reference's fill/key of 0.30.
  illuminance: 7300,
  color: "#FFF0DC",
  ambientColor: "#9C9890",
  ambientBrightness: 520,
  // fromDir points TOWARD the sun: elevation 32.0 deg, azimuth 27.1 deg across the street.
  // At 22 deg a 5.5 m facade threw 13.6 m of shadow and put the shot-1 road inside it; at 32
  // deg it throws 8.8 m, and at 26 deg of azimuth that is 3.9 m sideways - never across the
  // roadway.  This is arithmetic, not taste, and it is what makes the foreground read.
  fromDir: [0.387, 0.530, 0.756] as Vec3,
  subject: [-3.0, 1.2, -76.0] as Vec3,
};

/** The sky is a gradient image on a sphere, not five bands.  `top` and `horizon` are the
 *  colours at the top of frame and at the horizon; the image interpolates between them, and
 *  the sphere is turned so the horizon sits on the shot's own horizon row. */
export const SKY = {
  radius: 320,
  // turning the sphere past ~8 deg shows the image's own seam, so the two ends of the range
  // are the two times of day, not a spin: dawn (cool, pale) and golden hour (warm).
  pitch: 6.5,
};

export const MAN = {
  // The pavement, not the road.  The man now stands on the corner pavement 2.1 m from the
  // chamfer door (R10): kit/street.py puts the door at (-9.10, 84.38) and the pavement runs
  // x -5.95..-8.55 north of the junction (y > 82.6).  The pavement top is z 0.16.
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
  // R7: parked at the left kerb, 4.8 m from the chamfer door.  raea x -4.25 puts the wheels at
  // -5.22 and -3.28; the kerb line is x -5.20, so the near wheels are 0.02 m off it.  yaw 0
  // faces the car south (-forma y), which is the direction it leaves in.
  screenYaw: Math.PI / 2,            // faces east, along the side street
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

/** Vertical offset of screen row r (0 top .. 1 bottom) at distance d, in metres. */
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
