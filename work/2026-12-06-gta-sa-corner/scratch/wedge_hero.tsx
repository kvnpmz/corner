import { AbsoluteFill, Composition, registerRoot, staticFile } from "raea";
import { Model, ToneMapping } from "raea/3d";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Transform } from "raea/transform";
import { Camera3d } from "raea/camera";

const fov = (mm: number) => 2 * Math.atan(12 / mm);

function S({ src }: { src: string }) {
  return (
    <AbsoluteFill style={{ background: "#8a9298" }}>
      <Camera3d transform={Transform.fromXyz(2.9, 1.5, 3.4).lookingAt([0.3, 0.55, 0.0])}
        projection={{ Perspective: { fov: fov(35) } }} />
      <ToneMapping mode="none" />
      <AmbientLight color="#C4CBD2" brightness={2600} />
      <DirectionalLight color="#F6F6F2" illuminance={6500}
        transform={Transform.fromXyz(6, 7, 5).lookingAt([0, 0.6, 0])} />
      <Model src={staticFile(src)} />
    </AbsoluteFill>
  );
}

const Closed = () => <S src="car_closed.glb" />;
const Open = () => <S src="car_open.glb" />;

registerRoot(() => (
  <>
    <Composition id="c" component={Closed} width={620} height={520} fps={30} durationInFrames={2} />
    <Composition id="o" component={Open} width={620} height={520} fps={30} durationInFrames={2} />
  </>
));
