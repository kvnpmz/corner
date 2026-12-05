// One bunker kit and the two rig instances. All geometry is authored in metres,
// floor pivot, no negative scale; no reference frame or external texture is used.
import { staticFile } from "raea";
import { Model, Refinish, Text3D } from "raea/3d";
import { Cuboid, Mesh3d, Sphere } from "raea/mesh";
import { StandardMaterial } from "raea/pbr";
import { Quat, Transform } from "raea/transform";
import {
  clipPose,
  HERO_HEIGHT,
  type ActorState,
  type Quat as ShotQuat,
  type ShotState,
  type Vec3,
} from "./shots.ts";

const RIG_SCALE = HERO_HEIGHT / 1.823;
const WALL_X = 4.15;
const Z_START = -1.0;
const Z_END = 18.0;
const RUN = Z_END - Z_START;
const MID_Z = (Z_END + Z_START) / 2;

// Cover positions are one instanced crate kit, not new props.
const CRATES: ReadonlyArray<readonly [number, number, number, number]> = [
  [-1.72, 0, 3.9, 0.15],
  [1.62, 0, 6.35, -0.22],
  [-1.68, 0, 8.75, 0.10],
  [1.70, 0, 10.9, -0.12],
  [-1.55, 0, 13.25, 0.20],
  [1.65, 0, 14.7, -0.08],
  [-1.68, 0.31, 13.25, 0.20],
];

const BLUE_MATERIALS = [
  { color: "#2E6FCB", emissive: "#0A1A37", emissiveIntensity: 0.28, roughness: 0.62, metalness: 0.05 },
];
const RED_MATERIALS = [
  { color: "#FF4054", emissive: "#FF2538", emissiveIntensity: 1.35, roughness: 0.48, metalness: 0.0, transparent: true, opacity: 0.88 },
];

/** Keep the same node set on every frame, as the glTF <Model> contract asks. */
const NODE_NAMES = [
  "LeftArm", "LeftForeArm", "RightArm", "RightForeArm", "Spine", "Spine2", "Head",
] as const;
const IDENTITY: ShotQuat = [0, 0, 0, 1];
function nodePoses(actor: ActorState): Record<string, { rotation: ShotQuat }> {
  const pose = clipPose(actor.clip, actor.time, actor.firePulse);
  const result: Record<string, { rotation: ShotQuat }> = {};
  for (const name of NODE_NAMES) result[name] = { rotation: pose.nodes[name] ?? IDENTITY };
  return result;
}

function Box({
  name, center, half, color, roughness = 1,
}: { name: string; center: Vec3; half: Vec3; color: string; roughness?: number }) {
  return (
    <Mesh3d name={name} transform={Transform.fromXyz(...center)}>
      <Cuboid half_size={half} />
      <StandardMaterial base_color={color} perceptual_roughness={roughness} reflectance={0.12} />
    </Mesh3d>
  );
}

export function BunkerKit({ state }: { state: ShotState }) {
  return (
    <>
      <Box name="bunker-floor" center={[0, -0.06, MID_Z]} half={[WALL_X, 0.06, RUN / 2]} color="#33434F" />
      <Box name="wall-left" center={[-WALL_X, 1.5, MID_Z]} half={[0.12, 1.5, RUN / 2]} color="#42596A" />
      <Box name="wall-right" center={[WALL_X, 1.5, MID_Z]} half={[0.12, 1.5, RUN / 2]} color="#42596A" />
      <Box name="ceiling" center={[0, 3.08, MID_Z]} half={[WALL_X, 0.06, RUN / 2]} color="#263743" />
      <Box name="entrance-jamb-left" center={[-2.25, 1.35, 0.1]} half={[0.22, 1.35, 0.22]} color="#516B7D" />
      <Box name="entrance-jamb-right" center={[2.25, 1.35, 0.1]} half={[0.22, 1.35, 0.22]} color="#516B7D" />
      <Box name="entrance-lintel" center={[0, 2.85, 0.1]} half={[2.47, 0.18, 0.22]} color="#516B7D" />
      <Box name="corridor-rib-1" center={[0, 2.86, 6.0]} half={[WALL_X, 0.10, 0.10]} color="#354B59" />
      <Box name="corridor-rib-2" center={[0, 2.86, 11.0]} half={[WALL_X, 0.10, 0.10]} color="#354B59" />
      <Box name="corridor-rib-3" center={[0, 2.86, 15.4]} half={[WALL_X, 0.10, 0.10]} color="#354B59" />
      {CRATES.map(([x, y, z, yaw], i) => (
        <Model
          key={`crate-${i}`}
          name={`crate-${i}`}
          src={staticFile("crate.glb")}
          position={[x, y, z]}
          rotation={[0, yaw, 0]}
          scale={1.32}
        />
      ))}
      <Model
        name="bunker-pillbox"
        src={staticFile("bunker.glb")}
        position={[0, 0, 21.0]}
        rotation={[0, Math.PI, 0]}
        scale={1}
      />
      <Model
        name="wall-panel-board"
        src={staticFile("panel.glb")}
        position={[-1.90, 0, 18.0]}
        rotation={[0, Math.PI, 0]}
        scale={1}
      />
      {state.shot === 5 && (
        <Mesh3d
          name="panel-text-line-1"
          transform={Transform.fromXyz(-1.40, 1.05, 17.86).withRotation(Quat.fromEuler("XYZ", 0, Math.PI, 0))}
        >
          <Text3D size={0.13} depth={0.018} weight={800}>SIMULATION 47</Text3D>
          <StandardMaterial base_color="#FF6B78" emissive="#FF3040" emissiveIntensity={1.2} roughness={0.7} />
        </Mesh3d>
      )}
      {state.shot === 5 && (
        <Mesh3d
          name="panel-text-line-2"
          transform={Transform.fromXyz(-1.55, 0.65, 17.86).withRotation(Quat.fromEuler("XYZ", 0, Math.PI, 0))}
        >
          <Text3D size={0.19} depth={0.020} weight={800}>FAILED</Text3D>
          <StandardMaterial base_color="#FF6B78" emissive="#FF3040" emissiveIntensity={1.2} roughness={0.7} />
        </Mesh3d>
      )}
    </>
  );
}

function Soldier({
  name, src, actor, finish, hologram,
}: {
  name: string;
  src: string;
  actor: ActorState;
  finish: typeof BLUE_MATERIALS;
  hologram?: boolean;
}) {
  const pose = clipPose(actor.clip, actor.time, actor.firePulse);
  const scale: Vec3 = [RIG_SCALE, RIG_SCALE * pose.squash, RIG_SCALE];
  const recoil = pose.recoil * Math.cos(actor.heading);
  const side = pose.recoil * Math.sin(actor.heading);
  return (
    <Refinish materials={finish}>
      <Model
        name={name}
        src={staticFile(src)}
        animation={pose.source}
        time={pose.time}
        loop
        position={[actor.position[0] + side, actor.position[1], actor.position[2] + recoil]}
        rotation={[0, actor.heading, 0]}
        scale={scale}
        nodes={nodePoses(actor)}
        shadow={!hologram}
        receiveShadow={!hologram}
      />
    </Refinish>
  );
}

export function MuzzleFlash({ state }: { state: ShotState }) {
  if (state.flash <= 0.02) return null;
  const p = state.blue.position;
  const x = p[0] - 0.76;
  const y = 1.28;
  const z = p[2] + 0.62 + clipPose(state.blue.clip, state.blue.time, state.blue.firePulse).recoil;
  return (
    <>
      <Mesh3d name="muzzle-flash" transform={Transform.fromXyz(x, y, z)}>
        <Sphere radius={0.11 + 0.16 * state.flash} />
        <StandardMaterial base_color="#FFF1B8" emissive="#FFE49A" emissiveIntensity={5} fog_enabled={false} />
      </Mesh3d>
      {state.spark > 0.05 && (
        <>
          <Mesh3d name="spark-a" transform={Transform.fromXyz(x - 0.30, y + 0.08, z + 0.56)}>
            <Sphere radius={0.028} />
            <StandardMaterial base_color="#FFE7A8" emissive="#FFD58A" emissiveIntensity={4} />
          </Mesh3d>
          <Mesh3d name="spark-b" transform={Transform.fromXyz(x - 0.48, y - 0.05, z + 0.82)}>
            <Sphere radius={0.022} />
            <StandardMaterial base_color="#FFE7A8" emissive="#FFD58A" emissiveIntensity={4} />
          </Mesh3d>
        </>
      )}
    </>
  );
}

export function Soldiers({ state }: { state: ShotState }) {
  return (
    <>
      <Soldier name="blue-soldier" src="blue-soldier.glb" actor={state.blue} finish={BLUE_MATERIALS} />
      <Soldier name="red-hologram" src="red-soldier.glb" actor={state.red} finish={RED_MATERIALS} hologram />
    </>
  );
}
