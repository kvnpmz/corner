// Glossy toy soldier: rounded armour, helmet with brim, rifle and red laser.
// Plastic look: low roughness, rounded joints, colour on the limbs.
import { PointLight } from "raea/light";
import { Cuboid, Cylinder, Mesh3d, Sphere } from "raea/mesh";
import { StandardMaterial } from "raea/pbr";
import { Quat, Transform } from "raea/transform";

type V3 = [number, number, number];

const GLOSS = 0.26;
const JOINT_GLOSS = 0.32;

function turned(base: V3, local: V3, yaw: number): V3 {
  const c = Math.cos(yaw), s = Math.sin(yaw);
  return [base[0] + local[0] * c + local[2] * s,
          base[1] + local[1],
          base[2] - local[0] * s + local[2] * c];
}

function plate(key: string, base: V3, local: V3, half: V3, colour: string,
               yaw = 0, gloss = GLOSS, emissive = false) {
  const at = turned(base, local, yaw);
  return (
    <Mesh3d key={key} allowOverlap
      transform={Transform.fromXyz(at[0], at[1], at[2])
        .withRotation(Quat.fromEuler("XYZ", 0, yaw, 0))}>
      <Cuboid half_size={half} />
      <StandardMaterial base_color={colour}
        emissive={emissive ? colour : "#000000"}
        emissive_intensity={emissive ? 2.2 : 0}
        perceptual_roughness={emissive ? 0.3 : gloss} />
    </Mesh3d>
  );
}

function ball(key: string, base: V3, local: V3, radius: number, colour: string,
              yaw = 0, gloss = JOINT_GLOSS) {
  const at = turned(base, local, yaw);
  return (
    <Mesh3d key={key} allowOverlap transform={Transform.fromXyz(at[0], at[1], at[2])}>
      <Sphere radius={radius} />
      <StandardMaterial base_color={colour} perceptual_roughness={gloss} />
    </Mesh3d>
  );
}

function cyl(key: string, base: V3, local: V3, radius: number, half: number,
             colour: string, yaw = 0, gloss = GLOSS) {
  const at = turned(base, local, yaw);
  return (
    <Mesh3d key={key} allowOverlap
      transform={Transform.fromXyz(at[0], at[1], at[2])
        .withRotation(Quat.fromEuler("XYZ", 0, yaw, 0))}>
      <Cylinder radius={radius} half_height={half} />
      <StandardMaterial base_color={colour} perceptual_roughness={gloss} />
    </Mesh3d>
  );
}

function limb(key: string, base: V3, a: V3, b: V3, radius: number,
              colour: string, yaw = 0, gloss = GLOSS) {
  const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2];
  const len = Math.max(0.02, Math.hypot(dx, dy, dz));
  const roll = Math.atan2(-dx, dy);
  const mid: V3 = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2];
  const at = turned(base, mid, yaw);
  return (
    <Mesh3d key={key} allowOverlap
      transform={Transform.fromXyz(at[0], at[1], at[2])
        .withRotation(Quat.fromEuler("XYZ", 0, yaw, roll))}>
      <Cylinder radius={radius} half_height={len / 2} />
      <StandardMaterial base_color={colour} perceptual_roughness={gloss} />
    </Mesh3d>
  );
}

export function Soldier({ p, colour, s = 1, pose = "stand", now = 0, yaw = 0 }: {
  p: V3; colour: string; s?: number; pose?: string; now?: number; yaw?: number;
}) {
  const crouch = pose === "aim" || pose === "crouch" || pose === "shoot";
  const moving = pose === "walk" || pose === "creep" || pose === "run";
  const phase = moving ? Math.sin(now * (pose === "creep" ? 4.5 : 7)) : 0;
  const lift = pose === "leap" ? 0.26 : pose === "fall" ? -0.22 : 0;
  const base: V3 = [p[0], p[1] + lift * s, p[2]];

  const armour = colour;
  const dark = "#20262E";
  const accent = "#FF3B30";
  const hipY = (crouch ? 0.48 : 0.70) * s;
  const chestY = (crouch ? 0.82 : 1.06) * s;
  const headY = (crouch ? 1.14 : 1.42) * s;
  const gunY = (crouch ? 0.72 : 0.96) * s;
  const step = phase * 0.12 * s;

  const hipL: V3 = [-0.11 * s, hipY, 0];
  const hipR: V3 = [0.11 * s, hipY, 0];
  const kneeL: V3 = [-0.13 * s, (crouch ? 0.30 : 0.39) * s, (crouch ? 0.10 : 0.02) * s + step];
  const kneeR: V3 = [0.13 * s, (crouch ? 0.30 : 0.39) * s, (crouch ? -0.06 : 0.02) * s - step];
  const footL: V3 = [-0.13 * s, 0.05 * s, (crouch ? 0.24 : 0.12) * s + step];
  const footR: V3 = [0.13 * s, 0.05 * s, (crouch ? 0.18 : 0.12) * s - step];

  const shoulderL: V3 = [-0.205 * s, chestY + 0.13 * s, 0];
  const shoulderR: V3 = [0.205 * s, chestY + 0.13 * s, 0];
  const elbowL: V3 = [-0.21 * s, gunY + 0.10 * s, 0.18 * s];
  const elbowR: V3 = [0.21 * s, gunY + 0.10 * s, 0.18 * s];
  const handL: V3 = [-0.08 * s, gunY, 0.34 * s];
  const handR: V3 = [0.08 * s, gunY, 0.34 * s];

  return (
    <>
      {ball("pelvis", base, [0, hipY, 0], 0.125 * s, armour, yaw)}
      {limb("thigh-l", base, hipL, kneeL, 0.078 * s, armour, yaw)}
      {limb("thigh-r", base, hipR, kneeR, 0.078 * s, armour, yaw)}
      {ball("knee-l", base, kneeL, 0.072 * s, armour, yaw)}
      {ball("knee-r", base, kneeR, 0.072 * s, armour, yaw)}
      {limb("shin-l", base, kneeL, footL, 0.062 * s, armour, yaw)}
      {limb("shin-r", base, kneeR, footR, 0.062 * s, armour, yaw)}
      {plate("boot-l", base, footL, [0.08 * s, 0.05 * s, 0.13 * s], dark, yaw, 0.42)}
      {plate("boot-r", base, footR, [0.08 * s, 0.05 * s, 0.13 * s], dark, yaw, 0.42)}

      {cyl("torso", base, [0, chestY, 0], 0.14 * s, 0.18 * s, armour, yaw)}
      {ball("chest-top", base, [0, chestY + 0.16 * s, 0], 0.135 * s, armour, yaw)}
      {ball("chest-low", base, [0, chestY - 0.16 * s, 0], 0.125 * s, armour, yaw)}
      {plate("chest-badge", base, [0, chestY + 0.04 * s, 0.140 * s],
             [0.075 * s, 0.055 * s, 0.012 * s], dark, yaw, 0.4)}
      {plate("belt", base, [0, hipY + 0.06 * s, 0],
             [0.13 * s, 0.028 * s, 0.10 * s], dark, yaw, 0.42)}

      {ball("shoulder-l", base, shoulderL, 0.09 * s, armour, yaw)}
      {ball("shoulder-r", base, shoulderR, 0.09 * s, armour, yaw)}
      {limb("upperarm-l", base, shoulderL, elbowL, 0.052 * s, armour, yaw)}
      {limb("upperarm-r", base, shoulderR, elbowR, 0.052 * s, armour, yaw)}
      {ball("elbow-l", base, elbowL, 0.05 * s, armour, yaw)}
      {ball("elbow-r", base, elbowR, 0.05 * s, armour, yaw)}
      {limb("forearm-l", base, elbowL, handL, 0.048 * s, armour, yaw)}
      {limb("forearm-r", base, elbowR, handR, 0.048 * s, armour, yaw)}
      {ball("hand-l", base, handL, 0.048 * s, dark, yaw)}
      {ball("hand-r", base, handR, 0.048 * s, dark, yaw)}

      {ball("helmet-dome", base, [0, headY, 0], 0.14 * s, armour, yaw, 0.24)}
      {cyl("helmet-brim", base, [0, headY - 0.07 * s, 0.015 * s],
           0.17 * s, 0.022 * s, armour, yaw, 0.24)}
      {plate("visor", base, [0, headY - 0.01 * s, 0.142 * s],
             [0.10 * s, 0.045 * s, 0.018 * s], dark, yaw, 0.34)}
      {plate("helm-stripe", base, [0, headY + 0.10 * s, 0.09 * s],
             [0.055 * s, 0.025 * s, 0.015 * s], dark, yaw, 0.34)}
      {ball("ear-l", base, [-0.135 * s, headY - 0.04 * s, 0], 0.042 * s, dark, yaw)}
      {ball("ear-r", base, [0.135 * s, headY - 0.04 * s, 0], 0.042 * s, dark, yaw)}

      {plate("rifle-stock", base, [0, gunY - 0.01 * s, 0.06 * s],
             [0.04 * s, 0.045 * s, 0.19 * s], dark, yaw, 0.34)}
      {plate("rifle-body", base, [0, gunY, 0.32 * s],
             [0.045 * s, 0.05 * s, 0.31 * s], dark, yaw, 0.34)}
      {plate("rifle-barrel", base, [0, gunY, 0.64 * s],
             [0.02 * s, 0.02 * s, 0.27 * s], dark, yaw, 0.34)}
      {plate("rifle-scope", base, [0, gunY + 0.075 * s, 0.34 * s],
             [0.028 * s, 0.022 * s, 0.17 * s], dark, yaw, 0.34)}
      {plate("rifle-dot", base, [-0.055 * s, gunY + 0.03 * s, 0.3 * s],
             [0.012 * s, 0.012 * s, 0.02 * s], accent, yaw, 0.3, true)}
      {plate("laser", base, [0, gunY, 0.93 * s],
             [0.008 * s, 0.008 * s, 0.52 * s], accent, yaw, 0.3, true)}
      <PointLight transform={Transform.fromXyz(...turned(base, [0, headY, 0], yaw))}
                  color={armour} intensity={900} />
    </>
  );
}
