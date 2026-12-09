import { AbsoluteFill, Composition, registerRoot, staticFile, useCurrentFrame } from "raea";
import { Model, Shadows, ToneMapping } from "raea/3d";
import { StandardMaterial } from "raea/pbr";
import { Srgba } from "raea/color";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Transform } from "raea/transform";
import { Camera3d } from "raea/camera";
// the target's framing: in front of the car (nose +z), through the windscreen at both seated men.
// frame 0 dead-on at eye height, frame 1 a 3/4 from the kerb side.  The film's own lights.
const CAMS: [number, number, number][] = [[0.15, 1.30, 2.9], [-2.2, 1.35, 2.4]];
function Glass() {
  return <StandardMaterial material="carglass" base_color={Srgba.hex("#3E4C4A").with_alpha(0.22)} alpha_mode="Blend"
    perceptual_roughness={0.18} metallic={0} reflectance={0.15} />;
}
function S() {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "#B4BBC1" }}>
      <Camera3d transform={Transform.fromXyz(...CAMS[f]).lookingAt([0, 0.95, -0.1])}
        projection={{ Perspective: { fov: 0.75 } }} />
      <ToneMapping mode="none" />
      <AmbientLight color="#C4CBD2" brightness={3400} />
      <DirectionalLight color="#F6F6F2" illuminance={8600}
        transform={Transform.fromXyz(-14, 34, -30).lookingAt([-2, 0, -86])} shadow_maps_enabled />
      <Shadows distance={80} firstCascade={8} mapSize={4096} filter="hardware" />
      <Model src={staticFile("car.glb")}><Glass /></Model>
      <Model src={staticFile("car_door_w.glb")} position={[-0.955, 0, 0.40]} allowOverlap><Glass /></Model>
      <Model src={staticFile("cast/carl_Drive0.glb")} position={[-0.42, -0.0944, -0.05]} />
      <Model src={staticFile("cast/driver_Drive0.glb")} position={[0.42, -0.0829, -0.05]} />
    </AbsoluteFill>
  );
}
registerRoot(() => <Composition id="ws" component={S} width={720} height={540} fps={30} durationInFrames={2} />);
