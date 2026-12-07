// src/textures.ts - the binding layer: one component per surface, from tex/manifest.json.
//
// Two facts drive this file.
//
// 1. forma cannot attach an image to a material (its mat() has a colour and nothing else), so
//    every textured surface is a raea StandardMaterial.  The geometry arrives from forma with
//    world-scale UVs in metres (kit/uvbake.py); this file divides by the texture's declared
//    real size, which is the only place tiling is decided.
// 2. The era had one flat sun and a weak fill, matte everywhere, no normal maps and no
//    specular.  So: perceptual_roughness 1, metallic 0, no normal_map_texture, no clearcoat,
//    and the shading is already painted into each map.
import { staticFile } from "raea";
import { StandardMaterial } from "raea/pbr";
import { Affine2 } from "raea/math";

/** texture name -> [file, metres one tile covers, is an alpha card] (tex/manifest.json) */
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

/** A tiled, matte surface.  `metres` and the manifest must agree; a mismatch would make a
 *  brick course the wrong size on one wall and right on another, which is the sort of thing
 *  nobody notices until a close-up. */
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

/** An alpha-cut card: one image across the quad, cut where the alpha is under 0.5.  Used for
 *  the palms, the shrubs and the dry grass - never for an extruded box.
 *
 *  `shadow={false}` is passed by the caller on these.  A masked card in a shadow map is sampled
 *  per shadow texel, so a frond whose leaflets are 1-2 cm becomes a stipple of dots projected
 *  onto every wall behind it - a moire screen that no 2004 renderer produced, because foliage
 *  there barely cast shadows at all.  The trunks (solid geometry) keep their shadows, and the
 *  crown simply does not, which is what the reference's clean sunlit walls show.
 *  Painted, not lit:  foliage keeps its shading baked into the card.  This is a measured
 *  correction, not a shortcut.  Lit dynamically, the same material rendered at
 *  luminance 70 on the sunlit shot and 16 on the departure shot - a 4.4x swing across one film,
 *  because the crowns are double-sided cards whose normals face every direction and the
 *  departure shot's side of the street is in shade.  The authentic frames do not do that: the
 *  reference's canopy median measures within a few points of one value across all twelve
 *  frames.  2004 foliage was painted, not lit, and a painted frond also stops changing tone as
 *  the camera moves past it.
 *
 *  How a painted card is drawn is a renderer fact worth writing down, because two obvious
 *  routes both fail and both fail silently.
 *
 *    `unlit` on this material does nothing inside a <Model>.  StandardMaterial's unlit branch
 *    compiles to a MeshBasicMaterial and DROPS the `material` prop on the way, so the override
 *    cannot name a glTF material.  The card then falls back to the glTF's own material - white,
 *    alpha Opaque - and draws as a solid white sheet with no cutout.  Two builds went to that.
 *
 *    Black base + the map again as `emissive` does not work either: a Model's material override
 *    carries base_color, emissive, roughness and metallic but not the map bindings, so the
 *    emissive factor stays plain white and the card clips to 255.
 *
 *  So the card keeps an ordinary lit material, and the whole foliage <Model> is drawn with
 *  `flat` (Model's own prop: "its surfaces without light: shape and colour alone").  That is
 *  the painted result, it keeps the material override and the alpha cutout, and it needs
 *  nothing on this component at all. */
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

/** The sky: one unlit image on a large sphere, so the gradient is continuous and moves with
 *  the time of day by turning the sphere.  Five hard bands was the old film's loudest tell. */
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
