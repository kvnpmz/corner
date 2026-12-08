import { AbsoluteFill, Composition, registerRoot, staticFile } from "raea";
import { Model, ToneMapping } from "raea/3d";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Transform } from "raea/transform";
import { Camera3d } from "raea/camera";

// exactly the rig that produced the good check2.png, with fov varied
const fovs: [string, number][] = [
  ["f6", 2 * Math.atan(6.5 / 60)],
  ["f12", 2 * Math.atan(12 / 30)],
  ["f24", 2 * Math.atan(24 / 30)],
];

function S({ fov }: { fov: number }) {
  return (
    <AbsoluteFill style={{ background: "#8a9298" }}>
      <Camera3d transform={Transform.fromXyz(-7.5, 1.5, 1.2).lookingAt([0, 0.62, 0.0])}
        projection={{ Perspective: { fov } }} />
      <ToneMapping mode="none" />
      <AmbientLight color="#C4CBD2" brightness={2400} />
      <DirectionalLight color="#F6F6F2" illuminance={6000}
        transform={Transform.fromXyz(-6, 6, -3).lookingAt([0, 0.6, 0])} />
      <Model src={staticFile("car_closed.glb")} />
    </AbsoluteFill>
  );
}

registerRoot(() => (
  <>
    {fovs.map(([id, f]) => {
      const C = () => <S fov={f} />;
      return <Composition key={id} id={id} component={C} width={480} height={330} fps={30} durationInFrames={2} />;
    })}
  </>
));
