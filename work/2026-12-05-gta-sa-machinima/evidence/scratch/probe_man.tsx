// probe_man.tsx - frames 164 and 480 with the man and the car repainted flat unlit magenta,
// so their exact on-screen bounding boxes can be measured (nothing else in the set is
// magenta).  Used to check entity placement against the analytic projection; not delivered.
import { AbsoluteFill, Composition, registerRoot, staticFile, useCurrentFrame } from "raea";
import { Entity, Model, ToneMapping } from "raea/3d";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Quat, Transform } from "raea/transform";
import { Camera3d } from "raea/camera";
import { CAR, FPS, HORIZON_TONE, MAN, SHOTS, SUN, lensFov, sunTransform } from "./src/scene";

function Test() {
  const f = useCurrentFrame();
  const shot = f < 330 ? SHOTS[0] : f < 630 ? SHOTS[1] : SHOTS[2];
  const local = f - shot.from;
  const { pos, look } = sunTransform();
  // man: at his start in shot 1, at his end in shot 2 (he has stepped by t 15.2)
  const mpos = f < 330 ? MAN.start : MAN.end;
  const cz = shot.name === "departure" ? CAR.screenAt[2] + 16 : CAR.screenAt[2];
  return (
    <AbsoluteFill style={{ background: HORIZON_TONE }}>
      <Camera3d
        transform={Transform.fromXyz(...shot.cam).lookingAt(shot.target)}
        projection={{ Perspective: { fov: (lensFov(shot.lens) * Math.PI) / 180 } }}
      />
      <ToneMapping mode="none" />
      <AmbientLight color={SUN.ambientColor} brightness={SUN.ambientBrightness} />
      <DirectionalLight color={SUN.color} transform={Transform.fromXyz(...pos).lookingAt(look)} illuminance={SUN.illuminance} />
      <Model src={staticFile("set.glb")} />
      <Model
        name="man"
        src={staticFile("pilot_stand.glb")}
        animation={MAN.clip}
        time={local / FPS}
        position={mpos}
        rotation={[0, MAN.yawRad, 0]}
        scale={MAN.scale}
      />
      <Entity transform={Transform.fromXyz(CAR.screenAt[0], 0, cz).withRotation(Quat.fromEuler("XYZ", 0, CAR.screenYaw, 0))}>
        <Model name="car" src={staticFile("car.glb")} position={CAR.modelOffset} />
      </Entity>
    </AbsoluteFill>
  );
}

registerRoot(() => <Composition id="probe" component={Test} width={540} height={960} fps={FPS} durationInFrames={900} />);
