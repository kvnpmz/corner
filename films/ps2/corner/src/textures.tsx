import { staticFile } from "raea";
import { StandardMaterial } from "raea/pbr";
import { Affine2 } from "raea/math";

export const TEX: Record<string, [string, number, boolean]> = {
  stucco_lit: ["tex/stucco_lit.png", 2.4, false],
  stucco_warm: ["tex/stucco_warm.png", 2.4, false],
  stucco_green: ["tex/stucco_green.png", 2.4, false],
  stucco_pink: ["tex/stucco_pink.png", 2.4, false],
  brick: ["tex/brick.png", 1.2, false],
  asphalt: ["tex/asphalt.png", 3.0, false],
  pavement: ["tex/pavement.png", 1.5, false],
  kerb: ["tex/kerb.png", 1.0, false],
  clapboard: ["tex/clapboard.png", 1.5, false],
  corrugated: ["tex/corrugated.png", 1.2, false],
  tile_floor: ["tex/tile_floor.png", 1.2, false],
  wallpaper: ["tex/wallpaper.png", 1.6, false],
  dirt: ["tex/dirt.png", 2.0, false],
  signband: ["tex/signband.png", 2.0, false],
  car_paint: ["tex/car_paint.png", 1.6, false],
  metal: ["tex/metal.png", 1.0, false],
  bark: ["tex/bark.png", 1.2, false],
  roadline: ["tex/roadline.png", 2.6, false],
  awning: ["tex/awning.png", 1.6, false],
  window_upper: ["tex/window_upper.png", 1.5, false],
  window_shop: ["tex/window_shop.png", 2.6, false],
  door: ["tex/door.png", 2.2, false],
  palm_frond: ["tex/palm_frond.png", 3.2, true],
  shrub: ["tex/shrub.png", 1.4, true],
  grass: ["tex/grass.png", 1.2, true],
};

export function Surface({ name, tint = "#FFFFFF", material }: { name: string; tint?: string; material?: string }) {
  const [file, metres, card] = TEX[name];
  const s = 1 / metres;
  return (
    <StandardMaterial
      material={material}
      base_color={tint}
      base_color_texture={staticFile(file)}
      uv_transform={Affine2.fromScale([s, s])}
      perceptual_roughness={1}
      metallic={0}
      reflectance={0}
      cull_mode={card ? "None" : "Back"}
      alpha_mode={card ? { Mask: 0.5 } : "Opaque"}
    />
  );
}

export function Card({ name, material }: { name: string; material?: string }) {
  const [file] = TEX[name];
  return (
    <StandardMaterial
      material={material}
      base_color_texture={staticFile(file)}
      perceptual_roughness={1}
      metallic={0}
      reflectance={0}
      alpha_mode={{ Mask: 0.5 }}
      cull_mode="None"
      double_sided
    />
  );
}

export function SkyMaterial({ tint = "#FFFFFF" }: { tint?: string }) {
  return (
    <StandardMaterial
      base_color={tint}
      base_color_texture={staticFile("tex/sky.png")}
      unlit
      perceptual_roughness={1}
      metallic={0}
      cull_mode="None"
    />
  );
}
