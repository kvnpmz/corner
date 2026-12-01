// Props: a shelf asset, placed by real size, standing on the floor.
import { staticFile, Model } from "raea";
import { Quat } from "raea/transform";

export type PropMeta = {
  id: string;
  glb: string;
  size_m: [number, number, number] | null;
  tags?: string[];
  licence?: string;
  at?: [number, number];
  height?: number;
  yaw?: number;
};

// frames.py links <project>/media/<id>/<file>.glb before the render.
export function Prop({ meta, at, height, yaw = 0, scale = 1 }: {
  meta: PropMeta;
  at?: [number, number];
  height?: number;
  yaw?: number;
  scale?: number;
}) {
  const size = meta.size_m || [1, 1, 1];
  const place: [number, number] = at || meta.at || [0, 0];
  const s = (height ? height / size[1] : 1) * scale;
  const file = (meta.glb || "").split("/").pop() as string;
  return (
    <Model
      src={staticFile(meta.id + "/" + file)}
      scale={s}
      position={[place[0], 0, place[1]]}
      rotation={[0, yaw || meta.yaw || 0, 0]}
    />
  );
}
