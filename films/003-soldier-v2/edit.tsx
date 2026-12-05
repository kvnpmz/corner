// Soldier v2 — raea 0.1.14 native 3D. One continuous camera, no three.js, no Cycles.
import {
  AbsoluteFill,
  Composition,
  registerRoot,
  useCurrentFrame,
} from "raea";
import { Canvas3D } from "raea/3d";
import { Camera3d } from "raea/camera";
import { AmbientLight, DirectionalLight, PointLight, Shadows } from "raea/light";
import { Transform } from "raea/transform";
import { BunkerKit, MuzzleFlash, Soldiers } from "./src/scene.tsx";
import { shotState } from "./src/shots.ts";

// 42 degrees vertical keeps the 0.46 m miniature at 10–16% while camera-to-hero >=3 m.
const VFOV = (42 * Math.PI) / 180;

function SoldierFilm() {
  const frame = useCurrentFrame();
  const st = shotState(frame);

  return (
    <AbsoluteFill style={{ background: "#23303A" }}>
      <Canvas3D layered>
        <Camera3d
          transform={Transform.fromXyz(...st.cameraPosition).lookingAt(st.cameraAim)}
          projection={{ Perspective: { fov: VFOV } }}
        />
        <AmbientLight color={st.ambientColor} brightness={st.ambientNits} />
        <DirectionalLight
          transform={Transform.fromXyz(...st.key.position).lookingAt(st.key.target)}
          illuminance={st.key.lux}
          color={st.key.color}
          shadow_maps_enabled
        />
        <Shadows distance={42} firstCascade={12} cascades={1} mapSize={1024} />
        <PointLight
          transform={Transform.fromXyz(0, 2.55, 3.80)}
          color="#C9DCEC"
          intensity={16000}
          range={10}
        />
        <PointLight
          transform={Transform.fromXyz(0, 2.55, 10.20)}
          color="#D7E5F0"
          intensity={16000}
          range={10}
        />
        <PointLight
          transform={Transform.fromXyz(-0.60, 2.45, 11.60)}
          color="#FFD8C4"
          intensity={19000}
          range={9}
        />
        <BunkerKit />
        <Soldiers state={st} />
        <MuzzleFlash state={st} />
        {st.flash > 0.02 && (
          <PointLight
            transform={Transform.fromXyz(
              st.blue.position[0] - 0.30,
              0.30,
              st.blue.position[2] + 0.20,
            )}
            color="#FFD79A"
            intensity={9000 * st.flash}
            range={3.2}
          />
        )}
      </Canvas3D>
    </AbsoluteFill>
  );
}

registerRoot(() => (
  <Composition
    id="soldier-v2"
    component={SoldierFilm}
    width={720}
    height={1280}
    fps={30}
    durationInFrames={900}
  />
));
