// The open tactical arena: pale ground, a blue grid backdrop, low dark grey walls, tan crates and sandbags.
// Pure data and pure functions. All units are metres, Y up, the arena centred on the origin; the camera works in
// front of it (+Z), the grid backdrop stands behind it (-Z). Every solid is an axis-aligned box, given once here as
// its centre and half size, so the camera clearance and the beam's occlusion are checked against the same numbers
// the renderer draws.

import { VARIANT } from "./variant.ts";

export type Vec3 = [number, number, number];

export const MIRROR: 1 | -1 = VARIANT.mirror ? -1 : 1;

/** Mirror a world point across X for the alternate staging. */
export function mirrorVec(v: Vec3): Vec3 {
  return [v[0] * MIRROR, v[1], v[2]];
}

/** Orbit a point about the arena centre (the origin, Y up) so the camera sees the same set from a
 * different bearing. Quarter turns at most: past that the walls and the backdrop stop reading. */
const AZ = (VARIANT.azimuthDeg * Math.PI) / 180;
const AZ_C = Math.cos(AZ);
const AZ_S = Math.sin(AZ);

export function orbitVec(v: Vec3): Vec3 {
  return [v[0] * AZ_C + v[2] * AZ_S, v[1], -v[0] * AZ_S + v[2] * AZ_C];
}

export interface BoxSpec {
  name: string;
  center: Vec3;
  half: Vec3;
  color: string;
  roughness?: number;
  /** crates and sandbags: the cover the beam stops on (walls stop it too) */
  cover?: boolean;
}

export const LAYOUT = VARIANT.layout;

export const C = {
  ground: "#D4D2C8",
  groundSide: "#C8C5BA",
  wall: "#30343A",
  wallTop: "#3A3F46",
  crate: "#B89A5E",
  crateLid: "#C4A76A",
  sandbag: "#C0A268",
  gridBase: "#1466D8",
  gridLine: "#5FD3FF",
  blue: "#155DFF",
  red: "#E23A36",
  beam: "#FF6A33",
  flash: "#FFD27A",
  rifle: "#23262B",
} as const;

/** Layout B is a different room in the same language: a corner of the grid wall, a lower ridge as the cover,
 *  a stacked pair of crates for the vertical, and a slightly cooler ground and crate tone. */
export const PALETTE =
  LAYOUT === "B" && false
    ? { ground: "#CFD1C5", groundSide: "#C4C6BA", gridBase: "#1263CF", crate: "#B09161", crateLid: "#BC9D6D", sandbag: "#B99B63" }
    : { ground: C.ground, groundSide: C.groundSide, gridBase: C.gridBase, crate: C.crate, crateLid: C.crateLid, sandbag: C.sandbag };

/** The pale ground: from the grid backdrop's foot (z = -9) to behind the camera (z = 13). */
export const GROUND: BoxSpec = {
  name: "ground",
  center: mirrorVec([0, -0.5, 2.0]),
  half: [17, 0.5, 11.0],
  color: PALETTE.ground,
  roughness: 1,
};

/** The blue grid backdrop: a tall wall across the back, its foot at z = -9. The grid lines stand 1.2 cm proud. */
export const GRID_Z = -9.0;
export const GRID_W = 34;
export const GRID_H = 18;

export const GRID_BASE: BoxSpec = {
  name: "grid-base",
  center: mirrorVec([0, GRID_H / 2, GRID_Z - 0.12]),
  half: [GRID_W / 2, GRID_H / 2, 0.12],
  color: PALETTE.gridBase,
  roughness: 1,
};

/** The corner leg of the grid wall on layout B: same blue, perpendicular, so the room reads as a corner. */
export const GRID_SIDE_X = -8.6;
export const GRID_SIDE: BoxSpec | null =
  LAYOUT === "B" && false
    ? {
        name: "grid-side",
        center: mirrorVec([GRID_SIDE_X, GRID_H / 2, 1.0]),
        half: [0.12, GRID_H / 2, 11.0],
        color: PALETTE.gridBase,
        roughness: 1,
      }
    : null;

/** Every face of the blue grid wall, in draw order. */
export const BACK_WALLS: BoxSpec[] = GRID_SIDE ? [GRID_BASE, GRID_SIDE] : [GRID_BASE];

/** Grid lines: cyan, one every 2 m, 2.4 cm wide, on the backdrop's face. */
export function gridLines(): BoxSpec[] {
  const out: BoxSpec[] = [];
  const z = GRID_Z + 0.02;
  const step = VARIANT.gridSpacing;
  for (let x = -GRID_W / 2 + step; x < GRID_W / 2; x += step) {
    out.push({ name: `grid-v-${x}`, center: mirrorVec([x, GRID_H / 2, z]), half: [0.011, GRID_H / 2, 0.011], color: C.gridLine, roughness: 1 });
  }
  for (let y = step; y < GRID_H; y += step) {
    out.push({ name: `grid-h-${y}`, center: mirrorVec([0, y, z]), half: [GRID_W / 2, 0.011, 0.011], color: C.gridLine, roughness: 1 });
  }
  if (GRID_SIDE) {
    const x = GRID_SIDE_X + 0.14;
    for (let zz = -9 + step; zz < 12; zz += step) {
      out.push({ name: `grid-vs-${zz}`, center: [x, GRID_H / 2, zz], half: [0.011, GRID_H / 2, 0.011], color: C.gridLine, roughness: 1 });
    }
    for (let y = step; y < GRID_H; y += step) {
      out.push({ name: `grid-hs-${y}`, center: [x, y, 1.0], half: [0.011, 0.011, 10.9], color: C.gridLine, roughness: 1 });
    }
  }
  return out;
}

/** Low dark grey perimeter: back and both sides, 1.05 m tall, 0.35 m thick. The camera side stays open. */
export const ARENA_X = 5.2;
export const ARENA_Z = 5.2;
export const WALL_H = 1.05;
export const WALL_T = 0.35;

const WALL_SINK = 0.01;
const WALLS_ALL: BoxSpec[] = [
  {
    name: "wall-back",
    center: mirrorVec([0, WALL_H / 2 - WALL_SINK, -ARENA_Z]),
    half: [ARENA_X + WALL_T / 2, WALL_H / 2, WALL_T / 2],
    color: C.wall,
    roughness: 0.95,
  },
  {
    // runs from 5 mm in front of the back wall's inner face to the open side: no faces share a plane
    name: "wall-left",
    center: mirrorVec([-ARENA_X, WALL_H / 2 - WALL_SINK, 0.09]),
    half: [WALL_T / 2, WALL_H / 2, 5.11],
    color: C.wall,
    roughness: 0.95,
  },
  {
    name: "wall-right",
    center: mirrorVec([ARENA_X, WALL_H / 2 - WALL_SINK, 0.09]),
    half: [WALL_T / 2, WALL_H / 2, 5.11],
    color: C.wall,
    roughness: 0.95,
  },
  // a short return on the camera side, left of frame: it frames the open ground without crossing the action
  {
    name: "wall-front-left",
    center: mirrorVec([-3.7, WALL_H / 2 - WALL_SINK, ARENA_Z]),
    half: [1.25, WALL_H / 2, WALL_T / 2],
    color: C.wall,
    roughness: 0.95,
  },
];

export const WALLS: BoxSpec[] = VARIANT.frontWall ? WALLS_ALL : WALLS_ALL.filter((w) => w.name !== "wall-front-left");

/** The cover: five tan crates and two sandbag rows (seven pieces). The main crate is the one blue works around. */
export const MAIN_CRATE: BoxSpec = {
  name: "crate-main",
  center: mirrorVec([1.0, 0.74, 0.2]),
  half: [0.9, 0.75, 0.75],
  color: PALETTE.crate,
  roughness: 0.92,
  cover: true,
};

function crate(name: string, center: Vec3, half: Vec3): BoxSpec {
  const c = mirrorVec([center[0], center[1] - 0.01, center[2]]);
  return { name, center: c, half, color: PALETTE.crate, roughness: 0.92, cover: true };
}

function sandbags(name: string, center: Vec3, half: Vec3): BoxSpec {
  return { name, center: mirrorVec(center), half, color: PALETTE.sandbag, roughness: 1, cover: true };
}

const CRATES_A: BoxSpec[] = [
  MAIN_CRATE,
  crate("crate-right", [3.55, 0.5, 2.15], [0.6, 0.5, 0.6]),
  crate("crate-left", [-3.35, 0.6, -1.45], [0.7, 0.6, 0.6]),
  crate("crate-left-near", [-3.95, 0.45, 2.95], [0.55, 0.45, 0.55]),
  crate("crate-right-far", [4.15, 0.55, -1.9], [0.6, 0.55, 0.6]),
  sandbags("sandbags-red", [2.55, 0.45, -3.3], [1.3, 0.45, 0.35]),
  sandbags("sandbags-left", [-4.05, 0.42, -3.85], [1.05, 0.42, 0.35]),
];

/** Layout B: one long low ridge as the working cover, a stacked pair for height, a big corner crate and a far
 *  block; the sandbag rows move off the old lines so no two looks share a silhouette. */
const CRATES_B: BoxSpec[] = [
  crate("crate-main", [0.2, 0.55, 0.6], [1.55, 0.55, 0.35]),
  crate("crate-tall", [-2.2, 1.0, 0.75], [0.58, 1.0, 0.58]),
  crate("crate-low", [-2.6, 0.45, 2.35], [0.7, 0.45, 0.7]),
  crate("crate-corner", [3.5, 0.68, 0.55], [0.7, 0.68, 0.7]),
  crate("crate-far", [-3.95, 0.5, -1.55], [0.7, 0.5, 0.7]),
  sandbags("sandbags-red", [-3.35, 0.45, -3.45], [1.1, 0.45, 0.35]),
  sandbags("sandbags-side", [3.9, 0.42, -2.25], [1.0, 0.42, 0.35]),
];

export const CRATES: BoxSpec[] = (LAYOUT === "B" ? CRATES_B : CRATES_A).filter(
  (b) => !VARIANT.omitCrates.includes(b.name),
);

/** Crate lids: a thin lighter slab on each crate, so their tops read at a glance. */
export function crateLids(): BoxSpec[] {
  return CRATES.filter((b) => b.name.startsWith("crate-")).map((b) => ({
    name: `${b.name}-lid`,
    center: [b.center[0], b.center[1] + b.half[1] + 0.037, b.center[2]],
    half: [b.half[0] + 0.03, 0.035, b.half[2] + 0.03],
    color: PALETTE.crateLid,
    roughness: 0.9,
  }));
}

/** Every solid the camera and the beam must respect: ground excluded (the camera is always above it). */
export const BOXES: BoxSpec[] = [...WALLS, ...CRATES];

export function aabbDistance(p: Vec3, b: BoxSpec): number {
  let sum = 0;
  for (let i = 0; i < 3; i++) {
    const lo = b.center[i] - b.half[i];
    const hi = b.center[i] + b.half[i];
    const v = p[i];
    if (v < lo) sum += (lo - v) * (lo - v);
    else if (v > hi) sum += (v - hi) * (v - hi);
  }
  return Math.sqrt(sum);
}

export function insideBox(p: Vec3, b: BoxSpec, margin = 0): boolean {
  for (let i = 0; i < 3; i++) {
    if (p[i] < b.center[i] - b.half[i] - margin || p[i] > b.center[i] + b.half[i] + margin) return false;
  }
  return true;
}

/** Where a ray from `a` toward `b` first enters a box, as a fraction of the segment (0..1), or null. */
export function rayBoxT(a: Vec3, b: Vec3, box: BoxSpec): number | null {
  let tmin = 0;
  let tmax = 1;
  for (let i = 0; i < 3; i++) {
    const d = b[i] - a[i];
    const lo = box.center[i] - box.half[i];
    const hi = box.center[i] + box.half[i];
    if (Math.abs(d) < 1e-9) {
      if (a[i] < lo || a[i] > hi) return null;
      continue;
    }
    let t0 = (lo - a[i]) / d;
    let t1 = (hi - a[i]) / d;
    if (t0 > t1) [t0, t1] = [t1, t0];
    tmin = Math.max(tmin, t0);
    tmax = Math.min(tmax, t1);
    if (tmin > tmax) return null;
  }
  return tmin;
}

/** The point the beam reaches: the target, or the face of the first cover between the muzzle and it. */
export function beamThrough(from: Vec3, to: Vec3, boxes: BoxSpec[] = BOXES): { end: Vec3; blocked: boolean; by: string | null } {
  let best = 1;
  let by: string | null = null;
  for (const b of boxes) {
    const t = rayBoxT(from, to, b);
    if (t !== null && t > 1e-4 && t < best) {
      best = t;
      by = b.name;
    }
  }
  const end: Vec3 = [
    from[0] + (to[0] - from[0]) * best,
    from[1] + (to[1] - from[1]) * best,
    from[2] + (to[2] - from[2]) * best,
  ];
  if (by) {
    // back off the surface by a hair so the beam's tip never sits inside the box
    const k = Math.max(0, best - 0.004);
    end[0] = from[0] + (to[0] - from[0]) * k;
    end[1] = from[1] + (to[1] - from[1]) * k;
    end[2] = from[2] + (to[2] - from[2]) * k;
  }
  return { end, blocked: by !== null, by };
}
