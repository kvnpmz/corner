import { SKY_PRE_GRADE } from "./palette";

export const CAM = {
  pos: [0.45, 1.75, 3.15] as [number, number, number],
  yawDeg: 9,
  pitchDeg: -4,
  fovDeg: 70,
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

export function rowOffset(r: number, d: number) {
  return (0.5 - r) * 2 * Math.tan((CAM.fovDeg * Math.PI) / 360) * d;
}

export const SKY = [
  { color: SKY_PRE_GRADE.upper, d: 320, botRow: 0.4, topRow: -0.2 },
  { color: SKY_PRE_GRADE.mid, d: 330, botRow: 0.425, topRow: 0.3 },
  { color: SKY_PRE_GRADE.low, d: 340, botRow: 0.435, topRow: 0.33 },
];

export const HORIZON = SKY_PRE_GRADE.horizon;
