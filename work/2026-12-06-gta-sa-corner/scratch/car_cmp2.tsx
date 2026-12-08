// rear three-quarter, so shape and roof/deck read rather than the flat rear
import {
  AbsoluteFill, Composition, registerRoot, staticFile,
} from "raea";
import { Entity, Model, Shadows, ToneMapping } from "raea/3d";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Transform } from "raea/transform";
import { Camera3d } from "raea/camera";

type V3 = [number, number, number];

const CAM: V3 = [-8.6, 2.6, -19.2];
const TGT: V3 = [-3.3, 0.75, -13.2];
const VFOV = 2 * Math.atan(12 / 28);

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
      <Entity transform={Transform.fromXyz(CAR_POS[0] - 1.55, CAR_POS[1], CAR_POS[2])}>
        <Model name="forma" src={staticFile("car_forma_cmp.glb")} rotation={[0, CAR_YAW, 0]} />
      </Entity>
      <Entity transform={Transform.fromXyz(CAR_POS[0] + 1.55, CAR_POS[1] + 0.331, CAR_POS[2])}>
        <Model name="wedge" src={staticFile("car_wedge_cmp.glb")} rotation={[0, CAR_YAW, 0]} />
      </Entity>
    </AbsoluteFill>
  );
}

registerRoot(() => (
  <Composition id="carcmp2" component={View} width={720} height={1280} fps={30} durationInFrames={1} />
));
