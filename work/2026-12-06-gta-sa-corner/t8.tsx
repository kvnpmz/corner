import { AbsoluteFill, Composition, registerRoot, staticFile } from "raea";
import { Model, ToneMapping } from "raea/3d";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Transform } from "raea/transform";
import { Camera3d } from "raea/camera";

function A() {
  return (
    <AbsoluteFill style={{ background: "#8a9298" }}>
      <Camera3d transform={Transform.fromXyz(0, 1.0, 6.0).lookingAt([0, 0.7, 0])}
        projection={{ Perspective: { fov: 2 * Math.atan(12 / 35) } }} />
      <ToneMapping mode="none" />
      <AmbientLight color="#C4CBD2" brightness={2600} />
      <DirectionalLight color="#F6F6F2" illuminance={7000}
        transform={Transform.fromXyz(-4, 8, -6).lookingAt([0, 0, 0])} shadow_maps_enabled />
      <Model src={staticFile("cast/carl_Walk0.glb")} position={[-1.8, 0, 0]} />
      <Model src={staticFile("cast/carl_Walk1.glb")} position={[-0.9, 0, 0]} />
      <Model src={staticFile("cast/carl_Walk2.glb")} position={[0, 0, 0]} />
      <Model src={staticFile("cast/carl_Walk3.glb")} position={[0.9, 0, 0]} />
      <Model src={staticFile("cast/carl_Drive0.glb")} position={[1.8, 0, 0]} />
    </AbsoluteFill>
  );
}

registerRoot(() => <Composition id="a" component={A} width={900} height={900} fps={30} durationInFrames={30} />);
