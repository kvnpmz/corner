import { AbsoluteFill, Composition, registerRoot } from "raea";
import { Entity, ToneMapping } from "raea/3d";
import { Cuboid, Mesh3d } from "raea/mesh";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Quat, Transform } from "raea/transform";
import { Camera3d } from "raea/camera";
import { StandardMaterial } from "raea/pbr";

function Cube({ at, color, half = 0.12, name }: {
  at: [number, number, number]; color: string; name: string; half?: number }) {
  return (
    <Entity transform={Transform.fromXyz(...at)}>
      <Mesh3d name={name}>
        <Cuboid half_size={[half, half, half]} />
        <StandardMaterial color={color} roughness={1} />
      </Mesh3d>
    </Entity>
  );
}

export const Axes = () => (
  <AbsoluteFill style={{ background: "#808080" }}>
    <Camera3d transform={Transform.fromXyz(9.0, 3.0, 9.0).lookingAt([1.0, 1.0, 0.8])}
      projection={{ Perspective: { fov: (55 * Math.PI) / 180 } }} />
    <ToneMapping mode="none" />
    <AmbientLight color="#ffffff" brightness={3400} />
    <DirectionalLight color="#ffffff" illuminance={8600}
      transform={Transform.fromXyz(-3, 6, 4).withRotation(
        Quat.fromEuler("XYZ", -40, -35, 0))} />
    {}
    <Cube at={[0, 0.5, 0]} color="#ffffff" name="origin" />
    <Cube at={[0, 2.2, 0]} color="#ffffff" name="plusY" />
    <Cube at={[0, 0.5, 3.0]} color="#ffffff" name="plusZ" />
    <Cube at={[3.0, 0.5, 0]} color="#ffffff" name="plusX" />
  </AbsoluteFill>
);

registerRoot(() => (
  <Composition id="Axes" component={Axes} durationInFrames={1}
    fps={30} width={540} height={960} />
));
