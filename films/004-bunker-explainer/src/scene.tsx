// All the geometry, light and colour of the film. Deterministic: no random, no frame-dependent scale, no textures.
// The bunker is cuboids from src/bunker.ts; the world around it is a plain, a ridge, a treeline, rubble, sandbags
// and one haze plane. Colours are kept far apart so ground, sky, concrete, soldier, rifle and flash never merge.

import { staticFile } from "raea";
import { Model, Refinish, Text3D } from "raea/3d";
import { Cuboid, Mesh3d, Sphere } from "raea/mesh";
import { StandardMaterial } from "raea/pbr";
import { Srgba } from "raea/color";
import { AmbientLight, DirectionalLight, PointLight, Shadows } from "raea/light";
import { Quat, Transform } from "raea/transform";
import { BUNKER_BOXES, type BoxSpec, type Vec3 } from "./bunker.ts";
import {
  ACTOR_POS,
  ACTOR_YAW,
  MUZZLE_AT_REST,
  RIG_SCALE,
  RIFLE_YAW,
  SOLDIER_NODES,
  rifleTransform,
} from "./pose.ts";

export const SKY = "#9FB6C9";
export const C_GROUND = "#7C5733";
export const C_RIDGE = "#5E5749";
export const C_TREE = "#3A4A2C";
export const C_TREE_TOP = "#465838";
export const C_HILL = "#6E7C86";
export const C_RUBBLE = "#8B6A45";
export const C_SAND = "#94855C";
export const C_SOLDIER = "#6A7745";
export const C_RIFLE = "#2A2F36";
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
  rotation?: [number, number, number];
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

// A tiny deterministic hash, the same on every frame: it only lays rubble and trees out once.
function hash(i: number): number {
  const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
}

export function Landscape() {
  const rubble = Array.from({ length: 24 }, (_, i) => {
    const a = hash(i + 1);
    const b = hash(i + 21);
    const c = hash(i + 41);
    const near = i % 3 === 0;
    return {
      name: `rubble-${i}`,
      center: [near ? -2.0 - a * 2.6 : 2.7 + a * 3.6, 0.035 + b * 0.035, (i > 15 ? -6.2 - c * 3.0 : -0.5 - c * 3.6)] as Vec3,
      half: [0.16 + a * 0.30, 0.035 + b * 0.055, 0.14 + c * 0.26] as Vec3,
      yaw: a * Math.PI,
    };
  });
  const bags = Array.from({ length: 14 }, (_, i) => {
    const a = hash(i + 71);
    const b = hash(i + 91);
    const row = Math.floor(i / 5);
    return {
      name: `sandbag-${i}`,
      center: [-4.6 + (i % 5) * 0.62 + a * 0.06, 0.105 + row * 0.20, -5.4 - b * 0.30] as Vec3,
      half: [0.30, 0.10, 0.22] as Vec3,
      yaw: (a - 0.5) * 0.6,
    };
  });
  const trees = Array.from({ length: 30 }, (_, i) => {
    const row = i % 2;
    const col = Math.floor(i / 2);
    const a = hash(i + 131);
    const b = hash(i + 151);
    const height = 7.0 + a * 4.5 + row * 1.0;
    return {
      name: `tree-${i}`,
      x: -60 + col * 8.6 + (a - 0.5) * 1.8 + row * 4.0,
      z: 34 + row * 7 + b * 2.5,
      height,
      trunk: 0.30 + b * 0.12,
      canopy: 2.0 + b * 1.3,
      tone: a > 0.55 ? C_TREE_TOP : C_TREE,
    };
  });

  return (
    <>
      {/* the plain: warm ochre, the one hue nothing else in the film uses. Four slabs, not one, so the ground
          stops at the bunker's outer walls and does not floor the sunken firing room. */}
      <Solid name="ground-front" center={[0, -0.30, -55]} half={[110, 0.30, 55]} color={C_GROUND} roughness={1} />
      <Solid name="ground-back" center={[0, -0.30, 61]} half={[110, 0.30, 49]} color={C_GROUND} roughness={1} />
      <Solid name="ground-left" center={[-56.15, -0.30, 6]} half={[53.85, 0.30, 6]} color={C_GROUND} roughness={1} />
      <Solid name="ground-right" center={[56.15, -0.30, 6]} half={[53.85, 0.30, 6]} color={C_GROUND} roughness={1} />

      {/* the apron of churned earth in front of the firing wall */}
      <Solid name="apron" center={[0.6, -0.004, -1.6]} half={[4.2, 0.006, 1.9]} color="#6B4728" roughness={1} />
      <Solid name="apron-2" center={[3.4, -0.004, -4.2]} half={[2.6, 0.006, 1.6]} color="#6B4728" roughness={1} />
      {/* bare earth between the camera and the wall, so the foreground is not one flat field */}
      <Solid name="patch-a" center={[-1.2, -0.004, -6.4]} half={[3.4, 0.006, 2.2]} color="#714A29" roughness={1} />
      <Solid name="patch-b" center={[3.8, -0.004, -8.6]} half={[2.8, 0.006, 2.0]} color="#6E4828" roughness={1} />
      <Solid name="patch-c" center={[-5.4, -0.004, -3.4]} half={[2.4, 0.006, 1.8]} color="#734B2A" roughness={1} />

      {/* the horizon: three low hazy hills far enough that the fog dissolves their edges */}
      <Solid name="hill-a" center={[-62, 2.2, 168]} half={[70, 4.0, 26]} color={C_HILL} roughness={1} />
      <Solid name="hill-b" center={[14, 1.4, 160]} half={[78, 3.0, 22]} color={C_HILL} roughness={1} />
      <Solid name="hill-c" center={[86, 2.6, 172]} half={[58, 5.0, 28]} color={C_HILL} roughness={1} />

      {/* a treeline between the plain and the ridge: a trunk, and a crown wide enough that the crowns close up */}
      {trees.map((t) => (
        <Solid
          key={t.name}
          name={t.name}
          center={[t.x, t.height * 0.17, t.z]}
          half={[t.trunk, t.height * 0.17, t.trunk]}
          color="#3A3126"
          roughness={1}
        />
      ))}
      {trees.map((t) => (
        <Solid
          key={`${t.name}-crown`}
          name={`${t.name}-crown`}
          center={[t.x, t.height * 0.68, t.z]}
          half={[t.canopy, t.height * 0.32, t.canopy * 0.75]}
          color={t.tone}
          roughness={1}
        />
      ))}

      {/* rubble at the corner, sandbags at the other */}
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

      {/* one haze plane, low and thin, that never crosses the bunker or the soldier */}
      <Mesh3d name="haze" transform={Transform.fromXyz(0, 4.4, 44)}>
        <Cuboid half_size={[60, 2.0, 0.12]} />
        <StandardMaterial
          base_color={Srgba.hex("#DCE7EF").with_alpha(0.14)}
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
      <AmbientLight color="#B4C8D8" brightness={140} />
      <DirectionalLight
        transform={Transform.fromXyz(7.0, 13.0, -10.0).lookingAt([0, 0.9, 3.2])}
        illuminance={9000}
        color="#FFF0DC"
        shadow_maps_enabled
      />
      <Shadows distance={42} firstCascade={14} cascades={1} mapSize={2048} />

      {/* the bare bulb over the firing position, and a cooler one deeper in */}
      <PointLight
        transform={Transform.fromXyz(0.55, 2.30, 2.35)}
        color="#FFE4C4"
        intensity={150000}
        range={10}
      />
      <PointLight
        transform={Transform.fromXyz(-0.70, 2.30, 6.60)}
        color="#CFE0EE"
        intensity={110000}
        range={10}
      />
      {/* a work light deep in the room: the far wall is never a black hole when seen through the door */}
      <PointLight
        transform={Transform.fromXyz(0.30, 2.20, 7.80)}
        color="#C9D8E4"
        intensity={420000}
        range={16}
      />
      {/* a low cool lamp just inside the entrance: the door reveal is never a black hole */}
      <PointLight
        transform={Transform.fromXyz(0.95, 1.70, 4.30)}
        color="#CBDDEA"
        intensity={120000}
        range={7}
      />
      {/* daylight spilling in through the entrance */}
      <PointLight
        transform={Transform.fromXyz(3.30, 1.60, 4.40)}
        color="#EDF2F8"
        intensity={85000}
        range={9}
      />
      <PointLight
        transform={Transform.fromXyz(1.10, 2.10, 3.30)}
        color="#BFD4E4"
        intensity={70000}
        range={8}
      />
      {/* a soft neutral kicker behind the soldier, so his silhouette separates from the dark wall */}
      <PointLight
        transform={Transform.fromXyz(0.30, 1.95, 2.30)}
        color="#DCE6F0"
        intensity={240000}
        range={7}
      />
      {/* a cool fill from the camera side, so the last shot's inner wall is not a flat slab */}
      <PointLight
        transform={Transform.fromXyz(1.65, 2.05, 3.05)}
        color="#E6EDF4"
        intensity={520000}
        range={8}
      />
      {flash > 0.01 && (
        <PointLight
          transform={Transform.fromXyz(muzzle[0], muzzle[1], muzzle[2])}
          color={C_FLASH}
          intensity={260000 * flash}
          range={16}
        />
      )}
    </>
  );
}

export function Soldier({ offset }: { offset: Vec3 }) {
  return (
    <Refinish materials={[{ color: C_SOLDIER, roughness: 0.86, metalness: 0.04 }]}>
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

export function Rifle({ offset }: { offset: Vec3 }) {
  const t = rifleTransform(offset);
  return (
    <Refinish materials={[{ color: C_RIFLE, roughness: 0.45, metalness: 0.70 }]}>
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

export function MuzzleFlash({ offset, flash }: { offset: Vec3; flash: number }) {
  if (flash <= 0.02) return null;
  const p: Vec3 = [MUZZLE_AT_REST[0] + offset[0], MUZZLE_AT_REST[1] + offset[1], MUZZLE_AT_REST[2] + offset[2]];
  return (
    <>
      <Mesh3d name="muzzle-flash" transform={Transform.fromXyz(p[0], p[1], p[2])}>
        <Sphere radius={0.045 + 0.075 * flash} />
        <StandardMaterial base_color={C_FLASH} emissive={C_FLASH} unlit fog_enabled={false} />
      </Mesh3d>
      <Mesh3d name="muzzle-flash-core" transform={Transform.fromXyz(p[0] - 0.03, p[1], p[2] - 0.16)}>
        <Cuboid half_size={[0.035, 0.035, 0.13]} />
        <StandardMaterial base_color="#FFF0C8" emissive="#FFF0C8" unlit fog_enabled={false} />
      </Mesh3d>
    </>
  );
}

/** A stencilled unit number on the firing wall, cut from the concrete: in-world type, no page overlay. */
export function Stencil() {
  return (
    <Mesh3d
      name="stencil"
      transform={Transform.fromXyz(1.80, 2.30, -0.005).withRotation(Quat.fromEuler("XYZ", 0, Math.PI, 0))}
    >
      <Text3D size={0.16} depth={0.010} weight={800} read={false}>
        A-4
      </Text3D>
      <StandardMaterial base_color="#4A535E" perceptual_roughness={0.9} />
    </Mesh3d>
  );
}
