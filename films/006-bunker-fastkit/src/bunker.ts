// Bunker parameters, box layout and clearance maths. Pure data and pure functions: no frame input, no random.
// All units are metres, Y up. The bunker's firing wall faces -Z; the camera starts outside in front of it.
//
// v4 geometry: the firing opening is a letterbox. A shallow 1.30 x 0.20 m niche in the front face holds a plate with
// the true 0.55 x 0.14 m slit cut in it, so from outside the eye reads one long horizontal band, never a square
// window. Behind the plate the embrasure splays, and the slit itself stays open to the sunlit plain: the opening is
// bright, not a black hole. A brow overhangs the niche and a chamfered sill catches the sun, giving the slot a hard
// top and bottom line. The interior face gets a bench, crates and a board so the last third is a room, not a slab.

export type Vec3 = [number, number, number];

/** Frozen by SPEC.md §7. */
export const outerW = 4.6;
export const outerH = 3.0;
export const depth = 12;
export const wallT = 0.42;
export const slitW = 0.55;
export const slitH = 0.14;
export const sillY = 1.02;
export const slitX = -0.30;

/** The shallow niche in the front face: 6.5 : 1, so it can only read horizontal. */
export const nicheX0 = -0.87;
export const nicheX1 = 0.27;
export const nicheY0 = 1.00;
export const nicheY1 = 1.18;
export const nicheT = 0.09; // how deep the niche sits before the slit plate
export const plateT = 0.08; // the plate's own thickness (z 0.09 .. 0.17)

/** The splayed embrasure behind the plate: only just larger than the aperture, so the opening can never read
 *  as a window through the 0.55 x 0.14 m plate. */
export const slitInnerW = 0.72;
export const slitInnerH = 0.16;

export const halfW = outerW / 2; // 2.30
export const halfWIn = halfW - wallT; // 1.88
export const roofY = 2.58;
export const floorY = -0.32; // sunken firing floor: a standing soldier's shoulder meets the slit
export const floorSlabY = -0.46;
export const doorZ0 = 3.60;
export const doorZ1 = 5.20;
export const doorTopY = 2.20;

export const slitY0 = sillY;
export const slitY1 = sillY + slitH;
export const slitYMid = (slitY0 + slitY1) / 2; // 1.09
export const slitX0 = slitX - slitW / 2; // -0.575
export const slitX1 = slitX + slitW / 2; // -0.025
export const bX0 = slitX - slitInnerW / 2; // -0.80
export const bX1 = slitX + slitInnerW / 2; // 0.20
export const bY0 = slitYMid - slitInnerH / 2; // 0.85
export const bY1 = slitYMid + slitInnerH / 2; // 1.33
export const plateZ0 = nicheT; // 0.09
export const plateZ1 = nicheT + plateT; // 0.17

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
  /** radians, XYZ: a chamfer, a leaning ladder, a tipped stone */
  rotation?: Vec3;
}

const box = (
  name: string,
  min: Vec3,
  max: Vec3,
  color: string,
  kind: "structure" | "detail" = "structure",
  roughness = 0.94,
  rotation?: Vec3,
): BoxSpec => ({
  name,
  center: [(min[0] + max[0]) / 2, (min[1] + max[1]) / 2, (min[2] + max[2]) / 2],
  half: [(max[0] - min[0]) / 2, (max[1] - min[1]) / 2, (max[2] - min[2]) / 2],
  color,
  kind,
  roughness,
  ...(rotation ? { rotation } : {}),
});

// Concrete tones: the firing wall reads a touch lighter than the shadowed interior, and the slit plate is darker
// than the wall around it, so the plate's edges — not the hole — draw the horizontal line.
const C_FRONT = "#5B6975";
const C_PLINTH = "#4E5C67";
const C_COPING = "#68757F";
const C_SIDE = "#4C5965";
const C_INNER = "#3A444C";
const C_DARK = "#20262C";
const C_PLATE = "#333D46";
const C_STEEL = "#31383F";
const C_WOOD = "#59452F";
const C_OLIVE = "#46503A";
const C_BOARD = "#9AA6A6";

/** The bunker, built only from cuboids. The firing wall is a niche layer, a plate layer and the splayed embrasure
 *  behind it. No booleans. */
export const BUNKER_BOXES: BoxSpec[] = [
  // --- firing wall, front layer (z 0 .. 0.09): the letterbox niche ---
  box("front-left", [-halfW, floorSlabY, 0], [nicheX0, outerH, nicheT], C_FRONT),
  box("front-right", [nicheX1, floorSlabY, 0], [halfW, outerH, nicheT], C_FRONT),
  box("front-below", [nicheX0, floorSlabY, 0], [nicheX1, nicheY0, nicheT], C_FRONT),
  box("front-above", [nicheX0, nicheY1, 0], [nicheX1, outerH, nicheT], C_FRONT),
  // the brow: a shallow overhang above the niche, so its shadow draws the slit's top line
  box("niche-brow", [nicheX0 - 0.02, nicheY1, -0.045], [nicheX1 + 0.02, nicheY1 + 0.06, 0.02], C_FRONT, "detail"),
  // the sill: 18 mm of lip flush under the niche, just enough for a sun line and a shadow under it
  box("niche-sill-lip", [nicheX0 - 0.02, nicheY0 - 0.042, -0.018], [nicheX1 + 0.02, nicheY0, 0.0], C_FRONT, "detail"),
  // shallow formwork grooves across the face: scale and light on an otherwise blank slab
  box("face-groove-1", [-halfWIn, 0.50, -0.010], [halfWIn, 0.515, 0.0], "#4E5A64", "detail"),
  box("face-groove-2", [-halfWIn, 1.62, -0.010], [halfWIn, 1.635, 0.0], "#4E5A64", "detail"),
  box("face-groove-3", [-halfWIn, 2.20, -0.010], [halfWIn, 2.215, 0.0], "#4E5A64", "detail"),
  box("face-groove-v1", [-1.62, -0.04, -0.010], [-1.605, 2.48, 0.0], "#4E5A64", "detail"),
  box("face-groove-v2", [1.02, -0.04, -0.010], [1.035, 2.48, 0.0], "#4E5A64", "detail"),

  // --- slit plate (z 0.09 .. 0.17): the true 0.55 x 0.14 m aperture is cut here ---
  box("plate-left", [nicheX0, nicheY0, plateZ0], [slitX0, nicheY1, plateZ1], C_PLATE),
  box("plate-right", [slitX1, nicheY0, plateZ0], [nicheX1, nicheY1, plateZ1], C_PLATE),
  box("plate-top", [slitX0, slitY1, plateZ0], [slitX1, nicheY1, plateZ1], C_PLATE),
  box("plate-bottom", [slitX0, nicheY0, plateZ0], [slitX1, slitY0, plateZ1], C_PLATE),

  // --- firing wall, inner layer (z 0.17 .. 0.42): the splayed embrasure ---
  box("front-inner-left", [-halfW, floorSlabY, plateZ1], [bX0, outerH, wallT], C_INNER),
  box("front-inner-right", [bX1, floorSlabY, plateZ1], [halfW, outerH, wallT], C_INNER),
  box("front-inner-sill", [bX0, floorSlabY, plateZ1], [bX1, bY0, wallT], C_INNER),
  box("front-inner-lintel", [bX0, bY1, plateZ1], [bX1, outerH, wallT], C_INNER),

  // --- plinth and buttresses: the face is not one flat slab ---
  box("plinth", [-halfW - 0.04, floorSlabY, -0.06], [halfW + 0.04, -0.04, 0.03], C_PLINTH, "detail"),
  box("buttress-left", [-2.12, floorSlabY, -0.26], [-1.88, 2.30, 0.02], C_PLINTH, "structure"),
  box("buttress-right", [1.66, floorSlabY, -0.26], [1.90, 2.30, 0.02], C_PLINTH, "structure"),
  box("buttress-cap-left", [-2.16, 2.30, -0.30], [-1.84, 2.40, 0.04], C_COPING, "detail"),
  box("buttress-cap-right", [1.62, 2.30, -0.30], [1.94, 2.40, 0.04], C_COPING, "detail"),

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
  box("coping-front", [-halfW - 0.08, outerH, -0.16], [halfW + 0.08, outerH + 0.12, 0.08], C_COPING, "detail"),
  box("coping-step", [-halfW - 0.03, outerH + 0.12, -0.10], [halfW + 0.03, outerH + 0.18, 0.04], C_FRONT, "detail"),
  box("floor", [-halfWIn, floorSlabY, wallT], [halfWIn, floorY, depth - wallT], C_INNER),
  box("entry-step", [halfWIn, floorY, doorZ0], [halfW, 0, doorZ1], C_INNER, "detail"),

  // --- entrance frame ---
  box("door-frame-front", [halfWIn, floorSlabY, doorZ0 - 0.08], [halfW + 0.04, doorTopY, doorZ0], C_STEEL, "detail"),
  box("door-frame-rear", [halfWIn, floorSlabY, doorZ1], [halfW + 0.04, doorTopY, doorZ1 + 0.08], C_STEEL, "detail"),
  box("door-frame-head", [halfWIn, doorTopY, doorZ0], [halfW + 0.04, doorTopY + 0.10, doorZ1], C_STEEL, "detail"),

  // --- formwork joints on the inner face of the firing wall ---
  box("inner-joint-1", [-halfWIn, 0.44, 0.423], [halfWIn, 0.448, 0.433], "#2C353C", "detail"),
  box("inner-joint-2", [-halfWIn, 1.62, 0.423], [halfWIn, 1.628, 0.433], "#2C353C", "detail"),
  box("inner-joint-3", [-halfWIn, 2.24, 0.423], [halfWIn, 2.248, 0.433], "#2C353C", "detail"),
  box("inner-joint-v1", [-1.55, floorY, 0.423], [-1.542, roofY, 0.433], "#2C353C", "detail"),
  box("inner-joint-v2", [1.15, floorY, 0.423], [1.158, roofY, 0.433], "#2C353C", "detail"),

  // --- interior ribs, beams and a hanging cable ---
  box("rib-left-1", [-halfWIn, 0, 2.90], [-halfWIn + 0.14, roofY, 3.12], C_INNER, "detail"),
  box("rib-left-2", [-halfWIn, 0, 6.40], [-halfWIn + 0.14, roofY, 6.62], C_INNER, "detail"),
  box("rib-left-3", [-halfWIn, 0, 9.80], [-halfWIn + 0.14, roofY, 10.02], C_INNER, "detail"),
  box("rib-right-1", [halfWIn - 0.14, 0, 5.60], [halfWIn, roofY, 5.82], C_INNER, "detail"),
  box("rib-right-2", [halfWIn - 0.14, 0, 7.90], [halfWIn, roofY, 8.12], C_INNER, "detail"),
  box("rib-right-3", [halfWIn - 0.14, 0, 10.60], [halfWIn, roofY, 10.82], C_INNER, "detail"),
  box("beam-1", [-halfWIn, roofY - 0.20, 3.55], [halfWIn, roofY, 3.82], C_INNER, "detail"),
  box("beam-2", [-halfWIn, roofY - 0.20, 6.55], [halfWIn, roofY, 6.82], C_INNER, "detail"),
  box("beam-3", [-halfWIn, roofY - 0.20, 9.35], [halfWIn, roofY, 9.62], C_INNER, "detail"),

  // --- inside the room: a bench, crates, boxes, a board on the wall ---
  box("bench-top", [-1.86, 0.16, 4.40], [-1.56, 0.24, 6.40], C_WOOD, "detail"),
  box("bench-leg-a", [-1.84, floorY, 4.42], [-1.58, 0.16, 4.52], C_WOOD, "detail"),
  box("bench-leg-b", [-1.84, floorY, 6.28], [-1.58, 0.16, 6.38], C_WOOD, "detail"),
  box("crate-a", [-1.42, floorY, 2.10], [-0.62, 0.16, 2.78], C_OLIVE, "detail"),
  box("crate-a-lid", [-1.46, 0.16, 2.06], [-0.58, 0.21, 2.82], "#525C44", "detail"),
  box("crate-b", [0.62, floorY, 2.55], [1.34, 0.10, 3.22], C_OLIVE, "detail"),
  box("ammo-1", [-1.28, 0.21, 2.20], [-0.86, 0.34, 2.52], "#5A6244", "detail"),
  box("ammo-2", [-1.10, 0.21, 2.62], [-0.68, 0.34, 2.72], "#5A6244", "detail"),
  box("board-map", [0.46, 0.86, wallT], [1.34, 1.66, wallT + 0.015], C_BOARD, "detail"),
  box("board-frame", [0.44, 0.84, wallT], [1.36, 1.68, wallT + 0.008], "#2F353A", "detail"),
  box("ladder-rail-a", [-1.86, 0.10, 8.20], [-1.82, 2.30, 8.26], C_WOOD, "detail"),
  box("ladder-rail-b", [-1.86, 0.10, 8.70], [-1.82, 2.30, 8.76], C_WOOD, "detail"),
  box("ladder-rung-1", [-1.86, 0.70, 8.20], [-1.82, 0.75, 8.76], C_WOOD, "detail"),
  box("ladder-rung-2", [-1.86, 1.40, 8.20], [-1.82, 1.45, 8.76], C_WOOD, "detail"),

  // --- concrete formwork joints on the outside faces ---
  box("joint-front-1", [-2.05, 0.02, -0.012], [-2.03, outerH - 0.02, 0.0], C_INNER, "detail"),
  box("joint-front-2", [1.55, 0.02, -0.012], [1.57, outerH - 0.02, 0.0], C_INNER, "detail"),
  box("joint-front-3", [-halfWIn, 1.55, -0.012], [halfWIn, 1.57, 0.0], C_INNER, "detail"),
  // formwork on the side wall the camera passes on its way to the entrance: three shallow joints, so the face is
  // never one flat field when it fills the frame (SOLID, deterministic, 4 mm proud).
  box("side-joint-v1", [halfW, 0.02, 1.28], [halfW + 0.014, outerH - 0.02, 1.31], "#4A5661", "detail"),
  box("side-joint-v2", [halfW, 0.02, 2.66], [halfW + 0.014, outerH - 0.02, 2.69], "#4A5661", "detail"),
  box("side-joint-h1", [halfW, 1.525, 0.02], [halfW + 0.014, 1.555, 3.58], "#4A5661", "detail"),
  box("side-joint-h2", [halfW, 0.62, 0.02], [halfW + 0.014, 0.65, 3.58], "#4A5661", "detail"),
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
