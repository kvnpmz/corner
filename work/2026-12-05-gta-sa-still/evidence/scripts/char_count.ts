// Char counter: exports the character as one .glb and reports its triangle count per part.
import { manifold } from "raea/3d";
import { CHAR_PARTS, triangles } from "../src/character";

export default function run() {
  const { per, total } = triangles();
  for (const [k, v] of Object.entries(per).sort((a, b) => b[1] - a[1])) console.log(`${k}: ${v}`);
  console.log(`TOTAL: ${total}`);
  const parts = CHAR_PARTS.map((p) => p.solid);
  const one = manifold.compose(...parts);
  console.log(`composed: ${one.triangles()} tris`);
  one.export("char/char.glb", "glb");
  const b = one.bounds();
  console.log(`bbox min ${b.min.map((n) => n.toFixed(3)).join(" ")} max ${b.max.map((n) => n.toFixed(3)).join(" ")}`);
  return { total, per };
}
