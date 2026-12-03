import { Mesh3d, Cuboid, Cylinder, Sphere } from "raea/mesh";
import { StandardMaterial } from "raea/pbr";
import { Quat, Transform } from "raea/transform";

const olive = "#3D4933";
const dark = "#1B211A";
const metal = "#6E7568";
const glass = "#57D98A";

export function FieldRadio({ at = [0, 0], yaw = 0, scale = 1 }: {
  at?: [number, number];
  yaw?: number;
  scale?: number;
}) {
  const t = (x: number, y: number, z: number) =>
    Transform.fromXyz(at[0] + x * scale, y * scale, at[1] + z * scale)
      .withRotation(Quat.fromEuler("XYZ", 0, yaw, 0));
  return (
    <>
      <Mesh3d transform={t(0, 0.16, 0)}>
        <Cuboid half_size={[0.23, 0.14, 0.1]} />
        <StandardMaterial base_color={olive} perceptual_roughness={0.78} />
      </Mesh3d>
      <Mesh3d transform={t(0, 0.16, 0.102)}>
        <Cuboid half_size={[0.2, 0.115, 0.004]} />
        <StandardMaterial base_color={dark} perceptual_roughness={0.7} />
      </Mesh3d>
      <Mesh3d transform={t(-0.105, 0.17, 0.108).withRotation(Quat.fromEuler("XYZ", Math.PI / 2, 0, 0))}>
        <Cylinder radius={0.062} half_height={0.004} />
        <StandardMaterial base_color={metal} perceptual_roughness={0.5} />
      </Mesh3d>
      <Mesh3d transform={t(0.055, 0.205, 0.11)}>
        <Cuboid half_size={[0.055, 0.032, 0.003]} />
        <StandardMaterial base_color={glass} emissive={glass}
          emissive_intensity={0.85} perceptual_roughness={0.3} />
      </Mesh3d>
      <Mesh3d transform={t(0.055, 0.125, 0.11)}>
        <Cuboid half_size={[0.075, 0.014, 0.003]} />
        <StandardMaterial base_color={metal} perceptual_roughness={0.45} />
      </Mesh3d>
      <Mesh3d transform={t(-0.27, 0.3, 0)}>
        <Cuboid half_size={[0.018, 0.11, 0.02]} />
        <StandardMaterial base_color={dark} perceptual_roughness={0.6} />
      </Mesh3d>
      <Mesh3d transform={t(0.27, 0.3, 0)}>
        <Cuboid half_size={[0.018, 0.11, 0.02]} />
        <StandardMaterial base_color={dark} perceptual_roughness={0.6} />
      </Mesh3d>
      <Mesh3d transform={t(0, 0.41, 0)}>
        <Cuboid half_size={[0.275, 0.018, 0.022]} />
        <StandardMaterial base_color={dark} perceptual_roughness={0.6} />
      </Mesh3d>
      <Mesh3d transform={t(0.19, 0.58, -0.04).withRotation(Quat.fromEuler("XYZ", 0, 0, -0.12))}>
        <Cylinder radius={0.005} half_height={0.22} />
        <StandardMaterial base_color={metal} perceptual_roughness={0.35} />
      </Mesh3d>
      <Mesh3d transform={t(0.19, 0.8, -0.065)}>
        <Sphere radius={0.008} />
        <StandardMaterial base_color={olive} perceptual_roughness={0.5} />
      </Mesh3d>
      <Mesh3d transform={t(-0.23, 0.17, 0.095)}>
        <Cuboid half_size={[0.006, 0.12, 0.012]} />
        <StandardMaterial base_color={dark} perceptual_roughness={0.8} />
      </Mesh3d>
      <Mesh3d transform={t(0.23, 0.17, 0.095)}>
        <Cuboid half_size={[0.006, 0.12, 0.012]} />
        <StandardMaterial base_color={dark} perceptual_roughness={0.8} />
      </Mesh3d>
    </>
  );
}
