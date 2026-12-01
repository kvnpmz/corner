// Actors: simple timed 3D markers for motion the words name.
// Every value comes from the frame time; no state, no timers.
import { Cone, Cuboid, Mesh3d } from "raea/mesh";
import { StandardMaterial } from "raea/pbr";
import { Transform } from "raea/transform";
import { C } from "./theme";

export type Actor = {
  id: string;
  kind?: string;
  colour?: string;
  at?: [number, number, number] | [number, number];
  path?: [number, number, number][];
  t0?: number;
  t1?: number;
};

const clamp01 = (x: number) => Math.max(0, Math.min(1, x));

function position(a: Actor, now: number): [number, number, number] {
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

export function Actors({ items, now }: { items: Actor[]; now: number }) {
  return (
    <>
      {items.map((a) => {
        if ((a.t0 ?? -1e9) > now || (a.t1 ?? 1e9) <= now) return null;
        const p = position(a, now);
        const colour = a.colour || C.amber;
        return (
          <Mesh3d key={a.id} name={"actor-" + a.id}
                  transform={Transform.fromXyz(p[0], p[1], p[2])}>
            {a.kind === "arrow" || a.kind === "cone" ? (
              <Cone radius={0.16} height={0.5} />
            ) : (
              <Cuboid half_size={[0.14, 0.42, 0.14]} />
            )}
            <StandardMaterial base_color={colour} perceptual_roughness={0.4} />
          </Mesh3d>
        );
      })}
    </>
  );
}
