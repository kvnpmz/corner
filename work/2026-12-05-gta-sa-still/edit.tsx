// edit.tsx - one frame of a 2004-era open-world street: set from forma, character built here,
// one hard sun, flat sky fill, HUD burned in. Rendered at 800x600 and 2x lanczos-upscaled by
// build.sh (the softness is the era read).
import { AbsoluteFill, Composition, registerRoot, staticFile } from "raea";
import { Model, ToneMapping, Shadows, Entity } from "raea/3d";
import { StandardMaterial } from "raea/pbr";
import { Cuboid, Mesh3d } from "raea/mesh";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Quat, Transform } from "raea/transform";
import { Camera3d } from "raea/camera";
import { CHAR_PARTS, MAT, type CharPart } from "./src/character";
import { CAM, CHARACTER, HORIZON, SKY, SUN, cameraTarget, forward, rowOffset, upAxis } from "./src/scene";
import { Hud } from "./src/hud";

const HEAD_PARTS = ["head", "hair", "eye_l", "eye_r"];
const BODY_PARTS = CHAR_PARTS.filter((p) => !HEAD_PARTS.includes(p.name));

function Part({ p }: { p: CharPart }) {
  return (
    <Mesh3d key={p.name} name={`c-${p.name}`} transform={Transform.fromXyz(0, 0, 0)} shape={p.solid} allowOverlap>
      <StandardMaterial {...MAT[p.mat]} />
    </Mesh3d>
  );
}

function Character() {
  const [cx, , cz] = CHARACTER.pos;
  return (
    <Entity transform={Transform.fromXyz(cx, 0, cz).withRotation(Quat.fromEuler("XYZ", 0, (CHARACTER.bodyYawDeg * Math.PI) / 180, 0))}>
      {BODY_PARTS.map((p) => Part({ p }))}
      <Entity transform={Transform.fromXyz(0, 1.53, 0).withRotation(Quat.fromEuler("XYZ", 0, (CHARACTER.headYawDeg * Math.PI) / 180, 0))}>
        {CHAR_PARTS.filter((p) => HEAD_PARTS.includes(p.name)).map((p) => (
          <Mesh3d key={p.name} name={`ch-${p.name}`} transform={Transform.fromXyz(0, -1.53, 0)} shape={p.solid} allowOverlap>
            <StandardMaterial {...MAT[p.mat]} />
          </Mesh3d>
        ))}
      </Entity>
    </Entity>
  );
}

function Sky() {
  const f = forward();
  const u = upAxis();
  return (
    <>
      {SKY.map((b) => {
        const midRow = (b.botRow + b.topRow) / 2;
        const c = rowOffset(midRow, b.d);
        const h = (rowOffset(b.topRow, b.d) - rowOffset(b.botRow, b.d)) / 2;
        const at: [number, number, number] = [
          CAM.pos[0] + f[0] * b.d + u[0] * c,
          CAM.pos[1] + f[1] * b.d + u[1] * c,
          CAM.pos[2] + f[2] * b.d + u[2] * c,
        ];
        return (
          <Mesh3d key={b.color} transform={Transform.fromXyz(...at).lookingAt([at[0] + f[0], at[1] + f[1], at[2] + f[2]])}>
            <Cuboid half_size={[b.d * 1.2, h, 0.4]} />
            <StandardMaterial base_color={b.color} unlit />
          </Mesh3d>
        );
      })}
    </>
  );
}

function Street() {
  return (
    <AbsoluteFill style={{ background: HORIZON }}>
      <Camera3d transform={Transform.fromXyz(...CAM.pos).lookingAt(cameraTarget())} projection={{ Perspective: { fov: (CAM.fovDeg * Math.PI) / 180 } }} />
      <ToneMapping mode="none" />
      <Sky />
      <AmbientLight brightness={SUN.ambient} />
      <DirectionalLight
        color={SUN.color}
        transform={Transform.fromXyz(
          CHARACTER.pos[0] + SUN.offset[0],
          SUN.offset[1],
          CHARACTER.pos[2] + SUN.offset[2],
        ).lookingAt([CHARACTER.pos[0] + SUN.at[0], SUN.at[1], CHARACTER.pos[2] + SUN.at[2]])}
        illuminance={SUN.illuminance}
        shadow_maps_enabled
      />
      <Shadows distance={70} firstCascade={6} mapSize={4096} filter="hardware" />
      <Model src={staticFile("set.glb")} />
      <Character />
      <Hud />
    </AbsoluteFill>
  );
}

registerRoot(() => <Composition id="still" component={Street} width={800} height={600} fps={30} durationInFrames={1} />);
