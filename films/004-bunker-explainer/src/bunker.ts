// Bunker parameters, box layout and clearance maths. Pure data and pure functions: no frame input, no random.
// All units are metres, Y up. The bunker's firing wall faces -Z; the camera starts outside in front of it.

export type Vec3 = [number, number, number];

/** Frozen by SPEC.md §7. */
export const outerW = 4.6;
export const outerH = 2.9;
export const depth = 12;
export const wallT = 0.40;
export const slitW = 0.55;
export const slitH = 0.14;
export const sillY = 1.02;
export const slitX = -0.30;

/** The outer 0.16 m of the wall holds the narrow opening; behind it the embrasure splays out, as a real one does,
 *  so the rifle's receiver sits in the wall and only the barrel crosses the narrow slot. */
export const slitOuterT = 0.16;
export const slitInnerW = 0.75;
export const slitInnerH = 0.28;

export const halfW = outerW / 2; // 2.30
export const halfWIn = halfW - wallT; // 1.90
export const roofY = 2.50;
export const floorY = -0.32; // sunken firing floor: a standing soldier's shoulder meets the slit
export const floorSlabY = -0.42;
export const doorZ0 = 3.60;
export const doorZ1 = 5.20;
export const doorTopY = 2.20;

export const slitY0 = sillY;
export const slitY1 = sillY + slitH;
export const slitYMid = (slitY0 + slitY1) / 2; // 1.09
export const slitX0 = slitX - slitW / 2; // -0.575
export const slitX1 = slitX + slitW / 2; // -0.025
export const bX0 = slitX - slitInnerW / 2; // -0.775
export const bX1 = slitX + slitInnerW / 2; // 0.175
export const bY0 = slitYMid - slitInnerH / 2; // 0.88
export const bY1 = slitYMid + slitInnerH / 2; // 1.30

export interface Aabb {
  name: string;
  min: Vec3;
  max: Vec3;
}

export interface BoxSpec {
  name: string;
  center: Vec3;
  half: Vec3;
  color: string;
  roughness?: number;
  /** "structure" boxes the camera must clear; "detail" boxes too (a camera never passes through a coping). */
  kind: "structure" | "detail";
}

const box = (
  name: string,
  min: Vec3,
  max: Vec3,
  color: string,
  kind: "structure" | "detail" = "structure",
  roughness = 0.94,
): BoxSpec => ({
  name,
  center: [(min[0] + max[0]) / 2, (min[1] + max[1]) / 2, (min[2] + max[2]) / 2],
  half: [(max[0] - min[0]) / 2, (max[1] - min[1]) / 2, (max[2] - min[2]) / 2],
  color,
  kind,
  roughness,
});

// Concrete tones: the firing wall reads a touch lighter than the shadowed interior.
const C_FRONT = "#56646F";
const C_SIDE = "#4C5865";
const C_INNER = "#4B5560";
const C_DARK = "#1F242A";
const C_RECESS = "#1C2126";
const C_STEEL = "#31383F";
const C_SHADOW = "#14181D";

/** The bunker, built only from cuboids. The firing wall is four boxes around the slit (outer layer) and four more
 *  around the splayed embrasure behind it. No booleans. */
export const BUNKER_BOXES: BoxSpec[] = [
  // --- firing wall, outer layer (z 0 .. 0.16): a wide niche, not a rabbit-hole in a flat slab ---
  box("front-jamb-left", [-halfW, floorSlabY, 0], [-0.70, outerH, slitOuterT], C_FRONT),
  box("front-jamb-right", [0.10, floorSlabY, 0], [halfW, outerH, slitOuterT], C_FRONT),
  box("front-sill", [-0.70, floorSlabY, 0], [0.10, 0.94, slitOuterT], C_FRONT),
  box("front-lintel", [-0.70, 1.24, 0], [0.10, outerH, slitOuterT], C_FRONT),

  // --- the slit plate behind the niche (z 0.16 .. 0.24): the narrow opening is cut here ---
  box("slit-plate-left", [-0.70, 0.94, slitOuterT], [slitX0, 1.24, 0.24], C_SHADOW),
  box("slit-plate-right", [slitX1, 0.94, slitOuterT], [0.10, 1.24, 0.24], C_SHADOW),
  box("slit-plate-top", [slitX0, slitY1, slitOuterT], [slitX1, 1.24, 0.24], C_SHADOW),
  box("slit-plate-bottom", [slitX0, 0.94, slitOuterT], [slitX1, slitY0, 0.24], C_SHADOW),

  // --- firing wall, inner layer (z 0.24 .. 0.40): the splayed embrasure ---
  box("front-inner-jamb-left", [-halfW, floorSlabY, 0.24], [bX0, outerH, wallT], C_INNER),
  box("front-inner-jamb-right", [bX1, floorSlabY, 0.24], [halfW, outerH, wallT], C_INNER),
  box("front-inner-sill", [bX0, floorSlabY, 0.24], [bX1, bY0, wallT], C_INNER),
  box("front-inner-lintel", [bX0, bY1, 0.24], [bX1, outerH, wallT], C_INNER),

  // --- side walls; the right one carries the entrance ---
  box("wall-left", [-halfW, floorSlabY, 0], [-halfWIn, outerH, depth], C_SIDE),
  box("wall-right-front", [halfWIn, floorSlabY, 0], [halfW, outerH, doorZ0], C_SIDE),
  box("wall-right-rear", [halfWIn, floorSlabY, doorZ1], [halfW, outerH, depth], C_SIDE),
  box("wall-right-door-lintel", [halfWIn, doorTopY, doorZ0], [halfW, outerH, doorZ1], C_SIDE),

  // --- rear wall, with a vent slot high up ---
  box("wall-rear-left", [-halfW, floorSlabY, depth - wallT], [-0.90, outerH, depth], C_SIDE),
  box("wall-rear-right", [0.90, floorSlabY, depth - wallT], [halfW, outerH, depth], C_SIDE),
  box("wall-rear-sill", [-0.90, floorSlabY, depth - wallT], [0.90, 1.96, depth], C_SIDE),
  box("wall-rear-lintel", [-0.90, 2.60, depth - wallT], [0.90, outerH, depth], C_SIDE),
  box("vent-rear", [-0.90, 1.96, depth - wallT - 0.02], [0.90, 2.60, depth - wallT + 0.02], C_DARK, "detail"),

  // --- roof, floor, coping ---
  box("roof", [-halfW, roofY, 0], [halfW, outerH, depth], C_SIDE),
  box("coping-front", [-halfW - 0.06, outerH, -0.10], [halfW + 0.06, outerH + 0.10, 0.10], C_FRONT, "detail"),
  box("floor", [-halfWIn, floorSlabY, wallT], [halfWIn, floorY, depth - wallT], C_INNER),
  box("entry-step", [halfWIn, floorY, doorZ0], [halfW, 0, doorZ1], C_INNER, "detail"),

  // --- entrance frame ---
  box("door-frame-front", [halfWIn, floorSlabY, doorZ0 - 0.07], [halfW + 0.03, doorTopY, doorZ0], C_STEEL, "detail"),
  box("door-frame-rear", [halfWIn, floorSlabY, doorZ1], [halfW + 0.03, doorTopY, doorZ1 + 0.07], C_STEEL, "detail"),
  box("door-frame-head", [halfWIn, doorTopY, doorZ0], [halfW + 0.03, doorTopY + 0.08, doorZ1], C_STEEL, "detail"),

  // --- formwork joints on the inner face of the firing wall: scale on an otherwise blank slab ---
  box("inner-joint-1", [-halfWIn, 0.60, 0.402], [halfWIn, 0.608, 0.412], "#2A323A", "detail"),
  box("inner-joint-2", [-halfWIn, 1.62, 0.402], [halfWIn, 1.628, 0.412], "#2A323A", "detail"),
  box("inner-joint-3", [-halfWIn, 2.24, 0.402], [halfWIn, 2.248, 0.412], "#2A323A", "detail"),
  box("inner-joint-v1", [-1.55, floorY, 0.402], [-1.542, roofY, 0.412], "#2A323A", "detail"),
  box("inner-joint-v2", [1.15, floorY, 0.402], [1.158, roofY, 0.412], "#2A323A", "detail"),

  // --- interior ribs and beams: depth without decoration ---
  box("rib-left-1", [-halfWIn, 0, 2.90], [-halfWIn + 0.12, roofY, 3.10], C_INNER, "detail"),
  box("rib-left-2", [-halfWIn, 0, 6.40], [-halfWIn + 0.12, roofY, 6.60], C_INNER, "detail"),
  box("rib-left-3", [-halfWIn, 0, 9.80], [-halfWIn + 0.12, roofY, 10.00], C_INNER, "detail"),
  box("rib-right-1", [halfWIn - 0.12, 0, 5.60], [halfWIn, roofY, 5.80], C_INNER, "detail"),
  box("rib-right-2", [halfWIn - 0.12, 0, 7.90], [halfWIn, roofY, 8.10], C_INNER, "detail"),
  box("rib-right-3", [halfWIn - 0.12, 0, 10.60], [halfWIn, roofY, 10.80], C_INNER, "detail"),
  box("beam-1", [-halfWIn, roofY - 0.16, 3.55], [halfWIn, roofY, 3.80], C_INNER, "detail"),
  box("beam-2", [-halfWIn, roofY - 0.16, 6.55], [halfWIn, roofY, 6.80], C_INNER, "detail"),
  box("beam-3", [-halfWIn, roofY - 0.16, 9.35], [halfWIn, roofY, 9.60], C_INNER, "detail"),

  // --- concrete formwork joints on the outside faces: the wall's construction shows ---
  box("joint-front-1", [-2.05, 0.02, -0.012], [-2.03, outerH - 0.02, 0.0], C_INNER, "detail"),
  box("joint-front-2", [1.55, 0.02, -0.012], [1.57, outerH - 0.02, 0.0], C_INNER, "detail"),
  box("joint-front-3", [-halfWIn, 1.55, -0.012], [halfW, 1.57, 0.0], C_INNER, "detail"),
  box("joint-side-1", [halfW, 0.02, 5.20], [halfW + 0.012, outerH - 0.02, 5.22], C_INNER, "detail"),
  box("joint-side-2", [halfW, 0.02, 8.90], [halfW + 0.012, outerH - 0.02, 8.92], C_INNER, "detail"),
];

/** Everything the camera must stay 0.40 m clear of. */
export const OBSTACLES: Aabb[] = BUNKER_BOXES.map((b) => ({
  name: b.name,
  min: [b.center[0] - b.half[0], b.center[1] - b.half[1], b.center[2] - b.half[2]],
  max: [b.center[0] + b.half[0], b.center[1] + b.half[1], b.center[2] + b.half[2]],
}));

/** Distance from a point to an axis-aligned box (0 inside). */
export function aabbDistance(p: Vec3, box: Aabb): number {
  let sum = 0;
  for (let i = 0; i < 3; i += 1) {
    const lo = box.min[i];
    const hi = box.max[i];
    const d = p[i] < lo ? lo - p[i] : p[i] > hi ? p[i] - hi : 0;
    sum += d * d;
  }
  return Math.sqrt(sum);
}

export function nearestObstacle(p: Vec3): { distance: number; name: string } {
  let best = { distance: Number.POSITIVE_INFINITY, name: "" };
  for (const b of OBSTACLES) {
    const d = aabbDistance(p, b);
    if (d < best.distance) best = { distance: d, name: b.name };
  }
  return best;
}

export function insideBox(p: Vec3, box: Aabb): boolean {
  return (
    p[0] > box.min[0] && p[0] < box.max[0] &&
    p[1] > box.min[1] && p[1] < box.max[1] &&
    p[2] > box.min[2] && p[2] < box.max[2]
  );
}
