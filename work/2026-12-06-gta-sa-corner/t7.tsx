import { AbsoluteFill, Composition, registerRoot, staticFile } from "raea";
import { Model, ToneMapping } from "raea/3d";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Transform } from "raea/transform";
import { Camera3d } from "raea/camera";

function A() {
  return (
    <AbsoluteFill style={{ background: "#8a9298" }}>
      <Camera3d transform={Transform.fromXyz(0, 1.6, -7).lookingAt([0, 0.8, 0])}
        projection={{ Perspective: { fov: 2 * Math.atan(12 / 24) } }} />
      <ToneMapping mode="none" />
      <AmbientLight color="#C4CBD2" brightness={3200} />
      <DirectionalLight color="#F6F6F2" illuminance={8200}
        transform={Transform.fromXyz(-4, 8, -6).lookingAt([0, 0, 0])} shadow_maps_enabled />
      <Model src={staticFile("cast/driver_Drive0.glb")} position={[0, -0.45, 0]} rotation={[0, Math.PI, 0]} />
    </AbsoluteFill>
  );
}

registerRoot(() => <Composition id="a" component={A} width={720} height={960} fps={30} durationInFrames={1} />);
