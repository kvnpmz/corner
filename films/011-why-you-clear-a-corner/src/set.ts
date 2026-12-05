// The place. All of it is data in scene.json (the same file the novelty gate reads), expanded here into
// drawable boxes: the pale ground, the blue grid room with its perpendicular wall, the low dark perimeter,
// the L-shaped corner wall this film is about, and the tan/sand cover. Metres, Y up, camera on +Z.

import { SCENE as structure } from "./sceneData.ts";
import type { Vec3 } from "./vec.ts";

export type { Vec3 };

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
  sky: "#C9DCF2",
} as const;

/** the colour a solid is drawn in, by its authored kind */
const KIND_COLOR: Record<string, string> = {
  wall: C.wall,
  corner: C.wall,
  plinth: C.groundSide,
  crate: C.crate,
  sandbag: C.sandbag,
};

export interface BoxSpec {
  name: string;
  center: Vec3;
  half: Vec3;
  color: string;
  roughness?: number;
  kind?: string;
}

const raw = structure as unknown as {
  grid: { backZ: number; backX0: number; backX1: number; height: number; side?: boolean; sideX: number; sideZ0: number; sideZ1: number; spacing: number };
  ground: { center: Vec3; half: Vec3 };
  walls: { name: string; kind: string; center: Vec3; half: Vec3 }[];
  crates: { name: string; kind: string; center: Vec3; half: Vec3 }[];
};

export const GROUND: BoxSpec = {
  name: "ground",
  center: raw.ground.center,
  half: raw.ground.half,
  color: C.ground,
  roughness: 1,
  kind: "ground",
};

const G = raw.grid;
export const GRID_Z = G.backZ;
export const GRID_W = G.backX1 - G.backX0;
export const GRID_H = G.height;

/** the blue room: a back wall and a perpendicular side wall meeting at a corner in the upper left */
export const BACK_WALLS: BoxSpec[] = [
  {
    name: "grid-back",
    center: [(G.backX0 + G.backX1) / 2, G.height / 2, G.backZ - 0.14],
    half: [GRID_W / 2, G.height / 2, 0.14],
    color: C.gridBase,
    roughness: 1,
    kind: "grid",
  },
  ...(G.side === false
    ? []
    : [{
        name: "grid-side",
        center: [G.sideX - 0.14, G.height / 2, (G.sideZ0 + G.sideZ1) / 2] as Vec3,
        half: [0.14, G.height / 2, (G.sideZ1 - G.sideZ0) / 2] as Vec3,
        color: C.gridBase,
        roughness: 1,
        kind: "grid",
      }]),
];

/** cyan grid lines, one every `spacing` metres, standing 2 cm proud of the blue */
export function gridLines(): BoxSpec[] {
  const out: BoxSpec[] = [];
  const step = G.spacing;
  const z = G.backZ + 0.02;
  for (let x = G.backX0 + step; x < G.backX1; x += step) {
    out.push({ name: `grid-v-${x.toFixed(1)}`, center: [x, G.height / 2, z], half: [0.011, G.height / 2, 0.011], color: C.gridLine, roughness: 1, kind: "grid-line" });
  }
  for (let y = step; y < G.height; y += step) {
    out.push({ name: `grid-h-${y.toFixed(1)}`, center: [(G.backX0 + G.backX1) / 2, y, z], half: [GRID_W / 2, 0.011, 0.011], color: C.gridLine, roughness: 1, kind: "grid-line" });
  }
  if (G.side === false) return out;
  const sx = G.sideX + 0.02;
  for (let zz = G.sideZ0 + step; zz < G.sideZ1; zz += step) {
    out.push({ name: `grid-sv-${zz.toFixed(1)}`, center: [sx, G.height / 2, zz], half: [0.011, G.height / 2, 0.011], color: C.gridLine, roughness: 1, kind: "grid-line" });
  }
  for (let y = step; y < G.height; y += step) {
    out.push({ name: `grid-sh-${y.toFixed(1)}`, center: [sx, y, (G.sideZ0 + G.sideZ1) / 2], half: [0.011, 0.011, (G.sideZ1 - G.sideZ0) / 2], color: C.gridLine, roughness: 1, kind: "grid-line" });
  }
  return out;
}

/** the low dark walls: two perimeter runs and the L-shaped corner wall (corner-a / corner-b) */
export const WALLS: BoxSpec[] = raw.walls.map((w) => ({
  name: w.name,
  center: [w.center[0], w.center[1] - 0.01, w.center[2]],
  half: w.half,
  color: KIND_COLOR[w.kind] ?? C.wall,
  roughness: w.kind === "plinth" ? 1 : 0.95,
  kind: w.kind,
}));

export const CRATES: BoxSpec[] = raw.crates.map((c) => ({
  name: c.name,
  center: [c.center[0], c.center[1] - 0.01, c.center[2]],
  half: c.half,
  color: KIND_COLOR[c.kind] ?? C.crate,
  roughness: c.kind === "sandbag" ? 1 : 0.92,
  kind: c.kind,
}));

/** a thin lighter cap on each low wall, so a top edge reads as a top edge and not a lit face */
export function wallCaps(): BoxSpec[] {
  return WALLS.filter((w) => w.kind === "wall").map((w) => ({
    name: `${w.name}-cap`,
    center: [w.center[0], w.center[1] + w.half[1] + 0.03, w.center[2]] as Vec3,
    half: [w.half[0] + 0.02, 0.028, w.half[2] + 0.02] as Vec3,
    color: C.wallTop,
    roughness: 0.95,
    kind: "cap",
  }));
}

/** a thin lighter slab on each crate top, so the tops read at a glance */
export function crateLids(): BoxSpec[] {
  return CRATES.filter((b) => b.kind === "crate").map((b) => ({
    name: `${b.name}-lid`,
    center: [b.center[0], b.center[1] + b.half[1] + 0.035, b.center[2]],
    half: [b.half[0] + 0.03, 0.033, b.half[2] + 0.03],
    color: C.crateLid,
    roughness: 0.9,
    kind: "lid",
  }));
}

/** every solid the camera, the beam and the bodies must respect (the ground is always under them) */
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

/** where a ray from `a` toward `b` first enters a box, as a fraction of the segment, or null */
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

/** the point a line of sight reaches: its target, or the face of the first solid in the way */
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
  const k = by ? Math.max(0, best - 0.004) : best;
  const end: Vec3 = [from[0] + (to[0] - from[0]) * k, from[1] + (to[1] - from[1]) * k, from[2] + (to[2] - from[2]) * k];
  return { end, blocked: by !== null, by };
}

/** the authored anchor the enemy's rifle is zeroed on (the mouth of the corner) */
export const AIM_POINT: Vec3 = (structure as unknown as { aim: Vec3 }).aim;
