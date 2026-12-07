import { AbsoluteFill, Composition, registerRoot, staticFile } from "raea";
import { Model, ToneMapping } from "raea/3d";
import { Mesh3d, Sphere, Cuboid } from "raea/mesh";
import { StandardMaterial } from "raea/pbr";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Transform, Quat } from "raea/transform";
import { Camera3d } from "raea/camera";
import { SkyMaterial, Surface } from "./src/textures";

const CAM: [number, number, number] = [-3.25, 1.6, -70.6];
const LOOK: [number, number, number] = [-3.05, 1.16, -88.0];
const which = (id: string) => ({ id });

function Shot({ parts }: { parts: string[] }) {
  return (
    <AbsoluteFill style={{ background: "#884488" }}>
      <Camera3d
        transform={Transform.fromXyz(...CAM).lookingAt(LOOK)}
        projection={{ Perspective: { fov: 2 * Math.atan(12 / 24) } }}
      />
      <ToneMapping mode="none" />
      {parts.includes("sky") ? (
        <Mesh3d shadow={false} transform={Transform.fromXyz(...CAM)}>
          <Sphere radius={320} />
          <SkyMaterial />
        </Mesh3d>
      ) : null}
      <AmbientLight color="#8A7A6A" brightness={479} />
      <DirectionalLight
        color="#FFC07A"
        transform={Transform.fromXyz(20, 40, 10).lookingAt([0, 0, -40])}
        illuminance={7300}
      />
      {parts.includes("set") ? <Model src={staticFile("set.glb")} /> : null}
      {parts.includes("box") ? (
        <Mesh3d transform={Transform.fromXyz(-3.2, 1.4, -80)}>
          <Cuboid half_size={[1, 2, 0.2]} />
          <StandardMaterial base_color="#DDCCAA" perceptual_roughness={1} metallic={0} />
        </Mesh3d>
      ) : null}
    </AbsoluteFill>
  );
}

const shots: Record<string, string[]> = {
  sky: ["sky"],
  box: ["box"],
  set: ["set"],
  all: ["sky", "set", "box"],
};

function Film() {
  // one composition per test, each 1 frame, laid out as four <=1 s sequences
  const ids = Object.keys(shots);
  return (
    <AbsoluteFill>
      {ids.map((id, i) => null)}
      <Composition id="sky" component={() => <Shot parts={shots.sky} />} width={540} height={960} fps={30} durationInFrames={1} />
      <Composition id="box" component={() => <Shot parts={shots.box} />} width={540} height={960} fps={30} durationInFrames={1} />
      <Composition id="set" component={() => <Shot parts={shots.set} />} width={540} height={960} fps={30} durationInFrames={1} />
      <Composition id="all" component={() => <Shot parts={shots.all} />} width={540} height={960} fps={30} durationInFrames={1} />
    </AbsoluteFill>
  );
}

registerRoot(() => <Composition id="sky" component={() => <Shot parts={["sky"]} />} width={540} height={960} fps={30} durationInFrames={1} />);
