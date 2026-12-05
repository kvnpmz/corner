// Everything the frame is made of: the blue grid room, the pale ground, the dark perimeter and the L-shaped
// corner wall, the tan/sand cover, the two toy soldiers with their rifles, and the enemy's orange line of sight.
// Geometry comes from src/set.ts (which reads scene.json); the rig comes from src/pose.ts. Nothing here invents
// geometry per frame.

import { staticFile } from "raea";
import { Model, Refinish } from "raea/3d";
import { Cuboid, Cylinder, Mesh3d, Sphere } from "raea/mesh";
import { StandardMaterial } from "raea/pbr";
import { AmbientLight, DirectionalLight, Shadows } from "raea/light";
import { Transform } from "raea/transform";
import {
  C,
  GROUND,
  BACK_WALLS,
  WALLS,
  CRATES,
  crateLids,
  wallCaps,
  gridLines,
  type BoxSpec,
  type Vec3,
} from "./set.ts";
import { RIG_SCALE, quatFromTo, type ActorRig, type Quat as Q } from "./pose.ts";

export const SKY = C.sky;

function Solid({ spec, unlit = false }: { spec: BoxSpec; unlit?: boolean }) {
  return (
    <Mesh3d
      name={spec.name}
      transform={Transform.fromXyz(...spec.center)}
      floating={unlit}
      allowOverlap={spec.kind === "corner"}
    >
      <Cuboid half_size={spec.half} />
      <StandardMaterial base_color={spec.color} perceptual_roughness={spec.roughness ?? 0.95} unlit={unlit} reflectance={0.12} />
    </Mesh3d>
  );
}

/** The room: ground, blue grid walls, low dark walls, tan crates and sandbags. */
export function Set() {
  return (
    <>
      <Solid spec={GROUND} />
      {BACK_WALLS.map((g) => (
        <Solid key={g.name} spec={g} unlit />
      ))}
      {gridLines().map((g) => (
        <Solid key={g.name} spec={g} unlit />
      ))}
      {WALLS.map((w) => (
        <Solid key={w.name} spec={w} />
      ))}
      {wallCaps().map((g) => (
        <Solid key={g.name} spec={g} />
      ))}
      {CRATES.map((c) => (
        <Solid key={c.name} spec={c} />
      ))}
      {crateLids().map((l) => (
        <Solid key={l.name} spec={l} />
      ))}
    </>
  );
}

/** Hard warm sun with long shadows, cool sky fill — the same light in every film, whatever the set. */
export function Lighting() {
  return (
    <>
      <AmbientLight color="#DCE6F2" brightness={165} />
      <DirectionalLight
        transform={Transform.fromXyz(-9.0, 15.0, 8.0).lookingAt([1.0, 0.0, -2.0])}
        illuminance={11800}
        color="#FFF3E2"
        shadow_maps_enabled
      />
      <DirectionalLight transform={Transform.fromXyz(9.0, 7.0, 6.0).lookingAt([1.0, 0.8, -3.0])} illuminance={2600} color="#CBDDF2" />
      <Shadows distance={48} firstCascade={22} cascades={2} mapSize={2048} />
    </>
  );
}

export function Soldier({ rig, color, name }: { rig: ActorRig; color: string; name: string }) {
  return (
    <Refinish materials={[{ color, roughness: 0.86, metalness: 0.02 }]}>
      <Model
        name={name}
        src={staticFile("blue-soldier.glb")}
        position={rig.root}
        rotation={[0, rig.yaw, 0]}
        scale={RIG_SCALE}
        nodes={rig.nodes}
        hide={["attach-righthand", "attach-righthand-mesh"]}
        castShadow
        receiveShadow
      />
    </Refinish>
  );
}

export function Rifle({ rig, name }: { rig: ActorRig; name: string }) {
  return (
    <Refinish materials={[{ color: C.rifle, roughness: 0.78, metalness: 0.05 }]}>
      <Model
        name={name}
        src={staticFile("rifle.glb")}
        position={rig.rifle.position}
        rotation={rig.rifle.rotation}
        scale={1}
        floating
        castShadow
        receiveShadow
      />
    </Refinish>
  );
}

/** The line of sight: a thin orange rod from the enemy's muzzle to whatever stops it. */
export function Beam({ from, end }: { from: Vec3; end: Vec3 }) {
  const full: Vec3 = [end[0] - from[0], end[1] - from[1], end[2] - from[2]];
  const len = Math.hypot(full[0], full[1], full[2]);
  if (len < 0.02) return null;
  const dir: Vec3 = [full[0] / len, full[1] / len, full[2] / len];
  const mid: Vec3 = [from[0] + dir[0] * (len / 2), from[1] + dir[1] * (len / 2), from[2] + dir[2] * (len / 2)];
  const q: Q = quatFromTo([0, 1, 0] as Vec3, dir);
  return (
    <Mesh3d name="beam" transform={Transform.fromXyz(...mid).withRotation(q)} shadow={false} floating>
      <Cylinder radius={0.028} half_height={len / 2} />
      <StandardMaterial base_color={C.beam} emissive={C.beam} unlit fog_enabled={false} />
    </Mesh3d>
  );
}

/** The one round, if a film fires one: a bead of flame at the exact bore tip. */
export function MuzzleFlash({ rig, flash }: { rig: ActorRig; flash: number }) {
  if (flash <= 0.03) return null;
  return (
    <Mesh3d name="muzzle-flash" transform={Transform.fromXyz(...rig.muzzle)}>
      <Sphere radius={0.05 + 0.08 * flash} />
      <StandardMaterial base_color={C.flash} emissive={C.flash} unlit fog_enabled={false} />
    </Mesh3d>
  );
}
