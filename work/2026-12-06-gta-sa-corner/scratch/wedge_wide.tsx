import { AbsoluteFill, Composition, registerRoot, staticFile } from "raea";
import { Model, ToneMapping } from "raea/3d";
import { AmbientLight } from "raea/light";
import { Transform } from "raea/transform";
import { Camera3d } from "raea/camera";

// pull the camera far back along the same axis so the car is certainly in view
const CAR: [number, number, number] = [-3.3, 0, -72.0];

export const Wide = () => (
  <AbsoluteFill style={{ background: "#98a4ae" }}>
    <Camera3d transform={Transform.fromXyz(-14, 6, -104).lookingAt([-3.3, 0.6, -72])}
      projection={{ Perspective: { fov: (2 * Math.atan(12 / 30) * Math.PI) / 180 } }} />
    <ToneMapping mode="none" />
    <AmbientLight color="#ffffff" brightness={3000} />
    <Model src={staticFile("car_closed.glb")} position={CAR} />
  </AbsoluteFill>
);

registerRoot(() => <Composition id="wide" component={Wide} width={540} height={960} fps={30} durationInFrames={2} />);
