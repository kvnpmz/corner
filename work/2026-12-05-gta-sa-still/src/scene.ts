import { SKY_PRE_GRADE } from "./palette";

// src/scene.ts - the one camera, the one sun, the flat sky, and the numbers the frame is
// judged on. Every value here is measured back out of the render (see CAM.md / LIGHT.md).
export const CAM = {
  pos: [0.45, 1.75, 3.15] as [number, number, number], // 1.75 m right of the character, 3.15 m behind his feet, 1.75 m up
  yawDeg: 9, // turned left of the street axis, so the road's vanishing point sits right of centre
  pitchDeg: -4, // 4 degrees above horizontal
  fovDeg: 70, // vertical
  to: 10,
};

export const CHARACTER = {
  pos: [-1.3, 0, 0] as [number, number, number],
  bodyYawDeg: -11,
  headYawDeg: -51,
};

export const SUN = {
  illuminance: 9600,
  ambient: 700,
  color: "#FFF4E4",
  // 39 deg elevation, 40 deg round from the character's rear towards his left
  offset: [-3.857, 4.86, 4.596] as [number, number, number],
  at: [0, 0.95, 0] as [number, number, number],
};

export function forward(cam = CAM) {
  const y = (cam.yawDeg * Math.PI) / 180;
  const p = (cam.pitchDeg * Math.PI) / 180;
  return [-Math.sin(y) * Math.cos(p), -Math.sin(p), -Math.cos(y) * Math.cos(p)] as [number, number, number];
}

export function upAxis(cam = CAM) {
  const y = (cam.yawDeg * Math.PI) / 180;
  const a = (-cam.pitchDeg * Math.PI) / 180;
  return [Math.sin(y) * Math.sin(a), Math.cos(a), Math.cos(y) * Math.sin(a)] as [number, number, number];
}

export function cameraTarget() {
  const f = forward();
  return [CAM.pos[0] + f[0] * CAM.to, CAM.pos[1] + f[1] * CAM.to, CAM.pos[2] + f[2] * CAM.to] as [number, number, number];
}

/** Vertical offset of screen row r on a card d metres down the view axis, in the card's plane. */
export function rowOffset(r: number, d: number) {
  return (0.5 - r) * 2 * Math.tan((CAM.fovDeg * Math.PI) / 360) * d;
}

/** Unlit sky cards, each square to the view axis: the near one owns the top of the frame, the
 *  further ones are hidden behind it above their own bottom edge. The composition's background
 *  is the horizon tone, below the last card. */
export const SKY = [
  { color: SKY_PRE_GRADE.upper, d: 320, botRow: 0.4, topRow: -0.2 },
  { color: SKY_PRE_GRADE.mid, d: 330, botRow: 0.425, topRow: 0.3 },
  { color: SKY_PRE_GRADE.low, d: 340, botRow: 0.435, topRow: 0.33 },
];

/** pre-grade #C6D3D6, the horizon tone the composition clears to and the far street fades into */
export const HORIZON = SKY_PRE_GRADE.horizon;
