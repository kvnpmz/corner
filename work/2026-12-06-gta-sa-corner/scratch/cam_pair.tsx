import { AbsoluteFill, Composition, registerRoot, staticFile } from "raea";
import { Model, ToneMapping } from "raea/3d";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Transform } from "raea/transform";
import { Camera3d } from "raea/camera";

const fov = (mm: number) => 2 * Math.atan(12 / mm);

// shot 3's direction, pulled back until the whole car fits 720x1280 (D = 1.55)
const CAM: [number, number, number] = [0.90 * 1.55, 1.78 * 1.55, -9.00 * 1.55];
const TGT: [number, number, number] = [0.0, 1.0, 0.5];

function S({ src }: { src: string }) {
  return (
    <AbsoluteFill style={{ background: "#8a9298" }}>
      <Camera3d transform={Transform.fromXyz(...CAM).lookingAt(TGT)}
        projection={{ Perspective: { fov: fov(24) } }} />
      <ToneMapping mode="none" />
      <AmbientLight color="#C4CBD2" brightness={2400} />
      <DirectionalLight color="#F6F6F2" illuminance={6000}
        transform={Transform.fromXyz(8, 7, -6).lookingAt([0, 0.6, 0])} />
      <Model src={staticFile(src)} />
    </AbsoluteFill>
  );
}

const Closed = () => <S src="car_closed.glb" />;
const Open = () => <S src="car_open.glb" />;

registerRoot(() => (
  <>
    <Composition id="closed" component={Closed} width={720} height={1280} fps={30} durationInFrames={2} />
    <Composition id="open" component={Open} width={720} height={1280} fps={30} durationInFrames={2} />
  </>
));
