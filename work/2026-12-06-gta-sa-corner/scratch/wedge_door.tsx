import { AbsoluteFill, Composition, registerRoot, staticFile } from "raea";
import { Model, ToneMapping } from "raea/3d";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Transform } from "raea/transform";
import { Camera3d } from "raea/camera";

// The car sits at the origin and the cameras are expressed relative to it, which is the
// form raea frames reliably.  Offsets are the film's own, from kit/blocking.json:
//   shot 2 (frames 423-499, the door's beat): cam - car = (-1.62, 1.62, +9.45)   30 mm
//   shot 3 (frame 500 on):                    cam - car = (+0.90, 1.78, -9.00)   24 mm
const SH2_CAM: [number, number, number] = [-1.62, 1.62, 9.45];
const SH2_TGT: [number, number, number] = [-2.8, 1.14, 1.6];
const SH3_CAM: [number, number, number] = [0.90, 1.78, -9.00];
const SH3_TGT: [number, number, number] = [0.0, 1.0, 0.5];

const fov = (mm: number) => 2 * Math.atan(12 / mm);
const SEAT: [number, number, number] = [0.34, 0.0, 0.16];

function Stage({ src, cam, tgt, lens }: {
  src: string;
  cam: [number, number, number];
  tgt: [number, number, number];
  lens: number;
}) {
  return (
    <AbsoluteFill style={{ background: "#8a9298" }}>
      <Camera3d transform={Transform.fromXyz(...cam).lookingAt(tgt)}
        projection={{ Perspective: { fov: fov(lens) } }} />
      <ToneMapping mode="none" />
      <AmbientLight color="#C4CBD2" brightness={2400} />
      <DirectionalLight color="#F6F6F2" illuminance={6000}
        transform={Transform.fromXyz(-6, 7, 5).lookingAt([0, 0.6, 0])} />
      <Model src={staticFile(src)} />
      <Model src={staticFile("cast/driver_Drive0.glb")}
        position={SEAT} rotation={[0, Math.PI, 0]} />
    </AbsoluteFill>
  );
}

// swap "car.glb" for the wedge build
const carFor = (state: string) => state === "open" ? "car_open.glb" : "car_closed.glb";

function make(id: string, cam: [number, number, number], tgt: [number, number, number],
              lens: number, state: string) {
  const C = () => <Stage src={carFor(state)} cam={cam} tgt={tgt} lens={lens} />;
  return <Composition key={id} id={id} component={C} width={540} height={960}
    fps={30} durationInFrames={2} />;
}

registerRoot(() => (
  <>
    {make("s2-closed", SH2_CAM, SH2_TGT, 30, "closed")}
    {make("s2-open", SH2_CAM, SH2_TGT, 30, "open")}
    {make("s3-closed", SH3_CAM, SH3_TGT, 24, "closed")}
    {make("s3-open", SH3_CAM, SH3_TGT, 24, "open")}
  </>
));
