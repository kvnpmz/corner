import { PointLight } from "raea/light";
import { Cone, Cuboid, Cylinder, Mesh3d, Sphere } from "raea/mesh";
import { StandardMaterial } from "raea/pbr";
import { Transform } from "raea/transform";
import { Character, Expression, ExprKey } from "./character";
import { Soldier } from "./soldier";
import { C } from "./theme";

export type Actor = {
  id: string;
  kind?: string;
  colour?: string;
  at?: [number, number, number] | [number, number];
  path?: [number, number, number][];
  t0?: number;
  t1?: number;
  scale?: number;
  exprs?: ExprKey[];
  pose?: string;
  yaw?: number;
};

const clamp01 = (x: number) => Math.max(0, Math.min(1, x));

export function actorPosition(a: Actor, now: number): [number, number, number] {
  const path = a.path || [];
  if (path.length >= 2) {
    const t0 = a.t0 ?? 0;
    const t1 = a.t1 ?? t0 + 1;
    const k = clamp01((now - t0) / Math.max(0.001, t1 - t0));
    const seg = k * (path.length - 1);
    const i = Math.min(path.length - 2, Math.floor(seg));
    const f = seg - i;
    const p = path[i];
    const q = path[i + 1];
    return [p[0] + (q[0] - p[0]) * f,
            p[1] + (q[1] - p[1]) * f,
            p[2] + (q[2] - p[2]) * f];
  }
  const at = a.at || [0, 0, 0];
  return at.length === 2 ? [at[0], 0, at[1]] : [at[0], at[1], at[2]];
}

function Person({ p, colour, s }: {
  p: [number, number, number]; colour: string; s: number;
}) {
  const skin = "#E8B98F";
  const dark = "#2C3440";
  return (
    <>
      <Mesh3d transform={Transform.fromXyz(p[0], p[1] + 1.30 * s, p[2])}>
        <Sphere radius={0.11 * s} />
        <StandardMaterial base_color={skin} perceptual_roughness={0.7} />
      </Mesh3d>
      <Mesh3d transform={Transform.fromXyz(p[0], p[1] + 0.87 * s, p[2])}>
        <Cuboid half_size={[0.18 * s, 0.28 * s, 0.11 * s]} />
        <StandardMaterial base_color={colour} perceptual_roughness={0.5} />
      </Mesh3d>
      {[-1, 1].map((side) => (
        <Mesh3d key={"arm" + side}
          transform={Transform.fromXyz(p[0] + side * 0.32 * s, p[1] + 0.87 * s,
                                       p[2] - side * 0.12 * s)}>
          <Cuboid half_size={[0.055 * s, 0.23 * s, 0.055 * s]} />
          <StandardMaterial base_color={colour} perceptual_roughness={0.55} />
        </Mesh3d>
      ))}
      {[-1, 1].map((side) => (
        <Mesh3d key={"leg" + side}
          transform={Transform.fromXyz(p[0] + side * 0.115 * s, p[1] + 0.29 * s,
                                       p[2] - side * 0.10 * s)}>
          <Cuboid half_size={[0.07 * s, 0.27 * s, 0.07 * s]} />
          <StandardMaterial base_color={dark} perceptual_roughness={0.65} />
        </Mesh3d>
      ))}
    </>
  );
}

function Flare({ p, colour, s }: {
  p: [number, number, number]; colour: string; s: number;
}) {
  return (
    <>
      <Mesh3d transform={Transform.fromXyz(p[0], p[1], p[2])}>
        <Cylinder radius={0.045 * s} half_height={0.42 * s} />
        <StandardMaterial base_color="#D8DEE5" perceptual_roughness={0.45} />
      </Mesh3d>
      <Mesh3d transform={Transform.fromXyz(p[0], p[1] + 0.54 * s, p[2])}>
        <Cone radius={0.13 * s} height={0.28 * s} />
        <StandardMaterial base_color={colour} emissive={colour}
                          emissive_intensity={1.4} perceptual_roughness={0.4} />
      </Mesh3d>
      <PointLight transform={Transform.fromXyz(p[0], p[1] + 0.54 * s, p[2])}
                  color={colour} intensity={2600} />
    </>
  );
}

function Orb({ p, colour, s }: {
  p: [number, number, number]; colour: string; s: number;
}) {
  return (
    <>
      <Mesh3d transform={Transform.fromXyz(p[0], p[1], p[2])}>
        <Sphere radius={0.12 * s} />
        <StandardMaterial base_color={colour} emissive={colour}
                          emissive_intensity={3.2} perceptual_roughness={0.25} />
      </Mesh3d>
      <PointLight transform={Transform.fromXyz(p[0], p[1], p[2])}
                  color={colour} intensity={2100} />
    </>
  );
}

export function Actors({ items, now, speaker }: {
  items: Actor[]; now: number; speaker?: string;
}) {
  return (
    <>
      {items.map((a) => {
        if ((a.t0 ?? -1e9) > now || (a.t1 ?? 1e9) <= now) return null;
        const p = actorPosition(a, now);
        const colour = a.colour || C.amber;
        const s = a.scale ?? 1;
        if (a.kind === "human" || a.kind === "person") {
          const keys = (a.exprs || []) as ExprKey[];
          if (keys.length) {
            let expr: Expression = "neutral";
            for (const k of keys) if (k.t <= now) expr = k.kind;
            const other = items.find((x) => x.id !== a.id);
            const otherX = other ? actorPosition(other, now)[0] : undefined;
            return <Character key={a.id} name={a.id} p={p} colour={colour}
                              s={s} expr={expr} speaker={speaker === a.id}
                              otherX={otherX} />;
          }
          return <Person key={a.id} p={p} colour={colour} s={s} />;
        }
        if (a.kind === "soldier") {
          return <Soldier key={a.id} p={p} colour={colour} s={s}
                          pose={a.pose || "stand"} now={now} yaw={a.yaw || 0} />;
        }
        if (a.kind === "sphere" || a.kind === "orb") {
          return <Orb key={a.id} p={p} colour={colour} s={s} />;
        }
        if (a.kind === "arrow" || a.kind === "cone" || a.kind === "flare") {
          return <Flare key={a.id} p={p} colour={colour} s={s} />;
        }
        return <Person key={a.id} p={p} colour={colour} s={s} />;
      })}
    </>
  );
}
