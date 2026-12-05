// Bunker explainer v4 — raea 0.1.14 native 3D. One continuous camera, one still soldier, one shot fired.
import { AbsoluteFill, Composition, registerRoot, useCurrentFrame } from "raea";
import { Canvas3D } from "raea/3d";
import { AmbientOcclusion, Fog } from "raea/pbr";
import { Bloom } from "raea/post_process";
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
        <Fog color="#B9CAD8" near={70} far={240} />
        <Lighting flash={st.flash} muzzle={muzzle} />
        <AmbientOcclusion quality="medium" thickness={0.30} />
        <Bloom intensity={0.9} threshold={0.9} />
        <Landscape />
        <Bunker />
        <Stencil />
        <Soldier offset={st.offset} />
        <Rifle offset={st.offset} />
        <MuzzleFlash offset={st.offset} flash={st.flash} />
      </Canvas3D>

      <div data-allow-overlap style={{ position: "absolute", inset: 0 }}>
        {/* B1: the slot itself, named while the camera is close enough to read its shape */}
        <Label
          at={[-0.30, 1.172, 0.14]}
          camera={cam}
          size={25}
          side="above"
          gap={46}
          color="#1E2833"
          style={{ opacity: fade(frame, 8, 146), letterSpacing: "0.07em", fontWeight: 700 }}
        >
          FIRING SLIT
        </Label>

        {/* B2: the slot's measurements, on the plate below it */}
        <Label
          at={[-0.30, 0.97, 0.02]}
          camera={cam}
          size={22}
          side="below"
          gap={44}
          color="#202A34"
          style={{ opacity: fade(frame, 158, 292), letterSpacing: "0.05em", fontWeight: 700 }}
        >
          0.55 × 0.14 m
        </Label>

        {/* B3: the wall's thickness, read as the camera reaches the entrance and crosses it */}
        <Label
          at={[1.52, 1.86, 0.02]}
          camera={cam}
          size={24}
          side="above"
          gap={44}
          color="#1E2833"
          style={{ opacity: fade(frame, 306, 444), letterSpacing: "0.05em", fontWeight: 700 }}
        >
          0.42 m OF CONCRETE
        </Label>

        <div
          data-allow-overlap
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            bottom: 118,
            textAlign: "center",
            opacity: clamp01((frame - 764) / 12),
            fontFamily: "system-ui, sans-serif",
            fontSize: 42,
            fontWeight: 800,
            letterSpacing: "0.05em",
            color: "#F5F8FA",
            textShadow: "0 2px 16px rgba(8,12,16,0.8)",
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
    id="bunker-v4"
    component={Film}
    width={720}
    height={1280}
    fps={30}
    durationInFrames={900}
  />
));
