import {
  AbsoluteFill, Composition, Sequence, registerRoot, staticFile, useCurrentFrame,
} from "raea";
import { Bloom, Entity, Model, Shadows, Text3D, ToneMapping } from "raea/3d";
import { Card, Surface } from "./src/textures";
import { StandardMaterial } from "raea/pbr";
import { LinearRgba, Srgba } from "raea/color";
const glow = (hex: string, k: number) => LinearRgba.from(Srgba.hex(hex)).mul(k);
import { AmbientLight, PointLight } from "raea/light";
import { Quat, Transform } from "raea/transform";
import { Camera3d } from "raea/camera";
import { Cuboid, Mesh3d } from "raea/mesh";
import blocking from "./part2/blocking.json";

type V3 = [number, number, number];
const DATA = blocking as any;
const FPS: number = DATA.fps;
const FRAMES: number = DATA.frames;
const SHOTS = DATA.shots as { id: string; from: number; dur: number; lens: number }[];

const fovOf = (mm: number) => 2 * Math.atan(12 / mm);
const yawT = (x: number, y: number, z: number, yaw: number) =>
  Transform.fromXyz(x, y, z).withRotation(Quat.fromEuler("XYZ", 0, yaw, 0));

const SET_MATERIALS = [
  "asphalt", "kerb", "pavement", "roadline", "dirt", "stucco_lit", "stucco_warm",
  "stucco_pink", "stucco_green", "brick", "clapboard", "corrugated", "awning", "metal",
  "bark", "car_paint", "window_upper", "window_shop", "door", "signband",
];

const NEON = "#FF3FA4";
const SODIUM = "#FFB46B";

function Street() {
  return (
    <>
      <Model src={staticFile("set.glb")}>
        {SET_MATERIALS.map((m) => (
          <Surface key={m} name={m} material={m} />
        ))}
      </Model>
      <Model src={staticFile("cards.glb")} receiveShadow={false} shadow={false} flat>
        <Card name="palm_frond" material="palm_frond" />
        <Card name="shrub" material="shrub" />
        <Card name="grass" material="grass" />
      </Model>
      <Mesh3d name="ground" transform={Transform.fromXyz(0, -0.03, -120)}>
        <Cuboid half_size={[60, 0.02, 260]} />
        <StandardMaterial base_color="#16181b" perceptual_roughness={0.95} />
      </Mesh3d>
    </>
  );
}

function StreetLights({ near }: { near: number }) {
  const zs: number[] = [];
  for (let z = -240; z <= 40; z += 24) zs.push(z);
  const lit = zs.filter((z) => Math.abs(z - near) < 70);
  return (
    <>
      {lit.map((z) => (
        <Entity key={z}>
          <PointLight transform={Transform.fromXyz(-6.0, 5.4, z)} color={SODIUM} intensity={900000} range={26} />
          <PointLight transform={Transform.fromXyz(6.0, 5.4, z + 12)} color={SODIUM} intensity={900000} range={26} />
          <Mesh3d transform={Transform.fromXyz(-6.0, 5.5, z)}>
            <Cuboid half_size={[0.25, 0.06, 0.12]} />
            <StandardMaterial base_color={SODIUM} emissive={glow(SODIUM, 40)} />
          </Mesh3d>
          <Mesh3d transform={Transform.fromXyz(6.0, 5.5, z + 12)}>
            <Cuboid half_size={[0.25, 0.06, 0.12]} />
            <StandardMaterial base_color={SODIUM} emissive={glow(SODIUM, 40)} />
          </Mesh3d>
        </Entity>
      ))}
    </>
  );
}

function Glass() {
  return (
    <StandardMaterial material="carglass" base_color={Srgba.hex("#3E4C4A").with_alpha(0.10)} alpha_mode="Blend"
      perceptual_roughness={0.15} metallic={0} reflectance={0.12} />
  );
}

function Radio({ on }: { on: boolean }) {
  const r = DATA.radio as V3;
  const dial = glow("#FFB050", on ? 9 : 5);
  return (
    <Entity transform={Transform.fromXyz(...r)}>
      <Mesh3d transform={Transform.fromXyz(0, 0, 0.004)}>
        <Cuboid half_size={[0.11, 0.04, 0.006]} />
        <StandardMaterial base_color="#0b0b0c" perceptual_roughness={0.6} />
      </Mesh3d>
      <Mesh3d transform={Transform.fromXyz(-0.012, 0.006, -0.003)}>
        <Cuboid half_size={[0.062, 0.011, 0.001]} />
        <StandardMaterial base_color="#FFB050" emissive={dial} />
      </Mesh3d>
      {[-0.06, -0.035, -0.01, 0.015, 0.04].map((x) => (
        <Mesh3d key={x} transform={Transform.fromXyz(x, 0.006, -0.0045)}>
          <Cuboid half_size={[0.0012, 0.008, 0.0006]} />
          <StandardMaterial base_color={"#3a1c06"} emissive={glow("#3a1c06", 2)} />
        </Mesh3d>
      ))}
      <Mesh3d transform={Transform.fromXyz(0.008, 0.006, -0.0048)}>
        <Cuboid half_size={[0.0015, 0.013, 0.0006]} />
        <StandardMaterial base_color={"#FF2A10"} emissive={glow("#FF2A10", 10)} />
      </Mesh3d>
      {["88", "92", "96", "100", "104", "108"].map((t, i) => (
        <Mesh3d key={t} transform={Transform.fromXyz(0.05 - 0.022 * i - 0.025, 0.026, -0.004).withRotation(Quat.fromEuler("XYZ", 0, Math.PI, 0))}>
          <Text3D size={0.009} depth={0.0005} weight={600} read={false}>{t}</Text3D>
          <StandardMaterial base_color={"#FFB050"} emissive={glow("#FFB050", on ? 5 : 3)} />
        </Mesh3d>
      ))}
      <Mesh3d transform={Transform.fromXyz(0.078, -0.014, -0.006)}>
        <Cuboid half_size={[0.009, 0.009, 0.006]} />
        <StandardMaterial base_color="#2a2a2c" perceptual_roughness={0.4} metallic={0.6} />
      </Mesh3d>
      <PointLight transform={Transform.fromXyz(0, 0.0, -0.06)} color="#FFB050" intensity={on ? 900 : 500} range={0.6} />
    </Entity>
  );
}

function Car({ f }: { f: number }) {
  const k = DATA.frame[f];
  const [x, y, z] = k.car as V3;
  const h = DATA.hinge as V3;
  return (
    <Entity transform={Transform.fromXyz(x, y, z)}>
      <Model name="car" src={staticFile("part2/car_cut.glb")}>
        <Glass />
      </Model>
      <Entity transform={Transform.fromXyz(...h).withRotation(Quat.fromEuler("XYZ", 0, (k.door * Math.PI) / 180, 0))}>
        <Model name="car_door_w" src={staticFile("part2/car_door_w.glb")} allowOverlap>
          <Glass />
        </Model>
      </Entity>
      <Radio on={k.radio} />
      <PointLight transform={Transform.fromXyz(-1.05, 1.15, -0.55)} color="#FFB062" intensity={14000} range={2.6} />
      <PointLight transform={Transform.fromXyz(1.05, 1.15, -0.55)} color="#7FB2FF" intensity={14000} range={2.6} />
      <PointLight transform={Transform.fromXyz(0, 0.95, 0.30)} color="#9AA6C0" intensity={2500} range={1.6} />
    </Entity>
  );
}

function Club({ f }: { f: number }) {
  const C = DATA.club;
  const [x, , z] = C.door as V3;
  const k = DATA.frame[f];
  const a = (k.club_door * Math.PI) / 180;
  const n = C.nrm as [number, number];
  return (
    <>
      <Entity transform={yawT(x + n[0] * 0.55, 2.95, z + n[1] * 0.55, C.yaw + Math.PI)}>
        <Mesh3d transform={Transform.fromXyz(-1.05, 0, 0)}>
          <Text3D size={0.46} depth={0.03} weight={700} read={false}>RODEO</Text3D>
          <StandardMaterial base_color={NEON} emissive={glow(NEON, 18)} />
        </Mesh3d>
      </Entity>
      <PointLight transform={Transform.fromXyz(x + n[0] * 1.0, 2.6, z + n[1] * 1.0)} color={NEON} intensity={140000} range={9} />
      <PointLight transform={Transform.fromXyz(x + n[0] * 0.5, 2.3, z + n[1] * 0.5)} color="#FF9A4A" intensity={50000} range={4} />
      {k.inside && (
        <Entity transform={yawT(x, 0, z, C.yaw)}>
          <Mesh3d transform={Transform.fromXyz(0, 0.15, 4.2)}>
            <Cuboid half_size={[5, 0.02, 4]} />
            <StandardMaterial base_color="#2a1714" perceptual_roughness={0.55} />
          </Mesh3d>
          <Mesh3d transform={Transform.fromXyz(0, 3.4, 4.2)}>
            <Cuboid half_size={[5, 0.02, 4]} />
            <StandardMaterial base_color="#0b0709" perceptual_roughness={0.9} />
          </Mesh3d>
          <Mesh3d transform={Transform.fromXyz(0, 1.7, 8.2)}>
            <Cuboid half_size={[5, 1.7, 0.05]} />
            <StandardMaterial base_color="#3a0f22" perceptual_roughness={0.9} />
          </Mesh3d>
          {[-5, 5].map((sx) => (
            <Mesh3d key={sx} transform={Transform.fromXyz(sx, 1.7, 4.2)}>
              <Cuboid half_size={[0.05, 1.7, 4]} />
              <StandardMaterial base_color="#2a0c1a" perceptual_roughness={0.9} />
            </Mesh3d>
          ))}
          <Mesh3d transform={Transform.fromXyz(-3.05, 1.7, 0.12)}>
            <Cuboid half_size={[2.5, 1.7, 0.05]} />
            <StandardMaterial base_color="#24101a" perceptual_roughness={0.9} />
          </Mesh3d>
          <Mesh3d transform={Transform.fromXyz(3.05, 1.7, 0.12)}>
            <Cuboid half_size={[2.5, 1.7, 0.05]} />
            <StandardMaterial base_color="#24101a" perceptual_roughness={0.9} />
          </Mesh3d>
          <Mesh3d transform={Transform.fromXyz(0, 2.85, 0.12)}>
            <Cuboid half_size={[0.6, 0.55, 0.05]} />
            <StandardMaterial base_color="#24101a" perceptual_roughness={0.9} />
          </Mesh3d>
          <Mesh3d transform={Transform.fromXyz(0, 1.05, 6.4)}>
            <Cuboid half_size={[3.2, 0.5, 0.35]} />
            <StandardMaterial base_color="#1a0c10" perceptual_roughness={0.5} />
          </Mesh3d>
          <Mesh3d transform={Transform.fromXyz(0, 1.56, 6.06)}>
            <Cuboid half_size={[3.2, 0.012, 0.012]} />
            <StandardMaterial base_color={NEON} emissive={glow(NEON, 14)} />
          </Mesh3d>
          <PointLight transform={Transform.fromXyz(0, 2.8, 5.2)} color={NEON} intensity={260000} range={9} />
          <PointLight transform={Transform.fromXyz(-2.5, 2.6, 2.4)} color="#FF9A4A" intensity={90000} range={6} />
          <PointLight transform={Transform.fromXyz(2.2, 2.7, 3.0)} color="#B04BFF" intensity={80000} range={6} />
          <Entity transform={yawT(-0.55, 0, 0.18, -a)}>
            <Mesh3d transform={Transform.fromXyz(0.55, 1.28, 0)}>
              <Cuboid half_size={[0.55, 1.12, 0.03]} />
              <StandardMaterial base_color="#3b2418" perceptual_roughness={0.6} />
            </Mesh3d>
            <Mesh3d transform={Transform.fromXyz(0.95, 1.2, 0.05)}>
              <Cuboid half_size={[0.02, 0.12, 0.02]} />
              <StandardMaterial base_color="#b9a98a" perceptual_roughness={0.3} metallic={0.8} />
            </Mesh3d>
          </Entity>
        </Entity>
      )}
    </>
  );
}

function Figures({ f }: { f: number }) {
  const figs = DATA.frame[f].figs as Record<string, { pose: string; pos: V3; yaw: number }>;
  return (
    <>
      {Object.entries(figs).map(([who, p]) => (
        <Model key={who} name={who} src={staticFile(`part2/${who}_${p.pose}.glb`)}
          position={p.pos} rotation={[0, p.yaw, 0]} allowOverlap />
      ))}
    </>
  );
}

function Scene({ f }: { f: number }) {
  const k = DATA.frame[f];
  const near = k.car[2];
  return (
    <AbsoluteFill style={{ background: "#04060B" }}>
      <Camera3d transform={Transform.fromXyz(...(k.cam as V3)).lookingAt(k.tgt)}
        projection={{ Perspective: { fov: fovOf(k.lens) } }} />
      <ToneMapping mode="agx" exposure={0} />
      <Bloom intensity={0.18} threshold={0.8} />
      <AmbientLight color="#2B3552" brightness={160} />
      <Shadows distance={40} mapSize={2048} />
      {!k.inside && <Street />}
      <StreetLights near={k.inside ? DATA.club.door[2] : near} />
      <Car f={f} />
      <Club f={f} />
      <Figures f={f} />
      {k.fade < 1 && (
        <AbsoluteFill style={{ background: "#000000", opacity: 1 - k.fade }} />
      )}
    </AbsoluteFill>
  );
}

function Shot({ idx }: { idx: number }) {
  const local = useCurrentFrame();
  return <Scene f={SHOTS[idx].from + local} />;
}

function Film() {
  return (
    <AbsoluteFill>
      {SHOTS.map((s, i) => (
        <Sequence key={s.id} from={s.from} durationInFrames={s.dur} layout="none">
          <Shot idx={i} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
}

registerRoot(() => (
  <Composition id="corner-part2" component={Film} width={DATA.width} height={DATA.height} fps={FPS}
    durationInFrames={FRAMES} />
));
