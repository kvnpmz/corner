// Marks that lie on the ground: rings, bars, arrows, ticks. They take occlusion.
import { ReactNode } from "react";
import { Mesh3d } from "raea/mesh";
import { Cone, Cuboid, Cylinder } from "raea/mesh";
import { StandardMaterial } from "raea/pbr";
import { Quat, Transform } from "raea/transform";
import { C } from "./theme";

const mark = (colour: string) =>
  <StandardMaterial base_color={colour} perceptual_roughness={0.55} emissive={colour} emissive_intensity={0.35} />;

export function Ring({ at, r, width = 0.012, colour = C.amber }: {
  at: [number, number]; r: number; width?: number; colour?: string;
}) {
  return (
    <Mesh3d transform={Transform.fromXyz(at[0], 0.004, at[1])}>
      <Cylinder radius={r} half_height={0.002} />
      {mark(colour)}
    </Mesh3d>
  );
}

export function Disc({ at, r, colour = C.amber }: {
  at: [number, number]; r: number; colour?: string;
}) {
  return (
    <Mesh3d transform={Transform.fromXyz(at[0], 0.002, at[1])}>
      <Cylinder radius={r} half_height={0.0012} />
      <StandardMaterial base_color={colour} perceptual_roughness={0.6} />
    </Mesh3d>
  );
}

// A measure bar between two ground points, with optional end ticks.
export function Bar({ from, to, colour = C.ink, width = 0.02, y = 0.006 }: {
  from: [number, number]; to: [number, number]; colour?: string; width?: number; y?: number;
}) {
  const dx = to[0] - from[0], dz = to[1] - from[1];
  const len = Math.hypot(dx, dz);
  const ang = Math.atan2(dx, dz);
  const mid: [number, number] = [(from[0] + to[0]) / 2, (from[1] + to[1]) / 2];
  return (
    <>
      <Mesh3d transform={Transform.fromXyz(mid[0], y, mid[1]).withRotation(
        Quat.fromEuler("XYZ", 0, ang, 0))}>
        <Cuboid half_size={[width / 2, 0.0015, len / 2]} />
        {mark(colour)}
      </Mesh3d>
      {[from, to].map((p, i) => (
        <Mesh3d key={i} transform={Transform.fromXyz(p[0], y, p[1])}>
          <Cuboid half_size={[width / 2, 0.0015, width * 3]} />
          {mark(colour)}
        </Mesh3d>
      ))}
    </>
  );
}

// An arrow standing off the ground, for lift, drop, force.
export function Arrow({ from, to, colour = C.amber, width = 0.014, head = 0.06 }: {
  from: [number, number, number]; to: [number, number, number];
  colour?: string; width?: number; head?: number;
}) {
  const dx = to[0] - from[0], dy = to[1] - from[1], dz = to[2] - from[2];
  const len = Math.max(0.02, Math.hypot(dx, dy, dz));
  const pitch = Math.atan2(dy, Math.hypot(dx, dz));
  const yaw = Math.atan2(dx, dz);
  const mid: [number, number, number] = [(from[0] + to[0]) / 2, (from[1] + to[1]) / 2, (from[2] + to[2]) / 2];
  return (
    <>
      <Mesh3d transform={Transform.fromXyz(mid[0], mid[1], mid[2]).withRotation(
        Quat.fromEuler("XYZ", pitch, yaw, 0))}>
        <Cuboid half_size={[width / 2, width / 2, len / 2]} />
        {mark(colour)}
      </Mesh3d>
      <Mesh3d transform={Transform.fromXyz(to[0], to[1], to[2]).withRotation(
        Quat.fromEuler("XYZ", pitch, yaw, 0))}>
        <Cone radius={head} height={head * 2} />
        {mark(colour)}
      </Mesh3d>
    </>
  );
}

// Small tick marks along the ground: a scale, a rhythm, a grid.
export function Ticks({ at, count = 5, step = 0.4, axis = "x", colour = C.dim }: {
  at: [number, number]; count?: number; step?: number;
  axis?: "x" | "z"; colour?: string;
}) {
  const items: ReactNode[] = [];
  for (let i = 0; i < count; i++) {
    const x = at[0] + (axis === "x" ? i * step : 0);
    const z = at[1] + (axis === "z" ? i * step : 0);
    items.push(
      <Mesh3d key={i} transform={Transform.fromXyz(x, 0.004, z)}>
        <Cuboid half_size={[0.008, 0.0015, 0.06]} />
        {mark(colour)}
      </Mesh3d>,
    );
  }
  return <>{items}</>;
}
