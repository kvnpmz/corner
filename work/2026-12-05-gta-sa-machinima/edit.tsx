// edit.tsx - "The Corner": a 30.000 s silent vertical machinima in the 2004 open-world
// read.  One composition, three sequences, three static cameras switched at hard cuts
// (frames 330 and 630).  The engine frame is 540x960; build.sh lanczos-upscales to
// 720x1280 and lays the #FFB877 12 % grade over it.  No DOF, no bloom, no grain, no
// motion blur, no captions, no HUD.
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

const DRIFT = 0.002; // metres of idle sway at the shot-2 camera, ~1.3 px at 540 wide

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
      {/* a held pose: "Drive" has one key pair at 0 s and 30 s, so any sampled time is the
          same pose - the driver's arms stay on the wheel wherever the sequence starts */}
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

/** The car as one entity: arrives from depth in shot 1, idles at the kerb in shot 2,
 *  pulls away in shot 3.  Position comes from the frame, so any frame renders alone. */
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
  // shot 1: the man waits; the car enters depth at t=4.0 and stops at the kerb at 9.5
  // NOTE ON ANIMATION TIME (measured, evidence/anim-time.txt): raea's <Model time> prop is
  // ignored - the clip is sampled at the SEQUENCE's own frame.  shot 1 starts at global
  // frame 0, so sequence frame == global frame and the clip reads correctly here.  Shots 2
  // and 3 start later, so their clips are offset by <Sequence from> and are driven through
  // a nested Sequence (see Door()).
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
  // Shot 1: the car drives up-street out of the depth toward the camera, then slows and
  // stops at the kerb at t = 9.5 s.  raea +z is down-street (toward this camera), so it
  // starts at z = +122 and steps toward the parked z.
  const local = useCurrentFrame(); // 0 = t 4.0 s (global frame 120)
  const span = (CAR.stopT - CAR.enterT) * FPS;
  const k = interpolate(local, [0, span], [0, 1], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp",
  });
  // constant approach then ease into the stop: ease-out on the last 60 % of the path
  const eased = k < 0.4 ? k * 0.55 : 0.22 + 0.78 * (1 - Math.pow(1 - (k - 0.4) / 0.6, 2.2));
  // +z is *toward* the shot-1 camera (which looks down -z), so it drives from z = -150
  // up to the parked z, growing in frame.
  const z = CAR.enterZ + (CAR.screenAt[2] - CAR.enterZ) * eased;
  return <CarAt x={CAR.screenAt[0]} y={0} z={z} />;
}

function Door() {
  // shot 2: car idles; the man steps 0.8 m to the door and puts his hand on the handle.
  // The clip's keys are in GLOBAL seconds (0..30), but the engine samples a clip at the
  // sequence's frame, and shot 2 starts at global frame 330.  A nested <Sequence from={330}>
  // makes the clip see 330..629, i.e. the second half of the authored Stand clip - which is
  // where the step (14.4-15.2 s), the settle and the hand reaching the handle (19.5 s) are.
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
  // shot 3: the door is closed (the cut covers it); the car pulls away, tail lights on;
  // then the empty street and the palm shadow hold to frame 899.
  const local = useCurrentFrame();
  const t = (SHOTS[2].from + local) / FPS;
  const shot = SHOTS[2];
  // In shot 3 the camera stands behind the car's rear (further -z) and looks back the way
  // it came, so the car pulling away is z rising toward 0 and past it, growing no larger
  // because it is speeding up.  By t = 27.9 s it is 76 m off and out of frame, leaving the
  // last 3 s of empty street and the palm shadow.
  const phase1 = (CAR.departCruiseT - CAR.departT) * FPS; // 120 frames of easing out
  const d = 0.5 * CAR.cruiseSpeed * 4;                     // metres covered in the ease-out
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
