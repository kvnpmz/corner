import { AbsoluteFill, Composition, registerRoot, staticFile, useCurrentFrame, useVideoConfig } from "raea";
import { Entity, Model, ToneMapping } from "raea/3d";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Quat, Transform } from "raea/transform";
import { Camera3d } from "raea/camera";
import { Cuboid, Mesh3d } from "raea/mesh";
import { StandardMaterial } from "raea/pbr";
import shots from "./shots.json";

type Fig = { who: string; clip: string; origin: number[]; yaw: number; scale: number; jaw?: string };
export function Probe({ shot = "07", jaw = false }: { shot?: string; jaw?: boolean }) {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const s = (shots as any).shots.find((x: any) => x.id === shot);
  const fov = 2 * Math.atan(12 / s.lens);
  const car = !["01", "02", "03"].includes(shot);
  return (
    <AbsoluteFill style={{ background: "#1a1622" }}>
      <Camera3d transform={Transform.fromXyz(s.cam[0], s.cam[1], s.cam[2]).lookingAt(s.tgt)} projection={{ Perspective: { fov } }} />
      <ToneMapping mode="agx" exposure={-0.6} />
      <AmbientLight color="#c9d3e0" brightness={1600} />
      <DirectionalLight color="#fff3e4" illuminance={9000} transform={Transform.fromXyz(-3, 5, 4).lookingAt([0, 0, 0])} />
      <Mesh3d transform={Transform.fromXyz(0, -0.05, 0)}><Cuboid half_size={[8, 0.05, 8]} /><StandardMaterial base_color="#3a3a40" /></Mesh3d>
      {car && <Model name="car" src={staticFile("part2/car_cut.glb")} />}
      {s.figs.map((g: Fig) => (
        <Entity key={g.who} transform={Transform.fromXyz(g.origin[0], g.origin[1], g.origin[2]).withRotation(Quat.fromEuler("XYZ", 0, g.yaw, 0)).withScale(g.scale)}>
          <Model name={`${g.who}-${shot}`} src={staticFile(`cast_sh2/${g.who}.glb`)}
            animation={g.clip + (jaw && g.jaw ? "Jaw" : "")} time={f / fps} allowOverlap />
        </Entity>
      ))}
    </AbsoluteFill>
  );
}
registerRoot(() => <Composition id="probe" component={Probe} width={720} height={1280} fps={30} durationInFrames={30} />);
