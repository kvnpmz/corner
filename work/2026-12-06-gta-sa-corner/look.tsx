import { AbsoluteFill, Composition, staticFile, registerRoot, useCurrentFrame } from "raea";
import { Entity, Model, ToneMapping } from "raea/3d";
import { Surface } from "./src/textures";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Quat, Transform } from "raea/transform";
import { StandardMaterial } from "raea/pbr";
import { Camera3d } from "raea/camera";
import BLOCKING from "./blocking.json";

type Pose = { name: string; glb: string; x: number; yaw: number };
type V3 = [number, number, number];

function Studio({ poses, cam, target, fov }: { poses: Pose[]; cam: V3; target: V3;
  fov: number }) {
  return (
    <AbsoluteFill style={{ background: "#B4BBC1" }}>
      <Camera3d transform={Transform.fromXyz(...cam).lookingAt(target)}
        projection={{ Perspective: { fov: (fov * Math.PI) / 180 } }} />
      <ToneMapping mode="none" />
      <AmbientLight color="#C4CBD2" brightness={3400} />
      <DirectionalLight color="#F6F6F2" illuminance={8600}
        transform={Transform.fromXyz(-3, 6, 4).withRotation(
          Quat.fromEuler("XYZ", -40, -35, 0))} />
      {poses.map((p) => (
        <Model key={p.name} name={p.name} src={staticFile(p.glb)}
          position={[p.x, 0, 0]} rotation={[0, p.yaw, 0]} />
      ))}
    </AbsoluteFill>
  );
}

export const LookDriver = () => (
  <Studio cam={[3.0, 0.75, 0.02]} target={[0, 0.60, 0]} fov={42}
    poses={[{ name: "driver", glb: "cast/driver_Drive0.glb", x: 0, yaw: 0 }]} />
);

const Marker = ({ mark, z }: { mark: string; z: number }) => (
  <AbsoluteFill style={{ background: "#B4BBC1" }}>
    <Camera3d transform={Transform.fromXyz(3.0, 0.75, 0.02).lookingAt([0, 0.60, 0])}
      projection={{ Perspective: { fov: (42 * Math.PI) / 180 } }} />
    <ToneMapping mode="none" />
    <AmbientLight color="#C4CBD2" brightness={3400} />
    <DirectionalLight color="#F6F6F2" illuminance={8600}
      transform={Transform.fromXyz(-3, 6, 4).withRotation(Quat.fromEuler("XYZ", -40, -35, 0))} />
    <Model name="driver" src={staticFile("cast/driver_Drive0.glb")} position={[0, 0, 0]} />
    <Model name="mark" src={staticFile(mark)} position={[0.0, 1.60, z]} />
  </AbsoluteFill>
);
export const LookMarkerNeg = () => <Marker mark="cast/_marker_A.glb" z={-0.30} />;
export const LookMarkerPos = () => <Marker mark="cast/_marker_B.glb" z={0.30} />;

const WalkFrame = () => {
  const cyc = 22;
  const f = Math.round(useCurrentFrame()) % cyc;
  const pan = 1.364 * (f / 30.0);
  return (
    <AbsoluteFill style={{ background: "#B4BBC1" }}>
      <Camera3d transform={Transform.fromXyz(4.4 - pan, 1.15, -1.6).lookingAt([-pan, 0.80, 0.5])}
        projection={{ Perspective: { fov: (34 * Math.PI) / 180 } }} />
      <ToneMapping mode="none" />
      <AmbientLight color="#C4CBD2" brightness={3400} />
      <DirectionalLight color="#F6F6F2" illuminance={8600}
        transform={Transform.fromXyz(-3, 6, 4).withRotation(Quat.fromEuler("XYZ", -40, -35, 0))} />
      <Model name="walker" src={staticFile(`cast/carl_Walk${f}.glb`)} position={[0, 0, 0]} />
    </AbsoluteFill>
  );
};
export const LookWalk = WalkFrame;

const SEAT_MAN = (BLOCKING as any).man[660];
const SeatShot = () => (
  <AbsoluteFill style={{ background: "#B4BBC1" }}>
    {}
    <Camera3d transform={Transform.fromXyz(-6.4, 1.6, -71.2).lookingAt([-3.3, 0.9, -71.2])}
      projection={{ Perspective: { fov: (34.4 * Math.PI) / 180 } }} />
    <Entity transform={Transform.fromXyz(-3.3, 0.0, 72.0).withRotation(Quat.fromEuler("XYZ", 0, Math.PI, 0))}>
      <Model name="car" src={staticFile("car.glb")}>
        <Surface name="car_paint" material="car_paint" />
        <Surface name="metal" material="metal_trim" />
        <Surface name="metal" material="metal_hubcap" />
        <Surface name="kerb" material="metal_tyre" tint="#4A4744" />
        <StandardMaterial material="carglass" base_color="#657888"
          alpha_mode={{ Blend: 0.42 }} perceptual_roughness={1} metallic={0} reflectance={0} />
        <StandardMaterial material="taillight" base_color="#5A1512" perceptual_roughness={1}
          metallic={0} />
      </Model>
    </Entity>
    <Model name="seat" src={staticFile("cast/carl_Drive0.glb")}
      position={SEAT_MAN.pos as [number, number, number]} rotation={[0, 2 * Math.PI, 0]} />
  </AbsoluteFill>
);
export const LookSeat = SeatShot;

export const LookCrew = () => (
  <Studio cam={[-1.4, 1.05, -3.6]} target={[0, 0.85, 0]} fov={38}
    poses={[{ name: "w0", glb: "cast/carl_Walk0.glb", x: -1.2, yaw: 0 },
            { name: "w5", glb: "cast/carl_Walk5.glb", x: 0, yaw: 0 },
            { name: "w11", glb: "cast/carl_Walk11.glb", x: 1.2, yaw: 0 }]} />
);

registerRoot(() => (
  <>
    <Composition id="LookDriver" component={LookDriver} durationInFrames={1}
      fps={30} width={540} height={960} />
    <Composition id="LookMarkerNeg" component={LookMarkerNeg} durationInFrames={1}
      fps={30} width={540} height={960} />
    <Composition id="LookMarkerPos" component={LookMarkerPos} durationInFrames={1}
      fps={30} width={540} height={960} />
    <Composition id="LookWalk" component={LookWalk} durationInFrames={66}
      fps={30} width={540} height={960} />
    <Composition id="LookSeat" component={LookSeat} durationInFrames={1}
      fps={30} width={720} height={1280} />
    <Composition id="LookCrew" component={LookCrew} durationInFrames={1}
      fps={30} width={540} height={960} />
  </>
));
