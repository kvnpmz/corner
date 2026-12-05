// Frozen 30.000 s vertical soldier film — raea 0.1.14 native 3D, no three.js, no Cycles.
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

// 48 degrees vertical keeps a 1.82 m soldier above 15% of 1280 px at every shot distance.
const VFOV = (48 * Math.PI) / 180;

function SoldierFilm() {
  const frame = useCurrentFrame();
  const st = shotState(frame);

  return (
    <AbsoluteFill style={{ background: "#0B1720" }}>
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
        <BunkerKit state={st} />
        <Soldiers state={st} />
        <MuzzleFlash state={st} />
        {st.flash > 0.02 && (
          <PointLight
            transform={Transform.fromXyz(
              st.blue.position[0] - 0.76,
              1.28,
              st.blue.position[2] + 0.72,
            )}
            color="#FFD79A"
            intensity={52000 * st.flash}
            range={7}
          />
        )}
      </Canvas3D>
    </AbsoluteFill>
  );
}

registerRoot(() => (
  <Composition
    id="one-session-soldier"
    component={SoldierFilm}
    width={720}
    height={1280}
    fps={30}
    durationInFrames={900}
  />
));
