// The six beats, and the only things that move besides the camera: one slow settle, one muzzle flash with its recoil.
// Pure functions of the frame. No cuts, no sine on the root, no scale changes anywhere.

import { cameraAt } from "./camera.ts";
import { muzzlePoint } from "./pose.ts";
import type { Vec3 } from "./bunker.ts";

export const FPS = 30;
export const TOTAL_FRAMES = 900;
export const BEAT_FRAMES = [0, 150, 300, 450, 600, 750] as const;
export const STILL_FRAMES = [15, 165, 315, 465, 615, 885] as const;

export interface Beat {
  index: number;
  start: number;
  end: number;
  title: string;
}

export const BEATS: Beat[] = [
  { index: 0, start: 0, end: 149, title: "hook: cover until you lean out" },
  { index: 1, start: 150, end: 299, title: "the slit: see out, shoot out, expose nothing" },
  { index: 2, start: 300, end: 449, title: "thick concrete, narrow opening" },
  { index: 3, start: 450, end: 599, title: "stock to shoulder, barrel level through the slit" },
  { index: 4, start: 600, end: 749, title: "move slowly behind cover" },
  { index: 5, start: 750, end: 899, title: "the geometry is the cover" },
];

export function beatAt(frame: number): { beat: number; local: number } {
  const f = Math.max(0, Math.min(TOTAL_FRAMES - 1, Math.floor(frame)));
  const beat = Math.min(5, Math.floor(f / 150));
  return { beat, local: f - beat * 150 };
}

const clamp01 = (v: number): number => (v < 0 ? 0 : v > 1 ? 1 : v);
export const smooth = (t: number): number => {
  const x = clamp01(t);
  return x * x * (3 - 2 * x);
};

/** The shot: one round at frame 690. Rise in two frames, fall away over ten. */
export const FLASH_FRAME = 690;

export function flashEnvelope(frame: number): number {
  const d = frame - FLASH_FRAME;
  if (d < 0 || d > 14) return 0;
  if (d <= 2) return smooth(d / 2);
  return Math.exp(-(d - 2) / 3.2) * (1 - smooth((d - 2) / 12));
}

/** The soldier's offset: a settle of 1.5 cm early on, and recoil (rifle and soldier translate together). */
export function actorOffset(frame: number): Vec3 {
  const settle = 0.012 * smooth((frame - 110) / 150);
  const recoil = 0.034 * flashEnvelope(frame);
  const rise = 0.006 * flashEnvelope(frame);
  // beat 5: a slow weight shift behind cover, 2 cm over 150 frames, so the soldier is alive but never sudden
  const drift = 0.020 * smooth((frame - 596) / 150);
  return [drift + 0.004 * flashEnvelope(frame), rise, settle + recoil];
}

export function muzzleFlashPoint(offset: Vec3): Vec3 {
  return muzzlePoint(offset);
}

export interface ShotState {
  frame: number;
  beat: number;
  local: number;
  cameraPosition: Vec3;
  cameraLook: Vec3;
  offset: Vec3;
  flash: number;
}

export function shotState(frame: number): ShotState {
  const f = Math.max(0, Math.min(TOTAL_FRAMES - 1, Math.floor(frame)));
  const { beat, local } = beatAt(f);
  const pose = cameraAt(f);
  return {
    frame: f,
    beat,
    local,
    cameraPosition: pose.pos,
    cameraLook: pose.look,
    offset: actorOffset(f),
    flash: flashEnvelope(f),
  };
}
