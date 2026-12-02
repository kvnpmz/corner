import { PointLight } from "raea/light";
import { Cone, Cuboid, Cylinder, Mesh3d } from "raea/mesh";
import { StandardMaterial } from "raea/pbr";
import { Quat, Transform } from "raea/transform";

const couch = "#2457A8";
const couchDark = "#1D4789";
const cushion = "#2F66BD";
const rug = "#8C4B3E";
const rugEdge = "#C08A63";
const wood = "#B8793D";
const woodDark = "#7A4C25";
const lampMetal = "#D9C9A3";
const lampShade = "#F3D9A0";
const frameWood = "#5A3A24";
const artSky = "#6FA8C8";
const artSun = "#C8B26F";

function box(key: string, at: [number, number, number],
             half: [number, number, number], colour: string) {
  return (
    <Mesh3d key={key} allowOverlap transform={Transform.fromXyz(at[0], at[1], at[2])}>
      <Cuboid half_size={half} />
      <StandardMaterial base_color={colour} perceptual_roughness={0.96} />
    </Mesh3d>
  );
}

export function RoomSet() {
  return (
    <>
      {box("rug", [0, 0.006, -0.4], [1.6, 0.006, 1.1], rug)}
      {box("rug-front", [0, 0.01, 0.71], [1.56, 0.004, 0.02], rugEdge)}
      {box("rug-back", [0, 0.01, -1.51], [1.56, 0.004, 0.02], rugEdge)}
      {box("rug-left", [-1.6, 0.01, -0.4], [0.02, 0.004, 1.08], rugEdge)}
      {box("rug-right", [1.6, 0.01, -0.4], [0.02, 0.004, 1.08], rugEdge)}

      {box("couch-base", [0, 0.18, -0.2], [0.75, 0.18, 0.4], couch)}
      {box("couch-back", [0, 0.55, -0.58], [0.75, 0.35, 0.06], couch)}
      {box("couch-arm-l", [-0.84, 0.35, -0.2], [0.06, 0.22, 0.4], couchDark)}
      {box("couch-arm-r", [0.84, 0.35, -0.2], [0.06, 0.22, 0.4], couchDark)}
      {box("cushion-l", [-0.38, 0.39, -0.2], [0.31, 0.07, 0.16], cushion)}
      {box("cushion-r", [0.38, 0.39, -0.2], [0.31, 0.07, 0.16], cushion)}

      {box("table-top", [0, 0.36, -1.15], [0.36, 0.025, 0.2], wood)}
      {box("table-leg-1", [-0.32, 0.18, -1.31], [0.025, 0.18, 0.025], woodDark)}
      {box("table-leg-2", [0.32, 0.18, -1.31], [0.025, 0.18, 0.025], woodDark)}
      {box("table-leg-3", [-0.32, 0.18, -0.99], [0.025, 0.18, 0.025], woodDark)}
      {box("table-leg-4", [0.32, 0.18, -0.99], [0.025, 0.18, 0.025], woodDark)}

      <Mesh3d allowOverlap transform={Transform.fromXyz(-1.5, 0.65, -0.5)}>
        <Cylinder radius={0.012} half_height={0.65} />
        <StandardMaterial base_color={lampMetal} perceptual_roughness={0.72} />
      </Mesh3d>
      <Mesh3d allowOverlap transform={Transform.fromXyz(-1.5, 1.26, -0.5)
        .withRotation(Quat.fromEuler("XYZ", 0, 0, 0.04))}>
        <Cone radius={0.22} height={0.3} />
        <StandardMaterial base_color={lampShade} perceptual_roughness={0.88} />
      </Mesh3d>
      <PointLight transform={Transform.fromXyz(-1.5, 1.2, -0.5)}
                  color="#FFD9A0" intensity={6500} />

      {box("picture-frame", [1.4, 1.35, -4.8], [0.42, 0.3, 0.02], frameWood)}
      {box("picture-art", [1.4, 1.35, -4.77], [0.37, 0.25, 0.01], artSky)}
      {box("picture-sun", [1.52, 1.46, -4.75], [0.08, 0.08, 0.008], artSun)}
      {box("picture-ground", [1.4, 1.18, -4.75], [0.37, 0.07, 0.008], rugEdge)}
    </>
  );
}
