// car_cmp.tsx - side-by-side: the Forma car vs the Polyfork wedge-coupe-80s,
// at the film's departure-shot camera and 720x1280 delivered resolution.
// Read-only comparison; does not touch the film.
import {
  AbsoluteFill, Composition, registerRoot, staticFile,
} from "raea";
import { Entity, Model, Shadows, ToneMapping } from "raea/3d";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Transform } from "raea/transform";
import { Camera3d } from "raea/camera";

type V3 = [number, number, number];

// frame 799 of the departure shot, from blocking.json
const CAM: V3 = [-2.4, 1.78, -22.2];
const TGT: V3 = [-3.3, 1.0, -12.7];
const LENS = 24.0;
// raea's lens convention: vertical fov in RADIANS
const VFOV = 2 * Math.atan(12 / LENS);

const CAR_POS: V3 = [-3.3, 0, -13.2];
const CAR_YAW = Math.PI;

function View() {
  return (
    <AbsoluteFill style={{ background: "#7BB4CF" }}>
      <Camera3d
        transform={Transform.fromXyz(...CAM).lookingAt(TGT)}
        projection={{ Perspective: { fov: VFOV } }}
      />
      <ToneMapping mode="none" />
      <AmbientLight color="#C4CBD2" brightness={3400} />
      <DirectionalLight
        color="#F6F6F2"
        illuminance={8600}
        transform={Transform.fromXyz(-14, 34, -30).lookingAt([-2, 0, -86])}
        shadow_maps_enabled
      />
      <Shadows distance={80} firstCascade={8} mapSize={4096} filter="hardware" />
      {/* left: the Forma car, as shipped */}
      <Entity transform={Transform.fromXyz(CAR_POS[0] - 1.55, CAR_POS[1], CAR_POS[2])}>
        <Model name="forma" src={staticFile("car_forma_cmp.glb")} rotation={[0, CAR_YAW, 0]} />
      </Entity>
      {/* right: polyfork wedge-coupe-80s; its bbox sits 0.331 below origin */}
      <Entity transform={Transform.fromXyz(CAR_POS[0] + 1.55, CAR_POS[1] + 0.331, CAR_POS[2])}>
        <Model name="wedge" src={staticFile("car_wedge_cmp.glb")} rotation={[0, CAR_YAW, 0]} />
      </Entity>
    </AbsoluteFill>
  );
}

registerRoot(() => (
  <Composition id="carcmp" component={View} width={720} height={1280} fps={30} durationInFrames={1} />
));
