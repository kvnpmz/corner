// All the geometry, light and colour of the film. Deterministic: no random, no frame-dependent scale, no textures.
// The bunker is cuboids from src/bunker.ts; the world around it is a scarred plain, a conifer treeline, a low ridge,
// rubble, a track and sandbags. Colours are kept far apart so ground, sky, concrete, soldier, rifle and flash never
// merge: the ground is warm ochre, the concrete cool blue-grey, the soldier olive, the rifle near-black, the slot's
// light the brightest thing outside the flash.

import { staticFile } from "raea";
import { Model, Refinish, Text3D } from "raea/3d";
import { Cone, Cuboid, Cylinder, Mesh3d, Sphere } from "raea/mesh";
import { StandardMaterial } from "raea/pbr";
import { Srgba } from "raea/color";
import { AmbientLight, DirectionalLight, PointLight, Shadows } from "raea/light";
import { Quat, Transform } from "raea/transform";
import { BUNKER_BOXES, type BoxSpec, type Vec3 } from "./bunker.ts";
import {
  ACTOR_POS,
  ACTOR_YAW,
  RIG_SCALE,
  SOLDIER_NODES,
  rifleTransform,
  muzzlePoint,
} from "./pose.ts";

export const SKY = "#A9BFD0";
export const C_GROUND = "#7A5735";
export const C_DIRT = "#5E4126";
export const C_GRASS = "#6B6C3C";
export const C_TREE = "#243120";
export const C_TREE_LIGHT = "#33452A";
export const C_RIDGE = "#7C898F";
export const C_RUBBLE = "#8A6A46";
export const C_SAND = "#9A8A5F";
export const C_SOLDIER = "#6F7D48";
export const C_RIFLE = "#0E1114";
export const C_FLASH = "#FFC05A";

function Solid({
  name,
  center,
  half,
  color,
  roughness = 0.95,
  metallic = 0,
  rotation,
}: {
  name: string;
  center: Vec3;
  half: Vec3;
  color: string;
  roughness?: number;
  metallic?: number;
  rotation?: Vec3;
}) {
  const t = rotation
    ? Transform.fromXyz(...center).withRotation(Quat.fromEuler("XYZ", rotation[0], rotation[1], rotation[2]))
    : Transform.fromXyz(...center);
  return (
    <Mesh3d name={name} transform={t}>
      <Cuboid half_size={half} />
      <StandardMaterial base_color={color} perceptual_roughness={roughness} metallic={metallic} reflectance={0.18} />
    </Mesh3d>
  );
}

function BunkerBox({ spec }: { spec: BoxSpec }) {
  return (
    <Solid
      name={spec.name}
      center={spec.center}
      half={spec.half}
      color={spec.color}
      roughness={spec.roughness ?? 0.95}
      rotation={spec.rotation}
    />
  );
}

export function Bunker() {
  return (
    <>
      {BUNKER_BOXES.map((b) => (
        <BunkerBox key={b.name} spec={b} />
      ))}
    </>
  );
}

// A tiny deterministic hash, the same on every frame: it only lays out ground, trees and rubble once.
function hash(i: number): number {
  const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
}

const SCAR_TONES = ["#6D4B2C", "#835E38", "#5C4128", "#8B6640", "#6A4A2D"];

export function Landscape() {
  // shallow scars across the plain: plates 1-3 cm proud, each its own tone, so the ground is never one flat field
  const scars = Array.from({ length: 54 }, (_, i) => {
    const col = i % 9;
    const row = Math.floor(i / 9);
    const a = hash(i + 3);
    const b = hash(i + 37);
    const c = hash(i + 71);
    return {
      name: `scar-${i}`,
      center: [-16 + col * 4.0 + (a - 0.5) * 2.4, -0.048 + b * 0.012, -3.0 - row * 3.6 - c * 1.8] as Vec3,
      half: [0.8 + a * 1.2, 0.012 + b * 0.006, 0.7 + c * 1.0] as Vec3,
      tone: SCAR_TONES[i % SCAR_TONES.length],
      yaw: (a - 0.5) * 0.5,
    };
  });
  // tufts of dry grass, small and dense near the wall, thinning out
  const tufts = Array.from({ length: 90 }, (_, i) => {
    const a = hash(i + 211);
    const b = hash(i + 233);
    const c = hash(i + 257);
    const near = i < 40;
    return {
      name: `tuft-${i}`,
      center: [
        near ? -7.0 + (i % 20) * 0.72 + (a - 0.5) * 0.5 : -14 + (i % 18) * 1.6 + (a - 0.5) * 1.1,
        -0.055 + (0.09 + b * 0.11),
        near ? -1.6 - Math.floor(i / 20) * 1.3 - b * 0.9 : -6.5 - Math.floor(i / 18) * 3.2 - c * 2.4,
      ] as Vec3,
      half: [0.028 + a * 0.018, 0.10 + b * 0.10, 0.028 + c * 0.018] as Vec3,
    };
  });
  const rocks = Array.from({ length: 22 }, (_, i) => {
    const a = hash(i + 401);
    const b = hash(i + 421);
    const c = hash(i + 443);
    return {
      name: `rock-${i}`,
      center: [
        i < 8 ? 2.9 + a * 4.4 : -9.0 + a * 12.0,
        0.03 + b * 0.06,
        i < 8 ? -2.2 - b * 3.6 : -5.0 - c * 8.0,
      ] as Vec3,
      half: [0.10 + a * 0.18, 0.05 + b * 0.10, 0.09 + c * 0.15] as Vec3,
      yaw: a * Math.PI,
    };
  });
  // rubble heaped at the bunker's left corner and a sandbag wall to the right of frame
  const rubble = Array.from({ length: 8 }, (_, i) => {
    const a = hash(i + 1);
    const b = hash(i + 21);
    const c = hash(i + 41);
    const col = i % 4;
    const row = Math.floor(i / 4);
    return {
      name: `rubble-${i}`,
      center: [-3.7 + col * 0.62 + (a - 0.5) * 0.10, 0.06 + row * 0.17, -1.1 - row * 0.34 - c * 0.12] as Vec3,
      half: [0.22 + a * 0.06, 0.065 + b * 0.02, 0.16 + c * 0.04] as Vec3,
      yaw: (a - 0.5) * 0.5,
    };
  });
  const bags = Array.from({ length: 15 }, (_, i) => {
    const a = hash(i + 71);
    const b = hash(i + 91);
    const row = Math.floor(i / 5);
    return {
      name: `sandbag-${i}`,
      center: [4.3 + (i % 5) * 0.62 + a * 0.05, 0.015 + row * 0.19, -4.6 - b * 0.22] as Vec3,
      half: [0.30, 0.095, 0.22] as Vec3,
      yaw: (a - 0.5) * 0.34,
    };
  });
  // conifers: cones of two tones, three rows deep, so the treeline is ragged rather than a row of boxes
  const trees = Array.from({ length: 96 }, (_, i) => {
    const row = i % 3;
    const col = Math.floor(i / 3);
    const a = hash(i + 131);
    const b = hash(i + 151);
    const height = (5.8 + a * 4.6) * (1 + row * 0.28);
    return {
      name: `tree-${i}`,
      x: -78 + col * 5.4 + (a - 0.5) * 2.2 + row * 2.0,
      z: 46 + row * 9 + b * 6.0,
      height,
      radius: 1.35 + b * 0.95,
      tone: a > 0.5 ? C_TREE_LIGHT : C_TREE,
    };
  });

  return (
    <>
      {/* the plain: four slabs, so the ground stops at the bunker's outer walls and never floors the sunken room */}
      <Solid name="ground-front" center={[0, -0.31, -58]} half={[120, 0.25, 58]} color={C_GROUND} roughness={1} />
      <Solid name="ground-back" center={[0, -0.31, 62]} half={[120, 0.25, 50]} color={C_GROUND} roughness={1} />
      <Solid name="ground-left" center={[-61.5, -0.31, 6]} half={[59.2, 0.25, 6]} color={C_GROUND} roughness={1} />
      <Solid name="ground-right" center={[61.5, -0.31, 6]} half={[59.2, 0.25, 6]} color={C_GROUND} roughness={1} />

      {/* the churned apron along the firing wall, and the track the supply came in on */}
      <Solid name="apron" center={[0.2, -0.052, -1.5]} half={[4.6, 0.008, 1.5]} color="#6A4829" roughness={1} />
      <Solid name="rut-a" center={[1.55, -0.040, -8.0]} half={[0.16, 0.006, 8.0]} color={C_DIRT} roughness={1} />
      <Solid name="rut-b" center={[2.35, -0.040, -8.0]} half={[0.16, 0.006, 8.0]} color={C_DIRT} roughness={1} />

      {scars.map((s) => (
        <Solid
          key={s.name}
          name={s.name}
          center={s.center}
          half={s.half}
          color={s.tone}
          roughness={1}
          rotation={[0, s.yaw, 0]}
        />
      ))}
      {tufts.map((t) => (
        <Solid key={t.name} name={t.name} center={t.center} half={t.half} color={C_GRASS} roughness={1} />
      ))}
      {rocks.map((r) => (
        <Solid
          key={r.name}
          name={r.name}
          center={r.center}
          half={r.half}
          color="#6B665C"
          roughness={1}
          rotation={[0, r.yaw, 0]}
        />
      ))}
      {rubble.map((r) => (
        <Solid
          key={r.name}
          name={r.name}
          center={r.center}
          half={r.half}
          color={C_RUBBLE}
          roughness={1}
          rotation={[0, r.yaw, 0]}
        />
      ))}
      {bags.map((b) => (
        <Solid
          key={b.name}
          name={b.name}
          center={b.center}
          half={b.half}
          color={C_SAND}
          roughness={1}
          rotation={[0, b.yaw, 0]}
        />
      ))}

      {/* the ridge behind the treeline: long broken slabs of haze-grey rock */}
      <Solid name="ridge-a" center={[-46, 3.2, 132]} half={[54, 4.4, 18]} color={C_RIDGE} roughness={1} />
      <Solid name="ridge-b" center={[34, 2.2, 126]} half={[56, 3.2, 16]} color="#74838A" roughness={1} />
      <Solid name="ridge-c" center={[108, 4.0, 140]} half={[44, 5.6, 20]} color="#7F8C92" roughness={1} />

      {trees.map((t) => (
        <Mesh3d key={t.name} name={t.name} transform={Transform.fromXyz(t.x, t.height * 0.5 + 0.55, t.z)}>
          <Cone radius={t.radius} height={t.height} />
          <StandardMaterial base_color={t.tone} perceptual_roughness={1} />
        </Mesh3d>
      ))}
      {trees.map((t) => (
        <Mesh3d
          key={`${t.name}-trunk`}
          name={`${t.name}-trunk`}
          transform={Transform.fromXyz(t.x, 0.49, t.z)}
        >
          <Cylinder radius={0.17} height={1.1} />
          <StandardMaterial base_color="#3A3126" perceptual_roughness={1} />
        </Mesh3d>
      ))}

      {/* one haze plane, low and thin, that never crosses the bunker or the soldier */}
      <Mesh3d name="haze" transform={Transform.fromXyz(0, 5.6, 70)}>
        <Cuboid half_size={[90, 2.6, 0.12]} />
        <StandardMaterial
          base_color={Srgba.hex("#DCE7EF").with_alpha(0.16)}
          alpha_mode="Blend"
          unlit
          fog_enabled={false}
        />
      </Mesh3d>
    </>
  );
}

export function Lighting({ flash, muzzle }: { flash: number; muzzle: Vec3 }) {
  return (
    <>
      <AmbientLight color="#B7CAD9" brightness={38} />
      <DirectionalLight
        transform={Transform.fromXyz(-9.0, 12.5, -13.0).lookingAt([0, 1.0, 2.0])}
        illuminance={12500}
        color="#FFF1DE"
        shadow_maps_enabled
      />
      {/* a cool bounce from the opposite side so the shaded face of the wall still reads */}
      <DirectionalLight
        transform={Transform.fromXyz(11.0, 6.0, -6.0).lookingAt([0, 1.4, 4.0])}
        illuminance={2400}
        color="#C9D9E8"
      />
      <Shadows distance={52} firstCascade={18} cascades={2} mapSize={2048} />

      {/* inside: a warm bulb at the firing position, a cooler one deeper in */}
      <PointLight
        transform={Transform.fromXyz(0.62, 2.32, 2.45)}
        color="#FFE0BD"
        intensity={210000}
        range={9}
      />
      <PointLight
        transform={Transform.fromXyz(-0.70, 2.32, 6.80)}
        color="#CFE0EE"
        intensity={130000}
        range={10}
      />
      {/* daylight through the entrance, and the spill that lifts the interior face */}
      <PointLight
        transform={Transform.fromXyz(3.60, 1.80, 4.45)}
        color="#EDF2F8"
        intensity={150000}
        range={11}
      />
      {/* the sunlit plain seen through the slit: spill on the embrasure and the soldier's shoulder */}
      <PointLight
        transform={Transform.fromXyz(-0.30, 1.14, 0.66)}
        color="#FFE9C8"
        intensity={26000}
        range={2.2}
      />
      {/* a neutral kicker behind the soldier, so his silhouette separates from the dark wall */}
      <PointLight
        transform={Transform.fromXyz(0.95, 1.95, 3.30)}
        color="#DCE6F0"
        intensity={170000}
        range={7}
      />
      {flash > 0.01 && (
        <PointLight
          transform={Transform.fromXyz(muzzle[0], muzzle[1], muzzle[2])}
          color={C_FLASH}
          intensity={260000 * flash}
          range={3.5}
        />
      )}
    </>
  );
}

export function Soldier({ offset }: { offset: Vec3 }) {
  return (
    <Refinish materials={[{ color: C_SOLDIER, roughness: 0.88, metalness: 0.02 }]}>
      <Model
        name="soldier"
        src={staticFile("blue-soldier.glb")}
        position={[ACTOR_POS[0] + offset[0], ACTOR_POS[1] + offset[1], ACTOR_POS[2] + offset[2]]}
        rotation={[0, ACTOR_YAW, 0]}
        scale={RIG_SCALE}
        nodes={SOLDIER_NODES}
        hide={["attach-righthand", "attach-righthand-mesh"]}
        castShadow
        receiveShadow
      />
    </Refinish>
  );
}

/** The rifle is one dark finish from stock to muzzle: no wood, no tan furniture anywhere on it. */
export function Rifle({ offset }: { offset: Vec3 }) {
  const t = rifleTransform(offset);
  return (
    <Refinish materials={[{ color: C_RIFLE, roughness: 0.90, metalness: 0.0 }]}>
      <Model
        name="rifle"
        src={staticFile("rifle.glb")}
        position={t.position}
        rotation={t.rotation}
        castShadow
        receiveShadow
      />
    </Refinish>
  );
}

/** The flash starts exactly at the barrel tip (muzzlePoint), with the flame cone on the bore's axis. */
export function MuzzleFlash({ offset, flash }: { offset: Vec3; flash: number }) {
  if (flash <= 0.02) return null;
  const p = muzzlePoint(offset);
  return (
    <>
      <Mesh3d name="muzzle-flash" transform={Transform.fromXyz(p[0], p[1], p[2])}>
        <Sphere radius={0.16 + 0.22 * flash} />
        <StandardMaterial base_color={C_FLASH} emissive={C_FLASH} unlit fog_enabled={false} />
      </Mesh3d>
      <Mesh3d
        name="muzzle-flame"
        transform={Transform.fromXyz(p[0] - 0.11, p[1], p[2] - 0.22).withRotation(
          Quat.fromEuler("XYZ", -Math.PI / 2, 0, 0),
        )}
      >
        <Cone radius={0.07 + 0.05 * flash} height={0.26 + 0.34 * flash} />
        <StandardMaterial base_color="#FFE7A8" emissive="#FFC05A" unlit fog_enabled={false} />
      </Mesh3d>
    </>
  );
}

/** A stencilled unit number on the firing wall, cut from the concrete: in-world type, no page overlay. */
export function Stencil() {
  return (
    <Mesh3d
      name="stencil"
      transform={Transform.fromXyz(1.72, 2.42, -0.005).withRotation(Quat.fromEuler("XYZ", 0, Math.PI, 0))}
    >
      <Text3D size={0.15} depth={0.010} weight={800} read={false}>
        A-4
      </Text3D>
      <StandardMaterial base_color="#4A535E" perceptual_roughness={0.9} />
    </Mesh3d>
  );
}
