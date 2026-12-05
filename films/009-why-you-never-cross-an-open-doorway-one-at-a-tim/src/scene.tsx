// Everything the frame is made of: the open arena (pale ground, blue grid backdrop, low dark walls, tan crates), the
// two toy soldiers with their rifles, the orange line of sight, the muzzle flash and the bright daylight. All of it
// is data from src/arena.ts, src/pose.ts and src/shots.ts; nothing here changes scale or invents geometry per frame.

import { staticFile } from "raea";
import { Model, Refinish } from "raea/3d";
import { Cuboid, Cylinder, Mesh3d, Sphere } from "raea/mesh";
import { StandardMaterial } from "raea/pbr";
import { AmbientLight, DirectionalLight, Shadows } from "raea/light";
import { Transform } from "raea/transform";
import {
  C,
  CRATES,
  BACK_WALLS,
  GROUND,
  WALLS,
  crateLids,
  gridLines,
  type BoxSpec,
  type Vec3,
} from "./arena.ts";
import { RIG_SCALE, quatFromTo, type ActorRig, type Quat as Q } from "./pose.ts";
import type { BeamState } from "./shots.ts";

export const SKY = "#C9DCF2";

function Solid({ spec, unlit = false }: { spec: BoxSpec; unlit?: boolean }) {
  return (
    <Mesh3d name={spec.name} transform={Transform.fromXyz(...spec.center)} floating={unlit}>
      <Cuboid half_size={spec.half} />
      <StandardMaterial
        base_color={spec.color}
        perceptual_roughness={spec.roughness ?? 0.95}
        unlit={unlit}
        reflectance={0.12}
      />
    </Mesh3d>
  );
}

export function Arena() {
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
      {CRATES.map((c) => (
        <Solid key={c.name} spec={c} />
      ))}
      {crateLids().map((l) => (
        <Solid key={l.name} spec={l} />
      ))}
    </>
  );
}

export function Lighting() {
  return (
    <>
      <AmbientLight color="#DCE6F2" brightness={165} />
      <DirectionalLight
        transform={Transform.fromXyz(-8.0, 14.0, 9.0).lookingAt([0.4, 0.0, -0.6])}
        illuminance={11800}
        color="#FFF3E2"
        shadow_maps_enabled
      />
      <DirectionalLight
        transform={Transform.fromXyz(9.0, 7.0, 6.0).lookingAt([0.0, 0.8, -2.0])}
        illuminance={2600}
        color="#CBDDF2"
      />
      <Shadows distance={44} firstCascade={20} cascades={2} mapSize={2048} />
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

/** The line of sight: a thin orange rod from red's muzzle to whatever stops it, with a bead at its tip. */
export function Beam({ beam }: { beam: BeamState }) {
  const full: Vec3 = [beam.end[0] - beam.from[0], beam.end[1] - beam.from[1], beam.end[2] - beam.from[2]];
  const fullLen = Math.hypot(full[0], full[1], full[2]);
  if (fullLen < 0.02) return null;
  const dir: Vec3 = [full[0] / fullLen, full[1] / fullLen, full[2] / fullLen];
  const len = fullLen;
  const mid: Vec3 = [beam.from[0] + dir[0] * (len / 2), beam.from[1] + dir[1] * (len / 2), beam.from[2] + dir[2] * (len / 2)];
  const q: Q = quatFromTo([0, 1, 0] as Vec3, dir);
  return (
    <>
      <Mesh3d name="beam" transform={Transform.fromXyz(...mid).withRotation(q)} shadow={false}>
        <Cylinder radius={0.028} half_height={len / 2} />
        <StandardMaterial base_color={C.beam} emissive={C.beam} unlit fog_enabled={false} />
      </Mesh3d>
    </>
  );
}

/** The one round: a bead of flame at the exact bore tip, no bigger than the barrel is wide. */
export function MuzzleFlash({ rig, flash }: { rig: ActorRig; flash: number }) {
  if (flash <= 0.03) return null;
  return (
    <Mesh3d name="muzzle-flash" transform={Transform.fromXyz(...rig.muzzle)}>
      <Sphere radius={0.05 + 0.08 * flash} />
      <StandardMaterial base_color={C.flash} emissive={C.flash} unlit fog_enabled={false} />
    </Mesh3d>
  );
}

