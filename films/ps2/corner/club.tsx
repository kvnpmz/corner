// club.tsx - Part 3 club interior. One composition per still or the whole film, driven by part3/shots.json.
// Each shot names: camera (cam, tgt, lens), figures (who, pose, pos, yaw) and props (name -> pos/yaw).
import { AbsoluteFill, Composition, Sequence, registerRoot, staticFile, useCurrentFrame } from "raea";
import { Bloom, Model, Shadows, ToneMapping, AntiAliasing } from "raea/3d";
import { AmbientLight, PointLight } from "raea/light";
import { Transform } from "raea/transform";
import { Camera3d } from "raea/camera";
import shots from "./part3/shots.json";

type V3 = [number, number, number];
type Fig = { who: string; pose: string; pos: V3; yaw: number };
type Prop = { name: string; pos: V3; yaw?: number };
type Shot = { id: string; frames: number; lens: number; cam: V3; tgt: V3; cam1?: V3; tgt1?: V3; figs: Fig[]; props: Prop[] };
const DATA = shots as { fps: number; extras: Fig[]; shots: Shot[] };
const fovOf = (mm: number) => 2 * Math.atan(12 / mm);
const lerp = (a: V3, b: V3, t: number): V3 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const ease = (t: number) => t * t * (3 - 2 * t);
const r7 = (v: V3): V3 => v.map((x) => Math.round(x * 1e7) / 1e7) as V3;

function Club() {
  return (
    <>
      <Model src={staticFile("part3/club_set.glb")} />
      <AmbientLight color="#5a3a6a" brightness={260} />
      {/* stage: pink from above the pole */}
      <PointLight transform={Transform.fromXyz(0, 3.4, -3.3)} color="#ff4fb0" intensity={220000} range={7} />
      <PointLight transform={Transform.fromXyz(-2.2, 3.0, -3.0)} color="#b04fff" intensity={90000} range={6} />
      {/* bar: cool blue */}
      <PointLight transform={Transform.fromXyz(4.2, 2.6, 1.0)} color="#4f8bff" intensity={120000} range={6} />
      {/* table lamp: warm, low over the table */}
      <PointLight transform={Transform.fromXyz(0, 1.75, 0.75)} color="#ffb067" intensity={26000} range={3.2} />
      {/* soft face key from the open side of the booth */}
      <PointLight transform={Transform.fromXyz(-0.8, 1.9, 2.6)} color="#ffd9c4" intensity={30000} range={5} />
      {/* back light behind the booth for a rim on the sitters */}
      <PointLight transform={Transform.fromXyz(0.6, 2.2, -1.2)} color="#ff7ac8" intensity={24000} range={3.5} />
    </>
  );
}

function Figures({ figs }: { figs: Fig[] }) {
  return (
    <>
      {figs.map((p, i) => (
        <Model key={`${p.who}${i}`} name={`${p.who}${i}`} src={staticFile(`part3/${p.who}_${p.pose}.glb`)}
          position={p.pos} rotation={[0, p.yaw, 0]} allowOverlap />
      ))}
    </>
  );
}

function Props({ props }: { props: Prop[] }) {
  return (
    <>
      {props.map((p, i) => (
        <Model key={`${p.name}${i}`} name={`${p.name}${i}`} src={staticFile(`part3/${p.name}.glb`)}
          position={p.pos} rotation={[0, p.yaw ?? 0, 0]} allowOverlap />
      ))}
    </>
  );
}

function ShotView({ s }: { s: Shot }) {
  const f = useCurrentFrame();
  const t = s.frames > 1 ? Math.min(1, f / (s.frames - 1)) : 0;  // constant-speed push (Part 2 gate-clean)
  const cam = r7(s.cam1 ? lerp(s.cam, s.cam1, t) : s.cam);
  const tgt = r7(s.tgt1 ? lerp(s.tgt, s.tgt1, t) : s.tgt);
  return (
    <AbsoluteFill style={{ background: "#07040a" }}>
      <Camera3d transform={Transform.fromXyz(...cam).lookingAt(tgt)} projection={{ Perspective: { fov: fovOf(s.lens) } }} />
      <ToneMapping mode="agx" exposure={0} />
      <AntiAliasing mode="smaa" />
      <Bloom intensity={0.22} threshold={0.8} />
      <Shadows distance={14} mapSize={2048} />
      <Club />
      <Figures figs={[...DATA.extras, ...s.figs]} />
      <Props props={s.props} />
    </AbsoluteFill>
  );
}

function Film() {
  let at = 0;
  return (
    <AbsoluteFill>
      {DATA.shots.map((s) => {
        const from = at; at += s.frames;
        return (
          <Sequence key={s.id} from={from} durationInFrames={s.frames}>
            <ShotView s={s} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
}

const TOTAL = DATA.shots.reduce((a, s) => a + s.frames, 0);
const ONLY = (globalThis as any).process?.env?.SHOT as string | undefined;

registerRoot(() => (
  <>
    <Composition id="part3" component={Film} width={720} height={1280} fps={DATA.fps} durationInFrames={TOTAL} />
  </>
));
