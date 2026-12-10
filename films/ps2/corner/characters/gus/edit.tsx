import { AbsoluteFill, Composition, registerRoot, staticFile } from "raea";
import {
  AmbientOcclusion, AntiAliasing, Bloom, DepthOfField, ImagePlane, Model, Shadows, Sphere, ToneMapping,
} from "raea/3d";
import { StandardMaterial } from "raea/pbr";
import { AmbientLight, DirectionalLight } from "raea/light";
import { Transform } from "raea/transform";
import { Camera3d } from "raea/camera";
import { Cuboid, Cylinder, Mesh3d, Torus } from "raea/mesh";
import { Quat } from "raea/transform";
import { Affine2 } from "raea/math";
import layout from "./media/layout.json";

type V3 = [number, number, number];
const L = layout as any;
const LENS = 44;
const fov = (mm: number) => 2 * Math.atan(12 / mm);

function Tex({ name, u = 1, v = 1, rough = 0.95, tint = "#ffffff" }: { name: string; u?: number; v?: number; rough?: number; tint?: string }) {
  return (
    <StandardMaterial base_color={tint} base_color_texture={staticFile(`tex/${name}.png`)}
      uv_transform={Affine2.fromScale([u, v])} perceptual_roughness={rough} metallic={0} reflectance={0.3} />
  );
}

function Box({ at, half, color, rough = 0.9, tex, tile = 1 }: { at: V3; half: V3; color: string; rough?: number; tex?: string; tile?: number }) {
  const u = (2 * Math.max(half[0], half[2])) / tile;
  const v = (2 * Math.max(half[1], half[2])) / tile;
  return (
    <Mesh3d allowOverlap transform={Transform.fromXyz(...at)}>
      <Cuboid half_size={half} />
      {tex ? <Tex name={tex} u={u} v={v} rough={rough} /> : <StandardMaterial base_color={color} perceptual_roughness={rough} />}
    </Mesh3d>
  );
}

function Hedge() {

  return (
    <>
    <Mesh3d allowOverlap transform={Transform.fromXyz(3, 0.85, -4.2)}>
      <Cuboid half_size={[9, 0.95, 0.002]} />
      <StandardMaterial base_color_texture={staticFile("tex/hedge_card.png")} alpha_mode={{ Mask: 0.5 }}
        perceptual_roughness={1} reflectance={0.1} metallic={0} />
    </Mesh3d>

    <Box at={[3, 0.22, -4.0]} half={[9, 0.22, 0.12]} color="#8a857c" />
    <Mesh3d allowOverlap transform={Transform.fromXyz(3, 0.22, -3.875)}>
      <Cuboid half_size={[9, 0.22, 0.003]} />
      <Tex name="p_stone" u={18} v={0.45} rough={0.9} tint="#cfc8bc" />
    </Mesh3d>
    </>
  );
}

function House() {

  const win = (x: number) => (
    <>
      <Box at={[x, 1.75, -6.28]} half={[0.62, 0.55, 0.03]} color="#efede8" />
      <Box at={[x, 1.75, -6.24]} half={[0.52, 0.45, 0.02]} color="#56606a" rough={0.25} />
      <Box at={[x, 1.75, -6.21]} half={[0.015, 0.45, 0.01]} color="#efede8" />
    </>
  );
  return (
    <>
      <Box at={[3, 1.4, -6.4]} half={[9, 1.4, 0.1]} color="#d9d2c4" tex="p_siding" tile={1.4} />
      {win(2.6)}
      {win(5.4)}
    </>
  );
}

function Rot({ at, rx = 0, ry = 0, children }: { at: V3; rx?: number; ry?: number; children: any }) {
  return (
    <Mesh3d transform={Transform.fromXyz(...at).withRotation(Quat.fromEuler("XYZ", rx, ry, 0))}>
      {children}
    </Mesh3d>
  );
}

function Lounger() {
  const t = (L.backDeg * Math.PI) / 180;
  const len = 0.9;
  const back: V3 = [0, L.seatY - 0.04 + Math.cos(t) * len / 2, -Math.sin(t) * len / 2 - 0.03];
  return (
    <>
      <Box at={[0, L.seatY - 0.04, 0.85]} half={[0.34, 0.04, 0.9]} color="#e9e6df" rough={0.6} tex="p_chair" tile={0.6} />
      <Rot at={back} rx={-t}>
        <Cuboid half_size={[0.34, len / 2, 0.035]} />
        <Tex name="p_chair" u={1.1} v={1.5} rough={0.6} />
      </Rot>
      {[[-0.3, -0.15], [0.3, -0.15], [-0.3, 1.65], [0.3, 1.65]].map(([x, z], i) => (
        <Box key={i} at={[x, (L.seatY - 0.08) / 2, z]} half={[0.03, (L.seatY - 0.08) / 2, 0.03]} color="#cfcbc2" />
      ))}
    </>
  );
}

function SideTable() {
  return (
    <>
      <Mesh3d transform={Transform.fromXyz(-0.42, 0.66, 0.42)}>
        <Cylinder radius={0.33} half_height={0.025} />
        <Tex name="p_stone" u={1.3} v={1.3} rough={0.8} />
      </Mesh3d>

      <Mesh3d allowOverlap transform={Transform.fromXyz(-0.42, 0.6595, 0.42)}>
        <Cylinder radius={0.332} half_height={0.0245} />
        <Tex name="p_stone" u={4.2} v={0.1} rough={0.8} tint="#f4f1ec" />
      </Mesh3d>
      <Mesh3d transform={Transform.fromXyz(-0.42, 0.33, 0.42)}>
        <Cylinder radius={0.03} half_height={0.32} />
        <StandardMaterial base_color="#8f8d88" perceptual_roughness={0.5} />
      </Mesh3d>
      <Rot at={[-0.38, 0.692, 0.52]} ry={-0.55}>
        <Cuboid half_size={[0.16, 0.006, 0.12]} />
        <StandardMaterial base_color="#1d2a4a" perceptual_roughness={0.7} />
      </Rot>
      <Rot at={[-0.38, 0.7, 0.52]} ry={-0.55}>
        <Cuboid half_size={[0.14, 0.003, 0.1]} />
        <Tex name="diploma" />
      </Rot>
    </>
  );
}

function Mug({ at, yaw = 0 }: { at: V3; yaw?: number }) {

  const hx = at[0] - 0.045 * Math.cos(yaw), hz = at[2] + 0.045 * Math.sin(yaw);
  return (
    <>
      <Mesh3d allowOverlap transform={Transform.fromXyz(...at).withRotation(Quat.fromEuler("YXZ", yaw, 0, 0))}>
        <Cylinder radius={0.04} half_height={0.05} />
        <Tex name="p_chair" u={1} v={0.6} rough={0.45} tint="#ffffff" />
      </Mesh3d>
      <Mesh3d allowOverlap transform={Transform.fromXyz(hx, at[1], hz).withRotation(Quat.fromEuler("YXZ", yaw, Math.PI / 2, 0))}>
        <Torus minor_radius={0.008} major_radius={0.022} />
        <Tex name="p_chair" u={0.3} v={0.3} rough={0.45} tint="#ffffff" />
      </Mesh3d>
    </>
  );
}

function Still() {
  const eyes = L.eyes as V3;
  const cam: V3 = [eyes[0] - 1.05, eyes[1] + 0.02, eyes[2] + 1.95];
  const look: V3 = [eyes[0] - 0.1, eyes[1] - 0.12, eyes[2] + 0.25];
  const dist = Math.hypot(cam[0] - eyes[0], cam[1] - eyes[1], cam[2] - eyes[2]);
  return (
    <AbsoluteFill style={{ background: "#8fb7e0" }}>
      <Camera3d transform={Transform.fromXyz(...cam).lookingAt(look)}
        projection={{ Perspective: { fov: fov(LENS) } }}>
        <DepthOfField focal_distance={dist} aperture_f_stops={11} />
      </Camera3d>
      <ToneMapping mode="agx" exposure={-0.9} />
      <AmbientOcclusion quality="high" />
      <AntiAliasing mode="smaa" />
      <Bloom intensity={0.15} threshold={0.9} />
      <AmbientLight color="#c9d3e0" brightness={1400} />
      <DirectionalLight color="#fff3e4" illuminance={13000}
        transform={Transform.fromXyz(-4, 5, 3).lookingAt([0, 0, 0])} shadow_maps_enabled />
      <Shadows distance={20} mapSize={4096} />
      <Box at={[0, -0.05, -2]} half={[20, 0.05, 20]} color="#5e8f3a" tex="p_lawn" tile={2.4} />
      <Hedge />
      <House />
      <Lounger />
      <SideTable />
      <Model name="hero" src={staticFile("hero_lounge.glb")} position={L.hero.position as V3} rotation={[L.hero.tilt, 0, 0]} />
      <Mug at={L.mug as V3} yaw={L.mugYaw} />
    </AbsoluteFill>
  );
}

registerRoot(() => (
  <Composition id="still" component={Still} width={720} height={1280} fps={30} durationInFrames={1} />
));
