import { AbsoluteFill, Composition, registerRoot, staticFile } from "raea";
import { Model, ToneMapping } from "raea/3d";
import { Mesh3d, Cuboid } from "raea/mesh";
import { StandardMaterial } from "raea/pbr";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Transform } from "raea/transform";
import { Camera3d } from "raea/camera";
import { Surface } from "./src/textures";

// a wide look down the street from 30 m up, to see what the set actually is
function T() {
  return (
    <AbsoluteFill style={{ background: "#4F88BB" }}>
      <Camera3d
        transform={Transform.fromXyz(30, 26, 60).lookingAt([0, 2, -60])}
        projection={{ Perspective: { fov: (2 * Math.atan(12 / 24)) } }}
      />
      <ToneMapping mode="none" />
      <AmbientLight color="#8A7A6A" brightness={479} />
      <DirectionalLight color="#FFC07A" transform={Transform.fromXyz(20, 40, 10).lookingAt([0, 0, -40])} illuminance={7300} />
      <Model src={staticFile("set.glb")} />
    </AbsoluteFill>
  );
}

registerRoot(() => <Composition id="t" component={T} width={540} height={960} fps={30} durationInFrames={1} />);
