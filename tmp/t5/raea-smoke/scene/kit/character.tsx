import { Fragment } from "react";
import { useCurrentFrame, useVideoConfig } from "raea";
import { Cuboid, Cylinder, Mesh3d, Sphere } from "raea/mesh";
import { StandardMaterial } from "raea/pbr";
import { Quat, Transform } from "raea/transform";

export type Expression = "neutral" | "annoyed" | "smile" | "away";
export type ExprKey = { t: number; kind: Expression };

type V3 = [number, number, number];

const skin = "#E8B98F";
const shoes = "#2C3440";
const eyeDark = "#202631";

const clamp = (x: number, lo: number, hi: number) =>
  Math.max(lo, Math.min(hi, x));

function turned(base: V3, local: V3, yaw: number): V3 {
  const c = Math.cos(yaw);
  const n = Math.sin(yaw);
  return [base[0] + local[0] * c + local[2] * n,
          base[1] + local[1],
          base[2] - local[0] * n + local[2] * c];
}

function part(key: string, at: V3, half: V3, colour: string,
              yaw = 0, roll = 0) {
  return (
    <Mesh3d key={key} allowOverlap
      transform={Transform.fromXyz(at[0], at[1], at[2])
        .withRotation(Quat.fromEuler("XYZ", 0, yaw, roll))}>
      <Cuboid half_size={half} />
      <StandardMaterial base_color={colour} perceptual_roughness={0.94} />
    </Mesh3d>
  );
}

function limb(key: string, from: V3, to: V3, width: number, colour: string) {
  const dx = to[0] - from[0];
  const dy = to[1] - from[1];
  const dz = to[2] - from[2];
  const len = Math.max(0.02, Math.hypot(dx, dy, dz));
  const roll = Math.atan2(-dx, dy);
  const mid: V3 = [(from[0] + to[0]) / 2, (from[1] + to[1]) / 2,
                   (from[2] + to[2]) / 2];
  return (
    <Mesh3d key={key} allowOverlap
      transform={Transform.fromXyz(mid[0], mid[1], mid[2])
        .withRotation(Quat.fromEuler("XYZ", 0, 0, roll))}>
      <Cuboid half_size={[width / 2, len / 2, width / 2]} />
      <StandardMaterial base_color={colour} perceptual_roughness={0.94} />
    </Mesh3d>
  );
}

export function Character({ p, colour, s, expr, name, speaker = false, otherX }: {
  p: V3; colour: string; s: number; expr: Expression; name: string;
  speaker?: boolean; otherX?: number;
}) {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / Math.max(1, Number(fps) || 30);
  const phase = name === "woman" ? 1.1 : 0;
  const swayT = Math.sin(t * 0.9 + phase);
  const bob = Math.sin(t * 2.2 + phase) * 0.035 * s;
  const pulse = (Math.sin(t * 3.0 + phase) + 1) / 2;
  const hair = name === "woman" ? "#6B442B" : "#4A3226";
  const gestureSide = name === "woman" ? -1 : 1;
  const amp = expr === "smile" ? 1 : expr === "annoyed" ? 0.5
    : expr === "away" ? 0.25 : 0.7;
  const toward = otherX === undefined ? 0
    : clamp((otherX - p[0]) * 0.625, -0.5, 0.5);
  let bodyYaw = 0;
  let headRel = 0;
  if (expr === "away") {
    bodyYaw = name === "woman" ? 0.5 : -0.5;
  } else if (speaker) {
    bodyYaw = toward * 0.12 + swayT * 0.02;
    headRel = toward * 0.1 + Math.sin(t * 0.8 + phase) * 0.03;
  } else {
    bodyYaw = toward * 0.35 + swayT * 0.02;
    headRel = toward - bodyYaw + Math.sin(t * 0.7 + phase) * 0.03;
  }
  bodyYaw = clamp(bodyYaw, -0.5, 0.5);
  const headYaw = clamp(bodyYaw + headRel, -0.5, 0.5);
  const root: V3 = [p[0], p[1], p[2]];
  const body = (x: number, y: number, z: number): V3 =>
    turned(root, [x, y, z], bodyYaw);
  const head: V3 = body(swayT * 0.03 * s, 1.18 * s + bob, 0);
  const at = (x: number, y: number, z: number): V3 =>
    turned(head, [x * s, y * s, z * s], headYaw);
  const browRoll = expr === "annoyed" ? 0.45 : 0;

  return (
    <>
      {part("hips", root, [0.17 * s, 0.10 * s, 0.12 * s], colour)}
      {part("torso", body(swayT * 0.03 * s, 0.72 * s + bob * 0.3, 0),
            [0.18 * s, 0.26 * s, 0.11 * s], colour, bodyYaw, swayT * 0.03)}
      {[-1, 1].map((side) => (
        <Fragment key={"leg" + side}>
          {part("thigh" + side,
                [p[0] + side * 0.09 * s, p[1] + 0.46 * s, p[2] + 0.2 * s],
                [0.065 * s, 0.06 * s, 0.2 * s], shoes)}
          {part("shin" + side,
                [p[0] + side * 0.09 * s, p[1] + 0.22 * s, p[2] + 0.4 * s],
                [0.06 * s, 0.2 * s, 0.06 * s], shoes)}
          {part("shoe" + side,
                [p[0] + side * 0.09 * s, p[1] + 0.04 * s, p[2] + 0.45 * s],
                [0.07 * s, 0.04 * s, 0.11 * s], shoes)}
        </Fragment>
      ))}
      {[-1, 1].map((side) => {
        let shoulder: [number, number, number] =
          [side * 0.205 * s + swayT * 0.03 * s, 0.84 * s + bob * 0.5, 0.05 * s];
        let elbow: [number, number, number] =
          [side * 0.22 * s, 0.62 * s, 0.22 * s];
        let wrist: [number, number, number] =
          [side * 0.09 * s, 0.48 * s, 0.33 * s];
        const emphasis = speaker ? 1 : 0.55;
        if (expr === "annoyed") {
          elbow = [side * 0.04 * s, 0.76 * s, 0.20 * s];
          wrist = [-side * 0.20 * s, 0.88 * s, 0.30 * s];
        } else if (expr === "smile" && side === gestureSide) {
          elbow = [side * 0.32 * s, 0.80 * s, 0.20 * s];
          wrist = [side * 0.12 * s, (1.02 + 0.30 * pulse * amp * emphasis) * s, 0.28 * s];
        } else if (expr === "away" && side === gestureSide) {
          elbow = [side * 0.30 * s, 0.72 * s, 0.18 * s];
          wrist = [side * 0.16 * s, (0.62 + 0.30 * pulse * amp * emphasis) * s, 0.28 * s];
        }
        const a = body(shoulder[0], shoulder[1], shoulder[2]);
        const b = body(elbow[0], elbow[1], elbow[2]);
        const c = body(wrist[0], wrist[1], wrist[2]);
        return (
          <Fragment key={"arm" + side}>
            {limb("upper" + side, a, b, 0.05 * s, colour)}
            {limb("fore" + side, b, c, 0.045 * s, colour)}
            <Mesh3d key={"hand" + side} allowOverlap
              transform={Transform.fromXyz(c[0], c[1], c[2])
                .withRotation(Quat.fromEuler("XYZ", 0, bodyYaw, 0))}>
              <Cuboid half_size={[0.035 * s, 0.04 * s, 0.025 * s]} />
              <StandardMaterial base_color={skin} perceptual_roughness={0.94} />
            </Mesh3d>
          </Fragment>
        );
      })}
      <Mesh3d allowOverlap transform={Transform.fromXyz(...body(
        swayT * 0.02 * s, 1.0 * s + bob * 0.5, 0))}>
        <Cylinder radius={0.045 * s} half_height={0.045 * s} />
        <StandardMaterial base_color={skin} perceptual_roughness={0.94} />
      </Mesh3d>

      <Mesh3d allowOverlap transform={Transform.fromXyz(head[0], head[1], head[2])
        .withRotation(Quat.fromEuler("XYZ", 0, headYaw, 0))}>
        <Sphere radius={0.13 * s} />
        <StandardMaterial base_color={skin} perceptual_roughness={0.94} />
      </Mesh3d>
      {part("hair-top", at(0, 0.12, 0), [0.13 * s, 0.025 * s, 0.12 * s], hair, headYaw)}
      {part("hair-l", at(-0.11, 0.045, 0), [0.02 * s, 0.075 * s, 0.11 * s], hair, headYaw)}
      {part("hair-r", at(0.11, 0.045, 0), [0.02 * s, 0.075 * s, 0.11 * s], hair, headYaw)}
      {name === "woman" ?
        part("hair-back", at(0, -0.01, -0.115),
             [0.13 * s, 0.14 * s, 0.025 * s], hair, headYaw) : null}

      {[-1, 1].map((side) => (
        <Mesh3d key={"eye" + side} allowOverlap
          transform={Transform.fromXyz(...at(side * 0.05, 0.01, 0.127))}>
          <Sphere radius={0.016 * s} />
          <StandardMaterial base_color={eyeDark} perceptual_roughness={0.8} />
        </Mesh3d>
      ))}
      {[-1, 1].map((side) => (
        part("brow" + side, at(side * 0.05, 0.065, 0.12),
             [0.045 * s, 0.008 * s, 0.006 * s], hair, headYaw,
             side * browRoll * -1)
      ))}
      {expr === "smile" ? (
        <>
          {part("smile-l", at(-0.042, -0.07, 0.127),
                [0.044 * s, 0.012 * s, 0.012 * s], eyeDark, headYaw, 0.35)}
          {part("smile-r", at(0.042, -0.07, 0.127),
                [0.044 * s, 0.012 * s, 0.012 * s], eyeDark, headYaw, -0.35)}
        </>
      ) : (
        part("mouth", at(0, -0.07, 0.127),
             [0.05 * s, 0.006 * s, 0.006 * s], eyeDark, headYaw)
      )}
    </>
  );
}
