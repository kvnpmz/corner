import { AbsoluteFill, Composition, registerRoot, staticFile } from "raea";
import { Model, ToneMapping } from "raea/3d";
import { Mesh3d, Sphere, Cuboid } from "raea/mesh";
import { StandardMaterial } from "raea/pbr";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Transform } from "raea/transform";
import { Camera3d } from "raea/camera";
import { Surface } from "./src/textures";

function T() {
  return (
    <AbsoluteFill style={{ background: "#334455" }}>
      <Camera3d
        transform={Transform.fromXyz(-3.25, 1.6, -70.6).lookingAt([-3.05, 1.16, -88.0])}
        projection={{ Perspective: { fov: (2 * Math.atan(12 / 24)) } }}
      />
      <ToneMapping mode="none" />
      <AmbientLight color="#8A7A6A" brightness={479} />
      <DirectionalLight color="#FFC07A" transform={Transform.fromXyz(0, 20, 0).lookingAt([0, 0, -10])} illuminance={7300} />
      {/* a lit box 3 m in front of the camera */}
      <Mesh3d transform={Transform.fromXyz(-3.2, 1.4, -74)}>
        <Cuboid half_size={[1, 1, 0.2]} />
        <StandardMaterial base_color="#DDCCAA" perceptual_roughness={1} metallic={0} />
      </Mesh3d>
      {/* the same box with a texture */}
      <Mesh3d transform={Transform.fromXyz(-1.2, 1.4, -74)}>
        <Cuboid half_size={[1, 1, 0.2]} />
        <Surface name="stucco_lit" />
      </Mesh3d>
      {/* the street */}
      <Model src={staticFile("set.glb")}>
        <Surface name="stucco_lit" material="stucco_lit" />
      </Model>
    </AbsoluteFill>
  );
}

registerRoot(() => <Composition id="t" component={T} width={540} height={960} fps={30} durationInFrames={1} />);
