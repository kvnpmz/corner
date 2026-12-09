import {
  AbsoluteFill, Composition, Sequence, registerRoot, staticFile, useCurrentFrame,
} from "raea";
import { Entity, Model, Shadows, ToneMapping } from "raea/3d";
import { Card, SkyMaterial, Surface } from "./src/textures";
import { StandardMaterial } from "raea/pbr";
import { Srgba } from "raea/color";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Quat, Transform } from "raea/transform";
import { Camera3d } from "raea/camera";
import { Cuboid, Mesh3d } from "raea/mesh";
import blocking from "./blocking.json";

type V3 = [number, number, number];
const DATA = blocking as any;
const FPS = DATA.fps;
const FRAMES = DATA.frames;
const SHOTS = DATA.shots as { name: string; from: number; dur: number; lens: number }[];

function lensFov(mm: number) {
  return (2 * Math.atan(12 / mm) * 180) / Math.PI;
}

function Sky({ cam, target, lens }: { cam: V3; target: V3; lens: number }) {
  const f: V3 = [target[0] - cam[0], target[1] - cam[1], target[2] - cam[2]];
  const n = Math.hypot(...f);
  const fw: V3 = [f[0] / n, f[1] / n, f[2] / n];
  const D = 700;
  const halfH = Math.tan((lensFov(lens) * Math.PI) / 360) * D;
  const halfW = (halfH * 9) / 16;
  const at: V3 = [cam[0] + fw[0] * D, cam[1] + fw[1] * D, cam[2] + fw[2] * D];
  return (
    <Mesh3d name="sky" shadow={false}
      transform={Transform.fromXyz(...at).lookingAt(cam)}>
      <Cuboid half_size={[halfW, Math.abs(halfH), 0.02]} />
      <SkyMaterial />
    </Mesh3d>
  );
}

function Lights() {
  return (
    <>
      <AmbientLight color="#C4CBD2" brightness={3400} />
      <DirectionalLight color="#F6F6F2" illuminance={8600}
        transform={Transform.fromXyz(-14, 34, -30).lookingAt([-2, 0, -86])}
        shadow_maps_enabled />
      <Shadows distance={80} firstCascade={8} mapSize={4096} filter="hardware" />
    </>
  );
}

const SET_MATERIALS = [
  "asphalt", "kerb", "pavement", "roadline", "dirt", "stucco_lit", "stucco_warm",
  "stucco_pink", "stucco_green", "brick", "clapboard", "corrugated", "awning", "metal",
  "bark", "car_paint", "window_upper", "window_shop", "door", "signband",
];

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
    </>
  );
}

// the car's glass (car/interior.py puts it on `carglass`): nearly clear so the men read through
// it, a dark green-grey tint (a light tint washed the cabin to milk), a little gloss (target:
// windshield_scene.jpg).  alpha_mode="Blend" with the alpha IN base_color - the film's old
// {{ Blend: 0.45 }} was not an alpha at all, which is why the glass always rendered opaque.
export const GLASS_ALPHA = 0.22;
function Glass() {
  return (
    <StandardMaterial material="carglass" base_color={Srgba.hex("#3E4C4A").with_alpha(GLASS_ALPHA)} alpha_mode="Blend"
      perceptual_roughness={0.18} metallic={0} reflectance={0.15} />
  );
}

// the wedge coupe: body (aperture cut) + the passenger door leaf, whose glb origin IS the hinge
// (car/cut_west_door.py), swung about +Y by blocking.json's per-frame door angle.
function CarBody({ door }: { door: number }) {
  const h = DATA.car_box.door.hinge as V3;
  return (
    <>
      <Model name="car" src={staticFile("car.glb")}>
        <Glass />
      </Model>
      <Entity transform={Transform.fromXyz(...h)
        .withRotation(Quat.fromEuler("XYZ", 0, (door * Math.PI) / 180, 0))}>
        <Model name="car_door_w" src={staticFile("car_door_w.glb")} allowOverlap>
          <Glass />
        </Model>
      </Entity>
    </>
  );
}

function CarAt({ f }: { f: number }) {
  const c = DATA.car[f];
  return (
    <Entity transform={Transform.fromXyz(c[0], c[1], c[2])
      .withRotation(Quat.fromEuler("XYZ", 0, c[3], 0))}>
      <CarBody door={DATA.door[f]} />
    </Entity>
  );
}

function Driver({ f }: { f: number }) {
  // seated on the road-side (LHD) seat, blocking.json's per-frame position on the car's floor
  return (
    <Model name="driver" src={staticFile("cast/driver_Drive0.glb")}
      position={DATA.driver_pos[f] as V3} rotation={[0, DATA.car[f][3], 0]} />
  );
}

function Crowd({ f }: { f: number }) {
  const cast = DATA.cast as Record<string, { glb: string }>;
  return (
    <>
      {Object.keys(cast).map((name) => {
        const p = DATA.crowd[name][f];
        return (
          <Model key={name} name={name}
            src={staticFile(`cast/${cast[name].glb}_${p.pose}.glb`)}
            position={p.pos as V3} rotation={[0, p.yaw, 0]} />
        );
      })}
    </>
  );
}

function Scene({ f, shotIdx }: { f: number; shotIdx: number }) {
  const k = DATA.cam[f];
  const lens: number = k.lens ?? SHOTS[shotIdx].lens;
  const m = DATA.man[f];
  if (SHOTS[shotIdx].name === "black") return <AbsoluteFill style={{ background: "#000000" }} />;
  return (
    <AbsoluteFill style={{ background: "#B4BBC1" }}>
      <Camera3d transform={Transform.fromXyz(...(k.cam as V3)).lookingAt(k.target)}
        projection={{ Perspective: { fov: (lensFov(lens) * Math.PI) / 180 } }} />
      <ToneMapping mode="none" />
      <Sky cam={k.cam} target={k.target} lens={lens} />
      <Lights />
      <Street />
      {k.car_visible && <CarAt f={f} />}
      {k.man_visible && (
        <Model name="man" src={staticFile(`cast/carl_${m.pose}.glb`)}
          position={m.pos as V3} rotation={[0, m.yaw, 0]} />
      )}
      {DATA.driver[f] && <Driver f={f} />}
      <Crowd f={f} />
    </AbsoluteFill>
  );
}

function Shot({ idx }: { idx: number }) {
  const local = useCurrentFrame();
  const f = SHOTS[idx].from + local;
  return <Scene f={f} shotIdx={idx} />;
}

function Film() {
  return (
    <AbsoluteFill>
      {SHOTS.map((s, i) => (
        <Sequence key={s.name} from={s.from} durationInFrames={s.dur} layout="none">
          <Shot idx={i} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
}

registerRoot(() => (
  <Composition id="corner" component={Film} width={540} height={960} fps={FPS}
    durationInFrames={FRAMES} />
));
