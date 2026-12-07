import { AbsoluteFill, Composition, registerRoot, staticFile } from "raea";
import { Model, ToneMapping } from "raea/3d";
import { Mesh3d, Sphere, Cuboid } from "raea/mesh";
import { StandardMaterial } from "raea/pbr";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Transform, Quat } from "raea/transform";
import { Camera3d } from "raea/camera";
import { SkyMaterial, Surface } from "./src/textures";

function T() {
  const cam: [number, number, number] = [-3.25, 1.6, -70.6];
  return (
    <AbsoluteFill style={{ background: "#884488" }}>
      <Camera3d
        transform={Transform.fromXyz(...cam).lookingAt([-3.05, 1.16, -88.0])}
        projection={{ Perspective: { fov: 2 * Math.atan(12 / 24) } }}
      />
      <ToneMapping mode="none" />
      <Mesh3d shadow={false} transform={Transform.fromXyz(...cam)}>
        <Sphere radius={320} />
        <SkyMaterial />
      </Mesh3d>
      <AmbientLight color="#8A7A6A" brightness={479} />
      <DirectionalLight color="#FFC07A" transform={Transform.fromXyz(20, 40, 10).lookingAt([0, 0, -40])} illuminance={7300} />
      <Mesh3d transform={Transform.fromXyz(-3.2, 1.4, -74)}>
        <Cuboid half_size={[1, 1, 0.2]} />
        <StandardMaterial base_color="#DDCCAA" perceptual_roughness={1} metallic={0} />
      </Mesh3d>
    </AbsoluteFill>
  );
}

registerRoot(() => <Composition id="t" component={T} width={540} height={960} fps={30} durationInFrames={1} />);
