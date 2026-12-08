import { AbsoluteFill, Composition, Easing, interpolate, registerRoot, Sequence, staticFile, useCurrentFrame } from "raea";
import { Entity, Model, Shadows, ToneMapping } from "raea/3d";
import { Cuboid, Mesh3d } from "raea/mesh";
import { StandardMaterial } from "raea/pbr";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Quat, Transform } from "raea/transform";
import { Camera3d } from "raea/camera";
import {
  CAR, FPS, FRAMES, HORIZON_TONE, MAN, SHOTS, SUN, forward, lensFov, rowOffset, skyBandsFor, sunTransform, upAxis,
  type Shot, type Vec3,
} from "./src/scene";

const DRIFT = 0.002;

function Sky({ shot }: { shot: Shot }) {
  const f = forward(shot);
  const u = upAxis(shot);
  const cam = shot.cam;
  return (
    <>
      {skyBandsFor(shot).map((b) => {
        const mid = (b.top + b.bot) / 2;
        const c = rowOffset(shot, mid, b.d);
        const h = (rowOffset(shot, b.top, b.d) - rowOffset(shot, b.bot, b.d)) / 2;
        const at: Vec3 = [
          cam[0] + f[0] * b.d + u[0] * c,
          cam[1] + f[1] * b.d + u[1] * c,
          cam[2] + f[2] * b.d + u[2] * c,
        ];
        return (
          <Mesh3d key={b.color} shadow={false} transform={Transform.fromXyz(...at).lookingAt([at[0] + f[0], at[1] + f[1], at[2] + f[2]])}>
            <Cuboid half_size={[b.d * 1.2, h, 0.4]} />
            <StandardMaterial base_color={b.color} unlit />
          </Mesh3d>
        );
      })}
    </>
  );
}

function Lights() {
  const { pos, look } = sunTransform();
  return (
    <>
      <AmbientLight color={SUN.ambientColor} brightness={SUN.ambientBrightness} />
      <DirectionalLight
        color={SUN.color}
        transform={Transform.fromXyz(...pos).lookingAt(look)}
        illuminance={SUN.illuminance}
        shadow_maps_enabled
      />
      <Shadows distance={70} firstCascade={6} mapSize={4096} filter="hardware" />
    </>
  );
}

function CarBody() {
  return (
    <>
      <Model name="car" src={staticFile("car.glb")} position={CAR.modelOffset} />
      <Model
        name="driver"
        src={staticFile("driver.glb")}
        animation={CAR.driver.clip}
        position={CAR.driver.pos}
        rotation={[0, CAR.driver.yawRad, 0]}
        scale={CAR.driver.scale}
      />
    </>
  );
}

function CarAt({ x, y, z }: { x: number; y: number; z: number }) {
  return (
    <Entity
      transform={Transform.fromXyz(x, y, z).withRotation(Quat.fromEuler("XYZ", 0, CAR.screenYaw, 0))}
    >
      <CarBody />
    </Entity>
  );
}

function Corner() {
  const local = useCurrentFrame();
  const shot = SHOTS[0];
  return (
    <AbsoluteFill style={{ background: HORIZON_TONE }}>
      <Camera3d
        transform={Transform.fromXyz(...shot.cam).lookingAt(shot.target)}
        projection={{ Perspective: { fov: (lensFov(shot.lens) * Math.PI) / 180 } }}
      />
      <ToneMapping mode="none" />
      <Sky shot={shot} />
      <Lights />
      <Model src={staticFile("set.glb")} />
      <Model
        name="man"
        src={staticFile("pilot_stand.glb")}
        animation={MAN.clip}
        position={MAN.start}
        rotation={[0, MAN.yawRad, 0]}
        scale={MAN.scale}
      />
      <Sequence from={120} durationInFrames={210} layout="none">
        <CarEntering />
      </Sequence>
    </AbsoluteFill>
  );
}

function CarEntering() {
  const local = useCurrentFrame();
  const span = (CAR.stopT - CAR.enterT) * FPS;
  const k = interpolate(local, [0, span], [0, 1], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp",
  });
  const eased = k < 0.4 ? k * 0.55 : 0.22 + 0.78 * (1 - Math.pow(1 - (k - 0.4) / 0.6, 2.2));
  const z = CAR.enterZ + (CAR.screenAt[2] - CAR.enterZ) * eased;
  return <CarAt x={CAR.screenAt[0]} y={0} z={z} />;
}

function Door() {
  const local = useCurrentFrame();
  const g = SHOTS[1].from + local;
  const shot = SHOTS[1];
  const stepA = (MAN.stepFromT - SHOTS[1].from / FPS) * FPS;
  const stepB = (MAN.stepToT - SHOTS[1].from / FPS) * FPS;
  const k = interpolate(local, [stepA, stepB], [0, 1], {
    easing: Easing.inOut(Easing.cubic), extrapolateLeft: "clamp", extrapolateRight: "clamp",
  });
  const pos: Vec3 = [
    MAN.start[0] + (MAN.end[0] - MAN.start[0]) * k,
    MAN.start[1],
    MAN.start[2] + (MAN.end[2] - MAN.start[2]) * k,
  ];
  const dx = shot.drift ? Math.sin((g / FPS) * 0.9) * DRIFT : 0;
  const dy = shot.drift ? Math.cos((g / FPS) * 0.7) * DRIFT * 0.6 : 0;
  return (
    <AbsoluteFill style={{ background: HORIZON_TONE }}>
      <Camera3d
        transform={Transform.fromXyz(shot.cam[0] + dx, shot.cam[1] + dy, shot.cam[2]).lookingAt(shot.target)}
        projection={{ Perspective: { fov: (lensFov(shot.lens) * Math.PI) / 180 } }}
      />
      <ToneMapping mode="none" />
      <Sky shot={shot} />
      <Lights />
      <Model src={staticFile("set.glb")} />
      <Model
        name="man"
        src={staticFile("pilot_step.glb")}
        animation={MAN.stepClip}
        position={pos}
        rotation={[0, MAN.yawRad, 0]}
        scale={MAN.scale}
      />
      <CarAt x={CAR.screenAt[0]} y={0} z={CAR.screenAt[2]} />
    </AbsoluteFill>
  );
}

function Departure() {
  const local = useCurrentFrame();
  const t = (SHOTS[2].from + local) / FPS;
  const shot = SHOTS[2];
  const phase1 = (CAR.departCruiseT - CAR.departT) * FPS;
  const d = 0.5 * CAR.cruiseSpeed * 4;
  const z = local <= phase1
    ? interpolate(local, [0, phase1], [CAR.screenAt[2], CAR.screenAt[2] + d],
        { easing: Easing.out(Easing.quad), extrapolateLeft: "clamp", extrapolateRight: "clamp" })
    : CAR.screenAt[2] + d + CAR.cruiseSpeed * ((local - phase1) / FPS);
  return (
    <AbsoluteFill style={{ background: HORIZON_TONE }}>
      <Camera3d
        transform={Transform.fromXyz(...shot.cam).lookingAt(shot.target)}
        projection={{ Perspective: { fov: (lensFov(shot.lens) * Math.PI) / 180 } }}
      />
      <ToneMapping mode="none" />
      <Sky shot={shot} />
      <Lights />
      <Model src={staticFile("set.glb")} />
      <CarAt x={CAR.screenAt[0]} y={0} z={z} />
    </AbsoluteFill>
  );
}

function Street() {
  return (
    <AbsoluteFill style={{ background: HORIZON_TONE }}>
      <Sequence from={SHOTS[0].from} durationInFrames={SHOTS[0].dur} layout="none">
        <Corner />
      </Sequence>
      <Sequence from={SHOTS[1].from} durationInFrames={SHOTS[1].dur} layout="none">
        <Door />
      </Sequence>
      <Sequence from={SHOTS[2].from} durationInFrames={SHOTS[2].dur} layout="none">
        <Departure />
      </Sequence>
    </AbsoluteFill>
  );
}

registerRoot(() => (
  <Composition id="corner" component={Street} width={540} height={960} fps={FPS} durationInFrames={FRAMES} />
));
