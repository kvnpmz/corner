// Stage: floor, backdrop, lights, finish. Every scene sits on one of these.
import { ReactNode } from "react";
import { Bloom, Fog, Grade, Shadows, ToneMapping } from "raea";
import { AmbientLight, DirectionalLight, PointLight } from "raea/light";
import { Cuboid, Mesh3d } from "raea/mesh";
import { StandardMaterial } from "raea/pbr";
import { Transform } from "raea/transform";

export type Rig = "studio" | "overcast" | "night" | "table";

const RIGS: Record<Rig, {
  ambient: number; key: number; fill: number; back: number;
  sky: string; floor: string; exposure: number; fog?: [number, number];
}> = {
  studio:   { ambient: 18,  key: 3200,  fill: 700,   back: 1600,  sky: "#20262E", floor: "#6E747C", exposure: 0.85, fog: [9, 26] },
  overcast: { ambient: 60,  key: 2600,  fill: 900,   back: 900,  sky: "#5B6672", floor: "#7E858C", exposure: 0.95, fog: [12, 40] },
  night:    { ambient: 8,   key: 700,   fill: 120,   back: 2400, sky: "#0E1319", floor: "#4A5058", exposure: 1.15, fog: [7, 22] },
  table:    { ambient: 30,  key: 3400,  fill: 800,   back: 1400,  sky: "#20262E", floor: "#9B9488", exposure: 1.0, fog: [6, 18] },
};

export function Stage({ rig = "studio", floor = true, backdrop = true, children }: {
  rig?: Rig; floor?: boolean; backdrop?: boolean; children?: ReactNode;
}) {
  const R = RIGS[rig];
  return (
    <>
      {backdrop ? (
        <Mesh3d transform={Transform.fromXyz(0, 6, -12)}>
          <Cuboid half_size={[24, 9, 0.2]} />
          <StandardMaterial base_color={R.sky} perceptual_roughness={1} />
        </Mesh3d>
      ) : null}
      {floor ? (
        <Mesh3d transform={Transform.fromXyz(0, -0.01, 0)}>
          <Cuboid half_size={[20, 0.01, 20]} />
          <StandardMaterial base_color={R.floor} perceptual_roughness={0.92} />
        </Mesh3d>
      ) : null}
      <AmbientLight brightness={R.ambient} />
      <DirectionalLight
        transform={Transform.fromXyz(3.2, 5.0, 3.6).lookingAt([0, 0, 0])}
        illuminance={R.key}
        shadow_maps_enabled
      />
      <DirectionalLight
        transform={Transform.fromXyz(-4.0, 2.6, 2.0).lookingAt([0, 0, 0])}
        illuminance={R.fill}
      />
      <DirectionalLight
        transform={Transform.fromXyz(-1.0, 3.0, -5.0).lookingAt([0, 0, 0])}
        illuminance={R.back}
      />
      {children}
      <Shadows />
      {R.fog ? <Fog color={R.sky} near={R.fog[0]} far={R.fog[1]} /> : null}
      <ToneMapping mode="tony" exposure={R.exposure} />
      <Grade saturation={0.94} vignette={0.3} aberration={0.004} />
      <Bloom intensity={0.25} threshold={1.1} />
    </>
  );
}

// A practical light in the scene: a lamp, a screen, a fire.
export function Lamp({ at, colour = "#FFD9A0", intensity = 9000 }: {
  at: [number, number, number]; colour?: string; intensity?: number;
}) {
  return <PointLight transform={Transform.fromXyz(at[0], at[1], at[2])} color={colour} intensity={intensity} />;
}
