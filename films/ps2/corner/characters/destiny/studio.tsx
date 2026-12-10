import { AbsoluteFill, staticFile } from "raea";
import {
  AntiAliasing, Bloom, DepthOfField, Model, Shadows, ToneMapping,
} from "raea/3d";
import { StandardMaterial } from "raea/pbr";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Transform } from "raea/transform";
import { Camera3d } from "raea/camera";
import { Cuboid, Mesh3d } from "raea/mesh";

type V3 = [number, number, number];
const LENS = 44;
const fov = (mm: number) => 2 * Math.atan(12 / mm);

export function Studio({ glb, seat = false, az = 0 }: { glb: string; seat?: boolean; az?: number }) {
  const c0: V3 = [1.60, 0.32, 3.35];
  const a = (az * Math.PI) / 180;
  const cam: V3 = [c0[0] * Math.cos(a) + c0[2] * Math.sin(a), c0[1], -c0[0] * Math.sin(a) + c0[2] * Math.cos(a)];
  const look: V3 = [0, 0.08, 0.05];
  const dist = Math.hypot(cam[0] - look[0], cam[1] - look[1], cam[2] - look[2]);
  return (
    <AbsoluteFill style={{ background: "#8d99a6" }}>
      <Camera3d transform={Transform.fromXyz(...cam).lookingAt(look)}
        projection={{ Perspective: { fov: fov(LENS) } }}>
        <DepthOfField focal_distance={dist} aperture_f_stops={11} />
      </Camera3d>
      <ToneMapping mode="agx" exposure={-0.9} />
      <AntiAliasing mode="smaa" />
      <Bloom intensity={0.12} threshold={0.9} />
      <AmbientLight color="#c9d3e0" brightness={1400} />
      <DirectionalLight color="#fff3e4" illuminance={13000}
        transform={Transform.fromXyz(-4, 5, 3).lookingAt([0, 0, 0])} shadow_maps_enabled />
      <Shadows distance={20} mapSize={4096} />
      <Mesh3d transform={Transform.fromXyz(0, -0.83, 0)}>
        <Cuboid half_size={[6, 0.05, 6]} />
        <StandardMaterial base_color="#6f7a84" perceptual_roughness={0.95} />
      </Mesh3d>
      {seat && (
        <Mesh3d allowOverlap transform={Transform.fromXyz(0, 0.02, -0.04)}>
          <Cuboid half_size={[0.26, 0.10, 0.20]} />
          <StandardMaterial base_color="#4f575e" perceptual_roughness={0.9} />
        </Mesh3d>
      )}
      <Model name="hero" src={staticFile(glb)} position={[0, 0, 0]} />
    </AbsoluteFill>
  );
}
