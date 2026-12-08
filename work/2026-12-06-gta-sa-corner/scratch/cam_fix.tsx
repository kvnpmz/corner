import { AbsoluteFill, Composition, registerRoot, staticFile } from "raea";
import { Model, ToneMapping } from "raea/3d";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Transform } from "raea/transform";
import { Camera3d } from "raea/camera";

const SRC = "car_closed.glb";
const fov = (mm: number) => 2 * Math.atan(12 / mm);

// Shot 3's own direction, pulled back until the whole car fits 720x1280.
// The film's cam is (+0.90, 1.78, -9.00) from the car, looking at (+0.0, 1.0, +0.50).
// At 24 mm that crops the car, so the distance is multiplied until it fits.
const DIR: [number, number, number] = [0.90, 1.78, -9.00];
const TGT: [number, number, number] = [0.0, 1.0, 0.5];
const D = 1.55;   // pull-back factor
const CAM: [number, number, number] = [DIR[0] * D, DIR[1] * D, DIR[2] * D];

export const Alone = () => (
  <AbsoluteFill style={{ background: "#8a9298" }}>
    <Camera3d transform={Transform.fromXyz(...CAM).lookingAt(TGT)}
      projection={{ Perspective: { fov: fov(24) } }} />
    <ToneMapping mode="none" />
    <AmbientLight color="#C4CBD2" brightness={2400} />
    <DirectionalLight color="#F6F6F2" illuminance={6000}
      transform={Transform.fromXyz(8, 7, -6).lookingAt([0, 0.6, 0])} />
    <Model src={staticFile(SRC)} />
  </AbsoluteFill>
);

registerRoot(() => (
  <Composition id="alone" component={Alone} width={720} height={1280} fps={30} durationInFrames={2} />
));
