import { AbsoluteFill, Composition, registerRoot, staticFile } from "raea";
import { Model, ToneMapping } from "raea/3d";
import { AmbientLight } from "raea/light";
import { Transform } from "raea/transform";
import { Camera3d } from "raea/camera";
import { Cuboid, Mesh3d } from "raea/mesh";

// shot 3 camera exactly as the film builds it
const CAM: [number, number, number] = [-2.4, 1.78, -81.0];
const TGT: [number, number, number] = [-3.3, 1.0, -71.5];
const fov = (mm: number) => (2 * Math.atan(12 / mm) * Math.PI) / 180;

export const T = () => (
  <AbsoluteFill style={{ background: "#303840" }}>
    <Camera3d transform={Transform.fromXyz(...CAM).lookingAt(TGT)}
      projection={{ Perspective: { fov: fov(24) } }} />
    <ToneMapping mode="none" />
    <AmbientLight color="#ffffff" brightness={3000} />
    {/* a 1 m cube exactly where the car's centre should be */}
    <Mesh3d name="ref" transform={Transform.fromXyz(-3.3, 0.5, -72)}>
      <Cuboid half_size={[0.5, 0.5, 0.5]} />
    </Mesh3d>
    <Model src={staticFile("car_closed.glb")} position={[-3.3, 0, -72]} />
  </AbsoluteFill>
);

registerRoot(() => <Composition id="t" component={T} width={540} height={960} fps={30} durationInFrames={2} />);
