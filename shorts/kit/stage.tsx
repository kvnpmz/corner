// Stage: floor, backdrop, lights, finish. Every scene sits on one of these.
import { ReactNode } from "react";
import { Bloom, Fog, Grade, Shadows, ToneMapping } from "raea";
import { AmbientLight, DirectionalLight, PointLight } from "raea/light";
import { Cone, Cuboid, Mesh3d } from "raea/mesh";
import { StandardMaterial } from "raea/pbr";
import { Transform } from "raea/transform";
import { RoomSet } from "./room";
import { BunkerSet } from "./bunker";

export type Rig = "studio" | "overcast" | "night" | "table" | "field" | "room" | "bunker";

const RIGS: Record<Rig, {
  ambient: number; key: number; fill: number; back: number;
  sky: string; floor: string; exposure: number; fog?: [number, number];
}> = {
  studio:   { ambient: 18,  key: 3200,  fill: 700,   back: 1600,  sky: "#20262E", floor: "#6E747C", exposure: 0.85, fog: [9, 26] },
  overcast: { ambient: 60,  key: 2600,  fill: 900,   back: 900,  sky: "#5B6672", floor: "#7E858C", exposure: 0.95, fog: [12, 40] },
  night:    { ambient: 8,   key: 700,   fill: 120,   back: 2400, sky: "#0E1319", floor: "#4A5058", exposure: 1.15, fog: [7, 22] },
  table:    { ambient: 30,  key: 3400,  fill: 800,   back: 1400,  sky: "#20262E", floor: "#9B9488", exposure: 1.0, fog: [6, 18] },
  field:    { ambient: 45,  key: 2800,  fill: 900,   back: 1200, sky: "#3E7FAE", floor: "#4E6B3B", exposure: 1.0, fog: [8, 26] },
  room:     { ambient: 55,  key: 2600,  fill: 1100,  back: 1500, sky: "#2E5F91", floor: "#6D5A48", exposure: 1.0, fog: [10, 30] },
  bunker:   { ambient: 52,  key: 3600,  fill: 1400,  back: 1300, sky: "#C8A76A", floor: "#B99A63", exposure: 1.05, fog: [12, 36] },
};

function FieldBackdrop() {
  const dirt = ["#4E6B3B", "#5C7842", "#425C31", "#67834A"];
  const patches: number[][] = [
    [-3.2, -1.4, 0.9, 0.5], [-1.8, 1.6, 0.7, 0.4], [0.4, -2.2, 1.1, 0.6],
    [2.1, 0.9, 0.8, 0.5], [3.4, -0.6, 0.6, 0.35], [-0.9, 2.3, 0.7, 0.3],
  ];
  const trees = [-9, -7, -5, -3, 0, 2, 4, 6, 8];
  return (
    <>
      {patches.map((p, i) => (
        <Mesh3d key={"p" + i} transform={Transform.fromXyz(p[0], 0.003, p[1])}>
          <Cuboid half_size={[p[2], 0.002, p[3]]} />
          <StandardMaterial base_color={dirt[i % dirt.length]} perceptual_roughness={0.98} />
        </Mesh3d>
      ))}
      {trees.map((x, i) => (
        <Mesh3d key={"t" + i} transform={Transform.fromXyz(x, 0.75, -8.5 - (i % 3))}>
          <Cone radius={0.55 + (i % 2) * 0.15} height={1.5} />
          <StandardMaterial base_color="#16221C" perceptual_roughness={1} />
        </Mesh3d>
      ))}
      <Mesh3d transform={Transform.fromXyz(0, 0.22, -2.6)}>
        <Cuboid half_size={[4.5, 0.22, 0.28]} />
        <StandardMaterial base_color="#3A3527" perceptual_roughness={0.96} />
      </Mesh3d>
    </>
  );
}

export function Stage({ rig = "studio", floor = true, backdrop = true, children }: {
  rig?: Rig; floor?: boolean; backdrop?: boolean; children?: ReactNode;
}) {
  const R = RIGS[rig];
  return (
    <>
      {backdrop ? (
        <Mesh3d transform={Transform.fromXyz(0, 8, -20)}>
          <Cuboid half_size={[60, 20, 0.2]} />
          <StandardMaterial base_color={R.sky} perceptual_roughness={1} />
        </Mesh3d>
      ) : null}
      {floor ? (
        <Mesh3d transform={Transform.fromXyz(0, -0.01, 0)}>
          <Cuboid half_size={[20, 0.01, 20]} />
          <StandardMaterial base_color={R.floor} perceptual_roughness={0.92} />
        </Mesh3d>
      ) : null}
      {rig === "field" ? <FieldBackdrop /> : null}
      {rig === "room" ? <RoomSet /> : null}
      {rig === "bunker" ? <BunkerSet /> : null}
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
