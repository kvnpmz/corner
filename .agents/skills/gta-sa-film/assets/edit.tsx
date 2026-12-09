import {
  AbsoluteFill, Composition, Easing, interpolate, registerRoot, Sequence, staticFile, useCurrentFrame,
} from "raea";
import { Entity, Model, Shadows, ToneMapping } from "raea/3d";
import { Cuboid, Mesh3d } from "raea/mesh";
import { StandardMaterial } from "raea/pbr";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Quat, Transform } from "raea/transform";
import { Camera3d } from "raea/camera";
import {
  CAR, FPS, FRAMES, MAN, SHOTS, SKY, SUN, forward, lensFov, rowOffset, sunTransform, upAxis,
  type Shot, type Vec3,
} from "./src/scene";
import { Card, SkyMaterial, Surface } from "./src/textures";

const DRIFT = 0.002;

function Sky({ shot }: { shot: Shot }) {
  const f = forward(shot);
  const u = upAxis(shot);
  const D = 900;
  const halfH = rowOffset(shot, 0, D);
  const halfW = (Math.abs(halfH) * 9) / 16;
  const at: Vec3 = [shot.cam[0] + f[0] * D, shot.cam[1] + f[1] * D, shot.cam[2] + f[2] * D];
  return (
    <Mesh3d
      name="sky"
      shadow={false}
      transform={Transform.fromXyz(...at).withRotation(
        Quat.fromEuler("XYZ", Math.atan2(f[1], Math.hypot(f[0], f[2])), Math.atan2(f[0], f[2]), 0),
      )}
    >
      <Cuboid half_size={[halfW, Math.abs(halfH), 0.02]} />
      <SkyMaterial />
    </Mesh3d>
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

const SET_MATERIALS = [
  "asphalt", "kerb", "pavement", "roadline", "dirt", "stucco_lit", "stucco_warm",
  "stucco_pink", "stucco_green", "brick", "clapboard", "corrugated", "awning", "metal", "bark",
];

function Street() {
  return (
    <>
      <Model src={staticFile("set.glb")}>
        {SET_MATERIALS.map((m) => (
          <Surface key={m} name={m} material={m} />
        ))}
        <Card name="window_upper" material="window_upper" />
        <Card name="window_shop" material="window_shop" />
        <Card name="door" material="door" />
        <Card name="signband" material="signband" />
      </Model>
      <Model src={staticFile("cards.glb")} receiveShadow={false} shadow={false} flat>
        <Card name="palm_frond" material="palm_frond" />
        <Card name="shrub" material="shrub" />
        <Card name="grass" material="grass" />
      </Model>
    </>
  );
}

function CarBody() {
  return (
    <>
      <Model name="car" src={staticFile("car.glb")}>
        <Surface name="car_paint" material="car_paint" />
        <Surface name="metal" material="trim" />
        <Surface name="metal" material="hubcap" />
        <Surface name="kerb" material="tyre" tint="#4A4744" />
        <StandardMaterial material="carglass" base_color="#12130F" alpha_mode={{ Blend: 0.62 }}
          perceptual_roughness={1} metallic={0} reflectance={0} />
        <StandardMaterial material="taillight" base_color="#8A2018" emissive="#FF2A12"
          perceptual_roughness={1} metallic={0} />
      </Model>
      <Model
        name="driver"
        src={staticFile("cast/driver.glb")}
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
    <Entity transform={Transform.fromXyz(x, y, z).withRotation(Quat.fromEuler("XYZ", 0, CAR.screenYaw, 0))}>
      <CarBody />
    </Entity>
  );
}

function Corner() {
  const shot = SHOTS[0];
  return (
    <AbsoluteFill style={{ background: "#7BB4CF" }}>
      <Camera3d
        transform={Transform.fromXyz(...shot.cam).lookingAt(shot.target)}
        projection={{ Perspective: { fov: (lensFov(shot.lens) * Math.PI) / 180 } }}
      />
      <ToneMapping mode="none" />
      <Sky shot={shot} />
      <Lights />
      <Street />
      <Model
        name="man"
        src={staticFile("cast/carl.glb")}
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
    <AbsoluteFill style={{ background: "#7BB4CF" }}>
      <Camera3d
        transform={Transform.fromXyz(shot.cam[0] + dx, shot.cam[1] + dy, shot.cam[2]).lookingAt(shot.target)}
        projection={{ Perspective: { fov: (lensFov(shot.lens) * Math.PI) / 180 } }}
      />
      <ToneMapping mode="none" />
      <Sky shot={shot} />
      <Lights />
      <Street />
      <Model
        name="man"
        src={staticFile("cast/carl.glb")}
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
  const shot = SHOTS[2];
  const phase1 = (CAR.departCruiseT - CAR.departT) * FPS;
  const d = 0.5 * CAR.cruiseSpeed * 4;
  const z = local <= phase1
    ? interpolate(local, [0, phase1], [CAR.screenAt[2], CAR.screenAt[2] + d],
        { easing: Easing.out(Easing.quad), extrapolateLeft: "clamp", extrapolateRight: "clamp" })
    : CAR.screenAt[2] + d + CAR.cruiseSpeed * ((local - phase1) / FPS);
  return (
    <AbsoluteFill style={{ background: "#7BB4CF" }}>
      <Camera3d
        transform={Transform.fromXyz(...shot.cam).lookingAt(shot.target)}
        projection={{ Perspective: { fov: (lensFov(shot.lens) * Math.PI) / 180 } }}
      />
      <ToneMapping mode="none" />
      <Sky shot={shot} />
      <Lights />
      <Street />
      <CarAt x={CAR.screenAt[0]} y={0} z={z} />
    </AbsoluteFill>
  );
}

function Film() {
  return (
    <AbsoluteFill style={{ background: "#7BB4CF" }}>
      <Sequence from={SHOTS[0].from} durationInFrames={SHOTS[0].dur} layout="none"><Corner /></Sequence>
      <Sequence from={SHOTS[1].from} durationInFrames={SHOTS[1].dur} layout="none"><Door /></Sequence>
      <Sequence from={SHOTS[2].from} durationInFrames={SHOTS[2].dur} layout="none"><Departure /></Sequence>
    </AbsoluteFill>
  );
}

registerRoot(() => (
  <Composition id="corner" component={Film} width={540} height={960} fps={FPS} durationInFrames={FRAMES} />
));
