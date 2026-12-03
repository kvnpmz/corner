// Bunker set: tan maze block, white stairs, grey concrete cover, blue grid
// surround and a red laser line. Built from flat cuboids for cheap renders.
import { PointLight } from "raea/light";
import { Cuboid, Mesh3d } from "raea/mesh";
import { StandardMaterial } from "raea/pbr";
import { Transform } from "raea/transform";

const TAN = "#C8A76A";
const TAN_DARK = "#8E7442";
const WHITE = "#E8E2D2";
const GRAY = "#77808A";
const GRAY_DARK = "#4C555E";
const DARK = "#151A20";
const RED = "#FF3B30";
const BLUE = "#2E6FA8";
const CYAN = "#7FD8FF";

function box(key: string, at: [number, number, number],
             half: [number, number, number], colour: string, emissive = false) {
  return (
    <Mesh3d key={key} allowOverlap transform={Transform.fromXyz(at[0], at[1], at[2])}>
      <Cuboid half_size={half} />
      <StandardMaterial base_color={colour}
        emissive={emissive ? colour : "#000000"}
        emissive_intensity={emissive ? 1.6 : 0}
        perceptual_roughness={emissive ? 0.4 : 0.94} />
    </Mesh3d>
  );
}

export function BunkerSet() {
  const stairs = [];
  for (let i = 0; i < 8; i++) {
    const t = i / 7;
    const z = 2.45 - t * 1.85;
    const y = 0.075 + t * 0.92;
    stairs.push(box("step" + i, [-0.35, y, z], [0.56, 0.06, 0.15], WHITE));
    stairs.push(box("step-side" + i, [-0.35, y - 0.07, z], [0.62, 0.07, 0.13], GRAY_DARK));
  }

  // Blue grid ground outside the bunker, and a blue grid wall at the horizon.
  const grid = [box("blue-ground", [0, 0.02, -11], [20, 0.01, 8], BLUE)];
  for (let x = -20; x <= 20; x += 1) {
    grid.push(box("bg-x" + x, [x, 0.033, -11], [0.012, 0.008, 8], CYAN));
  }
  for (let z = -19; z <= -3; z += 1) {
    grid.push(box("bg-z" + z, [0, 0.033, z], [20, 0.008, 0.012], CYAN));
  }
  grid.push(box("blue-wall", [0, 4, -19.4], [20, 4, 0.05], BLUE));
  for (let x = -20; x <= 20; x += 1) {
    grid.push(box("bw-x" + x, [x, 4, -19.34], [0.012, 4, 0.01], CYAN));
  }
  for (let y = 0; y <= 8; y += 1) {
    grid.push(box("bw-y" + y, [0, y, -19.34], [20, 0.012, 0.01], CYAN));
  }

  return (
    <>
      {grid}

      {/* Open tan courtyard. Thin walls leave room for the soldiers. */}
      {box("pit-floor", [0.05, 0.0, -0.9], [2.3, 0.02, 2.45], TAN)}
      {box("wall-l", [-2.35, 0.42, -0.9], [0.1, 0.42, 2.45], TAN)}
      {box("wall-r", [2.45, 0.42, -0.9], [0.1, 0.42, 2.45], TAN)}
      {box("wall-back", [0.05, 0.42, -3.35], [2.45, 0.42, 0.1], TAN)}
      {box("roof", [0.1, 0.95, -0.5], [2.1, 0.1, 1.1], TAN)}
      {box("roof-cap", [0.1, 1.06, 0.61], [2.12, 0.035, 0.12], WHITE)}
      {box("roof-edge", [2.2, 0.42, -0.9], [0.08, 0.42, 2.35], TAN_DARK)}
      {box("parapet", [0.1, 1.14, 0.66], [2.12, 0.08, 0.1], WHITE)}
      {stairs}

      {/* White-topped concrete cover around the stairwell. */}
      {box("cover-left", [-1.55, 0.62, -0.45], [0.2, 0.62, 1.25], GRAY)}
      {box("cover-left-cap", [-1.55, 1.25, -0.45], [0.22, 0.04, 1.27], WHITE)}
      {box("cover-mid", [-0.62, 0.62, -1.15], [0.28, 0.62, 0.28], GRAY)}
      {box("cover-mid-cap", [-0.62, 1.25, -1.15], [0.3, 0.04, 0.3], WHITE)}

      {/* Grey doorway wall: dark door on the left, small slit window on the right. */}
      {box("door-jamb-l", [-1.78, 0.66, -2.45], [0.14, 0.66, 0.12], GRAY)}
      {box("door-jamb-r", [-0.86, 0.66, -2.45], [0.14, 0.66, 0.12], GRAY)}
      {box("door-lintel", [-1.32, 1.4, -2.45], [0.62, 0.12, 0.12], GRAY)}
      {box("door-dark", [-1.32, 0.5, -2.52], [0.42, 0.5, 0.02], DARK)}
      {box("slit-wall", [-0.15, 0.66, -2.45], [0.5, 0.66, 0.12], GRAY)}
      {box("slit-open", [-0.12, 0.78, -2.37], [0.13, 0.13, 0.02], WHITE)}
      {box("slit-dark", [-0.12, 0.78, -2.39], [0.09, 0.09, 0.01], DARK)}
      {box("door-cap", [-1.0, 1.54, -2.45], [1.1, 0.04, 0.14], WHITE)}
      {box("laser", [-0.2, 0.62, -2.2], [1.15, 0.012, 0.012], RED, true)}

      <PointLight transform={Transform.fromXyz(0, 1.6, 0)}
                  color="#FFD9A0" intensity={2600} />
    </>
  );
}
