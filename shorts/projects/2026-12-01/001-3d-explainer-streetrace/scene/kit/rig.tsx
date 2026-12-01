// Camera rigs. Each returns one Camera3d for the frame it is given.
import { Camera3d } from "raea/camera";
import { Transform } from "raea/transform";

type V3 = [number, number, number];

const fovRad = (deg: number) => (deg * Math.PI) / 180;

function shot(from: V3, at: V3, fov: number) {
  return (
    <Camera3d
      transform={Transform.fromXyz(from[0], from[1], from[2]).lookingAt(at)}
      projection={{ Perspective: { fov: fovRad(fov) } }}
    />
  );
}

// Slow push in, straight on.
export function Push({ at, from, to, fov = 32, t }: {
  at: V3; from: V3; to: V3; fov?: number; t: number;
}) {
  const k = Math.min(1, Math.max(0, t));
  const e = 1 - Math.pow(1 - k, 3);
  const p: V3 = [
    from[0] + (to[0] - from[0]) * e,
    from[1] + (to[1] - from[1]) * e,
    from[2] + (to[2] - from[2]) * e,
  ];
  return shot(p, at, fov);
}

// Circle the subject at a fixed height.
export function Orbit({ at, radius = 3, height = 1.2, fov = 32, t = 0, sweep = 0.9 }: {
  at: V3; radius?: number; height?: number; fov?: number; t?: number; sweep?: number;
}) {
  const a = -sweep / 2 + sweep * Math.min(1, Math.max(0, t));
  return shot([at[0] + Math.sin(a) * radius, height, at[2] + Math.cos(a) * radius], at, fov);
}

// Look straight down: a map, a plan, a diagram.
export function Top({ at, height = 5, fov = 36, t = 0, drift = 0.4 }: {
  at: V3; height?: number; fov?: number; t?: number; drift?: number;
}) {
  const k = Math.min(1, Math.max(0, t));
  return shot([at[0] + Math.sin(k * 0.7) * drift, at[1] + height, at[2] + 0.001], at, fov);
}

// Close on a detail, slight drift.
export function Macro({ at, distance = 0.9, fov = 40, t = 0, side = 0.5 }: {
  at: V3; distance?: number; fov?: number; t?: number; side?: number;
}) {
  const k = Math.min(1, Math.max(0, t));
  return shot([at[0] + side * distance * (0.6 + 0.4 * k), at[1] + distance * 0.35,
               at[2] + distance * (1.0 - 0.15 * k)], at, fov);
}

// Low, looking up at the subject.
export function Low({ at, distance = 2.4, fov = 34 }: {
  at: V3; distance?: number; fov?: number;
}) {
  return shot([at[0] + distance * 0.55, 0.12, at[2] + distance], [at[0], at[1] + 0.15, at[2]], fov);
}
