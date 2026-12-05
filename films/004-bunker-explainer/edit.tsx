// Bunker explainer v3 — raea 0.1.14 native 3D. One continuous camera, one still soldier, one shot fired.
import { AbsoluteFill, Composition, registerRoot, useCurrentFrame } from "raea";
import { Canvas3D } from "raea/3d";
import { Fog } from "raea/pbr";
import { Camera3d, Label } from "raea/camera";
import { cameraProps } from "./src/camera.ts";
import { muzzleFlashPoint, shotState } from "./src/shots.ts";
import {
  Bunker,
  Landscape,
  Lighting,
  MuzzleFlash,
  Rifle,
  SKY,
  Soldier,
  Stencil,
} from "./src/scene.tsx";

const clamp01 = (v: number) => (v < 0 ? 0 : v > 1 ? 1 : v);
const fade = (frame: number, from: number, to: number, edge = 9) =>
  clamp01(Math.min((frame - from) / edge, (to - frame) / edge));

function Film() {
  const frame = useCurrentFrame();
  const st = shotState(frame);
  const cam = cameraProps(frame);
  const muzzle = muzzleFlashPoint(st.offset);

  return (
    <AbsoluteFill style={{ backgroundColor: SKY }}>
      <Canvas3D layered>
        <Camera3d {...cam} />
        {/* <Atmosphere /> */}
        <Fog color="#AFC2D2" near={60} far={220} />
        <Lighting flash={st.flash} muzzle={muzzle} />
        <Landscape />
        <Bunker />
        <Stencil />
        <Soldier offset={st.offset} />
        <Rifle offset={st.offset} />
        <MuzzleFlash offset={st.offset} flash={st.flash} />
      </Canvas3D>

      <div data-allow-overlap style={{ position: "absolute", inset: 0 }}>
      <Label
        at={[-0.30, 1.14, 0.02]}
        camera={cam}
        size={26}
        side="above"
        gap={44}
        color="#1E2833"
        style={{ opacity: fade(frame, 6, 148), letterSpacing: "0.06em", fontWeight: 700 }}
      >
        FIRING SLIT
      </Label>

      <Label
        at={[-2.30, 2.72, 0.00]}
        camera={cam}
        size={26}
        side="above"
        gap={40}
        color="#1E2833"
        style={{ opacity: fade(frame, 306, 446), letterSpacing: "0.05em", fontWeight: 700 }}
      >
        0.40 m OF CONCRETE
      </Label>

      <div
        data-allow-overlap
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          bottom: 128,
          textAlign: "center",
          opacity: fade(frame, 772, 897),
          fontFamily: "system-ui, sans-serif",
          fontSize: 44,
          fontWeight: 800,
          letterSpacing: "0.04em",
          color: "#F4F8FB",
          textShadow: "0 2px 14px rgba(8,12,16,0.75)",
        }}
      >
        COVER = GEOMETRY
      </div>
      </div>
    </AbsoluteFill>
  );
}

registerRoot(() => (
  <Composition
    id="bunker-v3"
    component={Film}
    width={720}
    height={1280}
    fps={30}
    durationInFrames={900}
  />
));
