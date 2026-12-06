// src/scene.ts - the three shots, the one sun, the flat sky and the cast.  Everything the
// film is judged on lives here as a number.  raea frame: x right, y up, +z toward the
// viewer; the set's forma frame maps (x, y, z) -> (x, z, -y), so forma street-depth
// (+y) is raea -z (down-street) and forma up is raea +y.

export type Vec3 = [number, number, number];

export const FPS = 30;
export const FRAMES = 900;

/** lens(mm) -> vertical fov, full-frame 36x24 (raea's lens() convention). */
export function lensFov(mm: number): number {
  return (2 * Math.atan(12 / mm) * 180) / Math.PI;
}

export interface Shot {
  name: string;
  from: number;          // first global frame
  dur: number;            // frames
  lens: number;           // mm
  cam: Vec3;              // metres, raea
  target: Vec3;           // look-at point
  horizonRow: number;     // 0 = top of frame, 1 = bottom
  drift?: boolean;       // <= 2 px idle drift (shot 2 only)
}

export const SHOTS: Shot[] = [
  {
    // THE CORNER: 7.4 m back up-street of the man, in the road at the left lane (x -3.25,
    // 0.65 m inside the road's edge), 1.60 m up, 24 mm, looking down the street.
    // Measured: the man projects to x 125 px (23 % wide), 230..240 px tall (24-25 % high),
    // his head above the far pavement - the lower-left third, head and shoulders on sky.
    name: "corner", from: 0, dur: 330, lens: 24,
    cam: [-3.25, 1.6, -70.6],
    target: [-3.05, 1.16, -88.0],
    horizonRow: 0.455,
  },
  {
    // THE DOOR: 2.4 m from the car's rear-right quarter, 1.45 m up, 35 mm.
    //
    // This placement is derived from the light, not chosen.  The sun is at (+x, +z, up) and
    // the light therefore travels (-x, -z): every surface facing +x or +z is keyed, and
    // shadow falls down-street.  The car's rear face (normal +z, N.L = 0.76) and the road
    // up-street of it are therefore lit; its kerb-side flank (normal -x, N.L = 0) and the
    // pavement beside it are not - a 6.3 m facade shadows 10 m of pavement at 32 deg.
    // So the camera stands up-street of the car in the road, where the foreground is lit,
    // and looks down-street at the lit rear quarter with the reaching man beyond it.
    // Measured alternatives, all rejected: behind the car (p50 54, near road #0D0503),
    // across from the flank (p50 43, the frame filled by the unlit flank), on the pavement
    // (p50 55, the facades' shadow reaching the camera).
    name: "door", from: 330, dur: 300, lens: 35,
    cam: [-1.30, 1.45, -71.60],
    target: [-3.05, 1.22, -77.30],
    horizonRow: 0.455,
    drift: true,
  },
  {
    // THE DEPARTURE: 6 m behind the stopped car's rear bumper, 1.65 m up, 24 mm
    name: "departure", from: 630, dur: 270, lens: 24,
    cam: [-3.00, 1.65, -86.4],
    target: [-2.85, 1.02, -70.0],
    horizonRow: 0.455,
  },
];

export const SUN = {
  illuminance: 7300,
  color: "#FFC07A",
  // FIX 2: an unlit stucco wall at golden hour is warm brown, not navy.  #6C7FA0 (a blue
  // sky term) put the shaded facades at #1F242B; #8A7A6A keeps the fill neutral-warm, and
  // every shaded stucco now lands in the #6B5340-#8C6A4E band with R >= B.
  ambientColor: "#8A7A6A",
  // key_luminance = 7300*sin(32 deg)/pi = 1231; ambient = 0.28/0.72 * 1231 = 479
  ambientBrightness: 479,
  // FIX 1: the near road sat inside the left facades' shadow.  At 22 deg a 5.5 m facade
  // throws 13.6 m; camera 1 is 7.4 m from the man, so the road between them was shaded.
  // Raised to 32 deg, the same facade throws 8.8 m, and with the azimuth crossing the
  // street at 26 deg its shadow falls 8.8*sin(26) = 3.9 m sideways - reaching only to
  // x -5.35 + 3.9 = -1.45 at the very bottom of the frame and never across the roadway.
  //   fromDir TOWARD the sun: elevation asin(0.530) = 32.0 deg, azimuth atan2(0.387,0.756) = 27.1 deg
  fromDir: [0.387, 0.530, 0.756] as Vec3,
  subject: [-3.0, 1.2, -76.0] as Vec3,
};

/** Five unlit horizontal bands, screen-space; rows are fractions of frame height
 *  (0 top, 1 bottom).  The near card owns the top of the frame, each further card
 *  shows below the one in front of it.
 *
 *  Rows are set so the bands occupy roughly the top third of a vertical frame and the
 *  horizon tone sits at the street's vanishing line - the still project's own 24 mm
 *  proportion checked at 9:16, not 4:3.  Bands fill 0-0.40 of the frame; below that is
 *  the set (pavement, facades, road). */
export const SKY_BANDS: { color: string; top: number; bot: number; d: number }[] = [
  { color: "#6E8CB2", top: -0.30, bot: 0.062, d: 320 },
  { color: "#A78FA2", top: 0.062, bot: 0.136, d: 330 },
  { color: "#D9A08A", top: 0.136, bot: 0.208, d: 340 },
  { color: "#EFB98D", top: 0.208, bot: 0.272, d: 350 },
  { color: "#F3C89E", top: 0.272, bot: 0.334, d: 360 },
];

export const SKY_BOTTOM = 0.334;

/** pre-grade horizon tone: what the composition clears to below the last band */
export const HORIZON_TONE = "#F3C89E";

/** sky band rows for a shot, shifted so the horizon band's bottom edge sits on the
 *  shot's horizon row */
export function skyBandsFor(shot: Shot) {
  const h = shot.horizonRow;
  const span = h - SKY_BOTTOM; // shift every edge by the same delta
  return SKY_BANDS.map((b) => ({ ...b, top: b.top + span, bot: b.bot + span }));
}

export const MAN = {
  start: [-4.38, 0.16, -78.0] as Vec3,   // on the left pavement at the kerb
  end: [-3.62, 0.16, -77.9] as Vec3,     // 0.76 m to the car's near flank, hand on the handle
  yawRad: Math.PI / 2,                    // faces across the road (+x)
  scale: 1.0604,                          // 1.6975 m anatomical -> 1.80 m
  stepFromT: 14.4,                        // global seconds
  stepToT: 15.2,
  clip: "Stand",                          // shot 1, keyed in global seconds (shot 1 starts at 0)
  stepClip: "Step",                       // shot 2, keyed in shot-local seconds
};

export const CAR = {
  screenYaw: 0,                            // world yaw: the model's front (its -z) faces down-street
  screenAt: [-2.30, 0, -78.0] as Vec3,     // parked at the left kerb, dead ahead of shot 1
  modelOffset: [-2.45, 0, 8.6] as Vec3,    // recentres the forma-built car on its entity
  enterZ: -150,                            // the car begins 150 m down-street and drives at us
  enterT: 4.0,
  stopT: 9.5,
  departT: 21.0,                           // shot 3
  departCruiseT: 25.0,
  cruiseSpeed: 16,                         // m/s after t = 25 s
  driver: {
    pos: [2.55, -0.35, -8.0] as Vec3,      // sunk so his head sits in the window band
    yawRad: 0,                              // looking up-street, with the car
    scale: 1.0368,                          // 1.6975 m anatomical -> 1.76 m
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
  // right = f x worldUp, up = right x f  (no roll: horizontal bands stay horizontal)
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
  const pos: Vec3 = [
    s[0] + SUN.fromDir[0] * dist,
    s[1] + SUN.fromDir[1] * dist,
    s[2] + SUN.fromDir[2] * dist,
  ];
  return { pos, look: s };
}
