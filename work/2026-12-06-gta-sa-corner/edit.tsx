// edit.tsx - "The Corner", the overcast reconstruction.  30.000 s, 720x1280, silent, three
// shots (330 / 330 / 240) cut hard at frames 330 and 660.
//
// All blocking is solved once in kit/blocking.py and read here from ./blocking.json: every
// frame's camera, the hero car's path, the walker's path and the background cast.  gate.py
// projects the same data to measure the delivered frames, so the render and its measurement
// cannot disagree about where anything is.
//
// Engine frames are 540x960; build.sh upscales with lanczos to 720x1280 and lays one 5 %
// neutral-warm grade on top.  No DOF, bloom, grain, motion blur, captions, HUD or audio.
import {
  AbsoluteFill, Composition, Sequence, registerRoot, staticFile, useCurrentFrame,
} from "raea";
import { Entity, Model, Shadows, ToneMapping } from "raea/3d";
import { Card, SkyMaterial, Surface } from "./src/textures";
import { StandardMaterial } from "raea/pbr";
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

/** The overcast lid: one card spanning the frame, far behind the street.  A card, not a
 *  sphere, because the image's horizon row is a frame row and this sky has no sun to place. */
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
      {/* overcast: a bright neutral dome and a weak, cool key that still throws a hard
          shadow (the owner deferred the shadow question, so the hard shadow stays) */}
      <AmbientLight color="#C4CBD2" brightness={3400} />
      <DirectionalLight color="#F6F6F2" illuminance={8600}
        transform={Transform.fromXyz(-14, 34, -30).lookingAt([-2, 0, -86])}
        shadow_maps_enabled />
      <Shadows distance={80} firstCascade={8} mapSize={4096} filter="hardware" />
    </>
  );
}

/** The street: one Model per material group, each mesh carrying its material's name. */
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
      {/* foliage as painted cards: unlit, alpha-cut, no shadow-map speckle */}
      <Model src={staticFile("cards.glb")} receiveShadow={false} shadow={false} flat>
        <Card name="palm_frond" material="palm_frond" />
        <Card name="shrub" material="shrub" />
        <Card name="grass" material="grass" />
      </Model>
    </>
  );
}

function CarBody() {
  return (
    <>
      <Model name="car" src={staticFile("car.glb")}>
        <Surface name="car_paint" material="car_paint" />
        <Surface name="metal" material="metal_trim" />
        <Surface name="metal" material="metal_hubcap" />
        <Surface name="kerb" material="metal_tyre" tint="#4A4744" />
        <StandardMaterial material="carglass" base_color="#8CA0B0"
          alpha_mode={{ Blend: 0.45 }} perceptual_roughness={1} metallic={0} reflectance={0} />
        <StandardMaterial material="taillight" base_color="#5A1512" perceptual_roughness={1}
          metallic={0} />
      </Model>
    </>
  );
}

function CarAt({ f }: { f: number }) {
  const c = DATA.car[f];
  return (
    <Entity transform={Transform.fromXyz(c[0], c[1], c[2])
      .withRotation(Quat.fromEuler("XYZ", 0, c[3], 0))}>
      <CarBody />
    </Entity>
  );
}

/** The driver: one cast glb, seated, placed from the same blocking table as the car. */
function Driver({ f, yaw }: { f: number; yaw: number }) {
  const c = DATA.car[f];
  return (
    <Model name="driver" src={staticFile("cast/driver.glb")} animation="Drive"
      position={[c[0] + 0.34, -0.10, c[2] + 0.16]}
      rotation={[0, yaw + Math.PI, 0]} />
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
  const shot = SHOTS[shotIdx];
  const m = DATA.man[f];
  return (
    <AbsoluteFill style={{ background: "#B4BBC1" }}>
      <Camera3d transform={Transform.fromXyz(...(k.cam as V3)).lookingAt(k.target)}
        projection={{ Perspective: { fov: (lensFov(shot.lens) * Math.PI) / 180 } }} />
      <ToneMapping mode="none" />
      <Sky cam={k.cam} target={k.target} lens={shot.lens} />
      <Lights />
      <Street />
      {k.car_visible && <CarAt f={f} />}
      {k.man_visible && (
        <Model name="man" src={staticFile(`cast/carl_${m.pose}.glb`)}
          position={m.pos as V3} rotation={[0, m.yaw, 0]} />
      )}
      {(shotIdx === 2 || DATA.driver[f]) && <Driver f={f} yaw={DATA.car[f][3]} />}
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
