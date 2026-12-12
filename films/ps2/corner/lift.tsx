import { AbsoluteFill, Composition, Sequence, registerRoot, staticFile, useCurrentFrame } from "raea";
import { AntiAliasing, Bloom, Entity, Model, Shadows, Text3D, ToneMapping } from "raea/3d";
import { StandardMaterial } from "raea/pbr";
import { LinearRgba, Srgba } from "raea/color";
import { AmbientLight, DirectionalLight, PointLight } from "raea/light";
import { Quat, Transform } from "raea/transform";
import { Camera3d } from "raea/camera";
import { Cuboid, Mesh3d } from "raea/mesh";
import { Affine2 } from "raea/math";
import shots from "./part4/shots.json";
import jaw from "./part4/jaw.json";
import talk from "./part4/talk.json";
import tiles from "./media/tex/p4/tiles.json";
import blocking from "./part2/blocking.json";

type V3 = [number, number, number];
type Fig = { who: string; clip: string; origin: V3; yaw: number; scale: number; jaw?: string };
type Prop = { name: string; pos: V3; angle_deg?: number; move?: { turn_deg: number; at_s: number; dur_s: number } };
type Shot = { id: string; frames: number; lens: number; cam: V3; tgt: V3; cam1?: V3; tgt1?: V3; figs: Fig[]; props: Prop[] };
const SHOTS = (shots as any).shots as Shot[];
const FPS = (shots as any).fps as number;
const TILES = (tiles as any).tiles as Record<string, [string, number, boolean]>;
const JAW = jaw as Record<string, Record<string, [number, number][]>>;
const TALK = talk as Record<string, Record<string, [number, number]>>;
const P2 = blocking as any;
const STARTS: number[] = [];
SHOTS.reduce((a, s) => (STARTS.push(a), a + s.frames), 0);
const TOTAL = SHOTS.reduce((a, s) => a + s.frames, 0);

const fovOf = (mm: number) => 2 * Math.atan(12 / mm);
const lerp = (a: V3, b: V3, t: number): V3 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const r7 = (v: V3): V3 => v.map((x) => Math.round(x * 1e7) / 1e7) as V3;
const glow = (hex: string, k: number) => LinearRgba.from(Srgba.hex(hex)).mul(k);
const CLUB = ["01", "02", "03"];
const KERB = ["04", "05", "06", "22"];

function Skin({ material, tex, tint, rough = 0.95, metal = 0 }: { material?: string; tex: string; tint?: string; rough?: number; metal?: number }) {
  const [file, metres] = TILES[tex];
  const s = 1 / metres;
  return (
    <StandardMaterial material={material} {...(tint ? { base_color: tint } : {})} base_color_texture={staticFile(file)}
      uv_transform={Affine2.fromScale([s, s])} perceptual_roughness={rough} metallic={metal} reflectance={0.2} />
  );
}

function BoxTex({ tex, size, tint = "#ffffff", rough = 0.9 }: { tex: string; size: [number, number]; tint?: string; rough?: number }) {
  const [file, metres] = TILES[tex];
  return (
    <StandardMaterial base_color={tint} base_color_texture={staticFile(file)}
      uv_transform={Affine2.fromScale([size[0] / metres, size[1] / metres])} perceptual_roughness={rough} metallic={0} reflectance={0.2} />
  );
}

function Club() {
  return (
    <>
      <Model name="club" src={staticFile("part4/club_set_uv.glb")}>
        <Skin material="floor" tex="club_carpet" tint="#ffffff" />
        {["wall_back", "wall_front", "wall_left", "wall_right"].map((m) => <Skin key={m} material={m} tex="club_wall" tint="#ffffff" />)}
        <Skin material="ceiling" tex="club_ceiling" tint="#ffffff" />
        <Skin material="booth" tex="booth_vinyl" tint="#ffffff" rough={0.7} />
        <Skin material="booth2" tex="booth_vinyl" tint="#c8a0a8" rough={0.7} />
        <Skin material="table_top" tex="wood_dark" tint="#ffffff" rough={0.5} />
        <Skin material="table_post" tex="metal_dark" tint="#5a5a62" rough={0.5} metal={0.6} />
        <Skin material="table_foot" tex="metal_dark" tint="#5a5a62" rough={0.5} metal={0.6} />
        <Skin material="stage" tex="stage_deck" tint="#ffffff" />
        <Skin material="truss" tex="metal_dark" tint="#ffffff" rough={0.5} metal={0.5} />
        <Skin material="pole" tex="chrome" tint="#ffffff" rough={0.25} metal={0.8} />
        <Skin material="bar" tex="bar_front" tint="#ffffff" rough={0.6} />
        <Skin material="backbar_0" tex="onyx" tint="#ffffff" rough={0.5} />
        <Skin material="stool" tex="stool_vinyl" tint="#ffffff" rough={0.7} />
      </Model>
      <AmbientLight color="#5a3a6a" brightness={260} />
      <PointLight transform={Transform.fromXyz(0, 3.4, -3.3)} color="#ff4fb0" intensity={220000} range={7} />
      <PointLight transform={Transform.fromXyz(-2.2, 3.0, -3.0)} color="#b04fff" intensity={90000} range={6} />
      <PointLight transform={Transform.fromXyz(4.2, 2.6, 1.0)} color="#4f8bff" intensity={120000} range={6} />
      <PointLight transform={Transform.fromXyz(0, 1.75, 0.75)} color="#ffb067" intensity={26000} range={3.2} />
      <PointLight transform={Transform.fromXyz(-0.8, 1.9, 2.6)} color="#ffd9c4" intensity={30000} range={5} />
      <PointLight transform={Transform.fromXyz(0.6, 2.2, -1.2)} color="#ff7ac8" intensity={24000} range={3.5} />
    </>
  );
}

const SET_MATERIALS = [
  "asphalt", "kerb", "pavement", "roadline", "dirt", "stucco_lit", "stucco_warm", "stucco_pink", "stucco_green", "brick",
  "clapboard", "corrugated", "awning", "metal", "bark", "car_paint", "window_upper", "window_shop", "door", "signband",
];
const SODIUM = "#FFB46B";
const NEON = "#FF3FA4";
const PARK = P2.park as V3;

function carZ(id: string, g: number): number {
  if (KERB.includes(id)) return PARK[2];
  const i23 = STARTS[SHOTS.findIndex((s) => s.id === "23")];
  if (Number(id) >= 23) return PARK[2] + 0.2 * (g - i23);
  const i07 = STARTS[SHOTS.findIndex((s) => s.id === "07")];
  return P2.frame[0].car[2] + 0.2 * (g - i07);
}

function Street({ z }: { z: number }) {
  const zs: number[] = [];
  for (let k = -240; k <= 40; k += 24) zs.push(k);
  const lit = zs.filter((k) => Math.abs(k - z) < 70);
  const C = P2.club;
  const n = C.nrm as [number, number];
  const [dx, , dz] = C.door as V3;
  return (
    <Entity transform={Transform.fromXyz(-PARK[0], 0, -z)}>
      <Model name="street" src={staticFile("set.glb")}>
        {SET_MATERIALS.map((m) => <Skin key={m} material={m} tex={"st_" + m} tint="#ffffff" rough={1} />)}
      </Model>
      <Model name="cards" src={staticFile("cards.glb")} receiveShadow={false} shadow={false} flat>
        {["palm_frond", "shrub", "grass"].map((m) => (
          <StandardMaterial key={m} material={m} base_color_texture={staticFile(TILES["st_" + m][0])} perceptual_roughness={1}
            metallic={0} reflectance={0} alpha_mode={{ Mask: 0.5 }} cull_mode="None" double_sided />
        ))}
      </Model>
      <Mesh3d name="ground" transform={Transform.fromXyz(0, -0.03, -120)}>
        <Cuboid half_size={[60, 0.02, 260]} />
        <BoxTex tex="st_asphalt" size={[120, 520]} tint="#6a6c70" rough={0.95} />
      </Mesh3d>
      {lit.map((k) => (
        <Entity key={k}>
          <Mesh3d transform={Transform.fromXyz(-6.0, 5.5, k)}><Cuboid half_size={[0.25, 0.06, 0.12]} /><StandardMaterial base_color="#8a8478" /></Mesh3d>
          <Mesh3d transform={Transform.fromXyz(6.0, 5.5, k + 12)}><Cuboid half_size={[0.25, 0.06, 0.12]} /><StandardMaterial base_color="#8a8478" /></Mesh3d>
        </Entity>
      ))}
    </Entity>
  );
}

function Glass() {
  return (
    <StandardMaterial material="carglass" base_color={Srgba.hex("#3E4C4A").with_alpha(0.10)} alpha_mode="Blend"
      perceptual_roughness={0.15} metallic={0} reflectance={0.12} />
  );
}

function Radio({ on }: { on: boolean }) {
  const r = P2.radio as V3;
  const dial = glow("#FFB050", on ? 9 : 5);
  return (
    <Entity transform={Transform.fromXyz(...r)}>
      <Mesh3d transform={Transform.fromXyz(0, 0, 0.004)}>
        <Cuboid half_size={[0.11, 0.04, 0.006]} />
        <BoxTex tex="radio_face" size={[0.22, 0.08]} rough={0.6} />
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
      <PointLight transform={Transform.fromXyz(0, 0.0, -0.06)} color="#FFB050" intensity={on ? 900 : 500} range={0.6} />
    </Entity>
  );
}

function CarSkin({ hideSeat = false }: { hideSeat?: boolean }) {
  return (
    <>
      <Glass />
      <Skin material="Material_0" tex="car_paint_n" tint="#ffffff" rough={0.6} />
      <Skin material="car_swing_paint" tex="car_paint_n" rough={0.6} />
      <Skin material="car_seat" tex="seat_cloth" tint="#ffffff" />
      {hideSeat
        ? <StandardMaterial material="car_seat_pb" base_color={Srgba.hex("#000000").with_alpha(0)} alpha_mode="Blend" />
        : <Skin material="car_seat_pb" tex="seat_cloth" tint="#ffffff" />}
      <Skin material="car_interior" tex="dash_plastic" tint="#ffffff" rough={0.7} />
      <Skin material="car_headliner" tex="headliner" tint="#ffffff" />
      <Skin material="car_frame_mat" tex="frame_metal" tint="#ffffff" rough={0.5} metal={0.4} />
      <Skin material="car_hinge_mat" tex="frame_metal" tint="#ffffff" rough={0.5} metal={0.4} />
    </>
  );
}

function Car({ door, radioOn, hideSeat }: { door: number; radioOn: boolean; hideSeat: boolean }) {
  const h = P2.hinge as V3;
  return (
    <>
      <Model name="car" src={staticFile("part4/car_cut_uv.glb")}>
        <CarSkin hideSeat={hideSeat} />
      </Model>
      <Entity transform={Transform.fromXyz(...h).withRotation(Quat.fromEuler("XYZ", 0, (door * Math.PI) / 180, 0))}>
        <Model name="car_door_w" src={staticFile("part4/car_door_w_uv.glb")} allowOverlap>
          <Glass />
          <Skin material="Material_0" tex="car_paint_n" tint="#ffffff" rough={0.6} />
        </Model>
      </Entity>
      <Radio on={radioOn} />
    </>
  );
}

const PROP_SKIN: Record<string, [string, string, string?][]> = {
  mop_bucket: [["mop_plastic", "mop_plastic"], ["water", "water"], ["dash_plastic", "dash_plastic"], ["metal_dark", "metal_dark"], ["mop_head", "mop_head"]],
  rear_bench: [["bench_cloth", "seat_cloth"], ["bench_base", "dash_plastic"]],
  passenger_seat_tipped: [["seat_cloth", "seat_cloth"]],
  radio_dial: [["chrome", "chrome"], ["dial_mark", "neutral", "#ff6a20"]],
  destiny_hand: [],
};


const KNOB: V3 = [-0.01, -0.027, -0.002];

function PropModel({ p, t }: { p: Prop; t: number }) {
  let rot = Quat.fromEuler("XYZ", 0, 0, 0);
  let pos = p.pos;
  if (p.name === "destiny_hand" && p.move) {
    const u = Math.min(1, Math.max(0, (t - p.move.at_s) / p.move.dur_s));
    const a = (-p.move.turn_deg * Math.PI / 180) * u * u * (3 - 2 * u);
    const K: V3 = [0.11, -0.047, 0.01];
    const D: V3 = [-0.30, -0.28, -0.91];
    const n = Math.hypot(...D);
    const yaw = Math.atan2(-D[0], -D[2]), pitch = Math.asin(D[1] / n);
    return (
      <Entity transform={Transform.fromXyz(p.pos[0] + K[0], p.pos[1] + K[1], p.pos[2] + K[2]).withRotation(Quat.fromEuler("YXZ", yaw, pitch, 0))}>
        <Entity transform={Transform.fromXyz(0, 0, 0).withRotation(Quat.fromEuler("XYZ", 0, 0, a))}>
          <Entity transform={Transform.fromXyz(0, 0, 0).withRotation(Quat.fromEuler("XYZ", -pitch, -yaw, 0))}>
            <Model name={p.name} src={staticFile(`part4/${p.name}.glb`)} position={[-K[0], -K[1], -K[2]]} allowOverlap>
              {(PROP_SKIN[p.name] ?? []).map(([m, tex, tint]) => <Skin key={m} material={m} tex={tex} tint={tint ?? "#ffffff"} />)}
            </Model>
          </Entity>
        </Entity>
      </Entity>
    );
  }
  if (p.name === "radio_dial") {
    const m = SHOTS.find((s) => s.props.some((q) => q.name === "destiny_hand"))!.props.find((q) => q.name === "destiny_hand")!.move!;
    const u = Math.min(1, Math.max(0, (t - m.at_s) / m.dur_s));
    rot = Quat.fromEuler("XYZ", 0, 0, (-m.turn_deg * Math.PI / 180) * u * u * (3 - 2 * u));
    pos = [p.pos[0] + KNOB[0], p.pos[1] + KNOB[1], p.pos[2] + KNOB[2]];
  }
  return (
    <Entity transform={Transform.fromXyz(...pos).withRotation(rot)}>
      <Model name={p.name} src={staticFile(`part4/${p.name}.glb`)} allowOverlap>
        {(PROP_SKIN[p.name] ?? []).map(([m, tex, tint]) => <Skin key={m} material={m} tex={tex} tint={tint ?? "#ffffff"} />)}
      </Model>
    </Entity>
  );
}

function speaking(id: string, who: string, f: number) {
  return (JAW[id]?.[who] ?? []).some(([a, b]) => f >= a && f < b);
}

const EYE_TINT = new LinearRgba(3, 1, 1, 1);

function talkSpan(id: string, g: Fig, f: number) {
  const r = TALK[id]?.[g.who];
  return r && f >= r[0] && f < r[1] ? r : null;
}
function clipOf(id: string, g: Fig, f: number) {
  const jawOpen = g.jaw && speaking(id, g.who, f);
  return g.clip + (talkSpan(id, g, f) ? "Talk" : "") + (jawOpen ? "Jaw" : "");
}
function timeOf(id: string, g: Fig, f: number) {
  const r = talkSpan(id, g, f);
  return (r ? f - r[0] : f) / FPS;
}

function Cast({ s, f }: { s: Shot; f: number }) {
  return (
    <>
      {s.figs.map((g) => (
        <Entity key={g.who} transform={Transform.fromXyz(...g.origin).withRotation(Quat.fromEuler("XYZ", 0, g.yaw, 0)).withScale(g.scale)}>
          <Model name={`${g.who}-${s.id}`} src={staticFile(`cast_sh2/${g.who}.glb`)}
            animation={clipOf(s.id, g, f)} time={timeOf(s.id, g, f)} allowOverlap>
            <StandardMaterial material="eye_iris" emissive={EYE_TINT} />
            <StandardMaterial material="eye_iris.001" emissive={EYE_TINT} />
          </Model>
        </Entity>
      ))}
    </>
  );
}

function ShotView({ s, g0 }: { s: Shot; g0: number }) {
  const f = useCurrentFrame();
  const t = s.frames > 1 ? Math.min(1, f / (s.frames - 1)) : 0;
  const cam = r7(s.cam1 ? lerp(s.cam, s.cam1, t) : s.cam);
  const tgt = r7(s.tgt1 ? lerp(s.tgt, s.tgt1, t) : s.tgt);
  const club = CLUB.includes(s.id);
  const door = s.props.find((p) => p.name === "car_door_open");
  const tipped = s.props.some((p) => p.name === "passenger_seat_tipped");
  const radioOn = true;
  return (
    <AbsoluteFill style={{ background: club ? "#07040a" : "#9fc3e4" }}>
      <Camera3d transform={Transform.fromXyz(...cam).lookingAt(tgt)} projection={{ Perspective: { fov: fovOf(s.lens) } }} />
      <ToneMapping mode="agx" exposure={club ? 0 : -0.4} />
      <AntiAliasing mode="smaa" />
      <Bloom intensity={club ? 0.22 : 0.18} threshold={0.8} />
      {club ? (
        <>
          <Shadows distance={14} mapSize={2048} />
          <Club />
        </>
      ) : (
        <>
          <Shadows distance={40} mapSize={2048} />
          <AmbientLight color="#cfe0f2" brightness={1300} />
          <DirectionalLight color="#fff1dc" illuminance={26000} transform={Transform.fromXyz(-4, 9, 6).lookingAt([0, 0, 0])} />
          <Street z={carZ(s.id, g0 + f)} />
          <Car door={door ? door.angle_deg ?? 75 : 0} radioOn={radioOn} hideSeat={tipped} />
        </>
      )}
      {s.props.filter((p) => p.name !== "car_door_open").map((p) => <PropModel key={p.name} p={p} t={f / FPS} />)}
      <Cast s={s} f={f} />
    </AbsoluteFill>
  );
}

const ONLY = (globalThis as any).process?.env?.SHOT as string | undefined;

function Film() {
  return (
    <AbsoluteFill>
      {SHOTS.map((s, i) => (
        <Sequence key={s.id} from={STARTS[i]} durationInFrames={s.frames}>
          <ShotView s={s} g0={STARTS[i]} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
}

function Still({ shot = "02", cam, tgt, lens }: { shot?: string; cam?: V3; tgt?: V3; lens?: number }) {
  const i = SHOTS.findIndex((s) => s.id === shot);
  const s = cam ? { ...SHOTS[i], cam, tgt: tgt ?? SHOTS[i].tgt, cam1: undefined, tgt1: undefined, lens: lens ?? SHOTS[i].lens } : SHOTS[i];
  return <ShotView s={s} g0={STARTS[i]} />;
}

registerRoot(() => (
  <>
    <Composition id="part4" component={Film} width={720} height={1280} fps={FPS} durationInFrames={TOTAL} />
    <Composition id="still" component={Still} width={720} height={1280} fps={FPS} durationInFrames={120} />
  </>
));
