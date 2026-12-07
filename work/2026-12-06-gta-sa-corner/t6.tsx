import { AbsoluteFill, Composition, registerRoot } from "raea";
import { Model, ToneMapping } from "raea/3d";
import { Mesh3d, Cuboid } from "raea/mesh";
import { StandardMaterial } from "raea/pbr";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Transform } from "raea/transform";
import { Camera3d } from "raea/camera";
import { Surface } from "./src/textures";

function A() {
  return (
    <AbsoluteFill style={{ background: "#223344" }}>
      <Camera3d transform={Transform.fromXyz(0, 1.5, 6).lookingAt([0, 1.2, 0])}
        projection={{ Perspective: { fov: 2 * Math.atan(12 / 35) } }} />
      <ToneMapping mode="none" />
      <AmbientLight brightness={700} />
      <DirectionalLight color="#FFFFFF" transform={Transform.fromXyz(3, 8, 6).lookingAt([0, 0, 0])} illuminance={7000} />
      <Mesh3d transform={Transform.fromXyz(-1.2, 1.2, 0)}>
        <Cuboid half_size={[0.6, 0.8, 0.1]} />
        <Surface name="brick" />
      </Mesh3d>
      <Mesh3d transform={Transform.fromXyz(1.2, 1.2, 0)}>
        <Cuboid half_size={[0.6, 0.8, 0.1]} />
        <Surface name="window_upper" />
      </Mesh3d>
      <Mesh3d transform={Transform.fromXyz(0, 0.2, 0)}>
        <Cuboid half_size={[3, 0.05, 2]} />
        <Surface name="asphalt" />
      </Mesh3d>
    </AbsoluteFill>
  );
}

registerRoot(() => <Composition id="a" component={A} width={540} height={960} fps={30} durationInFrames={1} />);
