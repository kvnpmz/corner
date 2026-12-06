// The character: a low-poly male figure built from manifold solids, flat-shaded, no maps.
// Y up, metres, feet at y = 0, facing -Z. Every part is its own solid + material so the
// triangle count and the material list can be measured from what is actually drawn.
import { grow, manifold, type Solid } from "raea/3d";
import type { Vec3 } from "raea/3d";

export const HEIGHT = 1.8;

// solved albedos (evidence/scripts/palette_solve.py) - the rendered tones are the spec's
export const MAT = {
  skin: { base_color: "#66402A", perceptual_roughness: 1, metallic: 0, reflectance: 0 },
  shirt: { base_color: "#9EA3A6", perceptual_roughness: 1, metallic: 0, reflectance: 0 },
  denim: { base_color: "#274772", perceptual_roughness: 1, metallic: 0, reflectance: 0 },
  hair: { base_color: "#221A14", perceptual_roughness: 1, metallic: 0, reflectance: 0 },
  shoe: { base_color: "#2A241D", perceptual_roughness: 1, metallic: 0, reflectance: 0 },
} as const;

export type CharPart = { name: string; solid: Solid; mat: keyof typeof MAT };

const body = (sections: [number, string][]) => grow.loft(sections);

// torso: twelve sides, five rings, then squashed front-to-back into a chest
const TORSO = body([
  [1.045, "ngon 12 0.140"],
  [1.14, "ngon 12 0.152"],
  [1.27, "ngon 12 0.163"],
  [1.385, "ngon 12 0.158"],
  [1.45, "ngon 12 0.140"],
]).scale(1.06, 1, 0.64);

const HIPS = body([
  [0.9, "ngon 10 0.138"],
  [0.99, "ngon 10 0.152"],
  [1.075, "ngon 10 0.145"],
]).scale(1.04, 1, 0.7);

const NECK = body([
  [1.43, "ngon 8 0.052"],
  [1.53, "ngon 8 0.048"],
]).scale(1, 1, 0.9);

// head: ten sides, six rings, deeper than it is wide; chin at 1.538, crown at 1.80
const SKULL = body([
  [1.538, "ngon 10 0.058"],
  [1.566, "ngon 10 0.078"],
  [1.61, "ngon 10 0.09"],
  [1.675, "ngon 10 0.094"],
  [1.745, "ngon 10 0.088"],
  [1.80, "ngon 10 0.052"],
]).scale(1, 1, 1.22);

const box = (w: number, h: number, d: number, at: Vec3) => manifold.box(w, h, d).move(...at);

const NOSE = manifold.union(
  box(0.048, 0.062, 0.075, [0, 1.688, -0.128]),
  box(0.056, 0.03, 0.06, [0, 1.652, -0.12]),
);
const BROW = box(0.152, 0.026, 0.04, [0, 1.723, -0.112]);
const EAR_L = box(0.024, 0.06, 0.042, [0.092, 1.688, 0.006]);
const EAR_R = box(0.024, 0.06, 0.042, [-0.092, 1.688, 0.006]);
const CHIN = box(0.062, 0.03, 0.042, [0, 1.548, -0.1]);

const HEAD = manifold.union(SKULL, NOSE, BROW, EAR_L, EAR_R, CHIN);

const HAIR = manifold.union(
  box(0.198, 0.062, 0.214, [0, 1.769, 0.004]),
  box(0.198, 0.17, 0.05, [0, 1.7, 0.1]),
  box(0.028, 0.06, 0.1, [0.088, 1.738, -0.06]),
);
const EYE_L = box(0.03, 0.012, 0.01, [0.038, 1.7, -0.112]);
const EYE_R = box(0.03, 0.012, 0.01, [-0.038, 1.7, -0.112]);

// a limb: an n-sided lathe from y0 to y1, tapering, then slid into place
function limb(x: number, y0: number, y1: number, r0: number, r1: number, segs: number, depth = 1) {
  const mid = (y0 + y1) / 2;
  const rmid = (r0 + r1) / 2;
  return body([
    [y0, `ngon ${segs} ${r0}`],
    [mid, `ngon ${segs} ${rmid * 1.04}`],
    [y1, `ngon ${segs} ${r1}`],
  ])
    .scale(1, 1, depth)
    .move(x, 0, 0);
}

const THIGH_L = limb(0.092, 0.47, 0.93, 0.068, 0.086, 10, 0.95);
const THIGH_R = limb(-0.092, 0.47, 0.93, 0.068, 0.086, 10, 0.95);
const SHIN_L = limb(0.092, 0.075, 0.49, 0.048, 0.064, 9, 0.92);
const SHIN_R = limb(-0.092, 0.075, 0.49, 0.048, 0.064, 9, 0.92);

const SOLE_L = box(0.115, 0.028, 0.295, [0.093, 0.014, -0.04]);
const SOLE_R = box(0.115, 0.028, 0.295, [-0.093, 0.014, -0.04]);
const SHOE_L = box(0.112, 0.078, 0.28, [0.093, 0.064, -0.038]);
const SHOE_R = box(0.112, 0.078, 0.28, [-0.093, 0.064, -0.038]);
const TOECAP_L = box(0.11, 0.052, 0.055, [0.093, 0.046, -0.155]);
const TOECAP_R = box(0.11, 0.052, 0.055, [-0.093, 0.046, -0.155]);

const UARM_L = limb(0.144, 1.15, 1.405, 0.05, 0.056, 8);
const UARM_R = limb(-0.144, 1.15, 1.405, 0.05, 0.056, 8);
const DELT_L = limb(0.143, 1.375, 1.462, 0.058, 0.046, 8);
const DELT_R = limb(-0.143, 1.375, 1.462, 0.058, 0.046, 8);
const FARM_L = limb(0.153, 0.955, 1.17, 0.046, 0.053, 8);
const FARM_R = limb(-0.153, 0.955, 1.17, 0.046, 0.053, 8);
const HAND_L = box(0.076, 0.13, 0.058, [0.158, 0.9, -0.008]);
const HAND_R = box(0.076, 0.13, 0.058, [-0.158, 0.9, -0.008]);
const THUMB_L = box(0.034, 0.062, 0.032, [0.135, 0.938, -0.05]);
const THUMB_R = box(0.034, 0.062, 0.032, [-0.135, 0.938, -0.05]);
const KNUCK_L = box(0.072, 0.028, 0.056, [0.158, 0.843, -0.01]);
const KNUCK_R = box(0.072, 0.028, 0.056, [-0.158, 0.843, -0.01]);

const COLLAR = body([
  [1.452, "ngon 10 0.078"],
  [1.478, "ngon 10 0.084"],
]).scale(1, 1, 0.76);
const BELT = body([
  [1.052, "ngon 10 0.152"],
  [1.072, "ngon 10 0.152"],
]).scale(1.04, 1, 0.72);

export const CHAR_PARTS: CharPart[] = [
  { name: "head", solid: HEAD, mat: "skin" },
  { name: "hair", solid: HAIR, mat: "hair" },
  { name: "eye_l", solid: EYE_L, mat: "hair" },
  { name: "eye_r", solid: EYE_R, mat: "hair" },
  { name: "neck", solid: NECK, mat: "skin" },
  { name: "torso", solid: TORSO, mat: "shirt" },
  { name: "collar", solid: COLLAR, mat: "shirt" },
  { name: "hips", solid: HIPS, mat: "denim" },
  { name: "belt", solid: BELT, mat: "denim" },
  { name: "thigh_l", solid: THIGH_L, mat: "denim" },
  { name: "thigh_r", solid: THIGH_R, mat: "denim" },
  { name: "shin_l", solid: SHIN_L, mat: "denim" },
  { name: "shin_r", solid: SHIN_R, mat: "denim" },
  { name: "sole_l", solid: SOLE_L, mat: "shoe" },
  { name: "sole_r", solid: SOLE_R, mat: "shoe" },
  { name: "shoe_l", solid: SHOE_L, mat: "shoe" },
  { name: "shoe_r", solid: SHOE_R, mat: "shoe" },
  { name: "toecap_l", solid: TOECAP_L, mat: "shoe" },
  { name: "toecap_r", solid: TOECAP_R, mat: "shoe" },
  { name: "delt_l", solid: DELT_L, mat: "shirt" },
  { name: "delt_r", solid: DELT_R, mat: "shirt" },
  { name: "uarm_l", solid: UARM_L, mat: "shirt" },
  { name: "uarm_r", solid: UARM_R, mat: "shirt" },
  { name: "farm_l", solid: FARM_L, mat: "skin" },
  { name: "farm_r", solid: FARM_R, mat: "skin" },
  { name: "hand_l", solid: HAND_L, mat: "skin" },
  { name: "hand_r", solid: HAND_R, mat: "skin" },
  { name: "thumb_l", solid: THUMB_L, mat: "skin" },
  { name: "thumb_r", solid: THUMB_R, mat: "skin" },
  { name: "knuckle_l", solid: KNUCK_L, mat: "skin" },
  { name: "knuckle_r", solid: KNUCK_R, mat: "skin" },
];

export function triangles(): { per: Record<string, number>; total: number } {
  const per: Record<string, number> = {};
  let total = 0;
  for (const p of CHAR_PARTS) {
    const n = p.solid.triangles();
    per[p.name] = n;
    total += n;
  }
  return { per, total };
}
