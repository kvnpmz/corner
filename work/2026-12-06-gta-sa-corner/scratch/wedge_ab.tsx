import { AbsoluteFill, Composition, registerRoot, staticFile } from "raea";
import { Model, ToneMapping } from "raea/3d";
import { AmbientLight } from "raea/light";
import { Transform } from "raea/transform";
import { Camera3d } from "raea/camera";

const fov = (mm: number) => (2 * Math.atan(12 / mm) * Math.PI) / 180;

function Scene({ src }: { src: string }) {
  return (
    <AbsoluteFill style={{ background: "#98a4ae" }}>
      <Camera3d transform={Transform.fromXyz(-9, 2.0, 0).lookingAt([0, 0.6, 0])}
        projection={{ Perspective: { fov: fov(50) } }} />
      <ToneMapping mode="none" />
      <AmbientLight color="#ffffff" brightness={3000} />
      <Model src={staticFile(src)} />
    </AbsoluteFill>
  );
}

export const Mine = () => <Scene src="car_closed.glb" />;
export const Film = () => <Scene src="car.glb" />;
export const Wedge = () => <Scene src="wedge_dedup.glb" />;

registerRoot(() => (
  <>
    <Composition id="mine" component={Mine} width={600} height={400} fps={30} durationInFrames={2} />
    <Composition id="film" component={Film} width={600} height={400} fps={30} durationInFrames={2} />
    <Composition id="wedge" component={Wedge} width={600} height={400} fps={30} durationInFrames={2} />
  </>
));
