// Props: a shelf asset, placed by real size, standing on the floor.
import { Model } from "raea/3d";
import { staticFile } from "raea";


export type PropMeta = {
  id: string; glb: string; size_m: [number, number, number] | null;
  tags?: string[]; licence?: string;
};

// Copy the shelf folder into <project>/media/<id>/ and pass its meta row here.
export function Prop({ meta, at = [0, 0], height, yaw = 0, scale = 1 }: {
  meta: PropMeta; at?: [number, number]; height?: number; yaw?: number; scale?: number;
}) {
  const size = meta.size_m || [1, 1, 1];
  const s = (height ? height / size[1] : 1) * scale;
  return (
    <Model
      src={staticFile(meta.id + "/" + meta.glb.split("/").pop())}
      scale={s}
      position={[at[0], 0, at[1]]}
      rotation={[0, yaw, 0]}
    />
  );
}
