// Props: a shelf asset, placed by real size, standing on the floor.
import { staticFile, Model } from "raea";

export type PropMeta = {
  id: string;
  glb: string;
  size_m: [number, number, number] | null;
  tags?: string[];
  licence?: string;
  at?: [number, number];
  height?: number;
  yaw?: number;
  act?: string;
};

export type PropMotion = {
  now?: number;
  cue?: number;
  act?: string;
  from?: [number, number];
  to?: [number, number];
  lift?: number;
  spin?: number;
};

const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
const ease = (k: number) => 1 - Math.pow(1 - clamp01(k), 3);

// frames.py links <project>/media/<id>/<file>.glb before the render.
export function Prop({ meta, at, height, yaw = 0, scale = 1,
  now, cue, act, from, to, lift = 0.16, spin = 0.35 }: PropMeta & PropMotion) {
  const size = meta.size_m || [1, 1, 1];
  const place: [number, number] = at || meta.at || [0, 0];
  const s0 = (height ? height / size[1] : 1) * scale;
  const file = (meta.glb || "").split("/").pop() as string;
  const mode = act || meta.act || (cue === undefined ? "none" : "pop");
  let k = 1;
  if (cue !== undefined && now !== undefined) k = ease((now - cue) / 0.55);

  let x = place[0];
  let z = place[1];
  let y = 0;
  let s = s0;
  let ry = yaw || meta.yaw || 0;

  if (mode === "pop") {
    s = s0 * (0.55 + 0.45 * k);
    y = lift * Math.sin(Math.PI * k);
  } else if (mode === "slide") {
    const a = from || [place[0] + (place[0] >= 0 ? 0.7 : -0.7), place[1]];
    const b = to || place;
    x = a[0] + (b[0] - a[0]) * k;
    z = a[1] + (b[1] - a[1]) * k;
  } else if (mode === "rise") {
    y = lift * k;
  } else if (mode === "spin") {
    ry += spin * k;
  }

  return (
    <Model
      src={staticFile(meta.id + "/" + file)}
      scale={s}
      position={[x, y, z]}
      rotation={[0, ry, 0]}
    />
  );
}
