import { AbsoluteFill, Composition, registerRoot, staticFile } from "raea";
import {
  AntiAliasing, Bloom, DepthOfField, Model, Shadows, ToneMapping,
} from "raea/3d";
import { StandardMaterial } from "raea/pbr";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Transform } from "raea/transform";
import { Camera3d } from "raea/camera";
import { Cuboid, Mesh3d } from "raea/mesh";

type V3 = [number, number, number];
const LENS = 45;
const fov = (mm: number) => 2 * Math.atan(12 / mm);

const HERO: V3 = [-0.42, 0.2737, -0.04];
const CROWN_Y = 0.898 + 0.2737;
const ROOF_Y = 1.219;
const X_LINE = -0.755;
const Z_LINE = -0.25;

function Caliper({ y, len = 0.30 }: { y: number; len?: number }) {
  return (
    <Mesh3d allowOverlap transform={Transform.fromXyz(X_LINE, y, Z_LINE)}>
      <Cuboid half_size={[0.003, 0.002, len]} />
      <StandardMaterial base_color="#ffcc33" perceptual_roughness={0.4} />
    </Mesh3d>
  );
}

function Still() {

  const cam: V3 = [-3.95, 0.96, 0.02];
  const look: V3 = [-0.42, 0.80, -0.16];
  const dist = Math.hypot(cam[0] - look[0], cam[1] - look[1], cam[2] - look[2]);
  const gap = ROOF_Y - CROWN_Y;
  return (
    <AbsoluteFill style={{ background: "#8d99a6" }}>
      <Camera3d transform={Transform.fromXyz(...cam).lookingAt(look)}
        projection={{ Perspective: { fov: fov(LENS) } }}>
        <DepthOfField focal_distance={dist} aperture_f_stops={16} />
      </Camera3d>
      <ToneMapping mode="agx" exposure={-0.9} />
      <AntiAliasing mode="smaa" />
      <Bloom intensity={0.12} threshold={0.9} />
      <AmbientLight color="#c9d3e0" brightness={3000} />
      <DirectionalLight color="#fff3e4" illuminance={12000}
        transform={Transform.fromXyz(-4, 5, 3).lookingAt([0, 0, 0])} shadow_maps_enabled />

      <DirectionalLight color="#eaf1ff" illuminance={9000}
        transform={Transform.fromXyz(-6, 1.6, 2.2).lookingAt([-0.4, 1.1, -0.3])} />
      <Shadows distance={20} mapSize={4096} />
      <Mesh3d allowOverlap transform={Transform.fromXyz(0, 0.08, 0)}>
        <Cuboid half_size={[6, 0.05, 6]} />
        <StandardMaterial base_color="#6f7a84" perceptual_roughness={0.95} />
      </Mesh3d>
      <Model name="car" src={staticFile("car_cut.glb")} position={[0, 0, 0]} allowOverlap />
      <Model name="hero" src={staticFile("hero_sit_car.glb")} position={HERO} allowOverlap />

      <Caliper y={CROWN_Y} />
      <Caliper y={ROOF_Y} />
      <Mesh3d allowOverlap transform={Transform.fromXyz(X_LINE, (CROWN_Y + ROOF_Y) / 2, Z_LINE + 0.27)}>
        <Cuboid half_size={[0.003, gap / 2, 0.003]} />
        <StandardMaterial base_color="#ffcc33" perceptual_roughness={0.4} />
      </Mesh3d>
    </AbsoluteFill>
  );
}

registerRoot(() => (
  <Composition id="pose" component={Still} width={1280} height={720} fps={30} durationInFrames={1} />
));
